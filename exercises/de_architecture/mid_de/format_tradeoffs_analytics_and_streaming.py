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
                    "Avro excels at high-throughput row serialization and schema registry validation without buffering huge row groups. "
                    "Micro-batching or streaming sinks then compact those events into large columnar Parquet files for fast OLAP analytics."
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
                    "Columnar compression, dictionary encoding, and min/max statistics only shine across large row groups. "
                    "Flushing tiny Parquet files loses compression gains and creates severe metadata/small-file overhead."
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
                    "Never partition by high-cardinality columns like `user_id`. Partition by coarse time (`event_date`) so each partition holds "
                    "few, well-sized (128–512 MB) files, and sort/cluster by `user_id` so Parquet min/max statistics prune row groups efficiently."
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
                    "Adding a nullable field with a default lets v2 readers populate `null` when reading v1 files that lack the column. "
                    "Narrowing types, adding required fields without defaults, or raw renames break compatibility unless managed via table-format column IDs or expand-and-contract migrations."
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
                    "Avro was designed around writer-schema / reader-schema resolution (including field aliases and defaults). "
                    "With raw Parquet directories, mismatched types across files (e.g., `INT32` in Jan vs `INT64` in Feb) often crash readers unless governed by a table format like Iceberg or Delta Lake."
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
                    "A monolithic JSON array `[{...}, {...}]` must be parsed sequentially from byte 0 to the closing bracket, preventing parallel splitting. "
                    "Decoupling ingestion (splittable NDJSON or Schema-Registry Avro) from analytics (typed columnar Parquet/warehouse tables) prevents schema drift from breaking ingestion while keeping raw storage cheap and replayable."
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
                "follow_up_probes": [
                    "What is the 'expand-and-contract' pattern for safely renaming a column in production?",
                ],
            },
        ],
    }
