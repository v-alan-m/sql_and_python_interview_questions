import pandas as pd


def get_exercise():
    # Stage 1: Existing target max updated_at is 2026-03-10 12:00:00.
    # 3-day lookback starts at 2026-03-07 12:00:00 -> captures late-arriving mobile order O-2!
    existing_s1 = pd.DataFrame({
        "order_id": ["O-1"],
        "customer_id": [10],
        "status": ["completed"],
        "amount": [100.0],
        "updated_at": ["2026-03-10 12:00:00"],
    })
    stg_s1 = pd.DataFrame({
        "order_id": ["O-0", "O-2", "O-3"],
        "customer_id": [9, 20, 30],
        "status": ["completed", "completed", "pending"],
        "amount": [50.0, 75.0, 120.0],
        "updated_at": [
            "2026-03-05 10:00:00",  # Outside 3-day lookback (< 2026-03-07 12:00:00) -> skipped
            "2026-03-09 08:00:00",  # Late-arriving mobile order (older than MAX, inside 3-day window!) -> captured
            "2026-03-11 09:00:00",  # Brand-new order -> captured
        ],
    })

    # Stage 2: Source batch has duplicate updates for O-2 (same updated_at, different ingestion_seq)
    # and two sequential updates for O-3. Without dedup before MERGE, SQL MERGE crashes!
    stg_s2 = pd.DataFrame({
        "order_id": ["O-2", "O-2", "O-3", "O-3", "O-4"],
        "customer_id": [20, 20, 30, 30, 40],
        "status": ["pending", "completed", "pending", "shipped", "completed"],
        "amount": [75.0, 80.0, 120.0, 120.0, 45.0],
        "updated_at": [
            "2026-03-09 08:00:00",
            "2026-03-09 08:00:00",  # Exact timestamp tie -> broken by ingestion_seq
            "2026-03-10 10:00:00",
            "2026-03-11 14:00:00",
            "2026-03-11 15:00:00",
        ],
        "ingestion_seq": [1, 2, 1, 2, 1],
    })

    # Stage 3: Full idempotent incremental MERGE (existing_orders + stg_orders with 3-day lookback & dedup)
    existing_s3 = pd.DataFrame({
        "order_id": ["O-1", "O-2", "O-3"],
        "customer_id": [10, 20, 30],
        "status": ["completed", "pending", "shipped"],
        "amount": [100.0, 75.0, 200.0],
        "updated_at": [
            "2026-03-01 10:00:00",  # Old untouched row
            "2026-03-09 08:00:00",  # Will be updated by replayed/corrected row in stg_orders
            "2026-03-10 12:00:00",  # Current watermark (lookback starts 2026-03-07 12:00:00)
        ],
    })
    stg_s3 = pd.DataFrame({
        "order_id": ["O-0", "O-2", "O-2", "O-4", "O-5"],
        "customer_id": [5, 20, 20, 40, 50],
        "status": ["completed", "pending", "refunded", "completed", "completed"],
        "amount": [30.0, 75.0, 0.0, 60.0, 150.0],
        "updated_at": [
            "2026-03-04 00:00:00",  # Outside 3-day lookback -> ignored in incremental slice
            "2026-03-09 08:00:00",
            "2026-03-09 08:00:00",  # Same timestamp, higher ingestion_seq -> wins!
            "2026-03-08 16:00:00",  # Late-arriving new order inside 3-day lookback -> inserted!
            "2026-03-11 09:00:00",  # New order after watermark -> inserted!
        ],
        "ingestion_seq": [1, 1, 2, 1, 1],
    })

    return {
        "levels": ["mid"],
        "tags": [
            "safe-reruns",
            "idempotency",
            "incremental-models",
            "dbt",
            "lookback-window",
            "deduplication",
            "upsert-merge",
            "sql",
            "pandas",
        ],
        "title": "Idempotent dbt Incremental Models: Lookback Windows & Safe MERGE",
        "subtitle": "Bounded Lookback Windows, Empty-Target COALESCE, Source Dedup & Merge vs. Insert-Overwrite",
        "description": (
            "A naive dbt incremental model filtering `WHERE updated_at > (SELECT MAX(updated_at) FROM {{ this }})` "
            "breaks in three production ways: re-runs duplicate rows under `append`, late-arriving offline mobile orders "
            "are permanently skipped, and duplicate keys inside a single source batch crash `MERGE`. "
            "Implement a bounded 3-day lookback window with an empty-target `COALESCE` guard, deterministic source "
            "deduplication, and an idempotent `MERGE` simulation."
        ),
        "difficulty_level": "mid",
        "source_inspiration": "Mid-Level Analytics & Data Engineering · dbt Incremental Strategies (merge / delete+insert / insert_overwrite)",
        "data": existing_s1,
        "table_name": "existing_orders",
        "extra_tables": {"stg_orders": stg_s1},
        "allowed_modes": ["SQL", "Python"],
        "hint_python": (
            "Compute `max_ts = pd.to_datetime(existing_orders['updated_at']).max()` (defaulting to `'1900-01-01'` if empty), "
            "subtract `pd.Timedelta(days=3)`, and filter `stg_orders` where `pd.to_datetime(updated_at) >= cutoff`."
        ),
        "hint_sql": (
            "Filter `stg_orders` with `CAST(updated_at AS TIMESTAMP) >= (SELECT COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days' FROM existing_orders)`."
        ),
        "solution_python": """\
if existing_orders.empty:
    watermark = pd.Timestamp("1900-01-01")
else:
    watermark = pd.to_datetime(existing_orders["updated_at"]).max()

cutoff = watermark - pd.Timedelta(days=3)
mask = pd.to_datetime(stg_orders["updated_at"]) >= cutoff

result = (
    stg_orders.loc[mask, ["order_id", "customer_id", "status", "amount", "updated_at"]]
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
        "solution_sql": """\
SELECT order_id, customer_id, status, amount, updated_at
FROM stg_orders
WHERE CAST(updated_at AS TIMESTAMP) >= (
    SELECT COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days'
    FROM existing_orders
)
ORDER BY order_id;
""",
        "deep_dive": (
            "**Production dbt Incremental Model Engineering (Lead Engineer Perspective):**\n"
            "1. **Bounded Lookback Window + Empty-Target Guard:** Strictly filtering `updated_at > MAX(updated_at)` permanently drops "
            "late-arriving data (e.g., mobile orders synced 8 hours late with an older `updated_at`). Subtracting a bounded lookback "
            "(`INTERVAL '3 days'`) captures 99%+ of late arrivals automatically for minor extra compute, and wrapping `MAX(...)` in "
            "`COALESCE(..., TIMESTAMP '1900-01-01')` prevents a `NULL` cutoff from returning 0 rows when `{{ this }}` is empty.\n"
            "2. **Deterministic Source Deduplication Before `MERGE`:** If a single source batch contains two updates for the same `unique_key` (`order_id`), "
            "SQL `MERGE` crashes with a *nondeterministic row / cardinality violation* error. Always deduplicate `source_batch` first using "
            "`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC, ingestion_seq DESC) = 1` (note the monotonic tie-breaker!).\n"
            "3. **`merge` vs. `delete+insert` vs. `insert_overwrite`:**\n"
            "   - **`merge`** handles scattered updates across old partitions by `unique_key`, but on huge tables you MUST add `incremental_predicates` "
            "(e.g. target partition pruning) to avoid full target table scans.\n"
            "   - **`insert_overwrite`** replaces entire date partitions atomically—cheaper on huge event logs, immune to `MERGE` duplicate-key crashes, "
            "and naturally clears rows deleted upstream inside those partitions."
        ),
        "big_o_explanation": (
            "**Time:** O(S_window log S_window + T_matched) — lookback filters source rows to the 3-day slice before deduplicating and merging.\n"
            "**Space:** O(S_window + T) in-memory; in partitioned warehouses with `incremental_predicates`, target scans stay bounded to O(T_window)."
        ),
        "mcq_questions": [
            {
                "question": "Why does `WHERE updated_at >= (SELECT COALESCE(MAX(updated_at), TIMESTAMP '1900-01-01') - INTERVAL '3 days' FROM {{ this }})` beat `WHERE updated_at > (SELECT MAX(updated_at) FROM {{ this }})`?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "It skips the need for a `unique_key` when running with `incremental_strategy='append'`", "is_correct": False},
                    {"label": "B", "text": "The 3-day lookback captures late-arriving records with older timestamps without manual backfills, and `COALESCE` ensures an empty target table loads all history instead of evaluating `>= NULL` (0 rows)", "is_correct": True},
                    {"label": "C", "text": "SQL engines cannot compare timestamps using `>` without an interval", "is_correct": False},
                    {"label": "D", "text": "Subtracting 3 days reduces warehouse compute cost to zero", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Late-arriving mobile or CDC events often carry an `updated_at` earlier than the target high-water mark, so a 3-day lookback absorbs them automatically; wrapping `MAX(...)` in `COALESCE` ensures an empty target falls back to `'1900-01-01'` instead of evaluating `>= NULL` (which drops every row).\n"
                    "- **A — Wrong:** Re-reading a 3-day lookback window under `incremental_strategy='append'` duplicates overlapping rows; lookback windows must be paired with `merge` or `delete+insert` and a `unique_key`.\n"
                    "- **C — Wrong:** SQL engines compare timestamps directly with `>`; the `INTERVAL '3 days'` subtraction exists to capture late arrivals, not to satisfy SQL syntax.\n"
                    "- **D — Wrong:** Subtracting 3 days scans slightly more source rows per run to gain late-data completeness rather than reducing compute cost to zero."
                ),
            },
            {
                "question": "Why must you deduplicate `source_batch` with `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC, ingestion_seq DESC)` BEFORE passing it into a dbt `merge` model?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "SQL `MERGE` crashes with a nondeterministic/cardinality error if two source rows match the same target `unique_key`, and a tie-breaker guarantees identical winners across re-runs", "is_correct": True},
                    {"label": "B", "text": "dbt forbids `ORDER BY` clauses inside staging models", "is_correct": False},
                    {"label": "C", "text": "SQL `MERGE` automatically averages duplicate amounts if not deduplicated", "is_correct": False},
                    {"label": "D", "text": "Deduplication converts a `merge` strategy into an `append` strategy", "is_correct": False},
                ],
                "explanation": (
                    "**Why A is correct:** Warehouses throw a cardinality or nondeterministic-update error when `MERGE` matches multiple source rows to one target `unique_key`, and adding a monotonic tie-breaker (`ingestion_seq DESC`) ensures identical winners across retries.\n"
                    "- **B — Wrong:** dbt does not forbid `ORDER BY` inside window functions or CTEs, which are standard patterns in staging and incremental models.\n"
                    "- **C — Wrong:** SQL `MERGE` never automatically aggregates or averages duplicate source rows; it either fails or applies an arbitrary nondeterministic row.\n"
                    "- **D — Wrong:** Deduplicating the source batch only guarantees a 1:1 key match into `MERGE` and does not change the incremental materialization strategy to `append`."
                ),
            },
            {
                "question": "On a 10-billion-row daily-partitioned event table, when is `incremental_strategy='insert_overwrite'` preferable to `merge`—and what must you add if you still need `merge`?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "`merge` is always cheaper because it never scans the target table", "is_correct": False},
                    {"label": "B", "text": "`insert_overwrite` replaces whole date partitions cheaply (avoiding `MERGE` crashes and naturally removing source-deleted rows in those partitions); if using `merge`, add `incremental_predicates` to prune target partition scans", "is_correct": True},
                    {"label": "C", "text": "`insert_overwrite` updates individual cells in place without touching Parquet files", "is_correct": False},
                    {"label": "D", "text": "`incremental_predicates` disables primary-key matching during `merge`", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** On massive partition-aligned event logs, `insert_overwrite` atomically replaces only the touched date partitions (avoiding full-table joins, duplicate-key `MERGE` crashes, and stale source-deleted rows); when scattered historical updates still require `merge`, `incremental_predicates` prunes untouched target partitions.\n"
                    "- **A — Wrong:** An unconstrained `merge` scans and joins against the entire 10B-row target table to locate matching keys, making it far more expensive unless pruned.\n"
                    "- **C — Wrong:** Cloud warehouses store immutable columnar files, so `insert_overwrite` replaces whole partitions atomically rather than mutating individual cells in place.\n"
                    "- **D — Wrong:** `incremental_predicates` adds a target partition-pruning filter alongside the `unique_key` join condition rather than disabling primary-key matching."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Bounded 3-Day Lookback Extraction with Empty-Target Guard",
                "scenario": (
                    "Simulate the `source_batch` CTE of a dbt incremental model using `existing_orders` (representing `{{ this }}`) and `stg_orders`. "
                    "Select all rows from `stg_orders` (`order_id`, `customer_id`, `status`, `amount`, `updated_at`) where `updated_at` is within "
                    "`>= COALESCE(MAX(existing_orders.updated_at), '1900-01-01') - 3 days`. "
                    "Notice that `O-2` (`2026-03-09 08:00:00`) is *older* than `existing_orders`'s max (`2026-03-10 12:00:00`), yet MUST be captured as a late-arriving record, "
                    "while `O-0` (`2026-03-05`) falls outside the 3-day window. Sort by `order_id`."
                ),
                "hint": "Compute `COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days'` from `existing_orders`.",
                "data": existing_s1,
                "table_name": "existing_orders",
                "extra_tables": {"stg_orders": stg_s1},
                "evaluation_criteria": [
                    "Captures late-arriving `O-2` inside the 3-day lookback window alongside new `O-3`",
                    "Excludes stale `O-0` outside the 3-day lookback window",
                    "Handles empty `existing_orders` safely via `COALESCE` / fallback epoch timestamp",
                ],
                "solution_code": """\
if existing_orders.empty:
    watermark = pd.Timestamp("1900-01-01")
else:
    watermark = pd.to_datetime(existing_orders["updated_at"]).max()

cutoff = watermark - pd.Timedelta(days=3)
mask = pd.to_datetime(stg_orders["updated_at"]) >= cutoff

result = (
    stg_orders.loc[mask, ["order_id", "customer_id", "status", "amount", "updated_at"]]
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
SELECT order_id, customer_id, status, amount, updated_at
FROM stg_orders
WHERE CAST(updated_at AS TIMESTAMP) >= (
    SELECT COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days'
    FROM existing_orders
)
ORDER BY order_id;
""",
                "full_explanation": r"""
#### 1. Watermark Extraction with Empty-Target Guard

**`if existing_orders.empty:`**
- `if` — conditional guard run before querying `existing_orders["updated_at"]`.
- `existing_orders.empty` — Pandas boolean property that evaluates `True` when the target table has zero rows (such as an initial full refresh or newly recreated table), preventing `.max()` from returning `NaT` (which would cause every subsequent `>= cutoff` comparison to evaluate `False`).

**`watermark = pd.Timestamp("1900-01-01")`**
- `watermark =` — binds the high-water mark variable to a safe fallback timestamp.
- `pd.Timestamp("1900-01-01")` — constructs a Pandas `Timestamp` at an ancient epoch sentinel (`1900-01-01 00:00:00`) so every historical row in `stg_orders` passes the lookback filter when `existing_orders` is empty.

**`else:`**
- `else:` — branch executed during normal incremental runs when `existing_orders` already contains historical rows.

**`watermark = pd.to_datetime(existing_orders["updated_at"]).max()`**
- `existing_orders["updated_at"]` — selects the `updated_at` column Series from the existing target DataFrame.
- `pd.to_datetime(...)` — parses the ISO-8601 timestamp strings into true `datetime64[ns]` values so comparisons and timedelta arithmetic behave chronologically rather than lexicographically.
- `.max()` — computes the single latest timestamp currently stored in the target table and binds it to `watermark`.

#### 2. Bounded 3-Day Lookback Cutoff & Filtering Mask

**`cutoff = watermark - pd.Timedelta(days=3)`**
- `cutoff =` — stores the inclusive lower bound of the incremental lookback window.
- `pd.Timedelta(days=3)` — creates an exact 3-day duration object.
- `watermark - ...` — shifts the high-water mark back by 72 hours so late-arriving mobile or CDC events with timestamps older than `watermark` are still captured automatically.

**`mask = pd.to_datetime(stg_orders["updated_at"]) >= cutoff`**
- `pd.to_datetime(stg_orders["updated_at"])` — converts every staging row's `updated_at` string to a `datetime64[ns]` Series for type-safe comparison against `cutoff`.
- `>= cutoff` — inclusive comparison keeping records at or after the 3-day lookback boundary (dropping stale historical rows outside the window).
- `mask =` — stores the resulting boolean Series (`True` for rows inside the window, `False` for rows outside).

#### 3. Column Projection, Deterministic Sorting & Index Reset

**`result = (`**
- `result =` — assigns the final filtered DataFrame to the variable inspected by the grading harness; the outer `(` enables clean multi-line method chaining without backslash continuations.

**`stg_orders.loc[mask, ["order_id", "customer_id", "status", "amount", "updated_at"]]`**
- `stg_orders.loc[...]` — label-based Pandas indexer selecting both matching rows and an explicit column schema in one step.
- `mask` — row selector retaining only staging records whose `updated_at` falls on or after `cutoff`.
- `["order_id", "customer_id", "status", "amount", "updated_at"]` — explicit column projection guaranteeing exact column order and excluding any auxiliary staging metadata.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — orders surviving rows lexicographically ascending by `order_id` so output ordering is deterministic across runs.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — replaces the original non-contiguous Pandas row indices left behind by filtering and sorting with a clean `0..N-1` `RangeIndex`; `drop=True` discards the old index instead of inserting it as a new column, and the closing `)` completes the chained expression.

#### Putting It Together
`existing_orders` is non-empty with one row (`O-1`, `updated_at = "2026-03-10 12:00:00"`), so `watermark` becomes `2026-03-10 12:00:00` and `cutoff` shifts 3 days earlier to `2026-03-07 12:00:00`. Evaluating `mask` across `stg_orders` excludes stale `O-0` (`2026-03-05 10:00:00 < cutoff`), captures late-arriving `O-2` (`2026-03-09 08:00:00 >= cutoff`, even though it is older than `watermark`), and captures brand-new `O-3` (`2026-03-11 09:00:00 >= cutoff`). Projecting the 5 canonical columns, sorting by `order_id`, and resetting the index yields `result` with `[O-2, O-3]`.
""",
                "full_explanation_sql": r"""
#### 1. Projection & Source Table (`SELECT` / `FROM`)

**`SELECT order_id, customer_id, status, amount, updated_at`**
- `SELECT` — specifies the exact output columns for the incremental source slice.
- `order_id, customer_id, status, amount, updated_at` — projects the five business columns from `stg_orders` in the required schema order without exposing any extra staging metadata columns.

**`FROM stg_orders`**
- `FROM stg_orders` — reads candidate rows from the staging table representing the upstream incoming feed.

#### 2. Bounded 3-Day Lookback Filter (`WHERE` + Scalar Subquery)

**`WHERE CAST(updated_at AS TIMESTAMP) >= (`**
- `WHERE` — filters `stg_orders` row-by-row so only records inside the incremental lookback window survive.
- `CAST(updated_at AS TIMESTAMP)` — explicitly converts each staging row's string `updated_at` value into a native SQL `TIMESTAMP` so temporal comparisons use exact date-time semantics rather than raw text comparison.
- `>= (` — inclusive lower-bound comparison against the single timestamp returned by the scalar subquery.

**`SELECT COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days'`**
- `SELECT` — computes a single scalar cutoff timestamp for the entire query.
- `MAX(CAST(updated_at AS TIMESTAMP))` — casts existing target timestamps and finds the highest `updated_at` watermark currently loaded; returns `NULL` if `existing_orders` has zero rows.
- `COALESCE(..., TIMESTAMP '1900-01-01')` — replaces a `NULL` watermark (empty target table) with the epoch sentinel `TIMESTAMP '1900-01-01'`, preventing `updated_at >= NULL` from evaluating to `UNKNOWN` and returning 0 rows on initial loads.
- `- INTERVAL '3 days'` — subtracts 72 hours from the watermark to create a bounded 3-day lookback window that automatically absorbs late-arriving records.

**`FROM existing_orders`**
- `FROM existing_orders` — reads the current target table (simulating dbt's `{{ this }}` relation) to compute the high-water mark.

**`)`**
- `)` — closes the scalar subquery whose single computed timestamp feeds the outer `>=` predicate.

#### 3. Deterministic Final Ordering (`ORDER BY`)

**`ORDER BY order_id;`**
- `ORDER BY order_id` — sorts the surviving incremental batch ascending by `order_id` for deterministic output; `;` terminates the SQL statement.

#### Putting It Together
The subquery scans the 1-row `existing_orders` table (`O-1` at `2026-03-10 12:00:00`), computes `MAX` as `2026-03-10 12:00:00`, passes it through `COALESCE`, and subtracts `INTERVAL '3 days'` to produce the scalar cutoff `2026-03-07 12:00:00`. The outer query scans the 3-row `stg_orders` grain (`O-0`, `O-2`, `O-3`), drops stale `O-0` (`2026-03-05 10:00:00`), retains late-arriving `O-2` (`2026-03-09 08:00:00`) and new `O-3` (`2026-03-11 09:00:00`), and sorts the 2 surviving rows ascending by `order_id`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": ["O-2", "O-3"],
                    "customer_id": [20, 30],
                    "status": ["completed", "pending"],
                    "amount": [75.0, 120.0],
                    "updated_at": ["2026-03-09 08:00:00", "2026-03-11 09:00:00"],
                }),
                "big_o_explanation": "**Time:** O(T + S) scan for watermark and window filter. **Space:** O(S_window).",
                "follow_up_probes": [
                    "How do you choose the right lookback size (e.g., 3 days vs. 7 days vs. 30 days) using production ingestion-lag percentiles?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Deterministic Source-Batch Deduplication Before MERGE",
                "scenario": (
                    "`stg_orders` contains multiple updates for the same `order_id` within a single batch: "
                    "`O-2` has two rows with the **exact same `updated_at`** (`ingestion_seq` 1 vs. 2), and `O-3` has two sequential timestamps. "
                    "Deduplicate `stg_orders` to exactly one winning row per `order_id` ordered by `updated_at DESC, ingestion_seq DESC` "
                    "so a downstream `MERGE` never crashes with a duplicate-key error. "
                    "Return `order_id`, `customer_id`, `status`, `amount`, `updated_at`, sorted by `order_id`."
                ),
                "hint": "Use `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC, ingestion_seq DESC)` in SQL or `sort_values(['updated_at', 'ingestion_seq']).drop_duplicates(subset=['order_id'], keep='last')` in Pandas.",
                "data": stg_s2,
                "table_name": "stg_orders",
                "extra_tables": {},
                "evaluation_criteria": [
                    "Eliminates duplicate `order_id` keys before `MERGE`",
                    "Breaks the `O-2` timestamp tie deterministically using `ingestion_seq DESC` (`completed`, `80.0`)",
                    "Picks latest timestamp for `O-3` (`shipped`) and retains unique `O-4`",
                ],
                "solution_code": """\
result = (
    stg_orders.sort_values(["order_id", "updated_at", "ingestion_seq"])
    .drop_duplicates(subset=["order_id"], keep="last")[
        ["order_id", "customer_id", "status", "amount", "updated_at"]
    ]
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH ranked AS (
    SELECT
        order_id,
        customer_id,
        status,
        amount,
        updated_at,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY updated_at DESC, ingestion_seq DESC
        ) AS rn
    FROM stg_orders
)
SELECT order_id, customer_id, status, amount, updated_at
FROM ranked
WHERE rn = 1
ORDER BY order_id;
""",
                "full_explanation": r"""
#### 1. Deterministic Ordering & Deduplication Pipeline

**`result = (`**
- `result =` — binds the deduplicated DataFrame to the expected `result` variable; `(` starts a parenthesized multi-line method chain.

**`stg_orders.sort_values(["order_id", "updated_at", "ingestion_seq"])`**
- `stg_orders.sort_values(...)` — sorts all rows in `stg_orders` in ascending order across a three-key hierarchy.
- `["order_id", "updated_at", "ingestion_seq"]` — groups identical `order_id` records together, orders them chronologically ascending by ISO-8601 `updated_at`, and breaks exact timestamp ties ascending by the monotonic `ingestion_seq` column so the winning (most recent) record always lands at the bottom of each `order_id` group.

**`.drop_duplicates(subset=["order_id"], keep="last")[`**
- `.drop_duplicates(...)` — collapses duplicate keys down to one row per `order_id` so a downstream `MERGE` never encounters a duplicate-key cardinality violation.
- `subset=["order_id"]` — defines uniqueness strictly on the business primary key `order_id` (ignoring differing `status`, `amount`, or `ingestion_seq` values).
- `keep="last"` — retains the final row in each ascending-sorted `order_id` group, which corresponds to the highest `(updated_at, ingestion_seq)` pair; the trailing `[` begins column selection on the deduplicated DataFrame.

#### 2. Output Schema Projection & Final Normalization

**`["order_id", "customer_id", "status", "amount", "updated_at"]`**
- `["order_id", "customer_id", "status", "amount", "updated_at"]` — selects only the five target table columns and drops the tie-breaking metadata column `ingestion_seq` from the final output.

**`]`**
- `]` — closes the column-projection indexing operation on the deduplicated DataFrame.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — explicitly guarantees final output rows are ordered ascending by `order_id`.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — renumbers the surviving rows to a clean `0..N-1` `RangeIndex` without adding the prior index as a data column.

**`)`**
- `)` — closes the parenthesized method chain and completes the assignment to `result`.

#### Putting It Together
`stg_orders` enters with 5 rows across 3 unique `order_id` keys: two `O-2` rows tied at `2026-03-09 08:00:00` (`ingestion_seq` 1 with `pending`/`75.0` vs. `ingestion_seq` 2 with `completed`/`80.0`), two `O-3` rows (`2026-03-10 10:00:00` `pending` vs. `2026-03-11 14:00:00` `shipped`), and one `O-4` row (`2026-03-11 15:00:00` `completed`/`45.0`). Sorting ascending by `["order_id", "updated_at", "ingestion_seq"]` places `O-2` (`seq=2`) and `O-3` (`2026-03-11 14:00:00`) last in their groups, so `drop_duplicates(subset=["order_id"], keep="last")` keeps exactly 3 deterministic rows (`O-2`, `O-3`, `O-4`) without `ingestion_seq` in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `ranked` (Window Ranking per `order_id`)

**`WITH ranked AS (`**
- `WITH` — opens a Common Table Expression (CTE) that lets us compute a window function rank before filtering on it (SQL prohibits referencing window functions directly in a `WHERE` clause).
- `ranked AS (` — names the intermediate result set `ranked` and opens its defining query.

**`SELECT`**
- `SELECT` — starts the projection list for each staged row plus its computed rank.

**`order_id,`**
- `order_id,` — carries forward the business primary key that will match the target table during `MERGE`.

**`customer_id,`**
- `customer_id,` — carries forward the customer identifier associated with each order update.

**`status,`**
- `status,` — carries forward the order lifecycle state (`pending`, `completed`, `shipped`).

**`amount,`**
- `amount,` — carries forward the monetary amount of each version of the order.

**`updated_at,`**
- `updated_at,` — carries forward the update timestamp for output and ranking visibility.

**`ROW_NUMBER() OVER (`**
- `ROW_NUMBER()` — window function assigning a unique sequential integer (`1, 2, 3, ...`) within each partition with no ties, guaranteeing at most one row receives `rn = 1` per key.
- `OVER (` — opens the window specification controlling partitioning and ordering.

**`PARTITION BY order_id`**
- `PARTITION BY order_id` — divides `stg_orders` into independent groups by primary key so the row counter resets to `1` for every distinct `order_id`.

**`ORDER BY updated_at DESC, ingestion_seq DESC`**
- `ORDER BY` — defines which row wins rank `1` inside each `order_id` partition.
- `updated_at DESC` — prioritizes the latest event timestamp first.
- `, ingestion_seq DESC` — deterministic secondary tie-breaker ensuring that if two rows share the exact same `updated_at`, the higher ingestion sequence always wins identically on every retry.

**`) AS rn`**
- `)` — closes the `OVER (...)` window specification.
- `AS rn` — aliases the computed rank column as `rn` so the outer query can filter on `WHERE rn = 1`.

**`FROM stg_orders`**
- `FROM stg_orders` — reads all raw rows from the incoming staging batch (5 rows, including duplicates).

**`)`**
- `)` — closes the `ranked` CTE definition.

#### 2. Deduplicated Output Selection & Ordering

**`SELECT order_id, customer_id, status, amount, updated_at`**
- `SELECT order_id, customer_id, status, amount, updated_at` — projects only the 5 canonical target columns, cleanly dropping the helper `rn` and `ingestion_seq` columns.

**`FROM ranked`**
- `FROM ranked` — reads from the CTE containing all 5 rows annotated with their per-`order_id` ranks.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps strictly the single winning row per `order_id` partition, eliminating all superseded versions and duplicate ties before `MERGE`.

**`ORDER BY order_id;`**
- `ORDER BY order_id;` — sorts the deduplicated output ascending by `order_id` and terminates the statement.

#### Putting It Together
The raw `stg_orders` grain contains 5 rows with duplicate keys (`O-2` appears twice with identical `updated_at = 2026-03-09 08:00:00` and `ingestion_seq` 1 vs. 2; `O-3` appears twice across two timestamps; `O-4` appears once). The `ranked` CTE preserves all 5 rows while assigning `rn = 1` to `O-2` (`seq=2`, `completed`, `80.0`), `O-3` (`2026-03-11 14:00:00`, `shipped`), and `O-4` (`completed`, `45.0`). Filtering `WHERE rn = 1` collapses the grain to strictly 1 row per `order_id`, returning 3 rows sorted `[O-2, O-3, O-4]`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": ["O-2", "O-3", "O-4"],
                    "customer_id": [20, 30, 40],
                    "status": ["completed", "shipped", "completed"],
                    "amount": [80.0, 120.0, 45.0],
                    "updated_at": [
                        "2026-03-09 08:00:00",
                        "2026-03-11 14:00:00",
                        "2026-03-11 15:00:00",
                    ],
                }),
                "big_o_explanation": "**Time:** O(S log S) partition sort. **Space:** O(S).",
                "follow_up_probes": [
                    "Why is `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC)` without a tie-breaker a hidden idempotency bug?",
                ],
            },
            {
                "stage_number": 3,
                "title": "End-to-End Idempotent Incremental MERGE Snapshot",
                "scenario": (
                    "Combine Stage 1 and Stage 2 to produce the exact post-`MERGE` state of `fct_orders` given `existing_orders` and `stg_orders`:\n"
                    "1. Filter `stg_orders` using the 3-day lookback window relative to `MAX(existing_orders.updated_at)` (dropping `O-0`).\n"
                    "2. Deterministically deduplicate that incremental slice by `order_id` (`updated_at DESC, ingestion_seq DESC`) so `O-2` resolves to `'refunded'` (`0.0`).\n"
                    "3. Upsert (`MERGE`) the deduped slice into `existing_orders` by `order_id` (preserving untouched `O-1` and `O-3`, updating `O-2`, and inserting late `O-4` + new `O-5`).\n"
                    "Return `order_id`, `customer_id`, `status`, `amount`, `updated_at`, sorted by `order_id`."
                ),
                "hint": "Keep rows from `existing_orders` whose `order_id` is NOT in `deduped_batch` (use `NOT EXISTS` / `~isin(...)`), then `UNION ALL` / `pd.concat` with `deduped_batch`.",
                "data": existing_s3,
                "table_name": "existing_orders",
                "extra_tables": {"stg_orders": stg_s3},
                "evaluation_criteria": [
                    "Combines 3-day lookback filter, deterministic source deduplication, and primary-key upsert cleanly",
                    "Preserves historical untouched target rows (`O-1`, `O-3`) while updating `O-2` and inserting `O-4` & `O-5`",
                    "Guarantees 100% idempotency if the exact same `stg_orders` batch is merged again",
                ],
                "solution_code": """\
if existing_orders.empty:
    watermark = pd.Timestamp("1900-01-01")
else:
    watermark = pd.to_datetime(existing_orders["updated_at"]).max()

cutoff = watermark - pd.Timedelta(days=3)
source_batch = stg_orders[pd.to_datetime(stg_orders["updated_at"]) >= cutoff]

deduped = (
    source_batch.sort_values(["order_id", "updated_at", "ingestion_seq"])
    .drop_duplicates(subset=["order_id"], keep="last")[
        ["order_id", "customer_id", "status", "amount", "updated_at"]
    ]
)

preserved = existing_orders[~existing_orders["order_id"].isin(deduped["order_id"])]
result = (
    pd.concat([preserved, deduped], ignore_index=True)
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH source_batch AS (
    SELECT order_id, customer_id, status, amount, updated_at, ingestion_seq
    FROM stg_orders
    WHERE CAST(updated_at AS TIMESTAMP) >= (
        SELECT COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days'
        FROM existing_orders
    )
),
deduped AS (
    SELECT order_id, customer_id, status, amount, updated_at
    FROM (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY order_id
                ORDER BY updated_at DESC, ingestion_seq DESC
            ) AS rn
        FROM source_batch
    ) ranked
    WHERE rn = 1
),
preserved AS (
    SELECT e.order_id, e.customer_id, e.status, e.amount, e.updated_at
    FROM existing_orders e
    WHERE NOT EXISTS (
        SELECT 1 FROM deduped d WHERE d.order_id = e.order_id
    )
)
SELECT order_id, customer_id, status, amount, updated_at FROM preserved
UNION ALL
SELECT order_id, customer_id, status, amount, updated_at FROM deduped
ORDER BY order_id;
""",
                "full_explanation": r"""
#### 1. Watermark Extraction & 3-Day Lookback Slice

**`if existing_orders.empty:`**
- `if` — conditional guard checking whether the target table has zero rows before computing a maximum timestamp.
- `existing_orders.empty` — returns `True` on an empty target DataFrame, avoiding a `NaT` watermark that would invalidate the `>= cutoff` comparison.

**`watermark = pd.Timestamp("1900-01-01")`**
- `watermark =` — assigns the fallback high-water mark when no target rows exist yet.
- `pd.Timestamp("1900-01-01")` — ancient epoch timestamp ensuring an initial load absorbs all historical staging rows.

**`else:`**
- `else:` — branch executed when `existing_orders` already holds historical records.

**`watermark = pd.to_datetime(existing_orders["updated_at"]).max()`**
- `existing_orders["updated_at"]` — extracts the existing target's timestamp column.
- `pd.to_datetime(...)` — parses ISO-8601 strings into `datetime64[ns]` values for accurate temporal arithmetic.
- `.max()` — returns the single latest target timestamp as the incremental watermark.

**`cutoff = watermark - pd.Timedelta(days=3)`**
- `cutoff =` — stores the inclusive lower bound of the lookback window.
- `watermark - pd.Timedelta(days=3)` — moves the boundary 3 days earlier so late-arriving orders and replayed corrections within the past 72 hours are captured.

**`source_batch = stg_orders[pd.to_datetime(stg_orders["updated_at"]) >= cutoff]`**
- `pd.to_datetime(stg_orders["updated_at"]) >= cutoff` — evaluates a boolean Series marking every staging row whose timestamp falls on or after `cutoff`.
- `stg_orders[...]` — filters `stg_orders` down to the incremental lookback slice (dropping stale rows outside the 3-day window).
- `source_batch =` — binds the filtered staging DataFrame for deduplication.

#### 2. Deterministic Deduplication of the Incremental Slice

**`deduped = (`**
- `deduped =` — stores the strictly 1-row-per-`order_id` upsert batch; `(` enables multi-line method chaining.

**`source_batch.sort_values(["order_id", "updated_at", "ingestion_seq"])`**
- `source_batch.sort_values(...)` — sorts candidate rows ascending by `order_id`, then ISO-8601 `updated_at`, then monotonic `ingestion_seq` so the latest winning version of every key always appears last in its group.

**`.drop_duplicates(subset=["order_id"], keep="last")[`**
- `.drop_duplicates(subset=["order_id"], keep="last")` — keeps only the final (highest `updated_at`, highest `ingestion_seq`) row per `order_id`, eliminating duplicate keys before upserting into `existing_orders`; `[` begins column projection.

**`["order_id", "customer_id", "status", "amount", "updated_at"]`**
- `["order_id", "customer_id", "status", "amount", "updated_at"]` — projects the exact five columns matching `existing_orders` and drops the staging-only `ingestion_seq` column.

**`]`**
- `]` — closes the column selection bracket.

**`)`**
- `)` — closes the parenthesized `deduped` pipeline.

#### 3. Idempotent Anti-Join Preservation & Upsert Concatenation

**`preserved = existing_orders[~existing_orders["order_id"].isin(deduped["order_id"])]`**
- `existing_orders["order_id"].isin(deduped["order_id"])` — produces a boolean mask identifying existing target rows whose `order_id` is about to be replaced by a newer row in `deduped`.
- `~` — bitwise logical NOT inverting the mask so it selects only *untouched* historical target rows whose keys do NOT appear in `deduped`.
- `existing_orders[...]` — retains untouched historical rows verbatim (never losing rows older than the 3-day lookback window).
- `preserved =` — binds the unchanged target subset.

**`result = (`**
- `result =` — binds the final post-`MERGE` snapshot DataFrame; `(` starts the final chain.

**`pd.concat([preserved, deduped], ignore_index=True)`**
- `pd.concat([preserved, deduped], ...)` — vertically stacks the untouched existing rows with the deduplicated updates and newly inserted rows, completing the upsert (`MERGE`).
- `ignore_index=True` — discards overlapping source indices during concatenation and assigns fresh sequential indices.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — sorts the merged target snapshot ascending by `order_id` for deterministic verification.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — normalizes the post-sort index to `0..N-1` without keeping the pre-sort index as a column.

**`)`**
- `)` — closes the parenthesized expression.

#### Putting It Together
From `existing_orders` (`O-1` at `2026-03-01`, `O-2` at `2026-03-09`, `O-3` at `2026-03-10 12:00:00`), `watermark` is `2026-03-10 12:00:00` and `cutoff` is `2026-03-07 12:00:00`. Filtering `stg_orders` drops stale `O-0` (`2026-03-04`) and keeps 4 rows (`O-2` seq 1 & 2, late `O-4` at `2026-03-08 16:00:00`, new `O-5` at `2026-03-11 09:00:00`). Deduplicating `source_batch` resolves `O-2`'s timestamp tie in favor of `ingestion_seq=2` (`refunded`, `0.0`), leaving `deduped` with `[O-2, O-4, O-5]`. The anti-join preserves untouched `[O-1, O-3]` from `existing_orders`, and `pd.concat` merges them into the idempotent 5-row `result` sorted `[O-1, O-2, O-3, O-4, O-5]`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `source_batch` (Bounded 3-Day Lookback Extraction)

**`WITH source_batch AS (`**
- `WITH source_batch AS (` — begins a multi-CTE pipeline by defining `source_batch`, the incremental slice of incoming staging records.

**`SELECT order_id, customer_id, status, amount, updated_at, ingestion_seq`**
- `SELECT ...` — retains all five target columns plus `ingestion_seq`, which is required in the next CTE to break timestamp ties deterministically.

**`FROM stg_orders`**
- `FROM stg_orders` — reads all incoming staging records.

**`WHERE CAST(updated_at AS TIMESTAMP) >= (`**
- `WHERE CAST(updated_at AS TIMESTAMP) >= (` — casts each staging timestamp to native `TIMESTAMP` and compares it inclusively against the scalar lookback cutoff.

**`SELECT COALESCE(MAX(CAST(updated_at AS TIMESTAMP)), TIMESTAMP '1900-01-01') - INTERVAL '3 days'`**
- `MAX(CAST(updated_at AS TIMESTAMP))` — finds the high-water mark currently persisted in `existing_orders`.
- `COALESCE(..., TIMESTAMP '1900-01-01')` — guards against an empty target table returning `NULL`, ensuring an initial run loads full history rather than dropping every row via `>= NULL`.
- `- INTERVAL '3 days'` — opens a 3-day lookback window before the watermark to capture late-arriving new rows and replayed updates.

**`FROM existing_orders`**
- `FROM existing_orders` — reads the existing target relation (dbt `{{ this }}`) to compute the watermark.

**`)`**
- `)` — closes the scalar cutoff subquery.

**`),`**
- `),` — closes the `source_batch` CTE and chains into the next CTE.

#### 2. CTE: `deduped` (Deterministic Key Deduplication)

**`deduped AS (`**
- `deduped AS (` — defines the second CTE that guarantees strictly one winning row per `order_id` before upserting.

**`SELECT order_id, customer_id, status, amount, updated_at`**
- `SELECT ...` — projects only the 5 target-table columns, stripping out the internal `ingestion_seq` and `rn` helper columns.

**`FROM (`**
- `FROM (` — opens an inline derived table (`ranked`) so we can compute `ROW_NUMBER()` and filter on `WHERE rn = 1` inside this CTE.

**`SELECT`**
- `SELECT` — starts the inner subquery projection.

**`*,`**
- `*,` — passes through all columns from `source_batch` to the outer `deduped` projection.

**`ROW_NUMBER() OVER (`**
- `ROW_NUMBER() OVER (` — assigns a strictly unique integer rank (`1, 2, ...`) per key partition with no ties.

**`PARTITION BY order_id`**
- `PARTITION BY order_id` — groups duplicate updates for the same order together so ranking restarts at `1` for every `order_id`.

**`ORDER BY updated_at DESC, ingestion_seq DESC`**
- `ORDER BY updated_at DESC, ingestion_seq DESC` — places the newest timestamp first and breaks exact timestamp ties deterministically using the highest monotonic `ingestion_seq`.

**`) AS rn`**
- `) AS rn` — closes the window specification and names the rank column `rn`.

**`FROM source_batch`**
- `FROM source_batch` — reads only the bounded lookback slice produced by CTE 1 (avoiding sorting stale historical staging rows).

**`) ranked`**
- `) ranked` — closes and aliases the derived table as `ranked`.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps only the single winning version for each `order_id` in the incremental batch.

**`),`**
- `),` — closes the `deduped` CTE and moves to the target-preservation CTE.

#### 3. CTE: `preserved` (Anti-Join for Untouched Target Rows)

**`preserved AS (`**
- `preserved AS (` — defines the third CTE containing every row in `existing_orders` that is NOT being overwritten by `deduped`.

**`SELECT e.order_id, e.customer_id, e.status, e.amount, e.updated_at`**
- `SELECT e.order_id, ...` — projects the five canonical columns from table alias `e` (`existing_orders`).

**`FROM existing_orders e`**
- `FROM existing_orders e` — reads the existing target snapshot under short alias `e`.

**`WHERE NOT EXISTS (`**
- `WHERE NOT EXISTS (` — anti-join predicate keeping row `e` only when no matching key exists in `deduped`; unlike `NOT IN`, `NOT EXISTS` is completely immune to `NULL` traps.

**`SELECT 1 FROM deduped d WHERE d.order_id = e.order_id`**
- `SELECT 1` — lightweight existence probe (the constant `1` avoids projecting unused columns).
- `FROM deduped d WHERE d.order_id = e.order_id` — correlates the incoming deduplicated batch `d` against the target row `e` on primary key `order_id`.

**`)`**
- `)` — closes the `NOT EXISTS` correlated subquery.

**`)`**
- `)` — closes the `preserved` CTE.

#### 4. Final Upsert Assembly (`UNION ALL` & `ORDER BY`)

**`SELECT order_id, customer_id, status, amount, updated_at FROM preserved`**
- `SELECT ... FROM preserved` — emits all untouched historical target rows (`O-1`, `O-3`).

**`UNION ALL`**
- `UNION ALL` — stacks the preserved target rows and incoming deduplicated rows without an expensive redundant `DISTINCT` sort because the `NOT EXISTS` anti-join guarantees the two key sets are strictly disjoint.

**`SELECT order_id, customer_id, status, amount, updated_at FROM deduped`**
- `SELECT ... FROM deduped` — emits all updated rows (`O-2`) and newly inserted rows (`O-4`, `O-5`) from the incremental slice.

**`ORDER BY order_id;`**
- `ORDER BY order_id;` — sorts the combined post-`MERGE` snapshot ascending by `order_id` and terminates the query.

#### Putting It Together
The query starts with 3 rows in `existing_orders` (`O-1`, `O-2`, `O-3`, max `2026-03-10 12:00:00`) and 5 rows in `stg_orders` (`O-0`, two `O-2` rows, `O-4`, `O-5`). `source_batch` applies the `2026-03-07 12:00:00` cutoff, dropping stale `O-0` and keeping 4 rows. `deduped` collapses the 4 rows to 3 unique `order_id` keys (`O-2` resolved to `ingestion_seq=2` `refunded`/`0.0`, late-arriving `O-4`, and new `O-5`). `preserved` filters `existing_orders` via `NOT EXISTS`, dropping the superseded `O-2` and keeping 2 untouched rows (`O-1`, `O-3`). Finally, `UNION ALL` combines the 2 preserved rows with the 3 deduplicated rows into an idempotent 5-row grain sorted `[O-1, O-2, O-3, O-4, O-5]`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": ["O-1", "O-2", "O-3", "O-4", "O-5"],
                    "customer_id": [10, 20, 30, 40, 50],
                    "status": ["completed", "refunded", "shipped", "completed", "completed"],
                    "amount": [100.0, 0.0, 200.0, 60.0, 150.0],
                    "updated_at": [
                        "2026-03-01 10:00:00",
                        "2026-03-09 08:00:00",
                        "2026-03-10 12:00:00",
                        "2026-03-08 16:00:00",
                        "2026-03-11 09:00:00",
                    ],
                }),
                "big_o_explanation": "**Time:** O(T + S_window log S_window) using anti-join preservation + deduped union. **Space:** O(T + S_window).",
                "follow_up_probes": [
                    "In dbt, how would you add `incremental_predicates` to this model so Snowflake/BigQuery doesn't scan all historical partitions of `existing_orders` during `MERGE`?",
                    "What happens if an order was hard-deleted in the source system 2 days ago—does `merge` delete it automatically, or how does `insert_overwrite` / tombstone handling differ?",
                ],
            },
        ],
    }
