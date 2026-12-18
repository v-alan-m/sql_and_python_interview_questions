import pandas as pd

def get_exercise():
    base_data = pd.DataFrame({
        "event_id": ["E001", "E002", "E001", "E003", "E002"],
        "order_id": [1001, 1002, 1001, 1003, 1002],
        "customer_id": [201, 202, 201, 203, 202],
        "product_id": [301, 302, 301, 303, 302],
        "order_status": ["placed", "placed", "placed", "placed", "placed"],
        "amount": [49.99, 29.99, 49.99, 99.99, 29.99],
        "event_timestamp": [
            "2024-01-15 10:00:00", 
            "2024-01-15 10:05:00", 
            "2024-01-15 10:00:00", 
            "2024-01-15 10:10:00", 
            "2024-01-15 10:05:00"
        ]
    })

    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['safe-reruns', 'idempotency', 'deduplication', 'upsert-merge', 'joins', 'streaming-vs-batch', 'pipelines', 'sql', 'pandas'],
        "title": "E-Commerce Order Pipeline — Batch vs Stream",
        "subtitle": "Deduplication, JOINs, Dimensional Modeling, Late-Arriving Data",
        "description": "An e-commerce company processes millions of orders daily. The data engineering team must build a pipeline that deduplicates raw order events, builds fact/dimension tables for analytics, and handles late-arriving data and order status changes. \"Should this be a streaming pipeline or a batch pipeline? How would you handle duplicate events and late-arriving data?\"",
        "difficulty_level": "entry_to_senior",
        "source_inspiration": "Amazon, Stripe, Shopify · StrataScratch, Interview Query",
        "data": base_data,
        "table_name": "raw_order_events",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "In Python, use `drop_duplicates()` on the event_id column.",
        "hint_sql": "In SQL, use `DISTINCT` or `GROUP BY` with `MIN()` on columns to remove duplicated events.",
        "solution_python": """\
result = df.drop_duplicates(subset=["event_id"]).sort_values("event_id").reset_index(drop=True)
""",
        "solution_sql": """\
SELECT DISTINCT
    event_id,
    order_id,
    customer_id,
    product_id,
    order_status,
    amount,
    event_timestamp
FROM raw_order_events
ORDER BY event_id;
""",
        "deep_dive": "Handling duplicate stream events requires processing distinct unique identifiers. Later stages involve dealing with mutable statuses and upserts to avoid double-counting.",
        "big_o_explanation": "Time Complexity: O(N log N) for sort-based DISTINCT filtering. Space Complexity: O(N) since output requires keeping copies of unique valid events.",
        "mcq_questions": [
            {
                "question": "When should you use a streaming pipeline instead of a batch pipeline?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Always \u2014 streaming is strictly better than batch", "is_correct": False},
                    {"label": "B", "text": "When data needs to be processed within seconds/minutes of arrival for real-time decisions", "is_correct": True},
                    {"label": "C", "text": "When you have very large historical datasets to process", "is_correct": False},
                    {"label": "D", "text": "When you want to minimise infrastructure costs", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Streaming pipelines (such as Kafka, Flink, or Spark Structured Streaming) are justified when business decisions require sub-second to sub-minute freshness, such as fraud detection or live operational dashboards.\n"
                    "- **A — Wrong:** Streaming adds operational complexity, state management, and cost, so batch remains superior whenever hourly or daily latency is acceptable.\n"
                    "- **C — Wrong:** Large historical backfills and warehouse aggregations are typically simpler, faster, and cheaper to execute in batch pipelines.\n"
                    "- **D — Wrong:** Always-on streaming clusters generally cost more to run and maintain than scheduled batch jobs that spin down between runs."
                )
            },
            {
                "question": "What does 'idempotency' mean in data pipelines?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "A pipeline that runs exactly once and never retries", "is_correct": False},
                    {"label": "B", "text": "A pipeline that produces the same result regardless of how many times it runs on the same input", "is_correct": True},
                    {"label": "C", "text": "A pipeline that deletes old data before writing new data", "is_correct": False},
                    {"label": "D", "text": "A pipeline that runs in parallel across multiple nodes", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** An idempotent pipeline can be safely retried or backfilled any number of times on the same input and will always converge to the exact same output state without creating duplicates.\n"
                    "- **A — Wrong:** Disabling retries makes a pipeline brittle rather than idempotent; idempotency exists specifically so retries are safe.\n"
                    "- **C — Wrong:** Delete-and-write (overwrite) is one technique to achieve idempotency for a partition, not the definition itself, and upserts/merges achieve it without blind deletion.\n"
                    "- **D — Wrong:** Parallel execution across nodes describes distributed scalability, not determinism across repeated runs."
                )
            },
            {
                "question": "What is the difference between event-time and processing-time?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Event-time is when the system processes the data; processing-time is when the event occurred", "is_correct": False},
                    {"label": "B", "text": "Event-time is when the event occurred; processing-time is when the system processes the data", "is_correct": True},
                    {"label": "C", "text": "They are the same thing in batch pipelines", "is_correct": False},
                    {"label": "D", "text": "Event-time only matters in batch systems", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Event-time records when the real-world action actually happened at the source, whereas processing-time records when the pipeline node observes and processes the message, which can lag behind due to network delays or retries.\n"
                    "- **A — Wrong:** This reverses the two definitions; processing-time is the pipeline clock, not when the source event occurred.\n"
                    "- **C — Wrong:** Even in batch pipelines, an event generated on Monday may land in Tuesday's load, making event-time and processing-time distinct.\n"
                    "- **D — Wrong:** Event-time is especially critical in streaming systems, where out-of-order arrivals require event-time windows and watermarks for deterministic aggregations."
                )
            },
            {
                "question": "What is the difference between exactly-once, at-least-once, and at-most-once delivery?",
                "stage_number": 4,
                "options": [
                    {"label": "A", "text": "They describe how many consumers can read a message", "is_correct": False},
                    {"label": "B", "text": "They describe delivery guarantees for how many times a message is processed", "is_correct": True},
                    {"label": "C", "text": "They describe the number of partitions in a Kafka topic", "is_correct": False},
                    {"label": "D", "text": "They only apply to batch pipelines", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** These three terms define delivery semantics — whether a message may be dropped (at-most-once), retried and potentially duplicated (at-least-once), or reflected cleanly a single time end-to-end (exactly-once).\n"
                    "- **A — Wrong:** Consumer concurrency is governed by consumer groups and subscription models, not delivery guarantee semantics.\n"
                    "- **C — Wrong:** Topic partition count controls parallelism and ordering keys, independent of delivery semantics.\n"
                    "- **D — Wrong:** Delivery guarantees originate in distributed messaging and streaming systems (like Kafka and Flink) as well as ingestion pipelines."
                )
            }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Deduplicate Order Events",
                "scenario": "Our upstream order service sometimes emits the same event twice due to retry logic. Before we can do any analysis, we need to remove exact-duplicate events. Deduplicate the raw_order_events data by event_id, keeping only one copy of each event.",
                "hint": "In Python, use drop_duplicates() on the event_id column. In SQL, use DISTINCT or a GROUP BY on event_id.",
                "data": base_data,
                "evaluation_criteria": [
                    "Correctly identifies event_id as the deduplication key",
                    "Understands that exact duplicates share all column values",
                    "Chooses an efficient deduplication method"
                ],
                "solution_code": """\
result = df.drop_duplicates(subset=["event_id"]).sort_values("event_id").reset_index(drop=True)
""",
                "solution_sql": """\
SELECT DISTINCT
    event_id,
    order_id,
    customer_id,
    product_id,
    order_status,
    amount,
    event_timestamp
FROM raw_order_events
ORDER BY event_id;
""",
                "full_explanation": r"""
#### 1. Deduplication, Sorting & Index Normalization

**`result = df.drop_duplicates(subset=["event_id"]).sort_values("event_id").reset_index(drop=True)`**
- `result =` — binds the cleaned, deduplicated DataFrame expected by the grading harness.
- `df` — input DataFrame containing raw order events emitted by the upstream service (including retry duplicates).
- `.drop_duplicates(subset=["event_id"])` — scans `df` using a hash table keyed on `"event_id"` and keeps only the first occurrence of each distinct event ID (`keep="first"` by default), discarding subsequent duplicate copies while leaving the original `df` unmutated.
- `.sort_values("event_id")` — sorts the surviving unique rows in ascending lexicographical order by `"event_id"` (`"E001"`, `"E002"`, `"E003"`) for deterministic output.
- `.reset_index(drop=True)` — replaces the sparse post-drop row labels (`0, 1, 3`) with a clean contiguous `0..N-1` integer index (`drop=True` prevents the old index from being inserted as an extra column).

#### Putting It Together
The 5 raw rows in `base_data` contain `E001`, `E002`, `E001`, `E003`, and `E002`. `.drop_duplicates(subset=["event_id"])` retains the first copies of `E001` (index `0`), `E002` (index `1`), and `E003` (index `3`) while dropping the retried duplicates at indices `2` and `4`. Chaining `.sort_values("event_id").reset_index(drop=True)` produces the 3-row deduplicated DataFrame (`E001`, `E002`, `E003`) with a clean `0, 1, 2` index assigned to `result`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM raw_order_events`**
- `FROM` — specifies the input table scanned first in logical SQL execution order.
- `raw_order_events` — raw event table containing upstream order emissions, including exact duplicate retry rows.

#### 2. Deduplicated Column Projection (`SELECT DISTINCT`)

**`SELECT DISTINCT`**
- `SELECT DISTINCT` — eliminates duplicate tuples across the entire projected column list, retaining exactly one copy of each unique row; this works cleanly because exact retries share identical values across all 7 columns.

**`event_id,`**
- `event_id` — unique upstream event identifier (`E001`, `E002`, `E003`).

**`order_id,`**
- `order_id` — identifier of the e-commerce order associated with the event.

**`customer_id,`**
- `customer_id` — foreign key identifying the purchasing customer.

**`product_id,`**
- `product_id` — foreign key identifying the ordered product.

**`order_status,`**
- `order_status` — order lifecycle state recorded in the event (`'placed'`).

**`amount,`**
- `amount` — monetary value of the order event.

**`event_timestamp`**
- `event_timestamp` — timestamp string recording when the event occurred.

#### 3. Final Ordering (`ORDER BY`)

**`ORDER BY event_id;`**
- `ORDER BY event_id` — orders the deduplicated rows ascending by `event_id` for deterministic output; `;` terminates the statement.

#### Putting It Together
The table grain tightens from raw emitted events (5 rows with duplicates) to 1 row per unique `event_id` (3 rows). `SELECT DISTINCT` collapses the two identical `E001` rows and two identical `E002` rows down to one row each alongside `E003`, and `ORDER BY event_id` outputs `E001`, `E002`, and `E003` in deterministic ascending order.
""",
                "expected_output": pd.DataFrame({
                    "event_id": ["E001", "E002", "E003"],
                    "order_id": [1001, 1002, 1003],
                    "customer_id": [201, 202, 203],
                    "product_id": [301, 302, 303],
                    "order_status": ["placed", "placed", "placed"],
                    "amount": [49.99, 29.99, 99.99],
                    "event_timestamp": ["2024-01-15 10:00:00", "2024-01-15 10:05:00", "2024-01-15 10:10:00"]
                }),
                "big_o_explanation": "**Time:** O(N) for hash-based deduplication in Python; O(N log N) if SQL uses sort-based DISTINCT\n**Space:** O(N) to store the hash set of seen event IDs",
                "follow_up_probes": [
                    "What if duplicates had slightly different timestamps (e.g., due to clock skew)? Would this approach still work?",
                    "How would you handle deduplication at scale \u2014 millions of events per hour?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Latest Status Per Order",
                "scenario": "Each order goes through multiple status transitions: placed -> confirmed -> shipped -> delivered (or cancelled). The source table has one row per status change event. We need to find the current (most recent) status for each order.",
                "hint": "In Python, sort by timestamp and drop duplicates on order_id keeping the last. In SQL, use ROW_NUMBER() partitioned by order_id, ordered by event_timestamp DESC.",
                "data": pd.DataFrame({
                    "event_id": ["E001", "E004", "E007", "E002", "E005", "E003", "E006"],
                    "order_id": [1001, 1001, 1001, 1002, 1002, 1003, 1003],
                    "customer_id": [201, 201, 201, 202, 202, 203, 203],
                    "product_id": [301, 301, 301, 302, 302, 303, 303],
                    "order_status": ["placed", "confirmed", "shipped", "placed", "confirmed", "placed", "cancelled"],
                    "amount": [49.99, 49.99, 49.99, 29.99, 29.99, 99.99, 99.99],
                    "event_timestamp": [
                        "2024-01-15 10:00:00",
                        "2024-01-15 12:00:00",
                        "2024-01-16 09:00:00",
                        "2024-01-15 10:05:00",
                        "2024-01-15 14:00:00",
                        "2024-01-15 10:10:00",
                        "2024-01-15 16:00:00"
                    ]
                }),
                "evaluation_criteria": [
                    "Recognizes the need to sort by timestamp before deduplicating",
                    "Correctly uses keep='last' (Python) or DESC ordering (SQL) to retain the most recent event",
                    "Partitions correctly by order_id"
                ],
                "solution_code": """\
df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])
result = df.sort_values("event_timestamp").drop_duplicates(subset=["order_id"], keep="last")
result = result.sort_values("order_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH RankedEvents AS (
    SELECT
        event_id,
        order_id,
        customer_id,
        product_id,
        order_status,
        amount,
        event_timestamp,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_timestamp DESC) AS rn
    FROM raw_order_events
)
SELECT event_id, order_id, customer_id, product_id, order_status, amount, event_timestamp
FROM RankedEvents
WHERE rn = 1
ORDER BY order_id;
""",
                "full_explanation": r"""
#### 1. Timestamp Parsing

**`df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])`**
- `df["event_timestamp"] =` — replaces the raw string column with true datetime values on `df`.
- `pd.to_datetime(df["event_timestamp"])` — parses timestamps like `"2024-01-16 09:00:00"` into `datetime64[ns]`, guaranteeing accurate chronological comparisons (immune to format quirks) and matching the expected output dtype.

#### 2. Chronological Sorting & Latest-State Deduplication

**`result = df.sort_values("event_timestamp").drop_duplicates(subset=["order_id"], keep="last")`**
- `df.sort_values("event_timestamp")` — sorts all status transition events from oldest to newest so that each order's most recent transition sits at the bottom of its sequence.
- `.drop_duplicates(subset=["order_id"], keep="last")` — collapses multiple status rows sharing the same `order_id` down to a single row; `keep="last"` specifically preserves the latest timestamped event rather than the earliest (`keep="first"`).
- `result =` — binds the 1-row-per-order snapshot DataFrame.

#### 3. Deterministic Ordering & Index Reset

**`result = result.sort_values("order_id").reset_index(drop=True)`**
- `.sort_values("order_id")` — arranges the deduplicated orders ascending by `order_id` (`1001`, `1002`, `1003`) instead of leaving them ordered by latest timestamp.
- `.reset_index(drop=True)` — assigns a clean `0..N-1` integer index and drops the preserved pre-sort row numbers.

#### Putting It Together
The 7 status-change rows span 3 orders. After parsing `event_timestamp` and sorting chronologically, `order_id=1001` progresses through `E001` (`placed`, `10:00`), `E004` (`confirmed`, `12:00`), and `E007` (`shipped`, `2024-01-16 09:00`), so `keep="last"` retains `E007`. Likewise, `order_id=1002` keeps `E005` (`confirmed`, `14:00`) over `E002`, and `order_id=1003` keeps `E006` (`cancelled`, `16:00`) over `E003`. Sorting by `order_id` yields the 3-row current-status table in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RankedEvents` (Per-Order Recency Ranking)

**`WITH RankedEvents AS (`**
- `WITH RankedEvents AS (` — defines a CTE because SQL evaluates `WHERE` before window functions, so `ROW_NUMBER()` must be computed in a CTE or subquery before filtering on `rn = 1`.

**`SELECT event_id, order_id, customer_id, product_id, order_status, amount, event_timestamp,`**
- `SELECT ...` — projects all 7 original event columns without collapsing rows.

**`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_timestamp DESC) AS rn`**
- `ROW_NUMBER()` — assigns a unique sequential rank (`1, 2, 3, ...`) within each partition, guaranteeing strictly one winning row per order (unlike `RANK()`, which could return multiple rows on a timestamp tie).
- `OVER (...)` — defines the window frame over which `ROW_NUMBER()` operates.
- `PARTITION BY order_id` — restarts the numbering independently for each distinct order.
- `ORDER BY event_timestamp DESC` — places the most recent status transition first so it receives `rn = 1`.
- `AS rn` — names the helper rank column.

**`FROM raw_order_events )`**
- `FROM raw_order_events` — reads all 7 status transition rows; `)` closes `RankedEvents`.

#### 2. Outer Filter, Projection & Ordering

**`SELECT event_id, order_id, customer_id, product_id, order_status, amount, event_timestamp`**
- `SELECT ...` — outputs only the 7 domain columns, dropping the internal `rn` ranking column.

**`FROM RankedEvents`**
- `FROM RankedEvents` — reads the ranked rows produced by the CTE.

**`WHERE rn = 1`**
- `WHERE rn = 1` — filters out all historical transitions (`rn > 1`), keeping only each order's latest status row.

**`ORDER BY order_id;`**
- `ORDER BY order_id;` — sorts the final order-level snapshot ascending by `order_id`.

#### Putting It Together
The grain shifts from 1 row per status event (7 rows in `raw_order_events`) to 1 row per order (3 rows in the output). Inside `RankedEvents`, `order_id=1001` gets `rn=1` on `E007` (`shipped`, `2024-01-16 09:00:00`), `order_id=1002` gets `rn=1` on `E005` (`confirmed`, `2024-01-15 14:00:00`), and `order_id=1003` gets `rn=1` on `E006` (`cancelled`, `2024-01-15 16:00:00`). Filtering `WHERE rn = 1` drops the 4 older transitions, and `ORDER BY order_id` returns the 3 current order states.
""",
                "expected_output": pd.DataFrame({
                    "event_id": ["E007", "E005", "E006"],
                    "order_id": [1001, 1002, 1003],
                    "customer_id": [201, 202, 203],
                    "product_id": [301, 302, 303],
                    "order_status": ["shipped", "confirmed", "cancelled"],
                    "amount": [49.99, 29.99, 99.99],
                    "event_timestamp": pd.to_datetime([
                        "2024-01-16 09:00:00", "2024-01-15 14:00:00", "2024-01-15 16:00:00"
                    ])
                }),
                "big_o_explanation": "**Time:** O(N log N) \u2014 sorting by timestamp dominates\n**Space:** O(N) to hold the sorted intermediate result and partition state",
                "follow_up_probes": [
                    "Why is ROW_NUMBER() preferred over RANK() here?",
                    "What if two status events for the same order have the exact same timestamp?",
                    "How does this pattern relate to Slowly Changing Dimensions (SCD Type 1)?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Build Fact Table",
                "scenario": "Now that we have the latest status per order, we need to join the orders with product and customer dimension tables to build a fact_orders table. Calculate the total revenue per customer.",
                "hint": "In Python, use pd.merge() to join the tables, then groupby() to aggregate. In SQL, use JOIN and GROUP BY.",
                "data": pd.DataFrame({
                    "order_id": [1001, 1002, 1003, 1004, 1005],
                    "customer_id": [201, 202, 201, 203, 202],
                    "product_id": [301, 302, 303, 301, 304],
                    "order_status": ["delivered", "delivered", "delivered", "cancelled", "delivered"],
                    "amount": [49.99, 29.99, 99.99, 49.99, 19.99],
                    "event_timestamp": [
                        "2024-01-16 15:00:00",
                        "2024-01-17 12:00:00",
                        "2024-01-17 14:00:00",
                        "2024-01-18 09:00:00",
                        "2024-01-18 11:00:00"
                    ]
                }),
                "evaluation_criteria": [
                    "Correctly filters out non-delivered orders before aggregation",
                    "Performs JOINs on the correct foreign keys",
                    "Aggregates revenue at the right grain (per customer)",
                    "Understands why cancelled orders should be excluded from revenue calculations"
                ],
                "solution_code": """\
# Setup mock dimension tables
customers_df = pd.DataFrame({
    "customer_id": [201, 202, 203],
    "customer_name": ["Alice", "Bob", "Charlie"],
    "customer_city": ["New York", "San Francisco", "Chicago"],
    "customer_tier": ["gold", "silver", "bronze"]
})
products_df = pd.DataFrame({
    "product_id": [301, 302, 303, 304],
    "product_name": ["Wireless Mouse", "Python Book", "Standing Desk", "USB Cable"],
    "category": ["Electronics", "Books", "Furniture", "Electronics"]
})

# Filter to only delivered orders
delivered = df[df["order_status"] == "delivered"].copy()

# Join with dimensions
fact = delivered.merge(customers_df, on="customer_id").merge(products_df, on="product_id")

# Compute total revenue per customer
result = fact.groupby(
    ["customer_id", "customer_name", "customer_city", "customer_tier"],
    as_index=False
)["amount"].sum()
result = result.rename(columns={"amount": "total_revenue"})
result = result.sort_values("customer_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH dim_customer AS (
    SELECT 201 AS customer_id, 'Alice' AS customer_name, 'New York' AS customer_city, 'gold' AS customer_tier UNION ALL
    SELECT 202, 'Bob', 'San Francisco', 'silver' UNION ALL
    SELECT 203, 'Charlie', 'Chicago', 'bronze'
),
dim_product AS (
    SELECT 301 AS product_id, 'Wireless Mouse' AS product_name, 'Electronics' AS category UNION ALL
    SELECT 302, 'Python Book', 'Books' UNION ALL
    SELECT 303, 'Standing Desk', 'Furniture' UNION ALL
    SELECT 304, 'USB Cable', 'Electronics'
)
SELECT
    c.customer_id,
    c.customer_name,
    c.customer_city,
    c.customer_tier,
    SUM(o.amount) AS total_revenue
FROM raw_order_events o
JOIN dim_customer c ON o.customer_id = c.customer_id
JOIN dim_product p ON o.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_id, c.customer_name, c.customer_city, c.customer_tier
ORDER BY c.customer_id;
""",
                "full_explanation": r"""
#### 1. Dimension Table Construction

**`customers_df = pd.DataFrame({"customer_id": [201, 202, 203], "customer_name": ["Alice", "Bob", "Charlie"], "customer_city": ["New York", "San Francisco", "Chicago"], "customer_tier": ["gold", "silver", "bronze"]})`**
- `customers_df = pd.DataFrame({...})` — constructs the customer dimension table in memory with primary key `"customer_id"` and descriptive attributes (`customer_name`, `customer_city`, `customer_tier`).

**`products_df = pd.DataFrame({"product_id": [301, 302, 303, 304], "product_name": ["Wireless Mouse", "Python Book", "Standing Desk", "USB Cable"], "category": ["Electronics", "Books", "Furniture", "Electronics"]})`**
- `products_df = pd.DataFrame({...})` — constructs the product dimension table keyed on `"product_id"` with product names and categories for star-schema enrichment.

#### 2. Revenue-Eligible Filtering & Star-Schema Joins

**`delivered = df[df["order_status"] == "delivered"].copy()`**
- `df["order_status"] == "delivered"` — builds a boolean mask keeping only completed orders so cancelled orders never inflate recognized revenue.
- `df[...].copy()` — filters early (reducing rows before joins) and copies the slice cleanly.

**`fact = delivered.merge(customers_df, on="customer_id").merge(products_df, on="product_id")`**
- `.merge(customers_df, on="customer_id")` — performs an inner join (`how="inner"` by default) attaching customer name, city, and tier to each delivered order.
- `.merge(products_df, on="product_id")` — chains a second inner join attaching product metadata on `"product_id"`, yielding the denormalized `fact` DataFrame at 1-row-per-delivered-order grain.

#### 3. Customer-Level Revenue Aggregation & Formatting

**`result = fact.groupby(["customer_id", "customer_name", "customer_city", "customer_tier"], as_index=False)["amount"].sum()`**
- `.groupby(["customer_id", "customer_name", "customer_city", "customer_tier"], as_index=False)` — groups delivered orders to 1 row per customer while retaining all descriptive customer attributes; `as_index=False` keeps the 4 grouping keys as regular columns instead of a `MultiIndex`.
- `["amount"].sum()` — sums order amounts within each customer group to compute total delivered revenue.

**`result = result.rename(columns={"amount": "total_revenue"})`**
- `.rename(columns={"amount": "total_revenue"})` — renames the aggregated `"amount"` column to the semantically accurate `"total_revenue"`.

**`result = result.sort_values("customer_id").reset_index(drop=True)`**
- `.sort_values("customer_id")` — sorts customer summaries ascending by `customer_id`.
- `.reset_index(drop=True)` — ensures a clean `0..N-1` index on `result`.

#### Putting It Together
The 5 input orders enter `delivered`, which immediately excludes `order_id=1004` (`customer_id=203`, Charlie, `order_status="cancelled"`, `49.99`). The 4 remaining delivered orders inner-join with `customers_df` and `products_df` to form `fact`. Grouping by customer sums Alice's (`201`) two orders (`49.99 + 99.99 = 149.98`) and Bob's (`202`) two orders (`29.99 + 19.99 = 49.98`), while Charlie does not appear because he had zero delivered orders. Renaming `"amount"` to `"total_revenue"` and sorting by `customer_id` produces the 2-row output in `result`.
""",
                "full_explanation_sql": r"""
#### 1. Inline Dimension CTEs (`dim_customer` & `dim_product`)

**`WITH dim_customer AS ( SELECT 201 AS customer_id, 'Alice' AS customer_name, 'New York' AS customer_city, 'gold' AS customer_tier UNION ALL SELECT 202, 'Bob', 'San Francisco', 'silver' UNION ALL SELECT 203, 'Charlie', 'Chicago', 'bronze' ),`**
- `WITH dim_customer AS (...)` — materializes a 3-row customer dimension table inside the query.
- `SELECT 201 AS customer_id, ...` — defines column names in the first `SELECT` branch; subsequent branches inherit those column names by position.
- `UNION ALL` — appends the literal rows without performing an unnecessary deduplicating sort (faster and cleaner than `UNION` when rows are known distinct).

**`dim_product AS ( SELECT 301 AS product_id, 'Wireless Mouse' AS product_name, 'Electronics' AS category UNION ALL SELECT 302, 'Python Book', 'Books' UNION ALL SELECT 303, 'Standing Desk', 'Furniture' UNION ALL SELECT 304, 'USB Cable', 'Electronics' )`**
- `dim_product AS (...)` — materializes a 4-row product dimension table keyed on `product_id` using `UNION ALL` across the four product rows.

#### 2. Fact-to-Dimension Joins & Filtering (`FROM` / `JOIN` / `WHERE`)

**`FROM raw_order_events o`**
- `FROM raw_order_events o` — reads the order events fact source and assigns the short alias `o` for unambiguous column qualification.

**`JOIN dim_customer c ON o.customer_id = c.customer_id`**
- `JOIN dim_customer c` — inner-joins the customer dimension aliased as `c` so every matched order gains customer attributes.
- `ON o.customer_id = c.customer_id` — joins on the customer foreign-key/primary-key pair.

**`JOIN dim_product p ON o.product_id = p.product_id`**
- `JOIN dim_product p` — inner-joins the product dimension aliased as `p`, validating product referential integrity as part of the star-schema fact assembly.
- `ON o.product_id = p.product_id` — joins on the product key.

**`WHERE o.order_status = 'delivered'`**
- `WHERE o.order_status = 'delivered'` — filters out cancelled or incomplete orders **before** grouping and summing so only recognized revenue is aggregated.

#### 3. Grouping, Revenue Aggregation & Ordering (`GROUP BY` / `SELECT` / `ORDER BY`)

**`GROUP BY c.customer_id, c.customer_name, c.customer_city, c.customer_tier`**
- `GROUP BY ...` — collapses delivered order rows to 1 row per customer; all four non-aggregated customer columns referenced in `SELECT` are listed to satisfy standard SQL `GROUP BY` rules.

**`SELECT c.customer_id, c.customer_name, c.customer_city, c.customer_tier, SUM(o.amount) AS total_revenue`**
- `c.customer_id, c.customer_name, c.customer_city, c.customer_tier` — projects the customer grain identifiers and descriptive attributes.
- `SUM(o.amount) AS total_revenue` — aggregates delivered order amounts per customer and aliases the total as `total_revenue`.

**`ORDER BY c.customer_id;`**
- `ORDER BY c.customer_id;` — orders the customer revenue table ascending by `customer_id`.

#### Putting It Together
The table grain transforms from 5 raw order rows in `raw_order_events` -> 4 delivered order rows after `WHERE o.order_status = 'delivered'` (dropping `order_id=1004`, Charlie's cancelled order) -> 4 enriched fact rows after joining 1:1 with `dim_customer` and `dim_product` -> 2 customer-grain summary rows after `GROUP BY`: customer `201` (`Alice`, `New York`, `gold`, `149.98`) and customer `202` (`Bob`, `San Francisco`, `silver`, `49.98`), sorted by `c.customer_id`.
""",
                "expected_output": pd.DataFrame({
                    "customer_id": [201, 202],
                    "customer_name": ["Alice", "Bob"],
                    "customer_city": ["New York", "San Francisco"],
                    "customer_tier": ["gold", "silver"],
                    "total_revenue": [149.98, 49.98]
                }),
                "big_o_explanation": "**Time:** O(N × M) for nested-loop JOINs, O(N + M) for hash JOINs in optimized engines, plus O(K) for aggregation (K = output groups)\n**Space:** O(N + M) for hash tables built during joins",
                "follow_up_probes": [
                    "Why filter by order_status = 'delivered' rather than including all orders?",
                    "What is the grain of this fact table?",
                    "How would you handle a customer with zero delivered orders?"
                ]
            },
            {
                "stage_number": 4,
                "title": "Handle Late-Arriving Data",
                "scenario": "In production, events don't always arrive in order. A \"delivered\" event might arrive before the \"shipped\" event due to network delays. Implement an upsert strategy: given an existing current_orders snapshot and a batch of new incoming_events, update each order's status ONLY if the incoming event is more recent (by event_timestamp) than what's already stored. This ensures idempotent, out-of-order-safe updates.",
                "hint": "In Python, concatenate the existing and incoming data, then keep the row with the latest timestamp per order_id. In SQL, use MERGE or an analytical function representing the final combined view.",
                "data": pd.DataFrame({
                    "order_id": [1001, 1002, 1003],
                    "customer_id": [201, 202, 203],
                    "order_status": ["confirmed", "placed", "placed"],
                    "amount": [49.99, 29.99, 99.99],
                    "event_timestamp": [
                        "2024-01-15 12:00:00",
                        "2024-01-15 10:05:00",
                        "2024-01-15 10:10:00"
                    ]
                }),
                "evaluation_criteria": [
                    "Implements timestamp-aware upsert \u2014 rejects stale incoming events",
                    "Handles new orders (INSERT path) correctly",
                    "Result is idempotent \u2014 re-running with the same incoming events produces the same output",
                    "Understands why this matters for late-arriving/out-of-order data in production"
                ],
                "solution_code": """\
# Mocking incoming_events dataframe
incoming_events = pd.DataFrame({
    "order_id": [1001, 1002, 1003, 1004],
    "customer_id": [201, 202, 203, 204],
    "order_status": ["shipped", "confirmed", "placed", "placed"],
    "amount": [49.99, 29.99, 99.99, 19.99],
    "event_timestamp": [
        "2024-01-16 09:00:00",
        "2024-01-15 14:00:00",
        "2024-01-15 08:00:00",
        "2024-01-16 10:00:00"
    ]
})

current_df = df.copy()
current_df["event_timestamp"] = pd.to_datetime(current_df["event_timestamp"])
incoming_df = incoming_events.copy()
incoming_df["event_timestamp"] = pd.to_datetime(incoming_df["event_timestamp"])

# Concatenate current state with incoming events
combined = pd.concat([current_df, incoming_df], ignore_index=True)

# Keep the row with the latest timestamp per order (upsert logic)
combined = combined.sort_values("event_timestamp")
result = combined.drop_duplicates(subset=["order_id"], keep="last")
result = result.sort_values("order_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH incoming_events AS (
    SELECT 1001 AS order_id, 201 AS customer_id, 'shipped' AS order_status, 49.99 AS amount, '2024-01-16 09:00:00' AS event_timestamp UNION ALL
    SELECT 1002, 202, 'confirmed', 29.99, '2024-01-15 14:00:00' UNION ALL
    SELECT 1003, 203, 'placed', 99.99, '2024-01-15 08:00:00' UNION ALL
    SELECT 1004, 204, 'placed', 19.99, '2024-01-16 10:00:00'
),
CombinedEvents AS (
    SELECT order_id, customer_id, order_status, amount, CAST(event_timestamp AS TIMESTAMP) as event_timestamp
    FROM raw_order_events
    UNION ALL
    SELECT order_id, customer_id, order_status, amount, CAST(event_timestamp AS TIMESTAMP) as event_timestamp
    FROM incoming_events
),
RankedEvents AS (
    SELECT
        order_id,
        customer_id,
        order_status,
        amount,
        event_timestamp,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_timestamp DESC) AS rn
    FROM CombinedEvents
)
SELECT order_id, customer_id, order_status, amount, event_timestamp
FROM RankedEvents
WHERE rn = 1
ORDER BY order_id;
""",
                "full_explanation": r"""
#### 1. Incoming Batch Definition

**`incoming_events = pd.DataFrame({"order_id": [1001, 1002, 1003, 1004], "customer_id": [201, 202, 203, 204], "order_status": ["shipped", "confirmed", "placed", "placed"], "amount": [49.99, 29.99, 99.99, 19.99], "event_timestamp": ["2024-01-16 09:00:00", "2024-01-15 14:00:00", "2024-01-15 08:00:00", "2024-01-16 10:00:00"]})`**
- `incoming_events = pd.DataFrame({...})` — defines the newly arrived event batch covering all three production upsert scenarios: newer updates (`1001` shipped, `1002` confirmed), a stale late-arriving event (`1003` at `08:00:00`, earlier than the stored `10:10:00`), and a brand-new order (`1004`).

#### 2. Defensive Copying & Timestamp Normalization

**`current_df = df.copy()`**
- `df.copy()` — clones the existing `current_orders` snapshot so parsing timestamps does not mutate the caller's input DataFrame.

**`current_df["event_timestamp"] = pd.to_datetime(current_df["event_timestamp"])`**
- `pd.to_datetime(...)` — converts stored timestamp strings into `datetime64[ns]` so both tables share an identical chronological dtype before concatenation.

**`incoming_df = incoming_events.copy()`**
- `incoming_events.copy()` — isolates the incoming batch before type normalization.

**`incoming_df["event_timestamp"] = pd.to_datetime(incoming_df["event_timestamp"])`**
- `pd.to_datetime(...)` — converts incoming timestamp strings into `datetime64[ns]` to guarantee true datetime sorting rather than mixed-type errors or string ordering.

#### 3. Idempotent Timestamp-Aware Upsert

**`combined = pd.concat([current_df, incoming_df], ignore_index=True)`**
- `pd.concat([current_df, incoming_df], ignore_index=True)` — stacks the existing snapshot (`3` rows) and incoming batch (`4` rows) vertically into one unified `7`-row DataFrame; `ignore_index=True` resets the index to `0..6` so duplicate row indices from the two DataFrames never collide.

**`combined = combined.sort_values("event_timestamp")`**
- `.sort_values("event_timestamp")` — sorts all `7` candidate rows chronologically from oldest to newest regardless of whether each row came from `current_df` or `incoming_df`.

**`result = combined.drop_duplicates(subset=["order_id"], keep="last")`**
- `.drop_duplicates(subset=["order_id"], keep="last")` — implements the complete upsert rule in one vectorized pass: keeping the last (newest) row per `order_id` updates existing orders when incoming data is fresher, rejects stale late-arriving events when stored data is newer, and inserts brand-new orders automatically.

**`result = result.sort_values("order_id").reset_index(drop=True)`**
- `.sort_values("order_id")` — outputs the merged snapshot in deterministic `order_id` ascending order (`1001`..`1004`).
- `.reset_index(drop=True)` — assigns a clean `0..3` integer index.

#### Putting It Together
Stacking the 3 stored rows from `df` with the 4 rows from `incoming_events` produces 7 rows in `combined`. Sorting by `event_timestamp` and keeping the last row per `order_id` resolves every case cleanly: `1001` updates from `confirmed (2024-01-15 12:00)` to `shipped (2024-01-16 09:00)`; `1002` updates from `placed (10:05)` to `confirmed (14:00)`; `1003` rejects the stale incoming `08:00` event and preserves the existing `10:10` row; and `1004` (`placed`, `2024-01-16 10:00`) is inserted. Re-running the exact same logic with the same `incoming_events` produces the identical 4-row `result`, proving idempotency.
""",
                "full_explanation_sql": r"""
#### 1. CTE 1: `incoming_events` (New Event Batch)

**`WITH incoming_events AS ( SELECT 1001 AS order_id, 201 AS customer_id, 'shipped' AS order_status, 49.99 AS amount, '2024-01-16 09:00:00' AS event_timestamp UNION ALL SELECT 1002, 202, 'confirmed', 29.99, '2024-01-15 14:00:00' UNION ALL SELECT 1003, 203, 'placed', 99.99, '2024-01-15 08:00:00' UNION ALL SELECT 1004, 204, 'placed', 19.99, '2024-01-16 10:00:00' ),`**
- `WITH incoming_events AS (...)` — models the incoming micro-batch as a 4-row CTE containing two newer updates (`1001`, `1002`), one stale out-of-order event (`1003` at `08:00:00`), and one new order (`1004`).
- `UNION ALL` — combines the four literal rows without performing an unnecessary deduplication pass.

#### 2. CTE 2: `CombinedEvents` (Unified Snapshot + Batch)

**`CombinedEvents AS (`**
- `CombinedEvents AS (` — creates a single vertical union of existing state and incoming arrivals so recency ranking can evaluate both sources uniformly.

**`SELECT order_id, customer_id, order_status, amount, CAST(event_timestamp AS TIMESTAMP) as event_timestamp FROM raw_order_events`**
- `FROM raw_order_events` — reads the 3 rows representing the current persisted order snapshot.
- `CAST(event_timestamp AS TIMESTAMP) as event_timestamp` — converts the snapshot's timestamp column into a typed SQL `TIMESTAMP` for accurate chronological comparison.

**`UNION ALL`**
- `UNION ALL` — concatenates both row sets without dropping duplicates prematurely (faster than `UNION` and preserves all candidates for window ranking).

**`SELECT order_id, customer_id, order_status, amount, CAST(event_timestamp AS TIMESTAMP) as event_timestamp FROM incoming_events ),`**
- `FROM incoming_events` — reads the 4 newly arrived events, casting `event_timestamp` to the identical `TIMESTAMP` type so the union schema is consistent; `),` closes `CombinedEvents`.

#### 3. CTE 3: `RankedEvents` (Latest-Timestamp Selection)

**`RankedEvents AS (`**
- `RankedEvents AS (` — opens the window-ranking CTE to identify the single freshest record per order.

**`SELECT order_id, customer_id, order_status, amount, event_timestamp,`**
- `SELECT ...` — forwards all 5 order attributes.

**`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY event_timestamp DESC) AS rn`**
- `ROW_NUMBER()` — guarantees strictly one row per `order_id` receives `rn = 1`, even if an identical batch is replayed twice (ensuring idempotency).
- `PARTITION BY order_id` — evaluates freshness independently for each order.
- `ORDER BY event_timestamp DESC` — places the newest timestamp at `rn = 1`, automatically beating stale late-arriving records regardless of whether the winner came from `raw_order_events` or `incoming_events`.
- `AS rn` — names the rank column.

**`FROM CombinedEvents )`**
- `FROM CombinedEvents` — reads the 7 combined candidate rows; `)` closes `RankedEvents`.

#### 4. Final Upserted Snapshot (`SELECT` / `WHERE` / `ORDER BY`)

**`SELECT order_id, customer_id, order_status, amount, event_timestamp`**
- `SELECT ...` — projects the 5 snapshot columns, omitting the helper `rn` field.

**`FROM RankedEvents`**
- `FROM RankedEvents` — reads the ranked candidates.

**`WHERE rn = 1`**
- `WHERE rn = 1` — retains only the most recent event per `order_id`, executing UPDATE, stale-event rejection, and INSERT in one declarative filter.

**`ORDER BY order_id;`**
- `ORDER BY order_id;` — returns the final merged snapshot sorted ascending by `order_id`.

#### Putting It Together
The table grain evolves from 3 stored snapshot rows (`raw_order_events`) plus 4 new rows (`incoming_events`) -> 7 stacked rows in `CombinedEvents` -> 7 ranked rows in `RankedEvents` -> 4 deduplicated order-state rows after `WHERE rn = 1`. Orders `1001` (`shipped`, `2024-01-16 09:00:00`) and `1002` (`confirmed`, `2024-01-15 14:00:00`) update to their fresher incoming events; `1003` rejects the stale `08:00:00` arrival and keeps its stored `10:10:00` row (`rn=1`); and `1004` (`placed`, `2024-01-16 10:00:00`) is inserted cleanly, ordered by `order_id`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1001, 1002, 1003, 1004],
                    "customer_id": [201, 202, 203, 204],
                    "order_status": ["shipped", "confirmed", "placed", "placed"],
                    "amount": [49.99, 29.99, 99.99, 19.99],
                    "event_timestamp": pd.to_datetime([
                        "2024-01-16 09:00:00",
                        "2024-01-15 14:00:00",
                        "2024-01-15 10:10:00",
                        "2024-01-16 10:00:00"
                    ])
                }),
                "big_o_explanation": "**Time:** O(N + M) for hash-based merge, O((N + M) log (N + M)) if sort-based deduplication is used\n**Space:** O(N + M) for the combined dataset",
                "follow_up_probes": [
                    "Why is the timestamp guard (source.timestamp > target.timestamp) critical?",
                    "What would happen if you ran this merge job twice with the same incoming data?",
                    "How does this relate to exactly-once vs at-least-once delivery guarantees?",
                    "In a real streaming system, how would watermarks help with this problem?"
                ]
            }
        ]
    }
