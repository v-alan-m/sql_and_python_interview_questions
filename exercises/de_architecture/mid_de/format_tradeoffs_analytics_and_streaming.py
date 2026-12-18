def get_exercise():
    stage1_spec = """\
# Streaming vs. Analytical Storage Architecture
Upstream: Kafka CDC topic emitting 50,000 order events/sec (each event = 1 full row)
Downstream:
  1. Event Bus / Raw Archive: High-throughput append, schema validation per message
  2. Analytical Warehouse: Spark / DuckDB / Snowflake queries scanning 4 of 80 columns
"""

    stage2_spec = """\
# S3 Partition Layout Incident
s3://analytics-lake/events/
  ├── user_id=000001/hour=00/part-000.parquet  (8 KB)
  ├── user_id=000001/hour=01/part-000.parquet  (6 KB)
  ...
  └── (4,200,000 tiny Parquet files totaling only 35 GB!)

Observed Symptom:
  Simple 1-day COUNT(*) query takes 18 minutes — 95% spent on S3 LIST / footer reads.
"""

    stage3_spec = """\
# Schema Evolution Scenarios
Change A: Producer adds new optional field `loyalty_tier: string (default=null)`
Change B: Producer renames `amount` -> `total_amount` or narrows `BIGINT` -> `INT`
Change C: Reader runs v2 schema while reading historical files written with v1 schema
"""

    return {
        "levels": ['mid'],
        "tags": ['file-formats', 'format-tradeoffs', 'avro', 'parquet', 'partitioning', 'schema-evolution', 'small-files', 'architecture'],
        "title": "Format Trade-offs: Avro vs. Parquet, Partitioning & Schema Evolution",
        "subtitle": "Avro vs. Parquet vs. ORC, Small-File Problem, Compaction, Schema Evolution",
        "description": (
            "Mid-level Data Engineering storage architecture drills: choosing between Avro, Parquet, and ORC; "
            "diagnosing over-partitioning and the small-file problem; and managing backward/forward schema evolution safely."
        ),
        "difficulty_level": "mid",
        "render_mode": "mcq",
        "source_inspiration": "Mid-Level DE System Design · Kafka, Spark, S3 Data Lake Interviews",
        "data": stage1_spec,
        "allowed_modes": ["Python"],
        "hint_python": "Match row-oriented serialization (Avro) to streaming writes/full-record reads, and columnar storage (Parquet/ORC) to OLAP scans.",
        "solution_python": "result = 'Avro for streaming, Parquet for analytics'",
        "deep_dive": (
            "**Mid-Level Format Architecture Rules of Thumb:**\n"
            "- **Avro (Row-Oriented Binary):** Compact binary rows + JSON schema (often paired with Confluent Schema Registry). "
            "Ideal for Kafka streaming, CDC ingestion, and write-heavy workloads where every field of a single record is written/read together.\n"
            "- **Two-Tier NDJSON / Avro -> Typed Staging:** For drifting SaaS webhooks, land raw events as **NDJSON** (one JSON object per line—splittable & streamable, unlike a single `[{...}]` JSON array that must be parsed from byte 0), "
            "then cast into typed staging columns (`raw_payload->>'event_id'`) while retaining `raw_payload_json` so newly added fields stay replayable.\n"
            "- **Parquet / ORC (Columnar Binary):** Ideal for analytical queries (Spark, DuckDB, Trino, Snowflake, BigQuery). "
            "Requires buffering batches in memory before flushing to avoid tiny files.\n"
            "- **Small-File Problem:** Over-partitioning (e.g., by high-cardinality `user_id` or `minute`) turns object storage metadata calls (`LIST` + Parquet footer fetches) into the primary bottleneck. Target 128–512 MB files via low-cardinality date partitioning + periodic compaction."
        ),
        "big_o_explanation": (
            "**Metadata Overhead:** Listing and opening F files costs O(F) network round-trips. "
            "Compacting 4M × 8 KB files into 140 × 256 MB files reduces metadata overhead by ~28,000×."
        ),
        "mcq_questions": [
            {
                "question": "In the architecture on the left, which format pairing is the industry standard and why?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Parquet on Kafka and CSV in the analytical warehouse", "is_correct": False},
                    {"label": "B", "text": "Avro (with Schema Registry) on Kafka for fast row-by-row serialization & schema evolution, compacted into Parquet for the analytical lake", "is_correct": True},
                    {"label": "C", "text": "Gzipped CSV on Kafka and uncompressed JSON in the analytical lake", "is_correct": False},
                    {"label": "D", "text": "Parquet on Kafka because Kafka brokers perform column pruning on individual messages", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Avro with Schema Registry provides compact, low-latency row-by-row binary serialization and contract validation on Kafka, while downstream micro-batching compacts those events into columnar Parquet files for fast 4-of-80-column OLAP scans.\n"
                    "- **A — Wrong:** Parquet requires large buffered row groups unsuitable for single Kafka messages, and CSV in an analytical warehouse forces slow, untyped full-row scans across all 80 columns.\n"
                    "- **C — Wrong:** Gzipped CSV lacks per-message schema enforcement on Kafka, and uncompressed JSON bloats warehouse storage while repeating keys on every row.\n"
                    "- **D — Wrong:** Kafka brokers treat message payloads as opaque byte arrays and never perform columnar pruning inside individual messages."
                ),
            },
            {
                "question": "Why is writing 1-record or 1-second Parquet files directly from a streaming consumer an anti-pattern?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Parquet does not support timestamp columns", "is_correct": False},
                    {"label": "B", "text": "Parquet needs large row groups (tens/hundreds of MB) to achieve columnar compression and avoid creating millions of tiny files", "is_correct": True},
                    {"label": "C", "text": "Parquet files cannot be stored in S3 or GCS", "is_correct": False},
                    {"label": "D", "text": "Parquet deletes older rows when appended", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Parquet relies on large buffered row groups (tens to hundreds of MB) so dictionary/RLE encoding, compression, and min/max statistics amortize footer overhead and avoid flooding object storage with millions of tiny files.\n"
                    "- **A — Wrong:** Parquet natively supports logical timestamp types (millisecond, microsecond, and nanosecond precision).\n"
                    "- **C — Wrong:** Object stores like S3 and GCS are the primary production home for Parquet data lakes.\n"
                    "- **D — Wrong:** Parquet files are immutable; appending creates new files rather than deleting existing rows."
                ),
            },
            {
                "question": "Look at the S3 incident on the left (4.2M tiny Parquet files partitioned by `user_id` and `hour`). What is the best fix?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Add a third partition level `minute=` to narrow queries even further", "is_correct": False},
                    {"label": "B", "text": "Switch from Parquet to uncompressed JSON so footers don't need to be read", "is_correct": False},
                    {"label": "C", "text": "Partition by a low-cardinality column like `event_date` (day), sort/cluster by `user_id` inside files, and compact files to ~128–512 MB", "is_correct": True},
                    {"label": "D", "text": "Increase the Spark executor memory to 1 TB without changing the file layout", "is_correct": False},
                ],
                "explanation": (
                    "**Why C is correct:** Partitioning by coarse `event_date` collapses millions of tiny directories into few well-sized `128–512 MB` files (slashing S3 `LIST` and footer calls), while sorting/clustering by `user_id` lets Parquet min/max statistics skip irrelevant row groups.\n"
                    "- **A — Wrong:** Adding a `minute=` partition multiplies directory and file counts by up to 60x, making metadata overhead far worse.\n"
                    "- **B — Wrong:** Switching 4.2M tiny files to uncompressed JSON still incurs 4.2M S3 `LIST`/`GET` requests while sacrificing columnar compression and column pruning.\n"
                    "- **D — Wrong:** Throwing 1 TB of executor memory at an I/O- and metadata-bound S3 `LIST`/footer bottleneck leaves the 95% network wait time unresolved."
                ),
            },
            {
                "question": "Which schema change is **backward-compatible** (meaning a consumer using the NEW v2 schema can safely read OLD v1 data)?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Adding a new optional/nullable field with a default value (e.g., `loyalty_tier = null`)", "is_correct": True},
                    {"label": "B", "text": "Adding a new required field with no default value", "is_correct": False},
                    {"label": "C", "text": "Narrowing an existing `BIGINT` column to `INT`", "is_correct": False},
                    {"label": "D", "text": "Renaming `amount` to `total_amount` without an alias or column-ID mapping", "is_correct": False},
                ],
                "explanation": (
                    "**Why A is correct:** Adding a nullable field with a default value (`loyalty_tier = null`) is backward-compatible because a consumer running the new v2 schema safely fills `null` whenever it reads untouched v1 files lacking that field.\n"
                    "- **B — Wrong:** Adding a required field with no default crashes v2 readers on historical v1 records that have no value to populate.\n"
                    "- **C — Wrong:** Narrowing `BIGINT` to `INT` risks integer overflow or type-deserialization failures when reading historical 64-bit values from v1 data.\n"
                    "- **D — Wrong:** Renaming `amount` to `total_amount` without an alias or column-ID mapping breaks v2 readers expecting `total_amount` because v1 files only store `amount`."
                ),
            },
            {
                "question": "Why does Avro traditionally handle schema evolution more seamlessly than raw Parquet files on S3?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Avro stores no schema at all", "is_correct": False},
                    {"label": "B", "text": "Avro resolves writer vs. reader schemas explicitly using field names, defaults, and aliases at read time; raw Parquet files can have conflicting column types across files", "is_correct": True},
                    {"label": "C", "text": "Parquet files are read-only and cannot have new columns added in future files", "is_correct": False},
                    {"label": "D", "text": "Avro automatically casts strings to integers without errors", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Avro explicitly reconciles writer and reader schemas at read time using field names, default values, and aliases, whereas raw Parquet directories have no table-level schema registry and often fail when files disagree on column types.\n"
                    "- **A — Wrong:** Avro always pairs data with an explicit JSON schema—either embedded in the file header or referenced by ID in a Schema Registry.\n"
                    "- **C — Wrong:** Future Parquet files can include newly added columns; the pain point is reconciling mismatched types or renames across uncoordinated raw files.\n"
                    "- **D — Wrong:** Avro enforces strict schema-resolution rules (such as safe numeric widening) and rejects incompatible string-to-integer mismatches rather than silently casting them."
                ),
            },
            {
                "question": "An upstream SaaS webhook frequently adds optional nested fields. Why should you land raw events as **NDJSON** (rather than a single JSON array `[{...}, {...}]` or strict Parquet) and keep `raw_payload_json` in your staging model?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "NDJSON is line-delimited so engines can split and stream it in parallel while absorbing schema drift; casting typed columns in dbt while preserving `raw_payload_json` keeps unmapped fields replayable", "is_correct": True},
                    {"label": "B", "text": "A single JSON array `[{...}]` is splittable across Spark workers while NDJSON must be read on a single core", "is_correct": False},
                    {"label": "C", "text": "NDJSON enforces strict backward-compatible binary types without a Schema Registry", "is_correct": False},
                    {"label": "D", "text": "Querying raw JSON directly in BI dashboards is always faster than typed Parquet tables", "is_correct": False},
                ],
                "explanation": (
                    "**Why A is correct:** Line-delimited NDJSON is splittable across distributed workers and absorbs arbitrary new webhook fields without breaking ingestion, while casting typed columns in dbt and keeping `raw_payload_json` makes newly introduced fields replayable.\n"
                    "- **B — Wrong:** The reverse is true—a single JSON array `[{...}]` must be parsed sequentially from byte 0 to the closing bracket, whereas NDJSON splits cleanly on newline boundaries.\n"
                    "- **C — Wrong:** NDJSON is untyped plain text and provides neither binary types nor built-in schema-compatibility enforcement.\n"
                    "- **D — Wrong:** Querying raw JSON directly in BI dashboards requires repeated text parsing and full-record scans, making it far slower than typed columnar Parquet tables."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Avro vs. Parquet for Streaming & Analytics",
                "scenario": (
                    "Your platform ingests 50k CDC events/sec through Kafka and powers BI queries scanning 4 of 80 columns. "
                    "Answer the two format-architecture questions on the right."
                ),
                "hint": "Think about write-latency/row-serialization (Avro) vs. analytical column pruning (Parquet).",
                "data": stage1_spec,
                "evaluation_criteria": [
                    "Distinguishes row-based Avro (Kafka/CDC) from columnar Parquet (OLAP)",
                    "Explains why streaming writers must batch/compact before producing Parquet",
                ],
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Upstream Streaming Producer:** A Kafka CDC topic emits `50,000` order events per second where every message represents `1` complete database row.
- **Downstream Consumer 1 (Event Bus / Raw Archive):** Demands low-latency, high-throughput append writes with per-message schema validation.
- **Downstream Consumer 2 (Analytical Warehouse):** Runs Spark, DuckDB, and Snowflake OLAP queries scanning only `4` of `80` columns (`5%` of the table width) across large historical windows.

#### 2. Core Mechanism
- **Why Avro Fits the Streaming Bus:** Apache Avro is a **row-oriented binary** format that omits field names from every record by referencing a shared JSON schema (typically a 5-byte Schema Registry ID prefix on Kafka). Because each event is serialized independently in microseconds without buffering thousands of other rows, Avro handles `50,000` events/sec with minimal CPU, tiny payload size, and strict schema-compatibility checks at publish time.
- **Why Parquet Fits the Analytical Lake:** Parquet is a **columnar binary** format built for OLAP scans. Grouping values column by column lets Spark/DuckDB/Snowflake prune `76` unused columns and read only the `4` needed columns, while dictionary/RLE encoding and row-group min/max statistics shrink I/O further.
- **Why Direct 1-Record/1-Second Parquet Writes Fail:** Parquet must buffer tens to hundreds of megabytes of rows in memory to form efficient **row groups** (`128–512 MB`). Flushing Parquet every 1 record or 1 second destroys columnar compression ratios (each column chunk has almost no repetition), inflates per-file footer overhead relative to payload bytes, and floods S3/GCS with millions of tiny files.
- **The Standard Lambda/Lakehouse Handoff:** Produce row-oriented **Avro** onto Kafka, then use a streaming sink (Kafka Connect, Flink, Spark Structured Streaming) with time/size buffering plus periodic compaction to land large **Parquet** files in the analytical lake.

#### 3. Option-by-Option Breakdown
- **Q1 — Industry-standard format pairing for Kafka CDC + OLAP warehouse:**
  - **B (Correct):** Avro with Schema Registry handles fast row-by-row Kafka serialization and contract validation, and batched sinks compact events into columnar Parquet for analytical queries.
  - **A (Wrong):** Parquet cannot be efficiently emitted per single Kafka message, and CSV in the warehouse forces untyped full-row scans across all 80 columns.
  - **C (Wrong):** Gzipped CSV provides no per-message schema validation on Kafka, and uncompressed JSON wastes storage and CPU parsing all 80 columns during analytics.
  - **D (Wrong):** Kafka brokers move opaque byte payloads and never inspect or prune columns inside individual messages.
- **Q2 — Why flushing 1-record or 1-second Parquet files from streaming is an anti-pattern:**
  - **B (Correct):** Parquet requires large row groups (tens to hundreds of MB) to realize columnar compression and prevent millions of small files from overwhelming object-storage metadata.
  - **A (Wrong):** Parquet natively supports timestamp types at millisecond, microsecond, and nanosecond resolutions.
  - **C (Wrong):** S3 and GCS are standard storage backends for Parquet data lakes.
  - **D (Wrong):** Parquet files are immutable; writing new files never deletes older rows automatically.

#### Putting It Together
Separate your **transport format** from your **analytical storage format**: stream row-level CDC events as **Avro + Schema Registry** on Kafka for low-latency writes and contract enforcement, then buffer and compact them into `128–512 MB` **Parquet** files so BI engines scanning 4 of 80 columns achieve peak columnar speed.
""",
                "follow_up_probes": [
                    "How does ORC compare to Parquet? When would you still encounter ORC in the wild (Hive/Presto/Trino)?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Partitioning & The Small-File Problem",
                "scenario": (
                    "A 35 GB S3 dataset was partitioned by `user_id` and `hour`, exploding into 4.2 million tiny Parquet files "
                    "and making a simple `COUNT(*)` take 18 minutes. Diagnose and fix the layout on the right."
                ),
                "hint": "Remember that S3 `LIST` and Parquet footer open/close calls dominate when file count reaches millions.",
                "data": stage2_spec,
                "evaluation_criteria": [
                    "Identifies high-cardinality partitioning as the root cause of the small-file problem",
                    "Recommends coarse partitioning (`event_date`) + sorting/clustering + compaction to 128–512 MB files",
                ],
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Total Data Volume:** Only `35 GB` of Parquet data in `s3://analytics-lake/events/`.
- **Broken Partition Layout:** Partitioned by `user_id` (very high cardinality) and `hour` (`24` buckets per day), producing `4,200,000` tiny Parquet files averaging `~6–8 KB` each (`user_id=000001/hour=00/part-000.parquet`).
- **Observed Bottleneck:** A simple 1-day `COUNT(*)` query takes `18 minutes`, with `95%` of wall-clock time burned on S3 `LIST` API pagination and opening/reading millions of Parquet footers rather than scanning actual row data.

#### 2. Core Mechanism
- **Why Object Storage Metadata Dominates (`O(F)` Overhead):** Reading `F` files from S3 requires paginated `LIST` requests (`1,000` keys per page—`4,200` API calls just to enumerate `4.2M` objects) plus `HEAD`/`GET` round-trips to read each Parquet file's footer (which stores row counts and column stats). At `6–8 KB` per file, network latency and HTTP connection overhead dwarf actual data transfer by orders of magnitude.
- **Compaction Math:** Rewriting `35 GB` from `4,200,000` tiny `8 KB` files into `~140` files of `256 MB` each shrinks file count—and therefore `LIST` and footer round-trips—by roughly `28,000x`, turning an 18-minute `COUNT(*)` into a sub-second metadata read.
- **Partitioning vs. Sorting/Clustering Rule:**
  - **Directory partitioning** should use **low-cardinality** columns such as `event_date` (1 partition per day) so every partition holds a manageable number of `128–512 MB` files.
  - **High-cardinality filters** like `user_id` belong **inside** the files via sorting or clustering: once rows are ordered by `user_id`, each file and row group has a tight `[min_user_id, max_user_id]` range, letting query planners skip non-matching files via Parquet footer statistics without exploding directory counts.

#### 3. Option-by-Option Breakdown
- **Q1 — Best fix for the 4.2M tiny Parquet files incident:**
  - **C (Correct):** Switch directory partitioning to low-cardinality `event_date`, sort or cluster rows by `user_id` within files for min/max pruning, and compact files to the `128–512 MB` sweet spot.
  - **A (Wrong):** Adding a third `minute=` partition multiplies directory and file counts by up to `60x`, severely worsening the small-file problem.
  - **B (Wrong):** Replacing Parquet with uncompressed JSON across `4.2M` files still requires millions of S3 `LIST`/`GET` calls while losing compression, column pruning, and footer-based `COUNT(*)` optimization.
  - **D (Wrong):** Raising Spark executor RAM to `1 TB` does not fix an S3 API latency bottleneck; cores still sit idle waiting on millions of tiny network round-trips.

#### Putting It Together
Reserve directory partitioning for **coarse, low-cardinality predicates** (`event_date`) that yield `128–512 MB` Parquet files, use **in-file sorting/clustering** (not directories) to accelerate high-cardinality lookups like `user_id`, and run scheduled **compaction** jobs whenever streaming writers create small files.
""",
                "follow_up_probes": [
                    "How would you schedule background compaction without disrupting concurrent BI queries?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Schema Evolution Compatibility",
                "scenario": (
                    "Upstream product teams frequently add optional fields and occasionally propose renames or type changes. "
                    "Evaluate backward compatibility and Avro vs. Parquet schema evolution on the right."
                ),
                "hint": "Test each change mentally: can a reader expecting v2 read an untouched v1 file without crashing?",
                "data": stage3_spec,
                "evaluation_criteria": [
                    "Correctly defines backward compatibility (new reader reads old data)",
                    "Explains why raw Parquet directory schema drift motivates Schema Registry / Iceberg column IDs",
                ],
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Change A (Additive Optional Field):** Producer adds `loyalty_tier: string (default=null)` to new records.
- **Change B (Breaking Mutations):** Producer renames `amount` -> `total_amount` or narrows `BIGINT` (64-bit) -> `INT` (32-bit).
- **Change C (Backward-Compatibility Test):** A consumer running the **new v2 schema** reads historical files written earlier with the **old v1 schema**.
- **SaaS Webhook Drift Context:** External webhooks regularly append unexpected optional nested fields, requiring a decoupled landing format (`NDJSON`) paired with typed downstream staging models that preserve `raw_payload_json`.

#### 2. Core Mechanism
- **Backward Compatibility Definition:** Backward compatibility guarantees that **upgrading readers first (v2 reader reading old v1 data)** succeeds without rewriting history. When v2 expects `loyalty_tier` with `default=null`, the reader fills `null` for v1 rows lacking that column. By contrast, adding a required field with no default, narrowing `BIGINT` -> `INT` (risking overflow/deserialization errors), or renaming `amount` -> `total_amount` without an alias or column-ID mapping breaks v2 readers on v1 files.
- **Avro Schema Resolution vs. Raw Parquet Directories:** Avro embeds or references a **writer schema** and reconciles it explicitly against the **reader schema** at read time using field names, default values, and field aliases. Raw Parquet files on S3 have independent per-file footers with no central schema registry: if January files store `INT32` and February files store `INT64`, Spark/Presto schema merging often fails at query time unless an open table format (Apache Iceberg / Delta Lake) governs evolution via stable internal column IDs.
- **NDJSON vs. Monolithic JSON Array (`[{...}, {...}]`) for Webhook Landing:**
  - A monolithic JSON array wraps every record between opening `[` and closing `]`, forcing single-core sequential parsing from byte 0.
  - **NDJSON** (one JSON object per line) splits cleanly at newline boundaries across distributed workers and absorbs unexpected nested fields without crashing ingestion.
  - Downstream dbt/SQL staging models cast known fields into strict typed columnar tables (`raw_payload->>'event_id'`) while keeping `raw_payload_json` so newly added webhook keys remain backfillable later.

#### 3. Option-by-Option Breakdown
- **Q1 — Which schema change is backward-compatible (v2 reader reads old v1 data):**
  - **A (Correct):** Adding an optional/nullable field with a default (`loyalty_tier = null`) lets v2 readers substitute `null` for missing values in v1 files cleanly.
  - **B (Wrong):** A new required field with no default fails immediately when a v2 reader encounters v1 records missing that field.
  - **C (Wrong):** Narrowing `BIGINT` to `INT` is a lossy breaking change that fails or overflows on historical 64-bit values.
  - **D (Wrong):** Renaming `amount` to `total_amount` without an alias or column-ID mapping causes v2 readers to treat `total_amount` as missing in v1 files.
- **Q2 — Why Avro handles schema evolution more seamlessly than raw Parquet on S3:**
  - **B (Correct):** Avro explicitly resolves writer vs. reader schemas via field names, defaults, and aliases at read time, whereas uncoordinated raw Parquet directories break when column types diverge across files.
  - **A (Wrong):** Avro always stores or references an explicit JSON schema; schema-driven resolution is its defining feature.
  - **C (Wrong):** New Parquet files can freely add columns; the challenge is reconciling conflicting types or renames across raw files without a table-format layer.
  - **D (Wrong):** Avro enforces strict compatibility rules and does not silently cast arbitrary strings into integers.
- **Q3 — Why land drifting SaaS webhooks as NDJSON and retain `raw_payload_json`:**
  - **A (Correct):** NDJSON splits cleanly across parallel workers and absorbs schema drift without ingestion failures, while typed dbt staging models plus retained `raw_payload_json` give fast analytics and full replayability.
  - **B (Wrong):** The splittability relationship is inverted—monolithic JSON arrays `[{...}]` are non-splittable, whereas NDJSON splits on newlines.
  - **C (Wrong):** NDJSON is untyped plain text and provides neither binary types nor Schema Registry compatibility enforcement.
  - **D (Wrong):** Querying raw JSON in BI dashboards is far slower than scanning typed columnar Parquet tables.

#### Putting It Together
Keep schema changes **backward-compatible** by only adding nullable fields with defaults (using **expand-and-contract** for renames or narrowing), rely on **Avro + Schema Registry** (for streams) or **Iceberg/Delta column IDs** (for analytical lakes) to govern evolution, and land drifting external webhooks as splittable **NDJSON** while retaining `raw_payload_json` alongside typed staging columns.
""",
                "follow_up_probes": [
                    "What is the 'expand-and-contract' pattern for safely renaming a column in production?",
                ],
            },
        ],
    }
