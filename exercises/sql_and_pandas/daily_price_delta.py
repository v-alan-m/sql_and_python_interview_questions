import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['window-functions', 'lag-lead', 'time-series', 'sql', 'pandas'],
        "title": "Daily Price Delta",
        "subtitle": "Window Functions, Pandas Aggregation",
        "description": "Calculate the difference in closing price between the current day and the previous day for a given stock.",
        "data": pd.DataFrame({
            "date": ["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04"],
            "ticker": ["AAPL", "AAPL", "AAPL", "AAPL"],
            "close_price": [150.0, 155.0, 153.0, 158.0]
        }),
        "table_name": "stock_prices",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Ensure the data is sorted by date. Then use the `.shift()` method on the 'close_price' column to get the previous day's price and subtract it from the current day's price.",
        "hint_sql": "Use the `LAG()` window function to retrieve the close price from the previous row, ordered by date. Then calculate the difference.",
        "solution_python": """
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(by=["ticker", "date"]).reset_index(drop=True)

df["price_delta"] = df["close_price"] - df.groupby("ticker")["close_price"].shift(1)
result = df
""",
        "solution_sql": """
SELECT 
    date,
    ticker,
    close_price,
    close_price - LAG(close_price, 1) OVER (PARTITION BY ticker ORDER BY date ASC) AS price_delta
FROM stock_prices
ORDER BY ticker, date ASC;
""",
        "deep_dive": "The `LAG()` function in SQL and `.shift()` method in Pandas allow for accessing data from previous rows without needing complex joins. Both operations run in O(N) time after the required O(N log N) sorting step.",
        "big_o_explanation": "To correctly compute closing price differences, the data must first be grouped/partitioned by ticker and then sorted by date. The sorting step dictates the overall **Time Complexity of O(N log N)**. The sliding window difference operations leveraging Pandas `.shift()` or SQL `LAG()` execute linearly in **O(N)** time. The **Space Complexity is O(N)** to store the new delta column values.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Single Stock, Pre-Sorted",
                "scenario": "Let's start simple. You have a dataset of a single stock (AAPL) where the rows are already ordered by date. Can you calculate the `price_delta` — the difference between the current day's closing price and the previous day's closing price?",
                "hint": "Python: Use the `.shift(1)` method on the 'close_price' column to get the previous row's value. SQL: Use the `LAG()` window function over an `ORDER BY` clause to peak at the previous row.",
                "data": pd.DataFrame({
                    "date": ["2023-01-01", "2023-01-02", "2023-01-03"],
                    "ticker": ["AAPL", "AAPL", "AAPL"],
                    "close_price": [150.0, 155.0, 153.0]
                }),
                "evaluation_criteria": [
                    "Window functions/row traversal in SQL (`LAG`).",
                    "Basic row shifting in Python (`.shift()`).",
                    "Handling of the first day (which will naturally evaluate to `NaN`/`NULL` since there is no previous day)."
                ],
                "solution_code": """\
df["date"] = pd.to_datetime(df["date"])
df["price_delta"] = df["close_price"] - df["close_price"].shift(1)
result = df
""",
                "solution_sql": """\
SELECT 
    date,
    ticker,
    close_price,
    close_price - LAG(close_price, 1) OVER (ORDER BY date ASC) AS price_delta
FROM stock_prices
ORDER BY date ASC;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["date"] = pd.to_datetime(df["date"])`**
- `df["date"]` — selects the `"date"` string column (`"2023-01-01"`, `"2023-01-02"`, `"2023-01-03"`).
- `pd.to_datetime(...)` — converts the date strings into `datetime64[ns]` timestamps so the output schema matches `expected_output` and supports reliable temporal operations.
- `df["date"] =` — overwrites the `"date"` column in place with the parsed datetime `Series`.

#### 2. Row-Shifted Price Delta Calculation

**`df["price_delta"] = df["close_price"] - df["close_price"].shift(1)`**
- `df["price_delta"]` — creates a new column on `df` to store the day-over-day closing price change.
- `=` — assigns the vectorized difference `Series` back onto `df`.
- `df["close_price"]` — current day's closing price `Series` (`[150.0, 155.0, 153.0]`).
- `-` — element-wise Pandas subtraction aligning both `Series` by row index (any arithmetic involving `NaN` cleanly yields `NaN`).
- `df["close_price"].shift(1)` — shifts the `"close_price"` values downward by `1` row so position `i` holds row `i - 1`'s closing price (`[NaN, 150.0, 155.0]`); because there is no prior day before row `0`, position `0` becomes `NaN`.

#### 3. Result Assignment

**`result = df`**
- `result` — variable checked by the grading harness against `expected_output`.
- `= df` — assigns the enriched DataFrame (`"date"`, `"ticker"`, `"close_price"`, `"price_delta"`) to `result`.

#### Putting It Together
The pre-sorted `AAPL` input rows (`2023-01-01`: `150.0`, `2023-01-02`: `155.0`, `2023-01-03`: `153.0`) first have `"date"` parsed to `datetime64[ns]`. Calling `df["close_price"].shift(1)` produces `[NaN, 150.0, 155.0]`, and subtracting that from `[150.0, 155.0, 153.0]` yields `[NaN, 5.0, -2.0]` in `df["price_delta"]`. Assigning `df` to `result` returns all 3 rows with the exact daily price deltas.
""",
                "full_explanation_sql": r"""
#### 1. Data Source (`FROM`)

**`FROM stock_prices`**
- `FROM` — specifies the input table queried for closing prices.
- `stock_prices` — single-ticker (`AAPL`) table at a grain of 1 row per trading day with columns `date`, `ticker`, and `close_price`.

#### 2. Projection & Lag Window Calculation (`SELECT` / `OVER`)

**`SELECT`**
- `SELECT` — defines the columns emitted for every row while preserving the input row count.

**`date,`**
- `date` — passes the trading date through to the result; `,` separates it from the next column.

**`ticker,`**
- `ticker` — passes the stock symbol (`'AAPL'`) through to the result; `,` separates it from the next column.

**`close_price,`**
- `close_price` — retains the current day's closing price alongside the computed delta; `,` separates it from the window expression.

**`close_price - LAG(close_price, 1) OVER (ORDER BY date ASC) AS price_delta`**
- `close_price -` — subtracts the previous row's price from the current row's closing price (in SQL, subtracting `NULL` yields `NULL`, which is the right result for the very first day).
- `LAG(close_price, 1)` — window offset function retrieving the value of `close_price` from `1` row earlier in the window order (returning `NULL` when no preceding row exists).
- `OVER (ORDER BY date ASC)` — defines the chronological ordering across the entire single-stock table so `LAG(..., 1)` always looks at the immediately preceding trading date.
- `AS price_delta` — names the calculated difference column `price_delta`.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY date ASC;`**
- `ORDER BY date ASC` — enforces deterministic ascending date order on the returned rows rather than relying on the window's internal sort.
- `;` — ends the SQL statement.

#### Putting It Together
`stock_prices` enters at a grain of 1 row per day for `AAPL` (3 rows: `2023-01-01` = `150.0`, `2023-01-02` = `155.0`, `2023-01-03` = `153.0`). `LAG(close_price, 1) OVER (ORDER BY date ASC)` looks back one day per row without changing the 3-row grain, yielding prior prices `[NULL, 150.0, 155.0]` and deltas `[NULL, 5.0, -2.0]`. The outer `ORDER BY date ASC` returns those 3 rows in chronological order.
""",
                "expected_output": pd.DataFrame({
                    "date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03"]),
                    "ticker": ["AAPL", "AAPL", "AAPL"],
                    "close_price": [150.0, 155.0, 153.0],
                    "price_delta": [float('nan'), 5.0, -2.0]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. With the data already sorted by date, tracking the difference simply requires a single pass comparing current versus previous row elements.\n**Space Complexity:** **O(N)** to create the array/column holding the calculated deltas.",
                "follow_up_probes": [
                    "What is the value of `price_delta` on the very first day?",
                    "What would happen if the dates were not consecutive?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Multiple Stocks",
                "scenario": "Now we're tracking multiple stocks in the same table, though the rows are still pre-sorted by ticker and date. How do you ensure you only calculate the price difference within the same stock, so Apple's price isn't compared to Microsoft's?",
                "hint": "Python: Combine `.groupby(\"ticker\")` with `.shift(1)`. SQL: Add a `PARTITION BY` clause to your window function.",
                "data": pd.DataFrame({
                    "date": ["2023-01-01", "2023-01-02", "2023-01-01", "2023-01-02"],
                    "ticker": ["AAPL", "AAPL", "MSFT", "MSFT"],
                    "close_price": [150.0, 155.0, 250.0, 255.0]
                }),
                "evaluation_criteria": [
                    "Understanding grouped operations / partitioning.",
                    "Ensuring values do not 'bleed over' between groups when shifting rows."
                ],
                "solution_code": """\
df["date"] = pd.to_datetime(df["date"])
df["price_delta"] = df["close_price"] - df.groupby("ticker")["close_price"].shift(1)
result = df
""",
                "solution_sql": """\
SELECT 
    date,
    ticker,
    close_price,
    close_price - LAG(close_price, 1) OVER (PARTITION BY ticker ORDER BY date ASC) AS price_delta
FROM stock_prices
ORDER BY ticker, date ASC;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["date"] = pd.to_datetime(df["date"])`**
- `df["date"]` — selects the `"date"` string column across all stocks in the table.
- `pd.to_datetime(...)` — casts date strings into `datetime64[ns]` values to match `expected_output` and preserve proper date semantics.
- `df["date"] =` — stores the converted datetime `Series` back into `"date"`.

#### 2. Per-Ticker Shifted Price Delta

**`df["price_delta"] = df["close_price"] - df.groupby("ticker")["close_price"].shift(1)`**
- `df["price_delta"]` — adds the `"price_delta"` output column to `df`.
- `=` — binds the computed per-stock difference `Series` to that column.
- `df["close_price"]` — current row's closing price across all rows (`[150.0, 155.0, 250.0, 255.0]`).
- `-` — performs index-aligned subtraction between each stock's current closing price and its own prior day's closing price.
- `df.groupby("ticker")` — splits the DataFrame logically into isolated stock buckets (`"AAPL"` and `"MSFT"`) so row shifts never cross ticker boundaries (preventing `MSFT`'s first day `250.0` from subtracting `AAPL`'s last day `155.0`).
- `["close_price"]` — selects only the `"close_price"` `Series` inside each ticker group.
- `.shift(1)` — shifts values down by `1` row independently within each ticker group while preserving the original DataFrame index (`[NaN, 150.0, NaN, 250.0]`), ensuring the first day of every stock yields `NaN`.

#### 3. Result Assignment

**`result = df`**
- `result` — output variable inspected by the evaluation harness.
- `= df` — assigns the 4-row DataFrame containing `"date"`, `"ticker"`, `"close_price"`, and `"price_delta"` to `result`.

#### Putting It Together
The pre-sorted multi-stock input has two `AAPL` rows (`150.0`, `155.0`) followed by two `MSFT` rows (`250.0`, `255.0`). After `pd.to_datetime` converts `"date"`, `df.groupby("ticker")["close_price"].shift(1)` shifts each stock independently to `[NaN, 150.0]` for `AAPL` and `[NaN, 250.0]` for `MSFT`. Subtracting from `df["close_price"]` produces `[NaN, 5.0, NaN, 5.0]` in `df["price_delta"]`, with zero bleed-over between tickers, and `result = df` returns the completed DataFrame.
""",
                "full_explanation_sql": r"""
#### 1. Data Source (`FROM`)

**`FROM stock_prices`**
- `FROM` — names the input table providing stock closing prices.
- `stock_prices` — multi-ticker table at a grain of 1 row per `(ticker, date)` containing both `'AAPL'` and `'MSFT'` rows.

#### 2. Projection & Partitioned Lag Window (`SELECT` / `OVER`)

**`SELECT`**
- `SELECT` — projects the output columns for every row without collapsing the `(ticker, date)` grain.

**`date,`**
- `date` — retains the trading date column; `,` separates it from the next column.

**`ticker,`**
- `ticker` — retains the stock symbol identifying which partition each row belongs to; `,` separates it from the next column.

**`close_price,`**
- `close_price` — outputs the current day's closing price; `,` separates it from the calculated delta expression.

**`close_price - LAG(close_price, 1) OVER (PARTITION BY ticker ORDER BY date ASC) AS price_delta`**
- `close_price -` — subtracts the previous trading day's closing price of the same stock from the current day's closing price (yielding `NULL` on each stock's first day).
- `LAG(close_price, 1)` — fetches `close_price` from `1` row prior within the active partition, returning `NULL` at the start of every partition.
- `OVER (...)` — configures the window boundaries and ordering per row.
- `PARTITION BY ticker` — resets the window for each distinct `ticker` (`'AAPL'` vs `'MSFT'`), stopping `MSFT`'s `2023-01-01` row (`250.0`) from incorrectly pulling `AAPL`'s `2023-01-02` price (`155.0`).
- `ORDER BY date ASC` — orders rows chronologically inside each ticker partition so `LAG(..., 1)` always references that stock's prior trading day.
- `AS price_delta` — aliases the computed difference to `price_delta`.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY ticker, date ASC;`**
- `ORDER BY ticker, date ASC` — sorts final rows alphabetically by `ticker` (default `ASC`) and then chronologically by `date ASC`, guaranteeing deterministic multi-stock presentation order.
- `;` — terminates the SQL query.

#### Putting It Together
`stock_prices` starts at a grain of 1 row per `(ticker, date)` across 4 rows (`AAPL`: `150.0`, `155.0`; `MSFT`: `250.0`, `255.0`). `PARTITION BY ticker ORDER BY date ASC` splits the window into two isolated 2-row partitions, so `LAG(close_price, 1)` returns `[NULL, 150.0]` for `AAPL` and `[NULL, 250.0]` for `MSFT`. Subtracting from `close_price` preserves the 4-row grain with `price_delta` values `[NULL, 5.0, NULL, 5.0]`, returned in `(ticker, date)` order by the outer `ORDER BY`.
""",
                "expected_output": pd.DataFrame({
                    "date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-01", "2023-01-02"]),
                    "ticker": ["AAPL", "AAPL", "MSFT", "MSFT"],
                    "close_price": [150.0, 155.0, 250.0, 255.0],
                    "price_delta": [float('nan'), 5.0, float('nan'), 5.0]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Grouping in Pandas (`groupby`) and partitioning in SQL (`PARTITION BY`) generally use hash maps to map inputs to groups linearly. Since internal order within the groups is already properly preserved, no sorting overhead is added.\n**Space Complexity:** **O(N)** to hold the results of the window shift outputs.",
                "follow_up_probes": [
                    "How does `groupby` combined with `.shift()` behave internally in Pandas?",
                    "Without `PARTITION BY` in SQL, what erroneous calculation would appear on row 3?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Unsorted Data",
                "scenario": "Real-world data is rarely pristine. Your incoming data source has changed and now rows can arrive in any order. Modify your code to calculate the correct daily delta regardless of the input order, returning the results ordered by ticker then date.",
                "hint": "Python: Sort the dataframe by ticker and date before performing the shift calculation. SQL: The window function's `ORDER BY` handles the sequence *for the calculation*, but you must also ensure the final output is sorted.",
                "data": pd.DataFrame({
                    "date": ["2023-01-02", "2023-01-01", "2023-01-03", "2023-01-01", "2023-01-02"],
                    "ticker": ["AAPL", "AAPL", "AAPL", "MSFT", "MSFT"],
                    "close_price": [155.0, 150.0, 153.0, 250.0, 255.0]
                }),
                "evaluation_criteria": [
                    "Identifying implicit assumptions (data sorting).",
                    "State management and reassigning variables cleanly in Python.",
                    "Understanding the difference between `ORDER BY` inside an `OVER` clause vs the main query `ORDER BY` in SQL."
                ],
                "solution_code": """\
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(by=["ticker", "date"]).reset_index(drop=True)
df["price_delta"] = df["close_price"] - df.groupby("ticker")["close_price"].shift(1)
result = df
""",
                "solution_sql": """\
SELECT 
    date,
    ticker,
    close_price,
    close_price - LAG(close_price, 1) OVER (PARTITION BY ticker ORDER BY date ASC) AS price_delta
FROM stock_prices
ORDER BY ticker, date ASC;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["date"] = pd.to_datetime(df["date"])`**
- `df["date"]` — targets the raw string `"date"` column arriving out of chronological order (`"2023-01-02"`, `"2023-01-01"`, `"2023-01-03"`, `"2023-01-01"`, `"2023-01-02"`).
- `pd.to_datetime(...)` — converts date strings into `datetime64[ns]` timestamps so sorting orders dates chronologically rather than lexicographically.
- `df["date"] =` — overwrites the `"date"` column with the parsed datetime `Series`.

#### 2. Multi-Key Sorting & Index Reset

**`df = df.sort_values(by=["ticker", "date"]).reset_index(drop=True)`**
- `df.sort_values(by=["ticker", "date"])` — sorts rows first alphabetically by `"ticker"` and then chronologically by `"date"` (both ascending by default); sorting before `.shift(1)` is mandatory because `.shift(1)` operates purely on positional row order within each group.
- `by=["ticker", "date"]` — list of sort keys establishing primary grouping order (`"ticker"`) and secondary temporal order (`"date"`), also matching the required final output order.
- `.reset_index(drop=True)` — replaces the scrambled original row indices (`[1, 0, 2, 3, 4]`) with a fresh `0..N-1` `RangeIndex`; `drop=True` prevents the old index from being inserted as a column.
- `df =` — reassigns the sorted, cleanly indexed DataFrame back to `df`.

#### 3. Per-Ticker Shifted Price Delta

**`df["price_delta"] = df["close_price"] - df.groupby("ticker")["close_price"].shift(1)`**
- `df["price_delta"]` — creates the `"price_delta"` output column on the sorted DataFrame.
- `=` — attaches the resulting day-over-day delta `Series` to `df`.
- `df["close_price"]` — current day's closing price in sorted `(ticker, date)` order (`[150.0, 155.0, 153.0, 250.0, 255.0]`).
- `-` — subtracts the prior day's closing price element-wise, yielding `NaN` wherever the shifted value is `NaN`.
- `df.groupby("ticker")["close_price"].shift(1)` — groups rows by `"ticker"`, isolates `"close_price"`, and shifts each ticker's prices down by `1` row independently (`[NaN, 150.0, 155.0, NaN, 250.0]`), ensuring `MSFT`'s first date never compares against `AAPL`'s final date.

#### 4. Result Assignment

**`result = df`**
- `result` — variable checked by the grading harness against `expected_output`.
- `= df` — assigns the sorted 5-row DataFrame with `"price_delta"` to `result`.

#### Putting It Together
The unsorted 5-row input (`AAPL` on `Jan 2`: `155.0`, `Jan 1`: `150.0`, `Jan 3`: `153.0`; `MSFT` on `Jan 1`: `250.0`, `Jan 2`: `255.0`) first converts `"date"` to `datetime64[ns]`. Then `sort_values(by=["ticker", "date"]).reset_index(drop=True)` places `AAPL` into `[150.0, 155.0, 153.0]` and `MSFT` into `[250.0, 255.0]` with index `0..4`. Calling `df.groupby("ticker")["close_price"].shift(1)` produces `[NaN, 150.0, 155.0, NaN, 250.0]`, and subtracting from `df["close_price"]` yields `[NaN, 5.0, -2.0, NaN, 5.0]` in `df["price_delta"]`, returned via `result`.
""",
                "full_explanation_sql": r"""
#### 1. Data Source (`FROM`)

**`FROM stock_prices`**
- `FROM` — names the input table holding unsorted closing price records.
- `stock_prices` — base table at a grain of 1 row per `(ticker, date)` arriving in arbitrary physical order (`AAPL` `Jan 2`, `AAPL` `Jan 1`, `AAPL` `Jan 3`, `MSFT` `Jan 1`, `MSFT` `Jan 2`).

#### 2. Projection & Partitioned Lag Window (`SELECT` / `OVER`)

**`SELECT`**
- `SELECT` — selects the final output columns while maintaining the exact 5-row input grain.

**`date,`**
- `date` — passes the trading date through to the output; `,` separates it from the next column.

**`ticker,`**
- `ticker` — passes the stock symbol through to the output; `,` separates it from the next column.

**`close_price,`**
- `close_price` — retains the current day's closing price; `,` separates it from the window calculation.

**`close_price - LAG(close_price, 1) OVER (PARTITION BY ticker ORDER BY date ASC) AS price_delta`**
- `close_price -` — subtracts the prior trading day's closing price from the current day's closing price (evaluating to `NULL` on the earliest date of each ticker).
- `LAG(close_price, 1)` — retrieves `close_price` from `1` row earlier inside the sorted partition, returning `NULL` for the first row of each stock.
- `OVER (...)` — defines how the window partitions and sorts rows before evaluating `LAG`.
- `PARTITION BY ticker` — isolates `'AAPL'` and `'MSFT'` into separate windows so shifting never crosses between stocks.
- `ORDER BY date ASC` — sorts each ticker's unsorted rows chronologically strictly for the `LAG` calculation so `Jan 2` always looks back to `Jan 1` even when `Jan 2` appeared first in the table.
- `AS price_delta` — names the output difference column `price_delta`.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY ticker, date ASC;`**
- `ORDER BY ticker, date ASC` — explicitly orders the final returned result set by `ticker` (ascending) and then `date ASC`; unlike the `ORDER BY` inside `OVER (...)` (which only controls window evaluation), this outer `ORDER BY` guarantees the caller receives rows sorted by ticker and date.
- `;` — closes the SQL statement.

#### Putting It Together
Unordered `stock_prices` enters at a grain of 1 row per `(ticker, date)` across 5 rows. Inside `OVER (PARTITION BY ticker ORDER BY date ASC)`, the engine partitions rows into `'AAPL'` (sorted `Jan 1`: `150.0`, `Jan 2`: `155.0`, `Jan 3`: `153.0`) and `'MSFT'` (sorted `Jan 1`: `250.0`, `Jan 2`: `255.0`), producing `LAG` values `[NULL, 150.0, 155.0]` and `[NULL, 250.0]` and `price_delta` values `[NULL, 5.0, -2.0]` and `[NULL, 5.0]`. The outer `ORDER BY ticker, date ASC` emits all 5 rows at the unchanged `(ticker, date)` grain in deterministic ticker-then-date order.
""",
                "expected_output": pd.DataFrame({
                    "date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-01", "2023-01-02"]),
                    "ticker": ["AAPL", "AAPL", "AAPL", "MSFT", "MSFT"],
                    "close_price": [150.0, 155.0, 153.0, 250.0, 255.0],
                    "price_delta": [float('nan'), 5.0, -2.0, float('nan'), 5.0]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N log N)**. Real-world unsorted data mandates a sorting protocol before applying row shifts, thereby elevating the algorithmic complexity due to the sort.\n**Space Complexity:** **O(N)** to persist the sorted dataset structure alongside the new delta column.",
                "follow_up_probes": [
                    "What is the time complexity of your sorting step?",
                    "If we had millions of stocks, how would sorting impact memory and performance?"
                ]
            }
        ]
    }
