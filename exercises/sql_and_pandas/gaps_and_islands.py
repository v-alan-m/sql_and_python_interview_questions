import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['gaps-and-islands', 'window-functions', 'cte', 'sessionization', 'sql', 'pandas'],
        "title": "Gaps and Islands",
        "subtitle": "Window Functions, GROUP BY, Common Table Expressions (CTEs), Pandas Aggregation",
        "description": "The 'Gaps and Islands' problem involves grouping sequential dates or numbers together into 'islands' and treating non-sequential breaks as 'gaps'. Given a sequence of dates where a user was active, find the start and end date for each continuous streak of activity.",
        "data": pd.DataFrame({
            "user_id": [1, 1, 1, 1, 1, 2, 2],
            "active_date": [
                "2023-01-01", "2023-01-02", "2023-01-03", 
                "2023-01-06", "2023-01-07", 
                "2023-02-01", "2023-02-05"
            ]
        }),
        "table_name": "user_activity",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Calculate the difference in days between the current row and the previous row using `.diff()`. Where the difference is > 1 day, it marks the start of a new island. Assign a cumulative ID to group by.",
        "hint_sql": "Use the `ROW_NUMBER()` trick: subtract the row number (as integer days) from the date. Sequential dates will yield the same 'baseline' date, which can then be used to `GROUP BY`.",
        "solution_python": """
df["active_date"] = pd.to_datetime(df["active_date"])

# Ensure data is sorted
df = df.sort_values(by=["user_id", "active_date"])

# 1. Calculate difference between current date and previous date per user
df["date_diff"] = df.groupby("user_id")["active_date"].diff().dt.days

# 2. A new island starts when the difference is greater than 1, or it's the first row (NaN)
df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())

# 3. Create an island ID using cumsum (True evaluates to 1, False to 0)
df["island_id"] = df.groupby("user_id")["is_new_island"].cumsum()

# 4. Group by user and island ID to find the start and end of the streak
result = df.groupby(["user_id", "island_id"]).agg(
    streak_start=("active_date", "min"),
    streak_end=("active_date", "max"),
    streak_duration_days=("active_date", "count")
).reset_index().drop(columns=["island_id"])
""",
        "solution_sql": """
-- The Classic ROW_NUMBER() grouping trick
WITH NumberedDates AS (
    SELECT 
        user_id,
        active_date,
        -- Generate sequential numbers (1, 2, 3...)
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY active_date) as rn
    FROM user_activity
),
GroupedIslands AS (
    SELECT 
        user_id,
        active_date,
        -- Subtracting the integers creates a constant 'anchor' date for sequences!
        -- E.g., Jan 2 - 2 days = Dec 31. Jan 3 - 3 days = Dec 31.
        -- Jan 6 - 4 days = Jan 2 (New anchor!)
        CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor
    FROM NumberedDates
)
SELECT 
    user_id,
    MIN(active_date) as streak_start,
    MAX(active_date) as streak_end,
    COUNT(active_date) as streak_duration_days
FROM GroupedIslands
GROUP BY user_id, island_anchor
ORDER BY user_id, streak_start;
""",
        "deep_dive": "The Gaps and Islands problem tests advanced window function capability. The SQL 'Row Number subtraction' trick is extremely elegant for sequential integers or standard dates (assuming a daily grain). The Python approach utilizing `diff()` inside a `groupby()` and checking for thresholds before applying a `cumsum()` is highly versatile and works for varying date grains (like seconds) where sequences might be defined by custom time thresholds rather than strict +1 day increments.",
        "big_o_explanation": "Identifying sequences broadly relies on initial sorting operations to ensure correct chronology before parsing contiguous gaps. The dominant operation is sorting by user/date yielding a **Time Complexity of O(N log N)**. Subsequent differential (`.diff()`) and cumulative grouping operations traverse the dataset linearly yielding **O(N)**. **Space Complexity resolves to O(N)** corresponding to the intermediate boolean flags, CTE groups, and integer ID arrays generated.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Identify Consecutive Dates (Single User)",
                "scenario": "Given a sorted list of active dates for a *single user*, identify continuous streaks of activity. Return the `user_id`, start date, end date, and duration in days for each continuous streak.",
                "hint": "Calculate the difference in days between the current and previous date. Differences > 1 day indicate the start of a new streak.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 1, 1, 1],
                    "active_date": ["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-06", "2023-01-07"]
                }),
                "evaluation_criteria": [
                    "Understanding of how to isolate continuous sequences using difference calculations or window functions.",
                    "Ability to generate a cumulative grouping ID for sequences.",
                    "Basic aggregation logic to extract min, max, and count."
                ],
                "solution_code": """\
df["active_date"] = pd.to_datetime(df["active_date"])

# 1. Calculate difference between current date and previous date
df["date_diff"] = df["active_date"].diff().dt.days

# 2. A new island starts when difference > 1, or it's the first row
df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())

# 3. Create an island ID using cumsum
df["island_id"] = df["is_new_island"].cumsum()

# 4. Group by user and island ID to find streak properties
result = df.groupby(["user_id", "island_id"]).agg(
    streak_start=("active_date", "min"),
    streak_end=("active_date", "max"),
    streak_duration_days=("active_date", "count")
).reset_index().drop(columns=["island_id"])""",
                "solution_sql": """\
WITH NumberedDates AS (
    SELECT 
        user_id,
        active_date,
        ROW_NUMBER() OVER (ORDER BY active_date) as rn
    FROM user_activity
),
GroupedIslands AS (
    SELECT 
        user_id,
        active_date,
        CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor
    FROM NumberedDates
)
SELECT 
    user_id,
    MIN(active_date) as streak_start,
    MAX(active_date) as streak_end,
    COUNT(active_date) as streak_duration_days
FROM GroupedIslands
GROUP BY user_id, island_anchor
ORDER BY streak_start;""",
                "full_explanation": r"""
#### 1. Datetime Type Conversion

**`df["active_date"] = pd.to_datetime(df["active_date"])`**
- `df["active_date"] =` — overwrites the `"active_date"` column in `df` with parsed datetime objects so date arithmetic and `min`/`max` aggregations return native timestamps.
- `pd.to_datetime(...)` — converts ISO date strings (such as `"2023-01-01"`) into `datetime64[ns]` values, enabling `.diff()` to compute calendar intervals.
- `df["active_date"]` — selects the raw string Series of activity dates.

#### 2. Day-Over-Day Difference Calculation

**`df["date_diff"] = df["active_date"].diff().dt.days`**
- `df["date_diff"] =` — stores the integer day gap between each row and the immediately preceding row in a new helper column.
- `df["active_date"].diff()` — subtracts row `i - 1` from row `i` across the sorted single-user Series, producing `Timedelta` values (with `NaT` on row `0`, since there is no prior date).
- `.dt` — Pandas datetime/timedelta accessor exposing calendar properties on a `Timedelta` Series.
- `.days` — extracts the whole-day integer count (`1.0` for consecutive days, `3.0` for a 2-day gap, with `NaT` converted to `NaN`) so gaps can be compared directly against integer `1`.

#### 3. Island Boundary Flagging & Cumulative Streak IDs

**`df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())`**
- `df["is_new_island"] =` — creates a boolean Series marking `True` on every row that opens a new consecutive streak.
- `(df["date_diff"] > 1)` — flags any row separated from the previous date by more than 1 calendar day (a gap breaking continuity); parentheses are mandatory because bitwise `|` binds tighter than `>`.
- `|` — Pandas element-wise logical OR combining two boolean Series (Python's `or` raises `ValueError` on Series).
- `(df["date_diff"].isna())` — flags row `0` (whose `date_diff` is `NaN`) as `True` so the very first streak starts at island `1` instead of `0`.

**`df["island_id"] = df["is_new_island"].cumsum()`**
- `df["island_id"] =` — assigns an integer streak identifier to every row.
- `df["is_new_island"].cumsum()` — takes a running total treating `True` as `1` and `False` as `0`, incrementing the ID each time a new island starts while holding the ID constant across consecutive `+1 day` rows.

#### 4. Streak Aggregation & Cleanup

**`result = df.groupby(["user_id", "island_id"]).agg(`**
- `result =` — binds the final streak summary DataFrame to `result`.
- `df.groupby(["user_id", "island_id"])` — groups all rows belonging to the same user and consecutive streak together.
- `.agg(` — opens a Pandas named-aggregation call computing multiple summary columns in one pass.

**`streak_start=("active_date", "min"),`**
- `streak_start=` — names the output column holding the first date of each island.
- `("active_date", "min")` — named-aggregation tuple applying `"min"` to `"active_date"` inside each island; trailing comma separates arguments.

**`streak_end=("active_date", "max"),`**
- `streak_end=` — names the output column holding the final date of each island.
- `("active_date", "max")` — applies `"max"` to `"active_date"` to capture where the consecutive streak ended.

**`streak_duration_days=("active_date", "count")`**
- `streak_duration_days=` — names the output column measuring streak length in active days.
- `("active_date", "count")` — counts rows in each consecutive island (valid because dates are unique and consecutive per island).

**`).reset_index().drop(columns=["island_id"])`**
- `)` — closes `.agg(...)`.
- `.reset_index()` — converts the `("user_id", "island_id")` MultiIndex back into regular columns so `"user_id"` appears as a standard column.
- `.drop(columns=["island_id"])` — removes the temporary internal grouping ID column, leaving only the four target columns.

#### Putting It Together
For user `1`'s 5 sorted dates (`2023-01-01`, `01-02`, `01-03`, `01-06`, `01-07`), `.diff().dt.days` produces `[NaN, 1.0, 1.0, 3.0, 1.0]`. The boundary flag marks `[True, False, False, True, False]`, and `.cumsum()` generates `island_id` `[1, 1, 1, 2, 2]`. Grouping by `["user_id", "island_id"]` collapses the 5 daily rows into 2 streak rows: `2023-01-01` to `2023-01-03` (`3` days) and `2023-01-06` to `2023-01-07` (`2` days), drops `"island_id"`, and assigns the 2-row DataFrame to `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `NumberedDates` (Sequential Row Numbering)

**`WITH NumberedDates AS (`**
- `WITH` — opens the CTE pipeline staging intermediate transformations cleanly.
- `NumberedDates` — first CTE assigning a gap-free `1, 2, 3...` counter to each ordered date.
- `AS (` — opens the CTE query block.

**`SELECT`**
- `SELECT` — projects the user, activity date, and sequential row counter.

**`user_id,`**
- `user_id` — carries the single user's ID through to downstream CTEs.

**`active_date,`**
- `active_date` — preserves each active calendar date for both anchor subtraction and final `MIN`/`MAX` aggregation.

**`ROW_NUMBER() OVER (ORDER BY active_date) as rn`**
- `ROW_NUMBER()` — assigns consecutive integers (`1, 2, 3, 4, 5`) with no gaps.
- `OVER (ORDER BY active_date)` — orders all rows chronologically before numbering (no `PARTITION BY` is needed here because Stage 1 contains only one user).
- `as rn` — aliases the sequence integer for use in the subtraction trick next.

**`FROM user_activity`**
- `FROM user_activity` — reads all 5 single-user daily rows from the source table.

**`),`**
- `),` — closes `NumberedDates` and separates it from the next CTE.

#### 2. CTE: `GroupedIslands` (Constant Anchor Date Trick)

**`GroupedIslands AS (`**
- `GroupedIslands` — second CTE deriving a shared `island_anchor` date for every streak of consecutive days.
- `AS (` — opens the CTE definition.

**`SELECT`**
- `SELECT` — emits `user_id`, `active_date`, and the computed grouping anchor.

**`user_id,`**
- `user_id` — forwards the user identifier to the final grouping query.

**`active_date,`**
- `active_date` — forwards the date so the outer query can compute streak start, end, and length.

**`CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor`**
- `CAST(active_date AS DATE)` — explicitly converts `active_date` to a SQL `DATE` so interval subtraction behaves consistently across engines (e.g., DuckDB/Postgres).
- `-` — subtracts the row-number offset from the date: when dates advance by `+1 day` and `rn` advances by `+1`, the two increments cancel out, yielding an identical baseline date for every day in the same streak.
- `CAST(rn AS INTEGER) * INTERVAL 1 DAY` — converts integer `rn` into an explicit day interval (`rn` days) that can be subtracted from a `DATE`.
- `as island_anchor` — aliases the resulting constant baseline date used as the island grouping key.

**`FROM NumberedDates`**
- `FROM NumberedDates` — reads the 5 sequentially numbered rows from the first CTE.

**`)`**
- `)` — closes the `GroupedIslands` CTE.

#### 3. Final Aggregation & Ordering (`SELECT` / `FROM` / `GROUP BY` / `ORDER BY`)

**`SELECT`**
- `SELECT` — defines the 4-column streak summary output.

**`user_id,`**
- `user_id` — emits the user ID for each streak row.

**`MIN(active_date) as streak_start,`**
- `MIN(active_date)` — finds the earliest date inside each constant `island_anchor` bucket; `as streak_start` labels it cleanly.

**`MAX(active_date) as streak_end,`**
- `MAX(active_date)` — finds the latest date inside each island; `as streak_end` labels the streak's closing date.

**`COUNT(active_date) as streak_duration_days`**
- `COUNT(active_date)` — counts how many active days belong to the island; `as streak_duration_days` labels the duration column.

**`FROM GroupedIslands`**
- `FROM GroupedIslands` — reads the 5 anchor-tagged daily rows.

**`GROUP BY user_id, island_anchor`**
- `GROUP BY user_id, island_anchor` — collapses all consecutive dates sharing the same constant anchor into one row per streak (while keeping `island_anchor` out of `SELECT`).

**`ORDER BY streak_start;`**
- `ORDER BY streak_start` — sorts streaks chronologically by their starting date; `;` terminates the query.

#### Putting It Together
`user_activity` starts at 5 daily rows for user `1` (`Jan 1, 2, 3, 6, 7`). `NumberedDates` preserves the 5-row grain while attaching `rn` `1` through `5`. `GroupedIslands` subtracts `rn` days: `Jan 1 - 1d`, `Jan 2 - 2d`, and `Jan 3 - 3d` all produce `2022-12-31`, while after the 2-day gap, `Jan 6 - 4d` and `Jan 7 - 5d` both produce `2023-01-02`. Grouping by `(user_id, island_anchor)` reduces the grain from 5 daily rows to 2 streak rows (`Jan 1`–`Jan 3`, duration `3`; `Jan 6`–`Jan 7`, duration `2`), ordered chronologically by `streak_start`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 1],
                    "streak_start": pd.to_datetime(["2023-01-01", "2023-01-06"]),
                    "streak_end": pd.to_datetime(["2023-01-03", "2023-01-07"]),
                    "streak_duration_days": [3, 2]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Because the data originates entirely sorted sequentially, parsing sequence diffs, assigning consecutive labels, and aggregating the grouped boundaries process iteratively in a linear pipeline.\n**Space Complexity:** **O(N)** for temporarily persisting the diff gaps and island grouping identifiers prior to final reduction.",
                "follow_up_probes": [
                    "What if the differences were calculated in hours instead of days? How would your threshold logic change?",
                    "Explain exactly how subtracting an auto-incrementing ROW_NUMBER from a sequential date outputs a constant value."
                ]
            },
            {
                "stage_number": 2,
                "title": "Multiple Users",
                "scenario": "The platform has grown! Now the data contains activity for *multiple users*. Modify your logic to find the streaks independently for each user.",
                "hint": "A naive diff() or cumsum() across the entire dataframe will blend users together. Group by user_id before applying these operations.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 1, 1, 1, 2, 2, 2],
                    "active_date": [
                        "2023-01-01", "2023-01-02", "2023-01-03", 
                        "2023-01-06", "2023-01-07", 
                        "2023-01-01", "2023-01-03", "2023-01-04"
                    ]
                }),
                "evaluation_criteria": [
                    "Correct use of independent grouping scopes for operations that track 'previous state' (like diffs).",
                    "Translating cross-sectional operations into partitioned ones."
                ],
                "solution_code": """\
df["active_date"] = pd.to_datetime(df["active_date"])

# 1. Group by user before calculating diff
df["date_diff"] = df.groupby("user_id")["active_date"].diff().dt.days

# 2. Island flag
df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())

# 3. Group by user before cumsum
df["island_id"] = df.groupby("user_id")["is_new_island"].cumsum()

# 4. Group by user and island ID
result = df.groupby(["user_id", "island_id"]).agg(
    streak_start=("active_date", "min"),
    streak_end=("active_date", "max"),
    streak_duration_days=("active_date", "count")
).reset_index().drop(columns=["island_id"])""",
                "solution_sql": """\
WITH NumberedDates AS (
    SELECT 
        user_id,
        active_date,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY active_date) as rn
    FROM user_activity
),
GroupedIslands AS (
    SELECT 
        user_id,
        active_date,
        CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor
    FROM NumberedDates
)
SELECT 
    user_id,
    MIN(active_date) as streak_start,
    MAX(active_date) as streak_end,
    COUNT(active_date) as streak_duration_days
FROM GroupedIslands
GROUP BY user_id, island_anchor
ORDER BY user_id, streak_start;""",
                "full_explanation": r"""
#### 1. Datetime Type Conversion

**`df["active_date"] = pd.to_datetime(df["active_date"])`**
- `df["active_date"] =` — replaces the raw `"active_date"` string column in `df` with parsed `datetime64[ns]` values.
- `pd.to_datetime(...)` — parses ISO date strings into true calendar timestamps so day differences and `min`/`max` reductions behave accurately.
- `df["active_date"]` — selects the `"active_date"` Series from `df`.

#### 2. Per-User Day Difference Calculation

**`df["date_diff"] = df.groupby("user_id")["active_date"].diff().dt.days`**
- `df["date_diff"] =` — stores the number of days elapsed since the same user's previous active date.
- `df.groupby("user_id")["active_date"]` — isolates `"active_date"` calculations inside each user's partition so user `2`'s first row (`2023-01-01`) never subtracts user `1`'s last row (`2023-01-07`, which would produce a bogus `-6` diff and fail to start a new island).
- `.diff()` — computes row-over-row `Timedelta` differences strictly within each user group, emitting `NaT` on every user's first row.
- `.dt.days` — extracts integer day deltas from the `Timedelta` Series (converting `NaT` to `NaN`).

#### 3. Island Boundary Flagging & Per-User Cumulative IDs

**`df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())`**
- `df["is_new_island"] =` — creates a boolean marker identifying the start of every streak across all users.
- `(df["date_diff"] > 1)` — evaluates `True` whenever a user skips at least one calendar day between consecutive active dates; parentheses ensure `>` evaluates before `|`.
- `|` — element-wise bitwise OR over Pandas boolean Series.
- `(df["date_diff"].isna())` — evaluates `True` on every user's very first row (where grouped `.diff()` emitted `NaN`), starting each user's first streak reliably.

**`df["island_id"] = df.groupby("user_id")["is_new_island"].cumsum()`**
- `df["island_id"] =` — records an independent 1-based streak ID per user.
- `df.groupby("user_id")["is_new_island"]` — partitions the boolean flags by user so streak IDs restart at `1` for each user rather than running continuously across the whole table.
- `.cumsum()` — sums `True` as `1` and `False` as `0` within each user partition, keeping consecutive `+1 day` rows under the same `island_id`.

#### 4. Streak Aggregation & Cleanup

**`result = df.groupby(["user_id", "island_id"]).agg(`**
- `result =` — binds the final multi-user streak summary DataFrame to `result`.
- `df.groupby(["user_id", "island_id"])` — buckets all consecutive dates belonging to each `(user_id, island_id)` streak together (sorted ascending by `user_id`, then `island_id`).
- `.agg(` — initiates named aggregations across each streak bucket.

**`streak_start=("active_date", "min"),`**
- `streak_start=("active_date", "min")` — computes the earliest `"active_date"` in the streak and names the resulting column `"streak_start"`.

**`streak_end=("active_date", "max"),`**
- `streak_end=("active_date", "max")` — computes the latest `"active_date"` in the streak (for a 1-day streak, `streak_start == streak_end`) and names it `"streak_end"`.

**`streak_duration_days=("active_date", "count")`**
- `streak_duration_days=("active_date", "count")` — counts the active days in each streak and names the column `"streak_duration_days"`.

**`).reset_index().drop(columns=["island_id"])`**
- `)` — closes `.agg(...)`.
- `.reset_index()` — moves `"user_id"` and `"island_id"` from the grouped MultiIndex back into regular columns.
- `.drop(columns=["island_id"])` — strips the internal `"island_id"` helper column to match the required 4-column schema.

#### Putting It Together
The 8 sorted rows span two users: user `1` (`Jan 1, 2, 3, 6, 7`) gets grouped `date_diff` `[NaN, 1.0, 1.0, 3.0, 1.0]` and `island_id` `[1, 1, 1, 2, 2]`, while user `2` (`Jan 1, 3, 4`) gets grouped `date_diff` `[NaN, 2.0, 1.0]` and `island_id` `[1, 2, 2]` without bleeding across user `1`'s last row. Grouping by `["user_id", "island_id"]` produces 4 streak rows — user `1` (`Jan 1`–`Jan 3` for `3` days, `Jan 6`–`Jan 7` for `2` days) and user `2` (`Jan 1`–`Jan 1` for `1` day, `Jan 3`–`Jan 4` for `2` days) — drops `"island_id"`, and stores the result in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `NumberedDates` (Per-User Sequential Numbering)

**`WITH NumberedDates AS (`**
- `WITH` — starts a CTE pipeline to isolate window numbering from date subtraction and final aggregation.
- `NumberedDates` — CTE name for rows annotated with per-user sequential row numbers.
- `AS (` — opens the CTE body.

**`SELECT`**
- `SELECT` — projects user ID, activity date, and the partitioned sequence number.

**`user_id,`**
- `user_id` — preserves the user identifier on each row.

**`active_date,`**
- `active_date` — preserves each active calendar date.

**`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY active_date) as rn`**
- `ROW_NUMBER()` — generates gapless sequential integers (`1, 2, 3...`).
- `OVER (...)` — defines the window scope.
- `PARTITION BY user_id` — resets `rn` back to `1` independently for every user so one user's date history never shifts another user's anchor calculation.
- `ORDER BY active_date` — sorts each user's active dates chronologically ascending so consecutive dates align with consecutive `rn` values.
- `as rn` — names the sequence column for the anchor subtraction step.

**`FROM user_activity`**
- `FROM user_activity` — reads all 8 multi-user activity rows from the source table.

**`),`**
- `),` — closes `NumberedDates` and introduces the next CTE.

#### 2. CTE: `GroupedIslands` (Per-User Constant Anchor Date)

**`GroupedIslands AS (`**
- `GroupedIslands` — second CTE converting consecutive dates into a constant baseline date per streak.
- `AS (` — opens the CTE subquery.

**`SELECT`**
- `SELECT` — emits `user_id`, `active_date`, and `island_anchor`.

**`user_id,`**
- `user_id` — carries the user key forward so identical anchors belonging to different users stay separate during `GROUP BY`.

**`active_date,`**
- `active_date` — carries the raw date forward for final `MIN`, `MAX`, and `COUNT` summaries.

**`CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor`**
- `CAST(active_date AS DATE)` — ensures `active_date` is typed as a SQL `DATE` before interval arithmetic.
- `-` — subtracts `rn` days from `active_date`; consecutive dates (`+1 day`) and consecutive row numbers (`+1`) cancel each other out, yielding a constant baseline date for the entire streak and jumping forward whenever a gap occurs.
- `CAST(rn AS INTEGER) * INTERVAL 1 DAY` — turns the integer row number into an explicit multi-day `INTERVAL`.
- `as island_anchor` — aliases the constant streak key.

**`FROM NumberedDates`**
- `FROM NumberedDates` — reads the 8 numbered rows from the first CTE.

**`)`**
- `)` — closes `GroupedIslands`.

#### 3. Final Aggregation & Ordering (`SELECT` / `FROM` / `GROUP BY` / `ORDER BY`)

**`SELECT`**
- `SELECT` — projects the final 4-column streak schema.

**`user_id,`**
- `user_id` — identifies which user owns each streak.

**`MIN(active_date) as streak_start,`**
- `MIN(active_date) as streak_start` — computes the first day of each streak.

**`MAX(active_date) as streak_end,`**
- `MAX(active_date) as streak_end` — computes the last day of each streak (equal to `streak_start` for single-day streaks like user `2`'s `2023-01-01`).

**`COUNT(active_date) as streak_duration_days`**
- `COUNT(active_date) as streak_duration_days` — counts active days inside the streak.

**`FROM GroupedIslands`**
- `FROM GroupedIslands` — reads the 8 anchor-tagged rows.

**`GROUP BY user_id, island_anchor`**
- `GROUP BY user_id, island_anchor` — groups by both `user_id` and `island_anchor` so two different users who happen to share the same anchor date (`2022-12-31`) remain distinct streaks.

**`ORDER BY user_id, streak_start;`**
- `ORDER BY user_id, streak_start` — sorts output rows deterministically by user ascending and then chronologically by streak start; `;` terminates the statement.

#### Putting It Together
`user_activity` begins at 8 user-day rows (5 for user `1`, 3 for user `2`). `NumberedDates` preserves the 8-row grain while assigning `rn` `1..5` to user `1` and `1..3` to user `2`. `GroupedIslands` computes `island_anchor`: user `1` gets `2022-12-31` (`Jan 1–3`) and `2023-01-02` (`Jan 6–7`), while user `2` gets `2022-12-31` (`Jan 1`) and `2023-01-01` (`Jan 3–4`). `GROUP BY user_id, island_anchor` collapses those 8 rows into 4 streak rows (2 per user) without merging users `1` and `2`'s shared `2022-12-31` anchor, and `ORDER BY user_id, streak_start` returns them in deterministic order.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 1, 2, 2],
                    "streak_start": pd.to_datetime(["2023-01-01", "2023-01-06", "2023-01-01", "2023-01-03"]),
                    "streak_end": pd.to_datetime(["2023-01-03", "2023-01-07", "2023-01-01", "2023-01-04"]),
                    "streak_duration_days": [3, 2, 1, 2]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Transitioning to cross-sectional partitions introduces negligible hash mapping overhead (already accounted for structurally), enabling the window boundary scans to stay bounded within an overarching linear curve natively.\n**Space Complexity:** **O(N)** as the flag/ID column tracking requirements continue traversing proportionally identically alongside raw input volumes.",
                "follow_up_probes": [
                    "What if a user only logs in once and never again? How does your code represent a '1-day streak'?",
                    "In Python, how do groupby().diff() and groupby().cumsum() scale with millions of users?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Out-of-Order Dates and Duplicates",
                "scenario": "Upstream systems sometimes emit duplicate logs, and events can arrive out of order. Before building islands, you must ensure the data is properly deduplicated and sorted.",
                "hint": "Use drop_duplicates() and sort_values() before any difference calculations, or SELECT DISTINCT in a SQL CTE.",
                "data": pd.DataFrame({
                    "user_id": [2, 1, 1, 2, 1, 2, 1, 1, 2, 1],
                    "active_date": [
                        "2023-01-03", "2023-01-03", "2023-01-01", 
                        "2023-01-04", "2023-01-02", "2023-01-01", 
                        "2023-01-06", "2023-01-07", "2023-01-03",
                        "2023-01-01"
                    ]
                }),
                "evaluation_criteria": [
                    "Defensive engineering: never trusting chronological data to arrive perfectly sorted or unique.",
                    "Understanding of CTE architecture in SQL to prepare standard datasets before window function execution."
                ],
                "solution_code": """\
df["active_date"] = pd.to_datetime(df["active_date"])

# 0. Deduplicate and order dates
df = df.drop_duplicates(subset=["user_id", "active_date"])
df = df.sort_values(by=["user_id", "active_date"])

# 1. Group by user before calculating diff
df["date_diff"] = df.groupby("user_id")["active_date"].diff().dt.days

# 2. Island flag
df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())

# 3. Group by user before cumsum
df["island_id"] = df.groupby("user_id")["is_new_island"].cumsum()

# 4. Group by user and island ID
result = df.groupby(["user_id", "island_id"]).agg(
    streak_start=("active_date", "min"),
    streak_end=("active_date", "max"),
    streak_duration_days=("active_date", "count")
).reset_index().drop(columns=["island_id"])""",
                "solution_sql": """\
WITH DistinctActivity AS (
    SELECT DISTINCT user_id, active_date
    FROM user_activity
),
NumberedDates AS (
    SELECT 
        user_id,
        active_date,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY active_date) as rn
    FROM DistinctActivity
),
GroupedIslands AS (
    SELECT 
        user_id,
        active_date,
        CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor
    FROM NumberedDates
)
SELECT 
    user_id,
    MIN(active_date) as streak_start,
    MAX(active_date) as streak_end,
    COUNT(active_date) as streak_duration_days
FROM GroupedIslands
GROUP BY user_id, island_anchor
ORDER BY user_id, streak_start;""",
                "full_explanation": r"""
#### 1. Datetime Type Conversion

**`df["active_date"] = pd.to_datetime(df["active_date"])`**
- `df["active_date"] =` — converts the `"active_date"` column in `df` from raw strings to `datetime64[ns]` values in place.
- `pd.to_datetime(...)` — parses ISO date strings before deduplication and sorting so equality checks, chronological ordering, and `.diff()` operate on native timestamps.
- `df["active_date"]` — selects the input Series of activity dates.

#### 2. Defensive Deduplication & Chronological Sorting

**`df = df.drop_duplicates(subset=["user_id", "active_date"])`**
- `df =` — rebinds `df` to the deduplicated DataFrame.
- `df.drop_duplicates(subset=["user_id", "active_date"])` — removes duplicate `(user_id, active_date)` log emissions; without this step, duplicate dates yield `date_diff == 0` and silently inflate `streak_duration_days` when counting rows per island.

**`df = df.sort_values(by=["user_id", "active_date"])`**
- `df =` — replaces `df` with the chronologically ordered copy.
- `df.sort_values(by=["user_id", "active_date"])` — sorts rows ascending by `"user_id"` and then `"active_date"` so out-of-order arrivals are placed in exact calendar order before computing day deltas (preventing negative or artificially large diffs that would shatter valid streaks).

#### 3. Per-User Day Difference, Boundary Flags & Island IDs

**`df["date_diff"] = df.groupby("user_id")["active_date"].diff().dt.days`**
- `df["date_diff"] =` — stores day deltas between consecutive unique dates per user.
- `df.groupby("user_id")["active_date"]` — partitions date comparisons per user so the boundary between user `1` and user `2` never mixes dates across users.
- `.diff()` — subtracts each user's previous date from the current date, producing `Timedelta` values (`NaT` on each user's first row).
- `.dt.days` — extracts integer day differences (`NaN` for `NaT`) so comparisons against integer `1` work directly.

**`df["is_new_island"] = (df["date_diff"] > 1) | (df["date_diff"].isna())`**
- `df["is_new_island"] =` — records a boolean flag marking `True` on every row that begins a new streak.
- `(df["date_diff"] > 1)` — flags any gap of 2 or more days between consecutive active dates; parentheses protect operator precedence against `|`.
- `|` — element-wise Pandas logical OR over boolean Series.
- `(df["date_diff"].isna())` — flags each user's first row (where `date_diff` is `NaN`) so every user begins at island `1`.

**`df["island_id"] = df.groupby("user_id")["is_new_island"].cumsum()`**
- `df["island_id"] =` — assigns a sequential per-user streak identifier.
- `df.groupby("user_id")["is_new_island"]` — keeps cumulative counting scoped strictly within each user partition.
- `.cumsum()` — sums `True` as `1` and `False` as `0`, incrementing only on streak boundaries and staying constant across consecutive `+1 day` rows.

#### 4. Streak Aggregation & Cleanup

**`result = df.groupby(["user_id", "island_id"]).agg(`**
- `result =` — binds the final streak DataFrame to `result`.
- `df.groupby(["user_id", "island_id"])` — groups every consecutive streak per user into one bucket.
- `.agg(` — opens a named-aggregation specification computing start, end, and duration in one pass.

**`streak_start=("active_date", "min"),`**
- `streak_start=("active_date", "min")` — computes each streak's opening date.

**`streak_end=("active_date", "max"),`**
- `streak_end=("active_date", "max")` — computes each streak's closing date.

**`streak_duration_days=("active_date", "count")`**
- `streak_duration_days=("active_date", "count")` — counts unique active days in the streak (accurate specifically because duplicates were removed in step 2).

**`).reset_index().drop(columns=["island_id"])`**
- `)` — closes `.agg(...)`.
- `.reset_index()` — promotes `"user_id"` and `"island_id"` from the MultiIndex back into standard columns.
- `.drop(columns=["island_id"])` — removes the temporary helper column so only the 4 expected columns remain.

#### Putting It Together
The 10 raw unordered rows contain two duplicate pairs — `(1, 2023-01-01)` and `(2, 2023-01-03)` — interleaved out of chronological order. `drop_duplicates()` reduces the dataset to 8 unique user-day rows, and `sort_values()` orders user `1` as `Jan 1, 2, 3, 6, 7` and user `2` as `Jan 1, 3, 4`. Grouped `.diff().dt.days` yields `[NaN, 1.0, 1.0, 3.0, 1.0]` for user `1` and `[NaN, 2.0, 1.0]` for user `2`, generating `island_id` `[1, 1, 1, 2, 2]` and `[1, 2, 2]`. Aggregating by `["user_id", "island_id"]` and dropping `"island_id"` produces the 4 exact streak rows (`user 1`: `Jan 1–3` [3d], `Jan 6–7` [2d]; `user 2`: `Jan 1–1` [1d], `Jan 3–4` [2d]) assigned to `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `DistinctActivity` (Pre-Window Deduplication)

**`WITH DistinctActivity AS (`**
- `WITH` — opens the multi-stage CTE pipeline.
- `DistinctActivity` — defensive staging CTE enforcing a strict 1-row-per-`(user_id, active_date)` grain before any window function runs.
- `AS (` — opens the CTE body.

**`SELECT DISTINCT user_id, active_date`**
- `SELECT DISTINCT` — eliminates duplicate `(user_id, active_date)` log rows; without this step, a repeated date consumes an extra `ROW_NUMBER()` increment while `active_date` stays fixed, shifting `island_anchor` backward by 1 day and splitting valid streaks while also double-counting `COUNT(active_date)`.
- `user_id, active_date` — projects the deduplicated user-day key pair.

**`FROM user_activity`**
- `FROM user_activity` — reads all 10 raw, unordered, duplicate-containing log rows.

**`),`**
- `),` — closes `DistinctActivity` and moves to the next CTE.

#### 2. CTE: `NumberedDates` (Chronological Per-User Numbering)

**`NumberedDates AS (`**
- `NumberedDates` — second CTE sorting and numbering each user's unique active dates.
- `AS (` — opens the CTE subquery.

**`SELECT`**
- `SELECT` — projects user ID, active date, and sequential rank.

**`user_id,`**
- `user_id` — carries the user key forward.

**`active_date,`**
- `active_date` — carries the unique calendar date forward.

**`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY active_date) as rn`**
- `ROW_NUMBER()` — generates gap-free sequential integers (`1, 2, 3...`) per user.
- `OVER (...)` — defines the window scope.
- `PARTITION BY user_id` — restarts numbering at `1` independently for every user.
- `ORDER BY active_date` — enforces chronological sorting inside each partition, neutralizing the out-of-order input rows automatically.
- `as rn` — names the sequence column used for anchor subtraction.

**`FROM DistinctActivity`**
- `FROM DistinctActivity` — reads the 8 deduplicated user-day rows instead of raw `user_activity`.

**`),`**
- `),` — closes `NumberedDates` and introduces the third CTE.

#### 3. CTE: `GroupedIslands` (Constant Anchor Date Trick)

**`GroupedIslands AS (`**
- `GroupedIslands` — third CTE assigning every consecutive date in a streak the same constant baseline date.
- `AS (` — opens the CTE definition.

**`SELECT`**
- `SELECT` — projects user ID, active date, and computed anchor.

**`user_id,`**
- `user_id` — retains user identity so shared anchor dates across different users stay separate.

**`active_date,`**
- `active_date` — retains the calendar date for final streak boundary aggregation.

**`CAST(active_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY as island_anchor`**
- `CAST(active_date AS DATE)` — ensures `active_date` is a true SQL `DATE` for interval subtraction.
- `-` — subtracts `rn` days from `active_date`: for consecutive unique dates, both date and `rn` grow by `+1` each row, canceling out to a constant `island_anchor` until a calendar gap jumps the anchor forward.
- `CAST(rn AS INTEGER) * INTERVAL 1 DAY` — converts integer `rn` into a multi-day SQL `INTERVAL`.
- `as island_anchor` — aliases the streak grouping key.

**`FROM NumberedDates`**
- `FROM NumberedDates` — reads the 8 chronologically numbered rows.

**`)`**
- `)` — closes `GroupedIslands`.

#### 4. Final Aggregation & Ordering (`SELECT` / `FROM` / `GROUP BY` / `ORDER BY`)

**`SELECT`**
- `SELECT` — projects the 4-column streak output schema.

**`user_id,`**
- `user_id` — outputs the user ID owning each streak.

**`MIN(active_date) as streak_start,`**
- `MIN(active_date) as streak_start` — computes the first day of each consecutive island.

**`MAX(active_date) as streak_end,`**
- `MAX(active_date) as streak_end` — computes the final day of each consecutive island.

**`COUNT(active_date) as streak_duration_days`**
- `COUNT(active_date) as streak_duration_days` — counts distinct active days in the island (exact because duplicates were eliminated in `DistinctActivity`).

**`FROM GroupedIslands`**
- `FROM GroupedIslands` — reads the 8 anchor-annotated rows.

**`GROUP BY user_id, island_anchor`**
- `GROUP BY user_id, island_anchor` — collapses each user's constant-anchor bucket into one streak row while preventing cross-user anchor collisions.

**`ORDER BY user_id, streak_start;`**
- `ORDER BY user_id, streak_start` — sorts the final streak rows deterministically by `user_id` ascending, then `streak_start` ascending; `;` terminates the query.

#### Putting It Together
`user_activity` enters at 10 raw unordered log rows with duplicate `(1, 2023-01-01)` and `(2, 2023-01-03)` entries. `DistinctActivity` reduces the grain to 8 unique user-day rows. `NumberedDates` sorts each user chronologically and assigns `rn` `1..5` for user `1` (`Jan 1, 2, 3, 6, 7`) and `1..3` for user `2` (`Jan 1, 3, 4`). `GroupedIslands` maps those 8 rows to constant anchors (`2022-12-31` and `2023-01-02` for user `1`; `2022-12-31` and `2023-01-01` for user `2`). Finally, `GROUP BY user_id, island_anchor` collapses the 8 rows into 4 streak rows ordered by `(user_id, streak_start)`: user `1` (`Jan 1–3` [3d], `Jan 6–7` [2d]) and user `2` (`Jan 1–1` [1d], `Jan 3–4` [2d]).
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 1, 2, 2],
                    "streak_start": pd.to_datetime(["2023-01-01", "2023-01-06", "2023-01-01", "2023-01-03"]),
                    "streak_end": pd.to_datetime(["2023-01-03", "2023-01-07", "2023-01-01", "2023-01-04"]),
                    "streak_duration_days": [3, 2, 1, 2]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N log N)**. Unpredictable unordered arrival strictly binds our logic to an antecedent sort sequence globally masking the execution tier characteristics of the subsequent sequence gap parsers.\n**Space Complexity:** **O(N)** for staging distinct chronological copy states during pre-window alignment routines.",
                "follow_up_probes": [
                    "In SQL, if we didn't deduplicate first with DISTINCT, could we have used DENSE_RANK() instead of ROW_NUMBER()? What would be the trade-off or risk on the final COUNT() aggregation?"
                ]
            }
        ]
    }
