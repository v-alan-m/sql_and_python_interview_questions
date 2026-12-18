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
                    "**Why B is correct:** Without partition overwrite, staging-table swap, or `MERGE`, a retry after a partial or downstream failure appends a second copy of the same records and silently inflates target metrics.\n"
                    "- **A — Wrong:** Append-only `INSERT` statements support all standard table column types, including numeric columns.\n"
                    "- **C — Wrong:** Airflow supports configurable retries on SQL operators via task and DAG `retries` settings rather than blocking them.\n"
                    "- **D — Wrong:** Standard append-only `INSERT` statements never delete prior partitions; they only add new rows."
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
                    "**Why B is correct:** Idempotency requires deterministic ordering, so adding a monotonic tie-breaker like `ingestion_seq` or a Kafka offset ensures two events with the same `updated_at` always resolve to the exact same winning row across retries and shuffles.\n"
                    "- **A — Wrong:** SQL `ROW_NUMBER()` compiles cleanly with a single `ORDER BY` column, but ties are broken arbitrarily at runtime.\n"
                    "- **C — Wrong:** Adding a tie-breaker column adds metadata per row rather than reducing storage size by 50%.\n"
                    "- **D — Wrong:** Upserts still require a business or primary key (`PARTITION BY order_id`) to identify which entity's versions are being deduplicated."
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
                    "**Why B is correct:** Relying on wall-clock `CURRENT_DATE()` or non-deterministic random `UUID()` generation means re-running Tuesday's job on Friday pulls Friday's data and mints new keys, breaking idempotency and reproducibility.\n"
                    "- **A — Wrong:** Parameterizing explicit `logical_date` or `[start_date, end_date]` windows is the core best practice that enables safe, repeatable backfills.\n"
                    "- **C — Wrong:** Staging data, running data-quality checks, and atomically swapping partitions (Write-Audit-Publish) guarantees safe, atomic backfills.\n"
                    "- **D — Wrong:** Computing surrogate keys from a deterministic hash of business keys yields identical keys on every re-run."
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
                "full_explanation": r"""
#### 1. Identify Partitions Being Replaced

**`rerun_dates = incoming_batch["run_date"].unique()`**
- `incoming_batch["run_date"]` — selects the logical partition date column from the incoming re-run batch.
- `.unique()` — extracts the distinct partition values present in `incoming_batch` (here `["2024-03-02"]`) into a NumPy array bound to `rerun_dates`.

#### 2. Preserve Untouched Target Partitions

**`preserved = target_orders[~target_orders["run_date"].isin(rerun_dates)]`**
- `target_orders["run_date"].isin(rerun_dates)` — returns a boolean mask marking every existing target row whose `run_date` falls in the partitions being overwritten.
- `~` — bitwise logical NOT inverting the mask so rows in `rerun_dates` become `False` (dropped) and all untouched partitions (`2024-03-01`, `2024-03-03`) become `True` (kept).
- `target_orders[...]` — filters `target_orders` to only those unaffected partitions and assigns them to `preserved`, ensuring stale records from the replaced day (such as removed order `3`) do not linger.

#### 3. Concatenate Replacement Partition & Sort Deterministically

**`result = ( pd.concat([preserved, incoming_batch], ignore_index=True) .sort_values(["run_date", "order_id"]) .reset_index(drop=True) )`**
- `(` ... `)` — wraps the multi-line method chain so Python evaluates it as one fluent expression assigned to `result`.
- `pd.concat([preserved, incoming_batch], ignore_index=True)` — vertically stacks the untouched historical rows and the fresh replacement partition rows; `ignore_index=True` discards duplicate source row indices and builds a clean range index.
- `.sort_values(["run_date", "order_id"])` — orders rows chronologically by `run_date`, then by `order_id` ascending for deterministic output.
- `.reset_index(drop=True)` — re-indexes the sorted rows from `0..N-1` (`drop=True` prevents inserting the old index as a column).

#### Putting It Together
`incoming_batch` contains two rows for `2024-03-02` (updated order `2` at `25.0` and new order `5` at `40.0`), so `rerun_dates` is `["2024-03-02"]`. Filtering `target_orders` with `~isin(rerun_dates)` drops old orders `2` (`20.0`) and `3` (`30.0`) from `2024-03-02` while preserving order `1` (`2024-03-01`, `50.0`) and order `4` (`2024-03-03`, `80.0`). Concatenating `preserved` with `incoming_batch` and sorting by `["run_date", "order_id"]` yields 4 rows (`1, 2, 5, 4`) — and re-running the exact same code a second time produces the identical table with zero duplicates.
""",
                "full_explanation_sql": r"""
#### 1. Branch 1: Preserve Untouched Partitions (`target_orders`)

**`SELECT order_id, run_date, amount`**
- `SELECT order_id, run_date, amount` — explicitly lists columns in canonical order so both sides of `UNION ALL` share identical column positions and types.

**`FROM target_orders`**
- `FROM target_orders` — reads the existing target snapshot containing historical partitions.

**`WHERE run_date NOT IN (SELECT DISTINCT run_date FROM incoming_batch)`**
- `SELECT DISTINCT run_date FROM incoming_batch` — subquery returning every logical date partition touched by the incoming re-run batch (`'2024-03-02'`).
- `WHERE run_date NOT IN (...)` — excludes all existing target rows belonging to any re-run partition, cleanly deleting both superseded rows (old order `2`) and removed rows (stale order `3`) while keeping untouched days (`'2024-03-01'`, `'2024-03-03'`). (Assumes `run_date` is non-null, as partition keys enforce; if nullable, `NOT EXISTS` avoids three-valued `NULL` pitfalls.)

#### 2. Branch 2: Append Replacement Partition (`UNION ALL`)

**`UNION ALL`**
- `UNION ALL` — stacks the preserved target rows and the incoming replacement rows without running an expensive global deduplication sort/hash, since the `NOT IN` filter guarantees the two branches cover disjoint `run_date` partitions.

**`SELECT order_id, run_date, amount`**
- `SELECT order_id, run_date, amount` — projects the exact same three columns in matching order from the incoming batch.

**`FROM incoming_batch`**
- `FROM incoming_batch` — supplies the complete, corrected rows for the overwritten partition(s).

#### 3. Final Ordering (`ORDER BY`)

**`ORDER BY run_date, order_id;`**
- `ORDER BY run_date, order_id;` — applies to the entire `UNION ALL` output, sorting rows ascending by partition date and order ID; `;` ends the query.

#### Putting It Together
The target grain starts at 4 rows across three dates (`2024-03-01`: order `1`; `2024-03-02`: orders `2, 3`; `2024-03-03`: order `4`). Branch 1 removes the entire `2024-03-02` partition, leaving 2 untouched rows (`1` and `4`). Branch 2 contributes the 2 replacement rows for `2024-03-02` (corrected order `2` at `25.0` and new order `5` at `40.0`). `UNION ALL` combines them into 4 rows, and `ORDER BY run_date, order_id` outputs `[1, 2, 5, 4]` identically on every retry.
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
                "full_explanation": r"""
#### 1. Combine Existing Target & Incoming Replay Batch

**`combined = pd.concat([target_orders, incoming_batch], ignore_index=True)`**
- `pd.concat([target_orders, incoming_batch], ignore_index=True)` — stacks all current rows from `target_orders` and all replayed/new rows from `incoming_batch` into a single DataFrame so both old and new versions of every `order_id` compete under the exact same ordering rule.
- `ignore_index=True` — creates a continuous `0..(N+M-1)` index instead of preserving overlapping indices from the two tables.
- `combined =` — binds the unified candidate set.

#### 2. Deterministic Sort, Deduplication & Final Ordering

**`result = (`**
- `result = (` — starts a parenthesized fluent method chain assigning the merged snapshot to `result`.

**`combined.sort_values(["order_id", "updated_at", "ingestion_seq"])`**
- `.sort_values(["order_id", "updated_at", "ingestion_seq"])` — sorts rows ascending by `order_id`, then chronologically by ISO timestamp string `updated_at`, then by monotonic integer tie-breaker `ingestion_seq` so the newest, highest-sequence event for each order always lands last.

**`.drop_duplicates(subset=["order_id"], keep="last")`**
- `.drop_duplicates(...)` — collapses multiple versions of the same entity down to one row.
- `subset=["order_id"]` — defines uniqueness strictly on the business primary key `order_id`.
- `keep="last"` — retains the final row per `order_id` from the ascending sort above (the maximum `(updated_at, ingestion_seq)` pair), rejecting out-of-order stale events and resolving identical timestamps deterministically.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — guarantees final output rows are ordered ascending by `order_id`.

**`.reset_index(drop=True) )`**
- `.reset_index(drop=True)` — replaces the sparse post-dedup row labels with a clean `0..U-1` index; `)` closes the parenthesized assignment.

#### Putting It Together
`combined` merges 3 `target_orders` rows with 4 `incoming_batch` rows into 7 candidate rows. Sorting by `["order_id", "updated_at", "ingestion_seq"]` and applying `keep="last"` resolves each entity: for `order_id=10`, existing `12:00:00` (`shipped`, `seq=2`) outranks stale incoming `10:00:00` (`placed`, `seq=1`), preventing status regression; for `order_id=20`, two `11:00:00` updates tie on timestamp and `ingestion_seq=3` (`shipped`, `55.0`) deterministically beats `seq=2` (`confirmed`, `50.0`) and stored `09:00:00`; untouched `order_id=30` survives; and new `order_id=40` (`120.0`) is inserted. Re-indexing produces the 4-row `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `combined` (Union Existing & Incoming Candidates)

**`WITH combined AS (`**
- `WITH combined AS (` — opens the first CTE to bring existing target state and incoming batch events into one unified stream.

**`SELECT order_id, status, amount, updated_at, ingestion_seq FROM target_orders`**
- `SELECT ... FROM target_orders` — explicitly projects the 5 schema columns from the current target snapshot so column alignment is guaranteed.

**`UNION ALL`**
- `UNION ALL` — appends incoming rows directly without an early deduplication pass, preserving every candidate version so the window ranking chooses the true winner.

**`SELECT order_id, status, amount, updated_at, ingestion_seq FROM incoming_batch ),`**
- `SELECT ... FROM incoming_batch` — projects the matching 5 columns from the incoming batch; `),` closes `combined` and starts the next CTE.

#### 2. CTE: `ranked` (Deterministic Per-Order Window Ranking)

**`ranked AS (`**
- `ranked AS (` — declares the second CTE, assigning a unique rank to every candidate row per `order_id`.

**`SELECT *,`**
- `SELECT *,` — retains all 5 order columns from `combined` alongside the computed rank.

**`ROW_NUMBER() OVER ( PARTITION BY order_id ORDER BY updated_at DESC, ingestion_seq DESC ) AS rn`**
- `ROW_NUMBER()` — assigns distinct integers `1, 2, 3, ...` within each order partition (unlike `RANK()`/`DENSE_RANK()`, it always selects exactly one `rn = 1` row).
- `OVER (...)` — defines the window specification without collapsing rows.
- `PARTITION BY order_id` — groups all target and incoming versions of the same order into one independent window.
- `ORDER BY updated_at DESC, ingestion_seq DESC` — places the newest `updated_at` first (`DESC`), and breaks same-timestamp ties deterministically using the highest monotonic `ingestion_seq` (`DESC`); `AS rn` names the rank column.

**`FROM combined )`**
- `FROM combined` — ranks rows from the unified candidate set; `)` closes `ranked`.

#### 3. Final Winner Selection & Ordering

**`SELECT order_id, status, amount, updated_at, ingestion_seq`**
- `SELECT order_id, status, amount, updated_at, ingestion_seq` — projects only the 5 target table columns, excluding the helper rank column `rn`.

**`FROM ranked`**
- `FROM ranked` — reads the ranked candidate rows.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps strictly the single winning (latest) version for each `order_id`, filtering out stale replays and superseded updates.

**`ORDER BY order_id;`**
- `ORDER BY order_id;` — outputs the merged target snapshot sorted ascending by `order_id`; `;` ends the query.

#### Putting It Together
The grain moves from 3 `target_orders` rows + 4 `incoming_batch` rows to 7 rows in `combined`. `ranked` keeps all 7 rows while assigning `rn = 1` to the newest `(updated_at DESC, ingestion_seq DESC)` row per `order_id`: existing `12:00:00` wins for `order_id=10` (beating stale `10:00:00`), `11:00:00` with `ingestion_seq=3` (`shipped`, `55.0`) wins the timestamp tie for `order_id=20`, untouched `order_id=30` gets `rn = 1`, and new `order_id=40` gets `rn = 1`. Filtering `WHERE rn = 1` collapses the grain back to 1 row per `order_id` (4 rows) ordered by `order_id`.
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
                "full_explanation": r"""
#### 1. Preserve Target Rows Strictly Outside the Backfill Window

**`preserved = target_orders[ (target_orders["order_date"] < "2024-03-01") | (target_orders["order_date"] > "2024-03-03") ]`**
- `target_orders["order_date"] < "2024-03-01"` — boolean Series selecting historical rows strictly before the 3-day backfill window (ISO `"YYYY-MM-DD"` strings compare identically to dates).
- `|` — element-wise logical OR combining both outside-window conditions (parentheses around each inequality are required due to operator precedence).
- `target_orders["order_date"] > "2024-03-03"` — boolean Series selecting rows strictly after the backfill window.
- `target_orders[...]` — drops every existing row inside `["2024-03-01", "2024-03-03"]` (including stale `order_id=4` that no longer exists in source) and stores the untouched boundary slices in `preserved`.

#### 2. Deduplicate Backfill Events Before Applying Tombstones

**`latest_backfill = ( backfill_events.sort_values(["order_id", "event_seq"]) .drop_duplicates(subset=["order_id"], keep="last") )`**
- `backfill_events.sort_values(["order_id", "event_seq"])` — sorts CDC replay events ascending by `order_id`, then by monotonic version counter `event_seq` so each order's latest state lands last.
- `.drop_duplicates(subset=["order_id"], keep="last")` — keeps only the single highest-`event_seq` event per `order_id` in `latest_backfill`. Critically, deduplication runs **before** tombstone filtering so an earlier non-deleted version can never resurrect a subsequently deleted order!

#### 3. Drop Tombstones & Align Output Schema

**`active_backfill = latest_backfill[~latest_backfill["is_deleted"]][ ["order_id", "order_date", "amount"] ]`**
- `~latest_backfill["is_deleted"]` — negates the boolean tombstone column so rows whose latest state has `is_deleted == True` (hard-deleted `order_id=3`) are excluded while active rows (`is_deleted == False`) pass through.
- `[["order_id", "order_date", "amount"]]` — projects strictly to the three target-table columns, dropping CDC metadata columns (`event_seq`, `is_deleted`) before concatenation; assigned to `active_backfill`.

#### 4. Atomic Window Rebuild & Deterministic Ordering

**`result = ( pd.concat([preserved, active_backfill], ignore_index=True) .sort_values(["order_date", "order_id"]) .reset_index(drop=True) )`**
- `pd.concat([preserved, active_backfill], ignore_index=True)` — combines the untouched outside-window rows with the newly rebuilt active backfill rows into a single snapshot with a clean index.
- `.sort_values(["order_date", "order_id"])` — orders the rebuilt table chronologically by `order_date`, then by `order_id` ascending.
- `.reset_index(drop=True)` — resets row labels to `0..K-1` (`drop=True` omits the old index) and assigns the final DataFrame to `result`.

#### Putting It Together
From the 5 `target_orders` rows (`2024-02-28` through `2024-03-04`), `preserved` retains `order_id=1` (`2024-02-28`, `10.0`) and `order_id=5` (`2024-03-04`, `50.0`), discarding old orders `2, 3, 4` inside the backfill window. In `backfill_events`, deduplicating by `event_seq` first collapses `order_id=2` (`seq=1` at `20.0`, `seq=2` at `22.0`) to `22.0`, keeps `order_id=3`'s tombstone (`is_deleted=True`), and keeps recovered `order_id=6` (`2024-03-03`, `60.0`). Applying `~is_deleted` removes `order_id=3`, leaving `2` and `6` in `active_backfill`. Concatenating with `preserved` and sorting yields the 4-row rebuilt snapshot (`1, 2, 6, 5`).
""",
                "full_explanation_sql": r"""
#### 1. CTE: `preserved` (Rows Strictly Outside Backfill Window)

**`WITH preserved AS (`**
- `WITH preserved AS (` — opens the first CTE isolating all target partitions unaffected by the 3-day backfill.

**`SELECT order_id, order_date, amount`**
- `SELECT order_id, order_date, amount` — projects the canonical 3-column target schema.

**`FROM target_orders`**
- `FROM target_orders` — reads the existing target snapshot.

**`WHERE order_date < '2024-03-01' OR order_date > '2024-03-03' ),`**
- `WHERE order_date < '2024-03-01' OR order_date > '2024-03-03'` — retains only dates strictly outside the inclusive window `['2024-03-01', '2024-03-03']`, wiping out every old row in the backfill range (including stale `order_id=4` that disappeared from source); `),` closes `preserved`.

#### 2. CTE: `latest_backfill` (Rank CDC Events per Order)

**`latest_backfill AS (`**
- `latest_backfill AS (` — declares the second CTE, ranking all replayed CDC events per `order_id` **before** checking `is_deleted`.

**`SELECT order_id, order_date, amount, is_deleted,`**
- `SELECT order_id, order_date, amount, is_deleted,` — carries forward the target fields plus the `is_deleted` tombstone flag for post-dedup filtering.

**`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_seq DESC) AS rn`**
- `ROW_NUMBER() OVER (...)` — numbers every CDC version per order without collapsing rows yet.
- `PARTITION BY order_id` — evaluates each order's event history independently.
- `ORDER BY event_seq DESC` — places the highest monotonic `event_seq` at `rn = 1` (even when that latest event is a delete tombstone!); `AS rn` aliases the rank.

**`FROM backfill_events ),`**
- `FROM backfill_events` — reads the replayed CDC stream for the backfill window; `),` closes `latest_backfill`.

#### 3. CTE: `active_backfill` (Keep Latest Non-Deleted State)

**`active_backfill AS (`**
- `active_backfill AS (` — declares the third CTE producing the clean replacement rows for the backfill window.

**`SELECT order_id, order_date, amount`**
- `SELECT order_id, order_date, amount` — projects the exact 3 columns matching `preserved`, dropping `is_deleted` and `rn`.

**`FROM latest_backfill`**
- `FROM latest_backfill` — reads the ranked CDC versions.

**`WHERE rn = 1 AND is_deleted = FALSE )`**
- `WHERE rn = 1` — selects only the single newest version per `order_id`.
- `AND is_deleted = FALSE` — discards orders whose latest state is a delete tombstone (`order_id=3`). Applying `is_deleted = FALSE` *after* `ROW_NUMBER()` prevents an older non-deleted version from ever being promoted to `rn = 1` and resurrecting a deleted order; `)` closes `active_backfill`.

#### 4. Atomic Union & Final Ordering

**`SELECT order_id, order_date, amount FROM preserved`**
- `SELECT order_id, order_date, amount FROM preserved` — supplies the untouched rows before `2024-03-01` and after `2024-03-03`.

**`UNION ALL`**
- `UNION ALL` — stacks the preserved slice and the rebuilt backfill slice with zero dedup overhead because their date ranges are strictly disjoint.

**`SELECT order_id, order_date, amount FROM active_backfill`**
- `SELECT order_id, order_date, amount FROM active_backfill` — supplies the deduplicated, non-deleted replacement rows for `2024-03-01`..`2024-03-03`.

**`ORDER BY order_date, order_id;`**
- `ORDER BY order_date, order_id;` — sorts the combined result chronologically by date and ascending by order ID; `;` terminates the query.

#### Putting It Together
`target_orders` starts with 5 rows (`2024-02-28`..`2024-03-04`); `preserved` filters that down to 2 untouched rows (`order_id=1` on `02-28` and `order_id=5` on `03-04`), dropping old `2, 3, 4`. `latest_backfill` ranks all 4 `backfill_events` rows per `order_id` (`order_id=2` `seq=2` gets `rn=1` at `22.0`, `order_id=3` `is_deleted=TRUE` gets `rn=1`, `order_id=6` gets `rn=1`). `active_backfill` applies `rn = 1 AND is_deleted = FALSE` to produce 2 surviving backfill rows (`order_id=2` and `order_id=6`). `UNION ALL` + `ORDER BY order_date, order_id` outputs the final 4-row table (`1, 2, 6, 5`).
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
