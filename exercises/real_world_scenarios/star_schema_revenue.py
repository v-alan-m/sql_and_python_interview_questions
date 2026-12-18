import pandas as pd
import numpy as np

def get_exercise():
    base_data = pd.DataFrame({
        "transaction_id": [1, 2, 3, 4, 5, 6],
        "sale_date": ["2024-01-05", "2024-01-05", "2024-01-06", "2024-01-07", "2024-01-08", "2024-01-08"],
        "product_name": ["Widget A", "Gadget B", "Widget A", "Gizmo C", "Gadget B", "Widget A"],
        "category": ["Electronics", "Electronics", "Electronics", "Home", "Electronics", "Electronics"],
        "unit_price": [29.99, 50.00, 29.99, 19.99, 50.00, 29.99],
        "quantity": [2, 1, 3, 5, 2, 1],
        "customer_name": ["Alice Smith", "Bob Jones", "Alice Smith", "Carol White", "Bob Jones", "Dana Brown"],
        "customer_city": ["New York", "Chicago", "New York", "Houston", "Chicago", "Phoenix"],
        "customer_tier": ["gold", "silver", "gold", "bronze", "silver", "platinum"]
    })

    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['data-modeling', 'star-schema', 'scd-type-2', 'joins', 'pipelines', 'sql', 'pandas'],
        "title": "Revenue Data Warehouse — Star Schema Design",
        "subtitle": "Dimensional modeling basics, surrogate keys, star schema JOINs, derived metrics, SCD Type 2",
        "description": "A retail company asks: 'Design a star schema data warehouse for our sales data. Build dimension tables, a fact table, compute KPIs, and handle product price changes over time.' This tests dimensional modeling, multi-table JOINs, aggregation KPIs, and Slowly Changing Dimension (SCD) Type 2.",
        "difficulty_level": "entry_to_senior",
        "source_inspiration": "Amazon, Walmart, Instacart · DataLemur (Revenue Analysis), Interview Query",
        "data": base_data,
        "table_name": "raw_sales",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Use `drop_duplicates()` on the relevant columns, then reset the index and add 1 to create a surrogate key. For testing, output `result = dim_product`.",
        "hint_sql": "Use `DENSE_RANK() OVER (ORDER BY product_name)` to generate incremental integer keys from distinct values. For the test output, just SELECT the dim_product table.",
        "solution_python": """\
df["sale_date"] = pd.to_datetime(df["sale_date"])

dim_product = (
    df[["product_name", "category"]]
    .drop_duplicates()
    .sort_values("product_name")
    .reset_index(drop=True)
)
dim_product.insert(0, "product_id", dim_product.index + 1)

dim_customer = (
    df[["customer_name", "customer_city", "customer_tier"]]
    .drop_duplicates()
    .sort_values("customer_name")
    .reset_index(drop=True)
)
dim_customer.insert(0, "customer_id", dim_customer.index + 1)

result = dim_product
""",
        "solution_sql": """\
SELECT
    DENSE_RANK() OVER (ORDER BY product_name) AS product_id,
    product_name,
    category
FROM (SELECT DISTINCT product_name, category FROM raw_sales) AS distinct_products
ORDER BY product_id;
""",
        "deep_dive": "Dimensional modeling creates clean, reusable lookup tables. Stage 1 demonstrates star schema setup. Real-world systems also need SCD tracking (Stage 4) to handle data changes without overwriting history.",
        "big_o_explanation": "Time: O(N log N) for sorts or densing rank. Space: O(D) where D is distinct records.",
        "mcq_questions": [
            {
                "question": "What are the main components of a star schema?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "One or more staging tables surrounded by raw data tables", "is_correct": False},
                    {"label": "B", "text": "A central fact table connected to multiple denormalized dimension tables via foreign keys", "is_correct": True},
                    {"label": "C", "text": "Multiple fact tables connected to each other in a chain", "is_correct": False},
                    {"label": "D", "text": "A single denormalized table containing everything", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** A star schema places a central fact table storing quantitative measures and foreign keys at the hub, surrounded by denormalized dimension tables that provide descriptive context for fast OLAP joins.\n"
                    "- **A — Wrong:** Staging and raw landing tables belong to ingestion layers, not the dimensional star schema design.\n"
                    "- **C — Wrong:** Chaining multiple fact tables together violates star schema design and creates ambiguous join fan-outs.\n"
                    "- **D — Wrong:** A single flat table containing all facts and attributes is a wide denormalized table (One Big Table), not a star schema."
                )
            },
            {
                "question": "What is the difference between additive, semi-additive, and non-additive facts?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "They describe how facts can be aggregated across dimensions", "is_correct": True},
                    {"label": "B", "text": "They describe how many dimension tables connect to the fact table", "is_correct": False},
                    {"label": "C", "text": "They describe the size of the fact table", "is_correct": False},
                    {"label": "D", "text": "They are different types of primary keys", "is_correct": False}
                ],
                "explanation": (
                    "**Why A is correct:** Additivity classifies whether a numeric fact can be summed across all dimensions (additive, like revenue), only some dimensions (semi-additive, like balances across non-time dimensions), or none directly (non-additive, like unit prices or ratios).\n"
                    "- **B — Wrong:** The count of connected dimension tables describes schema breadth, not fact additivity.\n"
                    "- **C — Wrong:** Table storage size or row count has no relationship to whether a measure is additive, semi-additive, or non-additive.\n"
                    "- **D — Wrong:** Primary key categories (surrogate, natural, composite) identify rows rather than governing how measures aggregate."
                )
            },
            {
                "question": "What is the difference between OLTP and OLAP?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "OLTP is for analytics; OLAP is for transactions", "is_correct": False},
                    {"label": "B", "text": "OLTP handles transactional operations (INSERT/UPDATE); OLAP handles analytical queries (aggregations, reporting)", "is_correct": True},
                    {"label": "C", "text": "They are the same thing with different names", "is_correct": False},
                    {"label": "D", "text": "OLAP systems are always slower than OLTP systems", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** OLTP systems use normalized schemas to serve high-concurrency, low-latency row-level reads and writes (`INSERT`/`UPDATE`), whereas OLAP systems use dimensional or columnar layouts optimized for large analytical aggregations and reporting.\n"
                    "- **A — Wrong:** This reverses the two workloads—OLTP powers operational transactions while OLAP powers analytical reporting.\n"
                    "- **C — Wrong:** OLTP and OLAP target fundamentally different access patterns, concurrency profiles, and storage architectures.\n"
                    "- **D — Wrong:** OLAP engines are dramatically faster than OLTP databases for scanning and aggregating millions of rows."
                )
            },
            {
                "question": "What is the Kimball vs Inmon methodology?",
                "stage_number": 4,
                "options": [
                    {"label": "A", "text": "Kimball builds top-down enterprise models; Inmon builds bottom-up dimensional marts", "is_correct": False},
                    {"label": "B", "text": "Kimball builds bottom-up dimensional data marts; Inmon builds a top-down enterprise data warehouse in 3NF first", "is_correct": True},
                    {"label": "C", "text": "They are the same methodology", "is_correct": False},
                    {"label": "D", "text": "Kimball only works with cloud data warehouses", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Kimball starts bottom-up by delivering business-process star schema data marts integrated via conformed dimensions, whereas Inmon builds a centralized 3NF enterprise data warehouse top-down before deriving downstream marts.\n"
                    "- **A — Wrong:** This swaps the two approaches—Inmon is the top-down enterprise model and Kimball is the bottom-up dimensional approach.\n"
                    "- **C — Wrong:** Kimball and Inmon differ sharply in modeling normalization, delivery order, and upfront architectural scope.\n"
                    "- **D — Wrong:** Kimball dimensional modeling is engine-agnostic and originated on on-premise relational databases long before cloud warehouses."
                )
            }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Build Dimension Tables",
                "scenario": "The analytics team has inherited a single flat denormalized table — `raw_sales`. Extract a `dim_product` table (product_id, product_name, category) and a `dim_customer` table (customer_id, customer_name, customer_city, customer_tier). Assign surrogate integer keys starting from 1. Note: For the test output, return ONLY `dim_product` as the result.",
                "hint": "Use drop_duplicates(), arrange and build integer surrogate keys based on it. For the test output, return ONLY `dim_product` as the result.",
                "data": base_data,
                "evaluation_criteria": [
                    "Surrogate keys start at 1 and are contiguous integers",
                    "drop_duplicates() is scoped to the correct columns only",
                    "Both dimension tables are sorted for deterministic, reproducible key assignment",
                    "Does not include transactional columns"
                ],
                "solution_code": """\
df["sale_date"] = pd.to_datetime(df["sale_date"])

# dim_product
dim_product = (
    df[["product_name", "category"]]
    .drop_duplicates()
    .sort_values("product_name")
    .reset_index(drop=True)
)
dim_product.insert(0, "product_id", dim_product.index + 1)

# dim_customer code not checked in expected_output but shown in interview
dim_customer = (
    df[["customer_name", "customer_city", "customer_tier"]]
    .drop_duplicates()
    .sort_values("customer_name")
    .reset_index(drop=True)
)
dim_customer.insert(0, "customer_id", dim_customer.index + 1)

result = dim_product
""",
                "solution_sql": """\
SELECT
    DENSE_RANK() OVER (ORDER BY product_name) AS product_id,
    product_name,
    category
FROM (SELECT DISTINCT product_name, category FROM raw_sales) AS distinct_products
ORDER BY product_id;
""",
                "full_explanation": r"""
#### 1. Date Normalization

**`df["sale_date"] = pd.to_datetime(df["sale_date"])`**
- `df["sale_date"] =` — overwrites the `"sale_date"` column in `df` with typed datetime values so downstream warehouse stages can perform chronological comparisons and joins consistently.
- `pd.to_datetime(...)` — pandas parser that converts ISO date strings (such as `"2024-01-05"`) into native `datetime64[ns]` timestamps instead of raw `object` strings.
- `df["sale_date"]` — extracts the raw string Series of sale dates from the input DataFrame.

#### 2. Building `dim_product` with Surrogate Keys

**`dim_product = (`**
- `dim_product =` — binds the resulting product dimension DataFrame to a dedicated variable.
- `(` — opens a parenthesized multi-line method chain so each transformation step sits cleanly on its own line without line-continuation backslashes.

**`df[["product_name", "category"]]`**
- `df[...]` — selects a subset of columns from `raw_sales`, discarding transactional fields (`transaction_id`, `unit_price`, `quantity`, customer columns) so the dimension contains only product attributes.
- `["product_name", "category"]` — list of column names passed to double brackets to guarantee a DataFrame (not a Series) is returned.

**`.drop_duplicates()`**
- `.drop_duplicates()` — removes repeated `(product_name, category)` pairs so each distinct product appears exactly once in the dimension table.

**`.sort_values("product_name")`**
- `.sort_values(...)` — sorts the deduplicated rows in ascending alphabetical order by `"product_name"`.
- `"product_name"` — sort key ensuring deterministic, reproducible surrogate key assignment regardless of input row order.

**`.reset_index(drop=True)`**
- `.reset_index(...)` — replaces the original sparse row indices left behind by deduplication and sorting with a contiguous `0, 1, 2, ...` `RangeIndex`.
- `drop=True` — discards the old index instead of inserting it as an unwanted `"index"` column.

**`)`**
- `)` — closes the parenthesized method chain and finalizes `dim_product` before key insertion.

**`dim_product.insert(0, "product_id", dim_product.index + 1)`**
- `dim_product.insert(...)` — mutates `dim_product` in place to place the surrogate key column at a specific column position rather than appending it at the far right.
- `0` — zero-based column index positioning `"product_id"` as the very first column in the table.
- `"product_id"` — name of the newly created surrogate primary key column.
- `dim_product.index + 1` — vectorizes adding `1` to the `0`-based `RangeIndex` (`0, 1, 2`) so surrogate keys start at `1` (`1, 2, 3`), matching warehouse conventions.

#### 3. Building `dim_customer` with Surrogate Keys

**`dim_customer = (`**
- `dim_customer =` — binds the resulting customer dimension DataFrame to its own variable to demonstrate full star schema decomposition.
- `(` — opens a parenthesized multi-line expression for chaining DataFrame operations cleanly.

**`df[["customer_name", "customer_city", "customer_tier"]]`**
- `df[...]` — projects only customer-descriptive columns out of the flat `raw_sales` table, excluding product and transaction metrics.
- `["customer_name", "customer_city", "customer_tier"]` — list of the three customer dimension attributes to keep together at customer grain.

**`.drop_duplicates()`**
- `.drop_duplicates()` — collapses repeated transactions from returning customers (like `"Alice Smith"` and `"Bob Jones"`) into one row per unique customer profile.

**`.sort_values("customer_name")`**
- `.sort_values("customer_name")` — orders unique customers alphabetically so surrogate keys are assigned deterministically across runs.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — renumbers rows to a clean contiguous `0..N-1` `RangeIndex` while dropping the legacy index values.

**`)`**
- `)` — closes the parenthesized chain and assigns the sorted, deduplicated customer DataFrame to `dim_customer`.

**`dim_customer.insert(0, "customer_id", dim_customer.index + 1)`**
- `dim_customer.insert(...)` — inserts the surrogate key column directly at the front of `dim_customer`.
- `0` — column position placing `"customer_id"` before `"customer_name"`.
- `"customer_id"` — surrogate key column label for the customer dimension.
- `dim_customer.index + 1` — shifts the `0`-based index (`0, 1, 2, 3`) to `1`-based contiguous integers (`1, 2, 3, 4`).

#### 4. Returning the Expected Dimension Output

**`result = dim_product`**
- `result =` — assigns the stage's expected output variable required by the test harness.
- `dim_product` — returns the 3-row product dimension table (`product_id`, `product_name`, `category`) as requested by the prompt.

#### Putting It Together
The 6 input rows in `raw_sales` contain repeated purchases of `"Widget A"` (3 times), `"Gadget B"` (2 times), and `"Gizmo C"` (1 time). After parsing `sale_date`, `dim_product` deduplicates to 3 rows, sorts alphabetically (`"Gadget B"`, `"Gizmo C"`, `"Widget A"`), resets the index to `0, 1, 2`, and inserts `product_id` values `1, 2, 3`. In parallel, `dim_customer` collapses the 6 transactions into 4 distinct customers (`"Alice Smith"` through `"Dana Brown"`) with `customer_id` `1` through `4`, and `result` exposes `dim_product` for verification.
""",
                "full_explanation_sql": r"""
#### 1. Deduplicated Product Subquery (`FROM`)

**`FROM (SELECT DISTINCT product_name, category FROM raw_sales) AS distinct_products`**
- `FROM (...)` — defines a derived table (inline subquery) that executes first before outer window functions run.
- `SELECT DISTINCT product_name, category` — extracts only the product attributes and eliminates duplicate `(product_name, category)` rows so each unique product receives a single row.
- `FROM raw_sales` — reads the flat transactional input table containing repeated product sales.
- `AS distinct_products` — assigns the required table alias to the derived subquery so the outer query can reference its output.

#### 2. Surrogate Key Generation & Projection (`SELECT`)

**`SELECT`**
- `SELECT` — opens the outer projection list that computes the surrogate key and outputs the final dimension columns.

**`DENSE_RANK() OVER (ORDER BY product_name) AS product_id,`**
- `DENSE_RANK()` — window ranking function that assigns consecutive `1`-based integers (`1, 2, 3, ...`) with no gaps between distinct sort values.
- `OVER (ORDER BY product_name)` — defines an unpartitioned window spanning all deduplicated products, ordered alphabetically by `product_name` so key assignment is deterministic.
- `AS product_id,` — aliases the generated integer key to `product_id` as the first output column.

**`product_name,`**
- `product_name,` — projects the natural product name attribute from `distinct_products`.

**`category`**
- `category` — projects the product's category attribute as the final column of `dim_product`.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY product_id;`**
- `ORDER BY product_id` — sorts the returned rows by the newly generated surrogate key (`1, 2, 3`) so the table displays in deterministic key order.
- `;` — terminates the SQL statement.

#### Putting It Together
Starting from 6 transaction-grain rows in `raw_sales`, the `FROM` subquery deduplicates `(product_name, category)` down to 3 product-grain rows: `("Widget A", "Electronics")`, `("Gadget B", "Electronics")`, and `("Gizmo C", "Home")`. The outer `SELECT` evaluates `DENSE_RANK() OVER (ORDER BY product_name)` across those 3 rows, assigning `1` to `"Gadget B"`, `2` to `"Gizmo C"`, and `3` to `"Widget A"`, and `ORDER BY product_id` returns the clean 3-row `dim_product` table.
""",
                "expected_output": pd.DataFrame({
                    "product_id": [1, 2, 3],
                    "product_name": ["Gadget B", "Gizmo C", "Widget A"],
                    "category": ["Electronics", "Home", "Electronics"]
                }),
                "big_o_explanation": "**Time:** O(N log N) — dominated by `sort_values()` for deterministic key ordering.\n**Space:** O(D) where D is the number of distinct records.",
                "follow_up_probes": [
                    "Why use surrogate keys instead of natural keys like `product_name`?",
                    "If a customer moves from 'silver' to 'gold' tier, how would you handle that in `dim_customer`?",
                    "What is the difference between a surrogate key and a natural key?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Build Fact Table",
                "scenario": "With dimension tables created, you now need to build the central fact table: `fact_sales`. Join `raw_sales` to `dim_product` and `dim_customer` on name to get their surrogate keys, then compute `total_amount = unit_price × quantity`. The resulting fact table should contain only keys and measures.",
                "hint": "Merge `raw_sales` with `dim_product` on `product_name`, then with `dim_customer` on `customer_name`. Keep only keys and measures. In SQL, use multi-table JOINs and calculate total_amount.",
                "data": base_data,
                "evaluation_criteria": [
                    "Fact table contains only keys and measures",
                    "total_amount is correctly computed as unit_price × quantity",
                    "JOIN is on natural keys",
                    "sale_date is present as a degenerate dimension"
                ],
                "solution_code": """\
df["sale_date"] = pd.to_datetime(df["sale_date"])

dim_product = (
    df[["product_name", "category"]]
    .drop_duplicates()
    .sort_values("product_name")
    .reset_index(drop=True)
)
dim_product.insert(0, "product_id", dim_product.index + 1)

dim_customer = (
    df[["customer_name", "customer_city", "customer_tier"]]
    .drop_duplicates()
    .sort_values("customer_name")
    .reset_index(drop=True)
)
dim_customer.insert(0, "customer_id", dim_customer.index + 1)

fact_sales = df.merge(dim_product[["product_id", "product_name"]], on="product_name")
fact_sales = fact_sales.merge(dim_customer[["customer_id", "customer_name"]], on="customer_name")

fact_sales["total_amount"] = (fact_sales["unit_price"] * fact_sales["quantity"]).round(2)

result = fact_sales[[
    "transaction_id", "sale_date", "product_id", "customer_id",
    "unit_price", "quantity", "total_amount"
]].sort_values("transaction_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH DimProduct AS (
    SELECT DENSE_RANK() OVER (ORDER BY product_name) AS product_id, product_name
    FROM (SELECT DISTINCT product_name FROM raw_sales) p
),
DimCustomer AS (
    SELECT DENSE_RANK() OVER (ORDER BY customer_name) AS customer_id, customer_name
    FROM (SELECT DISTINCT customer_name FROM raw_sales) c
)
SELECT
    r.transaction_id,
    CAST(r.sale_date AS TIMESTAMP) AS sale_date,
    dp.product_id,
    dc.customer_id,
    r.unit_price,
    r.quantity,
    ROUND(r.unit_price * r.quantity, 2) AS total_amount
FROM raw_sales r
JOIN DimProduct dp ON r.product_name = dp.product_name
JOIN DimCustomer dc ON r.customer_name = dc.customer_name
ORDER BY r.transaction_id;
""",
                "full_explanation": r"""
#### 1. Date Type Conversion

**`df["sale_date"] = pd.to_datetime(df["sale_date"])`**
- `df["sale_date"] =` — replaces the raw string column `"sale_date"` in `df` with parsed datetime values so `fact_sales` stores a proper timestamp degenerate dimension.
- `pd.to_datetime(df["sale_date"])` — converts ISO date strings (e.g., `"2024-01-05"`) into pandas `datetime64[ns]` values matching `expected_output`.

#### 2. Constructing `dim_product` Lookup Table

**`dim_product = (`**
- `dim_product =` — assigns the product lookup table used to translate `product_name` into its integer surrogate key.
- `(` — opens a parenthesized multi-line method chain.

**`df[["product_name", "category"]]`**
- `df[["product_name", "category"]]` — selects the two product-level columns from `raw_sales`, excluding transaction and customer fields.

**`.drop_duplicates()`**
- `.drop_duplicates()` — removes duplicate product rows so every product appears once, preventing a many-to-many row explosion during the subsequent merge.

**`.sort_values("product_name")`**
- `.sort_values("product_name")` — orders unique products alphabetically so surrogate keys (`1, 2, 3`) map reproducibly to `"Gadget B"`, `"Gizmo C"`, and `"Widget A"`.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — builds a fresh contiguous `0`-based `RangeIndex` and discards the pre-sort row labels.

**`)`**
- `)` — closes the parenthesized chain for `dim_product`.

**`dim_product.insert(0, "product_id", dim_product.index + 1)`**
- `dim_product.insert(...)` — inserts a column at a specified position in place.
- `0` — places `"product_id"` as the first column.
- `"product_id"` — surrogate key column name to join into the fact table.
- `dim_product.index + 1` — shifts the `0`-based index to `1`-based surrogate IDs (`1, 2, 3`).

#### 3. Constructing `dim_customer` Lookup Table

**`dim_customer = (`**
- `dim_customer =` — assigns the customer lookup table used to map `customer_name` to its surrogate `customer_id`.
- `(` — opens the parenthesized chain.

**`df[["customer_name", "customer_city", "customer_tier"]]`**
- `df[["customer_name", "customer_city", "customer_tier"]]` — extracts the three customer dimension columns from `raw_sales`.

**`.drop_duplicates()`**
- `.drop_duplicates()` — ensures one unique row per customer so joining back to `raw_sales` preserves the exact 1-row-per-transaction fact grain.

**`.sort_values("customer_name")`**
- `.sort_values("customer_name")` — sorts distinct customers alphabetically (`"Alice Smith"`, `"Bob Jones"`, `"Carol White"`, `"Dana Brown"`) for deterministic key generation.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — resets the index to `0, 1, 2, 3` and drops old index numbers.

**`)`**
- `)` — closes the parenthesized chain for `dim_customer`.

**`dim_customer.insert(0, "customer_id", dim_customer.index + 1)`**
- `dim_customer.insert(0, "customer_id", ...)` — places `"customer_id"` at column index `0`.
- `dim_customer.index + 1` — generates `1`-based integer surrogate keys (`1, 2, 3, 4`).

#### 4. Joining Surrogate Keys & Computing Fact Measures

**`fact_sales = df.merge(dim_product[["product_id", "product_name"]], on="product_name")`**
- `fact_sales =` — creates the fact DataFrame starting from `raw_sales` enriched with `product_id`.
- `df.merge(...)` — performs an inner join (default `how="inner"`) matching each transaction row to its product surrogate key.
- `dim_product[["product_id", "product_name"]]` — narrows the right-hand table to only the surrogate key and join key so duplicate descriptive columns like `"category"` are not pulled in with `_x`/`_y` suffixes.
- `on="product_name"` — natural key column used to match transaction rows to `dim_product`.

**`fact_sales = fact_sales.merge(dim_customer[["customer_id", "customer_name"]], on="customer_name")`**
- `fact_sales =` — updates `fact_sales` with the customer foreign key.
- `fact_sales.merge(...)` — inner-joins the intermediate fact table with the customer lookup.
- `dim_customer[["customer_id", "customer_name"]]` — selects only `"customer_id"` and the natural join key `"customer_name"` to avoid column collisions on `"customer_city"` or `"customer_tier"`.
- `on="customer_name"` — natural key matching each sale to its customer's surrogate ID.

**`fact_sales["total_amount"] = (fact_sales["unit_price"] * fact_sales["quantity"]).round(2)`**
- `fact_sales["total_amount"] =` — adds the derived additive revenue measure to the fact table.
- `fact_sales["unit_price"] * fact_sales["quantity"]` — performs element-wise vectorized multiplication of price and units sold per transaction.
- `.round(2)` — rounds binary floating-point products to 2 decimal places (preventing artifacts such as `59.980000000000004`).

#### 5. Final Column Projection & Ordering

**`result = fact_sales[[`**
- `result =` — stores the final verified fact table expected by the test suite.
- `fact_sales[[...]]` — projects strictly keys and measures, stripping out raw descriptive text columns (`product_name`, `category`, `customer_name`, `customer_city`, `customer_tier`).

**`"transaction_id", "sale_date", "product_id", "customer_id",`**
- `"transaction_id", "sale_date", "product_id", "customer_id"` — keeps the transaction primary key, degenerate date dimension, and both dimension foreign keys in schema order.

**`"unit_price", "quantity", "total_amount"`**
- `"unit_price", "quantity", "total_amount"` — keeps the numeric price, unit count, and computed revenue measures.

**`]].sort_values("transaction_id").reset_index(drop=True)`**
- `]]` — closes the column selection list.
- `.sort_values("transaction_id")` — restores chronological transaction order (`1` through `6`) because inner merges can reorder rows by join key.
- `.reset_index(drop=True)` — resets the index to `0..5` cleanly without retaining pre-sort index positions.

#### Putting It Together
The 6 raw sales rows first build deterministic lookup tables: `dim_product` maps `"Gadget B" -> 1`, `"Gizmo C" -> 2`, `"Widget A" -> 3`, and `dim_customer` maps `"Alice Smith" -> 1`, `"Bob Jones" -> 2`, `"Carol White" -> 3`, `"Dana Brown" -> 4`. Merging both lookups attaches foreign keys to each transaction—for instance, Transaction `1` (`"Widget A"`, `"Alice Smith"`, `29.99 * 2`) becomes `product_id=3`, `customer_id=1`, `total_amount=59.98`, while Transaction `4` (`"Gizmo C"`, `"Carol White"`, `19.99 * 5`) becomes `product_id=2`, `customer_id=3`, `total_amount=99.95`. Selecting only keys and measures and sorting by `transaction_id` produces the 6-row `fact_sales` table in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `DimProduct` (Product Surrogate Key Lookup)

**`WITH DimProduct AS (`**
- `WITH` — introduces Common Table Expressions (CTEs) to stage clean, reusable dimension lookups before building the fact table.
- `DimProduct AS (` — names the first CTE storing `(product_id, product_name)` mappings.

**`SELECT DENSE_RANK() OVER (ORDER BY product_name) AS product_id, product_name`**
- `SELECT` — outputs the surrogate key paired with its natural join key.
- `DENSE_RANK() OVER (ORDER BY product_name)` — assigns contiguous `1`-based integers alphabetically by `product_name` (`"Gadget B" = 1`, `"Gizmo C" = 2`, `"Widget A" = 3`).
- `AS product_id` — names the generated surrogate key column.
- `product_name` — retains the natural key required for the `JOIN` predicate in the main query.

**`FROM (SELECT DISTINCT product_name FROM raw_sales) p`**
- `FROM (...) p` — deduplicates `product_name` inside an inline subquery aliased as `p` before ranking so each unique product maps to exactly one row.

**`),`**
- `),` — closes `DimProduct` and separates it from the next CTE definition.

#### 2. CTE: `DimCustomer` (Customer Surrogate Key Lookup)

**`DimCustomer AS (`**
- `DimCustomer AS (` — defines the second CTE mapping each unique `customer_name` to a surrogate `customer_id`.

**`SELECT DENSE_RANK() OVER (ORDER BY customer_name) AS customer_id, customer_name`**
- `SELECT` — projects the customer surrogate key and natural key.
- `DENSE_RANK() OVER (ORDER BY customer_name) AS customer_id` — assigns deterministic `1`-based IDs in alphabetical order (`"Alice Smith" = 1` through `"Dana Brown" = 4`).
- `customer_name` — natural key kept for joining back to `raw_sales`.

**`FROM (SELECT DISTINCT customer_name FROM raw_sales) c`**
- `FROM (...) c` — extracts distinct customer names into derived table `c` so `DimCustomer` has 1 row per customer and cannot multiply fact rows during the join.

**`)`**
- `)` — closes the CTE block and transitions into the main `SELECT` statement.

#### 3. Source & Multi-Table Star Joins (`FROM` / `JOIN`)

**`FROM raw_sales r`**
- `FROM raw_sales r` — reads the base transactional table (6 rows) under the short alias `r` to qualify columns unambiguously.

**`JOIN DimProduct dp ON r.product_name = dp.product_name`**
- `JOIN DimProduct dp` — performs an inner join against the `DimProduct` CTE aliased as `dp`.
- `ON r.product_name = dp.product_name` — matches each transaction's product name to its unique surrogate `product_id`.

**`JOIN DimCustomer dc ON r.customer_name = dc.customer_name`**
- `JOIN DimCustomer dc` — performs a second inner join against the `DimCustomer` CTE aliased as `dc`.
- `ON r.customer_name = dc.customer_name` — resolves each transaction's customer name to its unique surrogate `customer_id`.

#### 4. Fact Projection & Revenue Measure (`SELECT`)

**`SELECT`**
- `SELECT` — specifies the exact fact-table columns (only keys and numeric measures, dropping descriptive strings).

**`r.transaction_id,`**
- `r.transaction_id,` — retains the primary transaction identifier from `raw_sales`.

**`CAST(r.sale_date AS TIMESTAMP) AS sale_date,`**
- `CAST(r.sale_date AS TIMESTAMP)` — converts the string `sale_date` column into a typed SQL `TIMESTAMP` matching the expected pandas `datetime64[ns]` schema.
- `AS sale_date,` — preserves the original column name.

**`dp.product_id,`**
- `dp.product_id,` — substitutes the integer product surrogate foreign key in place of raw `product_name` and `category`.

**`dc.customer_id,`**
- `dc.customer_id,` — substitutes the integer customer surrogate foreign key in place of raw customer attributes.

**`r.unit_price,`**
- `r.unit_price,` — preserves the historical price paid at the time of the transaction.

**`r.quantity,`**
- `r.quantity,` — retains the unit count purchased in the transaction.

**`ROUND(r.unit_price * r.quantity, 2) AS total_amount`**
- `r.unit_price * r.quantity` — calculates line-level transaction revenue.
- `ROUND(..., 2)` — rounds the product to 2 decimal places to avoid floating-point drift.
- `AS total_amount` — names the derived additive fact measure.

#### 5. Final Ordering (`ORDER BY`)

**`ORDER BY r.transaction_id;`**
- `ORDER BY r.transaction_id` — sorts the fact table in ascending order of transaction ID (`1` through `6`) for deterministic verification.
- `;` — terminates the query.

#### Putting It Together
The query starts at transaction grain (6 rows in `raw_sales`), collapses products into 3 rows in `DimProduct` and customers into 4 rows in `DimCustomer` to mint deterministic surrogate keys, then performs two many-to-one inner joins back onto `raw_sales`—preserving the exact 6-row transaction grain with zero fan-out. Each row swaps raw descriptive strings for `product_id` and `customer_id`, casts `sale_date` to `TIMESTAMP`, computes rounded `total_amount` (e.g., Transaction `1` -> `59.98`, Transaction `5` -> `100.00`), and returns rows `1` through `6` ordered by `transaction_id`.
""",
                "expected_output": pd.DataFrame({
                    "transaction_id": [1, 2, 3, 4, 5, 6],
                    "sale_date": pd.to_datetime(["2024-01-05", "2024-01-05", "2024-01-06", "2024-01-07", "2024-01-08", "2024-01-08"]),
                    "product_id": [3, 1, 3, 2, 1, 3],
                    "customer_id": [1, 2, 1, 3, 2, 4],
                    "unit_price": [29.99, 50.00, 29.99, 19.99, 50.00, 29.99],
                    "quantity": [2, 1, 3, 5, 2, 1],
                    "total_amount": [59.98, 50.00, 89.97, 99.95, 100.00, 29.99]
                }),
                "big_o_explanation": "**Time:** O(N log D) — merging N fact rows with D-sized dimension tables.\n**Space:** O(N) for the output fact table.",
                "follow_up_probes": [
                    "The fact table still contains `unit_price` — is that a dimension attribute or a measure?",
                    "How would you build a `dim_date` table and join it here?",
                    "If two products with the same name but different categories existed, how would your current JOIN logic break?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Calculate Revenue KPIs",
                "scenario": "Using the fact table, compute for each `sale_date`: total revenue (sum of `total_amount`), AOV (Average Order Value = total revenue / number of transactions), and items per order (total quantity / number of transactions). Round monetary and float values to 2 decimal places.",
                "hint": "Use groupby('sale_date') and multiple aggregations. AOV = total revenue / transaction count. In SQL, use SUM and COUNT.",
                "data": pd.DataFrame({
                    "transaction_id": [1, 2, 3, 4, 5, 6],
                    "sale_date": pd.to_datetime(["2024-01-05", "2024-01-05", "2024-01-06", "2024-01-07", "2024-01-08", "2024-01-08"]),
                    "product_id": [3, 1, 3, 2, 1, 3],
                    "customer_id": [1, 2, 1, 3, 2, 4],
                    "unit_price": [29.99, 50.00, 29.99, 19.99, 50.00, 29.99],
                    "quantity": [2, 1, 3, 5, 2, 1],
                    "total_amount": [59.98, 50.00, 89.97, 99.95, 100.00, 29.99]
                }),
                "table_name": "fact_sales",
                "evaluation_criteria": [
                    "AOV is computed as a ratio of aggregates",
                    "items_per_order uses integer quantity",
                    "Monetary columns rounded to 2 decimal places",
                    "num_transactions counts distinct transactions"
                ],
                "solution_code": """\
kpis = df.groupby("sale_date").agg(
    total_revenue=("total_amount", "sum"),
    num_transactions=("transaction_id", "count"),
    total_quantity=("quantity", "sum")
).reset_index()

kpis["aov"] = (kpis["total_revenue"] / kpis["num_transactions"]).round(2)
kpis["items_per_order"] = (kpis["total_quantity"] / kpis["num_transactions"]).astype(float).round(2)
kpis["total_revenue"] = kpis["total_revenue"].round(2)

result = kpis[["sale_date", "total_revenue", "num_transactions", "aov", "items_per_order"]] \\
    .sort_values("sale_date").reset_index(drop=True)
""",
                "solution_sql": """\
SELECT
    CAST(sale_date AS TIMESTAMP) AS sale_date,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    COUNT(*) AS num_transactions,
    ROUND(SUM(total_amount) / COUNT(*), 2) AS aov,
    ROUND(CAST(SUM(quantity) AS DOUBLE) / COUNT(*), 2) AS items_per_order
FROM raw_sales
GROUP BY sale_date
ORDER BY sale_date;
""",
                "full_explanation": r"""
#### 1. Daily Fact Aggregation

**`kpis = df.groupby("sale_date").agg(`**
- `kpis =` — binds the aggregated daily KPI DataFrame.
- `df.groupby("sale_date")` — partitions the transaction-grain fact table into groups sharing the same `sale_date`.
- `.agg(` — invokes pandas named aggregation so multiple columns and functions are computed in a single pass with clean output column names.

**`total_revenue=("total_amount", "sum"),`**
- `total_revenue=` — output column name for daily gross revenue.
- `("total_amount", "sum")` — named-aggregation tuple summing the additive `total_amount` column across all transactions on each date.

**`num_transactions=("transaction_id", "count"),`**
- `num_transactions=` — output column name for the daily order count.
- `("transaction_id", "count")` — counts non-null `transaction_id` entries per date (at 1-row-per-transaction grain, this equals the number of orders).

**`total_quantity=("quantity", "sum")`**
- `total_quantity=` — intermediate helper column storing total units sold per day for the items-per-order ratio.
- `("quantity", "sum")` — sums unit quantities across all orders on that date.

**`).reset_index()`**
- `)` — closes the `.agg(...)` call.
- `.reset_index()` — converts the `"sale_date"` groupby index back into a regular column so it can be selected and sorted normally.

#### 2. Derived Ratio KPIs & Rounding

**`kpis["aov"] = (kpis["total_revenue"] / kpis["num_transactions"]).round(2)`**
- `kpis["aov"] =` — creates the Average Order Value column.
- `kpis["total_revenue"] / kpis["num_transactions"]` — computes AOV as a ratio of aggregates (`SUM(total_amount) / COUNT(transactions)`), avoiding weighted-average distortion.
- `.round(2)` — rounds the monetary KPI to 2 decimal places (e.g., `129.99 / 2 = 64.995` rounds to `65.00`).

**`kpis["items_per_order"] = (kpis["total_quantity"] / kpis["num_transactions"]).astype(float).round(2)`**
- `kpis["items_per_order"] =` — creates the average basket size column.
- `kpis["total_quantity"] / kpis["num_transactions"]` — divides daily total items sold by daily transaction count.
- `.astype(float)` — guarantees a consistent floating-point dtype even on days where the division yields whole numbers (like `3.00` or `5.00`).
- `.round(2)` — rounds the ratio to 2 decimal places.

**`kpis["total_revenue"] = kpis["total_revenue"].round(2)`**
- `kpis["total_revenue"] =` — overwrites `"total_revenue"` with its rounded value.
- `kpis["total_revenue"].round(2)` — cleans up any floating-point accumulation noise produced by summing decimals (e.g., `59.98 + 50.00 -> 109.98`).

#### 3. Column Projection & Chronological Ordering

**`result = kpis[["sale_date", "total_revenue", "num_transactions", "aov", "items_per_order"]] \`**
- `result =` — assigns the final KPI table for harness validation.
- `kpis[[...]]` — selects only the 5 required KPI columns in exact schema order, dropping the intermediate helper column `"total_quantity"`.
- `\` — Python explicit line-continuation backslash allowing the chained `.sort_values(...)` call to continue cleanly on the next line.

**`.sort_values("sale_date").reset_index(drop=True)`**
- `.sort_values("sale_date")` — ensures daily KPIs are ordered chronologically from earliest to latest date.
- `.reset_index(drop=True)` — enforces a clean `0`-based `RangeIndex` (`0, 1, 2, 3`) without retaining old index labels.

#### Putting It Together
The 6 transaction rows in `fact_sales` span 4 unique dates. Grouping by `sale_date` rolls up `2024-01-05` (transactions `1` and `2`: `59.98 + 50.00 = 109.98`, `2` orders, `2 + 1 = 3` items -> `aov = 54.99`, `items_per_order = 1.50`), `2024-01-06` (`89.97`, `1` order, `3` items -> `aov = 89.97`, `items_per_order = 3.00`), `2024-01-07` (`99.95`, `1` order, `5` items -> `aov = 99.95`, `items_per_order = 5.00`), and `2024-01-08` (`100.00 + 29.99 = 129.99`, `2` orders, `3` items -> `aov = 65.00`, `items_per_order = 1.50`). Dropping `total_quantity` and sorting chronologically produces the 4-row `result` DataFrame.
""",
                "full_explanation_sql": r"""
#### 1. Source & Daily Grouping (`FROM` / `GROUP BY`)

**`FROM raw_sales`**
- `FROM raw_sales` — reads the Stage 3 fact DataFrame registered by the SQL execution runner under the view name `raw_sales` (containing 6 transaction-grain rows with `transaction_id`, `sale_date`, `quantity`, and `total_amount`).

**`GROUP BY sale_date`**
- `GROUP BY sale_date` — collapses the 6 individual transaction rows into 1 group per distinct calendar date so all aggregate functions (`SUM`, `COUNT`) evaluate at daily grain.

#### 2. KPI Aggregations & Ratios (`SELECT`)

**`SELECT`**
- `SELECT` — opens the daily KPI projection list.

**`CAST(sale_date AS TIMESTAMP) AS sale_date,`**
- `CAST(sale_date AS TIMESTAMP)` — ensures the grouping key is emitted as a proper `TIMESTAMP` type matching the expected pandas `datetime64[ns]` column.
- `AS sale_date,` — names the date dimension column.

**`ROUND(SUM(total_amount), 2) AS total_revenue,`**
- `SUM(total_amount)` — sums line-level transaction revenue within each `sale_date` group.
- `ROUND(..., 2)` — rounds floating-point totals to 2 decimal places for monetary accuracy.
- `AS total_revenue,` — aliases the daily gross revenue measure.

**`COUNT(*) AS num_transactions,`**
- `COUNT(*)` — counts all rows inside each date group; because the input table is at 1-row-per-transaction grain, this gives the exact daily order count.
- `AS num_transactions,` — aliases the order count metric.

**`ROUND(SUM(total_amount) / COUNT(*), 2) AS aov,`**
- `SUM(total_amount) / COUNT(*)` — calculates Average Order Value directly as the ratio of daily revenue to daily transaction count.
- `ROUND(..., 2)` — rounds the quotient to 2 decimal places (e.g., `129.99 / 2 -> 65.00`).
- `AS aov,` — aliases the Average Order Value metric.

**`ROUND(CAST(SUM(quantity) AS DOUBLE) / COUNT(*), 2) AS items_per_order`**
- `SUM(quantity)` — sums integer unit counts across all orders on that day.
- `CAST(... AS DOUBLE)` — explicitly converts the integer sum to floating-point before dividing by integer `COUNT(*)`, preventing SQL integer truncation (where `3 / 2` would silently become `1` instead of `1.5`).
- `/ COUNT(*)` — divides total units sold by daily transaction count.
- `ROUND(..., 2)` — formats the resulting average items per order to 2 decimal places.
- `AS items_per_order` — aliases the final KPI column.

#### 3. Chronological Output Ordering (`ORDER BY`)

**`ORDER BY sale_date;`**
- `ORDER BY sale_date` — sorts the aggregated daily rows chronologically from `2024-01-05` through `2024-01-08`.
- `;` — terminates the SQL statement.

#### Putting It Together
The query transforms 6 transaction-grain fact rows into 4 daily-grain KPI rows via `GROUP BY sale_date`. On multi-order days like `2024-01-05` (`59.98 + 50.00`, `2` orders, `3` items) and `2024-01-08` (`100.00 + 29.99`, `2` orders, `3` items), casting `SUM(quantity)` to `DOUBLE` preserves the exact `1.50` `items_per_order` ratio while `ROUND(..., 2)` outputs clean monetary AOVs (`54.99` and `65.00`). Single-order days (`2024-01-06` and `2024-01-07`) pass through their single order's revenue and quantity (`89.97` / `3.00` and `99.95` / `5.00`), sorted chronologically by `sale_date`.
""",
                "expected_output": pd.DataFrame({
                    "sale_date": pd.to_datetime(["2024-01-05", "2024-01-06", "2024-01-07", "2024-01-08"]),
                    "total_revenue": [109.98, 89.97, 99.95, 129.99],
                    "num_transactions": [2, 1, 1, 2],
                    "aov": [54.99, 89.97, 99.95, 65.00],
                    "items_per_order": [1.50, 3.00, 5.00, 1.50]
                }),
                "big_o_explanation": "**Time:** O(N log N) — `groupby` requires processing N fact rows.\n**Space:** O(D_date) for output.",
                "follow_up_probes": [
                    "What does AOV stand for?",
                    "If you wanted weekly AOV instead of daily, how would you change this query?",
                    "Why might AVG(total_amount) give a different answer than SUM(total_amount) / COUNT(*)?"
                ]
            },
            {
                "stage_number": 4,
                "title": "SCD Type 2 for Price Changes",
                "scenario": "Implement SCD Type 2 for product pricing: given a new price update event table, generate an updated `dim_product_prices` table where each row represents a valid price period with `effective_start`, `effective_end` (NULL = still active), and `is_current` flag.",
                "hint": "Sort by product and date. Use shift()/LEAD() to determine effective_end. In SQL, you can mock the unified events table first before LEAD.",
                "data": pd.DataFrame({
                    "product_name": ["Widget A", "Gadget B", "Gizmo C", "Widget A", "Gadget B", "Widget A"],
                    "unit_price": [29.99, 50.00, 19.99, 34.99, 44.99, 39.99],
                    "effective_date": pd.to_datetime([
                        "2024-01-01", "2024-01-01", "2024-01-01",
                        "2024-02-01", "2024-03-01", "2024-03-15"
                    ])
                }),
                "table_name": "all_price_events",
                "evaluation_criteria": [
                    "`effective_end` is correctly set to the *next* event's `effective_start`",
                    "`is_current = True` only for the row with `effective_end IS NULL`",
                    "Handles products with only one price event (Gizmo C)",
                    "Does not confuse SCD Type 2 with SCD Type 1"
                ],
                "solution_code": """\
price_events = df.sort_values(["product_name", "effective_date"]).reset_index(drop=True)

price_events["effective_end"] = price_events.groupby("product_name")["effective_date"].shift(-1)
price_events["is_current"] = price_events["effective_end"].isna()

result = price_events.rename(columns={"effective_date": "effective_start"})[[
    "product_name", "unit_price", "effective_start", "effective_end", "is_current"
]].reset_index(drop=True)
""",
                "solution_sql": """\
WITH WithLead AS (
    SELECT
        product_name,
        unit_price,
        effective_date AS effective_start,
        LEAD(effective_date) OVER (PARTITION BY product_name ORDER BY effective_date) AS effective_end
    FROM raw_sales
)
SELECT
    product_name,
    unit_price,
    CAST(effective_start AS TIMESTAMP) AS effective_start,
    CAST(effective_end AS TIMESTAMP) AS effective_end,
    CASE WHEN effective_end IS NULL THEN TRUE ELSE FALSE END AS is_current
FROM WithLead
ORDER BY product_name, effective_start;
""",
                "full_explanation": r"""
#### 1. Deterministic Ordering Within Each Product History

**`price_events = df.sort_values(["product_name", "effective_date"]).reset_index(drop=True)`**
- `price_events =` — stores a newly sorted working copy of the raw price update events without mutating `df` in place.
- `df.sort_values(["product_name", "effective_date"])` — orders rows first alphabetically by `"product_name"` and then chronologically by `"effective_date"` within each product; this chronological sort is mandatory so shifting backward by `-1` always looks at the immediately following price change.
- `.reset_index(drop=True)` — assigns a contiguous `0..N-1` `RangeIndex` after sorting and drops the unsorted row labels.

#### 2. Computing SCD Type 2 Validity Windows & Current Flag

**`price_events["effective_end"] = price_events.groupby("product_name")["effective_date"].shift(-1)`**
- `price_events["effective_end"] =` — creates the column marking when each historical price record expires.
- `price_events.groupby("product_name")` — partitions rows by product so `.shift(-1)` never bleeds the next product's start date into the current product's final active row.
- `["effective_date"]` — selects the timestamp Series inside each product group.
- `.shift(-1)` — pulls the next row's `"effective_date"` upward into the current row (equivalent to SQL `LEAD()`), setting `effective_end` to the exact timestamp when the replacement price takes effect, and leaving `NaT` on the latest row of each product.

**`price_events["is_current"] = price_events["effective_end"].isna()`**
- `price_events["is_current"] =` — adds the boolean SCD Type 2 active-version indicator.
- `price_events["effective_end"].isna()` — evaluates to `True` wherever `effective_end` is `NaT` (meaning no newer price event exists for that product) and `False` for every closed historical period.

#### 3. Schema Renaming & Final Column Selection

**`result = price_events.rename(columns={"effective_date": "effective_start"})[[`**
- `result =` — binds the final SCD Type 2 dimension DataFrame for verification.
- `.rename(columns={"effective_date": "effective_start"})` — renames the input event timestamp column to `"effective_start"` to pair clearly with `"effective_end"`.
- `[[` — opens column-order selection to emit the exact target schema.

**`"product_name", "unit_price", "effective_start", "effective_end", "is_current"`**
- `"product_name", "unit_price", "effective_start", "effective_end", "is_current"` — explicit list ordering the natural key, tracked attribute, validity interval bounds, and active-record flag.

**`]].reset_index(drop=True)`**
- `]]` — closes the column selection list.
- `.reset_index(drop=True)` — guarantees a clean `0`-based `RangeIndex` (`0..5`) on the returned `result` DataFrame.

#### Putting It Together
The 6 unordered price events are sorted by `("product_name", "effective_date")` into three contiguous product histories. For `"Gadget B"`, `2024-01-01` (`50.00`) shifts in `2024-03-01` as `effective_end` (`is_current=False`), while `2024-03-01` (`44.99`) gets `NaT` (`is_current=True`). For single-event `"Gizmo C"`, `2024-01-01` (`19.99`) has no successor, receiving `effective_end=NaT` and `is_current=True`. For `"Widget A"`, `2024-01-01` (`29.99`) closes at `2024-02-01` (`False`), `2024-02-01` (`34.99`) closes at `2024-03-15` (`False`), and `2024-03-15` (`39.99`) remains open with `NaT` (`True`). Renaming `effective_date` to `effective_start` produces the 6-row SCD Type 2 table in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `WithLead` (Computing Next Price Change Timestamp)

**`WITH WithLead AS (`**
- `WITH WithLead AS (` — introduces a CTE so the window expression `effective_end` is computed once and can be referenced directly in the outer `CASE` and `CAST` clauses without repeating `LEAD(...)`.

**`SELECT`**
- `SELECT` — opens the CTE's column list.

**`product_name,`**
- `product_name,` — carries forward the product identifier used to partition each price history.

**`unit_price,`**
- `unit_price,` — carries forward the price value effective during this validity window.

**`effective_date AS effective_start,`**
- `effective_date AS effective_start,` — aliases each price event's start timestamp as `effective_start` to establish the lower bound of the SCD Type 2 interval.

**`LEAD(effective_date) OVER (PARTITION BY product_name ORDER BY effective_date) AS effective_end`**
- `LEAD(effective_date)` — window function that retrieves `effective_date` from the immediately following row in the window (default offset `1`), returning `NULL` when no subsequent row exists.
- `OVER (PARTITION BY product_name ORDER BY effective_date)` — isolates the window per `product_name` (so one product's events never cross into another's) and orders rows chronologically so `LEAD` always fetches the next price update date.
- `AS effective_end` — aliases that next event date as the expiration boundary of the current version.

**`FROM raw_sales`**
- `FROM raw_sales` — reads the Stage 4 price-event DataFrame exposed by the SQL engine under `raw_sales`.

**`)`**
- `)` — closes the `WithLead` CTE.

#### 2. Final SCD Type 2 Projection & Current Flag (`SELECT` / `FROM`)

**`SELECT`**
- `SELECT` — builds the final `dim_product_prices` schema from `WithLead`.

**`product_name,`**
- `product_name,` — outputs the product name.

**`unit_price,`**
- `unit_price,` — outputs the product price for that historical or active interval.

**`CAST(effective_start AS TIMESTAMP) AS effective_start,`**
- `CAST(effective_start AS TIMESTAMP) AS effective_start,` — ensures consistent `TIMESTAMP` typing matching pandas `datetime64[ns]`.

**`CAST(effective_end AS TIMESTAMP) AS effective_end,`**
- `CAST(effective_end AS TIMESTAMP) AS effective_end,` — preserves `TIMESTAMP` typing for closed periods while keeping `NULL` (`NaT` in pandas) for currently active rows.

**`CASE WHEN effective_end IS NULL THEN TRUE ELSE FALSE END AS is_current`**
- `CASE WHEN ... THEN ... ELSE ... END` — conditional expression deriving the boolean SCD Type 2 active flag.
- `effective_end IS NULL` — tests whether `LEAD()` found no newer price event for this product (using SQL `IS NULL`, never `= NULL`).
- `THEN TRUE ELSE FALSE` — marks open-ended latest rows as `TRUE` and superseded historical rows as `FALSE`.
- `AS is_current` — names the boolean indicator column.

**`FROM WithLead`**
- `FROM WithLead` — reads the 6-row intermediate result containing precomputed `effective_end` timestamps.

#### 3. Deterministic Output Ordering (`ORDER BY`)

**`ORDER BY product_name, effective_start;`**
- `ORDER BY product_name, effective_start` — sorts the SCD Type 2 table alphabetically by product and chronologically within each product's price timeline.
- `;` — terminates the SQL query.

#### Putting It Together
Every input row in `raw_sales` represents a distinct `(product_name, effective_date)` price event (6 rows total), and the SCD Type 2 transformation preserves that exact 1-to-1 grain while adding validity intervals. Inside `WithLead`, partitioning by `product_name` links `"Gadget B"`'s `2024-01-01` price (`50.00`) to `effective_end = 2024-03-01` and leaves `2024-03-01` (`44.99`) as `NULL`, leaves single-event `"Gizmo C"` (`19.99`) as `NULL`, and chains `"Widget A"`'s three prices (`29.99` -> `34.99` -> `39.99`) with `effective_end` values `2024-02-01`, `2024-03-15`, and `NULL`. The outer query flags `NULL` end dates with `is_current = TRUE` and returns all 6 rows sorted by `(product_name, effective_start)`.
""",
                "expected_output": pd.DataFrame({
                    "product_name": ["Gadget B", "Gadget B", "Gizmo C", "Widget A", "Widget A", "Widget A"],
                    "unit_price": [50.00, 44.99, 19.99, 29.99, 34.99, 39.99],
                    "effective_start": pd.to_datetime(["2024-01-01", "2024-03-01", "2024-01-01", "2024-01-01", "2024-02-01", "2024-03-15"]),
                    "effective_end": pd.to_datetime(["2024-03-01", "NaT", "NaT", "2024-02-01", "2024-03-15", "NaT"]),
                    "is_current": [False, True, True, False, False, True]
                }),
                "big_o_explanation": "**Time:** O(N log N) — sort by (product_name, effective_date) dominates.\n**Space:** O(N) — one output row per price event.",
                "follow_up_probes": [
                    "How would you query this SCD Type 2 table to find the price of Widget A on 2024-02-15?",
                    "What's the difference between SCD Type 1, Type 2, and Type 3?",
                    "If you receive a price update that's *backdated*, how would you handle it?"
                ]
            }
        ]
    }
