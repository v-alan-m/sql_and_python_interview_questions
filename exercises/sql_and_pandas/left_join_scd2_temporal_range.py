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
                    "**Why B is correct:** Adjacent SCD2 versions share the exact boundary timestamp (`v1.valid_to == v2.valid_from`), so inclusive `BETWEEN` (`>= AND <=`) double-matches boundary orders and inflates revenue, while active open-ended rows with `valid_to IS NULL` fail `<= NULL` (`UNKNOWN`) and drop every current-tier match.\n"
                    "- **A — Wrong:** Standard SQL `BETWEEN` fully supports timestamp and date columns; the bugs stem from inclusive endpoints and `NULL` comparisons.\n"
                    "- **C — Wrong:** A `BETWEEN` predicate only controls which rows match and never changes a `LEFT JOIN` into a `FULL OUTER JOIN`.\n"
                    "- **D — Wrong:** `BETWEEN a AND b` checks both bounds (`>= a AND <= b`), never ignoring `valid_from`."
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
                    "**Why B is correct:** Left-table predicates belong in `WHERE` (pushing down cleanly to the fact scan without altering `LEFT JOIN` semantics), right-table filters belong in a pre-filtered CTE or `ON` so non-enterprise orders survive as `'unknown'`, and wrapping `valid_to` in `COALESCE(...)` can prevent sargable index or partition pruning in engines like Postgres.\n"
                    "- **A — Wrong:** Putting `h.segment = 'enterprise'` in `WHERE` turns the `LEFT JOIN` into an `INNER JOIN`, and wrapping an indexed column in `COALESCE` typically disables B-tree index usage rather than accelerating it.\n"
                    "- **C — Wrong:** Placing a left-table filter inside `ON` does not remove non-2026 orders from a `LEFT JOIN`; it merely leaves them unmatched with `NULL` dimension columns.\n"
                    "- **D — Wrong:** Modern SQL optimizers (DuckDB, Snowflake, Postgres 12+, Spark) inline non-recursive CTEs and push predicates cleanly instead of blindly materializing every CTE to disk."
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
                    "**Why A is correct:** Even though `NULL = NULL` never matches in SQL, distributed engines without null-aware skew pruning hash every `NULL` join key to one reducer partition, causing stragglers or OOMs; bypassing `customer_id IS NULL` rows around the join eliminates skew while `unique` + `not_null` CI tests on `order_id` catch overlapping SCD2 intervals.\n"
                    "- **B — Wrong:** In SQL three-valued logic, `NULL = NULL` evaluates to `UNKNOWN`, so `NULL` keys never match dimension rows or form a cross-join.\n"
                    "- **C — Wrong:** `LEFT JOIN` always preserves unmatched left rows (including `NULL`-key guest checkouts) even without `COALESCE`.\n"
                    "- **D — Wrong:** Swapping `LEFT JOIN` to `RIGHT JOIN` still hash-partitions both tables on `customer_id`, leaving the exact same `NULL`-key skew intact."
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
                "full_explanation": r"""
#### 1. Candidate Customer-History Pairing (`inner` Merge)

**`merged = fct_orders.merge(dim_customers_history, on="customer_id", how="inner")`**
- `merged =` — stores candidate `(order, history_version)` pairs for all customers who have at least one SCD2 row.
- `fct_orders.merge(dim_customers_history, ...)` — pairs each order with every historical version belonging to the same customer so temporal bounds can be evaluated vectorized across columns.
- `on="customer_id"` — equality join key linking orders to their customer dimension history.
- `how="inner"` — keeps only orders that have candidate history rows; we intentionally compute valid temporal matches first and re-attach them with a `left` merge later so unmatched orders are not dropped by the temporal filter.

#### 2. Half-Open SCD Type 2 Interval Filtering

**`valid_match = merged[`**
- `valid_match =` — binds the filtered 1-row-per-matched-order lookup table mapping each matched `order_id` to its exact point-in-time `tier`.
- `merged[` — begins boolean row filtering over the candidate pairs.

**`(merged["ordered_at"] >= merged["valid_from"])`**
- `merged["ordered_at"] >= merged["valid_from"]` — inclusive lower bound of the half-open interval `[valid_from, valid_to)`, ensuring an order placed at the exact `valid_from` timestamp matches the newly opened version.
- `(...)` — parentheses isolate the comparison before bitwise `&` evaluation.

**`& (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))`**
- `&` — element-wise logical AND requiring both lower and upper interval bounds to pass.
- `merged["valid_to"].isna()` — returns `True` for the currently active open-ended SCD2 row where `valid_to` is `None`/`NaN`.
- `|` — element-wise logical OR enclosed in outer parentheses so either an open-ended row *or* a strict upper-bound match satisfies the right endpoint.
- `(merged["ordered_at"] < merged["valid_to"])` — strict `<` upper bound (never `<=`); an order landing on the exact closing timestamp `valid_to` fails here and matches only the next version's `>= valid_from`, preventing double-counting.

**`][["order_id", "tier"]]`**
- `]` — closes the boolean row mask.
- `[["order_id", "tier"]]` — projects only the order primary key and resolved historical `tier` as a 2-column DataFrame for clean re-attachment.

#### 3. Re-Attaching Tiers & Filling Unmatched Orders

**`result = fct_orders.merge(valid_match, on="order_id", how="left")`**
- `result =` — binds the enriched fact table at exact `fct_orders` grain.
- `fct_orders.merge(valid_match, ...)` — joins resolved historical tiers back onto every original order.
- `on="order_id"` — aligns by unique order ID so every order row survives exactly once.
- `how="left"` — preserves orders that had no dimension history (such as customer `20`) with `tier = NaN`.

**`result["historical_tier"] = result["tier"].fillna("unknown")`**
- `result["historical_tier"] =` — creates the required output column name.
- `result["tier"].fillna("unknown")` — replaces `NaN` on unmatched orders with the fallback string `"unknown"`.

#### 4. Final Projection & Ordering

**`result = (`**
- `result = (` — reassigns `result` using a parenthesized multi-line method chain.

**`result[["order_id", "ordered_at", "amount", "historical_tier"]]`**
- `result[[...]]` — selects the exact four output columns in schema order, dropping intermediate `customer_id` and `tier`.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — sorts orders in ascending `order_id` order.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — builds a clean `0..N-1` integer index without keeping the old index as a column.

**`)`**
- `)` — closes the parenthesized method chain.

#### Putting It Together
Customer `10` has two SCD2 versions: `silver` for `['2026-01-01 00:00:00', '2026-02-01 00:00:00')` and `gold` for `['2026-02-01 00:00:00', None)`. The inner merge pairs customer `10`'s three orders (`order_id` `1`, `2`, `3`) with both versions (6 candidate rows) while omitting unmatched customer `20` (`order_id=4`). The half-open filter resolves `order_id=1` (`2026-01-15`) to `silver`, `order_id=2` (exact boundary `2026-02-01 00:00:00`) to `gold` only (failing `< valid_to` on `silver`), and `order_id=3` (`2026-02-20`) to `gold` via `valid_to.isna()`. Left-merging `valid_match` back onto `fct_orders` restores `order_id=4` with `NaN`, `.fillna("unknown")` turns it into `"unknown"`, and sorting outputs `[1: silver, 2: gold, 3: gold, 4: unknown]`.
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
                "full_explanation_sql": r"""
#### 1. Source Fact Table & Half-Open Temporal `LEFT JOIN` (`FROM` / `LEFT JOIN ... ON`)

**`FROM fct_orders o`**
- `FROM` — specifies the driving fact table whose 1-row-per-order grain must be preserved.
- `fct_orders o` — fact table of orders aliased as `o`.

**`LEFT JOIN dim_customers_history h`**
- `LEFT JOIN` — retains every order even when no customer history row matches, populating unmatched dimension columns with `NULL`.
- `dim_customers_history h` — SCD Type 2 customer dimension table aliased as `h`.

**`ON o.customer_id = h.customer_id`**
- `ON` — starts the join conditions evaluated per candidate `(order, history)` pair.
- `o.customer_id = h.customer_id` — restricts temporal comparisons to history rows belonging to the order's customer.

**`AND o.ordered_at >= h.valid_from`**
- `AND` — enforces the inclusive start of the SCD2 validity interval inside `ON`.
- `o.ordered_at >= h.valid_from` — allows an order arriving on or after `valid_from` to match that version (including the exact opening timestamp).

**`AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)`**
- `AND` — enforces the upper bound of the half-open interval `[valid_from, valid_to)`.
- `(...)` — parentheses are critical because `AND` binds tighter than `OR`; omitting them would corrupt the entire join condition.
- `o.ordered_at < h.valid_to` — strict `<` comparison prevents boundary double-counting (unlike `BETWEEN`, an order landing exactly at `valid_to` will not match the closing version).
- `OR h.valid_to IS NULL` — allows orders occurring during the currently active open-ended version (where `valid_to` is `NULL`) to match cleanly.

#### 2. Projection & NULL Fallback (`SELECT`)

**`SELECT`**
- `SELECT` — projects the final order-grain schema after the temporal `LEFT JOIN`.

**`o.order_id,`**
- `o.order_id` — unique order primary key from the left fact table.

**`o.ordered_at,`**
- `o.ordered_at` — order timestamp preserved from `fct_orders`.

**`o.amount,`**
- `o.amount` — order monetary amount preserved without duplication.

**`COALESCE(h.tier, 'unknown') AS historical_tier`**
- `COALESCE(h.tier, 'unknown')` — replaces `NULL` tiers on unmatched orders (such as customer `20`) with `'unknown'`.
- `AS historical_tier` — aliases the enriched point-in-time tier column.

#### 3. Deterministic Output Ordering (`ORDER BY`)

**`ORDER BY o.order_id;`**
- `ORDER BY o.order_id` — sorts the enriched orders in ascending `order_id` order; `;` terminates the SQL query.

#### Putting It Together
The query starts with 4 rows in `fct_orders` and probes `dim_customers_history` (2 non-overlapping half-open versions for customer `10`). Order `1` (`2026-01-15`) matches `silver`; order `2` (`2026-02-01 00:00:00`) fails `< h.valid_to` on `silver` and matches only `gold` (`>= h.valid_from` and `h.valid_to IS NULL`), preserving exact 1:1 grain; order `3` (`2026-02-20`) matches open-ended `gold`; and order `4` (customer `20`) finds zero history rows and survives with `h.tier IS NULL`. `COALESCE` maps that `NULL` to `'unknown'`, and `ORDER BY o.order_id` returns 4 rows: `[1: silver, 2: gold, 3: gold, 4: unknown]`.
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
                "full_explanation": r"""
#### 1. Early Left-Table & Right-Table Pruning

**`orders_2026 = fct_orders[fct_orders["ordered_at"] >= "2026-01-01 00:00:00"].copy()`**
- `orders_2026 =` — binds the pre-filtered left-hand fact DataFrame containing only 2026 orders.
- `fct_orders["ordered_at"] >= "2026-01-01 00:00:00"` — pushes the left-table date filter down before any merge, excluding December 2025 orders (like `order_id=1`) early.
- `.copy()` — allocates an independent DataFrame so later column assignments do not trigger Pandas `SettingWithCopyWarning`.

**`ent_history = dim_customers_history[dim_customers_history["segment"] == "enterprise"]`**
- `ent_history =` — binds the pre-filtered right-hand SCD2 dimension DataFrame.
- `dim_customers_history["segment"] == "enterprise"` — prunes non-enterprise segments (such as `'smb'`) *before* the join so `'smb'` orders still survive the later left merge with `'unknown'` instead of being dropped.

#### 2. Candidate Pairing & Half-Open Temporal Filtering

**`merged = orders_2026.merge(ent_history, on="customer_id", how="inner")`**
- `merged =` — holds candidate `(2026_order, enterprise_history_version)` pairs for temporal evaluation.
- `orders_2026.merge(ent_history, on="customer_id", how="inner")` — pairs only filtered 2026 orders with filtered enterprise dimension versions on `customer_id`, shrinking both probe and build inputs prior to range checks.

**`valid_match = merged[`**
- `valid_match =` — stores the resolved `(order_id, tier)` pairs that fall inside their half-open enterprise validity window.
- `merged[` — begins vectorized boolean row filtering over the candidate pairs.

**`(merged["ordered_at"] >= merged["valid_from"])`**
- `merged["ordered_at"] >= merged["valid_from"]` — inclusive lower boundary of `[valid_from, valid_to)`, ensuring orders on an exact version start timestamp match the new version.
- `(...)` — groups the comparison cleanly ahead of bitwise `&`.

**`& (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))`**
- `&` — element-wise logical AND combining the lower-bound and upper-bound checks.
- `merged["valid_to"].isna()` — evaluates `True` for open-ended active enterprise rows where `valid_to` is `None`/`NaN`.
- `|` — element-wise logical OR wrapped in parentheses so either an open-ended version or a strict upper bound qualifies.
- `(merged["ordered_at"] < merged["valid_to"])` — strict `<` upper bound preventing orders on the exact boundary timestamp from matching the expired version as well.

**`][["order_id", "tier"]]`**
- `]` — closes the boolean filter.
- `[["order_id", "tier"]]` — selects only `order_id` and `tier` as a 2-column DataFrame for re-attaching onto `orders_2026`.

#### 3. Re-Attaching Matched Tiers & Backfilling Non-Enterprise Orders

**`result = orders_2026.merge(valid_match, on="order_id", how="left")`**
- `result =` — binds the enriched 2026 orders DataFrame.
- `orders_2026.merge(valid_match, on="order_id", how="left")` — preserves *every* 2026 order (including `'smb'` customer `20` and unmatched customer `30`), leaving `tier` as `NaN` whenever no enterprise history matched.

**`result["historical_enterprise_tier"] = result["tier"].fillna("unknown")`**
- `result["historical_enterprise_tier"] =` — creates the required output tier column.
- `result["tier"].fillna("unknown")` — converts `NaN` tiers for non-enterprise and unmatched customers into `"unknown"`.

#### 4. Final Column Projection & Sorting

**`result = (`**
- `result = (` — starts a parenthesized multi-line reassignment for final formatting.

**`result[["order_id", "ordered_at", "amount", "historical_enterprise_tier"]]`**
- `result[[...]]` — retains only the four required output columns in exact order.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — sorts the output deterministically by `order_id` ascending.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — resets the filtered row index to a contiguous `0..N-1` range and drops the old index.

**`)`**
- `)` — completes the assignment to `result`.

#### Putting It Together
From 5 raw orders in `fct_orders`, `orders_2026` immediately drops `order_id=1` (`2025-12-20`), keeping orders `2, 3, 4, 5`. Independently, `ent_history` drops customer `20`'s `'smb'` row from `dim_customers_history`, leaving only customer `10`'s `'enterprise'` `silver` (`[Jan 1, Feb 1)`) and `gold` (`[Feb 1, None)`) intervals. The inner merge and half-open range filter resolve `order_id=2` (`Jan 15`) to `silver` and boundary `order_id=5` (`Feb 1 00:00:00`) to `gold` only. Left-merging `valid_match` back onto `orders_2026` keeps `'smb'` `order_id=3` and unmatched `order_id=4` with `NaN`, `.fillna("unknown")` maps both to `"unknown"`, and sorting outputs `[2: silver, 3: unknown, 4: unknown, 5: gold]`.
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
                "full_explanation_sql": r"""
#### 1. CTE `active_segment_history` — Early Right-Table Pruning

**`WITH active_segment_history AS (`**
- `WITH` — opens a Common Table Expression (CTE) to prune the dimension table before joining.
- `active_segment_history AS (` — names the filtered dimension view so right-table filtering stays cleanly separated from the outer `WHERE` clause.

**`SELECT customer_id, tier, valid_from, valid_to`**
- `SELECT customer_id, tier, valid_from, valid_to` — projects only the four columns needed for the join key, half-open range check, and output tier, minimizing build-side memory.

**`FROM dim_customers_history`**
- `FROM dim_customers_history` — reads the raw SCD Type 2 customer dimension table.

**`WHERE segment = 'enterprise'`**
- `WHERE segment = 'enterprise'` — prunes non-enterprise rows (like `'smb'`) inside the right-hand CTE; keeping this filter out of the main query's `WHERE` guarantees `'smb'` orders survive the `LEFT JOIN` as `'unknown'`.

**`)`**
- `)` — closes the CTE definition before the main query.

#### 2. Fact Source & Half-Open Temporal `LEFT JOIN` (`FROM` / `LEFT JOIN ... ON`)

**`FROM fct_orders o`**
- `FROM fct_orders o` — selects `fct_orders` (aliased `o`) as the driving left-hand table.

**`LEFT JOIN active_segment_history h`**
- `LEFT JOIN active_segment_history h` — joins the pruned enterprise history (aliased `h`) while keeping every qualifying order even if no enterprise history matches.

**`ON o.customer_id = h.customer_id`**
- `ON o.customer_id = h.customer_id` — equality join linking each order to candidate enterprise history rows for the same customer.

**`AND o.ordered_at >= h.valid_from`**
- `AND o.ordered_at >= h.valid_from` — inclusive lower bound of the half-open validity interval `[valid_from, valid_to)`.

**`AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)`**
- `AND (...)` — upper bound of `[valid_from, valid_to)` wrapped in parentheses so `OR` does not break `AND` precedence.
- `o.ordered_at < h.valid_to` — strict `<` avoids double-matching orders landing on the exact version transition boundary.
- `OR h.valid_to IS NULL` — matches currently active open-ended enterprise records without wrapping `h.valid_to` in a non-sargable `COALESCE(...)` call.

#### 3. Left-Table Predicate Pushdown (`WHERE`)

**`WHERE o.ordered_at >= '2026-01-01 00:00:00'`**
- `WHERE` — filters rows on the *left* driving table.
- `o.ordered_at >= '2026-01-01 00:00:00'` — removes pre-2026 orders (`order_id=1`); because this predicate references only `o` (never `h`), the query optimizer safely pushes it down into the `fct_orders` scan *before* the join without turning the `LEFT JOIN` into an `INNER JOIN`.

#### 4. Projection & NULL Fallback (`SELECT`)

**`SELECT`**
- `SELECT` — declares the final output columns for surviving 2026 orders.

**`o.order_id,`**
- `o.order_id` — unique order identifier.

**`o.ordered_at,`**
- `o.ordered_at` — order timestamp.

**`o.amount,`**
- `o.amount` — order amount.

**`COALESCE(h.tier, 'unknown') AS historical_enterprise_tier`**
- `COALESCE(h.tier, 'unknown')` — replaces `NULL` tiers (for `'smb'` customer `20` and missing customer `30`) with `'unknown'`.
- `AS historical_enterprise_tier` — aliases the final enriched tier column.

#### 5. Final Ordering (`ORDER BY`)

**`ORDER BY o.order_id;`**
- `ORDER BY o.order_id` — sorts the 2026 order rows deterministically by `order_id` ascending; `;` ends the statement.

#### Putting It Together
`active_segment_history` shrinks `dim_customers_history` from 3 rows to 2 `'enterprise'` rows for customer `10` (dropping customer `20`'s `'smb'` row). Simultaneously, the pushed-down left-table `WHERE` filters `fct_orders` from 5 rows to 4 2026 orders (dropping `order_id=1` from December 2025). The half-open `LEFT JOIN` matches `order_id=2` to `silver` and exact-boundary `order_id=5` to `gold` only, while `order_id=3` (`'smb'`) and `order_id=4` (no history) remain preserved with `h.tier IS NULL`. `COALESCE` converts those `NULL`s to `'unknown'`, yielding 4 ordered rows: `[2: silver, 3: unknown, 4: unknown, 5: gold]`.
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
                "full_explanation": r"""
#### 1. Pruning Enterprise Dimension History

**`ent_history = dim_customers_history[dim_customers_history["segment"] == "enterprise"]`**
- `ent_history =` — binds the pre-filtered right-hand SCD2 history DataFrame.
- `dim_customers_history["segment"] == "enterprise"` — keeps only `'enterprise'` history rows before any join so non-enterprise customers (like `'smb'` customer `20.0`) remain unmatched and fall back to `"unknown"` instead of receiving `'smb'` tiers.

#### 2. Isolating Guest Checkouts (`NULL` Join-Key Bypass)

**`guest_orders = fct_orders[fct_orders["customer_id"].isna()][["order_id", "ordered_at", "amount"]].copy()`**
- `guest_orders =` — binds the isolated branch of guest checkout orders that will completely bypass the join (eliminating `NULL`-key hash-shuffle skew in distributed engines).
- `fct_orders["customer_id"].isna()` — boolean mask selecting strictly rows where `customer_id` is `NaN`/`None`.
- `[["order_id", "ordered_at", "amount"]]` — projects only the three base fact columns needed to match the `known_enriched` output schema.
- `.copy()` — creates an explicit copy so adding the constant tier column next does not trigger a chained-assignment warning.

**`guest_orders["historical_enterprise_tier"] = "unknown"`**
- `guest_orders["historical_enterprise_tier"] = "unknown"` — assigns the constant string `"unknown"` to every guest checkout row directly in `O(1)` per row without touching the dimension table.

#### 3. Enriching Known-Customer Orders via Half-Open SCD2 Join

**`known_orders = fct_orders[fct_orders["customer_id"].notna()].copy()`**
- `known_orders =` — binds the complementary non-`NULL` customer order partition.
- `fct_orders["customer_id"].notna()` — selects strictly rows with a real `customer_id` so zero `NULL` keys ever enter the join.
- `.copy()` — ensures an independent DataFrame for downstream joins and column assignments.

**`merged = known_orders.merge(ent_history, on="customer_id", how="inner")`**
- `merged =` — holds candidate `(known_order, enterprise_history_version)` pairs for vectorized interval filtering.
- `known_orders.merge(ent_history, on="customer_id", how="inner")` — pairs non-`NULL` customer orders against enterprise SCD2 versions on `customer_id`.

**`valid_match = merged[`**
- `valid_match =` — stores the resolved `(order_id, tier)` mapping for orders matching an enterprise validity interval.
- `merged[` — begins boolean row selection over candidate pairs.

**`(merged["ordered_at"] >= merged["valid_from"])`**
- `merged["ordered_at"] >= merged["valid_from"]` — inclusive lower bound of the half-open interval `[valid_from, valid_to)`.
- `(...)` — enforces correct operator precedence ahead of bitwise `&`.

**`& (merged["valid_to"].isna() | (merged["ordered_at"] < merged["valid_to"]))`**
- `&` — element-wise logical AND combining both ends of the temporal window.
- `merged["valid_to"].isna()` — returns `True` for currently active open-ended enterprise records whose `valid_to` is `None`/`NaN`.
- `|` — element-wise logical OR inside parentheses allowing either open-ended rows or strict upper-bound matches.
- `(merged["ordered_at"] < merged["valid_to"])` — strict `<` upper bound preventing boundary-timestamp orders from matching both adjacent versions.

**`][["order_id", "tier"]]`**
- `]` — closes the boolean row filter.
- `[["order_id", "tier"]]` — projects only `order_id` and `tier` as a 2-column DataFrame for re-attachment.

**`known_enriched = known_orders.merge(valid_match, on="order_id", how="left")`**
- `known_enriched =` — binds the enriched non-`NULL` customer orders at exact `known_orders` grain.
- `known_orders.merge(valid_match, on="order_id", how="left")` — preserves non-enterprise known customers (like `'smb'` customer `20.0`) with `tier = NaN`.

**`known_enriched["historical_enterprise_tier"] = known_enriched["tier"].fillna("unknown")`**
- `known_enriched["historical_enterprise_tier"] =` — creates the standardized output tier column matching `guest_orders`.
- `known_enriched["tier"].fillna("unknown")` — converts `NaN` tiers on unmatched or non-enterprise known orders into `"unknown"`.

**`known_enriched = known_enriched[["order_id", "ordered_at", "amount", "historical_enterprise_tier"]]`**
- `known_enriched[[...]]` — aligns the column set and order identically to `guest_orders` so `pd.concat` stacks them cleanly without introducing `NaN` columns.

#### 4. Recombining Branches, Sorting, and Grain Guard Assertions

**`result = (`**
- `result = (` — opens a multi-line parenthesized chain to recombine and sort both disjoint partitions.

**`pd.concat([known_enriched, guest_orders], ignore_index=True)`**
- `pd.concat([known_enriched, guest_orders], ...)` — vertically stacks the enriched known orders and join-bypassed guest orders (the Pandas counterpart to SQL `UNION ALL`).
- `ignore_index=True` — creates a fresh sequential index across the combined rows rather than preserving overlapping indices from each branch.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — restores ascending `order_id` order after concatenation.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — ensures a clean `0..N-1` integer index after sorting.

**`)`**
- `)` — completes the assignment to `result`.

**`assert len(result) == len(fct_orders)`**
- `assert` — runtime grain-parity guard failing loudly if any order was dropped or duplicated by overlapping SCD2 intervals.
- `len(result) == len(fct_orders)` — confirms exact 1:1 row-count preservation between input and output.

**`assert result["order_id"].is_unique`**
- `assert` — second runtime invariant verifying primary-key integrity.
- `result["order_id"].is_unique` — Pandas property returning `True` only when zero duplicate `order_id` values exist in `result`.

#### Putting It Together
`fct_orders` contains 5 rows: `order_id` `2` and `4` have `customer_id = NaN` and route directly into `guest_orders` with `historical_enterprise_tier = "unknown"` — never touching the join. The remaining 3 rows (`order_id` `1`, `3` for enterprise customer `10.0`, and `order_id=5` for `'smb'` customer `20.0`) enter `known_orders` and join against `ent_history` (customer `10.0` only): `order_id=1` (`Jan 15`) resolves to `silver`, boundary `order_id=3` (`Feb 1 00:00:00`) resolves to `gold`, and `order_id=5` falls back to `"unknown"`. `pd.concat` recombines all 5 rows, sorting restores `[1: silver, 2: unknown, 3: gold, 4: unknown, 5: unknown]`, and both `assert` checks verify exact 5-row grain and unique `order_id`s.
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
                "full_explanation_sql": r"""
#### 1. CTE `active_segment_history` — Enterprise History Pruning

**`WITH active_segment_history AS (`**
- `WITH` — opens the CTE block structuring the skew-isolated pipeline into three explicit stages.
- `active_segment_history AS (` — names the pruned right-hand dimension CTE containing only `'enterprise'` SCD2 intervals.

**`SELECT customer_id, tier, valid_from, valid_to`**
- `SELECT customer_id, tier, valid_from, valid_to` — projects only the join key, tier attribute, and half-open range bounds to keep the build side compact.

**`FROM dim_customers_history`**
- `FROM dim_customers_history` — reads raw SCD Type 2 customer history records.

**`WHERE segment = 'enterprise'`**
- `WHERE segment = 'enterprise'` — removes non-enterprise rows (such as `'smb'`) prior to joining so non-enterprise customers survive the outer join as `'unknown'`.

**`),`**
- `),` — closes `active_segment_history` and separates it from the next CTE.

#### 2. CTE `known_enriched` — Non-NULL Orders SCD2 Temporal Left Join

**`known_enriched AS (`**
- `known_enriched AS (` — defines the join branch that processes *only* orders with non-`NULL` `customer_id`s, preventing `NULL`-key hash-shuffle hotspots.

**`SELECT`**
- `SELECT` — declares the four output columns of the enriched known-customer branch.

**`o.order_id,`**
- `o.order_id` — unique order primary key from `fct_orders`.

**`o.ordered_at,`**
- `o.ordered_at` — order timestamp.

**`o.amount,`**
- `o.amount` — order monetary amount.

**`COALESCE(h.tier, 'unknown') AS historical_enterprise_tier`**
- `COALESCE(h.tier, 'unknown')` — maps unmatched known customers (such as `'smb'` customer `20.0`) to `'unknown'`.
- `AS historical_enterprise_tier` — aliases the enriched column to match the `guest_orders` branch schema.

**`FROM fct_orders o`**
- `FROM fct_orders o` — reads the driving fact table aliased as `o`.

**`LEFT JOIN active_segment_history h`**
- `LEFT JOIN active_segment_history h` — enriches known-customer orders against the pruned enterprise history while keeping non-enterprise known customers.

**`ON o.customer_id = h.customer_id`**
- `ON o.customer_id = h.customer_id` — matches orders to enterprise history rows by customer ID.

**`AND o.ordered_at >= h.valid_from`**
- `AND o.ordered_at >= h.valid_from` — inclusive lower bound of the half-open validity interval `[valid_from, valid_to)`.

**`AND (o.ordered_at < h.valid_to OR h.valid_to IS NULL)`**
- `AND (...)` — parenthesized upper-bound clause preventing `OR` precedence errors.
- `o.ordered_at < h.valid_to` — strict `<` stops exact-boundary orders from matching the closing version and duplicating rows.
- `OR h.valid_to IS NULL` — matches currently active open-ended enterprise records without wrapping `h.valid_to` in a function.

**`WHERE o.customer_id IS NOT NULL`**
- `WHERE o.customer_id IS NOT NULL` — left-table predicate pushed down before the shuffle/join so zero `NULL`-key guest checkouts ever enter the hash partitioner.

**`),`**
- `),` — closes `known_enriched` and introduces the guest checkout CTE.

#### 3. CTE `guest_orders` — Join-Bypassed NULL-Key Orders

**`guest_orders AS (`**
- `guest_orders AS (` — defines the lightweight bypass branch for guest checkouts (`customer_id IS NULL`), avoiding any dimension join or shuffle.

**`SELECT`**
- `SELECT` — projects the exact same 4-column schema as `known_enriched` so both branches are union-compatible.

**`order_id,`**
- `order_id` — guest order identifier.

**`ordered_at,`**
- `ordered_at` — guest order timestamp.

**`amount,`**
- `amount` — guest order monetary amount.

**`'unknown' AS historical_enterprise_tier`**
- `'unknown' AS historical_enterprise_tier` — assigns the literal `'unknown'` directly because `NULL = h.customer_id` could never match any dimension row.

**`FROM fct_orders`**
- `FROM fct_orders` — reads directly from the fact table without joining.

**`WHERE customer_id IS NULL`**
- `WHERE customer_id IS NULL` — selects strictly the disjoint guest-checkout subset excluded from `known_enriched`.

**`)`**
- `)` — closes the CTE block before the final set combination.

#### 4. Recombining Disjoint Branches & Final Ordering (`UNION ALL` / `ORDER BY`)

**`SELECT order_id, ordered_at, amount, historical_enterprise_tier FROM known_enriched`**
- `SELECT ... FROM known_enriched` — emits all enriched non-`NULL` customer orders with explicit column order.

**`UNION ALL`**
- `UNION ALL` — concatenates both branches without a global deduplication sort/hash; because `customer_id IS NOT NULL` and `customer_id IS NULL` are mutually exclusive partitions, `UNION ALL` is both faster than `UNION` and guarantees exact grain preservation.

**`SELECT order_id, ordered_at, amount, historical_enterprise_tier FROM guest_orders`**
- `SELECT ... FROM guest_orders` — appends all join-bypassed guest checkout orders using the identical column projection.

**`ORDER BY order_id;`**
- `ORDER BY order_id` — sorts the combined result set by `order_id` ascending after `UNION ALL`; `;` terminates the query.

#### Putting It Together
`active_segment_history` prunes `dim_customers_history` from 3 rows down to 2 `'enterprise'` rows for customer `10.0`. `fct_orders` (5 rows) splits into two mathematically disjoint branches: `known_enriched` processes the 3 non-`NULL` rows (`order_id=1` -> `silver`, boundary `order_id=3` -> `gold`, `'smb'` `order_id=5` -> `'unknown'`), while `guest_orders` routes the 2 `NULL`-key guest rows (`order_id=2` and `order_id=4`) straight around the join as `'unknown'`. `UNION ALL` restores the exact 5-row fact grain with zero `NULL`-partition shuffle skew, and `ORDER BY order_id` emits `[1: silver, 2: unknown, 3: gold, 4: unknown, 5: unknown]`.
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
