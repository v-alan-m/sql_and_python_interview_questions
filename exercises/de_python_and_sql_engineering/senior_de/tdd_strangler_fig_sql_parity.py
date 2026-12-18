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
                    "**Why B is correct:** Unit tests only validate edge cases you explicitly anticipate during development, whereas Strangler-Fig historical parity diffing validates the refactored model against messy production partitions (catching surprise duplicate keys, unexpected NULLs, and subtle rounding drift) before cutting over BI consumers.\n"
                    "- **A — Wrong:** dbt unit tests support numeric columns natively; their limitation is coverage of unimagined production anomalies, not numeric data types.\n"
                    "- **C — Wrong:** dbt unit tests run against isolated static mock inputs and never overwrite production tables.\n"
                    "- **D — Wrong:** Unit tests on 10-row fixtures run far faster than full-partition warehouse `EXCEPT` diffs, which serve as a complementary production safety gate."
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
                    "**Why C is correct:** Standard SQL `EXCEPT` performs deduplicated set subtraction (`DISTINCT`), collapsing duplicate copies of `invoice_id = 202` into a single row before comparing—so both directions return zero rows and silently hide the overstatement.\n"
                    "- **A — Wrong:** Only multiset `EXCEPT ALL` exposes extra duplicate copies under `refactored_only`; plain `EXCEPT` deduplicates them away.\n"
                    "- **B — Wrong:** `EXCEPT` is a read-only set operator and never enforces primary-key constraints or raises constraint violations.\n"
                    "- **D — Wrong:** `EXCEPT` subtracts matching rows rather than returning a union of every row from both tables."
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
                    "**Why B is correct:** A Strangler-Fig migration runs `fct_billing` in parallel across historical partitions until row diffs, grain counts, and total revenue reconcile, then swaps consumers via a view or alias while keeping the legacy table intact for instant rollback during burn-in.\n"
                    "- **A — Wrong:** Dropping `legacy_billing` immediately destroys your rollback path and breaks downstream dashboards if any hidden parity drift exists.\n"
                    "- **C — Wrong:** Checking only a single day's total row count misses historical partition regressions, value drift, and offsetting missing versus extra rows.\n"
                    "- **D — Wrong:** Disabling `unique` tests silences the exact grain-violation alarms needed to prevent revenue double-counting."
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
                "full_explanation": r"""
#### 1. Partition Filtering & Revenue Rounding (`legacy_billing` & `fct_billing`)

**`leg = legacy_billing[legacy_billing["billing_month"] == "2026-02-01"][["invoice_id", "customer_id", "net_revenue"]].copy()`**
- `legacy_billing["billing_month"] == "2026-02-01"` — boolean filter scoping the audit strictly to the target historical partition (excluding January rows like `invoice_id=104`).
- `legacy_billing[...]` — applies the row filter to the legacy table.
- `[["invoice_id", "customer_id", "net_revenue"]]` — projects only the three comparison columns so both sides share an identical column tuple layout.
- `.copy()` — allocates an independent DataFrame copy so mutating `leg["net_revenue"]` on the next line never triggers Pandas `SettingWithCopyWarning` or alters `legacy_billing`.
- `leg =` — binds the prepared legacy slice.

**`leg["net_revenue"] = leg["net_revenue"].round(2)`**
- `leg["net_revenue"].round(2)` — rounds every legacy revenue figure to 2 decimal places (cents) so sub-cent floating-point noise (`100.004` vs. `100.001`) does not trigger false parity alerts.
- `leg["net_revenue"] =` — overwrites the column on the copied slice in place.

**`ref = fct_billing[fct_billing["billing_month"] == "2026-02-01"][["invoice_id", "customer_id", "net_revenue"]].copy()`**
- `fct_billing["billing_month"] == "2026-02-01"` — applies the exact same partition filter to the refactored dbt mart.
- `[["invoice_id", "customer_id", "net_revenue"]]` — selects the identical three columns in the same order for tuple alignment.
- `.copy()` — creates an isolated copy for safe in-place rounding.
- `ref =` — binds the prepared refactored slice.

**`ref["net_revenue"] = ref["net_revenue"].round(2)`**
- `ref["net_revenue"].round(2)` — rounds refactored revenue values to 2 decimal places symmetrically with `leg` before set comparison.
- `ref["net_revenue"] =` — stores the rounded values back on `ref`.

#### 2. Set Materialization & Symmetric Difference

**`leg_set = set(leg.itertuples(index=False, name=None))`**
- `leg.itertuples(index=False, name=None)` — iterates rows as lightweight plain Python tuples `(invoice_id, customer_id, net_revenue)` while omitting the DataFrame index (`index=False`) and namedtuple wrapper overhead (`name=None`).
- `set(...)` — loads those hashable tuples into a Python `set` for O(1)-average membership and set subtraction (mirroring SQL `EXCEPT`).
- `leg_set =` — stores the unique legacy row set.

**`ref_set = set(ref.itertuples(index=False, name=None))`**
- `ref.itertuples(index=False, name=None)` — converts every refactored row into a matching 3-tuple `(invoice_id, customer_id, net_revenue)`.
- `set(...)` — converts the refactored rows into a hash set bound to `ref_set`.

#### 3. Diff Labeling & Output DataFrame Assembly

**`rows = []`**
- `rows = []` — initializes an accumulator list to collect labeled mismatch dictionaries from both directions of the symmetric diff.

**`for inv, cust, rev in sorted(leg_set - ref_set):`**
- `leg_set - ref_set` — set difference returning rows present in `legacy_billing` but missing (or holding different values) in `fct_billing`.
- `sorted(...)` — sorts mismatched tuples deterministically before iteration.
- `for inv, cust, rev in ...:` — unpacks each 3-tuple into readable local variables (`inv`, `cust`, `rev`).

**`rows.append({"diff_source": "legacy_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})`**
- `rows.append(...)` — appends one labeled diff record tagged `"diff_source": "legacy_only"` along with the unpacked key and revenue fields.

**`for inv, cust, rev in sorted(ref_set - leg_set):`**
- `ref_set - leg_set` — reverse set difference capturing rows present in `fct_billing` that do not match `legacy_billing` (extra rows or drifted revenue values).
- `for inv, cust, rev in sorted(...):` — deterministically iterates and unpacks each refactored-only tuple.

**`rows.append({"diff_source": "refactored_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})`**
- `rows.append(...)` — appends one labeled diff record tagged `"diff_source": "refactored_only"`.

**`result = (`**
- `result =` — assigns the final parity diff DataFrame; `(` starts the multi-line chain.

**`pd.DataFrame(rows, columns=["diff_source", "invoice_id", "customer_id", "net_revenue"])`**
- `pd.DataFrame(rows, columns=[...])` — builds the output DataFrame with an explicit `columns=` schema so even a 0-diff (100% parity) run still produces a valid empty DataFrame with the expected four columns.

**`.sort_values(["diff_source", "invoice_id"])`**
- `.sort_values(["diff_source", "invoice_id"])` — orders all mismatched rows deterministically by `diff_source` ascending (`"legacy_only"` before `"refactored_only"`), then by `invoice_id` ascending.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — assigns a clean `0..N-1` `RangeIndex` without keeping the pre-sort index; `)` closes the expression.

#### Putting It Together
Both `legacy_billing` and `fct_billing` start with 4 rows, and filtering to `"2026-02-01"` drops January `invoice_id=104` (`999.00`) from both sides. Rounding `net_revenue` to 2 decimals turns `101` (`100.004` vs. `100.001`) into `(101, 1, 100.0)` on both sides so it matches and cancels out. `leg_set - ref_set` surfaces `102` (`250.5`, value drift) and `103` (`75.0`, missing from refactored) as `"legacy_only"`, while `ref_set - leg_set` surfaces `102` (`249.5`, drifted value) and `105` (`40.0`, extra refactored row) as `"refactored_only"`, yielding 4 sorted rows in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `legacy` (Scoped & Rounded Legacy Baseline)

**`WITH legacy AS (`**
- `WITH legacy AS (` — opens the first CTE isolating the target historical partition from `legacy_billing`.

**`SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue`**
- `SELECT invoice_id, customer_id,` — projects the invoice key and customer attribute.
- `ROUND(net_revenue, 2) AS net_revenue` — rounds revenue to 2 decimal places and preserves the column name `net_revenue` so sub-cent noise (`100.004` vs. `100.001`) reconciles cleanly.

**`FROM legacy_billing`**
- `FROM legacy_billing` — reads from the existing production legacy table.

**`WHERE billing_month = '2026-02-01'`**
- `WHERE billing_month = '2026-02-01'` — restricts comparison strictly to the February 2026 partition (ignoring `2026-01-01`).

**`),`**
- `),` — closes the `legacy` CTE and chains into the `refactored` CTE.

#### 2. CTE: `refactored` (Scoped & Rounded New Mart)

**`refactored AS (`**
- `refactored AS (` — defines the second CTE representing the candidate refactored dbt mart over the identical partition and schema.

**`SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue`**
- `SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue` — projects the exact same three columns in the same order and rounding precision so `EXCEPT` compares matching column types and positions.

**`FROM fct_billing`**
- `FROM fct_billing` — reads from the refactored mart table.

**`WHERE billing_month = '2026-02-01'`**
- `WHERE billing_month = '2026-02-01'` — applies the identical partition filter to avoid comparing mismatched months.

**`)`**
- `)` — closes the `refactored` CTE.

#### 3. Symmetric `EXCEPT` Branches & `UNION ALL`

**`SELECT 'legacy_only' AS diff_source, invoice_id, customer_id, net_revenue`**
- `'legacy_only' AS diff_source` — attaches a constant provenance label identifying rows present in `legacy` but absent from `refactored`.
- `invoice_id, customer_id, net_revenue` — outputs the three columns of each mismatched row.

**`FROM (SELECT * FROM legacy EXCEPT SELECT * FROM refactored) a`**
- `SELECT * FROM legacy EXCEPT SELECT * FROM refactored` — computes the set difference (rows in `legacy` not matched by an identical row in `refactored`, treating `NULL` = `NULL` as equal under SQL set semantics).
- `( ... ) a` — wraps the set-difference query as derived table alias `a` so the outer `SELECT` can prepend the `'legacy_only'` label.

**`UNION ALL`**
- `UNION ALL` — concatenates the `legacy_only` and `refactored_only` diff rows without a redundant deduplication pass (the constant `diff_source` labels guarantee the two branches are disjoint).

**`SELECT 'refactored_only' AS diff_source, invoice_id, customer_id, net_revenue`**
- `'refactored_only' AS diff_source` — tags rows present in `refactored` that do not appear identically in `legacy`.
- `invoice_id, customer_id, net_revenue` — projects the mismatched refactored columns.

**`FROM (SELECT * FROM refactored EXCEPT SELECT * FROM legacy) b`**
- `SELECT * FROM refactored EXCEPT SELECT * FROM legacy` — computes the reverse set difference to catch extra rows and changed values introduced by the refactored model.
- `( ... ) b` — wraps the reverse diff as derived table alias `b`.

#### 4. Final Deterministic Ordering (`ORDER BY`)

**`ORDER BY diff_source, invoice_id;`**
- `ORDER BY diff_source, invoice_id;` — sorts the combined mismatches by `'legacy_only'` then `'refactored_only'`, and by `invoice_id` ascending within each group, terminating the query.

#### Putting It Together
Each source table begins at 4 rows (`legacy_billing`: `101..104`; `fct_billing`: `101, 102, 105, 104`). The `legacy` and `refactored` CTEs drop `104` (`2026-01-01`), leaving 3 rows each, and round `101`'s revenue (`100.004` and `100.001`) to `100.00`, causing `101` to cancel out in both `EXCEPT` subqueries. Branch `a` outputs 2 `'legacy_only'` rows (`102` at `250.50` and missing `103` at `75.00`), branch `b` outputs 2 `'refactored_only'` rows (`102` at `249.50` and extra `105` at `40.00`), and `UNION ALL` + `ORDER BY` emits all 4 mismatch rows deterministically.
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
                "full_explanation": r"""
#### 1. Imports

**`from collections import Counter`**
- `from collections import Counter` — imports Python's standard-library multiset (bag) dictionary subclass, which counts exact row multiplicities so duplicate rows are preserved during subtraction (unlike `set`, which silently collapses duplicates).

#### 2. Partition Filtering & Revenue Rounding

**`leg = legacy_billing[legacy_billing["billing_month"] == "2026-02-01"][["invoice_id", "customer_id", "net_revenue"]].copy()`**
- `legacy_billing["billing_month"] == "2026-02-01"` — boolean mask scoping the comparison strictly to February 2026 rows.
- `[["invoice_id", "customer_id", "net_revenue"]]` — projects the exact three comparison columns.
- `.copy()` — creates a standalone copy so in-place rounding avoids `SettingWithCopyWarning` and preserves the original `legacy_billing` DataFrame.
- `leg =` — binds the prepared legacy slice.

**`leg["net_revenue"] = leg["net_revenue"].round(2)`**
- `leg["net_revenue"].round(2)` — normalizes legacy revenue to 2 decimal places before counting row occurrences.
- `leg["net_revenue"] =` — updates the copied DataFrame column.

**`ref = fct_billing[fct_billing["billing_month"] == "2026-02-01"][["invoice_id", "customer_id", "net_revenue"]].copy()`**
- `fct_billing["billing_month"] == "2026-02-01"` — applies the identical partition filter to `fct_billing`.
- `[["invoice_id", "customer_id", "net_revenue"]]` — selects matching columns in matching order.
- `.copy()` — allocates an independent copy bound to `ref`.

**`ref["net_revenue"] = ref["net_revenue"].round(2)`**
- `ref["net_revenue"].round(2)` — rounds refactored revenue to 2 decimal places symmetrically with `leg`.

#### 3. Multiset (Bag) Construction

**`leg_bag = Counter(leg.itertuples(index=False, name=None))`**
- `leg.itertuples(index=False, name=None)` — streams every legacy row as a hashable plain tuple `(invoice_id, customer_id, net_revenue)`.
- `Counter(...)` — maps each distinct tuple to its exact frequency count in `legacy_billing` (e.g., `(202, 20, 80.0): 1`).
- `leg_bag =` — binds the legacy multiset.

**`ref_bag = Counter(ref.itertuples(index=False, name=None))`**
- `ref.itertuples(index=False, name=None)` — streams every refactored row as a plain tuple.
- `Counter(...)` — counts exact multiplicities in `fct_billing` (e.g., `(202, 20, 80.0): 2`), retaining the duplicate-row regression.
- `ref_bag =` — binds the refactored multiset.

#### 4. Multiplicity-Preserving Bag Subtraction & Row Expansion

**`rows = []`**
- `rows = []` — initializes the output list of labeled diff dictionaries.

**`for row_tuple, count in sorted((leg_bag - ref_bag).items()):`**
- `leg_bag - ref_bag` — multiset subtraction keeping only tuples whose count in `leg_bag` strictly exceeds their count in `ref_bag` (with surplus value `leg_count - ref_count`; zero or negative counts are automatically dropped).
- `.items()` — returns `(row_tuple, excess_count)` pairs.
- `sorted(...)` — orders pairs deterministically before iteration.
- `for row_tuple, count in ...:` — binds the mismatched tuple and its excess multiplicity.

**`inv, cust, rev = row_tuple`**
- `inv, cust, rev = row_tuple` — unpacks the 3-tuple into `invoice_id`, `customer_id`, and `net_revenue` values.

**`for _ in range(count):`**
- `for _ in range(count):` — repeats `count` times (using throwaway loop variable `_`) so if a row had 2 or 3 extra duplicate copies, every surplus copy is emitted individually just like SQL `EXCEPT ALL`.

**`rows.append({"diff_source": "legacy_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})`**
- `rows.append(...)` — records one `"legacy_only"` dictionary for each surplus legacy copy.

**`for row_tuple, count in sorted((ref_bag - leg_bag).items()):`**
- `ref_bag - leg_bag` — reverse multiset subtraction capturing rows appearing more times in `fct_billing` than in `legacy_billing` (catching the duplicate `invoice_id=202` with `count = 2 - 1 = 1`).
- `for row_tuple, count in sorted((...).items()):` — deterministically iterates over surplus refactored tuples and their excess counts.

**`inv, cust, rev = row_tuple`**
- `inv, cust, rev = row_tuple` — unpacks the refactored row tuple into named fields.

**`for _ in range(count):`**
- `for _ in range(count):` — emits one output row per surplus duplicate copy.

**`rows.append({"diff_source": "refactored_only", "invoice_id": inv, "customer_id": cust, "net_revenue": rev})`**
- `rows.append(...)` — appends a labeled `"refactored_only"` mismatch dictionary.

#### 5. Final DataFrame Construction & Sorting

**`result = (`**
- `result =` — binds the final parity diff DataFrame; `(` starts the multi-line chain.

**`pd.DataFrame(rows, columns=["diff_source", "invoice_id", "customer_id", "net_revenue"])`**
- `pd.DataFrame(rows, columns=[...])` — constructs the DataFrame with explicit column ordering so an empty diff still preserves the 4-column schema.

**`.sort_values(["diff_source", "invoice_id"])`**
- `.sort_values(["diff_source", "invoice_id"])` — sorts diff rows deterministically by `diff_source` then `invoice_id`.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — resets the row index to `0..N-1` cleanly; `)` terminates the expression.

#### Putting It Together
`leg_bag` contains `{(201, 10, 120.0): 1, (202, 20, 80.0): 1}` and `ref_bag` contains `{(201, 10, 120.0): 1, (202, 20, 80.0): 2}`. `leg_bag - ref_bag` is empty because every legacy copy is matched in `ref_bag`. `ref_bag - leg_bag` cancels `201` (`1 - 1 = 0`) and cancels one copy of `202` (`2 - 1 = 1`), leaving `{(202, 20, 80.0): 1}`. The expansion loop emits 1 row labeled `"refactored_only"` for `(202, 20, 80.0)`, catching the duplicate-row regression that a plain `set` diff would have hidden.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `legacy` (Scoped Legacy Multiset)

**`WITH legacy AS (`**
- `WITH legacy AS (` — opens the first CTE preparing the February 2026 rows from `legacy_billing` without deduplicating them.

**`SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue`**
- `SELECT invoice_id, customer_id,` — projects the invoice and customer identifiers.
- `ROUND(net_revenue, 2) AS net_revenue` — normalizes revenue to 2 decimal places under the same column name `net_revenue`.

**`FROM legacy_billing`**
- `FROM legacy_billing` — reads the baseline legacy table.

**`WHERE billing_month = '2026-02-01'`**
- `WHERE billing_month = '2026-02-01'` — filters strictly to the target audit partition.

**`),`**
- `),` — closes the `legacy` CTE and chains into `refactored`.

#### 2. CTE: `refactored` (Scoped Refactored Multiset)

**`refactored AS (`**
- `refactored AS (` — defines the second CTE extracting the matching February 2026 rows from `fct_billing` while preserving all duplicate copies.

**`SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue`**
- `SELECT invoice_id, customer_id, ROUND(net_revenue, 2) AS net_revenue` — aligns column order, types, and 2-decimal rounding with `legacy`.

**`FROM fct_billing`**
- `FROM fct_billing` — reads the candidate refactored mart.

**`WHERE billing_month = '2026-02-01'`**
- `WHERE billing_month = '2026-02-01'` — scopes the refactored table to the exact same billing month.

**`)`**
- `)` — closes the `refactored` CTE.

#### 3. Symmetric `EXCEPT ALL` Bag Subtraction & `UNION ALL`

**`SELECT 'legacy_only' AS diff_source, invoice_id, customer_id, net_revenue`**
- `'legacy_only' AS diff_source` — tags surplus rows that appear more times in `legacy` than in `refactored`.
- `invoice_id, customer_id, net_revenue` — projects the three payload columns of each unmatched row.

**`FROM (SELECT * FROM legacy EXCEPT ALL SELECT * FROM refactored) a`**
- `SELECT * FROM legacy EXCEPT ALL SELECT * FROM refactored` — performs **multiset (bag) subtraction**: if a row appears `m` times in `legacy` and `n` times in `refactored`, `EXCEPT ALL` emits `max(m - n, 0)` copies rather than collapsing duplicates first like plain `EXCEPT`.
- `( ... ) a` — aliases the derived table as `a` so the outer `SELECT` can attach `'legacy_only'`.

**`UNION ALL`**
- `UNION ALL` — stacks both directional bag diffs without deduplicating surplus copies (critical: plain `UNION` would silently collapse multiple excess duplicates back into 1 row!).

**`SELECT 'refactored_only' AS diff_source, invoice_id, customer_id, net_revenue`**
- `'refactored_only' AS diff_source` — tags surplus rows appearing more times in `refactored` than in `legacy`.
- `invoice_id, customer_id, net_revenue` — outputs the mismatched columns.

**`FROM (SELECT * FROM refactored EXCEPT ALL SELECT * FROM legacy) b`**
- `SELECT * FROM refactored EXCEPT ALL SELECT * FROM legacy` — subtracts legacy multiplicities 1-for-1 from refactored multiplicities, surfacing any extra duplicate row injected by a fan-out join.
- `( ... ) b` — aliases the reverse multiset diff as derived table `b`.

#### 4. Final Deterministic Ordering (`ORDER BY`)

**`ORDER BY diff_source, invoice_id;`**
- `ORDER BY diff_source, invoice_id;` — orders all surfaced mismatches deterministically by provenance label and `invoice_id` ascending, terminating the statement.

#### Putting It Together
`legacy` holds 2 rows (`201` once, `202` once) while `refactored` holds 3 rows (`201` once, `202` twice with identical `customer_id=20` and `net_revenue=80.00`). Subquery `a` (`legacy EXCEPT ALL refactored`) cancels both legacy rows 1-for-1 and returns 0 rows. Subquery `b` (`refactored EXCEPT ALL legacy`) cancels the single copy of `201` (`1 - 1 = 0`) and cancels one copy of `202` (`2 - 1 = 1`), leaving exactly 1 surplus row `(202, 20, 80.00)`. `UNION ALL` and `ORDER BY` emit that single `'refactored_only'` row—exposing the duplicate-row revenue inflation that plain `EXCEPT` would have completely missed.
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
                "full_explanation": r"""
#### 1. Reusable Audit Aggregation Helper: `summarize`

**`def summarize(df_in, name):`**
- `def` — declares a reusable pure helper function so both `legacy_billing` and `fct_billing` are evaluated with the exact same metric definitions (preventing logic drift between the two audit sides).
- `summarize` — descriptive name indicating table-to-summary-row aggregation.
- `(df_in, name)` — parameters accepting a billing DataFrame and its provenance label (`"legacy"` or `"refactored"`); `:` opens the function body.

**`sub = df_in[df_in["billing_month"] == "2026-02-01"]`**
- `df_in["billing_month"] == "2026-02-01"` — boolean filter restricting all cutover metrics strictly to the February 2026 partition.
- `df_in[...]` — creates the filtered partition slice without mutating `df_in`.
- `sub =` — binds the scoped DataFrame to a concise local variable reused across all four metric calculations.

**`return {`**
- `return {` — returns a single dictionary representing one audit summary row (five columns) for the given source table.

**`"source_name": name,`**
- `"source_name": name,` — tags the summary row with `"legacy"` or `"refactored"` so stakeholders can compare both tables side-by-side.

**`"row_count": int(len(sub)),`**
- `len(sub)` — counts total rows in the filtered partition (including any duplicate `invoice_id` rows).
- `int(...)` — guarantees a standard Python `int` scalar; paired with `distinct_invoices`, any gap (`row_count > distinct_invoices`) immediately flags a grain violation.

**`"distinct_invoices": int(sub["invoice_id"].nunique()),`**
- `sub["invoice_id"].nunique()` — counts unique non-null `invoice_id` primary keys in the partition.
- `int(...)` — converts the NumPy/Pandas integer into a native Python `int` under key `"distinct_invoices"`.

**`"null_customer_rows": int(sub["customer_id"].isna().sum()),`**
- `sub["customer_id"].isna()` — produces a boolean Series where `True` marks missing (`NaN` / `None`) customer IDs.
- `.sum()` — sums the booleans (`True` as `1`, `False` as `0`) to count rows with missing customer foreign keys.
- `int(...)` — converts the NumPy `int64` sum to a plain Python `int`.

**`"total_net_revenue": round(float(sub["net_revenue"].sum()), 2),`**
- `sub["net_revenue"].sum()` — sums total partition revenue across all rows (capturing both value drift and duplicate-row revenue inflation).
- `float(...)` — converts the NumPy scalar to a native Python `float`.
- `round(..., 2)` — rounds total revenue to 2 decimal places for exact currency comparison.

**`}`**
- `}` — closes the returned audit metrics dictionary.

#### 2. Cutover Table Assembly & Ordering

**`result = (`**
- `result =` — assigns the final 2-row cutover reconciliation DataFrame; `(` begins the multi-line chain.

**`pd.DataFrame([summarize(legacy_billing, "legacy"), summarize(fct_billing, "refactored")])`**
- `[summarize(legacy_billing, "legacy"), summarize(fct_billing, "refactored")]` — invokes the shared helper once per source table, producing a two-element list of uniform metric dictionaries.
- `pd.DataFrame(...)` — converts the two dictionaries into a two-row, five-column audit table.

**`.sort_values("source_name")`**
- `.sort_values("source_name")` — orders the summary rows alphabetically (`"legacy"` first, `"refactored"` second) so output order is guaranteed.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — normalizes the row index to `0, 1` cleanly; `)` completes the assignment.

#### Putting It Together
Calling `summarize(legacy_billing, "legacy")` filters the 3 February rows (`301`, `302`, `303` with one `None` `customer_id`), producing `row_count=3`, `distinct_invoices=3`, `null_customer_rows=1`, and `total_net_revenue=350.0`. Calling `summarize(fct_billing, "refactored")` filters the 4 February rows (`301`, drifted `302` at `195.0`, and duplicated `303` with two `None` `customer_id` rows at `50.0` each), producing `row_count=4`, `distinct_invoices=3`, `null_customer_rows=2`, and `total_net_revenue=395.0`. Wrapping both dicts into `pd.DataFrame(...)` and sorting by `source_name` yields `result`, immediately blocking cutover by exposing both the duplicate grain (`4` vs `3`) and revenue drift (`395.0` vs `350.0`).
""",
                "full_explanation_sql": r"""
#### 1. First Audit Branch: `legacy_billing` Summary

**`SELECT`**
- `SELECT` — begins the aggregate projection collapsing the legacy partition into one reconciliation row.

**`'legacy' AS source_name,`**
- `'legacy' AS source_name,` — emits a constant string literal identifying this summary row as the legacy baseline.

**`COUNT(*) AS row_count,`**
- `COUNT(*)` — counts every row in the filtered partition, including duplicates and rows containing `NULL` values.
- `AS row_count,` — aliases the total row count metric.

**`COUNT(DISTINCT invoice_id) AS distinct_invoices,`**
- `COUNT(DISTINCT invoice_id)` — counts unique non-null primary keys; comparing `row_count` against `distinct_invoices` immediately detects grain-multiplying duplicate rows.
- `AS distinct_invoices,` — aliases the distinct-key metric.

**`SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customer_rows,`**
- `CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END` — conditional indicator expression mapping missing foreign keys (`IS NULL`, never `= NULL`) to `1` and populated keys to `0`.
- `SUM(...)` — totals all `1`s to count rows with missing `customer_id` values (returning `0` on populated partitions instead of skipping rows).
- `AS null_customer_rows,` — aliases the null-key audit metric.

**`ROUND(SUM(net_revenue), 2) AS total_net_revenue`**
- `SUM(net_revenue)` — aggregates total partition revenue across all rows.
- `ROUND(..., 2)` — rounds the aggregate total to 2 decimal places to prevent floating-point representation noise during parity checks.
- `AS total_net_revenue` — aliases the revenue reconciliation column.

**`FROM legacy_billing`**
- `FROM legacy_billing` — reads the legacy baseline table.

**`WHERE billing_month = '2026-02-01'`**
- `WHERE billing_month = '2026-02-01'` — filters the legacy table strictly to the February 2026 audit window before aggregation.

#### 2. Branch Stacking (`UNION ALL`)

**`UNION ALL`**
- `UNION ALL` — vertically combines the single legacy summary row and single refactored summary row into one 2-row comparison table without an unnecessary deduplication pass (the distinct `source_name` constants guarantee uniqueness).

#### 3. Second Audit Branch: `fct_billing` Summary

**`SELECT`**
- `SELECT` — starts the matching aggregate projection for the refactored dbt mart.

**`'refactored' AS source_name,`**
- `'refactored' AS source_name,` — labels this summary row as the candidate refactored model.

**`COUNT(*) AS row_count,`**
- `COUNT(*) AS row_count,` — counts all rows emitted by `fct_billing` for the partition, capturing any duplicate fan-out rows.

**`COUNT(DISTINCT invoice_id) AS distinct_invoices,`**
- `COUNT(DISTINCT invoice_id) AS distinct_invoices,` — counts unique `invoice_id` keys in `fct_billing` so duplicates immediately appear as `row_count > distinct_invoices`.

**`SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customer_rows,`**
- `SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customer_rows,` — counts refactored rows where `customer_id` is `NULL` (exposing duplicated `NULL` rows or broken customer joins).

**`ROUND(SUM(net_revenue), 2) AS total_net_revenue`**
- `ROUND(SUM(net_revenue), 2) AS total_net_revenue` — computes the 2-decimal rounded total revenue of the refactored partition to detect value drift or double-counted revenue.

**`FROM fct_billing`**
- `FROM fct_billing` — reads the refactored mart table.

**`WHERE billing_month = '2026-02-01'`**
- `WHERE billing_month = '2026-02-01'` — applies the identical February 2026 partition filter before aggregating.

#### 4. Final Deterministic Ordering (`ORDER BY`)

**`ORDER BY source_name;`**
- `ORDER BY source_name;` — sorts the combined 2-row result set alphabetically (`'legacy'` then `'refactored'`) across the entire `UNION ALL` output and terminates the SQL statement.

#### Putting It Together
The first branch scans 3 invoice-grain rows in `legacy_billing` (`301` at `100.00`, `302` at `200.00`, `303` with `NULL` customer at `50.00`) and collapses them into 1 summary row: `('legacy', 3, 3, 1, 350.00)`. The second branch scans 4 rows in `fct_billing` (`301` at `100.00`, drifted `302` at `195.00`, and duplicated `303` with two `NULL` customer rows at `50.00` each) and collapses them into 1 summary row: `('refactored', 4, 3, 2, 395.00)`. `UNION ALL` stacks both 1-row aggregates and `ORDER BY source_name` outputs the 2-row cutover gate exposing grain inflation (`row_count=4` vs `distinct_invoices=3`), extra null rows (`2` vs `1`), and revenue drift (`395.00` vs `350.00`).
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
