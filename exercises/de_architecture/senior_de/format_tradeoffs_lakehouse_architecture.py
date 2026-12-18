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
                    "**Why B is correct:** Iceberg and Delta Lake write new immutable Parquet files out-of-band and atomically commit a single metadata snapshot pointer, so a crashed job never updates the pointer and BI readers keep seeing the complete prior snapshot.\n"
                    "- **A — Wrong:** Lakehouse table formats use optimistic concurrency and snapshot isolation rather than locking S3 buckets and blocking BI readers for 30 minutes.\n"
                    "- **C — Wrong:** Iceberg and Delta Lake manage hundreds or thousands of partitioned Parquet files per table, coordinating them atomically through metadata logs rather than one monolithic file.\n"
                    "- **D — Wrong:** Replacing Parquet with JSON neither provides multi-file ACID atomicity nor repairs partially written directories."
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
                    "**Why B is correct:** Because historical Parquet data files remain immutable until snapshot expiration/vacuum, rolling back to the last known-good snapshot ID is an O(1) metadata pointer flip that restores dashboards in seconds.\n"
                    "- **A — Wrong:** Re-ingesting 5 years of raw Kafka logs can take hours or days and may be impossible if Kafka retention has already expired older topics.\n"
                    "- **C — Wrong:** Manually deleting S3 files by timestamp corrupts the table's transaction log/manifest metadata and breaks active queries.\n"
                    "- **D — Wrong:** Changing compression codecs only affects physical file encoding and cannot undo committed bad calculation results."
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
                    "**Why B is correct:** Merge-on-Read (paired with scheduled compaction) absorbs 15M/hr CDC updates and GDPR deletes cheaply via small delta/delete files, while Copy-on-Write pays rewrite cost once per daily batch so 10,000+ BI reads pay zero merge overhead.\n"
                    "- **A — Wrong:** Running CoW on 15M hourly updates causes massive write amplification rewriting entire Parquet files, while MoR on a heavy BI mart penalizes every dashboard query with repeated delta merging.\n"
                    "- **C — Wrong:** CoW actually suffers the *highest* write amplification because changing a single row forces rewriting the entire containing Parquet file.\n"
                    "- **D — Wrong:** Disabling compaction permanently on MoR tables lets delete/delta files accumulate indefinitely, progressively degrading read latency."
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
                    "**Why B is correct:** Clustering or Z-ordering by `tenant_id` tightens per-file min/max ranges so the planner skips >95% of files, while Bloom filters on random high-cardinality UUIDs (`trace_id`) definitively rule out files that cannot contain the target UUID.\n"
                    "- **A — Wrong:** Partitioning directories by high-cardinality `trace_id` UUIDs would explode the table into billions of tiny 1-row files, creating a catastrophic small-file outage.\n"
                    "- **C — Wrong:** Converting a 1.2 PB Parquet table to CSV destroys columnar compression, min/max statistics, and distributed query performance.\n"
                    "- **D — Wrong:** Splitting 3 TB into 10 KB chunks creates ~300 million tiny files per day, making S3 `LIST` and footer reads completely unusable."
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
                    "**Why B is correct:** Iceberg records partition transforms like `day(event_ts)` inside metadata so queries filtering on `event_ts` prune partitions automatically without a synthetic `dt` predicate, and partition granularity can evolve in place without rewriting old files.\n"
                    "- **A — Wrong:** Hidden partitioning hides physical partition layout details from SQL users for ergonomics and evolution—it is not a security or encryption mechanism.\n"
                    "- **C — Wrong:** Hidden partitioning relies heavily on Iceberg's metadata JSON, manifest lists, and manifest files to map logical predicates to physical partition bounds.\n"
                    "- **D — Wrong:** Iceberg tables with hidden partitioning fully support file compaction (`rewrite_data_files`) within each partition."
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
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Target Path:** Daily raw S3 partition `s3://lake/orders/dt=2024-03-02/` holding `40` Parquet files.
- **Failure Timeline:**
  - `10:00:01` — Re-run job deletes all `40` existing Parquet files in `dt=2024-03-02/`.
  - `10:00:12` — Writer finishes uploading `18` of `40` replacement Parquet files.
  - `10:00:15` — Spot instance terminates (OOM or preemption) mid-write.
  - `10:00:16` — Executive BI dashboard scans `dt=2024-03-02/` and reports only `45%` (`18 / 40`) of actual daily revenue.
- **Secondary Incident Scenario:** Even when a job completes without crashing, a buggy backfill can commit wrong calculations that must be undone immediately.

#### 2. Core Mechanism
- **File Format vs. Table Format Boundary:** **Parquet** is solely a single-file binary format. Cloud object stores (S3/GCS) offer atomic single-object `PUT` operations, **not** multi-file transactions across a directory. Overwriting a raw Parquet partition requires non-atomic `DELETE` + `PUT` loops, exposing readers to missing or half-written files whenever a job runs or crashes.
- **Immutable Files + Atomic Snapshot Commits:** Open table formats (**Apache Iceberg** and **Delta Lake**) add a transactional metadata layer (`metadata.json` + manifests in Iceberg; `_delta_log` JSON commits in Delta) over immutable Parquet files:
  - Writers upload all `40` brand-new Parquet files to storage without touching the `40` files referenced by the current snapshot.
  - Only after every file succeeds does the engine perform a single atomic compare-and-swap / log-append commit flipping the table's current snapshot pointer from `S_old` to `S_new`.
  - If the spot instance dies at file `18 / 40`, no commit occurs: the `18` orphan files remain invisible to readers (and are later cleaned up by orphan-file maintenance), while dashboards continue reading the intact `S_old` snapshot.
- **O(1) Time Travel & Snapshot Rollback:** Because prior snapshot manifests and immutable data files stay intact until scheduled expiration/vacuum, recovering from a committed bad backfill requires only an atomic metadata pointer flip back to the previous known-good snapshot ID—restoring dashboards in seconds rather than hours.

#### 3. Option-by-Option Breakdown
- **Q1 — How Iceberg and Delta Lake eliminate partial-overwrite corruption:**
  - **B (Correct):** Writers stage new immutable Parquet files in the background and atomically commit a new metadata snapshot pointer; crashed jobs never flip the pointer, leaving readers on the consistent prior snapshot.
  - **A (Wrong):** Lakehouse table formats rely on snapshot isolation and optimistic concurrency, never locking S3 buckets to block BI queries for 30 minutes.
  - **C (Wrong):** Iceberg and Delta Lake still store tables across many distributed Parquet files; atomicity comes from the metadata commit layer, not a single monolithic file.
  - **D (Wrong):** Switching from Parquet to JSON adds zero multi-file ACID guarantees and cannot auto-repair a half-uploaded directory.
- **Q2 — Fastest production recovery after a faulty backfill commits bad math:**
  - **B (Correct):** Snapshot rollback / time travel repoints the table's current snapshot pointer to the last known-good version in O(1) time, restoring dashboards within seconds.
  - **A (Wrong):** Re-ingesting 5 years of raw Kafka logs is slow, expensive, and often impossible once Kafka retention windows expire.
  - **C (Wrong):** Manually deleting S3 files by timestamp breaks manifest/transaction-log integrity and causes active queries to fail with missing-file errors.
  - **D (Wrong):** Switching compression from Zstd to Snappy changes storage encoding only and leaves bad calculations committed.

#### Putting It Together
Never rely on raw S3 Parquet directory overwrites for production tables that require safe re-runs: layer **Apache Iceberg** or **Delta Lake** on top of Parquet so **snapshot isolation** hides incomplete/crashed writes automatically and **O(1) snapshot rollback** (optionally combined with Write-Audit-Publish branches) recovers from faulty backfills in seconds.
""",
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
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Workload A (CDC + GDPR Churn):** `15,000,000` row updates and deletes per hour (including frequent GDPR user-delete requests) scattered across a `500 GB` table.
- **Workload B (Read-Heavy BI Mart):** `1` scheduled daily batch `MERGE` serving `10,000+` concurrent dashboard `SELECT` queries every day.
- **Available Lakehouse Write Modes (Iceberg / Delta Lake):**
  - **Copy-on-Write (CoW):** Rewrites every affected Parquet data file in full whenever rows are updated or deleted.
  - **Merge-on-Read (MoR):** Appends lightweight delta/delete files (`positional` or `equality` deletes in Iceberg; deletion vectors in Delta) at write time and reconciles them during reads.

#### 2. Core Mechanism
- **Copy-on-Write (Write Amplification vs. Zero Read Overhead):** Because Parquet files are immutable, updating even `1` row inside a `256 MB` Parquet file under CoW requires reading, modifying, and rewriting the entire `256 MB` file. Across `15M` scattered CDC updates per hour (Workload A), CoW triggers severe write amplification—rewriting hundreds of gigabytes repeatedly and driving up compute cost and commit contention. Conversely, for Workload B (`1` daily batch `MERGE`), rewriting affected files once per day is cheap, and all `10,000+` dashboard queries read clean, pre-merged Parquet files with zero reconciliation cost.
- **Merge-on-Read (Fast Writes + Mandatory Compaction):** Under MoR, CDC updates and GDPR deletes write tiny delete/delta files rapidly without touching existing `256 MB` base files, enabling low-latency ingestion for Workload A. Readers merge base files with pending delete files on the fly to produce exact query results.
- **Why Uncompacted MoR Degrades Over Time:** Every query against an MoR table must apply accumulated delete files at read time (read amplification). Without scheduled **background compaction** to fold delete/delta files back into fresh base Parquet files, read latency climbs steadily until dashboards time out.

#### 3. Option-by-Option Breakdown
- **Q1 — Selecting CoW vs. MoR for Workload A vs. Workload B:**
  - **B (Correct):** Pair **Merge-on-Read** (with scheduled background compaction) with write-heavy Workload A to absorb `15M/hr` CDC and GDPR churn cheaply, and use **Copy-on-Write** for read-heavy Workload B so `10,000+` daily BI queries suffer zero read-time merge overhead.
  - **A (Wrong):** Reverses the trade-off—CoW on `15M/hr` updates explodes write amplification, while MoR on `10,000+` BI queries forces repeated merge work on every read.
  - **C (Wrong):** CoW does *not* have zero write amplification; rewriting entire Parquet files for small updates is the exact definition of write amplification.
  - **D (Wrong):** Permanently disabling compaction on MoR tables causes unbounded delete-file accumulation, severely slowing every subsequent `SELECT` query.

#### Putting It Together
Choose **Copy-on-Write** for batch-updated, read-heavy gold BI marts where zero read-time merge overhead matters most, and choose **Merge-on-Read + scheduled compaction** for high-churn CDC and GDPR-delete tables where fast, low-amplification writes are critical.
""",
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
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Table Scale & Partitioning:** `events` is `1.2 PB` partitioned by `day(event_ts)`, making a single day equal `~3 TB` of Parquet files.
- **Target Query Pattern:** Filters by a 1-day range (`event_ts >= '2024-03-01' AND event_ts < '2024-03-02'`), a medium-cardinality dimension (`tenant_id = 'acme_corp'`), and a high-cardinality random UUID (`trace_id = '9f84b2c1...'`).
- **Observed Bottleneck:** Daily partition pruning trims `1.2 PB` down to `3 TB`, yet because `tenant_id` and `trace_id` values are scattered across every file in the day, the engine still scans nearly all `3 TB` of Parquet data.

#### 2. Core Mechanism
- **Why Unsorted Files Defeat Min/Max Pruning:** Parquet footers and Iceberg manifest files store per-column `[min, max]` bounds for every file and row group. When events arrive in timestamp order, almost every file within `2024-03-01` contains rows from `'aaa_corp'` through `'zzz_corp'`, so `'acme_corp'` falls inside every file's `[min, max]` span and `0%` of files get pruned.
- **Clustering / Z-Ordering for Medium-Cardinality Dimensions (`tenant_id`):** Physically sorting, Z-ordering, or Liquid Clustering data files by `tenant_id` co-locates all `'acme_corp'` rows into a handful of contiguous files with tight `[min, max]` ranges, allowing the query planner to skip `>95%` of the `3 TB` partition before opening data pages.
- **Bloom Filters for High-Cardinality Random UUIDs (`trace_id`):** Random UUIDs are uniformly distributed across files, and you cannot partition by `trace_id` without creating billions of tiny files. Adding a **Parquet Bloom filter** on `trace_id` stores a compact probabilistic bitset per column chunk: it yields zero false negatives (if the Bloom filter says "absent", the engine skips the file/row group with 100% certainty) and tiny false-positive rates, dramatically accelerating needle-in-a-haystack point lookups.
- **Apache Iceberg Hidden Partitioning & Evolution:** In Hive-style directories (`dt=2024-03-01`), analysts who filter `WHERE event_ts >= '2024-03-01'` without also writing `AND dt = '2024-03-01'` trigger accidental full-table scans. Iceberg stores the partition transform (`day(event_ts)`) in metadata and automatically derives partition filters from queries on `event_ts`—and even lets engineers evolve partitioning from `day(event_ts)` to `hour(event_ts)` going forward without rewriting petabytes of historical files.

#### 3. Option-by-Option Breakdown
- **Q1 — Physical layout optimization for `tenant_id` + `trace_id` inside a 3 TB/day partition:**
  - **B (Correct):** Cluster or Z-order files by `tenant_id` so min/max statistics skip non-matching files, and enable Bloom filters on `trace_id` to prune files on random high-cardinality UUID point lookups.
  - **A (Wrong):** Adding `trace_id` as a directory partition column creates billions of tiny files and destroys S3 metadata performance.
  - **C (Wrong):** Converting Parquet to CSV for `grep` forfeits columnar compression, metadata pruning, and distributed SQL optimization across `1.2 PB`.
  - **D (Wrong):** Splitting `3 TB` into `10 KB` files yields ~300 million files per day, turning S3 `LIST` and footer reads into a catastrophic bottleneck.
- **Q2 — Problem solved by Apache Iceberg's Hidden Partitioning:**
  - **B (Correct):** Users filter directly on the natural `event_ts` column without memorizing synthetic `dt` partition columns, and teams can evolve partition granularity in place without rewriting historical data.
  - **A (Wrong):** Hidden partitioning abstracts physical partition transforms away from SQL authors; it does not encrypt partition names.
  - **C (Wrong):** Hidden partitioning depends on Iceberg metadata manifests to evaluate partition transforms rather than eliminating metadata files.
  - **D (Wrong):** Hidden partitioning works seamlessly alongside Iceberg compaction jobs (`rewrite_data_files`).

#### Putting It Together
Optimize petabyte-scale lakehouse tables in three layered tiers: use **Iceberg hidden partitioning** (`day(event_ts)`) for coarse time pruning and zero-rewrite partition evolution, apply **clustering/Z-ordering** on medium-cardinality filter keys (`tenant_id`) to sharpen min/max file skipping, and attach **Bloom filters** to high-cardinality UUID columns (`trace_id`) to eliminate unnecessary file scans on point lookups.
""",
                "follow_up_probes": [
                    "What is the compute cost trade-off of Z-ordering / Liquid Clustering on write vs. savings on read?",
                ],
            },
        ],
    }
