import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['deduplication', 'window-functions', 'cte', 'sql', 'pandas'],
        "title": "Deduplication",
        "subtitle": "Window Functions, GROUP BY, Common Table Expressions (CTEs), Pandas Aggregation",
        "description": "You are given a table of user logins containing 'user_id' and 'login_time'. Extract the earliest login time for each user, effectively deduplicating the table to show just the first login per user.",
        "data": pd.DataFrame({
            "user_id": [1, 2, 1, 3, 2, 1],
            "login_time": [
                "2023-01-01 10:00:00", 
                "2023-01-01 11:30:00", 
                "2023-01-02 09:00:00", 
                "2023-01-02 14:00:00", 
                "2023-01-03 08:00:00",
                "2022-12-31 23:59:59"
            ]
        }),
        "table_name": "user_logins",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "You can use `groupby()` on the user identifier combined with an aggregation like `min()`. Alternatively, you can sort the DataFrame by date and use `drop_duplicates()`.",
        "hint_sql": "Use the `MIN()` aggregate function combined with a `GROUP BY` clause on the user identifier, or use the `ROW_NUMBER()` window function partitioned by the user identifier.",
        "solution_python": """
# Ensure datetime type for accurate sorting/min extraction
df["login_time"] = pd.to_datetime(df["login_time"])

# Method 1: Using GroupBy aggregation
result = df.groupby("user_id", as_index=False)["login_time"].min()

# Method 2: Using Sort and Drop Duplicates
# result = df.sort_values("login_time").drop_duplicates(subset=["user_id"], keep="first")
""",
        "solution_sql": """
SELECT 
    user_id, 
    MIN(login_time) AS first_login
FROM user_logins
GROUP BY user_id;
""",
        "deep_dive": "Deduplication via Hash Aggregation (`GROUP BY` and `MIN`) processes in O(N) time complexity, making it highly efficient. Sorting the data and dropping duplicates takes O(N log N) time due to the sorting overhead. However, sorting is sometimes required if we need to retrieve the entire row associated with the minimum date rather than just the minimum value itself.",
        "big_o_explanation": "When deduplicating using hash grouping (`GROUP BY` + `MIN`), the operation evaluates each row linearly, resulting in an optimal **Time Complexity of O(N)**. If entire rows must be retrieved requiring a sort, it degrades to **O(N log N)**. **Space Complexity is O(U)** (where U is the number of unique users) to store the final deduplicated results.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Deduplication (Aggregation)",
                "scenario": "You have a table of user logins with 'user_id' and 'login_time'. We only want to know the absolute earliest login time for each user. You don't need any other columns.",
                "hint": "Since we only need the user and the time, a simple GROUP BY and MIN() aggregation will work perfectly. In Pandas, use `groupby()` and `agg()`.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 2, 2, 3],
                    "login_time": [
                        "2023-01-02 10:00:00",
                        "2023-01-01 10:00:00",
                        "2023-01-03 10:00:00",
                        "2023-01-04 10:00:00",
                        "2023-01-01 10:00:00"
                    ]
                }),
                "evaluation_criteria": [
                    "Ability to apply basic grouping and aggregation.",
                    "Selecting the correct aggregation function (min).",
                    "Renaming aggregated columns appropriately."
                ],
                "solution_code": """\
df["login_time"] = pd.to_datetime(df["login_time"])
result = df.groupby("user_id", as_index=False).agg(first_login=("login_time", "min"))
result = result.sort_values("user_id").reset_index(drop=True)
""",
                "solution_sql": """\
SELECT 
    user_id, 
    MIN(login_time) AS first_login
FROM user_logins
GROUP BY user_id
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["login_time"] = pd.to_datetime(df["login_time"])`**
- `df["login_time"]` — accesses the raw string timestamp column (`"2023-01-02 10:00:00"`, `"2023-01-01 10:00:00"`, and remaining timestamps).
- `pd.to_datetime(...)` — parses every timestamp string into `datetime64[ns]` so `.min()` compares real chronological timestamps and outputs the exact datetime dtype required by `expected_output`.
- `df["login_time"] =` — overwrites the column in place with the parsed datetime `Series`.

#### 2. Per-User Grouping & Minimum Aggregation

**`result = df.groupby("user_id", as_index=False).agg(first_login=("login_time", "min"))`**
- `result =` — binds the deduplicated per-user DataFrame to `result`.
- `df.groupby("user_id", as_index=False)` — groups all login rows by `"user_id"` via hash grouping (`O(N)`); `as_index=False` keeps `"user_id"` as a normal DataFrame column instead of promoting it to the index.
- `.agg(...)` — performs named aggregation so the output column is computed and renamed in one step.
- `first_login=("login_time", "min")` — named-aggregation tuple specifying the output column name (`first_login`), the source column (`"login_time"`), and the reduction function (`"min"`) to pick each user's earliest timestamp.

#### 3. Deterministic Final Ordering & Index Reset

**`result = result.sort_values("user_id").reset_index(drop=True)`**
- `result.sort_values("user_id")` — orders the deduplicated output rows in ascending `"user_id"` order (`1, 2, 3`) for deterministic comparison.
- `.reset_index(drop=True)` — ensures a clean `0..U-1` `RangeIndex` while discarding any prior index labels via `drop=True`.
- `result =` — stores the final sorted DataFrame back in `result` for the grading harness.

#### Putting It Together
The 5 raw login rows (user `1`: `Jan 2`, `Jan 1`; user `2`: `Jan 3`, `Jan 4`; user `3`: `Jan 1`) first have `"login_time"` converted to `datetime64[ns]`. Grouping by `"user_id"` with `first_login=("login_time", "min")` collapses those 5 rows down to 3 unique users (`1` -> `2023-01-01 10:00:00`, `2` -> `2023-01-03 10:00:00`, `3` -> `2023-01-01 10:00:00`). Sorting by `"user_id"` and resetting the index returns those 3 rows cleanly in `result`.
""",
                "full_explanation_sql": r"""
#### 1. Data Source & Grouping (`FROM` / `GROUP BY`)

**`FROM user_logins`**
- `FROM` — specifies the input login table.
- `user_logins` — raw event table at a grain of 1 row per login attempt with columns `user_id` and `login_time`.

**`GROUP BY user_id`**
- `GROUP BY user_id` — partitions all login rows into one group per distinct `user_id` using hash aggregation, collapsing the table grain from multiple logins per user down to exactly 1 row per user.

#### 2. Projection & Minimum Aggregation (`SELECT`)

**`SELECT`**
- `SELECT` — specifies the grouped key and aggregate column returned for each user group.

**`user_id,`**
- `user_id` — outputs the grouping key identifying each unique user; `,` separates it from the aggregate expression.

**`MIN(login_time) AS first_login`**
- `MIN(login_time)` — aggregate function scanning each user's group to find the chronologically earliest `login_time`.
- `AS first_login` — aliases the aggregated column to `first_login` as required by the output schema.

#### 3. Final Output Ordering (`ORDER BY`)

**`ORDER BY user_id;`**
- `ORDER BY user_id` — sorts the collapsed user rows in ascending `user_id` order (`ASC` by default) because hash-based `GROUP BY` does not guarantee deterministic output order.
- `;` — terminates the SQL statement.

#### Putting It Together
`user_logins` begins at an event grain of 5 login rows across 3 users (`user_id` `1` has `Jan 2` and `Jan 1`; `2` has `Jan 3` and `Jan 4`; `3` has `Jan 1`). `GROUP BY user_id` with `MIN(login_time) AS first_login` reduces the grain to 1 row per user (3 rows: `1` -> `2023-01-01 10:00:00`, `2` -> `2023-01-03 10:00:00`, `3` -> `2023-01-01 10:00:00`), and `ORDER BY user_id` returns those 3 deduplicated rows sorted by `1, 2, 3`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "first_login": pd.to_datetime([
                        "2023-01-01 10:00:00",
                        "2023-01-03 10:00:00",
                        "2023-01-01 10:00:00"
                    ])
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Grouping rows by user and tracking the minimum value works via hash maps and only requires a single pass over the dataframe.\n**Space Complexity:** **O(U)** where *U* is the number of unique users returned in the output.",
                "follow_up_probes": [
                    "What is the time complexity of this approach? (Expect O(N) since hashes are used for grouping).",
                    "What if the table was already sorted by user_id and login_time?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Whole Row Retrieval (Sort & Deduplicate)",
                "scenario": "Now we've added a 'device_id' column to the dataset. The analytics team wants the *entire row* associated with that first login, so we know which device they used.",
                "hint": "A simple GROUP BY won't work anymore without complicating the query. In Python, try sorting the data and dropping duplicates based on `user_id`. In SQL, use the `ROW_NUMBER()` window function.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 2, 2, 3],
                    "login_time": [
                        "2023-01-02 10:00:00",
                        "2023-01-01 10:00:00",
                        "2023-01-03 10:00:00",
                        "2023-01-04 10:00:00",
                        "2023-01-01 10:00:00"
                    ],
                    "device_id": ["mob_1", "web_1", "mob_2", "web_2", "web_3"]
                }),
                "evaluation_criteria": [
                    "Understanding the limitation of GROUP BY when needing full row context.",
                    "Using `sort_values` and `drop_duplicates(keep='first')` in Python.",
                    "Using `ROW_NUMBER()` or `RANK()` appropriately in SQL."
                ],
                "solution_code": """\
df["login_time"] = pd.to_datetime(df["login_time"])
result = df.sort_values("login_time").drop_duplicates(subset=["user_id"], keep="first")
result = result.sort_values("user_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH RankedLogins AS (
    SELECT 
        user_id, 
        login_time, 
        device_id,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC) as rn
    FROM user_logins
)
SELECT user_id, login_time, device_id
FROM RankedLogins
WHERE rn = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["login_time"] = pd.to_datetime(df["login_time"])`**
- `df["login_time"]` — accesses the `"login_time"` timestamp strings.
- `pd.to_datetime(...)` — converts every string into `datetime64[ns]` so chronological sorting orders timestamps accurately and matches `expected_output`'s dtype.
- `df["login_time"] =` — updates `"login_time"` in place on `df`.

#### 2. Chronological Sort & Whole-Row Deduplication

**`result = df.sort_values("login_time").drop_duplicates(subset=["user_id"], keep="first")`**
- `result =` — stores the deduplicated DataFrame retaining all columns (`"user_id"`, `"login_time"`, `"device_id"`).
- `df.sort_values("login_time")` — sorts all rows ascending by `"login_time"` first so every user's earliest login row appears before any of that user's later logins (avoiding the limitation of `groupby().min()`, which cannot safely pair non-grouped columns like `"device_id"` with the winning timestamp).
- `.drop_duplicates(...)` — removes subsequent duplicate rows while preserving the entire winning row intact.
- `subset=["user_id"]` — defines uniqueness strictly on `"user_id"` so only one row per user survives.
- `keep="first"` — retains the first occurrence encountered for each `"user_id"`, which is guaranteed to be the earliest login because of the preceding `.sort_values("login_time")`.

#### 3. Deterministic Final Ordering & Index Reset

**`result = result.sort_values("user_id").reset_index(drop=True)`**
- `result.sort_values("user_id")` — re-sorts the surviving rows by `"user_id"` ascending (`1, 2, 3`) instead of leaving them ordered by `"login_time"`.
- `.reset_index(drop=True)` — replaces the non-contiguous surviving row labels (e.g., `[1, 2, 4]`) with a clean `0..U-1` `RangeIndex`, dropping the old index via `drop=True`.
- `result =` — assigns the final normalized DataFrame back to `result`.

#### Putting It Together
The 5 raw rows (`user 1`: `Jan 2 / mob_1`, `Jan 1 / web_1`; `user 2`: `Jan 3 / mob_2`, `Jan 4 / web_2`; `user 3`: `Jan 1 / web_3`) first have `"login_time"` parsed to `datetime64[ns]`. Sorting by `"login_time"` puts `user 1`'s `web_1` (`Jan 1`), `user 3`'s `web_3` (`Jan 1`), and `user 2`'s `mob_2` (`Jan 3`) ahead of later logins. Calling `.drop_duplicates(subset=["user_id"], keep="first")` keeps those exact 3 full rows with their matching `device_id`s, and `.sort_values("user_id").reset_index(drop=True)` outputs them in `user_id` order `1, 2, 3`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RankedLogins` (Per-User Chronological Ranking)

**`WITH RankedLogins AS (`**
- `WITH` — starts a Common Table Expression (CTE) because SQL forbids filtering directly on a window function inside the same `WHERE` clause.
- `RankedLogins` — intermediate result set attaching a per-user rank to every login row while keeping full row context (`device_id`).
- `AS (` — opens the CTE body.

**`SELECT`**
- `SELECT` — projects all original row columns plus the computed row number without collapsing rows yet.

**`user_id,`**
- `user_id` — preserves the user identifier; `,` separates columns.

**`login_time,`**
- `login_time` — preserves the login timestamp; `,` separates columns.

**`device_id,`**
- `device_id` — carries the device associated with each login through the window calculation (something a plain `GROUP BY user_id` could not return cleanly); `,` separates columns.

**`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC) as rn`**
- `ROW_NUMBER()` — window function assigning consecutive unique integers (`1, 2, 3, ...`) within each partition.
- `OVER (...)` — defines the window partitioning and ordering rules.
- `PARTITION BY user_id` — resets the counter back to `1` for each distinct `user_id`.
- `ORDER BY login_time ASC` — ranks each user's logins from earliest to latest so `rn = 1` identifies that user's earliest login row.
- `as rn` — aliases the rank column so the outer `WHERE` clause can filter on it.

**`FROM user_logins`**
- `FROM user_logins` — reads all raw login rows from the base table.

**`)`**
- `)` — closes the `RankedLogins` CTE.

#### 2. Outer Projection, Filtering & Ordering (`SELECT` / `FROM` / `WHERE` / `ORDER BY`)

**`SELECT user_id, login_time, device_id`**
- `SELECT user_id, login_time, device_id` — projects only the three business columns and drops the helper `rn` column from the final output schema.

**`FROM RankedLogins`**
- `FROM RankedLogins` — reads from the ranked CTE where every row has an assigned `rn`.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps strictly the single earliest login row per user (`rn = 1`), collapsing the grain from all logins down to 1 whole row per user.

**`ORDER BY user_id;`**
- `ORDER BY user_id` — returns the deduplicated rows in ascending `user_id` order (`1, 2, 3`).
- `;` — ends the SQL query.

#### Putting It Together
`user_logins` enters at a grain of 1 row per login (5 rows across 3 users). Inside `RankedLogins`, `ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC)` keeps all 5 rows while tagging `user 1`'s `Jan 1 / web_1` as `rn = 1` (`Jan 2 / mob_1` as `rn = 2`), `user 2`'s `Jan 3 / mob_2` as `rn = 1` (`Jan 4 / web_2` as `rn = 2`), and `user 3`'s `Jan 1 / web_3` as `rn = 1`. The outer `WHERE rn = 1` reduces the grain to 1 full row per user (3 rows), drops `rn`, and `ORDER BY user_id` outputs `1 (web_1)`, `2 (mob_2)`, and `3 (web_3)`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "login_time": pd.to_datetime([
                        "2023-01-01 10:00:00",
                        "2023-01-03 10:00:00",
                        "2023-01-01 10:00:00"
                    ]),
                    "device_id": ["web_1", "mob_2", "web_3"]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N log N)**. By needing the entire row, we abandon hash aggregation in favor of sorting all rows chronologically before keeping the first instance per user. The sort operation inherently shifts the cost bound upwards.\n**Space Complexity:** **O(N)** due to maintaining the intermediate sorted blocks and window states.",
                "follow_up_probes": [
                    "Why is ROW_NUMBER() often preferred over joining back to the original table with the MIN date?",
                    "What is the new time and space complexity in Pandas due to sorting? (O(N log N))."
                ]
            },
            {
                "stage_number": 3,
                "title": "Deterministic Tie-Breaking",
                "scenario": "Sometimes a user logs in from two devices at the exact same millisecond. If we just sort by `login_time`, the `drop_duplicates` tie-breaker might be arbitrary. Force a deterministic tie-breaker by preferring the `device_id` alphabetically first.",
                "hint": "Expand your sorting criteria to include multiple columns. Both Pandas `sort_values()` and SQL `ORDER BY` in window functions can take multiple columns.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 2, 2, 2, 3, 3],
                    "login_time": [
                        "2023-01-02 10:00:00", 
                        "2023-01-01 10:00:00", 
                        "2023-01-03 10:00:00", 
                        "2023-01-03 10:00:00", 
                        "2023-01-04 10:00:00", 
                        "2023-01-01 10:00:00", 
                        "2023-01-02 10:00:00"
                    ],
                    "device_id": ["mob_1", "web_1", "web_2", "mob_2", "web_2b", "web_3", "mob_3"]
                }),
                "evaluation_criteria": [
                    "Applying multi-column sorting to handle edge case ties.",
                    "Ensuring deterministic output order."
                ],
                "solution_code": """\
df["login_time"] = pd.to_datetime(df["login_time"])
result = df.sort_values(["login_time", "device_id"]).drop_duplicates(subset=["user_id"], keep="first")
result = result.sort_values("user_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH RankedLogins AS (
    SELECT 
        user_id, 
        login_time, 
        device_id,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC, device_id ASC) as rn
    FROM user_logins
)
SELECT user_id, login_time, device_id
FROM RankedLogins
WHERE rn = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["login_time"] = pd.to_datetime(df["login_time"])`**
- `df["login_time"]` — accesses the `"login_time"` column containing string timestamps, including exact timestamp ties (such as user `2`'s two `2023-01-03 10:00:00` logins).
- `pd.to_datetime(...)` — converts every timestamp string into `datetime64[ns]` so primary chronological sorting operates on native timestamps and matches `expected_output`.
- `df["login_time"] =` — replaces the column in place with the parsed datetime `Series`.

#### 2. Multi-Column Deterministic Sort & Deduplication

**`result = df.sort_values(["login_time", "device_id"]).drop_duplicates(subset=["user_id"], keep="first")`**
- `result =` — binds the deduplicated whole-row DataFrame to `result`.
- `df.sort_values(["login_time", "device_id"])` — performs a two-key ascending sort: `"login_time"` is the primary sort key (earliest timestamp wins), and `"device_id"` is the secondary tie-breaker (alphabetically smaller `"device_id"` wins when timestamps are identical, so `"mob_2"` deterministically beats `"web_2"` even though `"web_2"` appeared first in the input).
- `.drop_duplicates(subset=["user_id"], keep="first")` — deduplicates by `"user_id"`, keeping the first sorted row per user (`keep="first"`) with all columns intact.

#### 3. Deterministic Final Ordering & Index Reset

**`result = result.sort_values("user_id").reset_index(drop=True)`**
- `result.sort_values("user_id")` — orders the 3 surviving user rows ascending by `"user_id"` (`1, 2, 3`) rather than leaving them in login-time order.
- `.reset_index(drop=True)` — assigns a fresh `0..U-1` `RangeIndex` and discards the scattered pre-deduplication index labels via `drop=True`.
- `result =` — stores the final sorted DataFrame in `result`.

#### Putting It Together
Among the 7 input rows, user `2` has a timestamp tie at `2023-01-03 10:00:00` between `"web_2"` (row 2) and `"mob_2"` (row 3). After `pd.to_datetime` converts `"login_time"`, `sort_values(["login_time", "device_id"])` places `"mob_2"` ahead of `"web_2"` because `"mob_2" < "web_2"` alphabetically, while user `1`'s earliest row is `Jan 1 / web_1` and user `3`'s earliest row is `Jan 1 / web_3`. Calling `.drop_duplicates(subset=["user_id"], keep="first")` keeps `(1, Jan 1, web_1)`, `(2, Jan 3, mob_2)`, and `(3, Jan 1, web_3)`, and `.sort_values("user_id").reset_index(drop=True)` outputs them in `user_id` order `1, 2, 3`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RankedLogins` (Deterministic Tie-Broken Ranking)

**`WITH RankedLogins AS (`**
- `WITH` — opens a Common Table Expression (CTE) to compute per-user window ranks before filtering in an outer `WHERE` clause.
- `RankedLogins` — named intermediate table holding all original columns plus each row's deterministic per-user rank.
- `AS (` — begins the CTE subquery.

**`SELECT`**
- `SELECT` — projects every raw column needed in the final output alongside the computed rank.

**`user_id,`**
- `user_id` — preserves the user identifier; `,` separates columns.

**`login_time,`**
- `login_time` — preserves the login timestamp; `,` separates columns.

**`device_id,`**
- `device_id` — preserves the device identifier for both tie-breaking and final row output; `,` separates columns.

**`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC, device_id ASC) as rn`**
- `ROW_NUMBER()` — assigns a unique sequential integer (`1, 2, 3, ...`) to every row in a user's partition (unlike `RANK()`, it never assigns two tied rows the same `1`).
- `OVER (...)` — specifies how partitions and sort order are constructed for the ranking.
- `PARTITION BY user_id` — restarts row numbering at `1` independently for each `user_id`.
- `ORDER BY login_time ASC, device_id ASC` — ranks primarily by earliest `login_time ASC`, then breaks exact timestamp ties deterministically by alphabetical `device_id ASC` (guaranteeing `'mob_2'` gets `rn = 1` over `'web_2'` at `2023-01-03 10:00:00` regardless of physical row order).
- `as rn` — names the rank column so the outer query can filter on it.

**`FROM user_logins`**
- `FROM user_logins` — reads all 7 raw login records from `user_logins`.

**`)`**
- `)` — closes the `RankedLogins` CTE.

#### 2. Outer Projection, Filtering & Ordering (`SELECT` / `FROM` / `WHERE` / `ORDER BY`)

**`SELECT user_id, login_time, device_id`**
- `SELECT user_id, login_time, device_id` — returns only the three domain columns, omitting the internal `rn` rank helper.

**`FROM RankedLogins`**
- `FROM RankedLogins` — reads the ranked rows produced by the CTE.

**`WHERE rn = 1`**
- `WHERE rn = 1` — retains only the top-ranked earliest (and tie-broken) login row per user, reducing the grain to 1 row per user.

**`ORDER BY user_id;`**
- `ORDER BY user_id` — emits the final deduplicated rows sorted ascending by `user_id` (`1, 2, 3`).
- `;` — terminates the SQL statement.

#### Putting It Together
`user_logins` starts at a grain of 1 row per login across 7 rows, including user `2`'s exact tie on `2023-01-03 10:00:00` (`'web_2'` vs `'mob_2'`). Inside `RankedLogins`, `PARTITION BY user_id ORDER BY login_time ASC, device_id ASC` keeps all 7 rows and deterministically assigns `rn = 1` to `(1, Jan 1, web_1)`, `(2, Jan 3, mob_2)` (beating `'web_2'`, which gets `rn = 2`), and `(3, Jan 1, web_3)`. The outer `WHERE rn = 1` collapses the grain to 3 rows (1 per user), strips `rn`, and `ORDER BY user_id` returns users `1, 2, 3`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "login_time": pd.to_datetime([
                        "2023-01-01 10:00:00",
                        "2023-01-03 10:00:00",
                        "2023-01-01 10:00:00"
                    ]),
                    "device_id": ["web_1", "mob_2", "web_3"]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N log N)**. Adding a secondary criteria (device_id) to the multi-column sort doesn't alter the core algorithmic class, heavily dictated by the initial N log N sorting constraint.\n**Space Complexity:** **O(N)** to build the fully sorted intermediate representations.",
                "follow_up_probes": [
                    "What would happen if we used `RANK()` instead of `ROW_NUMBER()` and there was a complete duplicate row?",
                    "Can you think of any scenarios where an alphabetical tie-breaker wouldn't be appropriate?"
                ]
            },
            {
                "stage_number": 4,
                "title": "Filtering with Multiple Constraints",
                "scenario": "We've added a 'status' column ('success', 'failed'). We only want the first *successful* login. However, we still need to fetch the entire row to retrieve `device_id` and handle potential time ties via alphabetical `device_id`.",
                "hint": "You need to filter out failed logins before you prioritize and deduplicate. Where is the most efficient place to perform this filter?",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 2, 2, 2, 3, 3],
                    "login_time": [
                        "2023-01-01 09:00:00", 
                        "2023-01-01 10:00:00", 
                        "2023-01-03 10:00:00", 
                        "2023-01-03 10:00:00", 
                        "2023-01-04 10:00:00", 
                        "2023-01-01 10:00:00", 
                        "2023-01-02 10:00:00"
                    ],
                    "device_id": ["mob_1", "web_1", "web_2", "mob_2", "web_2b", "web_3", "mob_3"],
                    "status": ["failed", "success", "success", "success", "success", "success", "success"]
                }),
                "evaluation_criteria": [
                    "Applying pre-filtering appropriately before window functions/sorting.",
                    "Selecting only the desired subset of data."
                ],
                "solution_code": """\
df["login_time"] = pd.to_datetime(df["login_time"])
success_df = df[df["status"] == "success"]
result = success_df.sort_values(["login_time", "device_id"]).drop_duplicates(subset=["user_id"], keep="first")
result = result.sort_values("user_id").reset_index(drop=True)
""",
                "solution_sql": """\
WITH RankedLogins AS (
    SELECT 
        user_id, 
        login_time, 
        device_id,
        status,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC, device_id ASC) as rn
    FROM user_logins
    WHERE status = 'success'
)
SELECT user_id, login_time, device_id, status
FROM RankedLogins
WHERE rn = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Parsing

**`df["login_time"] = pd.to_datetime(df["login_time"])`**
- `df["login_time"]` — accesses the `"login_time"` string timestamp column across all login attempts.
- `pd.to_datetime(...)` — converts every timestamp string into `datetime64[ns]` so chronological sorting works reliably and matches the expected output dtype.
- `df["login_time"] =` — updates `"login_time"` in place on `df`.

#### 2. Pre-Filtering Successful Logins

**`success_df = df[df["status"] == "success"]`**
- `success_df =` — binds the filtered subset DataFrame to a dedicated variable before any sorting or deduplication runs.
- `df["status"] == "success"` — vectorized boolean mask evaluating `True` only for successful login rows and `False` for `"failed"` rows (such as user `1`'s `09:00:00` failed attempt on `"mob_1"`).
- `df[...]` — boolean indexing that drops failed rows upfront; filtering *before* deduplicating is mandatory for correctness (otherwise user `1`'s earlier `09:00:00` failed login would win deduplication and then be lost) and shrinks the dataset before the `O(S log S)` sort.

#### 3. Deterministic Multi-Column Sort & Deduplication

**`result = success_df.sort_values(["login_time", "device_id"]).drop_duplicates(subset=["user_id"], keep="first")`**
- `result =` — stores the deduplicated DataFrame containing `"user_id"`, `"login_time"`, `"device_id"`, and `"status"`.
- `success_df.sort_values(["login_time", "device_id"])` — sorts only the surviving successful logins primarily by ascending `"login_time"` and secondarily by alphabetical `"device_id"` so simultaneous successful logins break ties deterministically (`"mob_2"` before `"web_2"`).
- `.drop_duplicates(subset=["user_id"], keep="first")` — keeps only the single earliest (and tie-broken) successful login row per `"user_id"`, preserving the full row context.

#### 4. Deterministic Final Ordering & Index Reset

**`result = result.sort_values("user_id").reset_index(drop=True)`**
- `result.sort_values("user_id")` — orders the surviving per-user rows ascending by `"user_id"` (`1, 2, 3`).
- `.reset_index(drop=True)` — replaces the sparse post-filter/post-dedup index labels with a contiguous `0..U-1` `RangeIndex` while dropping the old index via `drop=True`.
- `result =` — assigns the final cleaned DataFrame to `result`.

#### Putting It Together
The 7 raw rows include a `"failed"` login for user `1` at `09:00:00` (`mob_1`) followed by a `"success"` login at `10:00:00` (`web_1`), plus user `2`'s tied `"success"` logins at `2023-01-03 10:00:00` (`web_2` and `mob_2`) and user `3`'s earliest `"success"` login at `Jan 1 10:00:00` (`web_3`). First, `pd.to_datetime` converts `"login_time"`. Second, `df[df["status"] == "success"]` removes user `1`'s `09:00:00` failed row so 6 successful rows enter the sort. Third, `sort_values(["login_time", "device_id"]).drop_duplicates(subset=["user_id"], keep="first")` selects `(1, Jan 1 10:00:00, web_1, success)`, `(2, Jan 3 10:00:00, mob_2, success)`, and `(3, Jan 1 10:00:00, web_3, success)`. Finally, sorting by `"user_id"` and resetting the index returns those 3 rows in `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RankedLogins` (Pre-Filtered & Tie-Broken Ranking)

**`WITH RankedLogins AS (`**
- `WITH` — introduces a Common Table Expression (CTE) to filter, rank, and stage the data before filtering on `rn = 1`.
- `RankedLogins` — intermediate table holding only successful logins annotated with their per-user chronological rank.
- `AS (` — opens the CTE definition.

**`SELECT`**
- `SELECT` — projects all four business columns plus the window rank without collapsing rows inside the CTE.

**`user_id,`**
- `user_id` — preserves the user identifier; `,` separates columns.

**`login_time,`**
- `login_time` — preserves the login timestamp; `,` separates columns.

**`device_id,`**
- `device_id` — preserves the device used for that login; `,` separates columns.

**`status,`**
- `status` — preserves the login status (`'success'`) for the final output schema; `,` separates columns.

**`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC, device_id ASC) as rn`**
- `ROW_NUMBER()` — assigns consecutive unique integers (`1, 2, 3, ...`) within each user's partition of successful logins.
- `OVER (...)` — defines the partitioning and ordering rules for the window.
- `PARTITION BY user_id` — resets numbering to `1` for every distinct `user_id`.
- `ORDER BY login_time ASC, device_id ASC` — ranks each user's successful logins earliest-first and breaks timestamp ties deterministically by alphabetical `device_id ASC` (`'mob_2'` before `'web_2'`).
- `as rn` — aliases the rank column for the outer filter.

**`FROM user_logins`**
- `FROM user_logins` — reads the raw login table containing both `'failed'` and `'success'` attempts.

**`WHERE status = 'success'`**
- `WHERE status = 'success'` — filters out `'failed'` rows *before* `ROW_NUMBER()` executes (SQL evaluates `WHERE` prior to window functions in `SELECT`); placing this predicate here ensures user `1`'s `09:00:00` failed login never steals `rn = 1` from their `10:00:00` successful login, and avoids sorting irrelevant rows.

**`)`**
- `)` — closes the `RankedLogins` CTE.

#### 2. Outer Projection, Filtering & Ordering (`SELECT` / `FROM` / `WHERE` / `ORDER BY`)

**`SELECT user_id, login_time, device_id, status`**
- `SELECT user_id, login_time, device_id, status` — projects the four required output columns while omitting the helper `rn` column.

**`FROM RankedLogins`**
- `FROM RankedLogins` — reads the pre-filtered and ranked successful login rows from the CTE.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps strictly the first successful login row per user, reducing the grain to 1 row per user with at least one successful login.

**`ORDER BY user_id;`**
- `ORDER BY user_id` — orders the final result deterministically by `user_id` ascending (`1, 2, 3`).
- `;` — closes the SQL statement.

#### Putting It Together
`user_logins` starts at a grain of 1 row per login attempt (7 rows). Inside `RankedLogins`, `WHERE status = 'success'` first trims the table to 6 successful login rows (eliminating user `1`'s `09:00:00 / mob_1 / failed` row), and `ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_time ASC, device_id ASC)` ranks those 6 rows per user, assigning `rn = 1` to `(1, Jan 1 10:00:00, web_1, success)`, `(2, Jan 3 10:00:00, mob_2, success)` (winning the tie over `'web_2'`), and `(3, Jan 1 10:00:00, web_3, success)`. The outer `WHERE rn = 1` collapses the grain to 3 rows (1 per user), omits `rn`, and `ORDER BY user_id` returns users `1, 2, 3`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "login_time": pd.to_datetime([
                        "2023-01-01 10:00:00",
                        "2023-01-03 10:00:00",
                        "2023-01-01 10:00:00"
                    ]),
                    "device_id": ["web_1", "mob_2", "web_3"],
                    "status": ["success", "success", "success"]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N + S log S)** where *N* is the total rows and *S* is the number of successful logins. The linear O(N) pre-filter eliminates irrelevant records before the heavier O(S log S) sorting runs. This is realistically faster than sorting the entire un-filtered table first.\n**Space Complexity:** **O(S)** limiting memory usage to the much smaller subset of successful rows.",
                "follow_up_probes": [
                    "If we removed the `WHERE status = 'success'` filter but partitioned by `user_id` and `status`, how would that change the result?",
                    "Does performing the filter *before* the sort have a significant implication on performance?"
                ]
            }
        ]
    }
