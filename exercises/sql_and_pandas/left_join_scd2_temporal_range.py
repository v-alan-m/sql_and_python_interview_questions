import pandas as pd


def get_exercise():
    orders_s1 = pd.DataFrame({
        "order_id": [1, 2, 3, 4],
        "customer_id": [10, 10, 10, 20],
        "ordered_at": [
            "2026-01-15 10:00:00",
            "2026-02-01 00:00:00",  # Exact boundary: equals v1 valid_to AND v2 valid_from!
            "2026-02-20 14:30:00",  # Matches current open-ended row (valid_to IS NULL)
            "2026-02-10 09:00:00",  # Unmatched customer (no history row)
        ],
        "amount": [100.0, 250.0, 300.0, 50.0],
    })
    history_s1 = pd.DataFrame({
        "customer_id": [10, 10],
        "tier": ["silver", "gold"],
        "valid_from": ["2026-01-01 00:00:00", "2026-02-01 00:00:00"],
        "valid_to": ["2026-02-01 00:00:00", None],
    })

    orders_s2 = pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5],
        "customer_id": [10, 10, 20, 30, 10],
        "ordered_at": [
            "2025-12-20 12:00:00",  # Before 2026-01-01 (filtered out by left-table WHERE)
            "2026-01-15 10:00:00",  # Enterprise silver
            "2026-02-05 11:00:00",  # SMB customer -> must still appear as 'unknown'
            "2026-02-10 09:00:00",  # No dimension row -> 'unknown'
            "2026-02-01 00:00:00",  # Exact boundary -> Enterprise gold (not silver!)
        ],
        "amount": [999.0, 100.0, 80.0, 40.0, 250.0],
    })
    history_s2 = pd.DataFrame({
        "customer_id": [10, 10, 20],
        "segment": ["enterprise", "enterprise", "smb"],
        "tier": ["silver", "gold", "platinum"],
        "valid_from": ["2026-01-01 00:00:00", "2026-02-01 00:00:00", "2026-01-01 00:00:00"],
        "valid_to": ["2026-02-01 00:00:00", None, None],
    })

    orders_s3 = pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5],
        "customer_id": [10.0, None, 10.0, None, 20.0],  # Guest checkouts have NULL customer_id
        "ordered_at": [
            "2026-01-15 10:00:00",
            "2026-01-18 15:00:00",
            "2026-02-01 00:00:00",
            "2026-02-12 08:00:00",
            "2026-02-15 16:00:00",
        ],
        "amount": [100.0, 60.0, 250.0, 45.0, 80.0],
    })
    history_s3 = pd.DataFrame({
        "customer_id": [10.0, 10.0, 20.0],
        "segment": ["enterprise", "enterprise", "smb"],
        "tier": ["silver", "gold", "platinum"],
        "valid_from": ["2026-01-01 00:00:00", "2026-02-01 00:00:00", "2026-01-01 00:00:00"],
        "valid_to": ["2026-02-01 00:00:00", None, None],
    })

    return {
        "levels": ["senior"],
        "tags": [
            "left-join",
            "joins",
            "scd-type-2",
            "temporal-join",
            "predicate-pushdown",
            "data-skew",
            "null-handling",
            "sql",
            "pandas",
        ],
        "title": "Senior LEFT JOIN: SCD Type 2 Temporal Range, Pushdown & Skew",
        "subtitle": "Half-Open Intervals [valid_from, valid_to), NULL valid_to, Predicate Pushdown & NULL-Key Skew",
        "description": (
            "Enrich `fct_orders` with historical customer tiers from an **SCD Type 2** dimension "
            "(`dim_customers_history`) while preserving every order, preventing boundary double-counting "
            "from `BETWEEN`, pushing non-join filters down cleanly, and handling guest checkouts (`customer_id IS NULL`) "
            "without grain explosion or hash-shuffle skew."
        ),
        "difficulty_level": "senior",
        "source_inspiration": "Senior/Staff DE SQL & Optimizer Round · Stripe, Airbnb, Snowflake, dbt",
        "data": orders_s1,
        "table_name": "fct_orders",
        "extra_tables": {"dim_customers_history": history_s1},
        "allowed_modes": ["SQL", "Python"],
        "hint_python": (
            "Left-merge `fct_orders` with `dim_customers_history` on `customer_id`, keep rows where "
            "`ordered_at >= valid_from` AND (`ordered_at < valid_to` OR `valid_to.isna()`), then left-join "
            "that matched subset back onto `fct_orders` so unmatched orders survive with `'unknown'`."
        ),
        "hint_sql": (
            "Use a half-open interval inside the `LEFT JOIN ... ON` clause: "
            "`o.ordered_at >= h.valid_from AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)` "
            "— never `BETWEEN`!"
        ),
        "solution_python": """\
merged = fct_orders.merge(dim_customers_history, on="customer_id", how="inner")
valid_match = merged[
    (merged["ordered_at"] >= merged["valid_from"])
    & (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))
][["order_id", "tier"]]

result = fct_orders.merge(valid_match, on="order_id", how="left")
result["historical_tier"] = result["tier"].fillna("unknown")
result = (
    result[["order_id", "ordered_at", "amount", "historical_tier"]]
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
        "solution_sql": """\
SELECT
    o.order_id,
    o.ordered_at,
    o.amount,
    COALESCE(h.tier, 'unknown') AS historical_tier
FROM fct_orders o
LEFT JOIN dim_customers_history h
    ON o.customer_id = h.customer_id
   AND o.ordered_at >= h.valid_from
   AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)
ORDER BY o.order_id;
""",
        "deep_dive": (
            "**Why SCD Type 2 Temporal `LEFT JOIN`s Separate Senior Candidates:**\n"
            "1. **Why `BETWEEN valid_from AND valid_to` breaks twice:**\n"
            "   - `BETWEEN` is inclusive on both ends: an order arriving at `2026-02-01 00:00:00` matches *both* the closing row (`valid_to = 2026-02-01`) "
            "and the opening row (`valid_from = 2026-02-01`), silently duplicating revenue!\n"
            "   - Active SCD2 rows typically store `valid_to = NULL`, and `ordered_at BETWEEN valid_from AND NULL` evaluates to `UNKNOWN`, dropping all current-tier matches.\n"
            "   - **Fix:** Always use half-open intervals `[valid_from, valid_to)`: `o.ordered_at >= h.valid_from AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)`.\n"
            "2. **Optimizer Predicate Pushdown:** Left-table filters in `WHERE` (`o.ordered_at >= '2026-01-01'`) push down before the join. "
            "Right-table single-column filters (`segment = 'enterprise'`) belong in a pre-filtered CTE or `ON` clause so they prune the dimension scan early without converting `LEFT JOIN` into `INNER JOIN`. "
            "Also note that wrapping `COALESCE(h.valid_to, TIMESTAMP '9999-12-31')` can block index/partition pruning in engines like Postgres—always verify with `EXPLAIN ANALYZE`.\n"
            "3. **NULL-Key Hash-Shuffle Skew:** If 15% of 500M orders are guest checkouts (`customer_id IS NULL`), naive hash-shuffling on `customer_id` "
            "sends every `NULL` row to a single partition/worker (causing OOM/stragglers) even though `NULL = NULL` never matches. Separate null-key rows before joining (or rely on AQE/null-pruning) and enforce `unique` + `not_null` tests on `order_id` in CI."
        ),
        "big_o_explanation": (
            "**Time:** O(O · V_avg) where V_avg is average SCD2 versions per customer (O(O + H) with equality hash on `customer_id` + narrow version history, or O(O log H) with interval/ASOF join).\n"
            "**Space:** O(H) for the filtered dimension build side."
        ),
        "mcq_questions": [
            {
                "question": "Why does writing `o.ordered_at BETWEEN h.valid_from AND h.valid_to` break an SCD Type 2 `LEFT JOIN` in two distinct ways?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "`BETWEEN` does not support timestamp columns in standard SQL", "is_correct": False},
                    {"label": "B", "text": "`BETWEEN` is inclusive on both ends (duplicating orders landing on exact boundary timestamps) and evaluates to UNKNOWN when current rows have `valid_to IS NULL`", "is_correct": True},
                    {"label": "C", "text": "`BETWEEN` automatically converts a `LEFT JOIN` into a `FULL OUTER JOIN`", "is_correct": False},
                    {"label": "D", "text": "`BETWEEN` ignores `valid_from` and only checks `valid_to`", "is_correct": False},
                ],
                "explanation": (
                    "Adjacent SCD2 intervals share their boundary timestamp (`v1.valid_to == v2.valid_from`). Because `BETWEEN` is `>= AND <=`, "
                    "an order on that exact timestamp matches both versions and doubles revenue. Simultaneously, open-ended active records with `valid_to IS NULL` "
                    "fail `<= NULL` (UNKNOWN), silently unmatching every current customer."
                ),
            },
            {
                "question": "You want to preserve ALL 2026 orders (`o.ordered_at >= '2026-01-01'`) while only enriching `'enterprise'` segment history (`h.segment = 'enterprise'`). Where should each filter live, and what is the caveat with `COALESCE(h.valid_to, '9999-12-31')`?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Put both filters in `WHERE`; `COALESCE` always makes Postgres B-tree indexes faster", "is_correct": False},
                    {"label": "B", "text": "Put `o.ordered_at >= '2026-01-01'` in `WHERE` (pushes down to left scan) and `h.segment = 'enterprise'` in a right-table CTE or `ON`; note `COALESCE(h.valid_to, ...)` can block index/partition pruning in some optimizers", "is_correct": True},
                    {"label": "C", "text": "Put `o.ordered_at >= '2026-01-01'` in `ON` so non-2026 orders are deleted", "is_correct": False},
                    {"label": "D", "text": "Never filter CTEs because SQL engines materialize every CTE to disk first", "is_correct": False},
                ],
                "explanation": (
                    "Left-table predicates belong in `WHERE` (pushing down before the join without altering LEFT semantics), while right-table predicates belong "
                    "in a pre-filtered CTE or `ON` so non-enterprise orders still survive as `'unknown'`. Wrapping a column in a function like `COALESCE(h.valid_to, ...)` "
                    "makes the predicate non-sargable in databases like Postgres (without an expression index), so check `EXPLAIN ANALYZE`."
                ),
            },
            {
                "question": "In a distributed Spark/Trino join over 500M orders where 15% are guest checkouts (`customer_id IS NULL`), why can a naive `LEFT JOIN` cause an executor OOM/straggler—and how do you guard against both skew and overlapping SCD2 intervals?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "All `NULL` keys hash to the same shuffle partition on one worker even though `NULL = NULL` never matches; isolate/bypass `customer_id IS NULL` rows before the join and enforce `unique` + `not_null` dbt tests on `order_id`", "is_correct": True},
                    {"label": "B", "text": "`NULL = NULL` matches every dimension row and creates a full table cross-join", "is_correct": False},
                    {"label": "C", "text": "Guest checkouts are automatically dropped by `LEFT JOIN` unless you use `COALESCE`", "is_correct": False},
                    {"label": "D", "text": "Converting `LEFT JOIN` to `RIGHT JOIN` eliminates hash shuffling", "is_correct": False},
                ],
                "explanation": (
                    "Although SQL `NULL = NULL` never matches, distributed engines without null-aware skew optimization hash every `NULL` key to a single "
                    "reducer partition, overloading one node. Routing `customer_id IS NULL` rows around the join (and `UNION ALL`ing them back) eliminates the skew, "
                    "while CI `unique` + `not_null` tests on `order_id` immediately catch overlapping SCD2 intervals."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Half-Open SCD Type 2 Temporal LEFT JOIN",
                "scenario": (
                    "Enrich every row in `fct_orders` with the customer's point-in-time `tier` (`historical_tier`, defaulting to `'unknown'`) "
                    "from `dim_customers_history`.\n"
                    "Notice two classic traps in the data:\n"
                    "- `order_id=2` occurs at `'2026-02-01 00:00:00'` — the exact boundary where `silver` ends (`valid_to`) and `gold` begins (`valid_from`). It must match **`gold` only** (zero duplication).\n"
                    "- `order_id=3` occurs while the `gold` row is still active (`valid_to IS NULL`).\n"
                    "- `order_id=4` belongs to unmatched `customer_id=20` and must survive with `'unknown'`.\n"
                    "Return `order_id`, `ordered_at`, `amount`, `historical_tier`, sorted by `order_id`."
                ),
                "hint": "Use `o.ordered_at >= h.valid_from AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)` inside the `ON` clause.",
                "data": orders_s1,
                "table_name": "fct_orders",
                "extra_tables": {"dim_customers_history": history_s1},
                "evaluation_criteria": [
                    "Uses strict half-open `[valid_from, valid_to)` bounds so boundary `order_id=2` matches `'gold'` only",
                    "Handles open-ended `valid_to IS NULL` rows properly (`order_id=3` -> `'gold'`)",
                    "Preserves unmatched `order_id=4` with `COALESCE(..., 'unknown')`",
                ],
                "solution_code": """\
merged = fct_orders.merge(dim_customers_history, on="customer_id", how="inner")
valid_match = merged[
    (merged["ordered_at"] >= merged["valid_from"])
    & (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))
][["order_id", "tier"]]

result = fct_orders.merge(valid_match, on="order_id", how="left")
result["historical_tier"] = result["tier"].fillna("unknown")
result = (
    result[["order_id", "ordered_at", "amount", "historical_tier"]]
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
SELECT
    o.order_id,
    o.ordered_at,
    o.amount,
    COALESCE(h.tier, 'unknown') AS historical_tier
FROM fct_orders o
LEFT JOIN dim_customers_history h
    ON o.customer_id = h.customer_id
   AND o.ordered_at >= h.valid_from
   AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)
ORDER BY o.order_id;
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 3, 4],
                    "ordered_at": [
                        "2026-01-15 10:00:00",
                        "2026-02-01 00:00:00",
                        "2026-02-20 14:30:00",
                        "2026-02-10 09:00:00",
                    ],
                    "amount": [100.0, 250.0, 300.0, 50.0],
                    "historical_tier": ["silver", "gold", "gold", "unknown"],
                }),
                "big_o_explanation": "**Time:** O(O · V_avg + O log O). **Space:** O(O + H).",
                "follow_up_probes": [
                    "What happens if an upstream SCD2 pipeline accidentally produces two overlapping intervals for the same `customer_id`? How do you catch it in CI?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Early Right-Table Pruning & Left-Table Pushdown",
                "scenario": (
                    "Now filter to **2026 orders only** (`ordered_at >= '2026-01-01 00:00:00'`) and enrich them strictly with "
                    "**`'enterprise'`** segment history (`historical_enterprise_tier`, defaulting to `'unknown'` for non-enterprise "
                    "or unmatched customers). Notice `order_id=1` is from December 2025 (must be excluded), while `order_id=3` is an `'smb'` "
                    "customer in 2026 (must remain in the output with `'unknown'`). "
                    "Return `order_id`, `ordered_at`, `amount`, `historical_enterprise_tier`, sorted by `order_id`."
                ),
                "hint": "Filter `dim_customers_history` to `segment = 'enterprise'` in a CTE (or Pandas slice) BEFORE the `LEFT JOIN`, and keep `ordered_at >= '2026-01-01 00:00:00'` in the left-table `WHERE`.",
                "data": orders_s2,
                "table_name": "fct_orders",
                "extra_tables": {"dim_customers_history": history_s2},
                "evaluation_criteria": [
                    "Pushes left-table filter (`ordered_at >= '2026-01-01 00:00:00'`) cleanly via `WHERE` (drops `order_id=1`)",
                    "Filters right table (`segment = 'enterprise'`) before/inside the join so `'smb'` `order_id=3` stays with `'unknown'`",
                    "Preserves half-open boundary accuracy on `order_id=5` (`'gold'`)",
                ],
                "solution_code": """\
orders_2026 = fct_orders[fct_orders["ordered_at"] >= "2026-01-01 00:00:00"].copy()
ent_history = dim_customers_history[dim_customers_history["segment"] == "enterprise"]

merged = orders_2026.merge(ent_history, on="customer_id", how="inner")
valid_match = merged[
    (merged["ordered_at"] >= merged["valid_from"])
    & (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))
][["order_id", "tier"]]

result = orders_2026.merge(valid_match, on="order_id", how="left")
result["historical_enterprise_tier"] = result["tier"].fillna("unknown")
result = (
    result[["order_id", "ordered_at", "amount", "historical_enterprise_tier"]]
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH active_segment_history AS (
    SELECT customer_id, tier, valid_from, valid_to
    FROM dim_customers_history
    WHERE segment = 'enterprise'
)
SELECT
    o.order_id,
    o.ordered_at,
    o.amount,
    COALESCE(h.tier, 'unknown') AS historical_enterprise_tier
FROM fct_orders o
LEFT JOIN active_segment_history h
    ON o.customer_id = h.customer_id
   AND o.ordered_at >= h.valid_from
   AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)
WHERE o.ordered_at >= '2026-01-01 00:00:00'
ORDER BY o.order_id;
""",
                "expected_output": pd.DataFrame({
                    "order_id": [2, 3, 4, 5],
                    "ordered_at": [
                        "2026-01-15 10:00:00",
                        "2026-02-05 11:00:00",
                        "2026-02-10 09:00:00",
                        "2026-02-01 00:00:00",
                    ],
                    "amount": [100.0, 80.0, 40.0, 250.0],
                    "historical_enterprise_tier": ["silver", "unknown", "unknown", "gold"],
                }),
                "big_o_explanation": "**Time:** O(O_2026 · V_ent) — early filtering shrinks both probe and build sides before the range join. **Space:** O(H_ent).",
                "follow_up_probes": [
                    "Why might `COALESCE(h.valid_to, TIMESTAMP '9999-12-31')` prevent Postgres from using a B-tree or partition index on `valid_to`?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Guest Checkout NULL-Key Skew Isolation & Grain Guard",
                "scenario": (
                    "15% of production orders are guest checkouts (`customer_id IS NULL`, here `order_id=2` and `order_id=4`). "
                    "To prevent distributed hash-shuffle skew on `NULL` join keys, explicitly split `fct_orders` into:\n"
                    "1. Known-customer orders (`customer_id IS NOT NULL`) -> run the half-open SCD2 `'enterprise'` `LEFT JOIN`.\n"
                    "2. Guest orders (`customer_id IS NULL`) -> bypass the join completely and assign `historical_enterprise_tier = 'unknown'`.\n"
                    "Recombine both sets (`UNION ALL` / `pd.concat`) and return `order_id`, `ordered_at`, `amount`, `historical_enterprise_tier` "
                    "sorted by `order_id`. Verify grain parity (`len(result) == len(fct_orders)` and unique `order_id`s)."
                ),
                "hint": "Split into `known_orders` (`customer_id IS NOT NULL`) and `guest_orders` (`customer_id IS NULL`), join only `known_orders`, then `UNION ALL` / `pd.concat`.",
                "data": orders_s3,
                "table_name": "fct_orders",
                "extra_tables": {"dim_customers_history": history_s3},
                "evaluation_criteria": [
                    "Isolates `customer_id IS NULL` guest orders so they never enter the hash-shuffle join",
                    "Preserves 1:1 row grain across known, guest, boundary, and non-enterprise rows",
                    "Produces identical logical results to a standard LEFT JOIN with zero NULL-partition skew",
                ],
                "solution_code": """\
ent_history = dim_customers_history[dim_customers_history["segment"] == "enterprise"]

guest_orders = fct_orders[fct_orders["customer_id"].isna()][
    ["order_id", "ordered_at", "amount"]
].copy()
guest_orders["historical_enterprise_tier"] = "unknown"

known_orders = fct_orders[fct_orders["customer_id"].notna()].copy()
merged = known_orders.merge(ent_history, on="customer_id", how="inner")
valid_match = merged[
    (merged["ordered_at"] >= merged["valid_from"])
    & (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))
][["order_id", "tier"]]

known_enriched = known_orders.merge(valid_match, on="order_id", how="left")
known_enriched["historical_enterprise_tier"] = known_enriched["tier"].fillna("unknown")
known_enriched = known_enriched[["order_id", "ordered_at", "amount", "historical_enterprise_tier"]]

result = (
    pd.concat([known_enriched, guest_orders], ignore_index=True)
    .sort_values("order_id")
    .reset_index(drop=True)
)
assert len(result) == len(fct_orders)
assert result["order_id"].is_unique
""",
                "solution_sql": """\
WITH active_segment_history AS (
    SELECT customer_id, tier, valid_from, valid_to
    FROM dim_customers_history
    WHERE segment = 'enterprise'
),
known_enriched AS (
    SELECT
        o.order_id,
        o.ordered_at,
        o.amount,
        COALESCE(h.tier, 'unknown') AS historical_enterprise_tier
    FROM fct_orders o
    LEFT JOIN active_segment_history h
        ON o.customer_id = h.customer_id
       AND o.ordered_at >= h.valid_from
       AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)
    WHERE o.customer_id IS NOT NULL
),
guest_orders AS (
    SELECT
        order_id,
        ordered_at,
        amount,
        'unknown' AS historical_enterprise_tier
    FROM fct_orders
    WHERE customer_id IS NULL
)
SELECT order_id, ordered_at, amount, historical_enterprise_tier FROM known_enriched
UNION ALL
SELECT order_id, ordered_at, amount, historical_enterprise_tier FROM guest_orders
ORDER BY order_id;
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 3, 4, 5],
                    "ordered_at": [
                        "2026-01-15 10:00:00",
                        "2026-01-18 15:00:00",
                        "2026-02-01 00:00:00",
                        "2026-02-12 08:00:00",
                        "2026-02-15 16:00:00",
                    ],
                    "amount": [100.0, 60.0, 250.0, 45.0, 80.0],
                    "historical_enterprise_tier": ["silver", "unknown", "gold", "unknown", "unknown"],
                }),
                "big_o_explanation": "**Time:** O(O_known · V_ent + O_guest) with zero hot-partition skew on `NULL` keys. **Space:** O(H_ent + O).",
                "follow_up_probes": [
                    "How does Spark Adaptive Query Execution (AQE) handle skew joins automatically, and when is explicit NULL-key splitting still cleaner?",
                    "What dbt tests would you attach to this mart (`unique`, `not_null`, `dbt_utils.equal_rowcount`) to guarantee grain preservation in CI?",
                ],
            },
        ],
    }
