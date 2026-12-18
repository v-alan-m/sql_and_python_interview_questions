import pandas as pd
import numpy as np

def get_exercise():
    base_data = pd.DataFrame({
        "run_id": [1, 2, 3, 4, 5, 6],
        "pipeline_name": ["orders_etl", "users_etl", "payments_etl", "orders_etl", "users_etl", "payments_etl"],
        "run_date": ["2024-03-01", "2024-03-01", "2024-03-01", "2024-03-02", "2024-03-02", "2024-03-02"],
        "rows_processed": [10000, 5000, 8000, 12000, 4800, 0],
        "null_count": [250, 50, 600, 120, 20, 0],
        "duplicate_count": [80, 10, 200, 50, 5, 0],
        "status": ["success", "success", "partial", "success", "success", "failed"],
        "duration_seconds": [120, 90, 180, 115, 85, 5]
    })

    return {
        "levels": ['mid', 'senior'],
        "tags": ['data-quality', 'anomaly-detection', 'window-functions', 'pipelines', 'sql', 'pandas'],
        "title": "Data Quality & Pipeline Monitoring",
        "subtitle": "Defensive Engineering, Anomaly Detection, Rolling Stats",
        "description": "A data platform team discovers that dashboards are showing incorrect numbers. Investigation reveals data quality issues in upstream pipelines: \"Can you build automated data quality checks and a pipeline monitoring summary?\" This tests defensive engineering, anomaly detection, and operational awareness — what separates mid-level from senior DEs.",
        "difficulty_level": "mid_to_senior",
        "source_inspiration": "Airbnb, Uber, Google · Interview Query, Exponent",
        "data": base_data,
        "table_name": "pipeline_runs",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Divide `null_count` by `rows_processed` (and multiply by 100) to get `null_rate`. Do the same for `duplicate_count`. Use `round()` to clean up the output. Watch out for division-by-zero if `rows_processed` is 0.",
        "hint_sql": "Use CASE WHEN rows_processed = 0 THEN NULL ELSE ROUND(...) END to compute null_rate and duplicate_rate.",
        "solution_python": """\
import numpy as np
df["run_date"] = pd.to_datetime(df["run_date"])
safe_rows = df["rows_processed"].replace(0, np.nan)
df["null_rate"] = ((df["null_count"] / safe_rows) * 100).round(2)
df["duplicate_rate"] = ((df["duplicate_count"] / safe_rows) * 100).round(2)

result = df[["run_id", "pipeline_name", "run_date", "rows_processed", "null_count", "duplicate_count", "null_rate", "duplicate_rate"]].copy()
result = result.sort_values(["run_date", "pipeline_name"]).reset_index(drop=True)
""",
        "solution_sql": """\
SELECT
    run_id,
    pipeline_name,
    CAST(run_date AS DATE) AS run_date,
    rows_processed,
    null_count,
    duplicate_count,
    CASE
        WHEN rows_processed = 0 THEN NULL
        ELSE ROUND(null_count * 100.0 / rows_processed, 2)
    END AS null_rate,
    CASE
        WHEN rows_processed = 0 THEN NULL
        ELSE ROUND(duplicate_count * 100.0 / rows_processed, 2)
    END AS duplicate_rate
FROM pipeline_runs
ORDER BY run_date, pipeline_name;
""",
        "deep_dive": "Data quality monitoring often involves aggregating raw logging data to derive metrics. Defensive engineering principles include explicitly handling zero division and building robust exception checks (e.g., failed statuses vs metric thresholds).",
        "big_o_explanation": "Time Complexity: O(N) for vectorized calculations in pandas / table scans in SQL. Space Complexity: O(N) for adding derived columns.",
        "mcq_questions": [
            {
                "question": "What is data lineage and why does it matter?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "The physical location of data on disk", "is_correct": False},
                    {"label": "B", "text": "Tracking data's origin, transformations, and downstream dependencies end-to-end", "is_correct": True},
                    {"label": "C", "text": "The order in which tables were created", "is_correct": False},
                    {"label": "D", "text": "A tool for compressing data", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Data lineage maps where data originates, how each transformation alters it, and which downstream tables or dashboards depend on it, enabling fast root-cause tracing when metrics break.\n"
                    "- **A — Wrong:** Physical disk storage paths belong to infrastructure layout and do not explain transformation logic or downstream dependencies.\n"
                    "- **C — Wrong:** Table creation timestamps record DDL history, not how records flow and transform between upstream sources and downstream consumers.\n"
                    "- **D — Wrong:** Data compression reduces storage footprint and is unrelated to tracking data provenance or dependency graphs."
                )
            },
            {
                "question": "What's the difference between Great Expectations, dbt tests, and custom validation scripts?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "They are all identical tools", "is_correct": False},
                    {"label": "B", "text": "Great Expectations is a dedicated framework; dbt tests are embedded in transformation; custom scripts are ad-hoc", "is_correct": True},
                    {"label": "C", "text": "dbt tests can only check for nulls", "is_correct": False},
                    {"label": "D", "text": "Great Expectations only works with Spark", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Great Expectations provides a standalone validation framework with rich built-in expectations, dbt tests run declaratively inside SQL transformation pipelines, and custom scripts handle bespoke ad-hoc checks.\n"
                    "- **A — Wrong:** Each approach differs substantially in ecosystem integration, maintenance overhead, and where validation executes in the pipeline lifecycle.\n"
                    "- **C — Wrong:** dbt supports `unique`, `not_null`, `accepted_values`, `relationships`, and arbitrary custom SQL singular or generic tests.\n"
                    "- **D — Wrong:** Great Expectations supports multiple execution backends including pandas, SQL databases, and Spark."
                )
            },
            {
                "question": "What is 'data observability'?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Viewing data in a dashboard", "is_correct": False},
                    {"label": "B", "text": "Monitoring freshness, volume, schema, distribution, and lineage", "is_correct": True},
                    {"label": "C", "text": "A type of database index", "is_correct": False},
                    {"label": "D", "text": "Real-time streaming of all data changes", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Data observability adapts software observability to data systems by continuously tracking five core pillars — freshness, volume, schema, distribution, and lineage — to detect silent data failures early.\n"
                    "- **A — Wrong:** Viewing a dashboard is manual BI consumption and fails to proactively detect upstream pipeline or schema regressions.\n"
                    "- **C — Wrong:** Database indexes accelerate query lookups and are storage structures rather than end-to-end health monitoring.\n"
                    "- **D — Wrong:** Real-time streaming is a data transport architecture, whereas observability applies across both batch and streaming pipelines."
                )
            },
            {
                "question": "What is the 'circuit breaker' pattern in data pipelines?",
                "stage_number": 4,
                "options": [
                    {"label": "A", "text": "A hardware component that prevents electrical overload", "is_correct": False},
                    {"label": "B", "text": "An automatic mechanism that stops downstream processing when upstream quality drops", "is_correct": True},
                    {"label": "C", "text": "A way to split pipelines into parallel branches", "is_correct": False},
                    {"label": "D", "text": "A technique for compressing pipeline outputs", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** A data pipeline circuit breaker automatically halts downstream loads or publishes when upstream quality assertions fail, preventing corrupted data from poisoning marts and dashboards.\n"
                    "- **A — Wrong:** While the name comes from electrical engineering, in data pipelines it refers to a software gate rather than physical hardware.\n"
                    "- **C — Wrong:** Splitting work into parallel branches is fan-out orchestration, not a quality-gated halt mechanism.\n"
                    "- **D — Wrong:** Compressing pipeline outputs optimizes storage and network transfer rather than stopping bad data propagation."
                )
            }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Null & Duplicate Detection",
                "scenario": "The data platform team has been asked to produce a daily data quality scorecard. For each pipeline on each run date, calculate the null_rate (null_count / rows_processed) and duplicate_rate (duplicate_count / rows_processed) as percentages rounded to 2 decimal places.",
                "hint": "Divide null_count by rows_processed (and multiply by 100). Use round() or ROUND(). Watch out for division by zero.",
                "data": base_data,
                "evaluation_criteria": [
                    "Handles division by zero gracefully",
                    "Multiplies by 100 for percentages",
                    "Distinguishes count vs rate"
                ],
                "solution_code": """\
import numpy as np
df["run_date"] = pd.to_datetime(df["run_date"])
safe_rows = df["rows_processed"].replace(0, np.nan)
df["null_rate"] = ((df["null_count"] / safe_rows) * 100).round(2)
df["duplicate_rate"] = ((df["duplicate_count"] / safe_rows) * 100).round(2)

result = df[["run_id", "pipeline_name", "run_date", "rows_processed", "null_count", "duplicate_count", "null_rate", "duplicate_rate"]].copy()
result = result.sort_values(["run_date", "pipeline_name"]).reset_index(drop=True)
""",
                "solution_sql": """\
SELECT
    run_id,
    pipeline_name,
    CAST(run_date AS TIMESTAMP) AS run_date,
    rows_processed,
    null_count,
    duplicate_count,
    CASE
        WHEN rows_processed = 0 THEN NULL
        ELSE ROUND(null_count * 100.0 / rows_processed, 2)
    END AS null_rate,
    CASE
        WHEN rows_processed = 0 THEN NULL
        ELSE ROUND(duplicate_count * 100.0 / rows_processed, 2)
    END AS duplicate_rate
FROM pipeline_runs
ORDER BY run_date, pipeline_name;
""",
                "full_explanation": r"""
#### 1. Imports & Date Normalization

**`import numpy as np`**
- `import` — Python keyword loading an external module into the current namespace.
- `numpy as np` — aliases NumPy as `np` so we can reference `np.nan` as a floating-point missing-value sentinel during safe division.

**`df["run_date"] = pd.to_datetime(df["run_date"])`**
- `df["run_date"] =` — overwrites the `"run_date"` column in place on `df` with parsed datetime values.
- `pd.to_datetime(...)` — converts ISO date strings (e.g., `"2024-03-01"`) into true `datetime64[ns]` timestamps so downstream sorting and output schema matching behave chronologically rather than lexicographically.

#### 2. Safe Division & Rate Calculations

**`safe_rows = df["rows_processed"].replace(0, np.nan)`**
- `safe_rows =` — binds a temporary Series acting as a division-safe denominator without mutating the original `rows_processed` column (which must still display `0` in the output).
- `df["rows_processed"]` — selects the integer row-count column for every pipeline run.
- `.replace(0, np.nan)` — swaps every `0` with `np.nan` so dividing by zero yields `NaN` (matching SQL `NULL`) instead of `inf`, `-inf`, or a runtime warning.

**`df["null_rate"] = ((df["null_count"] / safe_rows) * 100).round(2)`**
- `df["null_rate"] =` — attaches a new derived column storing the percentage of null rows per run.
- `df["null_count"] / safe_rows` — performs vectorized element-wise floating-point division; when `safe_rows` is `NaN`, IEEE-754 propagation automatically yields `NaN`.
- `* 100` — converts the `[0, 1]` proportion into a percentage on a `0` to `100` scale.
- `.round(2)` — rounds every computed percentage to 2 decimal places while leaving `NaN` untouched.

**`df["duplicate_rate"] = ((df["duplicate_count"] / safe_rows) * 100).round(2)`**
- `df["duplicate_rate"] =` — attaches a new derived column storing the percentage of duplicate rows per run.
- `df["duplicate_count"] / safe_rows` — divides duplicate counts by the zero-guarded denominator so failed zero-row runs stay `NaN`.
- `* 100` — scales the ratio to percentage points.
- `.round(2)` — rounds each percentage to 2 decimal places.

#### 3. Projection, Ordering & Result Assembly

**`result = df[["run_id", "pipeline_name", "run_date", "rows_processed", "null_count", "duplicate_count", "null_rate", "duplicate_rate"]].copy()`**
- `result =` — initializes the output DataFrame expected by the grading harness.
- `df[[...]]` — double-bracket column projection selecting only the 8 required scorecard columns in exact order, dropping `status` and `duration_seconds`.
- `.copy()` — creates an independent DataFrame copy so subsequent mutations do not trigger `SettingWithCopyWarning`.

**`result = result.sort_values(["run_date", "pipeline_name"]).reset_index(drop=True)`**
- `.sort_values(["run_date", "pipeline_name"])` — sorts rows chronologically by `run_date` first, breaking same-day ties alphabetically by `pipeline_name`.
- `.reset_index(drop=True)` — replaces the scrambled post-sort index with a clean `0..N-1` integer index (`drop=True` prevents the old index from becoming an unwanted column).

#### Putting It Together
All 6 runs in `base_data` have `"run_date"` parsed to `datetime64[ns]`. For `run_id=1` (`orders_etl`, `2024-03-01`, `rows_processed=10000`, `null_count=250`, `duplicate_count=80`), `safe_rows` stays `10000`, producing `null_rate=2.50` and `duplicate_rate=0.80`. For `run_id=3` (`payments_etl`, `2024-03-01`, `8000` rows, `600` nulls, `200` duplicates), the rates become `7.50` and `2.50`. For `run_id=6` (`payments_etl`, `2024-03-02`, `rows_processed=0`), `.replace(0, np.nan)` turns the denominator into `NaN` so both rates safely evaluate to `NaN` while `rows_processed` remains `0`. Finally, projecting the 8 columns and sorting by `["run_date", "pipeline_name"]` yields the deterministic 6-row scorecard in `result`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM pipeline_runs`**
- `FROM` — specifies the input table evaluated first in SQL's logical execution order.
- `pipeline_runs` — raw pipeline execution log table with 1 row per pipeline run (`run_id`, `pipeline_name`, `run_date`, `rows_processed`, `null_count`, `duplicate_count`, `status`, `duration_seconds`).

#### 2. Identity Columns & Timestamp Cast (`SELECT`)

**`SELECT`**
- `SELECT` — opens the projection list defining the exact columns and computed metrics returned for every row.

**`run_id,`**
- `run_id` — unique identifier for each pipeline run, passed through unchanged.

**`pipeline_name,`**
- `pipeline_name` — name of the ETL job (`orders_etl`, `payments_etl`, `users_etl`), passed through for grouping/sorting clarity.

**`CAST(run_date AS TIMESTAMP) AS run_date,`**
- `CAST(... AS TIMESTAMP)` — converts the text `run_date` string (e.g., `'2024-03-01'`) into a SQL `TIMESTAMP` type so date ordering is chronological and matches pandas `datetime64[ns]` output typing.
- `AS run_date` — preserves the original column name in the result schema.

**`rows_processed,`**
- `rows_processed` — raw processed row count retained unchanged even when `0`.

**`null_count,`**
- `null_count` — raw count of null records observed in the run.

**`duplicate_count,`**
- `duplicate_count` — raw count of duplicate records observed in the run.

#### 3. Zero-Guarded Percentage Calculations (`CASE`)

**`CASE WHEN rows_processed = 0 THEN NULL ELSE ROUND(null_count * 100.0 / rows_processed, 2) END AS null_rate,`**
- `CASE ... END` — conditional expression guarding every row before arithmetic runs.
- `WHEN rows_processed = 0 THEN NULL` — intercepts zero-row runs and emits `NULL` instead of triggering a division-by-zero error or `Infinity`.
- `null_count * 100.0` — multiplying by the decimal literal `100.0` (not integer `100`) forces floating-point arithmetic so SQL engines do not perform integer truncation on `null_count / rows_processed`.
- `/ rows_processed` — divides the scaled null count by total rows processed to obtain the percentage.
- `ROUND(..., 2)` — rounds the percentage to 2 decimal places.
- `AS null_rate` — names the derived output column.

**`CASE WHEN rows_processed = 0 THEN NULL ELSE ROUND(duplicate_count * 100.0 / rows_processed, 2) END AS duplicate_rate`**
- `CASE ... END` — applies the identical zero-division guard to duplicate rate calculation.
- `WHEN rows_processed = 0 THEN NULL` — ensures failed zero-row runs produce `NULL`.
- `ELSE ROUND(duplicate_count * 100.0 / rows_processed, 2)` — promotes to float via `100.0`, computes the duplicate percentage, and rounds to 2 decimal places.
- `AS duplicate_rate` — names the second derived rate column.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY run_date, pipeline_name;`**
- `ORDER BY` — sorts the final result set after projection.
- `run_date, pipeline_name` — sorts ascending by the cast `run_date` timestamp first, then alphabetically by `pipeline_name` within each date; `;` terminates the SQL statement.

#### Putting It Together
The query preserves the 1-row-per-run grain of `pipeline_runs` (6 input rows produce 6 output rows). Each row's `run_date` is cast to `TIMESTAMP`, and the two `CASE` expressions compute percentage rates: `run_id=1` (`orders_etl`, `2024-03-01`) evaluates to `null_rate=2.50` and `duplicate_rate=0.80`; `run_id=3` (`payments_etl`, `2024-03-01`) evaluates to `7.50` and `2.50`; and `run_id=6` (`payments_etl`, `2024-03-02`, `rows_processed=0`) hits the `WHEN rows_processed = 0` branch so both rates become `NULL`. Finally, `ORDER BY run_date, pipeline_name` arranges the 6 runs chronologically and alphabetically per day.
""",
                "expected_output": pd.DataFrame({
                    "run_id": [1, 3, 2, 4, 6, 5],
                    "pipeline_name": ["orders_etl", "payments_etl", "users_etl", "orders_etl", "payments_etl", "users_etl"],
                    "run_date": pd.to_datetime(["2024-03-01", "2024-03-01", "2024-03-01", "2024-03-02", "2024-03-02", "2024-03-02"]),
                    "rows_processed": [10000, 8000, 5000, 12000, 0, 4800],
                    "null_count": [250, 600, 50, 120, 0, 20],
                    "duplicate_count": [80, 200, 10, 50, 0, 5],
                    "null_rate": [2.50, 7.50, 1.00, 1.00, float('nan'), 0.42],
                    "duplicate_rate": [0.80, 2.50, 0.20, 0.42, float('nan'), 0.10]
                }),
                "big_o_explanation": "**Time:** O(N) single-pass vectorized operations\n**Space:** O(N) to hold derived rate columns",
                "follow_up_probes": [
                    "What happens in pandas if you divide by zero without replacing zeros first?",
                    "At what null_rate threshold would you stop downstream processing?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Flag Data Quality Violations",
                "scenario": "Leadership wants a simple traffic-light system. Add a quality_flag column: mark a run as 'violation' if null_rate > 5% OR duplicate_rate > 2%, and 'ok' otherwise. Runs with status = 'failed' should always be flagged as 'failed_run'.",
                "hint": "Use np.select() with conditions checked in order: status=='failed', then rate thresholds. In SQL, use multiple CASE WHEN lines.",
                "data": base_data,
                "evaluation_criteria": [
                    "Correct condition ordering (failed status has precedence)",
                    "Correctly uses OR logic for multiple thresholds",
                    "Handles default fallback logic"
                ],
                "solution_code": """\
import numpy as np
df["run_date"] = pd.to_datetime(df["run_date"])
safe_rows = df["rows_processed"].replace(0, np.nan)
df["null_rate"] = ((df["null_count"] / safe_rows) * 100).round(2)
df["duplicate_rate"] = ((df["duplicate_count"] / safe_rows) * 100).round(2)

conditions = [
    df["status"] == "failed",
    (df["null_rate"] > 5) | (df["duplicate_rate"] > 2)
]
choices = ["failed_run", "violation"]
df["quality_flag"] = np.select(conditions, choices, default="ok")

result = df[["run_id", "pipeline_name", "run_date", "null_rate", "duplicate_rate", "status", "quality_flag"]].copy()
result = result.sort_values(["run_date", "pipeline_name"]).reset_index(drop=True)
""",
                "solution_sql": """\
WITH Rates AS (
    SELECT
        run_id,
        pipeline_name,
        CAST(run_date AS TIMESTAMP) AS run_date,
        status,
        CASE WHEN rows_processed = 0 THEN NULL
             ELSE ROUND(null_count * 100.0 / rows_processed, 2) END AS null_rate,
        CASE WHEN rows_processed = 0 THEN NULL
             ELSE ROUND(duplicate_count * 100.0 / rows_processed, 2) END AS duplicate_rate
    FROM pipeline_runs
)
SELECT
    run_id,
    pipeline_name,
    run_date,
    null_rate,
    duplicate_rate,
    status,
    CASE
        WHEN status = 'failed' THEN 'failed_run'
        WHEN null_rate > 5 OR duplicate_rate > 2 THEN 'violation'
        ELSE 'ok'
    END AS quality_flag
FROM Rates
ORDER BY run_date, pipeline_name;
""",
                "full_explanation": r"""
#### 1. Imports, Date Normalization & Safe Quality Rates

**`import numpy as np`**
- `import numpy as np` — loads NumPy under the standard `np` alias for both `np.nan` (zero-division safety) and `np.select()` (vectorized multi-branch classification).

**`df["run_date"] = pd.to_datetime(df["run_date"])`**
- `df["run_date"] =` — replaces the raw string column with parsed timestamps.
- `pd.to_datetime(df["run_date"])` — converts date strings like `"2024-03-01"` to `datetime64[ns]` so sorting is strictly chronological and matches expected output types.

**`safe_rows = df["rows_processed"].replace(0, np.nan)`**
- `safe_rows =` — creates a zero-safe denominator Series without modifying `df["rows_processed"]`.
- `.replace(0, np.nan)` — replaces `0` with `np.nan` so dividing by zero produces `NaN` rather than `inf` or an exception.

**`df["null_rate"] = ((df["null_count"] / safe_rows) * 100).round(2)`**
- `df["null_count"] / safe_rows` — computes element-wise null proportion, propagating `NaN` when `rows_processed` was `0`.
- `* 100` and `.round(2)` — scales the ratio to a percentage rounded to 2 decimal places and assigns it to `df["null_rate"]`.

**`df["duplicate_rate"] = ((df["duplicate_count"] / safe_rows) * 100).round(2)`**
- `df["duplicate_count"] / safe_rows` — computes element-wise duplicate proportion safely against zero-row runs.
- `* 100` and `.round(2)` — converts to a 2-decimal percentage stored in `df["duplicate_rate"]`.

#### 2. Priority-Ordered Quality Flagging (`np.select`)

**`conditions = [df["status"] == "failed", (df["null_rate"] > 5) | (df["duplicate_rate"] > 2)]`**
- `conditions = [...]` — ordered list of boolean Series evaluated sequentially by `np.select()`; the **first** `True` condition wins for each row.
- `df["status"] == "failed"` — highest-precedence condition ensuring failed runs always receive `"failed_run"` regardless of their rate values (including `NaN`).
- `(df["null_rate"] > 5) | (df["duplicate_rate"] > 2)` — second condition combining both quality thresholds using pandas' element-wise bitwise OR (`|`, not Python's scalar `or`); parentheses around each comparison are mandatory because `|` has higher operator precedence than `>`. Note that comparing `NaN > 5` evaluates to `False`, so missing rates never falsely trigger a violation.

**`choices = ["failed_run", "violation"]`**
- `choices = [...]` — parallel list of string labels mapped 1-to-1 by position to `conditions` (`index 0 -> "failed_run"`, `index 1 -> "violation"`).

**`df["quality_flag"] = np.select(conditions, choices, default="ok")`**
- `np.select(conditions, choices, default="ok")` — vectorized multi-branch `if/elif/else` assigning `"failed_run"` when condition 0 is `True`, `"violation"` when condition 0 is `False` and condition 1 is `True`, and falling back to `default="ok"` for every remaining row.
- `df["quality_flag"] =` — stores the resulting flag array as a new column on `df`.

#### 3. Projection, Ordering & Result Assembly

**`result = df[["run_id", "pipeline_name", "run_date", "null_rate", "duplicate_rate", "status", "quality_flag"]].copy()`**
- `df[[...]]` — selects the 7 required output columns in schema order, omitting raw counts and duration.
- `.copy()` — materializes an independent DataFrame copy to avoid view-mutation warnings.

**`result = result.sort_values(["run_date", "pipeline_name"]).reset_index(drop=True)`**
- `.sort_values(["run_date", "pipeline_name"])` — orders rows by `run_date` ascending, breaking ties alphabetically by `pipeline_name`.
- `.reset_index(drop=True)` — assigns a clean `0..N-1` index and discards the pre-sort index.

#### Putting It Together
Each of the 6 runs in `base_data` gets `null_rate` and `duplicate_rate` computed safely before `np.select()` evaluates rules top-to-bottom. `run_id=1` (`orders_etl`, `status="success"`, `null_rate=2.50`, `duplicate_rate=0.80`) fails both conditions and receives `"ok"`. `run_id=3` (`payments_etl`, `status="partial"`, `null_rate=7.50`, `duplicate_rate=2.50`) skips condition 0 and matches condition 1, yielding `"violation"`. `run_id=6` (`payments_etl`, `status="failed"`, `rows_processed=0`, `NaN` rates) hits condition 0 immediately and receives `"failed_run"`. Sorting by `["run_date", "pipeline_name"]` produces the 6-row traffic-light scorecard in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `Rates` (Per-Run Metric Calculation)

**`WITH Rates AS (`**
- `WITH ... AS (` — defines a Common Table Expression (CTE) named `Rates` so `null_rate` and `duplicate_rate` are computed once and referenced cleanly by alias in the outer `CASE` statement without repeating division formulas.

**`SELECT run_id, pipeline_name, CAST(run_date AS TIMESTAMP) AS run_date, status,`**
- `run_id, pipeline_name, status` — carries forward the run identifier, job name, and execution status needed for classification and output.
- `CAST(run_date AS TIMESTAMP) AS run_date` — converts string dates to `TIMESTAMP` for chronological ordering and schema parity.

**`CASE WHEN rows_processed = 0 THEN NULL ELSE ROUND(null_count * 100.0 / rows_processed, 2) END AS null_rate,`**
- `WHEN rows_processed = 0 THEN NULL` — prevents division-by-zero errors on failed runs with zero rows.
- `null_count * 100.0 / rows_processed` — uses decimal `100.0` to force floating-point division (preventing integer truncation) and express the ratio as a percentage.
- `ROUND(..., 2) AS null_rate` — rounds to 2 decimal places and exposes the column as `null_rate`.

**`CASE WHEN rows_processed = 0 THEN NULL ELSE ROUND(duplicate_count * 100.0 / rows_processed, 2) END AS duplicate_rate`**
- `WHEN rows_processed = 0 THEN NULL` — returns `NULL` for zero-row runs.
- `ROUND(duplicate_count * 100.0 / rows_processed, 2) AS duplicate_rate` — computes the rounded duplicate percentage as `duplicate_rate`.

**`FROM pipeline_runs )`**
- `FROM pipeline_runs` — reads all rows from the raw pipeline run log table; `)` closes the `Rates` CTE.

#### 2. Outer Projection & Traffic-Light Classification (`SELECT` / `CASE`)

**`SELECT run_id, pipeline_name, run_date, null_rate, duplicate_rate, status,`**
- `SELECT ...` — outputs the 6 descriptive and metric columns from `Rates` in required order.

**`CASE`**
- `CASE` — begins a top-down short-circuiting conditional expression; SQL returns the result of the first matching `WHEN` branch.

**`WHEN status = 'failed' THEN 'failed_run'`**
- `WHEN status = 'failed'` — placed first so failed runs always take precedence and receive `'failed_run'` before any rate comparisons occur.

**`WHEN null_rate > 5 OR duplicate_rate > 2 THEN 'violation'`**
- `null_rate > 5 OR duplicate_rate > 2` — flags a run as `'violation'` if either quality threshold is exceeded; under SQL three-valued logic, `NULL > 5` evaluates to `UNKNOWN` (not true), so zero-row runs with `NULL` rates never falsely match this branch.

**`ELSE 'ok' END AS quality_flag`**
- `ELSE 'ok'` — default fallback for healthy runs that neither failed nor breached a threshold.
- `END AS quality_flag` — closes the `CASE` expression and aliases the traffic-light column as `quality_flag`.

#### 3. Source & Final Ordering (`FROM` / `ORDER BY`)

**`FROM Rates`**
- `FROM Rates` — reads the enriched intermediate rows materialized by the `Rates` CTE.

**`ORDER BY run_date, pipeline_name;`**
- `ORDER BY run_date, pipeline_name` — sorts output rows ascending by `run_date` and alphabetically by `pipeline_name` within each date; `;` terminates the query.

#### Putting It Together
The table grain stays 1 row per pipeline run throughout: 6 raw rows from `pipeline_runs` become 6 metric-enriched rows in `Rates`, and the outer query appends `quality_flag` to each of those 6 rows. Specifically, `run_id=1` (`orders_etl`, `2.50%` nulls, `0.80%` duplicates, `'success'`) falls through to `'ok'`; `run_id=3` (`payments_etl`, `7.50%` nulls, `2.50%` duplicates, `'partial'`) triggers the second `WHEN` branch for `'violation'`; and `run_id=6` (`payments_etl`, `NULL` rates, `'failed'`) matches the first `WHEN` branch for `'failed_run'`, with all 6 rows returned in `(run_date, pipeline_name)` order.
""",
                "expected_output": pd.DataFrame({
                    "run_id": [1, 3, 2, 4, 6, 5],
                    "pipeline_name": ["orders_etl", "payments_etl", "users_etl", "orders_etl", "payments_etl", "users_etl"],
                    "run_date": pd.to_datetime(["2024-03-01", "2024-03-01", "2024-03-01", "2024-03-02", "2024-03-02", "2024-03-02"]),
                    "null_rate": [2.50, 7.50, 1.00, 1.00, float('nan'), 0.42],
                    "duplicate_rate": [0.80, 2.50, 0.20, 0.42, float('nan'), 0.10],
                    "status": ["success", "partial", "success", "success", "failed", "success"],
                    "quality_flag": ["ok", "violation", "ok", "ok", "failed_run", "ok"]
                }),
                "big_o_explanation": "**Time:** O(N) vectorized conditions via np.select()\n**Space:** O(N) for column persistence",
                "follow_up_probes": [
                    "Why does the order of conditions matter?",
                    "How would you integrate this logic to page an on-call engineer?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Anomaly Detection (Z-Score)",
                "scenario": "Catch sudden pipeline volume spikes: compute a 7-day rolling mean and std_dev of rows_processed for 'orders_etl', and flag runs where the Z-score is > 2 standard deviations away.",
                "hint": "Use df.rolling(window=7, min_periods=3). In SQL, use AVG() OVER (ROWS BETWEEN 6 PRECEDING AND CURRENT ROW).",
                "data": pd.DataFrame({
                    "run_id": [1, 2, 3, 4, 5, 6, 7, 8],
                    "pipeline_name": ["orders_etl"] * 8,
                    "run_date": ["2024-03-01", "2024-03-02", "2024-03-03", "2024-03-04", "2024-03-05", "2024-03-06", "2024-03-07", "2024-03-08"],
                    "rows_processed": [11000, 10800, 11200, 10900, 11100, 11050, 950, 11200],
                    "null_count": [100, 90, 110, 95, 105, 98, 800, 102],
                    "duplicate_count": [50, 45, 55, 48, 52, 50, 400, 51],
                    "status": ["success", "success", "success", "success", "success", "success", "partial", "success"],
                    "duration_seconds": [120, 118, 122, 119, 121, 120, 300, 121]
                }),
                "evaluation_criteria": [
                    "Proper window definition (7 days prior + current limit, min periods 3)",
                    "Correct formulation of Z-Score formula",
                    "Absolute value threshold check |Z| > 2"
                ],
                "solution_code": """\
orders = df[df["pipeline_name"] == "orders_etl"].copy()
orders["run_date"] = pd.to_datetime(orders["run_date"])
orders = orders.sort_values("run_date").reset_index(drop=True)

orders["rolling_mean"] = orders["rows_processed"].rolling(window=7, min_periods=3).mean().round(2)
orders["rolling_std"] = orders["rows_processed"].rolling(window=7, min_periods=3).std().round(2)

orders["z_score"] = ((orders["rows_processed"] - orders["rolling_mean"]) / orders["rolling_std"]).round(3)

orders["is_anomaly"] = orders["z_score"].abs() > 2

# Fill nan with False so tests can match it clearly, but actually pandas does False for nan > 2, lets fill is_anomaly
orders["is_anomaly"] = orders["is_anomaly"].fillna(False)

result = orders[["run_id", "pipeline_name", "run_date", "rows_processed",
                  "rolling_mean", "rolling_std", "z_score", "is_anomaly"]].copy()
result = result.reset_index(drop=True)
""",
                "solution_sql": """\
WITH RollingStats AS (
    SELECT
        run_id,
        pipeline_name,
        CAST(run_date AS TIMESTAMP) AS run_date,
        rows_processed,
        AVG(rows_processed) OVER (
            PARTITION BY pipeline_name
            ORDER BY run_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) AS raw_rolling_mean,
        STDDEV_SAMP(rows_processed) OVER (
            PARTITION BY pipeline_name
            ORDER BY run_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) AS raw_rolling_std,
        COUNT(rows_processed) OVER (
            PARTITION BY pipeline_name
            ORDER BY run_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) as cnt
    FROM pipeline_runs
    WHERE pipeline_name = 'orders_etl'
)
SELECT
    run_id,
    pipeline_name,
    run_date,
    rows_processed,
    CASE WHEN cnt < 3 THEN NULL ELSE ROUND(raw_rolling_mean, 2) END AS rolling_mean,
    CASE WHEN cnt < 3 THEN NULL ELSE ROUND(raw_rolling_std, 2) END AS rolling_std,
    CASE
        WHEN cnt < 3 OR raw_rolling_std IS NULL OR raw_rolling_std = 0 THEN NULL
        ELSE ROUND((rows_processed - raw_rolling_mean) / raw_rolling_std, 3)
    END AS z_score,
    CASE
        WHEN cnt < 3 OR raw_rolling_std IS NULL OR raw_rolling_std = 0 THEN FALSE
        WHEN ABS((rows_processed - raw_rolling_mean) / raw_rolling_std) > 2 THEN TRUE
        ELSE FALSE
    END AS is_anomaly
FROM RollingStats
ORDER BY run_date;
""",
                "full_explanation": r"""
#### 1. Pipeline Filtering & Chronological Preparation

**`orders = df[df["pipeline_name"] == "orders_etl"].copy()`**
- `df["pipeline_name"] == "orders_etl"` — produces a boolean mask isolating only the target `orders_etl` pipeline so statistics are never polluted by other jobs' row volumes.
- `df[...].copy()` — filters the DataFrame and creates an explicit copy so adding derived columns to `orders` avoids `SettingWithCopyWarning`.

**`orders["run_date"] = pd.to_datetime(orders["run_date"])`**
- `pd.to_datetime(orders["run_date"])` — converts date strings into `datetime64[ns]` values for true chronological sorting and output type consistency.

**`orders = orders.sort_values("run_date").reset_index(drop=True)`**
- `.sort_values("run_date")` — orders rows chronologically before applying `.rolling()`; because integer-window `.rolling(window=7)` slides by positional row order, unsorted rows would corrupt the trailing baseline.
- `.reset_index(drop=True)` — establishes a sequential `0..N-1` index after filtering and sorting.

#### 2. 7-Day Rolling Baseline Statistics

**`orders["rolling_mean"] = orders["rows_processed"].rolling(window=7, min_periods=3).mean().round(2)`**
- `.rolling(window=7, min_periods=3)` — creates a trailing window covering the current row plus up to 6 prior rows; `min_periods=3` emits `NaN` for the first two runs so premature statistics on 1–2 observations cannot trigger noisy alerts.
- `.mean()` — computes the arithmetic mean of `rows_processed` inside each valid window.
- `.round(2)` — rounds the rolling mean to 2 decimal places before storing in `orders["rolling_mean"]`.

**`orders["rolling_std"] = orders["rows_processed"].rolling(window=7, min_periods=3).std().round(2)`**
- `.rolling(window=7, min_periods=3)` — applies the identical 7-row trailing window with a 3-observation minimum.
- `.std()` — computes the **sample** standard deviation (`ddof=1` by default in pandas, dividing by `n - 1` to match SQL `STDDEV_SAMP`).
- `.round(2)` — rounds the rolling standard deviation to 2 decimal places.

#### 3. Z-Score Computation & Two-Tailed Anomaly Flagging

**`orders["z_score"] = ((orders["rows_processed"] - orders["rolling_mean"]) / orders["rolling_std"]).round(3)`**
- `orders["rows_processed"] - orders["rolling_mean"]` — measures how many rows the current run deviates above or below its trailing rolling average.
- `/ orders["rolling_std"]` — normalizes that deviation into units of standard deviations (`Z = (x - mean) / std`); rows with `NaN` mean/std automatically propagate `NaN`.
- `.round(3)` — rounds each Z-score to 3 decimal places.

**`orders["is_anomaly"] = orders["z_score"].abs() > 2`**
- `.abs()` — takes the absolute magnitude `|Z|` so both sudden volume spikes (`Z > +2`) and sudden volume collapses (`Z < -2`) are detected symmetrically.
- `> 2` — applies the strict 2-standard-deviation anomaly threshold, producing a boolean Series (`NaN > 2` evaluates to `False`).

**`orders["is_anomaly"] = orders["is_anomaly"].fillna(False)`**
- `.fillna(False)` — defensively coerces any missing boolean entries to `False` so downstream alerting and test assertions receive a clean, non-null boolean column.

#### 4. Projection & Result Assembly

**`result = orders[["run_id", "pipeline_name", "run_date", "rows_processed", "rolling_mean", "rolling_std", "z_score", "is_anomaly"]].copy()`**
- `orders[[...]]` — projects the exact 8 monitoring columns required by the schema, dropping `null_count`, `duplicate_count`, `status`, and `duration_seconds`.
- `.copy()` — isolates `result` from `orders`.

**`result = result.reset_index(drop=True)`**
- `.reset_index(drop=True)` — guarantees a contiguous `0..N-1` index on the final DataFrame.

#### Putting It Together
The 8 `orders_etl` runs sort chronologically from `2024-03-01` through `2024-03-08`. Runs `1` and `2` have fewer than `min_periods=3` observations, so `rolling_mean`, `rolling_std`, and `z_score` are `NaN` and `is_anomaly` is `False`. Starting at `run_id=3` (`rows_processed=11200`), the 3-day window `[11000, 10800, 11200]` produces `rolling_mean=11000.00`, `rolling_std=200.00`, and `z_score=1.000` (`False`). On `run_id=7` (`2024-03-07`), volume crashes to `950`: across the full 7-day window, `rolling_mean=9571.43` and `rolling_std=3803.93`, yielding `z_score=-2.266`; since `|-2.266| > 2`, `is_anomaly` flips to `True`. On `run_id=8`, volume recovers to `11200` (`z_score=0.419`, `False`), producing the 8-row anomaly report in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RollingStats` (7-Row Trailing Window Metrics)

**`WITH RollingStats AS (`**
- `WITH RollingStats AS (` — defines a CTE computing raw unrounded window statistics and window row counts so the outer query can enforce `min_periods = 3` and zero-variance guards cleanly without nested window functions.

**`SELECT run_id, pipeline_name, CAST(run_date AS TIMESTAMP) AS run_date, rows_processed,`**
- `run_id, pipeline_name, rows_processed` — retains run identity and observed row volume.
- `CAST(run_date AS TIMESTAMP) AS run_date` — casts date text to `TIMESTAMP` for chronological ordering and pandas parity.

**`AVG(rows_processed) OVER (PARTITION BY pipeline_name ORDER BY run_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS raw_rolling_mean,`**
- `AVG(rows_processed) OVER (...)` — computes the moving mean without collapsing rows.
- `PARTITION BY pipeline_name` — isolates the window per pipeline so multiple pipelines would never bleed into each other's baseline.
- `ORDER BY run_date` — defines chronological progression inside the window.
- `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` — specifies a physical frame of up to 7 rows (6 preceding rows plus the current row), matching pandas `.rolling(window=7)`.
- `AS raw_rolling_mean` — keeps full floating-point precision for accurate downstream Z-score division.

**`STDDEV_SAMP(rows_processed) OVER (PARTITION BY pipeline_name ORDER BY run_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS raw_rolling_std,`**
- `STDDEV_SAMP(rows_processed)` — computes **sample** standard deviation (`n - 1` denominator), matching pandas `.std()` (`ddof=1`) and returning `NULL` when only 1 row exists in the frame.
- `OVER (PARTITION BY pipeline_name ORDER BY run_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` — evaluates over the exact same 7-row trailing frame.
- `AS raw_rolling_std` — stores full-precision sample standard deviation.

**`COUNT(rows_processed) OVER (PARTITION BY pipeline_name ORDER BY run_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as cnt`**
- `COUNT(rows_processed) OVER (...)` — counts how many non-null observations populate the current trailing frame (`1`, `2`, `3`, ..., capped at `7`), enabling SQL to enforce `min_periods = 3`.
- `as cnt` — aliases the frame observation count.

**`FROM pipeline_runs WHERE pipeline_name = 'orders_etl' )`**
- `FROM pipeline_runs` — reads the pipeline execution table.
- `WHERE pipeline_name = 'orders_etl'` — filters to `orders_etl` **before** window functions execute, narrowing the working set immediately; `)` closes `RollingStats`.

#### 2. Outer Projection, Warmup Guard & Z-Score Classification

**`SELECT run_id, pipeline_name, run_date, rows_processed,`**
- `SELECT ...` — emits the 4 base columns for every run.

**`CASE WHEN cnt < 3 THEN NULL ELSE ROUND(raw_rolling_mean, 2) END AS rolling_mean,`**
- `WHEN cnt < 3 THEN NULL` — suppresses unreliable 1-row and 2-row averages (emulating `min_periods=3`).
- `ELSE ROUND(raw_rolling_mean, 2) END AS rolling_mean` — rounds valid rolling means to 2 decimal places.

**`CASE WHEN cnt < 3 THEN NULL ELSE ROUND(raw_rolling_std, 2) END AS rolling_std,`**
- `WHEN cnt < 3 THEN NULL` — suppresses premature standard deviations during the first two runs.
- `ELSE ROUND(raw_rolling_std, 2) END AS rolling_std` — rounds valid sample standard deviations to 2 decimal places.

**`CASE WHEN cnt < 3 OR raw_rolling_std IS NULL OR raw_rolling_std = 0 THEN NULL ELSE ROUND((rows_processed - raw_rolling_mean) / raw_rolling_std, 3) END AS z_score,`**
- `WHEN cnt < 3 OR raw_rolling_std IS NULL OR raw_rolling_std = 0 THEN NULL` — guards against warmup windows and zero-variance plateaus (constant volume every day) where dividing by `0` would raise an error.
- `ROUND((rows_processed - raw_rolling_mean) / raw_rolling_std, 3)` — computes the standardized Z-score using unrounded raw stats and rounds the final score to 3 decimal places.
- `END AS z_score` — names the Z-score column.

**`CASE WHEN cnt < 3 OR raw_rolling_std IS NULL OR raw_rolling_std = 0 THEN FALSE WHEN ABS((rows_processed - raw_rolling_mean) / raw_rolling_std) > 2 THEN TRUE ELSE FALSE END AS is_anomaly`**
- First `WHEN` — explicitly returns `FALSE` (never `NULL`) when a valid Z-score cannot be computed.
- `WHEN ABS((rows_processed - raw_rolling_mean) / raw_rolling_std) > 2 THEN TRUE` — uses `ABS(...)` for two-tailed detection of both sudden drops and spikes exceeding 2 standard deviations.
- `ELSE FALSE END AS is_anomaly` — marks all normal runs `FALSE` and aliases the boolean flag as `is_anomaly`.

#### 3. Source & Final Ordering (`FROM` / `ORDER BY`)

**`FROM RollingStats`**
- `FROM RollingStats` — consumes the window-enriched rows from the CTE.

**`ORDER BY run_date;`**
- `ORDER BY run_date;` — returns the time series in ascending chronological order.

#### Putting It Together
The grain remains 1 row per `orders_etl` run throughout: 8 filtered rows from `pipeline_runs` enter `RollingStats`, where each row gains its trailing 7-row `raw_rolling_mean`, `raw_rolling_std`, and `cnt`. In the outer query, `run_id=1` (`cnt=1`) and `run_id=2` (`cnt=2`) emit `NULL` metrics and `is_anomaly=FALSE`; `run_id=3` (`cnt=3`) becomes the first active baseline (`rolling_mean=11000.00`, `rolling_std=200.00`, `z_score=1.000`, `FALSE`); and `run_id=7` (`rows_processed=950`) drops sharply to `z_score=-2.266`, satisfying `ABS(z) > 2` and flipping `is_anomaly` to `TRUE` before `ORDER BY run_date` outputs all 8 rows chronologically.
""",
                "expected_output": pd.DataFrame({
                    "run_id": [1, 2, 3, 4, 5, 6, 7, 8],
                    "pipeline_name": ["orders_etl"] * 8,
                    "run_date": pd.to_datetime(["2024-03-01", "2024-03-02", "2024-03-03", "2024-03-04", "2024-03-05", "2024-03-06", "2024-03-07", "2024-03-08"]),
                    "rows_processed": [11000, 10800, 11200, 10900, 11100, 11050, 950, 11200],
                    "rolling_mean": [float('nan'), float('nan'), 11000.00, 10975.00, 11000.00, 11008.33, 9571.43, 9600.00],
                    "rolling_std": [float('nan'), float('nan'), 200.00, 170.78, 158.11, 142.89, 3803.93, 3817.18],
                    "z_score": [float('nan'), float('nan'), 1.000, -0.439, 0.632, 0.292, -2.266, 0.419],
                    "is_anomaly": [False, False, False, False, False, False, True, False]
                }),
                "big_o_explanation": "**Time:** O(N) optimized with C-level rolling window implementation.\n**Space:** O(N) new metric fields over dataset.",
                "follow_up_probes": [
                    "Why min_periods=3?",
                    "What happens if std_dev is precisely 0?",
                    "Why use sample std deviation instead of population?"
                ]
            },
            {
                "stage_number": 4,
                "title": "SLA Monitoring Summary",
                "scenario": "Define SLA compliance as: status = 'success' AND duration_seconds < 300. Compute: weekly runs, weekly SLA-compliant runs, compliance rate, and average duration per pipeline. Label the week over week trend as 'improving', 'degrading', or 'stable'. Return only the latest week per pipeline.",
                "hint": "Assign ISO week number, aggregate by pipeline_name and week, use lag or shift for trend comparison.",
                "data": pd.DataFrame({
                    "run_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
                    "pipeline_name": ["orders_etl"] * 8 + ["users_etl"] * 8,
                    "run_date": ["2024-03-04", "2024-03-05", "2024-03-06", "2024-03-07", "2024-03-11", "2024-03-12", "2024-03-13", "2024-03-14",
                                 "2024-03-04", "2024-03-05", "2024-03-06", "2024-03-07", "2024-03-11", "2024-03-12", "2024-03-13", "2024-03-14"],
                    "rows_processed": [11000, 10800, 11200, 10900, 11100, 11050, 11300, 11200, 5000, 4900, 4800, 5100, 5000, 5200, 4950, 5100],
                    "null_count": [100, 90, 110, 95, 105, 98, 102, 108, 50, 45, 60, 55, 48, 52, 47, 50],
                    "duplicate_count": [50, 45, 55, 48, 52, 50, 51, 53, 10, 8, 12, 11, 9, 10, 9, 10],
                    "status": ["success", "success", "success", "success", "success", "success", "success", "success",
                               "success", "success", "failed", "success", "success", "success", "success", "success"],
                    "duration_seconds": [240, 260, 280, 310, 220, 215, 218, 222, 90, 88, 400, 95, 92, 88, 91, 89]
                }),
                "evaluation_criteria": [
                    "Correctly formulates conjunction rules for SLA",
                    "Proper week extraction and grouping",
                    "Applies lookback comparison avoiding off-by-one errors"
                ],
                "solution_code": """\
df["run_date"] = pd.to_datetime(df["run_date"])

# Use dt.isocalendar().week 
df["week"] = df["run_date"].dt.isocalendar().week.astype(int)
df["sla_met"] = (df["status"] == "success") & (df["duration_seconds"] < 300)

weekly = df.groupby(["pipeline_name", "week"]).agg(
    total_runs=("run_id", "count"),
    sla_runs=("sla_met", "sum"),
    avg_duration=("duration_seconds", "mean")
).reset_index()
weekly["compliance_rate"] = (weekly["sla_runs"] / weekly["total_runs"] * 100).round(1)

weekly = weekly.sort_values(["pipeline_name", "week"])
weekly["prev_compliance"] = weekly.groupby("pipeline_name")["compliance_rate"].shift(1)

def get_trend(r):
    if pd.isna(r["prev_compliance"]):
        return "stable"
    if r["compliance_rate"] > r["prev_compliance"]:
        return "improving"
    elif r["compliance_rate"] < r["prev_compliance"]:
        return "degrading"
    return "stable"

weekly["trend"] = weekly.apply(get_trend, axis=1)

# latest week summary
result = weekly.sort_values("week").groupby("pipeline_name").tail(1).reset_index(drop=True)
result["avg_duration"] = result["avg_duration"].round(1)
result = result[["pipeline_name", "total_runs", "sla_runs", "compliance_rate", "avg_duration", "trend"]].copy()
result = result.sort_values("pipeline_name").reset_index(drop=True)
""",
                "solution_sql": """\
WITH WeeklyStats AS (
    SELECT
        pipeline_name,
        -- DuckDB supports DATE_TRUNC with 'week' or YEARWEEK/STRFTIME, handle compatible cast
        CAST(DATE_TRUNC('week', CAST(run_date AS DATE)) AS DATE) AS week_start,
        COUNT(*) AS total_runs,
        SUM(CASE WHEN status = 'success' AND duration_seconds < 300 THEN 1 ELSE 0 END) AS sla_runs,
        ROUND(AVG(duration_seconds), 1) AS avg_duration,
        ROUND(
            SUM(CASE WHEN status = 'success' AND duration_seconds < 300 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
        ) AS compliance_rate
    FROM pipeline_runs
    GROUP BY pipeline_name, DATE_TRUNC('week', CAST(run_date AS DATE))
),
WithTrend AS (
    SELECT
        pipeline_name,
        week_start,
        total_runs,
        sla_runs,
        avg_duration,
        compliance_rate,
        LAG(compliance_rate) OVER (PARTITION BY pipeline_name ORDER BY week_start) AS prev_compliance
    FROM WeeklyStats
),
Ranked AS (
    SELECT
        pipeline_name,
        week_start,
        total_runs,
        sla_runs,
        compliance_rate,
        avg_duration,
        CASE
            WHEN prev_compliance IS NULL THEN 'stable'
            WHEN compliance_rate > prev_compliance THEN 'improving'
            WHEN compliance_rate < prev_compliance THEN 'degrading'
            ELSE 'stable'
        END AS trend,
        ROW_NUMBER() OVER (PARTITION BY pipeline_name ORDER BY week_start DESC) AS rn
    FROM WithTrend
)
SELECT pipeline_name, total_runs, sla_runs, compliance_rate, avg_duration, CAST(trend AS VARCHAR) AS trend
FROM Ranked
WHERE rn = 1
ORDER BY pipeline_name;
""",
                "full_explanation": r"""
#### 1. Date Parsing, ISO Week Extraction & SLA Flagging

**`df["run_date"] = pd.to_datetime(df["run_date"])`**
- `pd.to_datetime(df["run_date"])` — converts string dates into `datetime64[ns]` values so the `.dt` datetime accessor can extract ISO calendar weeks.

**`df["week"] = df["run_date"].dt.isocalendar().week.astype(int)`**
- `.dt.isocalendar().week` — extracts the Monday-based ISO week number (e.g., week `10` for `2024-03-04`..`2024-03-07`, week `11` for `2024-03-11`..`2024-03-14`).
- `.astype(int)` — converts pandas' nullable `UInt32` extension dtype returned by `isocalendar()` into a standard integer for clean grouping and sorting.

**`df["sla_met"] = (df["status"] == "success") & (df["duration_seconds"] < 300)`**
- `df["status"] == "success"` — checks that the run completed without failure or partial status.
- `&` — element-wise boolean AND requiring **both** SLA conditions to hold simultaneously (parentheses around each comparison are required because `&` binds tighter than `==` and `<`).
- `df["duration_seconds"] < 300` — enforces the strict `< 300` seconds latency ceiling; runs at `300` or above breach the SLA.

#### 2. Weekly Aggregation & Compliance Rate

**`weekly = df.groupby(["pipeline_name", "week"]).agg(total_runs=("run_id", "count"), sla_runs=("sla_met", "sum"), avg_duration=("duration_seconds", "mean")).reset_index()`**
- `.groupby(["pipeline_name", "week"])` — collapses daily runs to one group per `(pipeline_name, week)` pair.
- `.agg(...)` — named aggregation syntax computing three metrics in one pass:
  - `total_runs=("run_id", "count")` — counts total runs executed in that pipeline-week.
  - `sla_runs=("sla_met", "sum")` — sums the boolean `sla_met` column (`True` counts as `1`, `False` as `0`) to count SLA-compliant runs.
  - `avg_duration=("duration_seconds", "mean")` — computes mean run duration for that pipeline-week.
- `.reset_index()` — converts the `(pipeline_name, week)` `MultiIndex` back into regular columns.

**`weekly["compliance_rate"] = (weekly["sla_runs"] / weekly["total_runs"] * 100).round(1)`**
- `weekly["sla_runs"] / weekly["total_runs"] * 100` — calculates weekly SLA compliance as a percentage on a `0` to `100` scale.
- `.round(1)` — rounds the compliance percentage to 1 decimal place before week-over-week comparison.

#### 3. Week-over-Week Lookback & Trend Classification

**`weekly = weekly.sort_values(["pipeline_name", "week"])`**
- `.sort_values(["pipeline_name", "week"])` — guarantees ascending week order within each pipeline before calling `.shift(1)` so lookback never reads from an out-of-order week.

**`weekly["prev_compliance"] = weekly.groupby("pipeline_name")["compliance_rate"].shift(1)`**
- `.groupby("pipeline_name")["compliance_rate"]` — scopes the lookback strictly within each pipeline so one pipeline's last week never leaks into another pipeline's first week.
- `.shift(1)` — shifts each pipeline's compliance rate forward by 1 row, placing the prior week's rate alongside the current week (and `NaN` for the earliest week).

**`def get_trend(r):`**
- `def get_trend(r):` — declares a row-level helper function taking a pandas Series `r` representing one weekly summary row.

**`if pd.isna(r["prev_compliance"]):`**
- `pd.isna(r["prev_compliance"])` — detects the earliest week of a pipeline (where `.shift(1)` produced `NaN` because no prior week exists) before running numeric comparisons.

**`return "stable"`**
- `return "stable"` — exits immediately with the neutral `"stable"` baseline trend instead of raising or returning `NaN`.

**`if r["compliance_rate"] > r["prev_compliance"]:`**
- `r["compliance_rate"] > r["prev_compliance"]` — checks whether weekly SLA compliance strictly increased relative to the prior week.

**`return "improving"`**
- `return "improving"` — labels the pipeline week as trending upward in SLA compliance.

**`elif r["compliance_rate"] < r["prev_compliance"]:`**
- `elif r["compliance_rate"] < r["prev_compliance"]` — checks whether weekly SLA compliance strictly decreased compared to the prior week.

**`return "degrading"`**
- `return "degrading"` — labels the pipeline week as regressing in SLA compliance.

**`return "stable"`**
- `return "stable"` — fallback path when `compliance_rate == prev_compliance` (unchanged week over week).

**`weekly["trend"] = weekly.apply(get_trend, axis=1)`**
- `.apply(get_trend, axis=1)` — invokes `get_trend` once per row (`axis=1` iterates row-wise) and assigns the resulting label series to `weekly["trend"]`.

#### 4. Latest-Week Filtering & Final Formatting

**`result = weekly.sort_values("week").groupby("pipeline_name").tail(1).reset_index(drop=True)`**
- `.sort_values("week")` — orders rows chronologically by week number.
- `.groupby("pipeline_name").tail(1)` — selects only the single latest week row for every pipeline.
- `.reset_index(drop=True)` — drops the retained row labels from `weekly`.

**`result["avg_duration"] = result["avg_duration"].round(1)`**
- `.round(1)` — rounds `avg_duration` to 1 decimal place for clean SLA reporting.

**`result = result[["pipeline_name", "total_runs", "sla_runs", "compliance_rate", "avg_duration", "trend"]].copy()`**
- `result[[...]]` — drops helper columns (`week`, `prev_compliance`) and locks in the 6-column output schema.
- `.copy()` — produces a standalone DataFrame copy.

**`result = result.sort_values("pipeline_name").reset_index(drop=True)`**
- `.sort_values("pipeline_name").reset_index(drop=True)` — returns the final summary alphabetically by pipeline name with a clean `0..N-1` index.

#### Putting It Together
The 16 daily runs span two ISO weeks across two pipelines (`orders_etl` and `users_etl`). In Week 10 (`2024-03-04`..`07`), `orders_etl` has 4 runs with 1 duration breach (`310s >= 300s`), yielding `sla_runs=3` and `compliance_rate=75.0`; `users_etl` has 4 runs with 1 failed/slow run (`status="failed"`, `400s`), also yielding `compliance_rate=75.0`. In Week 11 (`2024-03-11`..`14`), both pipelines pass all 4 runs (`compliance_rate=100.0`, `avg_duration=218.8` for `orders_etl` and `90.0` for `users_etl`). `.shift(1)` supplies `prev_compliance=75.0` to Week 11 for both pipelines, so `get_trend()` labels both `"improving"`. Finally, `.tail(1)` keeps only Week 11 per pipeline, producing the 2-row summary in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE 1: `WeeklyStats` (Weekly SLA Aggregation)

**`WITH WeeklyStats AS (`**
- `WITH WeeklyStats AS (` — opens the first CTE to roll daily pipeline executions up to weekly `(pipeline_name, week_start)` grain.

**`SELECT pipeline_name,`**
- `pipeline_name` — grouping key identifying the pipeline.

**`CAST(DATE_TRUNC('week', CAST(run_date AS DATE)) AS DATE) AS week_start,`**
- `CAST(run_date AS DATE)` — parses the string date into a `DATE` value.
- `DATE_TRUNC('week', ...)` — truncates each date down to the Monday starting its ISO calendar week (so `2024-03-04`..`2024-03-07` all map to `2024-03-04`, and `2024-03-11`..`2024-03-14` map to `2024-03-11`).
- `CAST(... AS DATE) AS week_start` — normalizes the truncated timestamp back to a pure `DATE` aliased as `week_start`.

**`COUNT(*) AS total_runs,`**
- `COUNT(*)` — counts every run row belonging to that `(pipeline_name, week_start)` group.

**`SUM(CASE WHEN status = 'success' AND duration_seconds < 300 THEN 1 ELSE 0 END) AS sla_runs,`**
- `CASE WHEN status = 'success' AND duration_seconds < 300 THEN 1 ELSE 0 END` — encodes the conjunctive SLA rule as `1` (compliant) or `0` (breached).
- `SUM(...) AS sla_runs` — tallies compliant runs within the week.

**`ROUND(AVG(duration_seconds), 1) AS avg_duration,`**
- `AVG(duration_seconds)` — computes mean duration across all runs in the week (including failed/slow runs).
- `ROUND(..., 1) AS avg_duration` — rounds the average duration to 1 decimal place.

**`ROUND(SUM(CASE WHEN status = 'success' AND duration_seconds < 300 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS compliance_rate`**
- `SUM(...) * 100.0 / COUNT(*)` — converts compliant-run share into a floating-point percentage (`100.0` avoids integer division truncation).
- `ROUND(..., 1) AS compliance_rate` — rounds weekly SLA compliance to 1 decimal place.

**`FROM pipeline_runs GROUP BY pipeline_name, DATE_TRUNC('week', CAST(run_date AS DATE)) ),`**
- `FROM pipeline_runs` — reads the 16 raw daily execution records.
- `GROUP BY pipeline_name, DATE_TRUNC('week', CAST(run_date AS DATE))` — groups all runs sharing the same pipeline and week bucket; `),` closes `WeeklyStats` and chains the next CTE.

#### 2. CTE 2: `WithTrend` (Prior-Week Lookback via `LAG`)

**`WithTrend AS (`**
- `WithTrend AS (` — opens the second CTE attaching each pipeline's previous-week compliance rate.

**`SELECT pipeline_name, week_start, total_runs, sla_runs, avg_duration, compliance_rate,`**
- `SELECT ...` — forwards all weekly summary columns unchanged.

**`LAG(compliance_rate) OVER (PARTITION BY pipeline_name ORDER BY week_start) AS prev_compliance`**
- `LAG(compliance_rate)` — fetches `compliance_rate` from the immediately preceding row in the window (returning `NULL` on the first week).
- `OVER (PARTITION BY pipeline_name ORDER BY week_start)` — resets the lookback boundary per pipeline and orders chronologically by `week_start`.
- `AS prev_compliance` — exposes the prior week's compliance percentage for comparison.

**`FROM WeeklyStats ),`**
- `FROM WeeklyStats` — reads the aggregated weekly table; `),` closes `WithTrend`.

#### 3. CTE 3: `Ranked` (Trend Labeling & Latest-Week Ranking)

**`Ranked AS (`**
- `Ranked AS (` — opens the third CTE to classify week-over-week direction and rank weeks newest-first per pipeline.

**`SELECT pipeline_name, week_start, total_runs, sla_runs, compliance_rate, avg_duration,`**
- `SELECT ...` — carries forward all metrics needed in the final output.

**`CASE WHEN prev_compliance IS NULL THEN 'stable' WHEN compliance_rate > prev_compliance THEN 'improving' WHEN compliance_rate < prev_compliance THEN 'degrading' ELSE 'stable' END AS trend,`**
- `WHEN prev_compliance IS NULL THEN 'stable'` — handles a pipeline's earliest week (no prior baseline) as `'stable'`.
- `WHEN compliance_rate > prev_compliance THEN 'improving'` — flags a positive week-over-week gain.
- `WHEN compliance_rate < prev_compliance THEN 'degrading'` — flags a week-over-week regression.
- `ELSE 'stable' END AS trend` — covers equal rates and names the column `trend`.

**`ROW_NUMBER() OVER (PARTITION BY pipeline_name ORDER BY week_start DESC) AS rn`**
- `ROW_NUMBER() OVER (...)` — assigns sequential integers starting at `1` within each pipeline.
- `PARTITION BY pipeline_name ORDER BY week_start DESC` — ensures `rn = 1` always marks the single most recent week for each pipeline.

**`FROM WithTrend )`**
- `FROM WithTrend` — reads the lagged weekly rows; `)` closes `Ranked`.

#### 4. Final Latest-Week Filter & Ordering

**`SELECT pipeline_name, total_runs, sla_runs, compliance_rate, avg_duration, CAST(trend AS VARCHAR) AS trend`**
- `SELECT ...` — projects the 6 final summary columns, omitting internal helper fields `week_start` and `rn`.
- `CAST(trend AS VARCHAR) AS trend` — guarantees explicit string typing for `trend` across SQL engines.

**`FROM Ranked`**
- `FROM Ranked` — reads the classified and ranked weekly rows.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps only the latest week per pipeline (placed in the outer query because SQL forbids window functions directly in a `WHERE` clause).

**`ORDER BY pipeline_name;`**
- `ORDER BY pipeline_name;` — outputs pipelines in deterministic alphabetical order.

#### Putting It Together
The table grain evolves in three clean steps: 16 daily run rows in `pipeline_runs` aggregate in `WeeklyStats` to 4 weekly rows (2 pipelines across weeks `2024-03-04` and `2024-03-11`, with both pipelines at `75.0%` in Week 10 and `100.0%` in Week 11). `WithTrend` preserves those 4 rows while attaching `prev_compliance=75.0` to each pipeline's `2024-03-11` row. `Ranked` evaluates `100.0 > 75.0` to assign `trend='improving'` and `rn=1` to `2024-03-11`. Finally, `WHERE rn = 1` reduces the result to 2 latest-week rows (`orders_etl` with `avg_duration=218.8`, `users_etl` with `avg_duration=90.0`), both labeled `'improving'` and sorted by `pipeline_name`.
""",
                "expected_output": pd.DataFrame({
                    "pipeline_name": ["orders_etl", "users_etl"],
                    "total_runs": [4, 4],
                    "sla_runs": [4, 4],
                    "compliance_rate": [100.0, 100.0],
                    "avg_duration": [218.8, 90.0],
                    "trend": ["improving", "improving"]
                }),
                "big_o_explanation": "**Time:** O(N log N) for grouping and lag function processing\n**Space:** O(W * P) where W is weeks and P is pipelines for summary aggregations",
                "follow_up_probes": [
                    "What happens if there are empty weeks? How do you maintain continuous SLA?",
                    "Difference between p99 latency vs average latency?"
                ]
            }
        ]
    }
