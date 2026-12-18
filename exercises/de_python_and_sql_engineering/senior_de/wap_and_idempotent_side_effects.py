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
                    "**Why B is correct:** An idempotency key only deduplicates retries when the same logical payout produces the exact same key across attempts; calling `uuid.uuid4()` inside the worker mints a brand-new random value on every retry, so Stripe treats it as a new charge.\n"
                    "- **A — Wrong:** Stripe explicitly accepts standard 36-character UUID strings (up to 255 characters) in `Idempotency-Key` headers.\n"
                    "- **C — Wrong:** `uuid4()` generates a cryptographically random UUID on every call rather than a deterministic value.\n"
                    "- **D — Wrong:** HTTP retry logic preserves caller-provided headers; the bug is regenerating a different header value each attempt."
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
                    "**Why B is correct:** WAP builds and audits all tables in an isolated staging schema or Iceberg branch and atomically swaps them into production only when every check passes, so BI tools never read half-refreshed DAGs or failing quality outputs.\n"
                    "- **A — Wrong:** WAP is a publish/isolation workflow pattern and has no effect on Parquet compression ratios.\n"
                    "- **C — Wrong:** WAP relies on uniqueness and referential-integrity audits over keys rather than eliminating primary keys.\n"
                    "- **D — Wrong:** WAP operates on batch table snapshots/branches and does not turn batch pipelines into Kafka streams."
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
                    "**Why B is correct:** Keeping an immutable, append-only raw layer preserves every historical source payload so downstream logic bugs can be fixed and replayed deterministically (`--full-refresh`) without permanent data loss.\n"
                    "- **A — Wrong:** Append-only raw tables in object storage or warehouses are routinely queried by SQL engines to build downstream models.\n"
                    "- **C — Wrong:** Storing immutable raw data still incurs object-storage costs, though raw storage is cheap compared to unrecoverable data loss.\n"
                    "- **D — Wrong:** In-place updates in Iceberg require copy-on-write rewrites or merge-on-read delete files and are slower than append-only writes while destroying history."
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
                "full_explanation": r"""
#### 1. Imports

**`import hashlib`**
- `import hashlib` — loads Python's standard-library cryptographic hashing module providing deterministic digest algorithms such as SHA-256.

#### 2. Deterministic Key Builder: `build_idempotency_key`

**`def build_idempotency_key(payout_id: str, billing_cycle: str, amount_cents: int) -> str:`**
- `def` — declares a pure helper function that derives a stable idempotency key from natural business fields (never random `uuid4()`).
- `payout_id: str, billing_cycle: str, amount_cents: int` — typed parameters representing the immutable business identity of one payout (`int` cents avoids floating-point formatting drift).
- `-> str` — return type annotation indicating a hexadecimal string digest; `:` opens the body.

**`payload = f"{payout_id}:{billing_cycle}:{amount_cents}"`**
- `payload =` — binds the canonical string representation to a local variable.
- `f"{payout_id}:{billing_cycle}:{amount_cents}"` — f-string concatenating all three fields separated by `:` delimiters so identical business payouts always produce the exact same string across retries.

**`return hashlib.sha256(payload.encode("utf-8")).hexdigest()`**
- `payload.encode("utf-8")` — converts the Python Unicode `str` into deterministic UTF-8 `bytes` required by `hashlib`.
- `hashlib.sha256(...)` — computes the 256-bit SHA-256 hash object over those bytes.
- `.hexdigest()` — renders the binary digest as a fixed-length 64-character lowercase hexadecimal string safe for HTTP `Idempotency-Key` headers; `return` hands it back.

#### 3. Idempotent API Simulator: `FakePayoutAPI`

**`class FakePayoutAPI:`**
- `class FakePayoutAPI:` — defines an in-memory test double mimicking a payment provider (like Stripe) that enforces server-side idempotency keys.

**`def __init__(self):`**
- `def __init__(self):` — constructor method executed automatically when `FakePayoutAPI()` is instantiated; `self` refers to the new instance.

**`self.processed_keys = set()`**
- `self.processed_keys = set()` — initializes an empty hash `set` on the instance for O(1) membership lookups of previously processed idempotency keys.

**`self.ledger = []`**
- `self.ledger = []` — initializes an empty `list` recording every payout actually executed (must remain free of duplicates across retries).

**`def send_payout(self, idempotency_key: str, payout_id: str, amount_cents: int) -> str:`**
- `def send_payout(...)` — instance method simulating one external payout API call.
- `idempotency_key: str, payout_id: str, amount_cents: int` — typed arguments for the deduplication header and payout details.
- `-> str` — returns a status string (`"created"` or `"duplicate_ignored"`).

**`if idempotency_key in self.processed_keys:`**
- `if ... in self.processed_keys:` — O(1) hash-set check testing whether this exact logical payout was already processed in an earlier attempt.

**`return "duplicate_ignored"`**
- `return "duplicate_ignored"` — short-circuits immediately without appending to `self.ledger`, preventing double charges on retry.

**`self.processed_keys.add(idempotency_key)`**
- `self.processed_keys.add(idempotency_key)` — records the new key in the deduplication registry so any subsequent retry with the same key will be ignored.

**`self.ledger.append({ "payout_id": payout_id, "amount_cents": amount_cents, "idempotency_key": idempotency_key })`**
- `self.ledger.append({ ... })` — commits the payout entry as a dictionary containing `"payout_id"`, `"amount_cents"`, and `"idempotency_key"` to the payment ledger.

**`return "created"`**
- `return "created"` — signals to the caller that a brand-new payout was executed.

#### 4. Batch Dispatcher: `dispatch_payouts`

**`def dispatch_payouts(api: FakePayoutAPI, payouts: list[dict]) -> list[str]:`**
- `def dispatch_payouts(...)` — orchestrates sending an entire batch of payout records to the injected `api` client.
- `api: FakePayoutAPI` — injected API client instance (enables testing without real network calls).
- `payouts: list[dict]` — list of raw payout dictionaries; `-> list[str]` documents the returned list of per-payout status strings.

**`statuses = []`**
- `statuses = []` — initializes an accumulator list capturing each API response status in order.

**`for p in payouts:`**
- `for p in payouts:` — iterates sequentially over each payout dictionary `p` in the batch.

**`key = build_idempotency_key(p["payout_id"], p["billing_cycle"], p["amount_cents"])`**
- `p["payout_id"]`, `p["billing_cycle"]`, `p["amount_cents"]` — extracts the three natural business identifiers from `p`.
- `key = build_idempotency_key(...)` — computes the deterministic SHA-256 key for this payout.

**`statuses.append(api.send_payout(key, p["payout_id"], p["amount_cents"]))`**
- `api.send_payout(...)` — submits the payout along with its deterministic `key` to the API client.
- `statuses.append(...)` — stores the returned `"created"` or `"duplicate_ignored"` status.

**`return statuses`**
- `return statuses` — returns the collected list of statuses for the batch run.

#### 5. Retry Simulation, Assertions & Result Assembly

**`api = FakePayoutAPI()`**
- `api = FakePayoutAPI()` — instantiates a fresh stateful fake payment API with an empty key set and ledger.

**`first_statuses = dispatch_payouts(api, payouts_batch)`**
- `first_statuses =` — captures the response statuses from the initial batch dispatch.

**`second_statuses = dispatch_payouts(api, payouts_batch)`**
- `second_statuses =` — replays the exact same `payouts_batch` against the same `api` instance, simulating a full job retry after a crash or timeout.

**`assert first_statuses == ["created", "created"]`**
- `assert` — verifies that both payouts in `payouts_batch` were executed on the initial run.

**`assert second_statuses == ["duplicate_ignored", "duplicate_ignored"]`**
- `assert` — verifies that retrying the exact same batch produced identical SHA-256 keys and skipped both duplicate charges.

**`assert len(api.ledger) == 2`**
- `assert len(api.ledger) == 2` — confirms the ledger still holds exactly 2 committed payouts after 2 full batch runs.

**`result = pd.DataFrame(api.ledger).sort_values("payout_id").reset_index(drop=True)`**
- `pd.DataFrame(api.ledger)` — converts the committed ledger dicts into a DataFrame (`payout_id`, `amount_cents`, `idempotency_key`).
- `.sort_values("payout_id").reset_index(drop=True)` — sorts deterministically by `"payout_id"` and resets the index to `0..1`.
- `result =` — binds the verified ledger DataFrame to `result`.

#### Putting It Together
On the first `dispatch_payouts` call, `P-100` (`"P-100:2026-03:15000"`) and `P-101` (`"P-101:2026-03:4250"`) are hashed into deterministic SHA-256 hex keys, added to `api.processed_keys`, appended to `api.ledger`, and return `["created", "created"]`. On the second call simulating a retry, `build_idempotency_key` regenerates the exact same two hashes, `send_payout` hits `idempotency_key in self.processed_keys` for both, returns `["duplicate_ignored", "duplicate_ignored"]`, and leaves `api.ledger` untouched with 2 rows that become `result`.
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
                "full_explanation": r"""
#### 1. Staging Audit Function: `audit_staging`

**`def audit_staging(staging_df, live_df, min_row_ratio=0.8):`**
- `def` — declares the read-only quality gate that inspects a candidate table before any production state can change.
- `staging_df` — newly built candidate DataFrame waiting to be published.
- `live_df` — current production DataFrame used as the baseline for row-count anomaly detection.
- `min_row_ratio=0.8` — optional threshold defaulting to `0.8` (requiring staging to have at least 80% of live's row count).

**`errors = []`**
- `errors = []` — initializes a list collecting **all** failing audit codes rather than short-circuiting on the first failure, so operators see every defect in one run.

**`if staging_df["order_id"].isna().any():`**
- `staging_df["order_id"].isna()` — produces a boolean Series marking every `NaN`/`None` entry in the primary key column.
- `.any()` — collapses the Series to `True` if at least one null primary key exists.

**`errors.append("null_order_id")`**
- `errors.append("null_order_id")` — records the null-primary-key violation code in `errors`.

**`if not staging_df["order_id"].is_unique:`**
- `staging_df["order_id"].is_unique` — Pandas Series property returning `True` only when every value in `"order_id"` appears once.
- `if not ...:` — triggers whenever duplicate primary keys exist (such as `[1, 1]` in `bad_staging`).

**`errors.append("duplicate_order_id")`**
- `errors.append("duplicate_order_id")` — records the uniqueness violation code.

**`if len(staging_df) < len(live_df) * min_row_ratio:`**
- `len(staging_df)` — row count of the candidate staging table.
- `len(live_df) * min_row_ratio` — minimum acceptable row count relative to current production (e.g., `4 * 0.8 = 3.2`).
- `<` — detects catastrophic silent data drops where upstream ingestion truncated rows.

**`errors.append("row_count_drop")`**
- `errors.append("row_count_drop")` — records the row-count anomaly failure.

**`return errors`**
- `return errors` — returns the list of error codes (empty `[]` means every audit passed).

#### 2. Atomic Publish Gate: `wap_publish`

**`def wap_publish(staging_df, prod_state, min_row_ratio=0.8):`**
- `def` — declares the Write-Audit-Publish coordinator wrapping `audit_staging` and the atomic production pointer swap.
- `staging_df` — candidate DataFrame to audit and potentially promote.
- `prod_state` — mutable catalog dict holding `{"live": DataFrame, "version": int}`.
- `min_row_ratio=0.8` — forwarded down to `audit_staging`.

**`errors = audit_staging(staging_df, prod_state["live"], min_row_ratio=min_row_ratio)`**
- `prod_state["live"]` — reads the currently published production DataFrame without modifying it.
- `audit_staging(...)` — runs all quality checks against `staging_df` first and stores any failure codes in `errors`.

**`if errors:`**
- `if errors:` — checks truthiness of the `errors` list (non-empty list is truthy, indicating at least one audit failed).

**`return False, errors`**
- `return False, errors` — aborts publication immediately and returns a 2-tuple `(False, errors)` while leaving `prod_state["live"]` and `prod_state["version"]` completely untouched.

**`prod_state["live"] = staging_df.copy().reset_index(drop=True)`**
- `staging_df.copy().reset_index(drop=True)` — creates a clean, detached copy of the validated staging table with a normalized `0..N-1` index.
- `prod_state["live"] =` — atomically swaps the live production pointer to the new snapshot only after all audits have succeeded.

**`prod_state["version"] += 1`**
- `+= 1` — increments the published snapshot version counter to reflect the successful promotion.

**`return True, []`**
- `return True, []` — returns `(True, [])` confirming publication succeeded with zero errors.

#### 3. WAP Failure & Success Verification

**`prod_state = {"live": prod_orders.copy(), "version": 1}`**
- `prod_state = { ... }` — initializes the simulated production catalog pointing to a defensive copy of `prod_orders` (4 rows) at version `1`.

**`ok_bad, errs_bad = wap_publish(bad_staging, prod_state)`**
- `ok_bad, errs_bad =` — unpacks the `(success, errors)` tuple returned when attempting to publish `bad_staging`.

**`assert not ok_bad`**
- `assert not ok_bad` — confirms the defective staging table was rejected (`ok_bad is False`).

**`assert "duplicate_order_id" in errs_bad and "row_count_drop" in errs_bad`**
- `in` / `and` — verifies that **both** defects in `bad_staging` (duplicate `order_id=1` and row count `2 < 3.2`) were caught and reported together.

**`assert prod_state["version"] == 1`**
- `assert prod_state["version"] == 1` — guarantees the failed audit did not bump the production version.

**`assert len(prod_state["live"]) == 4`**
- `assert len(prod_state["live"]) == 4` — guarantees BI consumers still see the intact 4-row `prod_orders` snapshot.

**`ok_good, errs_good = wap_publish(good_staging, prod_state)`**
- `ok_good, errs_good =` — attempts to publish the valid 5-row `good_staging` DataFrame.

**`assert ok_good and errs_good == []`**
- `assert ok_good and errs_good == []` — verifies all audits passed and publication succeeded with zero errors.

**`assert prod_state["version"] == 2`**
- `assert prod_state["version"] == 2` — confirms the version counter incremented from `1` to `2`.

**`result = prod_state["live"]`**
- `result = prod_state["live"]` — assigns the newly published live production DataFrame to `result`.

#### Putting It Together
Starting from `prod_orders` (4 rows, `version=1`), the row-count floor is `4 * 0.8 = 3.2`. Submitting `bad_staging` (`order_id=[1, 1]`, 2 rows) fails both uniqueness and row-count checks, returning `(False, ["duplicate_order_id", "row_count_drop"])` while leaving `prod_state["live"]` at 4 rows and `version=1`. Submitting `good_staging` (`order_id=[1, 2, 3, 4, 5]`, 5 unique non-null rows `>= 3.2`) passes every check, swaps `prod_state["live"]` to the 5-row snapshot, bumps `version` to `2`, and assigns that live table to `result`.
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
                "full_explanation": r"""
#### 1. Multi-Model Staging & Atomic Publish Function: `build_and_publish_bundle`

**`def build_and_publish_bundle(raw_events_df, dim_customers_df, catalog):`**
- `def` — declares the Write-Audit-Publish bundle builder that replays immutable raw events and publishes both dimension and fact tables atomically.
- `(raw_events_df, dim_customers_df, catalog)` — accepts the append-only raw events DataFrame, the customer dimension DataFrame, and the mutable `catalog` dict holding the live schema pointer.

**`enriched = raw_events_df.merge(dim_customers_df, on="customer_id", how="left")`**
- `raw_events_df.merge(dim_customers_df, ...)` — joins raw events against customer attributes without mutating either input DataFrame.
- `on="customer_id"` — matches events to their customer record by `"customer_id"`.
- `how="left"` — intentionally retains unmatched (orphaned) events with `segment = NaN` so the downstream referential-integrity audit can explicitly detect and block them (an inner join would silently drop orphans!).
- `enriched =` — binds the intermediate joined DataFrame.

**`enriched["net_amount"] = (enriched["gross_amount"] * (1.0 + enriched["tax_rate"])).round(2)`**
- `1.0 + enriched["tax_rate"]` — applies the fixed v2 tax formula (adding tax instead of the buggy v1 subtraction).
- `enriched["gross_amount"] * (...)` — vectorized multiplication across every replayed row.
- `.round(2)` — rounds every computed net amount to 2 decimal places to eliminate binary float display noise (e.g., `100.0 * 1.1` -> `110.0`).
- `enriched["net_amount"] =` — stores the corrected metric on the staged DataFrame.

**`fct_orders = (`**
- `fct_orders = (` — starts a parenthesized multi-line chain building the clean staged fact table before any audit or publish happens.

**`enriched[["event_id", "customer_id", "segment", "net_amount"]]`**
- `enriched[[...]]` — projects the exact four output columns of `fct_orders`, excluding internal raw columns like `"gross_amount"`, `"tax_rate"`, and `"ingested_at"`.

**`.sort_values("event_id")`**
- `.sort_values("event_id")` — orders fact rows deterministically by ascending `"event_id"`.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — assigns a clean `0..N-1` index; closing `)` completes `fct_orders`.

**`if not fct_orders["event_id"].is_unique:`**
- `fct_orders["event_id"].is_unique` — verifies primary-key uniqueness across all replayed fact events before publication.
- `if not ...:` — triggers if duplicate `"event_id"` values are present.

**`return False, "duplicate_event_id"`**
- `return False, "duplicate_event_id"` — aborts the entire multi-table publish without touching `catalog["live"]`.

**`if fct_orders["segment"].isna().any():`**
- `fct_orders["segment"].isna().any()` — cross-table referential integrity audit: returns `True` if any event's `"customer_id"` failed to match a row in `dim_customers_df` during the left join, leaving `"segment"` as `NaN`.

**`return False, "referential_integrity_failed"`**
- `return False, "referential_integrity_failed"` — rejects the bundle before either `dim_customers` or `fct_orders` reaches production.

**`catalog["live"] = { "dim_customers": dim_customers_df.copy().reset_index(drop=True), "fct_orders": fct_orders }`**
- `catalog["live"] = { ... }` — atomically swaps the single `"live"` pointer to a fresh bundle dictionary containing **both** `"dim_customers"` and `"fct_orders"` in one operation, ensuring BI queries never observe a mismatched pair.
- `dim_customers_df.copy().reset_index(drop=True)` — snapshots a detached, clean-indexed copy of the dimension table alongside the matching `fct_orders`.

**`return True, "published"`**
- `return True, "published"` — reports successful atomic publication of the entire schema bundle.

#### 2. Negative Orphan Test (Referential Integrity Gate)

**`catalog = {"live": None}`**
- `catalog = {"live": None}` — initializes the simulated production catalog with no published snapshot yet.

**`bad_raw = pd.concat([ raw_events, pd.DataFrame([{ "event_id": "E9", "customer_id": 999, "gross_amount": 10.0, "tax_rate": 0.10, "ingested_at": "2026-03-02 03:00:00" }]) ], ignore_index=True)`**
- `pd.DataFrame([{ ... }])` — creates a 1-row DataFrame containing orphaned event `"E9"` whose `customer_id=999` does not exist in `dim_customers`.
- `pd.concat([raw_events, ...], ignore_index=True)` — appends the bad row onto a new copy of `raw_events` (`ignore_index=True` builds a contiguous `0..4` index) without mutating the immutable `raw_events` source.
- `bad_raw =` — binds the corrupted replay fixture.

**`ok_orphan, msg_orphan = build_and_publish_bundle(bad_raw, dim_customers, catalog)`**
- `ok_orphan, msg_orphan =` — attempts to publish the orphaned batch and unpacks the `(success, status_message)` tuple.

**`assert not ok_orphan and msg_orphan == "referential_integrity_failed"`**
- `assert` — verifies that the orphan row failed the referential-integrity audit and returned the exact expected error message.

**`assert catalog["live"] is None`**
- `assert catalog["live"] is None` — identity check proving the failed bundle never partially published `dim_customers` or mutated `catalog["live"]`.

#### 3. Clean Immutable Raw Replay & Result Assembly

**`ok_live, msg_live = build_and_publish_bundle(raw_events, dim_customers, catalog)`**
- `ok_live, msg_live =` — replays the clean, untouched immutable `raw_events` table alongside `dim_customers` through the full WAP bundle pipeline.

**`assert ok_live and msg_live == "published"`**
- `assert` — confirms all audits passed and the multi-table bundle published cleanly.

**`result = catalog["live"]["fct_orders"]`**
- `catalog["live"]["fct_orders"]` — reads the newly published fact table from the live atomic schema bundle.
- `result =` — assigns it to the expected grading variable.

#### Putting It Together
First, appending orphan event `E9` (`customer_id=999`) to `raw_events` produces `segment=NaN` after the left join to `dim_customers` (`10`, `20`, `30`), so `build_and_publish_bundle` returns `(False, "referential_integrity_failed")` and keeps `catalog["live"]` as `None`. Next, replaying the untouched immutable `raw_events` joins `E1` (`10 -> enterprise`, `100.0 * 1.10 = 110.0`), `E2` (`20 -> smb`, `200.0 * 1.10 = 220.0`), `E3` (`10 -> enterprise`, `50.0 * 1.10 = 55.0`), and `E4` (`30 -> enterprise`, `80.0 * 1.20 = 96.0`), passes uniqueness and referential-integrity checks, atomically swaps both tables into `catalog["live"]`, and assigns `fct_orders` to `result`.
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
