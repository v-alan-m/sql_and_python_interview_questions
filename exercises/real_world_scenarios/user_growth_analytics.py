import pandas as pd

def get_exercise():
    base_data = pd.DataFrame({
        "user_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "signup_date": ["2023-01-01", "2023-01-01", "2023-01-02", "2023-01-02", "2023-01-02", "2023-01-03", "2023-01-03", "2023-01-03", "2023-01-03", "2023-01-03"],
        "channel": ["organic", "organic", "paid_ads", "paid_ads", "referral", "social_media", "social_media", "organic", "referral", "paid_ads"],
        "country": ["US", "US", "US", "US", "US", "US", "US", "US", "US", "US"]
    })

    return {
        "levels": ['entry', 'mid'],
        "tags": ['data-modeling', 'window-functions', 'aggregation', 'pipelines', 'sql', 'pandas'],
        "title": "User Growth Analytics Dashboard",
        "subtitle": "Cumulative Aggregation, Window Functions, Dimensional Modeling",
        "description": "A social media platform needs to measure user growth. The product team asks: \"Can you build a data model showing how our user base has grown over time, broken down by acquisition channel?\"",
        "difficulty_level": "entry_to_mid",
        "source_inspiration": "DataLemur (Twitter Histogram, Facebook Active Users) · Meta, Spotify, Netflix",
        "data": base_data,
        "table_name": "raw_signups",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "First use pd.to_datetime on signup_date, then group by the date and count.",
        "hint_sql": "Use the COUNT() window function and GROUP BY signup_date.",
        "solution_python": """\
df["signup_date"] = pd.to_datetime(df["signup_date"])
df = df.groupby("signup_date", as_index=False)["user_id"].count()
df = df.rename(columns={"user_id": "daily_signups"})
df = df.sort_values("signup_date").reset_index(drop=True)
result = df""",
        "solution_sql": """\
SELECT 
    signup_date, 
    COUNT(user_id) AS daily_signups
FROM raw_signups
GROUP BY signup_date
ORDER BY signup_date ASC;""",
        "deep_dive": "Calculations of daily signups involve simple group by aggregations. The cumsum starts building upon this by iterating through the grouped values.",
        "big_o_explanation": "Grouping takes **O(N)** time. Sorting takes **O(K log K)** time where K is the number of unique days.",
        "mcq_questions": [
            {
                "question": "What is the difference between a fact table and a dimension table?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Fact tables store descriptive attributes; dimension tables store measurements", "is_correct": False},
                    {"label": "B", "text": "Fact tables store quantitative measurements; dimension tables store descriptive context", "is_correct": True},
                    {"label": "C", "text": "Both store the same types of data but are partitioned differently", "is_correct": False},
                    {"label": "D", "text": "Dimension tables are always larger than fact tables", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Fact tables store numeric, aggregatable measures (such as signup counts, quantities, or revenue) alongside foreign keys, while dimension tables store the descriptive who/what/when/where context (such as `dim_date` or `dim_channel`).\n"
                    "- **A — Wrong:** This reverses the roles—descriptive attributes belong in dimension tables and numeric measurements belong in fact tables.\n"
                    "- **C — Wrong:** Fact and dimension tables hold fundamentally different data roles, not identical payloads partitioned differently.\n"
                    "- **D — Wrong:** Fact tables record events at fine granularity and are typically orders of magnitude larger in row count than dimension tables."
                )
            },
            {
                "question": "In a star schema, what sits at the center?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "A dimension table", "is_correct": False},
                    {"label": "B", "text": "A staging table", "is_correct": False},
                    {"label": "C", "text": "A fact table", "is_correct": True},
                    {"label": "D", "text": "A bridge table", "is_correct": False}
                ],
                "explanation": (
                    "**Why C is correct:** A star schema centers on a single fact table containing measures and foreign keys, with denormalized dimension tables radiating outward directly from it like points of a star.\n"
                    "- **A — Wrong:** Dimension tables sit on the outer spokes surrounding the hub rather than at the center.\n"
                    "- **B — Wrong:** Staging tables are transient ETL landing areas outside the serving star schema.\n"
                    "- **D — Wrong:** Bridge tables are optional helper tables used specifically to resolve many-to-many relationships, not the central hub of a star schema."
                )
            },
            {
                "question": "When would you use a snowflake schema instead of a star schema?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "When you want faster query performance", "is_correct": False},
                    {"label": "B", "text": "When dimension tables have deeply hierarchical attributes that benefit from normalisation", "is_correct": True},
                    {"label": "C", "text": "When you have a small dataset", "is_correct": False},
                    {"label": "D", "text": "Snowflake schemas are always preferred over star schemas", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Snowflake schemas normalize large, deeply hierarchical dimensions into sub-tables (e.g., `dim_product -> dim_category -> dim_department`) to reduce redundant storage and simplify maintaining shared hierarchy attributes.\n"
                    "- **A — Wrong:** Extra joins across normalized sub-dimensions typically slow analytical queries compared to a flat star schema.\n"
                    "- **C — Wrong:** On small datasets, the storage savings of normalizing dimensions are negligible and do not justify added join complexity.\n"
                    "- **D — Wrong:** Star schemas are generally preferred for BI dashboards and self-service analytics because fewer joins yield simpler, faster queries."
                )
            },
            {
                "question": "What is the 'grain' of a fact table?",
                "stage_number": 4,
                "options": [
                    {"label": "A", "text": "The smallest unit of data stored in each row", "is_correct": True},
                    {"label": "B", "text": "The total number of rows in the table", "is_correct": False},
                    {"label": "C", "text": "The number of dimension tables it connects to", "is_correct": False},
                    {"label": "D", "text": "The compression ratio of the table", "is_correct": False}
                ],
                "explanation": (
                    "**Why A is correct:** Grain defines the exact real-world unit represented by a single row in a fact table (such as one signup count per day per channel), preventing accidental double-counting during joins and aggregations.\n"
                    "- **B — Wrong:** Total row count is table cardinality or volume, which grows over time without changing what one row represents.\n"
                    "- **C — Wrong:** The count of connected dimension tables reflects schema dimensionality, not the level of detail per row.\n"
                    "- **D — Wrong:** Compression ratio is a physical storage metric unrelated to logical dimensional modeling."
                )
            }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Daily Signup Counts",
                "scenario": "To begin modeling our user growth, we first need to know how many new users are joining each day. Calculate the total number of signups per day from the raw_signups data.",
                "hint": "Use GROUP BY signup_date and counting user_id.",
                "data": base_data,
                "evaluation_criteria": [
                    "Ability to use COUNT or size aggregations properly.",
                    "Correct date conversion mapping natively."
                ],
                "solution_code": """\
df["signup_date"] = pd.to_datetime(df["signup_date"])
df = df.groupby("signup_date", as_index=False)["user_id"].count()
df = df.rename(columns={"user_id": "daily_signups"})
df = df.sort_values("signup_date").reset_index(drop=True)
result = df""",
                "solution_sql": """\
SELECT 
    signup_date, 
    COUNT(user_id) AS daily_signups
FROM raw_signups
GROUP BY signup_date
ORDER BY signup_date ASC;""",
                "full_explanation": r"""
#### 1. Date Type Normalization

**`df["signup_date"] = pd.to_datetime(df["signup_date"])`**
- `df["signup_date"] =` — replaces the raw string column `"signup_date"` in `df` with typed timestamps.
- `pd.to_datetime(df["signup_date"])` — parses ISO date strings (`"2023-01-01"`, `"2023-01-02"`, `"2023-01-03"`) into `datetime64[ns]` values so sorting behaves chronologically and the output dtype matches `expected_output`.

#### 2. Grouping & Counting Daily Signups

**`df = df.groupby("signup_date", as_index=False)["user_id"].count()`**
- `df =` — reassigns `df` to the newly aggregated daily-grain DataFrame.
- `df.groupby("signup_date", as_index=False)` — groups raw user signup rows by calendar date while keeping `"signup_date"` as a regular column (`as_index=False`) instead of moving it into the DataFrame index.
- `["user_id"]` — selects the `"user_id"` column inside each date group as the target to count.
- `.count()` — counts non-null `user_id` values in every date group, collapsing individual user rows into daily signup totals.

#### 3. Renaming, Sorting & Assigning Output

**`df = df.rename(columns={"user_id": "daily_signups"})`**
- `df =` — stores the DataFrame with the updated business column name.
- `.rename(columns={"user_id": "daily_signups"})` — renames the aggregated count column from its source name `"user_id"` to the descriptive metric `"daily_signups"`.

**`df = df.sort_values("signup_date").reset_index(drop=True)`**
- `df.sort_values("signup_date")` — guarantees chronological ascending order across dates.
- `.reset_index(drop=True)` — replaces any post-sort index labels with a clean contiguous `0, 1, 2` `RangeIndex` without creating an extra `"index"` column.

**`result = df`**
- `result = df` — exposes the final 3-row daily signup DataFrame to the test harness.

#### Putting It Together
The 10 raw rows in `raw_signups` contain 2 signups on `2023-01-01` (users `1–2`), 3 signups on `2023-01-02` (users `3–5`), and 5 signups on `2023-01-03` (users `6–10`). Converting `signup_date` to `datetime64[ns]`, grouping by date with `count()` on `user_id`, renaming to `daily_signups`, and sorting chronologically produces the 3-row `result` DataFrame: `(2023-01-01, 2)`, `(2023-01-02, 3)`, and `(2023-01-03, 5)`.
""",
                "full_explanation_sql": r"""
#### 1. Source & Daily Grouping (`FROM` / `GROUP BY`)

**`FROM raw_signups`**
- `FROM raw_signups` — reads all 10 user-grain signup records containing `user_id`, `signup_date`, `channel`, and `country`.

**`GROUP BY signup_date`**
- `GROUP BY signup_date` — partitions the 10 individual user rows into 1 group per distinct `signup_date` so aggregates roll up to daily grain.

#### 2. Projection & Aggregation (`SELECT`)

**`SELECT`**
- `SELECT` — declares the output columns returned for each daily group.

**`signup_date,`**
- `signup_date,` — outputs the grouping key identifying each calendar day.

**`COUNT(user_id) AS daily_signups`**
- `COUNT(user_id)` — counts every non-null `user_id` within each `signup_date` bucket (safely ignoring any malformed null user IDs).
- `AS daily_signups` — aliases the aggregated count to the required output column name.

#### 3. Chronological Ordering (`ORDER BY`)

**`ORDER BY signup_date ASC;`**
- `ORDER BY signup_date ASC` — explicitly sorts the daily rows in ascending chronological order from earliest to latest date.
- `;` — terminates the SQL statement.

#### Putting It Together
Starting from 10 user-grain rows in `raw_signups`, `GROUP BY signup_date` collapses the table to 3 daily-grain buckets: `2023-01-01` (2 users), `2023-01-02` (3 users), and `2023-01-03` (5 users). `COUNT(user_id)` computes `daily_signups` for each bucket, and `ORDER BY signup_date ASC` returns the 3 rows in deterministic chronological order.
""",
                "expected_output": pd.DataFrame({
                    "signup_date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03"]),
                    "daily_signups": [2, 3, 5]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)** for processing group iterations per unique row representation.\n**Space Complexity:** **O(K)** for the daily aggregation grouping.",
                "follow_up_probes": [
                    "How might the grain apply if timezone issues are present?",
                    "What happens to days without signups?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Cumulative User Growth",
                "scenario": "Now that we have daily signup counts, we need to show the total size of our user base over time. Calculate the cumulative running total of users day by day.",
                "hint": "Apply cumsum() on the daily signups.",
                "data": base_data,
                "evaluation_criteria": [
                    "Knowledge of cumulative distribution formulas.",
                    "Ability to aggregate properly and sort data to align cumulative calculations incrementally."
                ],
                "solution_code": """\
df["signup_date"] = pd.to_datetime(df["signup_date"])
daily = df.groupby("signup_date", as_index=False)["user_id"].count().rename(columns={"user_id": "daily_signups"})
daily = daily.sort_values("signup_date").reset_index(drop=True)
daily["total_users"] = daily["daily_signups"].cumsum()
result = daily""",
                "solution_sql": """\
WITH DailyCounts AS (
    SELECT 
        signup_date, 
        COUNT(user_id) AS daily_signups
    FROM raw_signups
    GROUP BY signup_date
)
SELECT 
    signup_date, 
    daily_signups,
    SUM(daily_signups) OVER (ORDER BY signup_date ASC) AS total_users
FROM DailyCounts
ORDER BY signup_date ASC;""",
                "full_explanation": r"""
#### 1. Date Parsing & Daily Aggregation

**`df["signup_date"] = pd.to_datetime(df["signup_date"])`**
- `df["signup_date"] =` — converts `"signup_date"` in place to native pandas timestamps.
- `pd.to_datetime(df["signup_date"])` — parses date strings into `datetime64[ns]` so chronological sorting before the cumulative sum is exact and matches `expected_output`.

**`daily = df.groupby("signup_date", as_index=False)["user_id"].count().rename(columns={"user_id": "daily_signups"})`**
- `daily =` — stores the daily-grain summary table in a clearly named DataFrame without overwriting `df`.
- `df.groupby("signup_date", as_index=False)` — groups raw user signups by date while retaining `"signup_date"` as a standard column.
- `["user_id"].count()` — counts non-null `user_id` values per calendar day.
- `.rename(columns={"user_id": "daily_signups"})` — renames the count column from `"user_id"` to `"daily_signups"` inline in the same chain.

#### 2. Chronological Sorting & Cumulative Running Total

**`daily = daily.sort_values("signup_date").reset_index(drop=True)`**
- `daily.sort_values("signup_date")` — sorts rows from earliest date to latest date; this step is critical because `.cumsum()` accumulates strictly in row order.
- `.reset_index(drop=True)` — establishes a clean `0`-based `RangeIndex` (`0, 1, 2`) after sorting.

**`daily["total_users"] = daily["daily_signups"].cumsum()`**
- `daily["total_users"] =` — adds the cumulative user base column to `daily`.
- `daily["daily_signups"]` — selects the chronologically ordered Series of daily signup counts (`[2, 3, 5]`).
- `.cumsum()` — computes the prefix running sum across rows (`2`, `2 + 3 = 5`, `5 + 5 = 10`).

#### 3. Result Assignment

**`result = daily`**
- `result = daily` — assigns the final 3-column DataFrame (`signup_date`, `daily_signups`, `total_users`) expected by the test runner.

#### Putting It Together
The 10 user records in `raw_signups` first aggregate to 3 daily rows: `2023-01-01` (`2`), `2023-01-02` (`3`), and `2023-01-03` (`5`). Sorting chronologically guarantees that `.cumsum()` adds each day onto all prior days, yielding `total_users` values `2`, `5`, and `10` in the final `result` DataFrame.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `DailyCounts` (Daily Pre-Aggregation)

**`WITH DailyCounts AS (`**
- `WITH DailyCounts AS (` — defines a Common Table Expression that first reduces `raw_signups` from user grain to daily grain so the outer window sum runs cleanly over pre-aggregated daily counts.

**`SELECT`**
- `SELECT` — opens the CTE's projection list.

**`signup_date,`**
- `signup_date,` — retains the date grouping key.

**`COUNT(user_id) AS daily_signups`**
- `COUNT(user_id) AS daily_signups` — counts non-null signups per calendar day and names the measure `daily_signups`.

**`FROM raw_signups`**
- `FROM raw_signups` — reads all 10 raw signup rows.

**`GROUP BY signup_date`**
- `GROUP BY signup_date` — collapses user-level rows into 1 row per unique date.

**`)`**
- `)` — closes the `DailyCounts` CTE.

#### 2. Running Total Window Calculation (`SELECT` / `FROM`)

**`SELECT`**
- `SELECT` — opens the final projection over the daily-grain CTE.

**`signup_date,`**
- `signup_date,` — outputs each calendar date.

**`daily_signups,`**
- `daily_signups,` — preserves that day's individual signup count alongside the running total.

**`SUM(daily_signups) OVER (ORDER BY signup_date ASC) AS total_users`**
- `SUM(daily_signups)` — window aggregate computing the running total across rows without collapsing them.
- `OVER (ORDER BY signup_date ASC)` — specifies an ordered, unpartitioned window whose default SQL frame (`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`) sums all daily counts from the very first day up through the current `signup_date` (since dates are unique in `DailyCounts`, `RANGE` and `ROWS` produce identical prefix sums).
- `AS total_users` — aliases the cumulative user count column.

**`FROM DailyCounts`**
- `FROM DailyCounts` — queries the 3-row daily summary produced by the CTE.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY signup_date ASC;`**
- `ORDER BY signup_date ASC` — guarantees the final result set is returned in ascending chronological order even if the query planner reorders rows after window evaluation.
- `;` — terminates the query.

#### Putting It Together
The 10 user-grain rows in `raw_signups` collapse inside `DailyCounts` into 3 daily-grain rows: `(2023-01-01, 2)`, `(2023-01-02, 3)`, and `(2023-01-03, 5)`. The outer `SUM(daily_signups) OVER (ORDER BY signup_date ASC)` preserves that 3-row grain while accumulating the running total (`2 -> 5 -> 10`), returning the chronological growth curve ordered by `signup_date ASC`.
""",
                "expected_output": pd.DataFrame({
                    "signup_date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03"]),
                    "daily_signups": [2, 3, 5],
                    "total_users": [2, 5, 10]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N + K log K)**. Evaluating cumulative sums runs linearly O(K) where the aggregation takes O(N) over raw data length.\n**Space Complexity:** **O(K)** to retain the new resulting dataframe grouping.",
                "follow_up_probes": [
                    "How could this window aggregate behave if there is missing daily data?",
                    "Under the hood, what is the impact of O(K log K) when adding more years of data?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Growth Rate Calculation",
                "scenario": "The product team wants to know if growth is accelerating or flattening. Calculate the day-over-day growth rate percentage for our daily signups.",
                "hint": "Use pct_change() along with filling missing initial zero items handling.",
                "data": base_data,
                "evaluation_criteria": [
                    "Capability of calculating row to row variation logic.",
                    "Using window frames efficiently to check rate changes."
                ],
                "solution_code": """\
df["signup_date"] = pd.to_datetime(df["signup_date"])
daily = df.groupby("signup_date", as_index=False)["user_id"].count().rename(columns={"user_id": "daily_signups"})
daily = daily.sort_values("signup_date").reset_index(drop=True)
daily["growth_rate_pct"] = daily["daily_signups"].pct_change() * 100
daily["growth_rate_pct"] = daily["growth_rate_pct"].fillna(0.0).round(2)
result = daily""",
                "solution_sql": """\
WITH DailyCounts AS (
    SELECT 
        signup_date, 
        COUNT(user_id) AS daily_signups
    FROM raw_signups
    GROUP BY signup_date
)
SELECT 
    signup_date, 
    daily_signups,
    COALESCE(
        ROUND(
            (daily_signups - LAG(daily_signups) OVER (ORDER BY signup_date ASC)) 
            * 100.0 / LAG(daily_signups) OVER (ORDER BY signup_date ASC), 
            2
        ), 
        0.0
    ) AS growth_rate_pct
FROM DailyCounts
ORDER BY signup_date ASC;""",
                "full_explanation": r"""
#### 1. Date Normalization & Daily Pre-Aggregation

**`df["signup_date"] = pd.to_datetime(df["signup_date"])`**
- `df["signup_date"] =` — overwrites the raw date strings with typed `datetime64[ns]` values.
- `pd.to_datetime(df["signup_date"])` — ensures chronological ordering and exact dtype parity with `expected_output`.

**`daily = df.groupby("signup_date", as_index=False)["user_id"].count().rename(columns={"user_id": "daily_signups"})`**
- `daily =` — binds the daily-grain DataFrame.
- `df.groupby("signup_date", as_index=False)` — groups raw user signups by calendar day while keeping `"signup_date"` as a column.
- `["user_id"].count()` — counts non-null `user_id` values per day.
- `.rename(columns={"user_id": "daily_signups"})` — renames the count column to `"daily_signups"`.

**`daily = daily.sort_values("signup_date").reset_index(drop=True)`**
- `daily.sort_values("signup_date")` — orders rows chronologically from earliest to latest day so row-to-row percentage change compares each day strictly against its preceding day.
- `.reset_index(drop=True)` — builds a contiguous `0, 1, 2` `RangeIndex`.

#### 2. Day-over-Day Percentage Growth & Missing-Baseline Handling

**`daily["growth_rate_pct"] = daily["daily_signups"].pct_change() * 100`**
- `daily["growth_rate_pct"] =` — creates the day-over-day growth rate column.
- `daily["daily_signups"].pct_change()` — computes `(current - previous) / previous` for every row; the very first day has no prior row and produces `NaN`.
- `* 100` — scales fractional ratios (e.g., `0.5` and `0.66666...`) into percentages (`50.0` and `66.6666...`).

**`daily["growth_rate_pct"] = daily["growth_rate_pct"].fillna(0.0).round(2)`**
- `daily["growth_rate_pct"] =` — replaces the raw percentage column with its cleaned, rounded version.
- `.fillna(0.0)` — converts the initial day's `NaN` (where no previous day exists) into `0.0` so dashboards and numeric checks never encounter missing values.
- `.round(2)` — rounds repeating decimals (such as `66.666666...`) to 2 decimal places (`66.67`).

#### 3. Result Assignment

**`result = daily`**
- `result = daily` — exposes the final 3-column DataFrame (`signup_date`, `daily_signups`, `growth_rate_pct`) to the test harness.

#### Putting It Together
The 10 raw signup records aggregate to daily counts `2` (`2023-01-01`), `3` (`2023-01-02`), and `5` (`2023-01-03`). Calling `.pct_change() * 100` yields `NaN` on Day 1, `(3 - 2) / 2 * 100 = 50.0` on Day 2, and `(5 - 3) / 3 * 100 = 66.6666...` on Day 3. Applying `.fillna(0.0).round(2)` produces `[0.0, 50.0, 66.67]` in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `DailyCounts` (Daily Pre-Aggregation)

**`WITH DailyCounts AS (`**
- `WITH DailyCounts AS (` — defines a CTE that aggregates individual signups to 1 row per day before applying the `LAG()` window function.

**`SELECT`**
- `SELECT` — opens the CTE's projection list.

**`signup_date,`**
- `signup_date,` — outputs the date grouping key.

**`COUNT(user_id) AS daily_signups`**
- `COUNT(user_id) AS daily_signups` — counts non-null user signups for each day.

**`FROM raw_signups`**
- `FROM raw_signups` — reads all 10 user-grain rows from the source table.

**`GROUP BY signup_date`**
- `GROUP BY signup_date` — collapses rows to daily grain so `LAG()` compares consecutive days rather than consecutive individual users.

**`)`**
- `)` — closes `DailyCounts`.

#### 2. Day-over-Day Growth Rate Projection (`SELECT` / `FROM`)

**`SELECT`**
- `SELECT` — opens the outer projection list.

**`signup_date,`**
- `signup_date,` — outputs each calendar date.

**`daily_signups,`**
- `daily_signups,` — outputs the day's signup count.

**`COALESCE(`**
- `COALESCE(` — wraps the growth calculation to replace `NULL` on the first day (when `LAG()` has no prior row) with a fallback value.

**`ROUND(`**
- `ROUND(` — rounds the computed percentage to 2 decimal places.

**`(daily_signups - LAG(daily_signups) OVER (ORDER BY signup_date ASC))`**
- `daily_signups - ...` — computes the absolute day-over-day signup delta (`current - previous`).
- `LAG(daily_signups) OVER (ORDER BY signup_date ASC)` — window function fetching the prior day's `daily_signups` ordered chronologically; returns `NULL` on the earliest date.

**`* 100.0 / LAG(daily_signups) OVER (ORDER BY signup_date ASC),`**
- `* 100.0` — multiplies by a floating-point literal (`100.0`, not integer `100`) before dividing so SQL performs floating-point division instead of truncating integer quotients to `0`.
- `/ LAG(daily_signups) OVER (ORDER BY signup_date ASC),` — divides the scaled delta by the prior day's count to compute percentage growth (propagating `NULL` on the first row).

**`2`**
- `2` — precision argument passed to `ROUND(...)` keeping two decimal digits.

**`),`**
- `),` — closes `ROUND(...)` and separates it from the `COALESCE` fallback argument.

**`0.0`**
- `0.0` — default floating-point value substituted for `NULL` on the initial date (`2023-01-01`).

**`) AS growth_rate_pct`**
- `) AS growth_rate_pct` — closes `COALESCE(...)` and aliases the resulting metric.

**`FROM DailyCounts`**
- `FROM DailyCounts` — reads the 3 pre-aggregated daily rows.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY signup_date ASC;`**
- `ORDER BY signup_date ASC` — returns the growth series in ascending chronological order.
- `;` — terminates the query.

#### Putting It Together
The 10 user-grain rows in `raw_signups` collapse in `DailyCounts` into 3 daily-grain rows: `(2023-01-01, 2)`, `(2023-01-02, 3)`, and `(2023-01-03, 5)`. In the outer query, `LAG()` evaluates to `NULL` on Jan 1 (turned into `0.0` by `COALESCE`), `(3 - 2) * 100.0 / 2 = 50.0` on Jan 2, and `(5 - 3) * 100.0 / 3 = 66.666...` rounded to `66.67` on Jan 3. The final output preserves the 3-row daily grain sorted chronologically by `signup_date ASC`.
""",
                "expected_output": pd.DataFrame({
                    "signup_date": pd.to_datetime(["2023-01-01", "2023-01-02", "2023-01-03"]),
                    "daily_signups": [2, 3, 5],
                    "growth_rate_pct": [0.0, 50.0, 66.67]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N + K log K)** because grouping sorting is taking O(K log K).\n**Space Complexity:** **O(K)** storing one grouped object.",
                "follow_up_probes": [
                    "How would a rolling average instead help smoothing variance compared to day over day?"
                ]
            },
            {
                "stage_number": 4,
                "title": "Channel-Segmented Growth",
                "scenario": "Finally, we want to see which acquisition channels are driving the most long-term growth. Calculate the cumulative running total of users, broken down by both date and channel.",
                "hint": "Group by multiple columns, calculate running sum with cumulative distributions grouping per individual sub group partition.",
                "data": base_data,
                "evaluation_criteria": [
                    "Grouping aggregations among partitioned frames separately.",
                    "Correct matching dimensional hierarchies avoiding global cumsums."
                ],
                "solution_code": """\
df["signup_date"] = pd.to_datetime(df["signup_date"])
channel_daily = df.groupby(["signup_date", "channel"], as_index=False)["user_id"].count().rename(columns={"user_id": "daily_signups"})
channel_daily = channel_daily.sort_values(["channel", "signup_date"]).reset_index(drop=True)
channel_daily["channel_total_users"] = channel_daily.groupby("channel")["daily_signups"].cumsum()
result = channel_daily.sort_values(["signup_date", "channel"]).reset_index(drop=True)""",
                "solution_sql": """\
WITH DailyChannelCounts AS (
    SELECT 
        signup_date,
        channel,
        COUNT(user_id) AS daily_signups
    FROM raw_signups
    GROUP BY signup_date, channel
)
SELECT 
    signup_date,
    channel,
    daily_signups,
    SUM(daily_signups) OVER (PARTITION BY channel ORDER BY signup_date ASC) AS channel_total_users
FROM DailyChannelCounts
ORDER BY signup_date ASC, channel ASC;""",
                "full_explanation": r"""
#### 1. Date Normalization & Daily-Channel Aggregation

**`df["signup_date"] = pd.to_datetime(df["signup_date"])`**
- `df["signup_date"] =` — converts `"signup_date"` strings into native pandas timestamps in place.
- `pd.to_datetime(df["signup_date"])` — ensures chronological sorting works properly and output types match `expected_output`.

**`channel_daily = df.groupby(["signup_date", "channel"], as_index=False)["user_id"].count().rename(columns={"user_id": "daily_signups"})`**
- `channel_daily =` — binds the aggregated DataFrame at `(signup_date, channel)` grain.
- `df.groupby(["signup_date", "channel"], as_index=False)` — groups raw user signups by both calendar date and acquisition channel while keeping both keys as regular columns.
- `["user_id"].count()` — counts non-null `user_id` values within each `(date, channel)` slice.
- `.rename(columns={"user_id": "daily_signups"})` — renames the count column to `"daily_signups"`.

#### 2. Partition-Aligned Sorting & Per-Channel Cumulative Sum

**`channel_daily = channel_daily.sort_values(["channel", "signup_date"]).reset_index(drop=True)`**
- `channel_daily.sort_values(["channel", "signup_date"])` — sorts first by `"channel"` and then chronologically by `"signup_date"` inside each channel so that every channel's timeline is strictly increasing before cumulative summation.
- `.reset_index(drop=True)` — resets the index to a contiguous `0..6` `RangeIndex`.

**`channel_daily["channel_total_users"] = channel_daily.groupby("channel")["daily_signups"].cumsum()`**
- `channel_daily["channel_total_users"] =` — adds the per-channel running total column.
- `channel_daily.groupby("channel")` — partitions the cumulative sum by acquisition channel so totals reset cleanly for each channel instead of bleeding across channels globally.
- `["daily_signups"].cumsum()` — accumulates daily signups chronologically within each channel partition (`organic`: `2 -> 3`, `paid_ads`: `2 -> 3`, `referral`: `1 -> 2`, `social_media`: `2`).

#### 3. Final Presentation Ordering

**`result = channel_daily.sort_values(["signup_date", "channel"]).reset_index(drop=True)`**
- `result =` — assigns the verified output DataFrame for the test harness.
- `channel_daily.sort_values(["signup_date", "channel"])` — re-sorts the final output chronologically by `"signup_date"` first and alphabetically by `"channel"` second (matching dashboard reporting order) after the per-channel running sums are already locked in.
- `.reset_index(drop=True)` — assigns a clean `0..6` `RangeIndex` to the final sorted table.

#### Putting It Together
The 10 raw user records collapse into 7 `(signup_date, channel)` rows across 4 channels (`organic`, `paid_ads`, `referral`, `social_media`). Sorting by `["channel", "signup_date"]` and running a grouped `.cumsum()` accumulates `organic` from `2` (Jan 1) to `3` (Jan 3), `paid_ads` from `2` (Jan 2) to `3` (Jan 3), `referral` from `1` (Jan 2) to `2` (Jan 3), and `social_media` at `2` (Jan 3). Finally, re-sorting by `["signup_date", "channel"]` returns all 7 rows in clean chronological reporting order in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `DailyChannelCounts` (Daily-Channel Pre-Aggregation)

**`WITH DailyChannelCounts AS (`**
- `WITH DailyChannelCounts AS (` — introduces a CTE that aggregates `raw_signups` down to `(signup_date, channel)` grain before running the partitioned cumulative window sum.

**`SELECT`**
- `SELECT` — opens the CTE's projection list.

**`signup_date,`**
- `signup_date,` — outputs the date grouping key.

**`channel,`**
- `channel,` — outputs the acquisition channel grouping key.

**`COUNT(user_id) AS daily_signups`**
- `COUNT(user_id) AS daily_signups` — counts non-null user signups for each `(signup_date, channel)` combination.

**`FROM raw_signups`**
- `FROM raw_signups` — reads all 10 user-grain signup rows.

**`GROUP BY signup_date, channel`**
- `GROUP BY signup_date, channel` — collapses individual user rows to 1 row per active `(date, channel)` pair (yielding 7 rows from the 10 raw users).

**`)`**
- `)` — closes the `DailyChannelCounts` CTE.

#### 2. Partitioned Running Total (`SELECT` / `FROM`)

**`SELECT`**
- `SELECT` — opens the final projection over `DailyChannelCounts`.

**`signup_date,`**
- `signup_date,` — outputs the calendar date.

**`channel,`**
- `channel,` — outputs the acquisition channel name.

**`daily_signups,`**
- `daily_signups,` — keeps that day's channel-specific signup count alongside its cumulative total.

**`SUM(daily_signups) OVER (PARTITION BY channel ORDER BY signup_date ASC) AS channel_total_users`**
- `SUM(daily_signups)` — window sum computing a running total without collapsing rows.
- `OVER (PARTITION BY channel ...)` — isolates the running sum independently per `channel` so each acquisition channel starts from `0` and never includes signups from other channels.
- `ORDER BY signup_date ASC` — accumulates rows in ascending chronological order within each channel partition (default frame `UNBOUNDED PRECEDING` through `CURRENT ROW`).
- `AS channel_total_users` — aliases the per-channel cumulative user total.

**`FROM DailyChannelCounts`**
- `FROM DailyChannelCounts` — reads the 7 pre-aggregated `(date, channel)` rows.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY signup_date ASC, channel ASC;`**
- `ORDER BY signup_date ASC, channel ASC` — orders the returned rows chronologically by date first and alphabetically by channel second, overriding the internal partition sort order used by the window function.
- `;` — terminates the SQL query.

#### Putting It Together
The 10 user-grain rows in `raw_signups` collapse in `DailyChannelCounts` to 7 rows at `(signup_date, channel)` grain. The window `SUM(daily_signups) OVER (PARTITION BY channel ORDER BY signup_date ASC)` preserves those 7 rows while independently accumulating each channel over time: `organic` (`2` on Jan 1 -> `3` on Jan 3), `paid_ads` (`2` on Jan 2 -> `3` on Jan 3), `referral` (`1` on Jan 2 -> `2` on Jan 3), and `social_media` (`2` on Jan 3). Finally, `ORDER BY signup_date ASC, channel ASC` presents all 7 rows in deterministic chronological-then-alphabetical order.
""",
                "expected_output": pd.DataFrame({
                    "signup_date": pd.to_datetime([
                        "2023-01-01", "2023-01-02", "2023-01-02", 
                        "2023-01-03", "2023-01-03", "2023-01-03", "2023-01-03"
                    ]),
                    "channel": [
                        "organic", "paid_ads", "referral", 
                        "organic", "paid_ads", "referral", "social_media"
                    ],
                    "daily_signups": [2, 2, 1, 1, 1, 1, 2],
                    "channel_total_users": [2, 2, 1, 3, 3, 2, 2]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N + C log C)** where C relates closely representing combinatorial daily and segment records per dimensions.\n**Space Complexity:** **O(C)** creating individual segmentations dimensions values.",
                "follow_up_probes": [
                    "How are partitioning and indexing affecting query processing when data scales into millions of combinations?",
                    "If dimensional arrays explode in scale, how could memory bounds exceed expectations compared to grouped sums?"
                ]
            }
        ]
    }
