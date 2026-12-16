def get_exercise():
    stage1_spec = """\
# Raw Parquet Overwrite Incident (S3 / GCS)
Job: Daily partition overwrite `s3://lake/orders/dt=2024-03-02/`
Sequence during failed re-run:
  10:00:01  Writer deletes existing 40 Parquet files in dt=2024-03-02/
  10:00:12  Writer uploads 18 of 40 new Parquet files...
  10:00:15  Spot instance terminated (OOM / preemption)!
  10:00:16  Executive BI dashboard queries dt=2024-03-02/ -> sees 45% of revenue!
"""

    stage2_spec = """\
# Table Format Write Mode Comparison (Iceberg / Delta Lake)
Workload A (CDC + GDPR): 15M updates/deletes per hour (incl. frequent GDPR user-delete requests) across 500 GB table
Workload B (BI Mart):    1 daily batch MERGE, 10,000+ concurrent dashboard SELECT queries/day

Modes:
  - Copy-on-Write (CoW): Rewrites entire affected Parquet data files on UPDATE/DELETE
  - Merge-on-Read (MoR): Writes small delete/delta files quickly; readers merge deltas on SELECT
"""

    stage3_spec = """\
# Petabyte-Scale Query Tuning
Table: `events` (1.2 PB, partitioned by `day(event_ts)`)
Common Query Pattern:
  SELECT * FROM events
  WHERE event_ts >= '2024-03-01' AND event_ts < '2024-03-02'
    AND tenant_id = 'acme_corp'
    AND trace_id = '9f84b2c1...'
Problem:
  Partition pruning narrows to 1 day (3 TB), but query still scans all 3 TB of Parquet files!
"""

    return {
        "levels": ['senior'],
        "tags": ['file-formats', 'format-tradeoffs', 'lakehouse', 'iceberg-delta', 'safe-reruns', 'acid', 'clustering', 'architecture'],
        "title": "Format Trade-offs: Lakehouse Tables (Iceberg/Delta), ACID & Layout",
        "subtitle": "Raw Parquet vs. Iceberg/Delta, Copy-on-Write vs. Merge-on-Read, Clustering & Pruning",
        "description": (
            "Senior Data Engineering storage architecture drills connecting **Format Trade-offs** and **Safe Re-runs**: "
            "why raw Parquet directories fail atomicity during re-runs, Copy-on-Write vs. Merge-on-Read trade-offs, "
            "and physical data-layout tuning (Z-ordering, clustering, bloom filters, hidden partitioning)."
        ),
        "difficulty_level": "senior",
        "render_mode": "mcq",
        "source_inspiration": "Senior/Staff DE System Design · Iceberg, Delta Lake, Petabyte Data Lakes",
        "data": stage1_spec,
        "allowed_modes": ["Python"],
        "hint_python": "Think about the difference between a *file format* (Parquet) and an *open table format* (Iceberg / Delta Lake) providing an atomic metadata commit layer.",
        "solution_python": "result = 'Iceberg/Delta atomic snapshots'",
        "deep_dive": (
            "**File Format vs. Table Format (Key Senior Distinction):**\n"
            "- **Parquet** is a *file format*: great columnar bytes inside a single file, but S3/GCS directories have no multi-file ACID transactions.\n"
            "- **Apache Iceberg / Delta Lake** are *table formats* layered on top of Parquet: every write/re-run writes brand-new immutable Parquet files and atomically flips a single metadata pointer (snapshot/transaction log). "
            "If a job crashes halfway, uncommitted files are invisible to readers; if bad data commits, **time travel** rolls back in milliseconds.\n"
            "- **CoW vs. MoR:** CoW optimizes read latency at the cost of write amplification; MoR optimizes write/CDC and GDPR row-delete latency at the cost of read-time reconciliation + mandatory background compaction.\n"
            "- **File Sizing & Codecs:** Target **128 MB–1 GB** Parquet files (~128 MB row groups); choose **Snappy** when CPU is the bottleneck or **Zstd** as the cloud object-storage default where network I/O dominates query latency."
        ),
        "big_o_explanation": (
            "**Pruning Impact:** Sorting/Z-ordering + min/max statistics turns an O(F_partition) full-partition scan "
            "into O(log F_partition) or near-O(1) file-skipping for selective point/range queries."
        ),
        "mcq_questions": [
            {
                "question": "Look at the failed re-run incident on the left. How do Apache Iceberg and Delta Lake eliminate this partial-overwrite corruption?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "They lock S3 buckets so no BI queries can run for 30 minutes", "is_correct": False},
                    {"label": "B", "text": "Writers write new immutable Parquet files in the background and commit a new metadata snapshot atomically; crashed jobs never flip the pointer, so readers keep seeing the prior consistent snapshot", "is_correct": True},
                    {"label": "C", "text": "They store all data inside a single monolithic file instead of multiple files", "is_correct": False},
                    {"label": "D", "text": "They replace Parquet with JSON so partial writes are automatically repaired", "is_correct": False},
                ],
                "explanation": (
                    "Snapshot isolation via an atomic metadata commit (Iceberg metadata JSON / Delta `_delta_log`) guarantees readers see either "
                    "the complete old snapshot or the complete new snapshot—never a half-deleted or half-written directory."
                ),
            },
            {
                "question": "If a faulty backfill accidentally commits bad calculations into an Iceberg/Delta table, what is the fastest way to recover production dashboards?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Re-ingest 5 years of raw Kafka logs from scratch", "is_correct": False},
                    {"label": "B", "text": "Use snapshot rollback / time travel to instantly repoint the table's current snapshot to the last known-good version", "is_correct": True},
                    {"label": "C", "text": "Manually delete files by timestamp from S3 while queries are running", "is_correct": False},
                    {"label": "D", "text": "Switch compression from Zstd to Snappy", "is_correct": False},
                ],
                "explanation": (
                    "Because data files are immutable until vacuumed/expired, rolling back to a previous snapshot ID is an O(1) metadata pointer flip "
                    "that restores production in seconds while you debug the backfill."
                ),
            },
            {
                "question": "For Workload A (15M CDC updates/deletes per hour across a 500 GB table) vs. Workload B (1 daily batch MERGE, 10,000+ BI reads/day), how should you choose CoW vs. MoR?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Use Copy-on-Write for Workload A and Merge-on-Read for Workload B", "is_correct": False},
                    {"label": "B", "text": "Use Merge-on-Read (with scheduled compaction) for write-heavy Workload A, and Copy-on-Write for read-heavy Workload B", "is_correct": True},
                    {"label": "C", "text": "Use Copy-on-Write for both because CoW has zero write amplification", "is_correct": False},
                    {"label": "D", "text": "Use Merge-on-Read for both and disable compaction permanently", "is_correct": False},
                ],
                "explanation": (
                    "In CoW, updating 1 row in a 256 MB Parquet file rewrites the entire 256 MB file—terrible for high-frequency CDC (Workload A) "
                    "but ideal for Workload B where reads pay zero merge overhead. MoR absorbs frequent updates cheaply via delete/delta files, "
                    "as long as background compaction merges them periodically so read latency doesn't degrade."
                ),
            },
            {
                "question": "In Stage 3's 3 TB/day partition, queries filter by `tenant_id` (medium cardinality) and `trace_id` (high-cardinality UUID). Which physical layout optimization minimizes bytes scanned?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Add `trace_id` as a directory partition column", "is_correct": False},
                    {"label": "B", "text": "Cluster/Z-order data files by `tenant_id` (so Parquet min/max stats skip non-matching files) and add Bloom filters on `trace_id` for high-cardinality point lookups", "is_correct": True},
                    {"label": "C", "text": "Convert the table from Parquet to CSV so grep can scan it", "is_correct": False},
                    {"label": "D", "text": "Split every file into 10 KB chunks so each task reads less data", "is_correct": False},
                ],
                "explanation": (
                    "Clustering/Z-ordering co-locates rows with similar `tenant_id` values into tight min/max ranges so query planners skip >95% of files. "
                    "For random high-cardinality UUIDs (`trace_id`), min/max ranges overlap across files, so **Bloom filters** cleanly tell the engine which files definitely do *not* contain that UUID."
                ),
            },
            {
                "question": "What problem does Apache Iceberg's **Hidden Partitioning** solve compared to Hive-style `dt=YYYY-MM-DD` partitioning?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "It encrypts partition names from unauthorized users", "is_correct": False},
                    {"label": "B", "text": "Users query the natural `event_ts` column directly without knowing/filtering a separate synthetic `dt` partition column—and partition granularity can evolve later without rewriting historical data", "is_correct": True},
                    {"label": "C", "text": "It eliminates the need for any metadata files", "is_correct": False},
                    {"label": "D", "text": "It prevents Parquet files from ever being compacted", "is_correct": False},
                ],
                "explanation": (
                    "In classic Hive layouts, forgetting `AND dt = '2024-03-01'` alongside `WHERE event_ts >= ...` triggers an accidental full-table scan. "
                    "Iceberg tracks partition transforms (`day(event_ts)`) in metadata automatically and even supports partition evolution (e.g., changing from daily to hourly) in-place."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Why Raw Parquet Fails Safe Re-runs (ACID Snapshots)",
                "scenario": (
                    "A spot-instance termination mid-overwrite left a raw S3 Parquet partition with 18 of 40 files, causing executive dashboards "
                    "to show 45% of actual revenue. Analyze how Iceberg/Delta Lake fix this on the right."
                ),
                "hint": "Compare directory-level delete+write on raw S3 against immutable files + atomic snapshot metadata commits.",
                "data": stage1_spec,
                "evaluation_criteria": [
                    "Explains why raw Parquet on object storage lacks multi-file atomicity",
                    "Explains snapshot isolation and O(1) rollback/time travel in Iceberg/Delta Lake",
                ],
                "follow_up_probes": [
                    "What is the Write-Audit-Publish (WAP) pattern in Iceberg (branches/tags), and how does it prevent bad data from ever becoming visible to BI users?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Copy-on-Write (CoW) vs. Merge-on-Read (MoR)",
                "scenario": (
                    "Compare Workload A (high-frequency CDC upserts/deletes) against Workload B (daily batch MERGE + heavy BI reads) "
                    "to select the right Lakehouse write mode."
                ),
                "hint": "Balance write amplification (rewriting whole Parquet files) against read amplification (merging delta/delete files on SELECT).",
                "data": stage2_spec,
                "evaluation_criteria": [
                    "Matches MoR + compaction to high-churn CDC workloads and CoW to read-heavy BI marts",
                    "Explains why uncompacted MoR tables eventually hurt query latency",
                ],
                "follow_up_probes": [
                    "What is the difference between positional deletes and equality deletes in Apache Iceberg?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Physical Layout Tuning: Clustering, Bloom Filters & Hidden Partitioning",
                "scenario": (
                    "Even after daily partition pruning, a 3 TB/day partition still gets full-scanned when filtering by `tenant_id` and `trace_id`. "
                    "Evaluate physical layout optimizations and hidden partitioning on the right."
                ),
                "hint": "Think about when min/max statistics prune effectively (clustered/sorted columns) vs. when Bloom filters are needed (random high-cardinality UUIDs).",
                "data": stage3_spec,
                "evaluation_criteria": [
                    "Knows how Z-ordering/Liquid Clustering narrows min/max row-group ranges for multi-dimensional filters",
                    "Knows why Bloom filters complement min/max stats for high-cardinality point lookups like UUIDs",
                    "Explains Iceberg hidden partitioning and partition evolution",
                ],
                "follow_up_probes": [
                    "What is the compute cost trade-off of Z-ordering / Liquid Clustering on write vs. savings on read?",
                ],
            },
        ],
    }
