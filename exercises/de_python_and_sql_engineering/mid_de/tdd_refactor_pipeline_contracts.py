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
                    "Explicit schema guards establish a clear data contract at the pipeline boundary, making failures immediate, "
                    "diagnosable, and easy to unit test with minimal fixtures."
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
                    "Silently dropping invalid rows makes financial or user metrics drift without alerting anyone. "
                    "Quarantining bad records with a `rejection_reason` lets valid rows flow while enabling alerts, root-cause analysis, and safe replays."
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
                    "Mutating caller-owned DataFrames violates function purity and breaks test isolation. "
                    "Always copy (`out = df.copy()`) or use `.assign(...)` inside transform functions."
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
