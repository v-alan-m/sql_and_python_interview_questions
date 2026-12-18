import pandas as pd


def get_exercise():
    events_s1 = pd.DataFrame({
        "event_id": ["E1", "E2", "E3", "E4", "E5"],
        "event_date": ["2024-04-01", "2024-04-01", "2024-04-01", "2024-04-02", "2024-04-02"],
        "status": ["completed", "cancelled", "completed", "completed", "completed"],
        "unit_price": [20.0, 50.0, 15.0, 30.0, 10.0],
        "quantity": [2, 1, 4, 1, 3],
    })

    events_s2 = pd.DataFrame({
        "event_id": ["E1", None, "E3", "E4", "E5"],
        "status": ["completed", "completed", "pending", "refunded", "completed"],
        "quantity": [2, 1, 3, -1, 5],
    })

    events_s3 = pd.DataFrame({
        "order_id": [1, 2, 3],
        "price": [100.0, 200.0, 50.0],
        "discount_pct": [0.10, 0.25, 0.0],
    })

    return {
        "levels": ['mid'],
        "tags": ['tdd', 'refactoring', 'testing', 'data-contracts', 'dead-letter-queue', 'pandas', 'python'],
        "title": "TDD Refactoring: Modular Pipelines & Data Contracts",
        "subtitle": "Composable ETL Stages, Dead-Letter Contracts, Immutability & Test Isolation",
        "description": (
            "Refactor a monolithic Pandas ETL script into small, independently testable stages with "
            "explicit schema/data-contract validation, dead-letter routing for bad records, and "
            "immutable DataFrame transforms that prevent cross-test state contamination."
        ),
        "difficulty_level": "mid",
        "source_inspiration": "Mid-Level Python Data Engineer Technical Assessment",
        "data": events_s1,
        "table_name": "raw_events",
        "allowed_modes": ["Python"],
        "hint_python": (
            "Split the pipeline into `validate_schema(df, required_cols)`, `clean_events(df)`, "
            "and `aggregate_daily_revenue(df)`. Verify each stage with unit assertions before computing `result`."
        ),
        "solution_python": """\
REQUIRED_COLS = {"event_id", "event_date", "status", "unit_price", "quantity"}


def validate_schema(df, required_cols=REQUIRED_COLS):
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def clean_events(df):
    validate_schema(df)
    out = df[df["status"] == "completed"].copy()
    out["line_total"] = out["unit_price"] * out["quantity"]
    return out


def aggregate_daily_revenue(cleaned_df):
    return (
        cleaned_df.groupby("event_date", as_index=False)["line_total"]
        .sum()
        .rename(columns={"line_total": "daily_revenue"})
        .sort_values("event_date")
        .reset_index(drop=True)
    )


# Unit assertions per stage
try:
    validate_schema(pd.DataFrame({"event_id": ["E1"]}))
    raise AssertionError("Expected ValueError for missing columns")
except ValueError:
    pass

cleaned = clean_events(df)
assert list(cleaned["line_total"]) == [40.0, 60.0, 30.0, 30.0]
result = aggregate_daily_revenue(cleaned)
""",
        "deep_dive": (
            "**Mid-Level TDD in Data Engineering:**\n"
            "Monolithic notebooks/scripts fail silently when a single column disappears or a helper mutates a shared DataFrame in place. "
            "Decomposing pipelines into small, immutable functions (`validate -> clean -> route -> aggregate`) lets you:\n"
            "- Fail fast on schema drift (`ValueError` with exact missing column names).\n"
            "- Route invalid rows to a **dead-letter queue (DLQ)** with explicit rejection reasons instead of silently dropping revenue or crashing the whole batch.\n"
            "- Keep `pytest` fixtures 100% isolated by always calling `.copy()` before adding/mutating columns."
        ),
        "big_o_explanation": (
            "**Time:** O(N + D log D) where N is input rows and D is distinct dates.\n"
            "**Space:** O(N) due to non-mutating `.copy()` isolation."
        ),
        "mcq_questions": [
            {
                "question": "Why should schema validation run as its own stage BEFORE transformation logic?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Pandas refuses to filter a DataFrame until columns are sorted alphabetically", "is_correct": False},
                    {"label": "B", "text": "It fails fast with a clear contract error listing all missing columns, rather than throwing a cryptic KeyError halfway through a pipeline", "is_correct": True},
                    {"label": "C", "text": "It automatically converts all columns to Parquet format", "is_correct": False},
                    {"label": "D", "text": "It eliminates the need for unit tests on downstream aggregations", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Running schema validation at the pipeline boundary fails fast with one clear contract error listing every missing column, rather than crashing with a cryptic `KeyError` halfway through transformations.\n"
                    "- **A — Wrong:** Pandas filters DataFrames regardless of column ordering; schema validation checks required column presence rather than alphabetical sorting.\n"
                    "- **C — Wrong:** Validating column names is a lightweight in-memory set check and performs no Parquet conversion or serialization.\n"
                    "- **D — Wrong:** Schema guards only verify structure, so downstream filtering and aggregation logic still requires dedicated unit tests."
                ),
            },
            {
                "question": "When handling malformed records in a production batch pipeline, why is a Dead-Letter Queue (DLQ) pattern often better than `df.dropna()`?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "`dropna()` is deprecated in Pandas", "is_correct": False},
                    {"label": "B", "text": "Silent drops hide upstream data bugs and lose auditable records; routing bad rows with rejection reasons preserves observability and allows replay after fixes", "is_correct": True},
                    {"label": "C", "text": "DLQs automatically repair null primary keys", "is_correct": False},
                    {"label": "D", "text": "DLQs use zero disk storage", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Routing malformed rows to a dead-letter queue with explicit rejection reasons lets valid data flow while preserving auditability, alerting, root-cause analysis, and safe replay after upstream fixes.\n"
                    "- **A — Wrong:** `df.dropna()` is not deprecated in Pandas; its production risk is silently erasing bad records without traceability.\n"
                    "- **C — Wrong:** A DLQ isolates and tags invalid records for inspection and replay rather than inventing or repairing missing primary keys.\n"
                    "- **D — Wrong:** Persisting quarantined records and rejection metadata consumes storage, which is a deliberate trade-off for observability."
                ),
            },
            {
                "question": "A test suite passes when run in alphabetical order, but fails randomly when run with `pytest-randomly`. A shared fixture DataFrame is passed into a helper that calls `df['net'] = ...` without `.copy()`. What is the root cause?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Python's garbage collector deleted the DataFrame early", "is_correct": False},
                    {"label": "B", "text": "In-place mutation leaked state from one test into the shared fixture used by other tests", "is_correct": True},
                    {"label": "C", "text": "Pandas DataFrames cannot be reused in pytest", "is_correct": False},
                    {"label": "D", "text": "Floating-point rounding changed because of test ordering", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Mutating a caller-owned DataFrame in place (`df['net'] = ...` without `.copy()` or `.assign()`) leaks state into the shared fixture, causing subsequent tests to fail depending on execution order.\n"
                    "- **A — Wrong:** Python's garbage collector never frees objects still referenced by active fixtures and does not cause order-dependent value drift.\n"
                    "- **C — Wrong:** Pandas DataFrames can be safely reused across pytest cases as long as transformation helpers never mutate them in place.\n"
                    "- **D — Wrong:** Floating-point arithmetic on identical inputs is deterministic regardless of test ordering; the mutated fixture data caused the failures."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Decompose Monolith into Testable Stages",
                "scenario": (
                    "Refactor a single tangled ETL script into three pure functions:\n"
                    "1. `validate_schema(df)` — raises `ValueError` if any required column (`event_id`, `event_date`, `status`, `unit_price`, `quantity`) is missing.\n"
                    "2. `clean_events(df)` — validates schema, keeps only `status == 'completed'`, and adds `line_total = unit_price * quantity`.\n"
                    "3. `aggregate_daily_revenue(cleaned_df)` — sums `line_total` per `event_date` into `daily_revenue`, sorted by `event_date`.\n"
                    "Include assertions verifying `validate_schema` raises on missing columns and assign `result` to the daily revenue DataFrame."
                ),
                "hint": "Use set difference `REQUIRED_COLS - set(df.columns)` inside `validate_schema` and `.copy()` inside `clean_events`.",
                "data": events_s1,
                "table_name": "raw_events",
                "evaluation_criteria": [
                    "Separates validation, row cleaning, and aggregation into 3 testable functions",
                    "Tests failure path (`ValueError` on missing columns) as well as happy path",
                    "Does not mutate the input `df` in place",
                ],
                "solution_code": """\
REQUIRED_COLS = {"event_id", "event_date", "status", "unit_price", "quantity"}


def validate_schema(df, required_cols=REQUIRED_COLS):
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def clean_events(df):
    validate_schema(df)
    out = df[df["status"] == "completed"].copy()
    out["line_total"] = out["unit_price"] * out["quantity"]
    return out


def aggregate_daily_revenue(cleaned_df):
    return (
        cleaned_df.groupby("event_date", as_index=False)["line_total"]
        .sum()
        .rename(columns={"line_total": "daily_revenue"})
        .sort_values("event_date")
        .reset_index(drop=True)
    )


try:
    validate_schema(pd.DataFrame({"event_id": ["E1"]}))
    raise AssertionError("Expected ValueError for missing columns")
except ValueError:
    pass

cleaned = clean_events(df)
assert list(cleaned["line_total"]) == [40.0, 60.0, 30.0, 30.0]
result = aggregate_daily_revenue(cleaned)
""",
                "full_explanation": r"""
#### 1. Schema Contract Constant & Validator: `validate_schema`

**`REQUIRED_COLS = {"event_id", "event_date", "status", "unit_price", "quantity"}`**
- `REQUIRED_COLS =` — defines a module-level constant storing the pipeline's required input schema in one authoritative place.
- `{ ... }` — Python `set` literal enabling fast O(1) membership and clean set-difference (`-`) checks against incoming DataFrame columns.

**`def validate_schema(df, required_cols=REQUIRED_COLS):`**
- `def` — declares an isolated schema-guard function runnable before any transformation logic.
- `validate_schema` — descriptive name expressing its single contract-verification responsibility.
- `df` — input DataFrame whose columns are validated.
- `required_cols=REQUIRED_COLS` — defaults to the canonical schema set while still allowing unit tests to inject custom column contracts; `:` opens the body.

**`missing = required_cols - set(df.columns)`**
- `set(df.columns)` — converts the DataFrame's column index into a Python `set`.
- `required_cols - ...` — set difference collecting every required column absent from `df` in a single expression (extra columns are allowed, supporting forward-compatible schema evolution).
- `missing =` — stores the resulting set of absent column names.

**`if missing:`**
- `if missing:` — checks whether the `missing` set is non-empty (truthy), proceeding silently when all required columns are present.

**`raise ValueError(f"Missing required columns: {sorted(missing)}")`**
- `sorted(missing)` — sorts missing column names alphabetically so error messages and unit test assertions are deterministic regardless of set hash ordering.
- `raise ValueError(...)` — fails fast at the pipeline boundary with a clear diagnostic contract error instead of throwing a mid-pipeline `KeyError`.

#### 2. Row Cleaning Stage: `clean_events`

**`def clean_events(df):`**
- `def clean_events(df):` — declares the pure filtering and line-total computation stage.

**`validate_schema(df)`**
- `validate_schema(df)` — enforces the input schema contract before referencing `"status"`, `"unit_price"`, or `"quantity"`.

**`out = df[df["status"] == "completed"].copy()`**
- `df["status"] == "completed"` — builds a vectorized boolean mask selecting only completed sales rows (excluding `"cancelled"`).
- `df[...]` — filters `df` to matching rows.
- `.copy()` — allocates an independent DataFrame so adding `"line_total"` on the next line never mutates the caller's `df` or triggers `SettingWithCopyWarning`; `out =` binds the copy.

**`out["line_total"] = out["unit_price"] * out["quantity"]`**
- `out["unit_price"] * out["quantity"]` — vectorized element-wise multiplication computing revenue per line item.
- `out["line_total"] =` — attaches the new computed column onto the copied DataFrame `out`.

**`return out`**
- `return out` — returns the cleaned, enriched DataFrame to the caller or next pipeline stage.

#### 3. Daily Aggregation Stage: `aggregate_daily_revenue`

**`def aggregate_daily_revenue(cleaned_df):`**
- `def aggregate_daily_revenue(cleaned_df):` — declares the pure aggregation stage accepting a DataFrame that already contains `"event_date"` and `"line_total"`.

**`return (cleaned_df.groupby("event_date", as_index=False)["line_total"].sum().rename(columns={"line_total": "daily_revenue"}).sort_values("event_date").reset_index(drop=True))`**
- `(...)` — parenthesized multi-line method chain computing and returning the aggregated DataFrame in one clean pipeline expression.
- `.groupby("event_date", as_index=False)` — groups rows by `"event_date"` while keeping `"event_date"` as a regular column (rather than turning it into the index).
- `["line_total"].sum()` — sums `"line_total"` within each date group.
- `.rename(columns={"line_total": "daily_revenue"})` — renames the summed column to the target output schema name `"daily_revenue"`.
- `.sort_values("event_date")` — sorts dates chronologically ascending.
- `.reset_index(drop=True)` — assigns a clean `0..D-1` integer index before returning.

#### 4. Per-Stage TDD Assertions & Execution

**`try:`**
- `try:` — begins the negative-path assertion block verifying that `validate_schema` rejects incomplete schemas.

**`validate_schema(pd.DataFrame({"event_id": ["E1"]}))`**
- `pd.DataFrame({"event_id": ["E1"]})` — minimal 1-column test fixture missing 4 required columns.
- `validate_schema(...)` — expected to raise `ValueError`.

**`raise AssertionError("Expected ValueError for missing columns")`**
- `raise AssertionError(...)` — fails loudly if `validate_schema` erroneously accepts the incomplete DataFrame.

**`except ValueError:`**
- `except ValueError:` — catches only the expected `ValueError`, confirming the schema guard works.

**`pass`**
- `pass` — no-op completing the expected-exception check.

**`cleaned = clean_events(df)`**
- `cleaned = clean_events(df)` — runs the row-cleaning pipeline stage (`clean_events`) on the input `df` (`raw_events`) and stores the non-mutating output.

**`assert list(cleaned["line_total"]) == [40.0, 60.0, 30.0, 30.0]`**
- `list(cleaned["line_total"])` — extracts the computed line totals as a plain Python list for exact assertion.
- `assert ... == [40.0, 60.0, 30.0, 30.0]` — verifies `clean_events` dropped the cancelled row (`E2`) and calculated `unit_price * quantity` accurately for all 4 surviving rows.

**`result = aggregate_daily_revenue(cleaned)`**
- `aggregate_daily_revenue(cleaned)` — aggregates `cleaned` into daily totals; `result =` binds the final DataFrame.

#### Putting It Together
First, `validate_schema` proves a 1-column fixture raises `ValueError`. Next, `clean_events(df)` validates all 5 required columns on `raw_events`, drops cancelled `E2` (`50.0 * 1`), and computes `line_total` for the 4 completed rows: `E1` (`20.0 * 2 = 40.0`) and `E3` (`15.0 * 4 = 60.0`) on `2024-04-01`, plus `E4` (`30.0 * 1 = 30.0`) and `E5` (`10.0 * 3 = 30.0`) on `2024-04-02`. Finally, `aggregate_daily_revenue(cleaned)` sums them into `2024-04-01 -> 100.0` and `2024-04-02 -> 60.0` as `result`.
""",
                "expected_output": pd.DataFrame({
                    "event_date": ["2024-04-01", "2024-04-02"],
                    "daily_revenue": [100.0, 60.0],
                }),
                "big_o_explanation": "**Time:** O(N + D log D). **Space:** O(N).",
                "follow_up_probes": [
                    "When would you replace manual `validate_schema` with a schema library like Pandera or Pydantic?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Data-Contract Guard & Dead-Letter Routing",
                "scenario": (
                    "Instead of silently dropping invalid records, implement `split_valid_and_dead_letter(df)` returning `(valid_df, dead_letter_df)`. "
                    "Evaluate contract rules in priority order:\n"
                    "1. `event_id` is null/missing → `'missing_event_id'`\n"
                    "2. `status` not in `{'completed', 'refunded'}` → `'invalid_status'`\n"
                    "3. `quantity <= 0` → `'non_positive_quantity'`\n"
                    "Attach `rejection_reason` to `dead_letter_df` (columns: `event_id`, `status`, `quantity`, `rejection_reason`). "
                    "Assert `len(valid_df) == 2` and `list(valid_df['event_id']) == ['E1', 'E5']`, then assign `result = dead_letter_df`."
                ),
                "hint": "Write a small pure helper `get_rejection_reason(row)` returning a reason string or `None`, apply it cleanly, and split into valid vs. dead-letter DataFrames.",
                "data": events_s2,
                "table_name": "raw_events",
                "evaluation_criteria": [
                    "Checks contract rules in deterministic priority order",
                    "Preserves all valid rows (`E1`, `E5`) and quarantines all 3 invalid rows with accurate reasons",
                    "Tests both valid output and dead-letter output explicitly",
                ],
                "solution_code": """\
VALID_STATUSES = {"completed", "refunded"}


def get_rejection_reason(row):
    if pd.isna(row["event_id"]):
        return "missing_event_id"
    if row["status"] not in VALID_STATUSES:
        return "invalid_status"
    if pd.isna(row["quantity"]) or row["quantity"] <= 0:
        return "non_positive_quantity"
    return None


def split_valid_and_dead_letter(df):
    reasons = df.apply(get_rejection_reason, axis=1)
    valid_df = df[reasons.isna()].copy().reset_index(drop=True)
    dead_letter_df = df[reasons.notna()].copy()
    dead_letter_df["rejection_reason"] = reasons[reasons.notna()]
    dead_letter_df = dead_letter_df.reset_index(drop=True)
    return valid_df, dead_letter_df


valid_df, dead_letter_df = split_valid_and_dead_letter(df)
assert list(valid_df["event_id"]) == ["E1", "E5"]
assert len(dead_letter_df) == 3

result = dead_letter_df
""",
                "full_explanation": r"""
#### 1. Contract Constant & Row Classifier: `get_rejection_reason`

**`VALID_STATUSES = {"completed", "refunded"}`**
- `VALID_STATUSES =` — module-level allowlist constant naming the only accepted event statuses.
- `{"completed", "refunded"}` — Python `set` providing O(1) membership lookups (`not in VALID_STATUSES`).

**`def get_rejection_reason(row):`**
- `def get_rejection_reason(row):` — declares a pure single-row validator returning the highest-priority rejection reason string, or `None` when the row satisfies every contract rule.

**`if pd.isna(row["event_id"]):`**
- `pd.isna(...)` — Pandas null detector that safely catches Python `None`, NumPy `np.nan`, and Pandas `pd.NA` (unlike `row["event_id"] is None`, which misses `NaN`).
- `if ...:` — Rule 1 (highest priority): checks for missing primary keys before evaluating status or quantity.

**`return "missing_event_id"`**
- `return "missing_event_id"` — exits immediately with the exact contract tag so multi-defect rows deterministically receive their highest-priority failure reason.

**`if row["status"] not in VALID_STATUSES:`**
- `row["status"] not in VALID_STATUSES` — Rule 2: tests whether the row's status falls outside `{"completed", "refunded"}` (e.g., `"pending"`).

**`return "invalid_status"`**
- `return "invalid_status"` — immediately classifies the row as an invalid-status rejection.

**`if pd.isna(row["quantity"]) or row["quantity"] <= 0:`**
- `pd.isna(row["quantity"])` — guards against null quantities before numeric comparison (since `NaN <= 0` evaluates `False` in IEEE-754 floating point and would otherwise slip through!).
- `or` — short-circuit logical OR rejecting null or non-positive values.
- `row["quantity"] <= 0` — Rule 3: rejects zero and negative quantities (such as `-1`).

**`return "non_positive_quantity"`**
- `return "non_positive_quantity"` — returns the contract tag for null, zero, or negative quantities.

**`return None`**
- `return None` — reached only when all three contract checks pass, signaling a valid record.

#### 2. Valid vs. Dead-Letter Splitter: `split_valid_and_dead_letter`

**`def split_valid_and_dead_letter(df):`**
- `def split_valid_and_dead_letter(df):` — declares the non-mutating routing stage returning a `(valid_df, dead_letter_df)` tuple.

**`reasons = df.apply(get_rejection_reason, axis=1)`**
- `df.apply(get_rejection_reason, axis=1)` — evaluates `get_rejection_reason` row-by-row (`axis=1`), producing an index-aligned `Series` containing either `None` (valid) or a rejection string (invalid).
- `reasons =` — stores the classification `Series`.

**`valid_df = df[reasons.isna()].copy().reset_index(drop=True)`**
- `reasons.isna()` — boolean mask selecting rows where `get_rejection_reason` returned `None`.
- `df[...].copy()` — extracts an independent copy of all valid rows without mutating `df`.
- `.reset_index(drop=True)` — resets the filtered index to a clean `0..V-1` RangeIndex; `valid_df =` binds the clean DataFrame.

**`dead_letter_df = df[reasons.notna()].copy()`**
- `reasons.notna()` — exact logical complement of `reasons.isna()`, selecting every rejected row so valid and dead-letter outputs form a complete partition of `df`.
- `df[...].copy()` — allocates an independent copy so attaching `"rejection_reason"` does not alter `df`.

**`dead_letter_df["rejection_reason"] = reasons[reasons.notna()]`**
- `reasons[reasons.notna()]` — slices the rejection strings keeping their original row indices so Pandas aligns each reason precisely with its matching row in `dead_letter_df` before resetting the index.
- `dead_letter_df["rejection_reason"] =` — adds the audit column documenting why each row was quarantined.

**`dead_letter_df = dead_letter_df.reset_index(drop=True)`**
- `.reset_index(drop=True)` — re-indexes `dead_letter_df` cleanly to `0..D-1` *after* index-aligned assignment of `reasons`.

**`return valid_df, dead_letter_df`**
- `return valid_df, dead_letter_df` — returns both DataFrames as a 2-tuple so callers can load `valid_df` downstream and persist `dead_letter_df` for alerting and replay.

#### 3. Contract Assertions & Result Assembly

**`valid_df, dead_letter_df = split_valid_and_dead_letter(df)`**
- `valid_df, dead_letter_df =` — tuple-unpacks the two returned DataFrames from `split_valid_and_dead_letter(df)`.

**`assert list(valid_df["event_id"]) == ["E1", "E5"]`**
- `assert list(valid_df["event_id"]) == ["E1", "E5"]` — verifies that exactly the two compliant rows (`E1` and `E5`) passed into `valid_df` in order.

**`assert len(dead_letter_df) == 3`**
- `assert len(dead_letter_df) == 3` — verifies that all three invalid rows were captured in `dead_letter_df` with zero silent drops.

**`result = dead_letter_df`**
- `result = dead_letter_df` — assigns the quarantined dead-letter DataFrame as the expected stage output.

#### Putting It Together
Scanning the 5 rows of `raw_events`: `E1` (`completed`, `2`) and `E5` (`completed`, `5`) pass all three rules (`None`) and enter `valid_df`. Meanwhile, row 2 (`event_id=None`) fails Rule 1 with `"missing_event_id"`, `E3` (`status="pending"`) fails Rule 2 with `"invalid_status"`, and `E4` (`status="refunded"`, `quantity=-1`) passes Rules 1–2 and fails Rule 3 with `"non_positive_quantity"`. Those 3 rows plus their aligned `"rejection_reason"` tags form `dead_letter_df`, which becomes `result`.
""",
                "expected_output": pd.DataFrame({
                    "event_id": [None, "E3", "E4"],
                    "status": ["completed", "pending", "refunded"],
                    "quantity": [1, 3, -1],
                    "rejection_reason": [
                        "missing_event_id",
                        "invalid_status",
                        "non_positive_quantity",
                    ],
                }),
                "big_o_explanation": "**Time:** O(N) single pass over rows (can be vectorized with `np.select` for millions of rows). **Space:** O(N).",
                "follow_up_probes": [
                    "How would you refactor `df.apply(..., axis=1)` to vectorized `np.select` for 10M rows while keeping the exact same unit tests?",
                    "What threshold of dead-letter rows should trigger a circuit breaker instead of silently continuing?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Eliminate Hidden Mutation Bugs for Test Isolation",
                "scenario": (
                    "A buggy helper mutates its input DataFrame directly (`df['price'] = df['price'] * (1 - df['discount_pct'])`), "
                    "causing a second call on the same fixture to double-apply the discount! "
                    "Write a pure, non-mutating function `apply_discounts(df)` that adds a `net_price` column (`price * (1 - discount_pct)`) "
                    "without altering the caller's DataFrame. Write a unit assertion proving the original `df` columns and `price` values are unchanged "
                    "even after calling `apply_discounts(df)` twice, and assign `result = apply_discounts(df)`."
                ),
                "hint": "Use `df.assign(net_price=df['price'] * (1 - df['discount_pct']))` (which always returns a new DataFrame) and assert `'net_price' not in df.columns`.",
                "data": events_s3,
                "table_name": "raw_orders",
                "evaluation_criteria": [
                    "Never mutates caller's `df` (neither columns nor values)",
                    "Proves idempotency and immutability via assertions before returning `result`",
                ],
                "solution_code": """\
def apply_discounts(df):
    return df.assign(net_price=df["price"] * (1.0 - df["discount_pct"]))


before_snapshot = df.copy()
first_call = apply_discounts(df)
second_call = apply_discounts(df)

# Prove caller's DataFrame was never mutated and repeated calls are identical
pd.testing.assert_frame_equal(df, before_snapshot)
pd.testing.assert_frame_equal(first_call, second_call)

result = first_call
""",
                "full_explanation": r"""
#### 1. Pure Non-Mutating Transform: `apply_discounts`

**`def apply_discounts(df):`**
- `def` — declares a pure transformation function designed for strict test isolation.
- `apply_discounts(df)` — accepts a caller-owned orders DataFrame (`order_id`, `price`, `discount_pct`) without modifying it in place; `:` opens the body.

**`return df.assign(net_price=df["price"] * (1.0 - df["discount_pct"]))`**
- `1.0 - df["discount_pct"]` — vectorized subtraction computing the payable fraction for every row (e.g., `0.10` discount yields `0.90`).
- `df["price"] * (...)` — vectorized multiplication computing each order's discounted net price while leaving the original `df["price"]` column untouched.
- `df.assign(net_price=...)` — Pandas functional method that always returns a **brand-new** DataFrame containing all existing columns plus the newly added `"net_price"` column, never mutating the caller's `df`.
- `return` — hands the new DataFrame back to the caller.

#### 2. Immutability & Idempotency Assertions

**`before_snapshot = df.copy()`**
- `df.copy()` — takes an independent deep copy of the original input fixture before invoking `apply_discounts`.
- `before_snapshot =` — stores that baseline state so we can prove afterward that `df` was untouched.

**`first_call = apply_discounts(df)`**
- `first_call = apply_discounts(df)` — runs the discount calculation once against `df` and captures the resulting DataFrame.

**`second_call = apply_discounts(df)`**
- `second_call = apply_discounts(df)` — invokes the exact same function a second time on the exact same `df` fixture; a mutating helper would double-apply the discount or pollute columns here.

**`pd.testing.assert_frame_equal(df, before_snapshot)`**
- `pd.testing.assert_frame_equal(...)` — Pandas assertion utility comparing column names, dtypes, index, and every cell value strictly.
- `(df, before_snapshot)` — proves `apply_discounts` caused zero side effects on the caller's `df` (neither altered `price` nor leaked a `net_price` column).

**`pd.testing.assert_frame_equal(first_call, second_call)`**
- `(first_call, second_call)` — proves strict referential transparency / repeatability: calling `apply_discounts(df)` twice produces byte-for-byte identical outputs.

#### 3. Result Assembly

**`result = first_call`**
- `result = first_call` — assigns the verified 4-column DataFrame (`order_id`, `price`, `discount_pct`, `net_price`) to `result`.

#### Putting It Together
Given `raw_orders` with `(1, 100.0, 0.10)`, `(2, 200.0, 0.25)`, and `(3, 50.0, 0.0)`, `before_snapshot` records the untouched 3-column fixture. Both `first_call` and `second_call` run `df.assign(...)` to produce new 4-column DataFrames with `net_price` values `90.0`, `150.0`, and `50.0` while leaving `df` equal to `before_snapshot`. Both `assert_frame_equal` checks pass, and `first_call` is assigned to `result`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 3],
                    "price": [100.0, 200.0, 50.0],
                    "discount_pct": [0.10, 0.25, 0.0],
                    "net_price": [90.0, 150.0, 50.0],
                }),
                "big_o_explanation": "**Time:** O(N) vectorized multiplication. **Space:** O(N) for the new DataFrame.",
                "follow_up_probes": [
                    "Why does Pandas Copy-on-Write (CoW in Pandas 2.x/3.x) help, and why should you still write non-mutating functions?",
                ],
            },
        ],
    }
