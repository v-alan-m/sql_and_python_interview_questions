import pandas as pd


def get_exercise():
    target_s1 = pd.DataFrame({
        "order_id": [1, 2, 3, 4],
        "run_date": ["2024-03-01", "2024-03-02", "2024-03-02", "2024-03-03"],
        "amount": [50.0, 20.0, 30.0, 80.0],
    })
    incoming_s1 = pd.DataFrame({
        "order_id": [2, 5],
        "run_date": ["2024-03-02", "2024-03-02"],
        "amount": [25.0, 40.0],
    })

    target_s2 = pd.DataFrame({
        "order_id": [10, 20, 30],
        "status": ["shipped", "placed", "placed"],
        "amount": [100.0, 50.0, 75.0],
        "updated_at": [
            "2024-03-02 12:00:00",
            "2024-03-02 09:00:00",
            "2024-03-02 08:00:00",
        ],
        "ingestion_seq": [2, 1, 1],
    })
    incoming_s2 = pd.DataFrame({
        "order_id": [10, 20, 20, 40],
        "status": ["placed", "confirmed", "shipped", "placed"],
        "amount": [100.0, 50.0, 55.0, 120.0],
        "updated_at": [
            "2024-03-02 10:00:00",
            "2024-03-02 11:00:00",
            "2024-03-02 11:00:00",
            "2024-03-02 13:00:00",
        ],
        "ingestion_seq": [1, 2, 3, 1],
    })

    target_s3 = pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5],
        "order_date": [
            "2024-02-28",
            "2024-03-01",
            "2024-03-02",
            "2024-03-03",
            "2024-03-04",
        ],
        "amount": [10.0, 20.0, 30.0, 40.0, 50.0],
    })
    backfill_s3 = pd.DataFrame({
        "order_id": [2, 2, 3, 6],
        "order_date": [
            "2024-03-01",
            "2024-03-01",
            "2024-03-02",
            "2024-03-03",
        ],
        "amount": [20.0, 22.0, 30.0, 60.0],
        "event_seq": [1, 2, 2, 1],
        "is_deleted": [False, False, True, False],
    })

    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['safe-reruns', 'idempotency', 'backfills', 'upsert-merge', 'partition-overwrite', 'pipelines', 'sql', 'pandas'],
        "title": "Safe Re-runs, Idempotent Loads & Backfills",
        "subtitle": "Partition Overwrite, Deterministic MERGE/Upsert, Atomic Backfills, Tombstones",
        "description": (
            "Airflow retried a failed daily orders job after it had already partially written data for `2024-03-02`. "
            "Design idempotent load logic across Entry, Mid, and Senior scenarios so re-running any batch or multi-day "
            "backfill produces the exact same target table with zero duplicates and no corruption of untouched partitions."
        ),
        "difficulty_level": "entry_to_senior",
        "source_inspiration": "Production Batch ETL · Airflow, dbt Incremental Models, Lakehouse Backfills",
        "data": target_s1,
        "table_name": "target_orders",
        "extra_tables": {"incoming_batch": incoming_s1},
        "allowed_modes": ["SQL", "Python"],
        "hint_python": (
            "Find the distinct `run_date` partitions present in `incoming_batch`, drop those dates from `target_orders`, "
            "concatenate `incoming_batch`, and sort by `['run_date', 'order_id']`."
        ),
        "hint_sql": (
            "Keep rows from `target_orders` where `run_date NOT IN (SELECT DISTINCT run_date FROM incoming_batch)` "
            "and `UNION ALL` with `incoming_batch`."
        ),
        "solution_python": """\
rerun_dates = incoming_batch["run_date"].unique()
preserved = target_orders[~target_orders["run_date"].isin(rerun_dates)]
result = (
    pd.concat([preserved, incoming_batch], ignore_index=True)
    .sort_values(["run_date", "order_id"])
    .reset_index(drop=True)
)
""",
        "solution_sql": """\
SELECT order_id, run_date, amount
FROM target_orders
WHERE run_date NOT IN (SELECT DISTINCT run_date FROM incoming_batch)
UNION ALL
SELECT order_id, run_date, amount
FROM incoming_batch
ORDER BY run_date, order_id;
""",
        "deep_dive": (
            "A naive `INSERT INTO` / `pd.concat` append job duplicates rows every time an orchestrator retries a task. "
            "The three workhorse patterns for **safe re-runs** are: "
            "(1) **Partition Overwrite (Delete-Write)** — atomically replace only the affected logical date partition(s) (in relational databases, wrap scoped `DELETE` + `INSERT` inside a single `BEGIN ... COMMIT` transaction using an explicit `:run_date` parameter rather than `CURRENT_DATE` so failures roll back and dashboards never see a blank day); "
            "(2) **Deterministic MERGE / Upsert** — resolve duplicate or out-of-order updates via a monotonic timestamp + sequence tie-breaker; and "
            "(3) **Windowed Atomic Backfill** — rebuild a parameterized `[start_date, end_date]` slice in a staging table, apply tombstones, validate counts, and atomically swap."
        ),
        "big_o_explanation": (
            "**Time:** O(N + M) for partition filtering and concatenation plus O((N + M) log(N + M)) for deterministic sorting.\n"
            "**Space:** O(N + M) for the rebuilt target snapshot (in columnar warehouses, partition overwrite touches only O(M) data)."
        ),
        "mcq_questions": [
            {
                "question": "Why is an append-only `INSERT INTO target SELECT ...` unsafe when an Airflow task retries?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Append-only inserts cannot write numeric columns", "is_correct": False},
                    {"label": "B", "text": "If the first attempt wrote rows before failing downstream, retrying duplicates those rows in the target table", "is_correct": True},
                    {"label": "C", "text": "Airflow blocks retries on SQL operators by default", "is_correct": False},
                    {"label": "D", "text": "Appends automatically delete prior partitions", "is_correct": False},
                ],
                "explanation": (
                    "Without partition overwrite, staging-table swap, or `MERGE`, a retry after a partial or late failure "
                    "appends a second copy of the same records, silently inflating downstream metrics."
                ),
            },
            {
                "question": "Why should a production `MERGE`/upsert include a deterministic tie-breaker (like `ingestion_seq`) alongside `updated_at`?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "SQL `ROW_NUMBER()` fails to compile without two ORDER BY columns", "is_correct": False},
                    {"label": "B", "text": "Two updates can share the same millisecond timestamp; without a tie-breaker, re-runs can non-deterministically pick different winners", "is_correct": True},
                    {"label": "C", "text": "It reduces storage size by 50%", "is_correct": False},
                    {"label": "D", "text": "It removes the need for a primary key", "is_correct": False},
                ],
                "explanation": (
                    "True idempotency requires determinism. If two events have equal `updated_at`, an arbitrary tie-break "
                    "can flip results across retries or distributed shuffles. Adding a monotonic `ingestion_seq` or Kafka offset guarantees identical winners."
                ),
            },
            {
                "question": "Which anti-pattern inside an ETL transformation breaks safe backfills and re-runs?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Parameterizing the pipeline with an explicit `logical_date` / `[start_date, end_date]` window", "is_correct": False},
                    {"label": "B", "text": "Filtering source rows with `WHERE event_date = CURRENT_DATE()` or generating random UUIDs on every run", "is_correct": True},
                    {"label": "C", "text": "Writing to a staging table, running data-quality checks, then atomically swapping partitions", "is_correct": False},
                    {"label": "D", "text": "Using a deterministic hash of business keys for surrogate keys", "is_correct": False},
                ],
                "explanation": (
                    "Relying on wall-clock `CURRENT_DATE()` or non-deterministic `UUID()` means re-running Tuesday's job on Friday "
                    "reads Friday's data and mints new keys. Always parameterize logical dates and derive keys deterministically."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Entry — Idempotent Partition Overwrite (Delete-Write)",
                "scenario": (
                    "We are re-running the `2024-03-02` batch (`incoming_batch`) into `target_orders`. "
                    "Notice that order `2` was corrected (`20.0 -> 25.0`), order `3` was removed from the corrected batch, "
                    "and order `5` was added. Replace **only** the `run_date` partition(s) present in `incoming_batch` "
                    "while leaving `2024-03-01` and `2024-03-03` untouched. Sort by `run_date`, then `order_id`."
                ),
                "hint": (
                    "Exclude any `target_orders` row whose `run_date` appears in `incoming_batch`, then union/concat `incoming_batch`."
                ),
                "data": target_s1,
                "table_name": "target_orders",
                "extra_tables": {"incoming_batch": incoming_s1},
                "evaluation_criteria": [
                    "Replaces the entire `2024-03-02` partition (removing stale order `3`, updating order `2`, adding order `5`)",
                    "Leaves unaffected partitions (`2024-03-01`, `2024-03-03`) completely untouched",
                    "Produces the exact same output if executed multiple times in a row",
                ],
                "solution_code": """\
rerun_dates = incoming_batch["run_date"].unique()
preserved = target_orders[~target_orders["run_date"].isin(rerun_dates)]
result = (
    pd.concat([preserved, incoming_batch], ignore_index=True)
    .sort_values(["run_date", "order_id"])
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
SELECT order_id, run_date, amount
FROM target_orders
WHERE run_date NOT IN (SELECT DISTINCT run_date FROM incoming_batch)
UNION ALL
SELECT order_id, run_date, amount
FROM incoming_batch
ORDER BY run_date, order_id;
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 5, 4],
                    "run_date": ["2024-03-01", "2024-03-02", "2024-03-02", "2024-03-03"],
                    "amount": [50.0, 25.0, 40.0, 80.0],
                }),
                "big_o_explanation": (
                    "**Time:** O(N + M) partition scan/filter.\n"
                    "**Space:** O(N + M) in-memory; in partitioned data lakes, only O(M) partition files are rewritten."
                ),
                "follow_up_probes": [
                    "What happens if a re-run for `2024-03-02` legitimately has 0 rows? Why is deriving `rerun_dates` from `incoming_batch` risky compared to passing `logical_date` explicitly?",
                    "How do you make Delete + Insert atomic so BI readers never see a half-empty partition?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Mid — Deterministic MERGE / Upsert with Tie-Breaker",
                "scenario": (
                    "Now `target_orders` holds the latest state per `order_id`, and `incoming_batch` contains a replay "
                    "with an out-of-order stale event (`order_id=10` at `10:00` vs stored `12:00`), two same-timestamp updates "
                    "for `order_id=20` (`ingestion_seq` 2 and 3), and a new order (`order_id=40`). "
                    "Produce the merged target table keeping the single latest row per `order_id` ordered by "
                    "`updated_at DESC, ingestion_seq DESC`. Sort final output by `order_id`."
                ),
                "hint": (
                    "Combine `target_orders` and `incoming_batch`, then use `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY updated_at DESC, ingestion_seq DESC)` "
                    "in SQL or `sort_values(['updated_at', 'ingestion_seq']).drop_duplicates(subset=['order_id'], keep='last')` in Pandas."
                ),
                "data": target_s2,
                "table_name": "target_orders",
                "extra_tables": {"incoming_batch": incoming_s2},
                "evaluation_criteria": [
                    "Rejects stale incoming event for `order_id=10` (does not regress `shipped` back to `placed`)",
                    "Deterministically breaks the timestamp tie for `order_id=20` using `ingestion_seq`",
                    "Preserves untouched order `30` and inserts new order `40`",
                ],
                "solution_code": """\
combined = pd.concat([target_orders, incoming_batch], ignore_index=True)
result = (
    combined.sort_values(["order_id", "updated_at", "ingestion_seq"])
    .drop_duplicates(subset=["order_id"], keep="last")
    .sort_values("order_id")
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH combined AS (
    SELECT order_id, status, amount, updated_at, ingestion_seq FROM target_orders
    UNION ALL
    SELECT order_id, status, amount, updated_at, ingestion_seq FROM incoming_batch
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY updated_at DESC, ingestion_seq DESC
        ) AS rn
    FROM combined
)
SELECT order_id, status, amount, updated_at, ingestion_seq
FROM ranked
WHERE rn = 1
ORDER BY order_id;
""",
                "expected_output": pd.DataFrame({
                    "order_id": [10, 20, 30, 40],
                    "status": ["shipped", "shipped", "placed", "placed"],
                    "amount": [100.0, 55.0, 75.0, 120.0],
                    "updated_at": [
                        "2024-03-02 12:00:00",
                        "2024-03-02 11:00:00",
                        "2024-03-02 08:00:00",
                        "2024-03-02 13:00:00",
                    ],
                    "ingestion_seq": [2, 3, 1, 1],
                }),
                "big_o_explanation": (
                    "**Time:** O((N + M) log(N + M)) for sort/window deduplication.\n"
                    "**Space:** O(N + M) for the combined snapshot."
                ),
                "follow_up_probes": [
                    "In a warehouse like BigQuery or Snowflake, why is `MERGE INTO` expensive if the target table is unclustered?",
                    "What happens if you run this merge twice with the exact same `incoming_batch`?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Senior — Atomic Backfill Window with Tombstones",
                "scenario": (
                    "A billing bug affected orders in the 3-day backfill window `'2024-03-01'` to `'2024-03-03'`. "
                    "`backfill_events` contains the replayed CDC stream for that window, including duplicate versions "
                    "(`order_id=2` with `event_seq` 1 and 2), a hard-deleted/tombstone order (`order_id=3`, `is_deleted=True`), "
                    "and a newly recovered order (`order_id=6`). "
                    "Atomically rebuild `target_orders` (`order_id`, `order_date`, `amount`) by: "
                    "(1) preserving all rows strictly outside `'2024-03-01'`..`'2024-03-03'`, "
                    "(2) deduplicating `backfill_events` by highest `event_seq` per `order_id`, and "
                    "(3) dropping rows whose latest state has `is_deleted = True`. Sort by `order_date, order_id`."
                ),
                "hint": (
                    "Filter `target_orders` to `order_date < '2024-03-01' OR order_date > '2024-03-03'`. "
                    "Deduplicate `backfill_events` by latest `event_seq` FIRST, THEN filter `is_deleted == False` (filtering before deduplication would resurrect deleted rows!)."
                ),
                "data": target_s3,
                "table_name": "target_orders",
                "extra_tables": {"backfill_events": backfill_s3},
                "evaluation_criteria": [
                    "Deduplicates `backfill_events` BEFORE filtering out tombstones (`is_deleted = True`)",
                    "Replaces the entire explicit backfill window (`2024-03-01`..`2024-03-03`), removing stale order `4` that no longer exists in source",
                    "Preserves untouched boundary partitions (`2024-02-28` and `2024-03-04`)",
                ],
                "solution_code": """\
preserved = target_orders[
    (target_orders["order_date"] < "2024-03-01")
    | (target_orders["order_date"] > "2024-03-03")
]

latest_backfill = (
    backfill_events.sort_values(["order_id", "event_seq"])
    .drop_duplicates(subset=["order_id"], keep="last")
)
active_backfill = latest_backfill[~latest_backfill["is_deleted"]][
    ["order_id", "order_date", "amount"]
]

result = (
    pd.concat([preserved, active_backfill], ignore_index=True)
    .sort_values(["order_date", "order_id"])
    .reset_index(drop=True)
)
""",
                "solution_sql": """\
WITH preserved AS (
    SELECT order_id, order_date, amount
    FROM target_orders
    WHERE order_date < '2024-03-01' OR order_date > '2024-03-03'
),
latest_backfill AS (
    SELECT
        order_id,
        order_date,
        amount,
        is_deleted,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_seq DESC) AS rn
    FROM backfill_events
),
active_backfill AS (
    SELECT order_id, order_date, amount
    FROM latest_backfill
    WHERE rn = 1 AND is_deleted = FALSE
)
SELECT order_id, order_date, amount FROM preserved
UNION ALL
SELECT order_id, order_date, amount FROM active_backfill
ORDER BY order_date, order_id;
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 6, 5],
                    "order_date": [
                        "2024-02-28",
                        "2024-03-01",
                        "2024-03-03",
                        "2024-03-04",
                    ],
                    "amount": [10.0, 22.0, 60.0, 50.0],
                }),
                "big_o_explanation": (
                    "**Time:** O(N + B log B) where N is preserved rows and B is backfill events.\n"
                    "**Space:** O(N + B) for staging the rebuilt window before atomic commit."
                ),
                "follow_up_probes": [
                    "Why would filtering `WHERE is_deleted = FALSE` *before* deduplicating cause a data-resurrection bug?",
                    "How do table formats like Apache Iceberg or Delta Lake let you commit a multi-day backfill atomically with rollback support?",
                ],
            },
        ],
    }
