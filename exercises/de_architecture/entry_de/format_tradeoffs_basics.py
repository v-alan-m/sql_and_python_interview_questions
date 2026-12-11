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
                    "Because Parquet stores values for each column contiguously, the query engine reads only `region`, `net_amount`, and `order_date` "
                    "(skipping 62 columns completely) and skips entire row groups whose min/max `order_date` metadata falls outside January."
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
                    "JSONL handles arbitrary nested/polymorphic payloads and line-by-line append streaming cleanly in raw landing zones, "
                    "after which downstream ETL normalizes it into typed Parquet/Iceberg tables."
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
                    "A single `.csv.gz` stream must be read from byte 0 sequentially by one task, starving the rest of the cluster. "
                    "Parquet solves this by compressing independent row groups/pages internally so many workers read one file in parallel."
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
                    "CSV is untyped plain text, forcing fragile schema inference (where `02139` looks like an integer). "
                    "Parquet embeds an explicit schema in its binary footer so string ZIP codes stay strings everywhere."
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
                    "Snappy was the classic Parquet default for speed, and **Zstd** is now the modern gold standard—achieving Gzip-level storage savings "
                    "while decompressing several times faster, reducing both S3 egress and compute time."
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
                "follow_up_probes": [
                    "Why can higher compression actually *speed up* queries on cloud object storage like S3?",
                ],
            },
        ],
    }
