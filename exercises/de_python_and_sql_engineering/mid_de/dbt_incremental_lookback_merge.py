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
                    "Mobile/offline events and delayed CDC batches frequently land hours later with an `updated_at` earlier than the target table's high-water mark. "
                    "A bounded lookback window re-reads a small recent slice so late rows are absorbed automatically, while `COALESCE` guards against an empty `{{ this }}` "
                    "returning `NULL` (since `updated_at >= NULL` drops every row). Always pair a lookback window with `merge` or `delete+insert` so overlapping rows upsert cleanly."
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
                    "Warehouses (Snowflake, BigQuery, Postgres, DuckDB) throw an error when `MERGE` attempts to update a single target row from multiple matching source rows. "
                    "Pre-deduplicating on `order_id` guarantees a strict 1:1 match, and including a monotonic tie-breaker (`ingestion_seq`) prevents timestamp ties from flipping results on retry."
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
                    "An unconstrained `MERGE` joins your small incoming batch against the entire 10B-row target table, causing massive scan costs. "
                    "For partition-aligned event logs, `insert_overwrite` atomically swaps only the touched date partitions (and drops rows deleted at source); "
                    "when scattered historical key updates require `merge`, `incremental_predicates` (e.g., `DBT_INTERNAL_DEST.order_date >= ...`) lets the optimizer prune untouched target partitions."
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
