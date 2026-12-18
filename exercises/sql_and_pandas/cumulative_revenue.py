import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['window-functions', 'aggregation', 'cte', 'sql', 'pandas'],
        "title": "Cumulative Revenue",
        "subtitle": "Window Functions, GROUP BY, Common Table Expressions (CTEs), Pandas Aggregation",
        "description": "Calculate the running total (cumulative sum) of revenue chronologically. The dataset contains 'date' and 'daily_revenue'.",
        "data": pd.DataFrame({
            "date": ["2023-01-03", "2023-01-01", "2023-01-04", "2023-01-02"],
            "daily_revenue": [150, 100, 300, 250]
        }),
        "table_name": "daily_sales",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "First, make sure your data is sorted correctly by the date column. Then, use the `.cumsum()` method on the revenue column.",
        "hint_sql": "Use the `SUM()` aggregate function but apply it as a window function using an `OVER()` clause that orders by date.",
        "solution_python": """
# Ensure the dataframe is chronologically sorted first
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

# Calculate running total
df["cumulative_revenue"] = df["daily_revenue"].cumsum()
result = df
""",
        "solution_sql": """
SELECT 
    date, 
    daily_revenue, 
    SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue
FROM daily_sales
ORDER BY date ASC;
""",
        "deep_dive": "Window functions in SQL and the `.cumsum()` method in Pandas process sequential operations effectively. Sorting the dataset is universally the bottleneck here, taking O(N log N) time, while the cumulative calculation itself runs in linear O(N) time. The overall time complexity is therefore O(N log N). Omitting the `ORDER BY` in SQL's `OVER()` clause would compute a total sum instead of a running sum.",
        "big_o_explanation": "Sorting the dataset dominates the cost, taking **O(N log N)** time in both Pandas and SQL. The cumulative calculation itself runs in linear **O(N)** time, making the overall **Time Complexity O(N log N)**. The **Space Complexity is O(N)** since we create and store a new column containing the running sum for every row in the dataset.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Already Sorted Data",
                "scenario": "Let's start with a simplified version. Suppose we have a dataframe containing our daily revenue, and it is already perfectly sorted chronologically. Can you calculate the running total of revenue for each row?",
                "hint": "You can use the `.cumsum()` method directly on the revenue column.",
                "data": pd.DataFrame({
                    "date": ["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04"],
                    "daily_revenue": [100, 250, 150, 300]
                }),
                "evaluation_criteria": [
                    "Knowledge of standard Pandas window/cumulative functions.",
                    "Clean and direct assignment to a new column."
                ],
                "solution_code": """\
df["cumulative_revenue"] = df["daily_revenue"].cumsum()
result = df""",
                "solution_sql": """\
SELECT 
    date, 
    daily_revenue, 
    SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue
FROM daily_sales
ORDER BY date ASC;""",
                "full_explanation": r"""
#### 1. Cumulative Sum Calculation

**`df["cumulative_revenue"] = df["daily_revenue"].cumsum()`**
- `df["cumulative_revenue"]` — targets a new column named `"cumulative_revenue"` on the existing `df` DataFrame so the original `"date"` and `"daily_revenue"` columns remain intact.
- `=` — binds the computed running-total `Series` to that new column, aligned row-by-row via the DataFrame index.
- `df["daily_revenue"]` — selects the `"daily_revenue"` column as a Pandas `Series` in its current pre-sorted chronological order.
- `.cumsum()` — vectorized cumulative-sum method that walks top-to-bottom across the `Series`, outputting at each position the sum of all revenue values from row `0` through the current row in a single `O(N)` pass.

#### 2. Result Assignment

**`result = df`**
- `result` — output variable read by the evaluation harness to compare against `expected_output`.
- `=` — assigns the updated `df` DataFrame (now containing `"date"`, `"daily_revenue"`, and `"cumulative_revenue"`) to `result`.

#### Putting It Together
Because the input `df` is already sorted chronologically (`2023-01-01` -> `100`, `2023-01-02` -> `250`, `2023-01-03` -> `150`, `2023-01-04` -> `300`), calling `df["daily_revenue"].cumsum()` directly accumulates `[100, 100 + 250 = 350, 350 + 150 = 500, 500 + 300 = 800]` into `df["cumulative_revenue"]`. Assigning `df` to `result` returns all 4 rows with their running totals preserved in chronological order.
""",
                "full_explanation_sql": r"""
#### 1. Data Source (`FROM`)

**`FROM daily_sales`**
- `FROM` — specifies the input relation whose rows feed the query.
- `daily_sales` — base table holding one pre-sorted row per calendar day with columns `date` and `daily_revenue`.

#### 2. Projection & Window Calculation (`SELECT` / `OVER`)

**`SELECT`**
- `SELECT` — declares the output columns to project for every row without collapsing table grain.

**`date,`**
- `date` — passes the calendar date column straight through to the output; `,` separates it from the next projected expression.

**`daily_revenue,`**
- `daily_revenue` — retains each day's standalone revenue alongside the running total; `,` separates it from the window expression.

**`SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue`**
- `SUM(daily_revenue)` — aggregate function invoked as a window function (because `OVER (...)` follows it), summing `daily_revenue` over each row's window frame instead of collapsing rows with `GROUP BY`.
- `OVER (...)` — defines the analytical window frame evaluated per row without altering the row count.
- `ORDER BY date ASC` — orders rows chronologically inside the window so the default running frame (`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) accumulates every day from the earliest date up to the current row's date; omitting `ORDER BY` here would return the grand total `800` on every row instead of a running total.
- `AS cumulative_revenue` — aliases the computed window expression to match the expected output column name.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY date ASC;`**
- `ORDER BY date ASC` — guarantees the final returned result set is emitted in ascending chronological order (SQL engines do not promise outer output order solely from a window's internal `ORDER BY`).
- `;` — terminates the SQL statement.

#### Putting It Together
The input table `daily_sales` starts at a grain of 1 row per day (4 rows: `2023-01-01` = `100`, `2023-01-02` = `250`, `2023-01-03` = `150`, `2023-01-04` = `300`). The `SUM(daily_revenue) OVER (ORDER BY date ASC)` window keeps that exact 1-row-per-day grain while computing `[100, 350, 500, 800]` across the ordered frames, and the outer `ORDER BY date ASC` ensures the 4 output rows are returned from `2023-01-01` through `2023-01-04`.
""",
                "expected_output": pd.DataFrame({
                    "date": ["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04"],
                    "daily_revenue": [100, 250, 150, 300],
                    "cumulative_revenue": [100, 350, 500, 800]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Since the data is already sorted chronologically, calculating the cumulative sum only requires a single pass over the rows.\n**Space Complexity:** **O(N)** to store the newly created `cumulative_revenue` column.",
                "follow_up_probes": [
                    "Time Complexity: What is the time complexity of the cumulative sum operation under the hood?",
                    "Alternative Approaches: How would you achieve this if you were iterating with standard Python lists instead of using Pandas?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Out-of-Order Dates",
                "scenario": "In reality, the data pipeline doesn't guarantee the order of the records, and the dates might be loaded as strings in random order. How would you update your logic to ensure the running total is correctly calculated chronologically?",
                "hint": "You will need to cast the date strings to proper datetime objects so they can be sorted reliably before computing the cumulative sum.",
                "data": pd.DataFrame({
                    "date": ["2023-01-03", "2023-01-01", "2023-01-04", "2023-01-02"],
                    "daily_revenue": [150, 100, 300, 250]
                }),
                "evaluation_criteria": [
                    "Ability to safely cast data types in Pandas (`pd.to_datetime`).",
                    "Sorting operations and resetting index if necessary."
                ],
                "solution_code": """\
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)
df["cumulative_revenue"] = df["daily_revenue"].cumsum()
result = df""",
                "solution_sql": """\
SELECT 
    date, 
    daily_revenue, 
    SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue
FROM daily_sales
ORDER BY date ASC;""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["date"] = pd.to_datetime(df["date"])`**
- `df["date"]` — selects the `"date"` column, which arrives as raw date strings (`"2023-01-03"`, `"2023-01-01"`, `"2023-01-04"`, `"2023-01-02"`).
- `pd.to_datetime(...)` — converts every string element into a true Pandas `datetime64[ns]` timestamp so sorting reflects chronological time rather than brittle string ordering (which fails on non-ISO formats like `"1/2/2023"` vs `"1/10/2023"`).
- `df["date"] =` — overwrites the `"date"` column in place with the parsed datetime `Series`.

#### 2. Chronological Sorting & Index Reset

**`df = df.sort_values("date").reset_index(drop=True)`**
- `df.sort_values("date")` — reorders rows in ascending chronological order by the parsed `"date"` column (`ascending=True` by default), ensuring `.cumsum()` accumulates days in true temporal sequence.
- `.reset_index(drop=True)` — replaces the scrambled original row labels (`[1, 3, 0, 2]`) with a clean `0..N-1` `RangeIndex`; `drop=True` discards the old index instead of inserting it as an unwanted extra column named `"index"`.
- `df =` — rebinds `df` to the newly sorted and re-indexed DataFrame because neither method mutates in place by default.

#### 3. Cumulative Sum Calculation

**`df["cumulative_revenue"] = df["daily_revenue"].cumsum()`**
- `df["cumulative_revenue"]` — creates a new column on the sorted `df` DataFrame to hold the running revenue total.
- `=` — assigns the resulting `Series` aligned row-for-row with the reset `0..N-1` index.
- `df["daily_revenue"]` — extracts the now chronologically ordered `"daily_revenue"` `Series`.
- `.cumsum()` — computes the prefix sum at every row in a single linear `O(N)` pass over the sorted values.

#### 4. Result Assignment

**`result = df`**
- `result` — target variable inspected by the grading harness against `expected_output`.
- `= df` — binds the sorted DataFrame containing `"date"` (datetime), `"daily_revenue"`, and `"cumulative_revenue"` to `result`.

#### Putting It Together
The unsorted input (`2023-01-03` = `150`, `2023-01-01` = `100`, `2023-01-04` = `300`, `2023-01-02` = `250`) first has `"date"` parsed into `datetime64[ns]`. Next, `.sort_values("date").reset_index(drop=True)` reorders the rows to `2023-01-01` (`100`), `2023-01-02` (`250`), `2023-01-03` (`150`), `2023-01-04` (`300`) with index `[0, 1, 2, 3]`. Finally, `.cumsum()` produces `[100, 350, 500, 800]` in `df["cumulative_revenue"]`, which is returned via `result`.
""",
                "full_explanation_sql": r"""
#### 1. Data Source (`FROM`)

**`FROM daily_sales`**
- `FROM` — identifies the source table supplying the raw rows.
- `daily_sales` — base table whose rows may be stored in arbitrary physical order (`2023-01-03`, `2023-01-01`, `2023-01-04`, `2023-01-02`).

#### 2. Projection & Window Calculation (`SELECT` / `OVER`)

**`SELECT`**
- `SELECT` — specifies the columns returned for each input row while keeping the 1-row-per-day grain unchanged.

**`date,`**
- `date` — projects the day identifier column; `,` separates it from the next column.

**`daily_revenue,`**
- `daily_revenue` — projects the standalone daily revenue for each date; `,` separates it from the window expression.

**`SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue`**
- `SUM(daily_revenue)` — running-total aggregate evaluated as a window function rather than a collapsing `GROUP BY` aggregate.
- `OVER (...)` — instructs the SQL engine to evaluate `SUM` across a window of rows without reducing the row count.
- `ORDER BY date ASC` — explicitly sorts rows by `date` ascending inside the window before summing, making the cumulative total independent of physical storage order; with `ORDER BY` present, the default window frame (`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) sums from the earliest date through the current row's date.
- `AS cumulative_revenue` — assigns the required output column name `cumulative_revenue`.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY date ASC;`**
- `ORDER BY date ASC` — sorts the final output rows in ascending chronological order so downstream consumers receive a deterministic sequence regardless of query-plan execution order.
- `;` — closes the SQL query.

#### Putting It Together
Raw `daily_sales` enters at a grain of 1 row per day in scrambled order (`2023-01-03`: `150`, `2023-01-01`: `100`, `2023-01-04`: `300`, `2023-01-02`: `250`). Inside `OVER (ORDER BY date ASC)`, the engine orders rows chronologically (`100`, `250`, `150`, `300`) and evaluates the running sum `[100, 350, 500, 800]` while preserving all 4 rows. The outer `ORDER BY date ASC` outputs those 4 rows sorted from `2023-01-01` to `2023-01-04`.
""",
                "expected_output": pd.DataFrame({
                    "date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04"]),
                    "daily_revenue": [100, 250, 150, 300],
                    "cumulative_revenue": [100, 350, 500, 800]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N log N)**. Out-of-order dates necessitate a sorting operation before computing the rolling total. The sort dominates the O(N) cumulative sum step.\n**Space Complexity:** **O(N)** to maintain the sorted structure and append the new cumulative sum column.",
                "follow_up_probes": [
                    "Resetting Index: Why might `reset_index(drop=True)` be a good practice after sorting dataframes in Pandas?",
                    "Performance: What is the computational bottleneck of our solution now?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Multiple Entries Per Day",
                "scenario": "Our system logs multiple transactions over the course of a day, meaning some dates appear more than once. We need the daily cumulative revenue. Modify your logic to group multiple entries on the same day into a single daily total before running the cumulative sum.",
                "hint": "You need an aggregation step (e.g., `groupby().sum()`) on the dates to flatten the data to one row per day before you sort and apply `.cumsum()`.",
                "data": pd.DataFrame({
                    "date": ["2023-01-01", "2023-01-02", "2023-01-02", "2023-01-03"],
                    "daily_revenue": [100, 150, 100, 150]
                }),
                "evaluation_criteria": [
                    "Mastery of SQL-like aggregation patterns in Pandas (`groupby`).",
                    "Handling of DataFrame shapes and indices during analytical pipelines."
                ],
                "solution_code": """\
df["date"] = pd.to_datetime(df["date"])
df = df.groupby("date", as_index=False)["daily_revenue"].sum()
df = df.sort_values("date").reset_index(drop=True)
df["cumulative_revenue"] = df["daily_revenue"].cumsum()
result = df""",
                "solution_sql": """\
WITH DailyTotals AS (
    SELECT 
        date,
        SUM(daily_revenue) AS daily_revenue
    FROM daily_sales
    GROUP BY date
)
SELECT 
    date,
    daily_revenue,
    SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue
FROM DailyTotals
ORDER BY date ASC;""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["date"] = pd.to_datetime(df["date"])`**
- `df["date"]` — accesses the `"date"` string column containing duplicate dates (such as two rows for `"2023-01-02"`).
- `pd.to_datetime(...)` — parses every date string into a standardized `datetime64[ns]` dtype so grouping and chronological sorting operate on true calendar timestamps rather than raw text.
- `df["date"] =` — replaces the `"date"` column with the converted datetime `Series`.

#### 2. Daily Pre-Aggregation (`groupby`)

**`df = df.groupby("date", as_index=False)["daily_revenue"].sum()`**
- `df.groupby("date", as_index=False)` — partitions rows by unique `"date"` values; `as_index=False` keeps `"date"` as a standard column in the resulting DataFrame instead of turning it into the DataFrame index.
- `["daily_revenue"]` — narrows the aggregation to the `"daily_revenue"` column so only revenue is summed per day.
- `.sum()` — collapses multiple intra-day transactions into one daily total row per unique date (turning the two `2023-01-02` entries `150` and `100` into a single `250` row).
- `df =` — reassigns `df` to this flattened, 1-row-per-day DataFrame.

#### 3. Chronological Sorting & Index Reset

**`df = df.sort_values("date").reset_index(drop=True)`**
- `df.sort_values("date")` — explicitly enforces ascending chronological order across the unique daily rows (defensive against any upstream or `groupby(..., sort=False)` ordering differences before running a positional `.cumsum()`).
- `.reset_index(drop=True)` — renumbers the row index cleanly to `0..K-1`, discarding any prior index labels via `drop=True` so no spurious index column is created.
- `df =` — binds the sorted daily DataFrame back to `df`.

#### 4. Cumulative Sum Calculation

**`df["cumulative_revenue"] = df["daily_revenue"].cumsum()`**
- `df["cumulative_revenue"]` — creates the output running-total column on the aggregated daily DataFrame.
- `=` — attaches the computed prefix-sum `Series` aligned to the `0..K-1` index.
- `df["daily_revenue"].cumsum()` — accumulates each unique day's total revenue sequentially from the earliest date through the current date in `O(K)` time.

#### 5. Result Assignment

**`result = df`**
- `result` — output variable evaluated by the test runner.
- `= df` — assigns the 3-row daily DataFrame (`"date"`, `"daily_revenue"`, `"cumulative_revenue"`) to `result`.

#### Putting It Together
The 4 raw transactions (`2023-01-01`: `100`, `2023-01-02`: `150`, `2023-01-02`: `100`, `2023-01-03`: `150`) first have `"date"` converted to `datetime64[ns]`. Next, `groupby("date", as_index=False)["daily_revenue"].sum()` collapses the two `2023-01-02` rows into one daily total of `250`, leaving 3 rows (`100`, `250`, `150`). After `.sort_values("date").reset_index(drop=True)` guarantees chronological order and clean indexing, `.cumsum()` computes `[100, 350, 500]` into `df["cumulative_revenue"]`, which is assigned to `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `DailyTotals` (Daily Pre-Aggregation)

**`WITH DailyTotals AS (`**
- `WITH` — introduces a Common Table Expression (CTE) to cleanly stage grain reduction before applying a window function.
- `DailyTotals` — descriptive name for the intermediate result set holding one aggregated row per calendar day.
- `AS (` — opens the CTE subquery definition.

**`SELECT`**
- `SELECT` — declares the grouped columns emitted by the CTE.

**`date,`**
- `date` — grouping key identifying each unique calendar day; `,` separates it from the aggregate column.

**`SUM(daily_revenue) AS daily_revenue`**
- `SUM(daily_revenue)` — sums all intra-day transaction rows sharing the same `date` into a single daily revenue total.
- `AS daily_revenue` — preserves the column name `daily_revenue` at the daily grain for the outer query.

**`FROM daily_sales`**
- `FROM daily_sales` — reads the raw transaction-level table where a single `date` can appear multiple times.

**`GROUP BY date`**
- `GROUP BY date` — collapses the transaction-level rows into 1 row per distinct `date`, preventing duplicate dates from appearing in the output or creating peer-row ties inside the subsequent window function.

**`)`**
- `)` — closes the `DailyTotals` CTE definition.

#### 2. Outer Projection & Window Calculation (`SELECT` / `OVER`)

**`SELECT`**
- `SELECT` — projects the final daily summary columns from the pre-aggregated CTE.

**`date,`**
- `date` — outputs each unique calendar day; `,` separates it from the next column.

**`daily_revenue,`**
- `daily_revenue` — outputs that day's summed revenue from `DailyTotals`; `,` separates it from the running total expression.

**`SUM(daily_revenue) OVER (ORDER BY date ASC) AS cumulative_revenue`**
- `SUM(daily_revenue)` — window aggregate computing the running sum across the already-collapsed daily totals.
- `OVER (...)` — evaluates the sum over an ordered window frame without collapsing the daily rows further.
- `ORDER BY date ASC` — orders the unique days chronologically so the default frame (`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) sums all daily totals from the first day through the current day.
- `AS cumulative_revenue` — aliases the running total column to `cumulative_revenue`.

#### 3. Outer Source & Final Ordering (`FROM` / `ORDER BY`)

**`FROM DailyTotals`**
- `FROM DailyTotals` — queries the 1-row-per-day CTE rather than raw `daily_sales`.

**`ORDER BY date ASC;`**
- `ORDER BY date ASC` — guarantees the final output rows are returned in ascending chronological order.
- `;` — terminates the SQL statement.

#### Putting It Together
Raw `daily_sales` starts at a transaction grain of 4 rows (`2023-01-01`: `100`, two rows on `2023-01-02`: `150` and `100`, `2023-01-03`: `150`). The `DailyTotals` CTE applies `GROUP BY date` and `SUM(daily_revenue)` to reduce the grain to 1 row per day (3 rows: `2023-01-01` = `100`, `2023-01-02` = `250`, `2023-01-03` = `150`). The outer query preserves that 3-row daily grain while `SUM(daily_revenue) OVER (ORDER BY date ASC)` computes running totals `[100, 350, 500]`, and `ORDER BY date ASC` emits the 3 rows in strict chronological order.
""",
                "expected_output": pd.DataFrame({
                    "date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03"]),
                    "daily_revenue": [100, 250, 150],
                    "cumulative_revenue": [100, 350, 500]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N + K log K)** where *N* is the total number of raw entries and *K* is the number of unique days. Grouping and summing the intra-day duplicates takes O(N) using hash grouping. Sorting those unique days takes O(K log K), and the final cumulative sum takes O(K).\n**Space Complexity:** **O(K)** for the flattened dataframe containing unique days.",
                "follow_up_probes": [
                    "Datetime Grouping: If our dates included time components (`2023-01-01 14:05:00`), how would you group by just the calendar day?",
                    "Missing Days: What if there were days with zero transactions, and we wanted every calendar day represented? How would you fill those gaps?"
                ]
            }
        ]
    }
