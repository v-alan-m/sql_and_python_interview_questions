def get_exercise():
    stage1_spec = """\
# Dataset Profile: E-Commerce Analytics Table
- Rows: 200,000,000
- Columns: 65 (mix of IDs, timestamps, decimals, strings)
- Typical BI Query:
    SELECT region, SUM(net_amount)
    FROM orders
    WHERE order_date BETWEEN '2024-01-01' AND '2024-01-31'
    GROUP BY region;
"""

    stage2_spec = """\
# Production Ingestion Failure Example (CSV)
order_id,customer_name,zip_code,notes
1001,Alice Smith,02139,"Delivered, left at porch"
1002,Bob Jones,07030,Standard delivery
# Issues observed:
# 1. Leading zero stripped: 02139 -> 2139 (inferred as int)
# 2. Unescaped comma in notes broke naive split(',') parsers
# 3. Single 15 GB .csv.gz file cannot be split across Spark executors
"""

    stage3_spec = """\
# Compression Trade-off Comparison (100 GB Raw Analytical Table)
Codec   | Compression Ratio | Read Speed | Splittable (raw text)? | Best Fit
--------+-------------------+------------+------------------------+---------------------------
Snappy  | Moderate (~2-3x)  | Very Fast  | Inside Parquet blocks  | Hot analytical Parquet
Gzip    | High (~4-5x)      | Slower     | No (.csv.gz single CPU)| Cold archive / network xfer
Zstd    | High (~4-5x)      | Fast       | Inside Parquet blocks  | Modern default (ratio+speed)
"""

    return {
        "levels": ['entry'],
        "tags": ['file-formats', 'format-tradeoffs', 'parquet', 'csv-json', 'compression', 'architecture'],
        "title": "Format Trade-offs: CSV vs. JSON vs. Parquet",
        "subtitle": "Row vs. Columnar Storage, Schema Enforcement, Compression & Splittability",
        "description": (
            "Evaluate file format trade-offs for Entry-level Data Engineering interviews: "
            "when to choose CSV, JSON, or Parquet, how columnar storage speeds up analytics, "
            "why CSV is fragile in production, and how compression codecs affect throughput."
        ),
        "difficulty_level": "entry",
        "render_mode": "mcq",
        "source_inspiration": "DE Fundamentals · Storage Formats & Warehouse Ingestion Interviews",
        "data": stage1_spec,
        "allowed_modes": ["Python"],
        "hint_python": "Think about whether the workload reads a few columns across millions of rows (analytical/OLAP) or full records one by one.",
        "solution_python": "result = 'Parquet'",
        "deep_dive": (
            "**Core Format Mental Model:**\n"
            "- **CSV:** Human-readable, universal, zero embedded schema, row-oriented, fragile quoting/typing. Best only for external human handoffs or legacy drops.\n"
            "- **JSON / JSONL:** Self-describing nested/semi-structured records, great for APIs & raw event landing zones, but verbose (repeats keys on every row) and slow to parse analytically.\n"
            "- **Parquet:** Binary **columnar** format with embedded schema, dictionary/RLE encoding, and min/max row-group statistics enabling **column pruning** and **predicate pushdown**."
        ),
        "big_o_explanation": (
            "**I/O Complexity:** Row formats scan O(Rows × All_Cols) bytes even for a 2-column query. "
            "Columnar Parquet scans only O(Matching_RowGroups × Selected_Cols) bytes."
        ),
        "mcq_questions": [
            {
                "question": "Why does Parquet dramatically outperform CSV and JSON for the 65-column BI query shown on the left?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Parquet stores data in memory permanently instead of on disk", "is_correct": False},
                    {"label": "B", "text": "Parquet's columnar layout enables column pruning (reading only 3 of 65 columns), strong per-column compression, and row-group predicate pushdown", "is_correct": True},
                    {"label": "C", "text": "Parquet automatically indexes every string column with a B-tree", "is_correct": False},
                    {"label": "D", "text": "CSV and JSON cannot store more than 50 columns", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Parquet stores each column contiguously in binary chunks, allowing the engine to read only `region`, `net_amount`, and `order_date` (skipping 62 columns) while using per-row-group min/max metadata to skip non-January data.\n"
                    "- **A — Wrong:** Parquet is an on-disk binary file format stored on object storage or local disk, not a permanent in-memory database.\n"
                    "- **C — Wrong:** Parquet stores lightweight min/max statistics, dictionary pages, and optional Bloom filters rather than maintaining automatic B-tree indexes on every string column.\n"
                    "- **D — Wrong:** CSV and JSON have no 50-column ceiling; they are slow on wide tables because row-oriented scans must parse every byte of all 65 columns."
                ),
            },
            {
                "question": "When is JSONL (newline-delimited JSON) a BETTER choice than Parquet?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Long-term analytical storage queried daily by BI dashboards", "is_correct": False},
                    {"label": "B", "text": "Landing raw, deeply nested webhook payloads with rapidly changing/unpredictable schemas before bronze-to-silver parsing", "is_correct": True},
                    {"label": "C", "text": "Minimizing S3 storage costs on a 10 TB flat numeric fact table", "is_correct": False},
                    {"label": "D", "text": "Running `SUM(amount)` scans across 1 billion rows", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** JSONL stores one self-describing JSON object per line, letting ingestion pipelines append deeply nested, rapidly evolving webhook payloads cleanly in raw landing zones before downstream normalization into Parquet.\n"
                    "- **A — Wrong:** Long-term daily BI dashboards benefit massively from columnar Parquet/Iceberg layouts, whereas JSONL repeats key names on every row and forces full-record text parsing.\n"
                    "- **C — Wrong:** Flat numeric fact tables compress dramatically better in binary columnar Parquet (using delta/dictionary encoding) than in verbose plain-text JSONL.\n"
                    "- **D — Wrong:** Scanning `SUM(amount)` across 1 billion rows in JSONL requires reading and parsing every field of every JSON line, whereas Parquet reads only the `amount` column."
                ),
            },
            {
                "question": "Look at the production CSV failure on the left. Why is a single 15 GB `.csv.gz` file a major bottleneck in Spark/distributed engines?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Spark cannot decompress Gzip files at all", "is_correct": False},
                    {"label": "B", "text": "Gzip streams are not splittable, so a single worker core must sequentially decompress the entire 15 GB file", "is_correct": True},
                    {"label": "C", "text": "Gzip removes the header row from CSV files", "is_correct": False},
                    {"label": "D", "text": "Gzip converts all string columns into integers", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** A Gzip stream has no internal seekable block boundaries, so Spark must assign the entire 15 GB `.csv.gz` file to a single task on one CPU core, leaving the rest of the cluster idle.\n"
                    "- **A — Wrong:** Spark natively supports Gzip decompression out of the box, but it cannot parallelize reading a single monolithic `.gz` stream across multiple tasks.\n"
                    "- **C — Wrong:** Gzip is lossless byte-level compression and preserves the CSV header row and every character identically after decompression.\n"
                    "- **D — Wrong:** Gzip compresses raw byte streams without interpreting schemas or altering data types."
                ),
            },
            {
                "question": "Why did `zip_code = 02139` get corrupted to `2139` during CSV ingestion, and how does Parquet prevent this?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "CSV carries no embedded data types, so readers guess types via schema inference; Parquet embeds explicit column types (`STRING` vs `INT`) in its file footer", "is_correct": True},
                    {"label": "B", "text": "CSV only supports 4-digit integers", "is_correct": False},
                    {"label": "C", "text": "Parquet stores every column as a string", "is_correct": False},
                    {"label": "D", "text": "DuckDB and Pandas always strip leading zeros from Parquet strings too", "is_correct": False},
                ],
                "explanation": (
                    "**Why A is correct:** Untyped CSV forces readers to guess column types from sample values (so `02139` looks like an integer and loses its leading zero), whereas Parquet stores an explicit schema in its binary footer that preserves `zip_code` as a `STRING`.\n"
                    "- **B — Wrong:** CSV has no built-in integer bit-width or 4-digit limit; the leading zero disappeared solely because numeric inference parsed `02139` as `2139`.\n"
                    "- **C — Wrong:** Parquet supports rich typed physical and logical primitives (`INT32`, `INT64`, `DECIMAL`, `TIMESTAMP`, `STRING`), not strings exclusively.\n"
                    "- **D — Wrong:** DuckDB and Pandas honor Parquet's embedded `STRING` schema directly and keep `'02139'` intact with its leading zero."
                ),
            },
            {
                "question": "For a modern cloud data lake (Parquet on S3/GCS) balancing fast query decompression and low storage/network cost, which codec is typically preferred over Gzip?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Uncompressed plain text for maximum CPU savings", "is_correct": False},
                    {"label": "B", "text": "Zstd (or Snappy for ultra-low-CPU hot paths), because it delivers Gzip-like compression ratios at much higher decompression speeds", "is_correct": True},
                    {"label": "C", "text": "Base64 encoding", "is_correct": False},
                    {"label": "D", "text": "ZIP archives with a single central directory", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Zstd delivers Gzip-like compression ratios (shrinking S3 storage and network transfer) while decompressing several times faster, and Snappy remains strong when CPU decompression latency is the primary bottleneck.\n"
                    "- **A — Wrong:** Uncompressed plain text multiplies S3 storage bills and network egress volume, making cloud object-storage queries heavily I/O-bound.\n"
                    "- **C — Wrong:** Base64 is a binary-to-text encoding that expands payload size by roughly 33% rather than compressing data.\n"
                    "- **D — Wrong:** ZIP archives with a single central directory are not native block-compressed columnar encodings and break standard distributed Parquet page/row-group reading."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Row vs. Columnar Fundamentals",
                "scenario": (
                    "Your team is designing storage for a 200M-row, 65-column analytics table queried primarily by 3 columns at a time. "
                    "Answer the two format-selection questions on the right."
                ),
                "hint": "Compare how row-oriented formats (CSV/JSON) lay out bytes on disk vs. columnar Parquet.",
                "data": stage1_spec,
                "evaluation_criteria": [
                    "Explains column pruning and row-group predicate pushdown in Parquet",
                    "Knows when JSONL still wins (raw nested/semi-structured landing zones)",
                ],
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Table Scale:** `orders` contains `200,000,000` rows across `65` columns (a mix of IDs, timestamps, decimals, and strings).
- **Analytical Access Pattern:** The BI query selects `region` and aggregates `SUM(net_amount)` while filtering `order_date BETWEEN '2024-01-01' AND '2024-01-31'`.
- **Projection Ratio:** Only `3` of `65` columns (`region`, `net_amount`, `order_date`)—under `5%` of the table's schema—are touched, while `62` columns are completely irrelevant to the result.
- **Secondary Workload Contrast:** Downstream analytics demands columnar scans, whereas upstream raw ingestion often receives deeply nested, schema-drifting webhook JSON payloads.

#### 2. Core Mechanism
- **Row-Oriented Storage (CSV / JSON):** Bytes are written record by record (`row1_col1, row1_col2, ..., row1_col65`). Even when a query asks for only 3 columns, the engine must read every byte of all 65 columns from disk, tokenize delimiters or JSON keys, and discard 62 parsed values per row.
- **Columnar Layout & Column Pruning (Parquet):** Parquet partitions rows horizontally into **row groups** (commonly 128 MB) and stores each column's values contiguously inside binary **column chunks** and **pages**. The reader reads the file footer first, locates exact byte offsets for `region`, `net_amount`, and `order_date`, and issues range reads that skip the other 62 columns entirely.
- **Per-Column Encoding & Predicate Pushdown:** Grouping homogeneous values lets Parquet apply **dictionary encoding** and **run-length encoding (RLE)** on low-cardinality columns like `region`, achieving high compression. Each row group's footer stores `min` and `max` statistics per column, so row groups whose `order_date` range lies outside `'2024-01-01'` through `'2024-01-31'` are skipped without reading their data pages.
- **Why JSONL Wins in Raw Landing Zones:** Newline-delimited JSON (`JSONL`) writes one independent, self-describing JSON object per line. Unlike Parquet (which requires a fixed schema and buffered row groups before writing), JSONL accepts arbitrary nested or polymorphic fields immediately and streams line by line before bronze-to-silver ETL normalizes the data into Parquet.

#### 3. Option-by-Option Breakdown
- **Q1 — Why Parquet outperforms CSV and JSON on the 65-column BI query:**
  - **B (Correct):** Column pruning reads only `3` of `65` columns, homogeneous per-column encoding shrinks I/O, and row-group min/max statistics push the January `order_date` filter down to skip non-matching row groups.
  - **A (Wrong):** Parquet is an on-disk binary format, not an in-memory store.
  - **C (Wrong):** Parquet does not build automatic B-tree indexes on string columns; it uses lightweight metadata statistics, dictionaries, and optional Bloom filters.
  - **D (Wrong):** CSV and JSON can store hundreds or thousands of columns; their penalty comes from scanning and parsing every column in every row.
- **Q2 — When JSONL is a better choice than Parquet:**
  - **B (Correct):** Landing raw, deeply nested webhook payloads with rapidly changing schemas fits JSONL's schema-flexible, line-by-line append model prior to bronze-to-silver parsing.
  - **A (Wrong):** Daily BI dashboards over long-term analytical tables are the textbook workload where columnar Parquet dominates JSONL in speed and cost.
  - **C (Wrong):** A 10 TB flat numeric fact table compresses far smaller in binary columnar Parquet than in verbose text JSONL that repeats key names on every line.
  - **D (Wrong):** Running `SUM(amount)` over 1 billion rows requires scanning and parsing every field of every JSONL line, whereas Parquet scans only the single `amount` column.

#### Putting It Together
Match the file format to the lifecycle stage: land unpredictable, deeply nested raw events in append-friendly **JSONL** (bronze layer) so ingestion never breaks on schema drift, then transform and compact curated analytical tables into **Parquet** (silver/gold layers) so BI queries reading 3 of 65 columns exploit column pruning, dictionary compression, and row-group predicate pushdown.
""",
                "follow_up_probes": [
                    "If a query runs `SELECT * FROM orders` with no filters, does Parquet still beat CSV? Why?",
                    "What is dictionary encoding and why does it work especially well on a `region` or `country` column?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Schema Fragility & Splittability",
                "scenario": (
                    "An upstream partner dropped a single 15 GB `.csv.gz` file into S3, causing silent ZIP code corruption and a 45-minute single-core bottleneck. "
                    "Analyze both failure modes on the right."
                ),
                "hint": "Think about schema-on-read inference vs. embedded binary footers, and sequential Gzip streams vs. Parquet row groups.",
                "data": stage2_spec,
                "evaluation_criteria": [
                    "Identifies Gzip non-splittability as a distributed parallelism bottleneck",
                    "Explains how embedded schemas in Parquet prevent silent type coercion bugs",
                ],
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Sample Payload:** Four CSV columns (`order_id,customer_name,zip_code,notes`) with row `1001` containing `zip_code = 02139` and quoted notes `"Delivered, left at porch"` alongside row `1002` (`07030`).
- **Observed Production Failures:**
  - Leading-zero truncation: `02139` silently turned into integer `2139`.
  - Delimiter fragility: an embedded comma inside `notes` broke naive `split(',')` parsers that ignore RFC 4180 quoting rules.
  - Distributed bottleneck: a single `15 GB` `.csv.gz` file took 45 minutes because only one Spark executor core could read it.

#### 2. Core Mechanism
- **Why CSV Suffers Silent Type Corruption:** CSV is untyped plain text carrying zero column metadata. Ingestion tools (Spark, Pandas, DuckDB) sample rows and guess types via **schema-on-read inference**. Because `"02139"` consists solely of digits, type inference casts it to an integer and strips the leading zero, permanently corrupting East Coast postal codes, padded IDs, and phone prefixes.
- **How Parquet Prevents Schema Drift Corruption:** Every Parquet file ends with a binary **file footer** storing an explicit, strongly typed schema (`STRING`, `INT64`, `DECIMAL`, `TIMESTAMP`). Writers declare `zip_code` as `STRING` once, and every downstream engine honors that exact type without guessing or stripping leading zeros—while binary length-prefixed framing eliminates comma/quote escaping bugs completely.
- **Why `.csv.gz` Breaks Distributed Parallelism:** Distributed engines like Spark split large files into byte-range partitions (for example, 128 MB splits) so dozens of worker cores read concurrently. Gzip uses a sequential LZ77/Huffman dictionary whose decompression state at byte `N` depends on every preceding byte from `0` to `N - 1`. Because workers cannot seek to an arbitrary mid-file offset, Spark is forced to schedule **1 task on 1 core** to decompress all 15 GB sequentially.
- **How Parquet Achieves Splittable Compression:** Parquet applies compression independently inside self-contained **pages** and **row groups**, recording exact byte offsets in the footer. Multiple Spark tasks read distinct row groups from the same compressed Parquet file in parallel.

#### 3. Option-by-Option Breakdown
- **Q1 — Why a single 15 GB `.csv.gz` file bottlenecks Spark:**
  - **B (Correct):** Gzip streams are non-splittable, forcing a single executor core to decompress all 15 GB sequentially while the rest of the cluster sits idle.
  - **A (Wrong):** Spark supports reading `.gz` files natively; the failure is lack of parallelism, not inability to decompress.
  - **C (Wrong):** Gzip is lossless compression and preserves the CSV header row intact.
  - **D (Wrong):** Gzip operates strictly on raw bytes and never interprets or converts column types.
- **Q2 — Why `zip_code = 02139` became `2139` and how Parquet prevents it:**
  - **A (Correct):** CSV lacks embedded types so readers rely on error-prone schema inference, whereas Parquet embeds explicit `STRING` vs. `INT` types inside its file footer.
  - **B (Wrong):** CSV imposes no 4-digit integer cap; the corruption occurs because numeric parsing discards leading zeros.
  - **C (Wrong):** Parquet supports strong typed primitives (integers, floats, decimals, timestamps, structs, strings), not strings alone.
  - **D (Wrong):** DuckDB and Pandas read Parquet's explicit `STRING` metadata and preserve `'02139'` untouched.

#### Putting It Together
Avoid delivering large analytical drops as monolithic `.csv.gz` files. Use **Parquet** so explicit footer schemas stop silent type coercion (`02139` staying `'02139'`), binary framing prevents quoting breaks, and block-level compression lets distributed clusters scan files in parallel; when an external vendor mandates CSV, require explicit schemas (`dtype={"zip_code": str}`), strict RFC 4180 parsing, and pre-split files (~128–256 MB uncompressed chunks) before ingestion.
""",
                "follow_up_probes": [
                    "If an external vendor insists on delivering CSV, what guardrails would you enforce at ingestion?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Compression Codec Trade-offs",
                "scenario": (
                    "You are tuning Parquet compression settings for a 100 GB cloud warehouse table stored on S3. "
                    "Evaluate Snappy, Gzip, and Zstd trade-offs on the right."
                ),
                "hint": "Consider CPU decompression cost, object-storage network I/O, and storage cost together.",
                "data": stage3_spec,
                "evaluation_criteria": [
                    "Articulates the CPU vs. I/O vs. storage trade-off across Snappy, Gzip, and Zstd",
                ],
                "full_explanation": r"""
#### 1. Stage Spec & Workload Breakdown
- **Dataset Scale:** A `100 GB` raw analytical Parquet table stored on cloud object storage (S3/GCS) and queried repeatedly by distributed engines.
- **Codec Comparison Profile:**
  - **Snappy:** Moderate compression (`~2-3x`, shrinking 100 GB to ~35–50 GB), very fast decompression, splittable inside Parquet row groups/pages; suited to CPU-constrained hot paths.
  - **Gzip:** High compression (`~4-5x`, shrinking 100 GB to ~20–25 GB), significantly slower CPU decompression, non-splittable on raw `.csv.gz` text streams; suited mainly to cold archives or slow network transfers.
  - **Zstd:** High compression (`~4-5x`, matching Gzip's storage savings), fast decompression, splittable inside Parquet row groups/pages; the modern cloud lakehouse default.

#### 2. Core Mechanism
- **Total Query Latency Equation:** End-to-end scan time equals `Network/Storage I/O Time + CPU Decompression Time`. On cloud object storage (S3/GCS), network bandwidth and per-TB scan pricing (such as `$5/TB` in serverless engines) frequently dominate CPU cost.
- **Why Better Compression Can Speed Up Queries:** Compressing a 100 GB table down to 22 GB with Zstd cuts object-storage read volume by nearly 80%. Because modern CPUs decompress Zstd at hundreds of MB/sec per core, saving tens of gigabytes of S3 network transfer far outweighs the modest CPU cycles spent decompressing—reducing both query wall-clock latency and storage bills.
- **Why Zstd Displaced Both Snappy and Gzip:** Snappy was historically chosen when CPUs were slower and HDFS read from local disks, leaving extra storage and S3 transfer on the table. Gzip shrinks files well but stalls modern vectorized engines on slow single-core decompression. **Zstd** sits on the Pareto frontier: tunable compression levels (commonly level 1–3) give Gzip-grade ratios at near-Snappy decompression speeds, while Parquet's per-page compression keeps every file fully splittable across workers.

#### 3. Option-by-Option Breakdown
- **Q1 — Preferred Parquet codec over Gzip on a modern cloud data lake:**
  - **B (Correct):** Zstd (or Snappy when CPU decompression is tightly constrained) provides Gzip-comparable compression ratios while decompressing multiple times faster, minimizing both S3 transfer and compute runtime.
  - **A (Wrong):** Uncompressed plain text balloons S3 storage and network I/O, making cloud queries slower and far more expensive even though CPU decompression drops to zero.
  - **C (Wrong):** Base64 is a binary-to-ASCII encoding that *increases* data size by ~33% instead of compressing it.
  - **D (Wrong):** ZIP archives with a single central directory are general file containers, not native Parquet page codecs, and break distributed block-level scanning.

#### Putting It Together
Default to **Parquet + Zstd** for modern cloud data lakes on S3/GCS: you capture ~4–5x storage and network-egress savings without paying Gzip's heavy CPU decompression tax, and fall back to **Snappy** only for ultra-low-latency, CPU-bound hot paths or legacy engines lacking Zstd support.
""",
                "follow_up_probes": [
                    "Why can higher compression actually *speed up* queries on cloud object storage like S3?",
                ],
            },
        ],
    }
