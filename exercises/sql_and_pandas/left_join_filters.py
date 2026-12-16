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
                    "Because `WHERE` runs after the `LEFT JOIN`, unmatched rows have `o.status = NULL`. "
                    "`NULL = 'completed'` evaluates to UNKNOWN (falsy), eliminating every customer without a completed order."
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
                    "`LEFT JOIN` emits 1 row for Diana with `o.order_id = NULL`. `COUNT(*)` counts rows regardless of NULLs and therefore returns `1` — "
                    "a classic SQL interview bug. `COUNT(o.order_id)` ignores NULL values and accurately returns `0` for unmatched customers."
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
                    "Under SQL three-valued logic, `x NOT IN (1, 2, NULL)` expands to `x != 1 AND x != 2 AND x != NULL`, "
                    "which is never TRUE. `NOT EXISTS` and `LEFT ANTI JOIN` (`IS NULL`) handle NULLs safely."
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
                    "Joining two independent 1:N child tables directly to the same parent creates a per-key Cartesian product "
                    "(M orders × R refunds). Always pre-aggregate each child table to the parent grain (`customer_id`) before joining."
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
