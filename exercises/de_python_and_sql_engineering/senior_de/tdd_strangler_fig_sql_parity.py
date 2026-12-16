import pandas as pd


def get_exercise():
    legacy_s1 = pd.DataFrame({
        "invoice_id": [101, 102, 103, 104],
        "customer_id": [1, 2, 3, 4],
        "billing_month": ["2026-02-01", "2026-02-01", "2026-02-01", "2026-01-01"],
        "net_revenue": [100.004, 250.50, 75.00, 999.00],
    })
    refactored_s1 = pd.DataFrame({
        "invoice_id": [101, 102, 105, 104],
        "customer_id": [1, 2, 5, 4],
        "billing_month": ["2026-02-01", "2026-02-01", "2026-02-01", "2026-01-01"],
        "net_revenue": [100.001, 249.50, 40.00, 999.00],
    })

    # Stage 2: Refactored model accidentally duplicated invoice_id=202!
    # Standard EXCEPT hides this bug; EXCEPT ALL catches the extra duplicate row.
    legacy_s2 = pd.DataFrame({
        "invoice_id": [201, 202],
        "customer_id": [10, 20],
        "billing_month": ["2026-02-01", "2026-02-01"],
        "net_revenue": [120.00, 80.00],
    })
    refactored_s2 = pd.DataFrame({
        "invoice_id": [201, 202, 202],
        "customer_id": [10, 20, 20],
        "billing_month": ["2026-02-01", "2026-02-01", "2026-02-01"],
        "net_revenue": [120.00, 80.00, 80.00],
    })

    # Stage 3: Full Strangler-Fig cutover audit gate (legacy vs refactored)
    legacy_s3 = pd.DataFrame({
        "invoice_id": [301, 302, 303],
        "customer_id": [10.0, 20.0, None],
        "billing_month": ["2026-02-01", "2026-02-01", "2026-02-01"],
        "net_revenue": [100.00, 200.00, 50.00],
    })
    refactored_s3 = pd.DataFrame({
        "invoice_id": [301, 302, 303, 303],
        "customer_id": [10.0, 20.0, None, None],
        "billing_month": ["2026-02-01", "2026-02-01", "2026-02-01", "2026-02-01"],
        "net_revenue": [100.00, 195.00, 50.00, 50.00],
    })

    return {
        "levels": ["senior"],
        "tags": [
            "tdd",
            "refactoring",
            "strangler-fig",
            "parity-diffing",
            "dbt",
            "sql",
            "pandas",
        ],
        "title": "TDD Refactoring: Strangler-Fig SQL/dbt & Parity Diffing",
        "subtitle": "Symmetric EXCEPT Diff, EXCEPT ALL Duplicate Catch, Revenue & Grain Cutover Audit",
        "description": (
            "You are refactoring a 600-line legacy billing SQL query into modular `stg_ -> int_ -> fct_` dbt models "
            "without silently altering reported revenue. Pair unit tests with **Strangler-Fig historical parity diffing**: "
            "build a symmetric `EXCEPT` diff, catch duplicate-row regressions that `EXCEPT` hides (`EXCEPT ALL`), "
            "and compute a cutover audit summary comparing row counts, distinct keys, and total revenue."
        ),
        "difficulty_level": "senior",
        "source_inspiration": "Senior Analytics & Data Engineering Migration · dbt audit_helper & Shadow-Run Cutovers",
        "data": legacy_s1,
        "table_name": "legacy_billing",
        "extra_tables": {"fct_billing": refactored_s1},
        "allowed_modes": ["SQL", "Python"],
        "hint_python": (
            "Filter both DataFrames to `billing_month == '2026-02-01'`, round `net_revenue` to 2 decimals, "
            "compute set differences `(legacy - refactored)` and `(refactored - legacy)`, and label them `'legacy_only'` / `'refactored_only'`."
        ),
        "hint_sql": (
            "Create CTEs `legacy` and `refactored` filtered to `billing_month = '2026-02-01'` with `ROUND(net_revenue, 2)`, "
            "then `UNION ALL` `(SELECT * FROM legacy EXCEPT SELECT * FROM refactored)` and the reverse."
        ),
        "solution_python": """\
leg = legacy_billing[legacy_billing["billing_month"] == "2026-02-01"][
    ["invoice_id", "customer_id", "net_revenue"]
].copy()
leg["net_revenue"] = leg["net_revenue"].round(2)

ref = fct_billing[fct_billing["billing_month"] == "2026-02-01"][
    ["invoice_id", "customer_id", "net_revenue"]
].copy()
ref["net_revenue"] = ref["net_revenue"].round(2)

leg_set = set(leg.itertuples(index=False, name=None))
ref_set = set(ref.itertuples(index=False, name=None))

rows = []
for inv, cust, rev in sorted(leg_set - ref_set):
    rows.append({"diff_source": "legacy_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})
for inv, cust, rev in sorted(ref_set - leg_set):
    rows.append({"diff_source": "refactored_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})

result = (
    pd.DataFrame(rows, columns=["diff_source", "invoice_id", "customer_id", "net_revenue"])
    .sort_values(["diff_source", "invoice_id"])
    .reset_index(drop=True)
)
""",
        "solution_sql": """\
WITH legacy AS (
    SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue
    FROM legacy_billing
    WHERE billing_month = '2026-02-01'
),
refactored AS (
    SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue
    FROM fct_billing
    WHERE billing_month = '2026-02-01'
)
SELECT 'legacy_only' AS diff_source, invoice_id, customer_id, net_revenue
FROM (SELECT * FROM legacy EXCEPT SELECT * FROM refactored) a
UNION ALL
SELECT 'refactored_only' AS diff_source, invoice_id, customer_id, net_revenue
FROM (SELECT * FROM refactored EXCEPT SELECT * FROM legacy) b
ORDER BY diff_source, invoice_id;
""",
        "deep_dive": (
            "**Why Senior Migrations Combine Unit Tests + Production Parity Diffing (Lead Engineer Perspective):**\n"
            "1. **Two Complementary Testing Layers:** dbt unit tests only catch edge cases you *already thought of* (partial refunds, timezone cutoffs). "
            "Running a shadow-run (**Strangler-Fig**) parity diff across historical partitions catches messy production surprises—duplicate keys, "
            "unexpected NULL customer IDs, and subtle rounding drift—before cutting over BI consumers.\n"
            "2. **The Subtle `EXCEPT` Duplicate Trap:** Standard SQL `EXCEPT` deduplicates rows (set difference). If your refactored query accidentally "
            "emits an exact duplicate row for `invoice_id = 202`, `legacy EXCEPT refactored` and `refactored EXCEPT legacy` BOTH return **0 rows**, "
            "falsely reporting 100% parity while doubling revenue! Always use **`EXCEPT ALL`** (bag difference) OR pair `EXCEPT` with explicit "
            "row-count, distinct-PK, and `SUM(net_revenue)` reconciliation checks (as in `dbt-labs/audit_helper`)."
        ),
        "big_o_explanation": (
            "**Time:** O(L + R) hash-based set/bag difference across filtered historical partitions, plus O(D log D) to sort the D mismatched rows.\n"
            "**Space:** O(L + R) for hash tables of partition rows."
        ),
        "mcq_questions": [
            {
                "question": "When refactoring a 600-line legacy billing SQL query into modular dbt models, why aren't dbt unit tests alone sufficient before cutting over production consumers?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "dbt unit tests cannot test numeric columns", "is_correct": False},
                    {"label": "B", "text": "Unit tests only verify edge cases you explicitly imagined; historical production parity diffing catches unanticipated dirty data (duplicate keys, unexpected NULLs, rounding drift)", "is_correct": True},
                    {"label": "C", "text": "dbt unit tests overwrite production tables on every CI run", "is_correct": False},
                    {"label": "D", "text": "Symmetric `EXCEPT` queries run faster than unit tests on 10 rows", "is_correct": False},
                ],
                "explanation": (
                    "Unit tests validate deterministic business rules rapidly during Red-Green-Refactor development, while Strangler-Fig shadow-run "
                    "parity diffing (`dbt-labs/audit_helper` or symmetric `EXCEPT`) validates your refactored mart against real historical production partitions "
                    "before switching downstream BI dashboards over."
                ),
            },
            {
                "question": "Your refactored SQL model accidentally duplicates an entire row for `invoice_id = 202` (exact same `customer_id` and `net_revenue`). What does a standard symmetric `EXCEPT` query return?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "It flags the duplicate row under `refactored_only` automatically", "is_correct": False},
                    {"label": "B", "text": "It raises a SQL primary-key violation error", "is_correct": False},
                    {"label": "C", "text": "It returns ZERO diff rows because standard SQL `EXCEPT` deduplicates both sides before diffing—hiding the duplicate-row regression", "is_correct": True},
                    {"label": "D", "text": "It returns every row from both tables", "is_correct": False},
                ],
                "explanation": (
                    "Standard `EXCEPT` performs set subtraction (`DISTINCT`), collapsing duplicate copies of `invoice_id = 202` into one row before comparing. "
                    "To catch duplicate regressions during migrations, use `EXCEPT ALL` (multiset difference in Postgres/DuckDB) and/or pair row-level diffs "
                    "with aggregate row-count, distinct-PK, and `SUM(net_revenue)` parity checks."
                ),
            },
            {
                "question": "In a Strangler-Fig migration of a legacy revenue table, what is the safest cutover sequence once your refactored `fct_billing` model passes unit tests?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Drop `legacy_billing` immediately and tell analysts to update their dashboards on Monday", "is_correct": False},
                    {"label": "B", "text": "Shadow-run `fct_billing` alongside `legacy_billing` across historical partitions, assert zero parity/aggregate drift, swap consumers (or repoint a view), and deprecate legacy only after a burn-in window", "is_correct": True},
                    {"label": "C", "text": "Compare only the total row count of the most recent day and delete the legacy query", "is_correct": False},
                    {"label": "D", "text": "Disable `unique` tests during cutover so historical duplicates do not fail CI", "is_correct": False},
                ],
                "explanation": (
                    "A Strangler-Fig cutover keeps the legacy table untouched while running the new model in parallel across historical partitions. "
                    "Once symmetric diffs, grain counts, and aggregate revenue sums reconcile (with any deliberate bug fixes explicitly signed off by Finance), "
                    "you cut over via a view/alias swap and keep an instant rollback path during burn-in."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Symmetric EXCEPT Parity Diff Across a Historical Partition",
                "scenario": (
                    "Compare `legacy_billing` and `fct_billing` strictly for `billing_month = '2026-02-01'`, rounding `net_revenue` to 2 decimal places "
                    "(notice `invoice_id=101` differs only at the 3rd decimal `100.004` vs `100.001`, so it should **match** after rounding!). "
                    "Return all mismatched rows with columns `diff_source` (`'legacy_only'` or `'refactored_only'`), `invoice_id`, `customer_id`, `net_revenue`, "
                    "sorted by `diff_source`, then `invoice_id`."
                ),
                "hint": "Filter both tables to `billing_month = '2026-02-01'` and `ROUND(net_revenue, 2)`, then union `(legacy EXCEPT refactored)` and `(refactored EXCEPT legacy)`.",
                "data": legacy_s1,
                "table_name": "legacy_billing",
                "extra_tables": {"fct_billing": refactored_s1},
                "evaluation_criteria": [
                    "Scopes diff strictly to `billing_month = '2026-02-01'` (ignores `2026-01-01`)",
                    "Applies `ROUND(net_revenue, 2)` so sub-cent noise (`invoice_id=101`) does not trigger false diffs",
                    "Catches value drift (`invoice_id=102`), missing legacy row (`103`), and extra refactored row (`105`)",
                ],
                "solution_code": """\
leg = legacy_billing[legacy_billing["billing_month"] == "2026-02-01"][
    ["invoice_id", "customer_id", "net_revenue"]
].copy()
leg["net_revenue"] = leg["net_revenue"].round(2)

ref = fct_billing[fct_billing["billing_month"] == "2026-02-01"][
    ["invoice_id", "customer_id", "net_revenue"]
].copy()
ref["net_revenue"] = ref["net_revenue"].round(2)

leg_set = set(leg.itertuples(index=False, name=None))
ref_set = set(ref.itertuples(index=False, name=None))

rows = []
for inv, cust, rev in sorted(leg_set - ref_set):
    rows.append({"diff_source": "legacy_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})
for inv, cust, rev in sorted(ref_set - leg_set):
    rows.append({"diff_source": "refactored_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})

result = (
    pd.DataFrame(rows, columns=["diff_source", "invoice_id", "customer_id", "net_revenue"])
    .sort_values(["diff_source", "invoice_id"])
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH legacy AS (
    SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue
    FROM legacy_billing
    WHERE billing_month = '2026-02-01'
),
refactored AS (
    SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue
    FROM fct_billing
    WHERE billing_month = '2026-02-01'
)
SELECT 'legacy_only' AS diff_source, invoice_id, customer_id, net_revenue
FROM (SELECT * FROM legacy EXCEPT SELECT * FROM refactored) a
UNION ALL
SELECT 'refactored_only' AS diff_source, invoice_id, customer_id, net_revenue
FROM (SELECT * FROM refactored EXCEPT SELECT * FROM legacy) b
ORDER BY diff_source, invoice_id;
""",
                "expected_output": pd.DataFrame({
                    "diff_source": ["legacy_only", "legacy_only", "refactored_only", "refactored_only"],
                    "invoice_id": [102, 103, 102, 105],
                    "customer_id": [2, 3, 2, 5],
                    "net_revenue": [250.5, 75.0, 249.5, 40.0],
                }),
                "big_o_explanation": "**Time:** O(L + R) hash-based symmetric difference. **Space:** O(L + R).",
                "follow_up_probes": [
                    "If `customer_id` is `NULL` in both `legacy_billing` and `fct_billing` for the same invoice, how does SQL `EXCEPT` treat `NULL` equality compared to `=`?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Catching Duplicate-Row Regressions with EXCEPT ALL",
                "scenario": (
                    "In `fct_billing`, a bad join accidentally emitted `invoice_id = 202` **twice** with identical columns (`customer_id=20`, `net_revenue=80.0`). "
                    "A naive `EXCEPT` returns 0 rows and hides this $80 overstatement! "
                    "Write a **multiplicity-preserving** symmetric diff (`EXCEPT ALL` in SQL / `collections.Counter` bag difference in Python) "
                    "over `billing_month = '2026-02-01'` so the extra duplicate row is caught as `diff_source = 'refactored_only'`. "
                    "Return `diff_source`, `invoice_id`, `customer_id`, `net_revenue`, sorted by `diff_source, invoice_id`."
                ),
                "hint": "In SQL, replace `EXCEPT` with `EXCEPT ALL`. In Python, compare `Counter(leg_tuples)` vs. `Counter(ref_tuples)` so extra copies survive subtraction.",
                "data": legacy_s2,
                "table_name": "legacy_billing",
                "extra_tables": {"fct_billing": refactored_s2},
                "evaluation_criteria": [
                    "Uses multiset (`EXCEPT ALL` / `Counter`) subtraction instead of deduplicating set subtraction",
                    "Surfaces the single extra duplicate row `(202, 20, 80.0)` under `'refactored_only'`",
                ],
                "solution_code": """\
from collections import Counter

leg = legacy_billing[legacy_billing["billing_month"] == "2026-02-01"][
    ["invoice_id", "customer_id", "net_revenue"]
].copy()
leg["net_revenue"] = leg["net_revenue"].round(2)

ref = fct_billing[fct_billing["billing_month"] == "2026-02-01"][
    ["invoice_id", "customer_id", "net_revenue"]
].copy()
ref["net_revenue"] = ref["net_revenue"].round(2)

leg_bag = Counter(leg.itertuples(index=False, name=None))
ref_bag = Counter(ref.itertuples(index=False, name=None))

rows = []
for row_tuple, count in sorted((leg_bag - ref_bag).items()):
    inv, cust, rev = row_tuple
    for _ in range(count):
        rows.append({"diff_source": "legacy_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})
for row_tuple, count in sorted((ref_bag - leg_bag).items()):
    inv, cust, rev = row_tuple
    for _ in range(count):
        rows.append({"diff_source": "refactored_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})

result = (
    pd.DataFrame(rows, columns=["diff_source", "invoice_id", "customer_id", "net_revenue"])
    .sort_values(["diff_source", "invoice_id"])
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH legacy AS (
    SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue
    FROM legacy_billing
    WHERE billing_month = '2026-02-01'
),
refactored AS (
    SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue
    FROM fct_billing
    WHERE billing_month = '2026-02-01'
)
SELECT 'legacy_only' AS diff_source, invoice_id, customer_id, net_revenue
FROM (SELECT * FROM legacy EXCEPT ALL SELECT * FROM refactored) a
UNION ALL
SELECT 'refactored_only' AS diff_source, invoice_id, customer_id, net_revenue
FROM (SELECT * FROM refactored EXCEPT ALL SELECT * FROM legacy) b
ORDER BY diff_source, invoice_id;
""",
                "expected_output": pd.DataFrame({
                    "diff_source": ["refactored_only"],
                    "invoice_id": [202],
                    "customer_id": [20],
                    "net_revenue": [80.0],
                }),
                "big_o_explanation": "**Time:** O(L + R) hash-bag counting. **Space:** O(L + R).",
                "follow_up_probes": [
                    "Some warehouses (like Snowflake) do not support `EXCEPT ALL`—how can you emulate multiset diffing using `ROW_NUMBER() OVER (PARTITION BY ...)` or `GROUP BY ... COUNT(*)`?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Cutover Audit Summary (Grain, NULLs & Revenue Parity Gate)",
                "scenario": (
                    "Build a cutover reconciliation table comparing `legacy_billing` (`source_name = 'legacy'`) vs. `fct_billing` (`source_name = 'refactored'`) "
                    "for `billing_month = '2026-02-01'`. Return one row per source with:\n"
                    "- `source_name`\n"
                    "- `row_count` (total rows)\n"
                    "- `distinct_invoices` (`COUNT(DISTINCT invoice_id)` — catches duplicate grain immediately!)\n"
                    "- `null_customer_rows` (count of rows where `customer_id IS NULL`)\n"
                    "- `total_net_revenue` (`ROUND(SUM(net_revenue), 2)`)\n"
                    "Sort by `source_name` ascending (`'legacy'`, `'refactored'`)."
                ),
                "hint": "Aggregate each filtered table independently into the 5 audit metrics and `UNION ALL` / `pd.concat` them sorted by `source_name`.",
                "data": legacy_s3,
                "table_name": "legacy_billing",
                "extra_tables": {"fct_billing": refactored_s3},
                "evaluation_criteria": [
                    "Computes row count, distinct PK count, NULL customer count, and rounded total revenue per source",
                    "Immediately exposes both duplicate-row grain (`row_count=4` vs `distinct_invoices=3`) and revenue drift (`395.0` vs `350.0`)",
                ],
                "solution_code": """\
def summarize(df_in, name):
    sub = df_in[df_in["billing_month"] == "2026-02-01"]
    return {
        "source_name": name,
        "row_count": int(len(sub)),
        "distinct_invoices": int(sub["invoice_id"].nunique()),
        "null_customer_rows": int(sub["customer_id"].isna().sum()),
        "total_net_revenue": round(float(sub["net_revenue"].sum()), 2),
    }


result = (
    pd.DataFrame([summarize(legacy_billing, "legacy"), summarize(fct_billing, "refactored")])
    .sort_values("source_name")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
SELECT
    'legacy' AS source_name,
    COUNT(*) AS row_count,
    COUNT(DISTINCT invoice_id) AS distinct_invoices,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customer_rows,
    ROUND(SUM(net_revenue), 2) AS total_net_revenue
FROM legacy_billing
WHERE billing_month = '2026-02-01'
UNION ALL
SELECT
    'refactored' AS source_name,
    COUNT(*) AS row_count,
    COUNT(DISTINCT invoice_id) AS distinct_invoices,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customer_rows,
    ROUND(SUM(net_revenue), 2) AS total_net_revenue
FROM fct_billing
WHERE billing_month = '2026-02-01'
ORDER BY source_name;
""",
                "expected_output": pd.DataFrame({
                    "source_name": ["legacy", "refactored"],
                    "row_count": [3, 4],
                    "distinct_invoices": [3, 3],
                    "null_customer_rows": [1, 2],
                    "total_net_revenue": [350.0, 395.0],
                }),
                "big_o_explanation": "**Time:** O(L + R) single-pass aggregation per table. **Space:** O(U) for distinct invoice counting.",
                "follow_up_probes": [
                    "Why is running this aggregate summary *before* a full row-by-row `EXCEPT` a great cost optimization on multi-terabyte warehouse tables?",
                ],
            },
        ],
    }
