import pandas as pd
import numpy as np

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['gaps-and-islands', 'cohort-analysis', 'window-functions', 'pipelines', 'sql', 'pandas'],
        "title": "Platform Engagement Streaks",
        "subtitle": "Gaps & Islands, Conditional Logic, Cohort Analysis",
        "description": "A streaming platform wants to understand user engagement patterns: 'Can you identify consecutive login streaks, classify users as active/churned/re-engaged, and build a retention cohort table?' This tests window functions, sessionization, and advanced aggregation — core skills for any mid-to-senior DE.",
        "difficulty_level": "mid_to_senior",
        "source_inspiration": "LinkedIn, Netflix, Spotify · DataLemur (User Streaks, Active Users)",
                "data": pd.DataFrame({
                    "user_id": [101, 101, 101, 101, 101, 102, 102, 102, 102],
                    "login_date": [
                        "2024-03-01", "2024-03-02", "2024-03-03", "2024-03-06", "2024-03-07",
                        "2024-03-01", "2024-03-04", "2024-03-05", "2024-03-06"
                    ],
                    "subscription_tier": ["premium"] * 5 + ["basic"] * 4,
                    "signup_date": ["2024-01-15"] * 5 + ["2024-01-10"] * 4
                }),
        "table_name": "user_logins",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Calculate the day-over-day difference per user with `diff()`. Where the gap is > 1 day (or `NaN` for the first row), a new streak begins. Use `cumsum()` to assign a streak ID, then aggregate to find min/max dates and count.",
        "hint_sql": "Use the `ROW_NUMBER()` trick: subtract the row number (as integer days) from the date. Sequential dates will yield the same 'baseline' date, which can then be used to `GROUP BY`.",
        "solution_python": """\
df["login_date"] = pd.to_datetime(df["login_date"])
df = df.sort_values(["user_id", "login_date"]).reset_index(drop=True)

# 1. Calculate day-over-day diff per user
df["date_diff"] = df.groupby("user_id")["login_date"].diff().dt.days

# 2. New streak starts where gap > 1 or first row (NaN)
df["is_new_streak"] = (df["date_diff"] > 1) | (df["date_diff"].isna())

# 3. Assign streak IDs via cumsum within each user
df["streak_id"] = df.groupby("user_id")["is_new_streak"].cumsum()

# 4. Aggregate to find streak boundaries
result = df.groupby(["user_id", "streak_id"]).agg(
    streak_start=("login_date", "min"),
    streak_end=("login_date", "max"),
    streak_length_days=("login_date", "count")
).reset_index().drop(columns=["streak_id"])
result = result.sort_values(["user_id", "streak_start"]).reset_index(drop=True)""",
        "solution_sql": """\
WITH NumberedLogins AS (
    SELECT
        user_id,
        login_date,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn
    FROM user_logins
),
GroupedStreaks AS (
    SELECT
        user_id,
        login_date,
        CAST(login_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY AS streak_anchor
    FROM NumberedLogins
)
SELECT
    user_id,
    MIN(login_date) AS streak_start,
    MAX(login_date) AS streak_end,
    COUNT(*) AS streak_length_days
FROM GroupedStreaks
GROUP BY user_id, streak_anchor
ORDER BY user_id, streak_start;""",
        "deep_dive": "This problem uses the classic 'Gaps and Islands' pattern. Subtracting a sequential `ROW_NUMBER` from a sequential date produces a constant anchor for that continuous streak.",
        "big_o_explanation": "Sorting by user + date dictates O(N log N) time complexity. Using linear difference flags and aggregations operates in O(N). Space complexity is O(N) for partitioning.",
        "mcq_questions": [
            {
                "question": "What is a 'sessionization' problem in data engineering?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Splitting a database into multiple sessions for performance", "is_correct": False},
                    {"label": "B", "text": "Grouping sequential user events into logical sessions based on time gaps", "is_correct": True},
                    {"label": "C", "text": "Creating user authentication sessions", "is_correct": False},
                    {"label": "D", "text": "Partitioning data by session ID", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** Sessionization groups a stream of timestamped user events into logical sessions (such as web clicks within 30 minutes of each other) using Gaps & Islands techniques like SQL `LAG()`/`ROW_NUMBER()` or Pandas `diff()` + `cumsum()`.\n"
                    "- **A — Wrong:** Sessionization is an analytical event-grouping transformation, not splitting a database into multiple connections for performance.\n"
                    "- **C — Wrong:** Authentication sessions manage login tokens and security state in application backends rather than grouping analytical event streams.\n"
                    "- **D — Wrong:** Partitioning by session ID is a storage layout step that assumes session IDs already exist rather than deriving them from time gaps."
                )
            },
            {
                "question": "What are DAU, WAU, and MAU and how are they typically computed?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "They are database administration metrics for query optimisation", "is_correct": False},
                    {"label": "B", "text": "Daily/Weekly/Monthly Active Users — distinct user counts within the respective time window", "is_correct": True},
                    {"label": "C", "text": "They measure data throughput in pipelines", "is_correct": False},
                    {"label": "D", "text": "They are computed using SUM() over user login counts", "is_correct": False}
                ],
                "explanation": (
                    "**Why B is correct:** DAU, WAU, and MAU count distinct active users over 1-day, 7-day, and 30-day windows using `COUNT(DISTINCT user_id)` (with the `DAU/MAU` ratio measuring product stickiness).\n"
                    "- **A — Wrong:** They are product engagement metrics for measuring audience retention, not database administration or query-tuning metrics.\n"
                    "- **C — Wrong:** Pipeline throughput measures rows or bytes processed per second rather than distinct active users.\n"
                    "- **D — Wrong:** Using `SUM()` over login counts double-counts users who log in multiple times in the same window instead of counting unique users."
                )
            },
            {
                "question": "What is a Slowly Changing Dimension (SCD) Type 2?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "A dimension that never changes", "is_correct": False},
                    {"label": "B", "text": "A dimension that overwrites old values with new values", "is_correct": False},
                    {"label": "C", "text": "A dimension that preserves history by creating a new row for each change with effective dates", "is_correct": True},
                    {"label": "D", "text": "A dimension that stores only the latest 2 versions", "is_correct": False}
                ],
                "explanation": (
                    "**Why C is correct:** SCD Type 2 preserves full attribute history by expiring the previous record (`effective_end`) and inserting a new row with `effective_start` and an open `effective_end = NULL` so historical point-in-time joins remain accurate.\n"
                    "- **A — Wrong:** A static dimension that never changes is SCD Type 0, not Type 2.\n"
                    "- **B — Wrong:** Overwriting old values in place without keeping history is SCD Type 1.\n"
                    "- **D — Wrong:** Keeping only the current value plus one prior value in an extra column is SCD Type 3, whereas Type 2 retains unlimited historical versions as separate rows."
                )
            }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Consecutive Login Streaks",
                "scenario": "The product team wants to surface a 'You're on a streak!' badge to users. Identify each continuous streak of consecutive daily logins per user. Return the user ID, streak start date, streak end date, and streak length in days.",
                "hint": "Calculate the day-over-day difference per user with `diff()`. Where the gap is > 1 day, a new streak begins. Use `cumsum()` to assign a streak ID, then aggregate.",
                "data": pd.DataFrame({
                    "user_id": [101, 101, 101, 101, 101, 102, 102, 102, 102],
                    "login_date": [
                        "2024-03-01", "2024-03-02", "2024-03-03", "2024-03-06", "2024-03-07",
                        "2024-03-01", "2024-03-04", "2024-03-05", "2024-03-06"
                    ],
                    "subscription_tier": ["premium"] * 5 + ["basic"] * 4,
                    "signup_date": ["2024-01-15"] * 5 + ["2024-01-10"] * 4
                }),
                "evaluation_criteria": [
                    "Correctly partitions diff/cumsum by user_id (doesn't blend users together)",
                    "Uses the classic diff() > 1 + cumsum() pattern or SQL ROW_NUMBER() subtraction trick",
                    "Handles single-day streaks (count = 1) as valid streaks"
                ],
                "solution_code": """\
df["login_date"] = pd.to_datetime(df["login_date"])
df = df.sort_values(["user_id", "login_date"]).reset_index(drop=True)

# 1. Calculate day-over-day diff per user
df["date_diff"] = df.groupby("user_id")["login_date"].diff().dt.days

# 2. New streak starts where gap > 1 or first row (NaN)
df["is_new_streak"] = (df["date_diff"] > 1) | (df["date_diff"].isna())

# 3. Assign streak IDs via cumsum within each user
df["streak_id"] = df.groupby("user_id")["is_new_streak"].cumsum()

# 4. Aggregate to find streak boundaries
result = df.groupby(["user_id", "streak_id"]).agg(
    streak_start=("login_date", "min"),
    streak_end=("login_date", "max"),
    streak_length_days=("login_date", "count")
).reset_index().drop(columns=["streak_id"])
result = result.sort_values(["user_id", "streak_start"]).reset_index(drop=True)""",
                "solution_sql": """\
WITH NumberedLogins AS (
    SELECT
        user_id,
        login_date,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn
    FROM user_logins
),
GroupedStreaks AS (
    SELECT
        user_id,
        login_date,
        CAST(login_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY AS streak_anchor
    FROM NumberedLogins
)
SELECT
    user_id,
    MIN(login_date) AS streak_start,
    MAX(login_date) AS streak_end,
    COUNT(*) AS streak_length_days
FROM GroupedStreaks
GROUP BY user_id, streak_anchor
ORDER BY user_id, streak_start;""",
                "full_explanation": r"""
#### 1. Date Parsing & Chronological Ordering

**`df["login_date"] = pd.to_datetime(df["login_date"])`**
- `df["login_date"]` — selects the string date column (e.g., `"2024-03-01"`) on the right and overwrites it with parsed timestamps on the left.
- `pd.to_datetime(...)` — parses ISO date strings into Pandas `datetime64[ns]` values so calendar arithmetic (`.diff()`) produces exact `Timedelta` objects instead of failing on strings.

**`df = df.sort_values(["user_id", "login_date"]).reset_index(drop=True)`**
- `df.sort_values(["user_id", "login_date"])` — orders rows by `user_id` ascending, then chronologically by `login_date` ascending; critical because `.diff()` compares adjacent rows and unsorted logins would create negative or false gaps.
- `.reset_index(drop=True)` — replaces the scrambled row index with a clean `0..N-1` integer index (`drop=True` discards the old index instead of adding it as a column).
- `df =` — binds the sorted DataFrame back to `df`.

#### 2. Gap Detection & Streak Boundary Flags

**`df["date_diff"] = df.groupby("user_id")["login_date"].diff().dt.days`**
- `df.groupby("user_id")["login_date"]` — partitions the `login_date` Series by `user_id` so the first login of user `102` is never diffed against the last login of user `101`.
- `.diff()` — subtracts each row's `login_date` from the previous row's `login_date` within the same user, yielding a `Timedelta` (or `NaT` on each user's very first row).
- `.dt.days` — extracts the integer number of elapsed days from each `Timedelta` (returning `float64` with `NaN` for `NaT` rows) and assigns it to `df["date_diff"]`.

**`df["is_new_streak"] = (df["date_diff"] > 1) | (df["date_diff"].isna())`**
- `(df["date_diff"] > 1)` — boolean Series that is `True` whenever at least one calendar day was missed between consecutive logins (a gap breaks the streak).
- `|` — element-wise bitwise OR combining two boolean Series (parentheses around both sides are mandatory because `|` has higher precedence than `>`).
- `(df["date_diff"].isna())` — catches each user's very first login (`NaN` diff) so the first streak always starts with `True`; assigned to `df["is_new_streak"]`.

**`df["streak_id"] = df.groupby("user_id")["is_new_streak"].cumsum()`**
- `df.groupby("user_id")["is_new_streak"]` — scopes the running sum to each individual user.
- `.cumsum()` — treats `True` as `1` and `False` as `0`, incrementing the counter every time a new streak begins and holding it constant across consecutive `1`-day logins; stored in `df["streak_id"]`.

#### 3. Streak Aggregation & Final Sorting

**`result = df.groupby(["user_id", "streak_id"]).agg(streak_start=("login_date", "min"), streak_end=("login_date", "max"), streak_length_days=("login_date", "count")).reset_index().drop(columns=["streak_id"])`**
- `df.groupby(["user_id", "streak_id"])` — groups all consecutive logins belonging to the same user and streak island.
- `.agg(...)` — named aggregation computing three output columns from `"login_date"` in one pass:
  - `streak_start=("login_date", "min")` — earliest date in the streak island.
  - `streak_end=("login_date", "max")` — latest date in the streak island (equals `streak_start` for 1-day streaks).
  - `streak_length_days=("login_date", "count")` — number of consecutive daily logins in the streak.
- `.reset_index()` — converts the `MultiIndex` (`user_id`, `streak_id`) back into regular columns.
- `.drop(columns=["streak_id"])` — removes the internal helper key `streak_id` so only the four required output columns remain in `result`.

**`result = result.sort_values(["user_id", "streak_start"]).reset_index(drop=True)`**
- `result.sort_values(["user_id", "streak_start"])` — guarantees deterministic ascending order by user and chronological streak start date.
- `.reset_index(drop=True)` — assigns a clean contiguous `0..K-1` index for exact output matching.

#### Putting It Together
After parsing and sorting `user_logins`, user `101`'s five dates (`Mar 1, 2, 3, 6, 7`) yield `date_diff = [NaN, 1, 1, 3, 1]`, `is_new_streak = [True, False, False, True, False]`, and `streak_id = [1, 1, 1, 2, 2]`, collapsing into two streaks: `Mar 1–Mar 3` (`3` days) and `Mar 6–Mar 7` (`2` days). User `102`'s four dates (`Mar 1, 4, 5, 6`) yield `streak_id = [1, 2, 2, 2]`, producing a valid 1-day streak (`Mar 1–Mar 1`, length `1`) and a 3-day streak (`Mar 4–Mar 6`, length `3`). Dropping `streak_id` and sorting yields the 4-row `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `NumberedLogins` (Per-User Chronological Ranking)

**`WITH NumberedLogins AS (`**
- `WITH` — opens a Common Table Expression (CTE) pipeline to decompose the Gaps & Islands logic into readable steps.
- `NumberedLogins AS (` — names the first temporary result set that numbers each user's logins sequentially.

**`SELECT`**
- `SELECT` — projects the user identifier, login date, and computed row sequence number.

**`user_id,`**
- `user_id` — preserves the user key needed for downstream grouping and partitioning.

**`login_date,`**
- `login_date` — preserves the calendar date of each login event.

**`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn`**
- `ROW_NUMBER()` — window function assigning sequential integers `1, 2, 3, ...` with no gaps inside each partition.
- `OVER (...)` — defines the window frame over which `ROW_NUMBER()` operates without collapsing rows.
- `PARTITION BY user_id` — restarts the sequence at `1` for every distinct user so users never interfere with one another.
- `ORDER BY login_date` — ranks logins chronologically ascending within each user; `AS rn` aliases the sequence number.

**`FROM user_logins`**
- `FROM user_logins` — reads the raw login records from the `user_logins` table; `),` closes `NumberedLogins` and introduces the next CTE.

#### 2. CTE: `GroupedStreaks` (Constant Island Anchor Computation)

**`GroupedStreaks AS (`**
- `GroupedStreaks AS (` — declares the second CTE, which maps every row in a continuous streak to the same baseline date.

**`SELECT user_id, login_date,`**
- `SELECT user_id, login_date,` — carries forward each user's login dates for final `MIN`/`MAX` aggregation.

**`CAST(login_date AS DATE) - CAST(rn AS INTEGER) * INTERVAL 1 DAY AS streak_anchor`**
- `CAST(login_date AS DATE)` — explicitly converts `login_date` into a SQL `DATE` type so date-interval subtraction is valid.
- `CAST(rn AS INTEGER)` — ensures the window row number is an integer multiplier.
- `* INTERVAL 1 DAY` — scales a 1-day interval by `rn` (turning `rn = 3` into a 3-day duration).
- `-` — subtracts `rn` days from `login_date`: when consecutive logins advance by `+1` day while `rn` also advances by `+1`, both increments cancel out and produce an identical constant date (`AS streak_anchor`) for the entire streak; whenever a gap occurs, `login_date` jumps ahead by more than `1` day while `rn` increases by only `1`, shifting `streak_anchor` forward to start a new island.

**`FROM NumberedLogins )`**
- `FROM NumberedLogins` — reads the numbered rows produced by the first CTE; `)` closes `GroupedStreaks`.

#### 3. Final Aggregation & Ordering

**`SELECT`**
- `SELECT` — specifies the final streak-summary columns.

**`user_id,`**
- `user_id` — identifies the user owning each streak.

**`MIN(login_date) AS streak_start,`**
- `MIN(login_date) AS streak_start` — computes the first login date of the continuous island.

**`MAX(login_date) AS streak_end,`**
- `MAX(login_date) AS streak_end` — computes the final login date of the continuous island (matches `streak_start` for single-day streaks).

**`COUNT(*) AS streak_length_days`**
- `COUNT(*) AS streak_length_days` — counts the number of rows (consecutive login days) sharing that `(user_id, streak_anchor)` island.

**`FROM GroupedStreaks`**
- `FROM GroupedStreaks` — reads rows tagged with their `streak_anchor`.

**`GROUP BY user_id, streak_anchor`**
- `GROUP BY user_id, streak_anchor` — collapses rows from 1 row per `(user_id, login_date)` down to 1 row per continuous user streak.

**`ORDER BY user_id, streak_start;`**
- `ORDER BY user_id, streak_start;` — sorts the output deterministically by user ascending and streak start date ascending; `;` terminates the query.

#### Putting It Together
The grain starts at 9 raw login rows (`1` row per user-login). `NumberedLogins` keeps 9 rows while adding `rn` per user (`1..5` for user `101`, `1..4` for user `102`). `GroupedStreaks` keeps 9 rows and computes `streak_anchor`: user `101`'s `2024-03-01..03` (`rn = 1..3`) all subtract down to `2024-02-29` (2024 is a leap year), while `2024-03-06..07` (`rn = 4..5`) shift to `2024-03-02`; user `102`'s `2024-03-01` (`rn = 1`) maps to `2024-02-29` and `2024-03-04..06` (`rn = 2..4`) map to `2024-03-02`. Grouping by `(user_id, streak_anchor)` collapses the 9 rows into the 4 streak rows ordered by `user_id, streak_start`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [101, 101, 102, 102],
                    "streak_start": pd.to_datetime(["2024-03-01", "2024-03-06", "2024-03-01", "2024-03-04"]),
                    "streak_end": pd.to_datetime(["2024-03-03", "2024-03-07", "2024-03-01", "2024-03-06"]),
                    "streak_length_days": [3, 2, 1, 3]
                }),
                "big_o_explanation": "Time: O(N log N) due to sorting by user + date. Space: O(N) for intermediate diff flags and grouping attributes.",
                "follow_up_probes": [
                    "What if the platform logged logins at the hour/minute level instead of daily? How would you adapt the threshold?",
                    "Explain exactly how subtracting ROW_NUMBER() from a sequential date produces a constant anchor value."
                ]
            },
            {
                "stage_number": 2,
                "title": "User Status Classification",
                "scenario": "The leadership team wants a quick snapshot of user health. Using a reference date of `2024-03-10`, classify each user based on their most recent login: 'active' (<= 7 days ago), 'at_risk' (8–29 days ago), or 'churned' (30+ days ago).",
                "hint": "Find each user's most recent login date via `groupby().max()`. Then compute the number of days since the reference date and apply conditional logic (`np.select()` or `CASE WHEN`).",
                "data": pd.DataFrame({
                    "user_id": [101, 101, 102, 102, 103, 104, 105],
                    "login_date": [
                        "2024-03-09", "2024-03-05", "2024-02-20", "2024-02-15",
                        "2024-01-05", "2024-03-08", "2024-02-25"
                    ],
                    "subscription_tier": ["premium", "premium", "basic", "basic", "free", "free", "premium"],
                    "signup_date": ["2024-01-15", "2024-01-15", "2024-01-10", "2024-01-10", "2023-11-01", "2024-02-01", "2024-01-20"]
                }),
                "evaluation_criteria": [
                    "Correctly identifies that MAX(login_date) gives the most recent login",
                    "Uses ordered conditional logic (checks <= 7 before <= 29) to avoid misclassification"
                ],
                "solution_code": """\
import numpy as np

df["login_date"] = pd.to_datetime(df["login_date"])
reference_date = pd.to_datetime("2024-03-10")

# 1. Find each user's most recent login
last_login = df.groupby("user_id", as_index=False)["login_date"].max()
last_login = last_login.rename(columns={"login_date": "last_login"})

# 2. Calculate days since last login
last_login["days_since_login"] = (reference_date - last_login["last_login"]).dt.days

# 3. Classify users
conditions = [
    last_login["days_since_login"] <= 7,
    last_login["days_since_login"] <= 29,
]
choices = ["active", "at_risk"]
last_login["user_status"] = np.select(conditions, choices, default="churned")

result = last_login[["user_id", "last_login", "days_since_login", "user_status"]]
result = result.sort_values("user_id").reset_index(drop=True)""",
                "solution_sql": """\
WITH LastLogin AS (
    SELECT
        user_id,
        MAX(CAST(login_date AS DATE)) AS last_login
    FROM user_logins
    GROUP BY user_id
)
SELECT
    user_id,
    last_login,
    DATEDIFF('day', last_login, CAST('2024-03-10' AS DATE)) AS days_since_login,
    CASE
        WHEN DATEDIFF('day', last_login, CAST('2024-03-10' AS DATE)) <= 7 THEN 'active'
        WHEN DATEDIFF('day', last_login, CAST('2024-03-10' AS DATE)) <= 29 THEN 'at_risk'
        ELSE 'churned'
    END AS user_status
FROM LastLogin
ORDER BY user_id;""",
                "full_explanation": r"""
#### 1. Imports & Date Setup

**`import numpy as np`**
- `import numpy as np` — imports NumPy under its standard alias `np` to use vectorized multi-branch classification via `np.select()`.

**`df["login_date"] = pd.to_datetime(df["login_date"])`**
- `df["login_date"]` — selects and overwrites the raw login date string column.
- `pd.to_datetime(...)` — converts string dates (e.g., `"2024-03-09"`) into `datetime64[ns]` values so `.max()` compares dates chronologically and date subtraction works cleanly.

**`reference_date = pd.to_datetime("2024-03-10")`**
- `reference_date =` — stores the fixed snapshot anchor date as a `Timestamp` object rather than calling a moving wall-clock date so results stay deterministic.
- `pd.to_datetime("2024-03-10")` — parses the reference date string into the exact same timestamp type as `df["login_date"]`.

#### 2. Per-User Recency Calculation

**`last_login = df.groupby("user_id", as_index=False)["login_date"].max()`**
- `df.groupby("user_id", as_index=False)` — groups all login rows by `user_id` while keeping `user_id` as a regular column (`as_index=False`) instead of turning it into the DataFrame index.
- `["login_date"].max()` — finds the single most recent login date for every user and assigns the resulting 2-column DataFrame to `last_login`.

**`last_login = last_login.rename(columns={"login_date": "last_login"})`**
- `.rename(columns={"login_date": "last_login"})` — renames the aggregated column from `login_date` to the required output column name `last_login`, returning a new DataFrame assigned back to `last_login`.

**`last_login["days_since_login"] = (reference_date - last_login["last_login"]).dt.days`**
- `reference_date - last_login["last_login"]` — vectorized subtraction computing a `Timedelta` Series of elapsed time from each user's last login to `2024-03-10`.
- `.dt.days` — extracts the whole integer day count from each `Timedelta` and stores it in `last_login["days_since_login"]`.

#### 3. Vectorized Multi-Tier Classification

**`conditions = [ last_login["days_since_login"] <= 7, last_login["days_since_login"] <= 29, ]`**
- `conditions = [...]` — ordered list of boolean Series evaluated top-to-bottom by `np.select()`:
  - `last_login["days_since_login"] <= 7` — first predicate matching users active within the last 7 days (`0..7`).
  - `last_login["days_since_login"] <= 29` — second predicate matching users who failed the first check (`>= 8`) and are at most `29` days inactive (`8..29`); order matters because checking `<= 29` first would swallow `active` users.

**`choices = ["active", "at_risk"]`**
- `choices = ["active", "at_risk"]` — parallel list of string labels mapped position-by-position to `conditions` (`<= 7` -> `"active"`, `8..29` -> `"at_risk"`).

**`last_login["user_status"] = np.select(conditions, choices, default="churned")`**
- `np.select(conditions, choices, default="churned")` — vectorized switch statement picking the first matching choice per row, and falling back to `default="churned"` when all conditions are `False` (`30+` days inactive).
- `last_login["user_status"] =` — stores the resulting status array in a new column.

#### 4. Column Selection & Final Ordering

**`result = last_login[["user_id", "last_login", "days_since_login", "user_status"]]`**
- `last_login[[...]]` — explicitly selects and orders the four expected output columns into `result`.

**`result = result.sort_values("user_id").reset_index(drop=True)`**
- `.sort_values("user_id")` — orders rows deterministically by `user_id` ascending.
- `.reset_index(drop=True)` — resets the row index to `0..U-1` without retaining the old index.

#### Putting It Together
Grouping the 7 raw login rows by `user_id` collapses multiple logins for users `101` (`Mar 5, Mar 9` -> `2024-03-09`) and `102` (`Feb 15, Feb 20` -> `2024-02-20`) into 5 user rows. Subtracting from `2024-03-10` yields `days_since_login = [1, 19, 65, 2, 14]`: users `101` (`1`) and `104` (`2`) match `<= 7` (`"active"`), users `102` (`19`) and `105` (`14`) miss `<= 7` and match `<= 29` (`"at_risk"`), and user `103` (`65`) falls through to `default="churned"`. Selecting columns and sorting by `user_id` produces the 5-row `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `LastLogin` (One Row per User)

**`WITH LastLogin AS (`**
- `WITH LastLogin AS (` — opens a CTE named `LastLogin` to aggregate each user's login history down to their single latest login date.

**`SELECT`**
- `SELECT` — projects the grouping key and maximum login date.

**`user_id,`**
- `user_id` — unique user identifier forming the output grain of the CTE.

**`MAX(CAST(login_date AS DATE)) AS last_login`**
- `CAST(login_date AS DATE)` — converts raw date strings into native SQL `DATE` values so comparisons are chronological rather than lexical.
- `MAX(...)` — aggregate function selecting each user's most recent login date; `AS last_login` names the output column.

**`FROM user_logins`**
- `FROM user_logins` — reads all raw login records from `user_logins`.

**`GROUP BY user_id )`**
- `GROUP BY user_id` — collapses multiple login rows per user into exactly one row per `user_id`; `)` closes the CTE.

#### 2. Recency Calculation & Status Classification (`SELECT` / `CASE`)

**`SELECT`**
- `SELECT` — begins the final projection over the deduplicated per-user table.

**`user_id,`**
- `user_id` — outputs each user's ID.

**`last_login,`**
- `last_login` — outputs the user's most recent login `DATE` computed in `LastLogin`.

**`DATEDIFF('day', last_login, CAST('2024-03-10' AS DATE)) AS days_since_login,`**
- `CAST('2024-03-10' AS DATE)` — converts the fixed reference snapshot date literal into a SQL `DATE`.
- `DATEDIFF('day', last_login, ...)` — computes whole calendar days elapsed from `last_login` (start) to `2024-03-10` (end).
- `AS days_since_login` — aliases the computed integer day count.

**`CASE`**
- `CASE` — starts an ordered conditional expression evaluated strictly from top to bottom; the first matching `WHEN` branch wins.

**`WHEN DATEDIFF('day', last_login, CAST('2024-03-10' AS DATE)) <= 7 THEN 'active'`**
- `WHEN ... <= 7 THEN 'active'` — classifies users who logged in `0` to `7` days before `2024-03-10` as `'active'`.

**`WHEN DATEDIFF('day', last_login, CAST('2024-03-10' AS DATE)) <= 29 THEN 'at_risk'`**
- `WHEN ... <= 29 THEN 'at_risk'` — evaluated only when the first branch failed (`> 7`), so this cleanly captures the `8`–`29` day inactivity tier without needing a redundant `>= 8` check.

**`ELSE 'churned'`**
- `ELSE 'churned'` — fallback branch classifying every user with `30` or more days since their last login as `'churned'`.

**`END AS user_status`**
- `END` — closes the `CASE` expression; `AS user_status` names the derived status column.

#### 3. Source & Final Ordering

**`FROM LastLogin`**
- `FROM LastLogin` — queries the 1-row-per-user CTE.

**`ORDER BY user_id;`**
- `ORDER BY user_id;` — returns users in deterministic ascending ID order; `;` terminates the SQL statement.

#### Putting It Together
The table grain starts at 7 login events across 5 users. `LastLogin` groups by `user_id` to produce 5 rows (picking `2024-03-09` over `2024-03-05` for user `101`, and `2024-02-20` over `2024-02-15` for user `102`). The outer query preserves that 1-row-per-user grain, computes `DATEDIFF('day', last_login, DATE '2024-03-10')` (`1, 19, 65, 2, 14`), maps those gaps through the ordered `CASE` ladder into `'active'`, `'at_risk'`, `'churned'`, `'active'`, `'at_risk'`, and sorts ascending by `user_id`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [101, 102, 103, 104, 105],
                    "last_login": pd.to_datetime(["2024-03-09", "2024-02-20", "2024-01-05", "2024-03-08", "2024-02-25"]),
                    "days_since_login": [1, 19, 65, 2, 14],
                    "user_status": ["active", "at_risk", "churned", "active", "at_risk"]
                }),
                "big_o_explanation": "Time: O(N) to iterate and find max login per user, then O(U) for applying the status condition where U is unique users. Space is O(U).",
                "follow_up_probes": [
                    "How would you parameterize the reference date so this runs as a daily batch job?",
                    "What's the difference between np.select() and np.where() for multi-condition classification?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Monthly Retention Cohort Table",
                "scenario": "The executive team wants a retention cohort table: for each signup month, what percentage of users are still active in month+1, month+2, month+3, etc.? Build a cohort table where rows = signup month, columns = months since signup, values = retention rate (%).",
                "hint": "Compute each user's signup month and each login's activity month. Calculate months_since_signup. Use pivot_table to reshape. In SQL, use conditional aggregation and join the month-0 cohort sizes.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 1, 1, 2, 2, 3, 3, 3, 4, 5],
                    "login_date": [
                        "2024-01-05", "2024-01-15", "2024-02-10", "2024-03-20",
                        "2024-01-10", "2024-02-05", 
                        "2024-02-01", "2024-02-15", "2024-03-10",
                        "2024-02-20", "2024-01-08"
                    ],
                    "subscription_tier": ["free"]*4 + ["basic"]*2 + ["premium"]*3 + ["free", "basic"],
                    "signup_date": ["2024-01-01"]*4 + ["2024-01-01"]*2 + ["2024-02-01"]*3 + ["2024-02-01", "2024-01-01"]
                }),
                "evaluation_criteria": [
                    "Correctly derives cohort_month from signup_date and maps logins to activity_month",
                    "Uses nunique() / COUNT(DISTINCT) since a user may log in multiple times per month",
                    "Computes retention percentage using the month 0 cohort size base."
                ],
                "solution_code": """\
df["login_date"] = pd.to_datetime(df["login_date"])
df["signup_date"] = pd.to_datetime(df["signup_date"])

# 1. Compute cohort month (signup month) and activity month
df["cohort_month"] = df["signup_date"].dt.to_period("M")
df["activity_month"] = df["login_date"].dt.to_period("M")

# 2. Calculate months since signup
df["months_since_signup"] = (df["activity_month"] - df["cohort_month"]).apply(lambda x: x.n)

# 3. Distinct users per cohort per period
cohort_activity = df.groupby(["cohort_month", "months_since_signup"])["user_id"].nunique().reset_index()
cohort_activity = cohort_activity.rename(columns={"user_id": "active_users"})

# 4. Total users per cohort (month 0 count)
cohort_sizes = cohort_activity[cohort_activity["months_since_signup"] == 0][["cohort_month", "active_users"]]
cohort_sizes = cohort_sizes.rename(columns={"active_users": "cohort_size"})

# 5. Merge and compute retention rate
cohort_activity = cohort_activity.merge(cohort_sizes, on="cohort_month")
cohort_activity["retention_rate"] = (
    (cohort_activity["active_users"] / cohort_activity["cohort_size"]) * 100
).round(1)

# 6. Pivot to cohort table format
result = cohort_activity.pivot_table(
    index="cohort_month",
    columns="months_since_signup",
    values="retention_rate"
).reset_index()
result.columns = ["cohort_month"] + [f"month_{int(c)}" for c in result.columns[1:]]
result["cohort_month"] = result["cohort_month"].astype(str)
result = result.reset_index(drop=True)""",
                "solution_sql": """\
WITH CohortData AS (
    SELECT
        user_id,
        CAST(signup_date AS DATE) AS signup_date,
        CAST(login_date AS DATE) AS login_date
    FROM user_logins
),
MonthsSince AS (
    SELECT
        SUBSTRING(CAST(signup_date AS VARCHAR), 1, 7) AS cohort_month,
        CAST((EXTRACT(YEAR FROM login_date) - EXTRACT(YEAR FROM signup_date)) * 12 +
        (EXTRACT(MONTH FROM login_date) - EXTRACT(MONTH FROM signup_date)) AS INTEGER) AS months_since_signup,
        COUNT(DISTINCT user_id) AS active_users
    FROM CohortData
    GROUP BY cohort_month, months_since_signup
),
CohortSizes AS (
    SELECT cohort_month, active_users AS cohort_size
    FROM MonthsSince
    WHERE months_since_signup = 0
)
SELECT
    ms.cohort_month,
    MAX(CASE WHEN ms.months_since_signup = 0 THEN ROUND(ms.active_users * 100.0 / cs.cohort_size, 1) END) AS month_0,
    MAX(CASE WHEN ms.months_since_signup = 1 THEN ROUND(ms.active_users * 100.0 / cs.cohort_size, 1) END) AS month_1,
    MAX(CASE WHEN ms.months_since_signup = 2 THEN ROUND(ms.active_users * 100.0 / cs.cohort_size, 1) END) AS month_2
FROM MonthsSince ms
JOIN CohortSizes cs ON ms.cohort_month = cs.cohort_month
GROUP BY ms.cohort_month
ORDER BY ms.cohort_month;""",
                "full_explanation": r"""
#### 1. Date Parsing & Monthly Period Extraction

**`df["login_date"] = pd.to_datetime(df["login_date"])`**
- `df["login_date"]` — selects and replaces the raw login date string column with native `datetime64[ns]` values via `pd.to_datetime(...)`.

**`df["signup_date"] = pd.to_datetime(df["signup_date"])`**
- `df["signup_date"]` — converts each user's signup date string into `datetime64[ns]` so `.dt.to_period("M")` can extract the signup calendar month.

**`df["cohort_month"] = df["signup_date"].dt.to_period("M")`**
- `.dt.to_period("M")` — truncates each signup timestamp to a monthly `Period` (e.g., `2024-01-01` -> `Period('2024-01', 'M')`), grouping users by the month they joined.
- `df["cohort_month"] =` — stores each user's cohort bucket.

**`df["activity_month"] = df["login_date"].dt.to_period("M")`**
- `df["login_date"].dt.to_period("M")` — truncates every login timestamp to its calendar month (e.g., `2024-02-10` -> `Period('2024-02', 'M')`) and stores it in `df["activity_month"]`.

#### 2. Computing Cohort Age (`months_since_signup`)

**`df["months_since_signup"] = (df["activity_month"] - df["cohort_month"]).apply(lambda x: x.n)`**
- `df["activity_month"] - df["cohort_month"]` — subtracts monthly `Period` objects, yielding a Series of Pandas `MonthEnd` offset objects (e.g., `<2 * MonthEnds>`).
- `.apply(lambda x: x.n)` — extracts the integer month offset `.n` (`0`, `1`, `2`, ...) from each offset object so it can be grouped and formatted as an integer column header.
- `df["months_since_signup"] =` — stores the relative month index on each login row.

#### 3. Counting Distinct Active Users & Month-0 Baselines

**`cohort_activity = df.groupby(["cohort_month", "months_since_signup"])["user_id"].nunique().reset_index()`**
- `df.groupby(["cohort_month", "months_since_signup"])` — groups logins by cohort and relative period offset.
- `["user_id"].nunique()` — counts **distinct** `user_id`s per `(cohort_month, months_since_signup)` cell (crucial: `.count()` would double-count a user who logged in multiple times in the same month!).
- `.reset_index()` — turns the grouped Series into a flat DataFrame `cohort_activity`.

**`cohort_activity = cohort_activity.rename(columns={"user_id": "active_users"})`**
- `.rename(columns={"user_id": "active_users"})` — renames the aggregated distinct-user count column from `user_id` to `active_users`.

**`cohort_sizes = cohort_activity[cohort_activity["months_since_signup"] == 0][["cohort_month", "active_users"]]`**
- `cohort_activity["months_since_signup"] == 0` — filters to month `0`, which represents the baseline active cohort size (`100%` denominator) for each signup month.
- `[["cohort_month", "active_users"]]` — keeps only the join key and baseline count in `cohort_sizes`.

**`cohort_sizes = cohort_sizes.rename(columns={"active_users": "cohort_size"})`**
- `.rename(columns={"active_users": "cohort_size"})` — renames `active_users` to `cohort_size` to avoid column-name collisions when merging back into `cohort_activity`.

#### 4. Retention Rate Calculation

**`cohort_activity = cohort_activity.merge(cohort_sizes, on="cohort_month")`**
- `.merge(cohort_sizes, on="cohort_month")` — inner-joins each cohort's month-0 denominator (`cohort_size`) onto every relative period row (`month 0, 1, 2, ...`) belonging to that same cohort.

**`cohort_activity["retention_rate"] = ((cohort_activity["active_users"] / cohort_activity["cohort_size"]) * 100).round(1)`**
- `cohort_activity["active_users"] / cohort_activity["cohort_size"]` — divides active users in period `k` by the cohort's month-0 baseline size.
- `* 100` — converts the proportion (`0.6667`) into a percentage (`66.67`).
- `.round(1)` — rounds to 1 decimal place (`66.7`) and stores it in `cohort_activity["retention_rate"]`.

#### 5. Pivoting & Formatting the Cohort Matrix

**`result = cohort_activity.pivot_table(index="cohort_month", columns="months_since_signup", values="retention_rate").reset_index()`**
- `.pivot_table(...)` — reshapes the long table into a wide retention matrix:
  - `index="cohort_month"` — one row per signup cohort.
  - `columns="months_since_signup"` — one column per relative month offset (`0`, `1`, `2`).
  - `values="retention_rate"` — fills each cell with the rounded retention percentage (leaving unobserved future periods as `NaN`).
- `.reset_index()` — promotes `cohort_month` from the index back into a regular first column in `result`.

**`result.columns = ["cohort_month"] + [f"month_{int(c)}" for c in result.columns[1:]]`**
- `result.columns[1:]` — slices all numeric period column headers after `"cohort_month"` (`0, 1, 2`).
- `[f"month_{int(c)}" for c in ...]` — list comprehension converting each integer offset into a clean label (`"month_0"`, `"month_1"`, `"month_2"`).
- `["cohort_month"] + ...` — prepends `"cohort_month"` and overwrites `result.columns`.

**`result["cohort_month"] = result["cohort_month"].astype(str)`**
- `.astype(str)` — converts Pandas `Period` objects (`Period('2024-01', 'M')`) into plain `"YYYY-MM"` strings (`"2024-01"`) matching the expected schema.

**`result = result.reset_index(drop=True)`**
- `.reset_index(drop=True)` — ensures a clean `0..C-1` integer index on the final `result` DataFrame.

#### Putting It Together
The 11 login rows span two signup cohorts. Cohort `2024-01` has 3 distinct users (`1, 2, 5`, so `cohort_size = 3`): user `1` logs in twice in Jan (`month_0`) but `nunique()` counts user `1` once, giving `3/3 = 100.0%` in `month_0`, users `1` and `2` in Feb (`2/3 = 66.7%` in `month_1`), and user `1` in Mar (`1/3 = 33.3%` in `month_2`). Cohort `2024-02` has 2 distinct users (`3, 4`, `cohort_size = 2`): `2/2 = 100.0%` in `month_0`, user `3` in Mar (`1/2 = 50.0%` in `month_1`), and no `month_2` data yet (`NaN`). Pivoting and renaming columns produces the 2-row retention matrix in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `CohortData` (Explicit Date Casting)

**`WITH CohortData AS (`**
- `WITH CohortData AS (` — opens the first CTE to normalize raw date strings into SQL `DATE` types once so downstream date extractions stay clean.

**`SELECT`**
- `SELECT` — projects the three columns needed for cohort analysis.

**`user_id,`**
- `user_id` — preserves the user identifier for distinct-user counting.

**`CAST(signup_date AS DATE) AS signup_date,`**
- `CAST(signup_date AS DATE) AS signup_date` — converts signup date strings into native `DATE` values so `EXTRACT(YEAR/MONTH ...)` works safely.

**`CAST(login_date AS DATE) AS login_date`**
- `CAST(login_date AS DATE) AS login_date` — converts login date strings into native `DATE` values.

**`FROM user_logins ),`**
- `FROM user_logins` — reads all raw login rows; `),` closes `CohortData` and begins the second CTE.

#### 2. CTE: `MonthsSince` (Distinct Active Users per Cohort & Period)

**`MonthsSince AS (`**
- `MonthsSince AS (` — defines the second CTE, aggregating active users by signup month and relative month offset.

**`SELECT`**
- `SELECT` — begins the grouped cohort-period projection.

**`SUBSTRING(CAST(signup_date AS VARCHAR), 1, 7) AS cohort_month,`**
- `CAST(signup_date AS VARCHAR)` — formats the `DATE` as an ISO `"YYYY-MM-DD"` string.
- `SUBSTRING(..., 1, 7)` — slices the first 7 characters (`"YYYY-MM"`, e.g., `"2024-01"`) to form the monthly cohort key `AS cohort_month`.

**`CAST((EXTRACT(YEAR FROM login_date) - EXTRACT(YEAR FROM signup_date)) * 12 + (EXTRACT(MONTH FROM login_date) - EXTRACT(MONTH FROM signup_date)) AS INTEGER) AS months_since_signup,`**
- `EXTRACT(YEAR FROM login_date) - EXTRACT(YEAR FROM signup_date)` — computes the calendar-year difference between login and signup, multiplied by `12` to convert years into months (correctly handles year rollovers like Dec -> Jan!).
- `+ (EXTRACT(MONTH FROM login_date) - EXTRACT(MONTH FROM signup_date))` — adds the calendar-month delta to obtain total elapsed calendar months.
- `CAST(... AS INTEGER) AS months_since_signup` — ensures an exact integer offset (`0, 1, 2, ...`).

**`COUNT(DISTINCT user_id) AS active_users`**
- `COUNT(DISTINCT user_id)` — counts unique active users in each `(cohort_month, months_since_signup)` bucket so repeat logins within the same month are not double-counted; aliased `AS active_users`.

**`FROM CohortData`**
- `FROM CohortData` — reads the date-typed login rows from the first CTE.

**`GROUP BY cohort_month, months_since_signup ),`**
- `GROUP BY cohort_month, months_since_signup` — reduces the grain from raw logins to 1 row per `(cohort_month, months_since_signup)`; `),` closes `MonthsSince`.

#### 3. CTE: `CohortSizes` (Month-0 Baseline Denominators)

**`CohortSizes AS (`**
- `CohortSizes AS (` — defines the third CTE isolating each cohort's initial size.

**`SELECT cohort_month, active_users AS cohort_size`**
- `SELECT cohort_month, active_users AS cohort_size` — selects the cohort key and renames its month-0 active count to `cohort_size`.

**`FROM MonthsSince`**
- `FROM MonthsSince` — reads the pre-aggregated counts from `MonthsSince`.

**`WHERE months_since_signup = 0 )`**
- `WHERE months_since_signup = 0` — filters strictly to signup month (`offset = 0`) so each cohort has one baseline denominator row; `)` closes `CohortSizes`.

#### 4. Final Conditional Pivot & Ordering (`SELECT` / `JOIN` / `GROUP BY`)

**`SELECT`**
- `SELECT` — pivots the long cohort table into wide `month_0`, `month_1`, `month_2` columns.

**`ms.cohort_month,`**
- `ms.cohort_month` — outputs the signup month row key from `MonthsSince` (`ms`).

**`MAX(CASE WHEN ms.months_since_signup = 0 THEN ROUND(ms.active_users * 100.0 / cs.cohort_size, 1) END) AS month_0,`**
- `CASE WHEN ms.months_since_signup = 0 THEN ... END` — isolates the month-0 retention percentage and evaluates to `NULL` for all other periods.
- `ms.active_users * 100.0 / cs.cohort_size` — multiplies by floating-point literal `100.0` (preventing integer-division truncation!) before dividing by `cs.cohort_size`.
- `ROUND(..., 1)` — rounds the percentage to 1 decimal place.
- `MAX(...) AS month_0` — collapses the single non-`NULL` value (ignoring `NULL`s from other offsets) into the `month_0` column.

**`MAX(CASE WHEN ms.months_since_signup = 1 THEN ROUND(ms.active_users * 100.0 / cs.cohort_size, 1) END) AS month_1,`**
- `MAX(CASE WHEN ms.months_since_signup = 1 ... END) AS month_1` — applies the exact same conditional aggregation and `100.0` percentage formula to populate the 1-month retention column.

**`MAX(CASE WHEN ms.months_since_signup = 2 THEN ROUND(ms.active_users * 100.0 / cs.cohort_size, 1) END) AS month_2`**
- `MAX(CASE WHEN ms.months_since_signup = 2 ... END) AS month_2` — populates the 2-month retention column; if a cohort has no `months_since_signup = 2` row, `MAX()` naturally returns `NULL`.

**`FROM MonthsSince ms`**
- `FROM MonthsSince ms` — drives the final query from `MonthsSince` with short alias `ms`.

**`JOIN CohortSizes cs ON ms.cohort_month = cs.cohort_month`**
- `JOIN CohortSizes cs ON ms.cohort_month = cs.cohort_month` — inner-joins each cohort's month-0 denominator (`cs.cohort_size`) onto every period row of that cohort.

**`GROUP BY ms.cohort_month`**
- `GROUP BY ms.cohort_month` — collapses all relative period rows for a cohort into a single pivoted summary row.

**`ORDER BY ms.cohort_month;`**
- `ORDER BY ms.cohort_month;` — sorts cohorts chronologically (`'2024-01'`, then `'2024-02'`); `;` ends the query.

#### Putting It Together
The grain begins at 11 raw login rows in `user_logins` (preserved as 11 typed rows in `CohortData`). `MonthsSince` collapses them to 5 `(cohort_month, months_since_signup)` rows: `('2024-01', 0 -> 3)`, `('2024-01', 1 -> 2)`, `('2024-01', 2 -> 1)`, `('2024-02', 0 -> 2)`, and `('2024-02', 1 -> 1)`. `CohortSizes` extracts the 2 baseline rows (`'2024-01' -> 3`, `'2024-02' -> 2`). Joining `ms` with `cs` and conditionally pivoting with `MAX(CASE WHEN ...)` + `GROUP BY ms.cohort_month` produces the final 2-row retention table: `'2024-01'` (`100.0`, `66.7`, `33.3`) and `'2024-02'` (`100.0`, `50.0`, `NULL`).
""",
                "expected_output": pd.DataFrame({
                    "cohort_month": ["2024-01", "2024-02"],
                    "month_0": [100.0, 100.0],
                    "month_1": [66.7, 50.0],
                    "month_2": [33.3, np.nan]
                }),
                "big_o_explanation": "Time: O(N) for cohort assignment + O(N) for groupby + O(C * M) for the pivot where C=cohorts and M=month periods. Space is O(C * M) for the pivoted table.",
                "follow_up_probes": [
                    "Why do we use nunique() rather than count() for active users?",
                    "How would you extend this to a weekly retention cohort instead of monthly?"
                ]
            }
        ]
    }
