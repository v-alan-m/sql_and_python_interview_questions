import hashlib
import pandas as pd


def get_exercise():
    payouts_s1 = [
        {"payout_id": "P-100", "billing_cycle": "2026-03", "amount_cents": 15000},
        {"payout_id": "P-101", "billing_cycle": "2026-03", "amount_cents": 4250},
    ]

    prod_s2 = pd.DataFrame({
        "order_id": [1, 2, 3, 4],
        "customer_id": [10, 20, 30, 40],
        "amount": [100.0, 200.0, 150.0, 50.0],
    })
    bad_staging_s2 = pd.DataFrame({
        "order_id": [1, 1],  # Duplicate PK + >50% row drop!
        "customer_id": [10, 10],
        "amount": [100.0, 100.0],
    })
    good_staging_s2 = pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5],
        "customer_id": [10, 20, 30, 40, 50],
        "amount": [100.0, 200.0, 150.0, 50.0, 75.0],
    })

    raw_events_s3 = pd.DataFrame({
        "event_id": ["E1", "E2", "E3", "E4"],
        "customer_id": [10, 20, 10, 30],
        "gross_amount": [100.0, 200.0, 50.0, 80.0],
        "tax_rate": [0.10, 0.10, 0.10, 0.20],
        "ingested_at": [
            "2026-03-01 01:00:00",
            "2026-03-01 02:00:00",
            "2026-03-02 01:00:00",
            "2026-03-02 02:00:00",
        ],
    })
    dim_customers_s3 = pd.DataFrame({
        "customer_id": [10, 20, 30],
        "segment": ["enterprise", "smb", "enterprise"],
    })

    return {
        "levels": ["senior"],
        "tags": [
            "safe-reruns",
            "idempotency",
            "write-audit-publish",
            "api-idempotency",
            "hashing",
            "architecture",
            "python",
        ],
        "title": "Safe Re-runs: Write-Audit-Publish (WAP) & Idempotent Side Effects",
        "subtitle": "Deterministic API Idempotency Keys, WAP Staging-Audit-Swap, Atomic Multi-Table Publish",
        "description": (
            "Even when individual SQL models are idempotent, a mid-DAG failure leaves BI tools querying "
            "half-refreshed tables, and re-running a Python job that calls Stripe/Slack double-charges or spams users. "
            "Enforce idempotency at the **architectural boundary**: deterministic payload idempotency keys, "
            "Write-Audit-Publish (WAP) atomic swaps, and immutable raw replay."
        ),
        "difficulty_level": "senior",
        "source_inspiration": "Senior/Staff DE System Design · Iceberg WAP, Stripe Idempotency, Multi-Model DAGs",
        "data": pd.DataFrame(payouts_s1),
        "table_name": "payouts",
        "extra_tables": {"payouts_batch": payouts_s1},
        "allowed_modes": ["Python"],
        "hint_python": (
            "Derive a deterministic SHA-256 key from `f'{payout_id}:{billing_cycle}:{amount_cents}'` (never `uuid4()`), "
            "pass it into an idempotent fake payment client that tracks processed keys, and prove running the batch twice charges each payout exactly once."
        ),
        "solution_python": """\
import hashlib


def build_idempotency_key(payout_id: str, billing_cycle: str, amount_cents: int) -> str:
    payload = f"{payout_id}:{billing_cycle}:{amount_cents}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class FakePayoutAPI:
    def __init__(self):
        self.processed_keys = set()
        self.ledger = []

    def send_payout(self, idempotency_key: str, payout_id: str, amount_cents: int) -> str:
        if idempotency_key in self.processed_keys:
            return "duplicate_ignored"
        self.processed_keys.add(idempotency_key)
        self.ledger.append({
            "payout_id": payout_id,
            "amount_cents": amount_cents,
            "idempotency_key": idempotency_key,
        })
        return "created"


def dispatch_payouts(api: FakePayoutAPI, payouts: list[dict]) -> list[str]:
    statuses = []
    for p in payouts:
        key = build_idempotency_key(p["payout_id"], p["billing_cycle"], p["amount_cents"])
        statuses.append(api.send_payout(key, p["payout_id"], p["amount_cents"]))
    return statuses


api = FakePayoutAPI()
first_statuses = dispatch_payouts(api, payouts_batch)
second_statuses = dispatch_payouts(api, payouts_batch)

assert first_statuses == ["created", "created"]
assert second_statuses == ["duplicate_ignored", "duplicate_ignored"]
assert len(api.ledger) == 2

result = pd.DataFrame(api.ledger).sort_values("payout_id").reset_index(drop=True)
""",
        "deep_dive": (
            "**Architectural Idempotency Beyond Single Tables (Lead Engineer Perspective):**\n"
            "1. **External Side Effects:** Pipelines that trigger payouts, emails, or webhooks cannot rely on database rollbacks. "
            "Generating a random `uuid4()` inside each task retry mints a new header every time—causing double charges! "
            "Always derive a deterministic **idempotency key** from the natural business payload (`payout_id`, `billing_cycle`, `amount_cents`) "
            "and pass it via the provider's `Idempotency-Key` header (or guard with a unique-constraint state table).\n"
            "2. **Write-Audit-Publish (WAP) / Blue-Green Swap:** Build all transformed tables in an isolated staging schema or Iceberg branch, "
            "run automated quality audits (uniqueness, referential integrity, row-count anomaly bounds), and atomically flip the production pointer "
            "only when every audit passes. Bad or half-refreshed DAG outputs are never visible to BI consumers.\n"
            "3. **Immutable Raw Layer:** Keep raw ingested data append-only (partitioned by ingestion time). When a business-logic bug ships, "
            "you fix the transform and cleanly replay (`--full-refresh`) without permanent data loss."
        ),
        "big_o_explanation": (
            "**Time:** O(N) hashing & set lookups for API deduplication; O(N) audit scans + O(1) atomic pointer swap for WAP.\n"
            "**Space:** O(N) for staging snapshot and idempotency key registry."
        ),
        "mcq_questions": [
            {
                "question": "A Python billing worker retries after a network timeout while calling Stripe's payout API. Why does passing `Idempotency-Key: str(uuid.uuid4())` generated inside the worker fail to prevent double-charging?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Stripe rejects UUID strings longer than 16 characters", "is_correct": False},
                    {"label": "B", "text": "Each retry generates a brand-new random UUID, so the API treats the retry as a distinct payout request and charges the customer twice", "is_correct": True},
                    {"label": "C", "text": "`uuid4()` is deterministic and always returns the same value for all customers", "is_correct": False},
                    {"label": "D", "text": "HTTP headers are stripped automatically on retry", "is_correct": False},
                ],
                "explanation": (
                    "An idempotency key only protects against retries if the *same logical operation* produces the *exact same key* across attempts. "
                    "Deriving a SHA-256 hash from immutable business identifiers (`payout_id`, `billing_cycle`, `amount_cents`) guarantees that retries "
                    "send the identical key so the API safely returns the cached response instead of executing a second charge."
                ),
            },
            {
                "question": "Even if every individual dbt model in a 20-model DAG is idempotent, what production failure does **Write-Audit-Publish (WAP)** solve?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "It compresses Parquet files 10x smaller than Zstd", "is_correct": False},
                    {"label": "B", "text": "It prevents BI consumers from seeing half-refreshed, mismatched tables or failing data-quality outputs if a DAG breaks midway", "is_correct": True},
                    {"label": "C", "text": "It removes the need for primary keys in dimension tables", "is_correct": False},
                    {"label": "D", "text": "It automatically converts batch jobs into Kafka streams", "is_correct": False},
                ],
                "explanation": (
                    "If `fct_orders` updates in production at 02:01 and `dim_customers` fails at 02:02, dashboards join fresh orders to stale customers "
                    "(or serve corrupted metrics until someone notices). WAP materializes the entire build in an isolated staging schema or Iceberg branch, "
                    "runs `dbt test`/anomaly audits, and atomically swaps into production only when all checks pass."
                ),
            },
            {
                "question": "Why should raw ingested data always be kept **immutable and append-only** (partitioned by ingestion timestamp) beneath a WAP layer?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Append-only tables cannot be queried by SQL engines", "is_correct": False},
                    {"label": "B", "text": "If a downstream transformation bug ships, you can fix the SQL/Python logic and replay deterministically (`--full-refresh`) without losing historical source payloads", "is_correct": True},
                    {"label": "C", "text": "Immutable raw layers eliminate all cloud object-storage charges", "is_correct": False},
                    {"label": "D", "text": "Updating raw rows in place is faster in Apache Iceberg", "is_correct": False},
                ],
                "explanation": (
                    "Mutating or overwriting raw payloads destroys your audit trail and makes recovery impossible if a bug drops or miscalculates a field. "
                    "Keeping an immutable raw archive (cheap object storage) turns downstream bugs into routine, deterministic replays."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Deterministic External API Idempotency Keys",
                "scenario": (
                    "A downstream Python worker dispatches payouts from `payouts_batch` to an external payment API. "
                    "Implement `build_idempotency_key(payout_id, billing_cycle, amount_cents)` returning `SHA-256(f'{payout_id}:{billing_cycle}:{amount_cents}')` "
                    "(full hex digest) and `FakePayoutAPI.send_payout(idempotency_key, payout_id, amount_cents)` that ignores already-seen keys. "
                    "Dispatch `payouts_batch` **twice** (simulating a full job retry), assert the first run creates 2 payouts and the second ignores both, "
                    "and assign `result` to the API ledger DataFrame (`payout_id`, `amount_cents`, `idempotency_key`) sorted by `payout_id`."
                ),
                "hint": "Use `hashlib.sha256(payload.encode('utf-8')).hexdigest()` and track processed keys in a Python `set` inside `FakePayoutAPI`.",
                "data": pd.DataFrame(payouts_s1),
                "table_name": "payouts",
                "extra_tables": {"payouts_batch": payouts_s1},
                "evaluation_criteria": [
                    "Derives deterministic SHA-256 key from natural business payload (zero `uuid4()` randomness)",
                    "Proves full retry safety: 2 calls to `dispatch_payouts` still yield exactly 2 ledger entries",
                ],
                "solution_code": """\
import hashlib


def build_idempotency_key(payout_id: str, billing_cycle: str, amount_cents: int) -> str:
    payload = f"{payout_id}:{billing_cycle}:{amount_cents}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class FakePayoutAPI:
    def __init__(self):
        self.processed_keys = set()
        self.ledger = []

    def send_payout(self, idempotency_key: str, payout_id: str, amount_cents: int) -> str:
        if idempotency_key in self.processed_keys:
            return "duplicate_ignored"
        self.processed_keys.add(idempotency_key)
        self.ledger.append({
            "payout_id": payout_id,
            "amount_cents": amount_cents,
            "idempotency_key": idempotency_key,
        })
        return "created"


def dispatch_payouts(api: FakePayoutAPI, payouts: list[dict]) -> list[str]:
    statuses = []
    for p in payouts:
        key = build_idempotency_key(p["payout_id"], p["billing_cycle"], p["amount_cents"])
        statuses.append(api.send_payout(key, p["payout_id"], p["amount_cents"]))
    return statuses


api = FakePayoutAPI()
first_statuses = dispatch_payouts(api, payouts_batch)
second_statuses = dispatch_payouts(api, payouts_batch)

assert first_statuses == ["created", "created"]
assert second_statuses == ["duplicate_ignored", "duplicate_ignored"]
assert len(api.ledger) == 2

result = pd.DataFrame(api.ledger).sort_values("payout_id").reset_index(drop=True)
""",
                "expected_output": pd.DataFrame({
                    "payout_id": ["P-100", "P-101"],
                    "amount_cents": [15000, 4250],
                    "idempotency_key": [
                        hashlib.sha256(b"P-100:2026-03:15000").hexdigest(),
                        hashlib.sha256(b"P-101:2026-03:4250").hexdigest(),
                    ],
                }),
                "big_o_explanation": "**Time:** O(N) SHA-256 hashing + O(1) hash-set deduplication. **Space:** O(N).",
                "follow_up_probes": [
                    "What happens if `payout_id` itself could contain a `:` character? How does JSON-encoding or length-prefixing eliminate delimiter collisions?",
                    "What if an external API does NOT support `Idempotency-Key` headers? How would you build an outbox/dedup state table?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Write-Audit-Publish (WAP) Staging Gate & Atomic Swap",
                "scenario": (
                    "Implement `wap_publish(staging_df, prod_state, min_row_ratio=0.8)` where `prod_state = {'live': prod_orders.copy(), 'version': 1}`:\n"
                    "1. **Audit** `staging_df` BEFORE publishing:\n"
                    "   - `order_id` must be non-null and unique.\n"
                    "   - Row count must be `>= len(prod_state['live']) * min_row_ratio` (catches catastrophic silent drops).\n"
                    "2. If any audit fails, return `(False, errors)` and leave `prod_state['live']` and `prod_state['version']` **completely untouched**.\n"
                    "3. If all audits pass, atomically replace `prod_state['live'] = staging_df.copy()`, increment `prod_state['version']`, and return `(True, [])`.\n"
                    "Run `wap_publish` first with `bad_staging` (assert it fails and `version == 1`), then with `good_staging` (assert it succeeds and `version == 2`), "
                    "and assign `result = prod_state['live']`."
                ),
                "hint": "Run all checks against `staging_df` first so a failing candidate never mutates `prod_state`.",
                "data": prod_s2,
                "table_name": "prod_orders",
                "extra_tables": {"bad_staging": bad_staging_s2, "good_staging": good_staging_s2},
                "evaluation_criteria": [
                    "Blocks `bad_staging` on BOTH duplicate primary keys and row-count anomaly bound",
                    "Guarantees `prod_state['live']` remains untouched on failed audit",
                    "Atomically publishes `good_staging` and bumps snapshot version on passing audit",
                ],
                "solution_code": """\
def audit_staging(staging_df, live_df, min_row_ratio=0.8):
    errors = []
    if staging_df["order_id"].isna().any():
        errors.append("null_order_id")
    if not staging_df["order_id"].is_unique:
        errors.append("duplicate_order_id")
    if len(staging_df) < len(live_df) * min_row_ratio:
        errors.append("row_count_drop")
    return errors


def wap_publish(staging_df, prod_state, min_row_ratio=0.8):
    errors = audit_staging(staging_df, prod_state["live"], min_row_ratio=min_row_ratio)
    if errors:
        return False, errors
    prod_state["live"] = staging_df.copy().reset_index(drop=True)
    prod_state["version"] += 1
    return True, []


prod_state = {"live": prod_orders.copy(), "version": 1}

ok_bad, errs_bad = wap_publish(bad_staging, prod_state)
assert not ok_bad
assert "duplicate_order_id" in errs_bad and "row_count_drop" in errs_bad
assert prod_state["version"] == 1
assert len(prod_state["live"]) == 4

ok_good, errs_good = wap_publish(good_staging, prod_state)
assert ok_good and errs_good == []
assert prod_state["version"] == 2

result = prod_state["live"]
""",
                "expected_output": good_staging_s2.reset_index(drop=True),
                "big_o_explanation": "**Time:** O(S) audit scan over staging rows + O(1) pointer swap in production catalogs/Iceberg. **Space:** O(S).",
                "follow_up_probes": [
                    "How do Apache Iceberg branches (`CREATE BRANCH audit_run` -> audit -> `fastForward` to `main`) implement WAP without duplicating data files?",
                    "What happens if a legitimate holiday causes a 40% traffic dip—how do you override or tune row-count anomaly gates safely?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Atomic Multi-Model DAG Publish & Immutable Raw Replay",
                "scenario": (
                    "A bug in v1 subtracted tax instead of adding it (`net = gross * (1 - tax_rate)`). Because `raw_events` is immutable and append-only, "
                    "you can fix the formula (`net_amount = round(gross_amount * (1 + tax_rate), 2)`) and replay all history cleanly inside a WAP bundle.\n"
                    "Implement `build_and_publish_bundle(raw_events_df, dim_customers_df, catalog)` that:\n"
                    "1. Computes `fct_orders` (`event_id`, `customer_id`, `segment`, `net_amount`) by left-joining `raw_events_df` to `dim_customers_df`.\n"
                    "2. Audits **referential integrity** (`segment` must have zero nulls—every `customer_id` exists in `dim_customers`) and `event_id` uniqueness.\n"
                    "3. Atomically publishes BOTH `dim_customers` and `fct_orders` together into `catalog['live']` only if audits pass.\n"
                    "Assert that publishing with an orphaned `customer_id=999` is rejected without mutating `catalog['live']`, then publish the valid replay "
                    "and assign `result = catalog['live']['fct_orders']` sorted by `event_id`."
                ),
                "hint": "Stage both tables in a local `staged = {'dim_customers': ..., 'fct_orders': ...}` dict, validate `staged['fct_orders']['segment'].notna().all()`, then assign `catalog['live'] = staged` in one step.",
                "data": raw_events_s3,
                "table_name": "raw_events",
                "extra_tables": {"dim_customers": dim_customers_s3},
                "evaluation_criteria": [
                    "Replays cleanly from immutable `raw_events` without mutating source rows",
                    "Enforces cross-table referential integrity before publishing the multi-table snapshot",
                    "Publishes `dim_customers` and `fct_orders` atomically so BI tools never see mismatched versions",
                ],
                "solution_code": """\
def build_and_publish_bundle(raw_events_df, dim_customers_df, catalog):
    enriched = raw_events_df.merge(dim_customers_df, on="customer_id", how="left")
    enriched["net_amount"] = (enriched["gross_amount"] * (1.0 + enriched["tax_rate"])).round(2)
    fct_orders = (
        enriched[["event_id", "customer_id", "segment", "net_amount"]]
        .sort_values("event_id")
        .reset_index(drop=True)
    )

    # Cross-table WAP audits before publishing either table
    if not fct_orders["event_id"].is_unique:
        return False, "duplicate_event_id"
    if fct_orders["segment"].isna().any():
        return False, "referential_integrity_failed"

    # Atomic Blue-Green swap of the entire schema bundle
    catalog["live"] = {
        "dim_customers": dim_customers_df.copy().reset_index(drop=True),
        "fct_orders": fct_orders,
    }
    return True, "published"


catalog = {"live": None}

# Negative test: orphan customer_id=999 must abort the entire bundle
bad_raw = pd.concat([
    raw_events,
    pd.DataFrame([{
        "event_id": "E9",
        "customer_id": 999,
        "gross_amount": 10.0,
        "tax_rate": 0.10,
        "ingested_at": "2026-03-02 03:00:00",
    }]),
], ignore_index=True)
ok_orphan, msg_orphan = build_and_publish_bundle(bad_raw, dim_customers, catalog)
assert not ok_orphan and msg_orphan == "referential_integrity_failed"
assert catalog["live"] is None

# Clean full replay from immutable raw_events
ok_live, msg_live = build_and_publish_bundle(raw_events, dim_customers, catalog)
assert ok_live and msg_live == "published"

result = catalog["live"]["fct_orders"]
""",
                "expected_output": pd.DataFrame({
                    "event_id": ["E1", "E2", "E3", "E4"],
                    "customer_id": [10, 20, 10, 30],
                    "segment": ["enterprise", "smb", "enterprise", "enterprise"],
                    "net_amount": [110.0, 220.0, 55.0, 96.0],
                }),
                "big_o_explanation": "**Time:** O(N + C + N log N) for hash join, audit, and deterministic sort. **Space:** O(N + C) staging snapshot.",
                "follow_up_probes": [
                    "In Snowflake or Postgres, how do you perform a zero-downtime Blue-Green swap across an entire schema (`ALTER SCHEMA prod SWAP WITH staging`)?",
                    "How do you handle GDPR right-to-be-forgotten deletes when your raw layer is immutable (e.g., crypto-shredding per user key)?",
                ],
            },
        ],
    }
