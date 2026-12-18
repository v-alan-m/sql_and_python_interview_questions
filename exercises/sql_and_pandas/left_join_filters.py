import pandas as pd


def get_exercise():
    customers_s1 = pd.DataFrame({
        "customer_id": [1, 2, 3, 4],
        "customer_name": ["Alice", "Bob", "Charlie", "Diana"],
    })
    orders_s1 = pd.DataFrame({
        "order_id": [101, 102, 103, 104, 105],
        "customer_id": [1, 1, 2, 3, 3],
        "status": ["completed", "cancelled", "cancelled", "completed", "completed"],
        "amount": [100.0, 50.0, 75.0, 40.0, 60.0],
    })

    customers_s2 = pd.DataFrame({
        "customer_id": [1, 2, 3, 4, 5],
        "customer_name": ["Alice", "Bob", "Charlie", "Diana", "Evan"],
    })
    orders_s2 = pd.DataFrame({
        "order_id": [201, 202, 203, 204, 205],
        "customer_id": [1, 2, 3, 3, 4],
        "order_date": [
            "2024-01-10",
            "2024-01-15",
            "2023-12-20",
            "2024-01-18",
            "2024-01-22",
        ],
        "status": ["completed", "cancelled", "completed", None, "completed"],
    })

    customers_s3 = pd.DataFrame({
        "customer_id": [1, 2, 3],
        "customer_name": ["Alice", "Bob", "Charlie"],
    })
    orders_s3 = pd.DataFrame({
        "order_id": [301, 302, 303],
        "customer_id": [1, 1, 2],
        "order_amount": [200.0, 100.0, 150.0],
    })
    refunds_s3 = pd.DataFrame({
        "refund_id": [901, 902, 903],
        "customer_id": [1, 1, 2],
        "refund_amount": [25.0, 15.0, 50.0],
    })

    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['left-join', 'joins', 'anti-join', 'join-fan-out', 'null-handling', 'sql', 'pandas'],
        "title": "LEFT JOIN Filters & Join Semantics",
        "subtitle": "ON vs. WHERE Placement, Anti-Joins, NULL Logic, Fan-Out Prevention",
        "description": (
            "Return ALL customers along with their total spend from `'completed'` orders "
            "(defaulting to `0.0` for customers with no completed orders). "
            "Be careful not to accidentally turn your `LEFT JOIN` into an `INNER JOIN` by filtering "
            "the right-hand table in the `WHERE` clause."
        ),
        "difficulty_level": "entry_to_senior",
        "source_inspiration": "Classic Data Engineering SQL Screen · Meta, Amazon, Stripe",
        "data": customers_s1,
        "table_name": "customers",
        "extra_tables": {"orders": orders_s1},
        "allowed_modes": ["SQL", "Python"],
        "hint_python": (
            "Filter `orders` to `status == 'completed'` BEFORE calling `customers.merge(..., how='left')`, "
            "then `groupby` and fill missing amounts with `0.0`."
        ),
        "hint_sql": (
            "Put `o.status = 'completed'` inside the `ON` clause of the `LEFT JOIN` (not in `WHERE`), "
            "and wrap `SUM(o.amount)` in `COALESCE(..., 0.0)`."
        ),
        "solution_python": """\
completed = orders[orders["status"] == "completed"]
merged = customers.merge(completed, on="customer_id", how="left")
result = (
    merged.groupby(["customer_id", "customer_name"], as_index=False)["amount"]
    .sum()
    .rename(columns={"amount": "completed_total"})
    .sort_values("customer_id")
    .reset_index(drop=True)
)
""",
        "solution_sql": """\
SELECT
    c.customer_id,
    c.customer_name,
    COALESCE(SUM(o.amount), 0.0) AS completed_total
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
    AND o.status = 'completed'
GROUP BY c.customer_id, c.customer_name
ORDER BY c.customer_id;
""",
        "deep_dive": (
            "In SQL query execution order, `FROM` / `JOIN ... ON` executes *before* `WHERE`. "
            "When you place a predicate on a right-side column (`WHERE o.status = 'completed'`) after a `LEFT JOIN`, "
            "any unmatched left rows have `o.status IS NULL`, so the `WHERE` filter silently drops them and turns the "
            "`LEFT JOIN` into an `INNER JOIN`. Placing right-table predicates inside `ON` (or inside a pre-filtered CTE) "
            "preserves all left rows while matching only qualifying right rows. "
            "Equally important: when counting matched right-table records after a `LEFT JOIN`, always use `COUNT(o.order_id)` instead of `COUNT(*)` — "
            "`COUNT(*)` counts the `NULL`-padded row as `1` instead of `0`!"
        ),
        "big_o_explanation": (
            "**Time:** O(C + O) for a hash-based LEFT JOIN plus O(C log C) for the final sort.\n"
            "**Space:** O(C + O) for the hash table and grouped output."
        ),
        "mcq_questions": [
            {
                "question": "What happens if you write `FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'completed'`?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "All customers are returned, with NULL amounts for customers without completed orders", "is_correct": False},
                    {"label": "B", "text": "The query silently behaves like an INNER JOIN, dropping customers who have zero completed orders", "is_correct": True},
                    {"label": "C", "text": "SQL raises a syntax error because right-table columns cannot appear in WHERE", "is_correct": False},
                    {"label": "D", "text": "Only cancelled orders are returned as NULLs while non-ordering customers remain", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Because `WHERE` executes after `LEFT JOIN`, unmatched customers receive `o.status = NULL`, and `NULL = 'completed'` evaluates to `UNKNOWN` (falsy), silently eliminating those customers just like an `INNER JOIN`.\n"
                    "- **A — Wrong:** Unmatched customers are discarded by the post-join `WHERE` filter instead of being preserved with `NULL` amounts.\n"
                    "- **C — Wrong:** Referencing right-table columns in `WHERE` is completely valid SQL syntax; the pitfall is semantic, not syntactic.\n"
                    "- **D — Wrong:** Both cancelled orders and customers with no orders fail `o.status = 'completed'`, so non-ordering customers are dropped as well."
                ),
            },
            {
                "question": "In `SELECT c.customer_id, COUNT(*) AS order_count FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status = 'completed' GROUP BY c.customer_id`, what value does `order_count` return for Diana (who has ZERO orders)?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "0, because Diana has no rows in `orders`", "is_correct": False},
                    {"label": "B", "text": "1, because `COUNT(*)` counts the unmatched NULL-padded row; you must use `COUNT(o.order_id)` to get 0", "is_correct": True},
                    {"label": "C", "text": "NULL, because `COUNT(*)` returns NULL when right-table columns are NULL", "is_correct": False},
                    {"label": "D", "text": "Diana is dropped from the output automatically", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** `LEFT JOIN` emits one `NULL`-padded row for Diana, and `COUNT(*)` counts every row in the group regardless of `NULL`s, returning `1` instead of `0`; `COUNT(o.order_id)` ignores `NULL`s and accurately returns `0`.\n"
                    "- **A — Wrong:** `COUNT(*)` counts the `NULL`-padded customer row produced by `LEFT JOIN`, so it returns `1` rather than `0`.\n"
                    "- **C — Wrong:** `COUNT(*)` always returns an integer (`0` or greater) and never returns `NULL` simply because right-table columns are `NULL`.\n"
                    "- **D — Wrong:** Because `o.status = 'completed'` lives inside `ON` rather than `WHERE`, Diana is preserved in the output."
                ),
            },
            {
                "question": "Why is `LEFT JOIN ... WHERE right.id IS NULL` (or `NOT EXISTS`) safer than `WHERE id NOT IN (SELECT id FROM right_table)`?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "`NOT IN` is not supported in standard SQL", "is_correct": False},
                    {"label": "B", "text": "If the subquery returns even a single NULL, `NOT IN` evaluates to UNKNOWN and returns zero rows", "is_correct": True},
                    {"label": "C", "text": "`LEFT JOIN` automatically deduplicates the left table while `NOT IN` duplicates rows", "is_correct": False},
                    {"label": "D", "text": "`NOT IN` always performs a full cross join in every query engine", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Under SQL three-valued logic, `x NOT IN (1, 2, NULL)` expands to `x != 1 AND x != 2 AND x != NULL`, which evaluates to `UNKNOWN` and returns zero rows whenever any `NULL` exists in the subquery; `LEFT JOIN ... IS NULL` and `NOT EXISTS` handle `NULL`s safely.\n"
                    "- **A — Wrong:** `NOT IN` is standard ANSI SQL; its danger is three-valued `NULL` semantics, not lack of language support.\n"
                    "- **C — Wrong:** `LEFT JOIN` can actually multiply left rows on 1:N matches if right keys are not unique, whereas `NOT IN` is a filter that never duplicates left rows.\n"
                    "- **D — Wrong:** Modern optimizers typically plan `NOT IN` as a hash or merge anti-join (when non-nullable), not an unconditional cross join."
                ),
            },
            {
                "question": "You chain `customers LEFT JOIN orders` (1:N) and `LEFT JOIN refunds` (1:N) on `customer_id`, then compute `SUM(order_amount)`. What goes wrong?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Customers without refunds are excluded from the result", "is_correct": False},
                    {"label": "B", "text": "Each order row is multiplied by the customer's number of refunds, inflating `SUM(order_amount)` (join fan-out)", "is_correct": True},
                    {"label": "C", "text": "DuckDB refuses to execute two LEFT JOINs in the same query", "is_correct": False},
                    {"label": "D", "text": "Refund amounts are subtracted automatically from order amounts", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Joining two independent 1:N child tables directly to the same parent creates a per-customer Cartesian product (`M` orders × `R` refunds), repeating each order `R` times and inflating `SUM(order_amount)`.\n"
                    "- **A — Wrong:** Because both joins are `LEFT JOIN`s without right-table `WHERE` filters, customers without refunds remain in the output.\n"
                    "- **C — Wrong:** DuckDB and all standard SQL engines allow chaining multiple `LEFT JOIN`s; the bug is silent fan-out, not an execution error.\n"
                    "- **D — Wrong:** Joining `refunds` multiplies rows rather than subtracting refund amounts from `order_amount`."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Entry — ON vs. WHERE Filter Placement",
                "scenario": (
                    "Given `customers` and `orders`, return every customer (`customer_id`, `customer_name`) "
                    "and their total spend on `'completed'` orders (`completed_total`). "
                    "Customers with only cancelled orders or no orders at all must still appear with `0.0`. "
                    "Sort by `customer_id` ascending."
                ),
                "hint": (
                    "In SQL, filter `o.status = 'completed'` inside the `ON` clause (not `WHERE`). "
                    "In Pandas, filter `orders` before `.merge(how='left')` so unmatched customers aren't dropped."
                ),
                "data": customers_s1,
                "table_name": "customers",
                "extra_tables": {"orders": orders_s1},
                "evaluation_criteria": [
                    "Preserves all rows from the left (`customers`) table, including Bob (cancelled only) and Diana (no orders)",
                    "Places right-table filter in `ON` (SQL) or pre-filters `orders` before `.merge(how='left')` (Pandas)",
                    "Uses `COALESCE(..., 0.0)` / `sum()` to avoid `NULL`/`NaN` totals",
                ],
                "solution_code": """\
completed = orders[orders["status"] == "completed"]
merged = customers.merge(completed, on="customer_id", how="left")
result = (
    merged.groupby(["customer_id", "customer_name"], as_index=False)["amount"]
    .sum()
    .rename(columns={"amount": "completed_total"})
    .sort_values("customer_id")
    .reset_index(drop=True)
)
""",
                "full_explanation": r"""
#### 1. Pre-Filtering the Right Table (`orders`)

**`completed = orders[orders["status"] == "completed"]`**
- `completed =` — binds the filtered right-hand DataFrame to a new variable so the original `orders` table is not mutated.
- `orders[...]` — boolean row indexing that keeps only rows where the inner Series evaluates to `True`.
- `orders["status"] == "completed"` — element-wise equality comparison producing a boolean mask; filtering *before* the left merge mirrors placing `o.status = 'completed'` inside SQL's `ON` clause so customers without completed orders will not be dropped later.

#### 2. Preserving Every Customer with a Left Merge

**`merged = customers.merge(completed, on="customer_id", how="left")`**
- `merged =` — stores the joined DataFrame at the matched customer-order grain.
- `customers.merge(...)` — Pandas relational join method invoked on the left table (`customers`).
- `completed` — right-hand DataFrame containing only `'completed'` orders.
- `on="customer_id"` — join key column present in both DataFrames.
- `how="left"` — preserves every row in `customers` even when no matching key exists in `completed`, filling missing right-side columns (such as `amount`) with `NaN`.

#### 3. Grouping, Summing, Renaming, and Sorting

**`result = (`**
- `result =` — assigns the final output DataFrame expected by the grading harness.
- `(` — opens implicit multi-line parentheses so chained DataFrame methods read vertically without line-continuation backslashes.

**`merged.groupby(["customer_id", "customer_name"], as_index=False)["amount"]`**
- `merged.groupby(...)` — partitions `merged` into one group per unique customer.
- `["customer_id", "customer_name"]` — list of grouping keys keeping both identifier and display name in the aggregated schema.
- `as_index=False` — retains `customer_id` and `customer_name` as regular columns instead of promoting them into a MultiIndex.
- `["amount"]` — selects only the `amount` column for aggregation so extraneous columns like `order_id` are not summed.

**`.sum()`**
- `.sum()` — aggregates `amount` per customer group; because Pandas `GroupBy.sum()` defaults to `min_count=0`, groups containing only `NaN` values (customers with zero completed orders) evaluate directly to `0.0` rather than `NaN`.

**`.rename(columns={"amount": "completed_total"})`**
- `.rename(...)` — returns a DataFrame with updated column labels.
- `columns={"amount": "completed_total"}` — mapping dictionary renaming the summed `amount` column to the required `completed_total` output name.

**`.sort_values("customer_id")`**
- `.sort_values("customer_id")` — sorts rows in ascending order of `customer_id` for deterministic output comparison.

**`.reset_index(drop=True)`**
- `.reset_index(...)` — rebuilds a clean contiguous `0..N-1` integer index after grouping and sorting.
- `drop=True` — discards the previous index instead of inserting it as an extra column.

**`)`**
- `)` — closes the parenthesized method chain and completes the assignment to `result`.

#### Putting It Together
Starting from `customers` (Alice `1`, Bob `2`, Charlie `3`, Diana `4`) and `orders` (5 rows across statuses `'completed'` and `'cancelled'`), the first line filters `orders` down to 3 completed rows: Alice (`100.0`) and Charlie (`40.0`, `60.0`). Calling `customers.merge(completed, on="customer_id", how="left")` keeps all 4 customers across 5 rows — Alice matches 1 row (`100.0`), Charlie matches 2 rows (`40.0`, `60.0`), while Bob (cancelled-only) and Diana (no orders) remain with `amount = NaN`. Grouping by `["customer_id", "customer_name"]` and calling `.sum()` collapses Charlie to `100.0` and converts Bob's and Diana's all-`NaN` groups to `0.0`. Renaming `amount` to `completed_total`, sorting by `customer_id`, and resetting the index yields the exact 4-row DataFrame `[100.0, 0.0, 100.0, 0.0]`.
""",
                "solution_sql": """\
SELECT
    c.customer_id,
    c.customer_name,
    COALESCE(SUM(o.amount), 0.0) AS completed_total
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
    AND o.status = 'completed'
GROUP BY c.customer_id, c.customer_name
ORDER BY c.customer_id;
""",
                "full_explanation_sql": r"""
#### 1. Source Table & Conditional Left Join (`FROM` / `LEFT JOIN`)

**`FROM customers c`**
- `FROM` — declares the driving (left-hand) table whose rows must all be preserved.
- `customers` — source table holding one row per customer.
- `c` — concise table alias used to qualify customer columns unambiguously throughout the query.

**`LEFT JOIN orders o`**
- `LEFT JOIN` — retains every row from `customers` even if zero rows match in `orders`, padding unmatched right-side columns with `NULL`.
- `orders o` — right-hand table containing order transactions, aliased as `o`.

**`ON c.customer_id = o.customer_id`**
- `ON` — introduces the join predicate evaluated during row pairing (before any `WHERE` or `GROUP BY` phase).
- `c.customer_id = o.customer_id` — equality match pairing each customer with their corresponding orders.

**`AND o.status = 'completed'`**
- `AND` — appends a second condition directly inside the `ON` clause rather than in `WHERE`.
- `o.status = 'completed'` — restricts right-table matches strictly to completed orders; because this predicate executes *during* the `LEFT JOIN`, customers with only `'cancelled'` orders (like Bob) simply fail to match and survive as `NULL`-padded rows instead of being eliminated as an `INNER JOIN` would do.

#### 2. Grouping to Customer Grain (`GROUP BY`)

**`GROUP BY c.customer_id, c.customer_name`**
- `GROUP BY` — collapses the joined customer-order rows back to one row per customer.
- `c.customer_id, c.customer_name` — groups by both projected non-aggregated columns to satisfy strict SQL grouping rules while keeping customer grain unique.

#### 3. Projection & NULL-Safe Aggregation (`SELECT`)

**`SELECT`**
- `SELECT` — defines the final output columns evaluated after `FROM`, `LEFT JOIN`, and `GROUP BY`.

**`c.customer_id,`**
- `c.customer_id` — outputs each customer's primary key from the left table (guaranteed non-`NULL` even for unmatched customers).

**`c.customer_name,`**
- `c.customer_name` — outputs the customer's display name alongside their ID.

**`COALESCE(SUM(o.amount), 0.0) AS completed_total`**
- `SUM(o.amount)` — sums matched completed order amounts per customer; SQL `SUM()` ignores `NULL`s and returns `NULL` when every row in a group has `o.amount IS NULL`.
- `COALESCE(..., 0.0)` — returns the first non-`NULL` argument, converting `NULL` sums (for unmatched customers) into numeric `0.0`.
- `AS completed_total` — aliases the computed expression to the required output column name.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY c.customer_id;`**
- `ORDER BY` — sorts the aggregated result set deterministically after projection.
- `c.customer_id` — ascending order by customer ID (default `ASC`); `;` terminates the SQL statement.

#### Putting It Together
The query starts at customer grain (4 rows in `customers`: Alice, Bob, Charlie, Diana) and evaluates `LEFT JOIN orders` with `o.status = 'completed'` inside `ON`. Alice matches 1 completed row (`100.0`), Charlie matches 2 completed rows (`40.0`, `60.0`), while Bob (cancelled-only) and Diana (no orders) each produce 1 `NULL`-padded row — yielding 5 intermediate joined rows. `GROUP BY c.customer_id, c.customer_name` collapses those 5 rows back to 4 customer-grain rows, where `SUM(o.amount)` produces `100.0`, `NULL`, `100.0`, `NULL`. `COALESCE(..., 0.0)` converts the `NULL`s to `0.0`, and `ORDER BY c.customer_id` returns `[1: 100.0, 2: 0.0, 3: 100.0, 4: 0.0]`.
""",
                "expected_output": pd.DataFrame({
                    "customer_id": [1, 2, 3, 4],
                    "customer_name": ["Alice", "Bob", "Charlie", "Diana"],
                    "completed_total": [100.0, 0.0, 100.0, 0.0],
                }),
                "big_o_explanation": (
                    "**Time:** O(C + O) hash join + aggregation.\n"
                    "**Space:** O(C + O) to hold hash build side and grouped state."
                ),
                "follow_up_probes": [
                    "What is the difference between filtering `o.status = 'completed'` in `ON` vs. in a pre-filtered CTE?",
                    "If you also add `order_count` to this query, why does `COUNT(*)` return `1` for Bob and Diana while `COUNT(o.order_id)` returns `0`?",
                    "If you also want to filter to a specific customer segment (left-table column), should that go in `ON` or `WHERE`?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Mid — Anti-Join & NULL-Safe Window Filter",
                "scenario": (
                    "Marketing wants to re-engage inactive users. Return all customers (`customer_id`, `customer_name`) "
                    "who had **NO `'completed'` orders in January 2024** (`'2024-01-01'` through `'2024-01-31'`). "
                    "Notice that some orders have `NULL` status or fall outside January 2024 — those customers must still be included! "
                    "Sort by `customer_id` ascending."
                ),
                "hint": (
                    "In SQL, `LEFT JOIN orders` with BOTH the date window and `o.status = 'completed'` inside `ON`, "
                    "then keep rows `WHERE o.order_id IS NULL`. "
                    "In Pandas, filter `orders` to January completed rows first, then left-merge with `indicator=True` and filter `_merge == 'left_only'`."
                ),
                "data": customers_s2,
                "table_name": "customers",
                "extra_tables": {"orders": orders_s2},
                "evaluation_criteria": [
                    "Correctly applies multi-predicate filtering inside `ON` before checking `IS NULL`",
                    "Properly handles `NULL` status values (Charlie's Jan 2024 row has `status = NULL`, so Charlie is inactive)",
                    "Avoids the `NOT IN` NULL trap and avoids returning duplicate customer rows",
                ],
                "solution_code": """\
jan_completed = orders[
    (orders["status"] == "completed")
    & (orders["order_date"] >= "2024-01-01")
    & (orders["order_date"] <= "2024-01-31")
][["customer_id"]].drop_duplicates()

merged = customers.merge(jan_completed, on="customer_id", how="left", indicator=True)
result = (
    merged[merged["_merge"] == "left_only"][["customer_id", "customer_name"]]
    .sort_values("customer_id")
    .reset_index(drop=True)
)
""",
                "full_explanation": r"""
#### 1. Identifying Unique Active Customers in January 2024

**`jan_completed = orders[`**
- `jan_completed =` — binds the DataFrame of customers who *did* complete an order in January 2024 (the exclusion set for our anti-join).
- `orders[` — starts boolean row indexing over `orders` to keep only qualifying activity rows.

**`(orders["status"] == "completed")`**
- `orders["status"] == "completed"` — element-wise equality check returning `True` only for completed rows; crucially, `None == "completed"` evaluates safely to `False` in Pandas so rows with missing status do not accidentally qualify as active.
- `(...)` — parentheses are mandatory because bitwise `&` has higher operator precedence than `==`, `>=`, and `<=`.

**`& (orders["order_date"] >= "2024-01-01")`**
- `&` — element-wise logical AND combining two boolean Series (Python's `and` keyword cannot combine Pandas Series).
- `orders["order_date"] >= "2024-01-01"` — inclusive lower bound on ISO-8601 `"YYYY-MM-DD"` date strings, whose lexicographical sort order matches chronological order, excluding December 2023 orders.

**`& (orders["order_date"] <= "2024-01-31")`**
- `&` — combines the upper-bound mask with the prior conditions.
- `orders["order_date"] <= "2024-01-31"` — inclusive upper bound capping the window at the end of January 2024.

**`][["customer_id"]].drop_duplicates()`**
- `]` — closes the boolean row filter on `orders`.
- `[["customer_id"]]` — double-bracket column selection keeping only the join key as a 1-column DataFrame (single brackets would return a Series).
- `.drop_duplicates()` — enforces 1:1 customer grain on the right-hand table so a customer with multiple qualifying January orders never duplicates rows during the merge.

#### 2. Left Merge with Match Origin Tracking

**`merged = customers.merge(jan_completed, on="customer_id", how="left", indicator=True)`**
- `merged =` — stores the joined DataFrame augmented with join provenance.
- `customers.merge(jan_completed, ...)` — joins every customer against the deduplicated January-active customer set.
- `on="customer_id"` — matches rows by `customer_id`.
- `how="left"` — retains all customers regardless of whether they appear in `jan_completed`.
- `indicator=True` — appends a categorical `"_merge"` column tagged `"both"` for matched (active) customers and `"left_only"` for unmatched (inactive) customers.

#### 3. Anti-Join Filtering, Projection, and Sorting

**`result = (`**
- `result =` — binds the final output DataFrame expected by the evaluator.
- `(` — wraps the chained operations across multiple lines cleanly.

**`merged[merged["_merge"] == "left_only"][["customer_id", "customer_name"]]`**
- `merged["_merge"] == "left_only"` — boolean mask keeping strictly customers who had zero qualifying January 2024 completed orders (the Pandas left anti-join idiom).
- `[["customer_id", "customer_name"]]` — projects only the two required output columns and drops the temporary `"_merge"` column.

**`.sort_values("customer_id")`**
- `.sort_values("customer_id")` — orders inactive customers deterministically by `customer_id` ascending.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — replaces the filtered sparse index with a clean `0..N-1` integer index without keeping the old index as a column.

**`)`**
- `)` — closes the parenthesized expression and finishes the assignment to `result`.

#### Putting It Together
From `orders` (5 rows), row `201` (Alice, `'completed'`, `'2024-01-10'`) and row `205` (Diana, `'completed'`, `'2024-01-22'`) satisfy all three predicates; Bob's row `202` is `'cancelled'`, Charlie's row `203` is in December 2023, and Charlie's row `204` has `status = None`. Thus `jan_completed` contains customer IDs `[1, 4]`. Left-merging `customers` (`1..5`) with `indicator=True` tags Alice (`1`) and Diana (`4`) as `"both"`, while Bob (`2`), Charlie (`3`), and Evan (`5`, no orders at all) are tagged `"left_only"`. Filtering to `"left_only"`, projecting `["customer_id", "customer_name"]`, sorting, and resetting the index produces `[2 Bob, 3 Charlie, 5 Evan]`.
""",
                "solution_sql": """\
SELECT
    c.customer_id,
    c.customer_name
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
    AND o.status = 'completed'
    AND o.order_date >= '2024-01-01'
    AND o.order_date <= '2024-01-31'
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
""",
                "full_explanation_sql": r"""
#### 1. Source Table & Multi-Predicate Left Join (`FROM` / `LEFT JOIN ... ON`)

**`FROM customers c`**
- `FROM` — selects the driving left-hand table containing every candidate customer.
- `customers c` — references `customers` with alias `c`.

**`LEFT JOIN orders o`**
- `LEFT JOIN` — preserves every customer row even when no qualifying order matches, populating unmatched right-side columns with `NULL`.
- `orders o` — right-hand orders table aliased as `o`.

**`ON c.customer_id = o.customer_id`**
- `ON` — begins the join predicate evaluated while matching rows from `orders` to `customers`.
- `c.customer_id = o.customer_id` — matches orders belonging to the same customer.

**`AND o.status = 'completed'`**
- `AND` — restricts the join match criteria inside `ON` so non-matching rows do not drop the customer.
- `o.status = 'completed'` — requires a completed status; under SQL three-valued logic, a `NULL` status evaluates `NULL = 'completed'` to `UNKNOWN` (not `TRUE`), so `NULL`-status orders safely fail to match.

**`AND o.order_date >= '2024-01-01'`**
- `AND` — adds the inclusive lower date boundary inside `ON`.
- `o.order_date >= '2024-01-01'` — excludes orders placed before January 2024 (such as Charlie's December 2023 order).

**`AND o.order_date <= '2024-01-31'`**
- `AND` — adds the inclusive upper date boundary inside `ON`.
- `o.order_date <= '2024-01-31'` — caps qualifying matches at the end of January 2024.

#### 2. Left Anti-Join Filter (`WHERE`)

**`WHERE o.order_id IS NULL`**
- `WHERE` — filters the post-join rows after `LEFT JOIN` has emitted `NULL`-padded rows for unmatched customers.
- `o.order_id IS NULL` — checks the right table's non-nullable primary key for `NULL`, retaining *only* customers who had zero matching January 2024 completed orders (a `NULL`-safe left anti-join that avoids both the `NOT IN (..., NULL)` trap and false matches against nullable columns like `o.status`).

#### 3. Output Projection (`SELECT`)

**`SELECT`**
- `SELECT` — specifies the columns returned for every surviving inactive customer.

**`c.customer_id,`**
- `c.customer_id` — returns the inactive customer's ID from the left table.

**`c.customer_name`**
- `c.customer_name` — returns the inactive customer's name; because unmatched rows appear exactly once per customer in `customers`, no deduplication is needed.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY c.customer_id;`**
- `ORDER BY c.customer_id` — sorts the inactive customers by `customer_id` ascending; `;` ends the query.

#### Putting It Together
The query starts at 5 customer rows (`1` Alice through `5` Evan) and joins against 5 `orders` rows using all four `ON` conditions. Only Alice (`order_id=201`) and Diana (`order_id=205`) find a matching completed January 2024 order, producing non-`NULL` `o.order_id` values. Bob (`cancelled`), Charlie (one December 2023 order plus one January order with `status IS NULL`), and Evan (no orders) fail to match and stay at 1 row each with `o.order_id IS NULL`. The `WHERE o.order_id IS NULL` anti-join filter removes Alice and Diana, leaving exact 1-row-per-customer grain for `[2 Bob, 3 Charlie, 5 Evan]` ordered by `customer_id`.
""",
                "expected_output": pd.DataFrame({
                    "customer_id": [2, 3, 5],
                    "customer_name": ["Bob", "Charlie", "Evan"],
                }),
                "big_o_explanation": (
                    "**Time:** O(C + O) using a hash anti-join.\n"
                    "**Space:** O(O_filtered) to store unique active customer IDs in the build hash set."
                ),
                "follow_up_probes": [
                    "Why can `WHERE o.status != 'completed'` fail to return Charlie when `o.status` is `NULL`?",
                    "How does query planner execution compare between `LEFT JOIN ... IS NULL` and `NOT EXISTS` on billions of rows?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Senior — Avoiding 1:N Join Fan-Out (Double-Counting)",
                "scenario": (
                    "Finance asks for a customer-level reconciliation combining `customers`, `orders` (1:N), and `refunds` (1:N). "
                    "Return `customer_id`, `customer_name`, `gross_revenue`, `total_refunds`, and `net_revenue` (`gross_revenue - total_refunds`) "
                    "for ALL customers, sorted by `customer_id`. "
                    "A naive chained `LEFT JOIN` multiplies Alice's 2 orders × 2 refunds = 4 rows and doubles her totals — prevent fan-out!"
                ),
                "hint": (
                    "Pre-aggregate `orders` by `customer_id` and pre-aggregate `refunds` by `customer_id` into separate CTEs/DataFrames "
                    "(establishing a 1:1 grain per customer) BEFORE `LEFT JOIN`ing both onto `customers`."
                ),
                "data": customers_s3,
                "table_name": "customers",
                "extra_tables": {"orders": orders_s3, "refunds": refunds_s3},
                "evaluation_criteria": [
                    "Diagnoses 1:N × 1:N fan-out before writing the join",
                    "Pre-aggregates both child tables to `customer_id` grain (guaranteeing 1:1 joins)",
                    "Preserves customers with zero orders and zero refunds using `COALESCE` / `.fillna(0.0)`",
                ],
                "solution_code": """\
orders_agg = (
    orders.groupby("customer_id", as_index=False)["order_amount"]
    .sum()
    .rename(columns={"order_amount": "gross_revenue"})
)
refunds_agg = (
    refunds.groupby("customer_id", as_index=False)["refund_amount"]
    .sum()
    .rename(columns={"refund_amount": "total_refunds"})
)

result = (
    customers.merge(orders_agg, on="customer_id", how="left")
    .merge(refunds_agg, on="customer_id", how="left")
)
result["gross_revenue"] = result["gross_revenue"].fillna(0.0)
result["total_refunds"] = result["total_refunds"].fillna(0.0)
result["net_revenue"] = result["gross_revenue"] - result["total_refunds"]
result = result.sort_values("customer_id").reset_index(drop=True)
""",
                "full_explanation": r"""
#### 1. Pre-Aggregating `orders` to 1:1 Customer Grain

**`orders_agg = (`**
- `orders_agg =` — binds the collapsed per-customer orders DataFrame so `orders` is guaranteed unique on `customer_id` before joining.
- `(` — opens multi-line parentheses for readable method chaining.

**`orders.groupby("customer_id", as_index=False)["order_amount"]`**
- `orders.groupby("customer_id", as_index=False)` — groups the 1:N `orders` rows by `customer_id` while keeping `customer_id` as a regular column rather than an index.
- `["order_amount"]` — restricts aggregation strictly to the monetary order column.

**`.sum()`**
- `.sum()` — totals all `order_amount` values per customer, collapsing multiple orders (e.g., Alice's `200.0` and `100.0`) into one row (`300.0`).

**`.rename(columns={"order_amount": "gross_revenue"})`**
- `.rename(...)` — renames the aggregated column to `gross_revenue` to match the reconciliation schema.

**`)`**
- `)` — closes the `orders_agg` pipeline.

#### 2. Pre-Aggregating `refunds` to 1:1 Customer Grain

**`refunds_agg = (`**
- `refunds_agg =` — binds the collapsed per-customer refunds DataFrame, eliminating the second 1:N dimension before joining.
- `(` — opens multi-line parentheses for the chained operations.

**`refunds.groupby("customer_id", as_index=False)["refund_amount"]`**
- `refunds.groupby("customer_id", as_index=False)` — groups the 1:N `refunds` rows by `customer_id` while retaining `customer_id` as a regular column.
- `["refund_amount"]` — selects only the refund monetary column for summation.

**`.sum()`**
- `.sum()` — totals all `refund_amount` values per customer (e.g., Alice's `25.0` and `15.0` become `40.0`).

**`.rename(columns={"refund_amount": "total_refunds"})`**
- `.rename(...)` — renames the summed column to `total_refunds`.

**`)`**
- `)` — closes the `refunds_agg` pipeline.

#### 3. Fan-Out-Free 1:1 Left Merges onto `customers`

**`result = (`**
- `result =` — binds the combined customer reconciliation DataFrame.
- `(` — enables multi-line chained `.merge()` calls.

**`customers.merge(orders_agg, on="customer_id", how="left")`**
- `customers.merge(orders_agg, ...)` — joins pre-aggregated `orders_agg` onto `customers` at exact 1:1 grain (zero row multiplication).
- `on="customer_id"` — aligns both DataFrames by customer primary key.
- `how="left"` — preserves customers with zero orders (like Charlie), assigning `NaN` to `gross_revenue`.

**`.merge(refunds_agg, on="customer_id", how="left")`**
- `.merge(refunds_agg, ...)` — joins pre-aggregated `refunds_agg` onto the intermediate result at exact 1:1 grain; because both child tables were already collapsed by `customer_id`, Alice stays 1 row instead of fanning out to `2 × 2 = 4` rows.
- `on="customer_id", how="left"` — matches by `customer_id` while preserving customers with zero refunds as `NaN`.

**`)`**
- `)` — closes the chained merge block.

#### 4. NULL Backfill, Net Revenue Computation, and Final Sort

**`result["gross_revenue"] = result["gross_revenue"].fillna(0.0)`**
- `result["gross_revenue"] =` — overwrites the `gross_revenue` column with its `NaN`-free version.
- `.fillna(0.0)` — replaces missing `NaN` totals (for non-ordering customers like Charlie) with numeric `0.0` before arithmetic.

**`result["total_refunds"] = result["total_refunds"].fillna(0.0)`**
- `result["total_refunds"] =` — overwrites the `total_refunds` column with its `NaN`-free version.
- `.fillna(0.0)` — replaces missing `NaN` refund totals with `0.0` so subtraction does not propagate `NaN`.

**`result["net_revenue"] = result["gross_revenue"] - result["total_refunds"]`**
- `result["net_revenue"] =` — creates the derived `net_revenue` column.
- `result["gross_revenue"] - result["total_refunds"]` — vectorized element-wise subtraction computing net spend per customer safely after both operands were backfilled with `0.0`.

**`result = result.sort_values("customer_id").reset_index(drop=True)`**
- `.sort_values("customer_id")` — orders rows deterministically by `customer_id` ascending.
- `.reset_index(drop=True)` — assigns a clean `0..N-1` integer index and discards the prior index.

#### Putting It Together
`orders` (3 rows: Alice `200.0 + 100.0`, Bob `150.0`) collapses into `orders_agg` with 2 rows (`1: 300.0`, `2: 150.0`). Independently, `refunds` (3 rows: Alice `25.0 + 15.0`, Bob `50.0`) collapses into `refunds_agg` with 2 rows (`1: 40.0`, `2: 50.0`). Left-merging both 1:1 aggregates onto `customers` (Alice `1`, Bob `2`, Charlie `3`) maintains an exact 3-row grain without doubling Alice's numbers. Calling `.fillna(0.0)` turns Charlie's `NaN` revenue and refunds into `0.0`, vectorized subtraction computes `net_revenue`, and sorting yields Alice `(300.0, 40.0, 260.0)`, Bob `(150.0, 50.0, 100.0)`, and Charlie `(0.0, 0.0, 0.0)`.
""",
                "solution_sql": """\
WITH orders_agg AS (
    SELECT
        customer_id,
        SUM(order_amount) AS gross_revenue
    FROM orders
    GROUP BY customer_id
),
refunds_agg AS (
    SELECT
        customer_id,
        SUM(refund_amount) AS total_refunds
    FROM refunds
    GROUP BY customer_id
)
SELECT
    c.customer_id,
    c.customer_name,
    COALESCE(o.gross_revenue, 0.0) AS gross_revenue,
    COALESCE(r.total_refunds, 0.0) AS total_refunds,
    COALESCE(o.gross_revenue, 0.0) - COALESCE(r.total_refunds, 0.0) AS net_revenue
FROM customers c
LEFT JOIN orders_agg o ON c.customer_id = o.customer_id
LEFT JOIN refunds_agg r ON c.customer_id = r.customer_id
ORDER BY c.customer_id;
""",
                "full_explanation_sql": r"""
#### 1. CTE `orders_agg` — Pre-Aggregating Orders to Customer Grain

**`WITH orders_agg AS (`**
- `WITH` — opens the Common Table Expression (CTE) block defining pre-aggregated subqueries.
- `orders_agg AS (` — names the first CTE that collapses the 1:N `orders` table to unique `customer_id` grain.

**`SELECT`**
- `SELECT` — declares the output columns of `orders_agg`.

**`customer_id,`**
- `customer_id` — grouping key that will serve as a unique 1:1 join key in the main query.

**`SUM(order_amount) AS gross_revenue`**
- `SUM(order_amount)` — totals all order amounts for each customer before any join can multiply rows.
- `AS gross_revenue` — aliases the summed column for downstream projection.

**`FROM orders`**
- `FROM orders` — reads raw order rows (multiple rows per customer allowed).

**`GROUP BY customer_id`**
- `GROUP BY customer_id` — enforces exactly one row per ordering customer.

**`),`**
- `),` — closes `orders_agg` and separates it from the next CTE definition.

#### 2. CTE `refunds_agg` — Pre-Aggregating Refunds to Customer Grain

**`refunds_agg AS (`**
- `refunds_agg AS (` — names the second CTE that collapses the independent 1:N `refunds` table to unique `customer_id` grain.

**`SELECT`**
- `SELECT` — declares the output columns of `refunds_agg`.

**`customer_id,`**
- `customer_id` — unique per-customer join key matching `customers.customer_id`.

**`SUM(refund_amount) AS total_refunds`**
- `SUM(refund_amount)` — totals all refund amounts per customer independently of `orders`.
- `AS total_refunds` — names the aggregated refund metric.

**`FROM refunds`**
- `FROM refunds` — scans raw refund transactions.

**`GROUP BY customer_id`**
- `GROUP BY customer_id` — reduces `refunds` to at most one row per customer, preventing a Cartesian `orders × refunds` fan-out.

**`)`**
- `)` — closes the CTE block before the main `SELECT` statement.

#### 3. Source Table & 1:1 Left Joins (`FROM` / `LEFT JOIN`)

**`FROM customers c`**
- `FROM customers c` — sets `customers` (aliased `c`) as the driving table so every customer appears in the final reconciliation.

**`LEFT JOIN orders_agg o ON c.customer_id = o.customer_id`**
- `LEFT JOIN orders_agg o` — attaches pre-aggregated order totals (aliased `o`) at 1:1 grain while keeping customers with zero orders.
- `ON c.customer_id = o.customer_id` — equality join on the unique customer key.

**`LEFT JOIN refunds_agg r ON c.customer_id = r.customer_id`**
- `LEFT JOIN refunds_agg r` — attaches pre-aggregated refund totals (aliased `r`) at 1:1 grain while keeping customers with zero refunds.
- `ON c.customer_id = r.customer_id` — joins directly on `customer_id` with zero row multiplication.

#### 4. NULL-Safe Projection & Net Revenue (`SELECT`)

**`SELECT`**
- `SELECT` — constructs the final reconciliation columns for every customer.

**`c.customer_id,`**
- `c.customer_id` — customer identifier from the preserved left table.

**`c.customer_name,`**
- `c.customer_name` — customer display name from the left table.

**`COALESCE(o.gross_revenue, 0.0) AS gross_revenue,`**
- `COALESCE(o.gross_revenue, 0.0)` — converts `NULL` (when a customer has no row in `orders_agg`) into `0.0`.
- `AS gross_revenue` — outputs the cleaned gross revenue column.

**`COALESCE(r.total_refunds, 0.0) AS total_refunds,`**
- `COALESCE(r.total_refunds, 0.0)` — converts `NULL` (when a customer has no row in `refunds_agg`) into `0.0`.
- `AS total_refunds` — outputs the cleaned refunds column.

**`COALESCE(o.gross_revenue, 0.0) - COALESCE(r.total_refunds, 0.0) AS net_revenue`**
- `COALESCE(...) - COALESCE(...)` — subtracts `NULL`-safe refunds from `NULL`-safe gross revenue; wrapping *both* operands is essential because in SQL any arithmetic involving `NULL` (such as `300.0 - NULL`) evaluates to `NULL`.
- `AS net_revenue` — aliases the final net revenue calculation.

#### 5. Final Ordering (`ORDER BY`)

**`ORDER BY c.customer_id;`**
- `ORDER BY c.customer_id` — sorts the customer reconciliation rows by `customer_id` ascending; `;` terminates the query.

#### Putting It Together
Raw `orders` (3 rows across 2 customers) reduces inside `orders_agg` to 2 customer-grain rows (`1: 300.0`, `2: 150.0`), and raw `refunds` (3 rows across 2 customers) reduces inside `refunds_agg` to 2 customer-grain rows (`1: 40.0`, `2: 50.0`). Joining both CTEs onto `customers` (3 rows) preserves an exact 3-row grain — Alice never fans out into `2 × 2 = 4` rows, and Charlie survives with `NULL`s from both CTEs. `COALESCE(..., 0.0)` replaces Charlie's `NULL`s with `0.0` before subtraction, and `ORDER BY c.customer_id` outputs Alice `(300.0, 40.0, 260.0)`, Bob `(150.0, 50.0, 100.0)`, and Charlie `(0.0, 0.0, 0.0)`.
""",
                "expected_output": pd.DataFrame({
                    "customer_id": [1, 2, 3],
                    "customer_name": ["Alice", "Bob", "Charlie"],
                    "gross_revenue": [300.0, 150.0, 0.0],
                    "total_refunds": [40.0, 50.0, 0.0],
                    "net_revenue": [260.0, 100.0, 0.0],
                }),
                "big_o_explanation": (
                    "**Time:** O(C + O + R) — pre-aggregating avoids the O(O_c × R_c) per-customer Cartesian blowup.\n"
                    "**Space:** O(C) for the collapsed per-customer aggregates."
                ),
                "follow_up_probes": [
                    "How would you write an automated data-quality check in CI/dbt to catch accidental join fan-out?",
                    "What does Pandas `merge(..., validate='one_to_one')` protect you against in production pipelines?",
                ],
            },
        ],
    }
