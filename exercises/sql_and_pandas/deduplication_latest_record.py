import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['deduplication', 'window-functions', 'scd-type-2', 'sql', 'pandas'],
        "title": "Deduplication (Latest Record)",
        "description": "Given a dataset of user logins, remove duplicate entries for each user, keeping ONLY their most recent login based on the 'login_timestamp'.",
        "data": pd.DataFrame({
            "user_id": [1, 2, 1, 3, 2],
            "login_timestamp": [
                "2023-01-01 10:00:00", 
                "2023-01-01 11:30:00", 
                "2023-01-02 09:15:00", 
                "2023-01-02 14:00:00", 
                "2023-01-01 08:00:00"
            ]
        }),
        "table_name": "user_logins",
        "allowed_modes": ["Python", "SQL"],
        "hint_python": "Convert the timestamp column to datetime. Sort the DataFrame by timestamp, then use `drop_duplicates()` specifying the subset and the `keep` parameter.",
        "hint_sql": "Use the `ROW_NUMBER()` window function grouped (`PARTITION BY`) by the user ID, ordering by the timestamp in descending order.",
        "solution_python": '''\n# 1. Ensure datetime type\ndf["login_timestamp"] = pd.to_datetime(df["login_timestamp"])\n\n# 2. Sort by timestamp, then drop duplicates keeping the last one (latest)\nresult = df.sort_values("login_timestamp").drop_duplicates(subset=["user_id"], keep="last")\n''',
        "solution_sql": '''\nWITH RankedLogins AS (\n    SELECT \n        user_id, \n        login_timestamp,\n        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY login_timestamp DESC) as rank\n    FROM user_logins\n)\nSELECT \n    user_id, \n    login_timestamp \nFROM RankedLogins \nWHERE rank = 1;\n''',
        "deep_dive": "In Pandas, `drop_duplicates` is heavily optimized in C, making it incredibly fast: O(N log N) dominated by the initial sorting. In SQL, utilizing `ROW_NUMBER()` is a widely established pattern for handling Slowly Changing Dimensions (SCD Type 2) or isolating 'last-known-good' states. It outperforms explicit `GROUP BY MAX()` self-joins on larger datasets heavily favored in massive distributed databases like Snowflake.",
        "big_o_explanation": "Time Complexity: O(N log N) in both Python and SQL. Python requires a full `.sort_values()` before dropping duplicates, which scales as O(N log N). SQL utilizes `ROW_NUMBER() OVER(PARTITION BY ... ORDER BY ...)` which also dictates an internal sort operation on the partition. Space Complexity: O(N) since sorting large datasets and maintaining the window state require holding the data in memory. This is optimized relative to O(N^2) Cartesian products that occur with naive unstructured self-joins.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Timestamp Max",
                "scenario": "We just need to know the latest login time for each user. Return a dataframe containing only the user_id and their most recent login timestamp.",
                "hint": "Use a group-by operation to find the maximum timestamp for each user.",
                "data": pd.DataFrame({
                    "user_id": [1, 2, 1, 3, 2],
                    "login_timestamp": [
                        "2023-01-01 10:00:00", 
                        "2023-01-01 11:30:00", 
                        "2023-01-02 09:15:00", 
                        "2023-01-02 14:00:00", 
                        "2023-01-01 08:00:00"
                    ]
                }),
                "evaluation_criteria": [
                    "Candidate understands basic aggregation grouping by user_id.",
                    "Candidate computes the maximum login_timestamp correctly."
                ],
                "solution_code": """\\
df["login_timestamp"] = pd.to_datetime(df["login_timestamp"])
result = df.groupby("user_id", as_index=False)["login_timestamp"].max()
""",
                "solution_sql": """
SELECT 
    user_id, 
    MAX(login_timestamp) AS login_timestamp
FROM user_logins
GROUP BY user_id
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Type Conversion

**`df["login_timestamp"] = pd.to_datetime(df["login_timestamp"])`**
- `df["login_timestamp"] =` — overwrites the `"login_timestamp"` column in `df` with the converted datetime Series so subsequent aggregations operate on true timestamps.
- `pd.to_datetime(...)` — Pandas parser that converts ISO timestamp strings (such as `"2023-01-01 10:00:00"`) into native `datetime64[ns]` values, preventing fragile lexicographical string comparisons and matching the `datetime64[ns]` dtype of `expected_output`.
- `df["login_timestamp"]` — bracket lookup selecting the raw string Series of login timestamps to parse.

#### 2. Per-User Maximum Aggregation

**`result = df.groupby("user_id", as_index=False)["login_timestamp"].max()`**
- `result =` — binds the deduplicated summary DataFrame to the expected output variable `result`.
- `df.groupby("user_id", as_index=False)` — groups rows by unique `"user_id"` keys (`1`, `2`, `3`); setting `as_index=False` keeps `"user_id"` as a regular output column rather than turning it into the DataFrame index (while `groupby`'s default `sort=True` orders user IDs ascending).
- `["login_timestamp"]` — projects the `DataFrameGroupBy` object onto just the `"login_timestamp"` column so `.max()` runs exclusively on login times.
- `.max()` — selects the chronologically latest timestamp within each user group, reducing multiple login rows per user into a single record.

#### Putting It Together
The 5 raw rows in `df` first have their `"login_timestamp"` strings parsed into `datetime64[ns]`. Grouping by `"user_id"` with `as_index=False` places user `1`'s two logins (`2023-01-01 10:00:00` and `2023-01-02 09:15:00`) into one bucket, user `2`'s two logins (`2023-01-01 11:30:00` and `2023-01-01 08:00:00`) into a second bucket, and user `3`'s single login (`2023-01-02 14:00:00`) into a third. Calling `.max()` keeps `2023-01-02 09:15:00`, `2023-01-01 11:30:00`, and `2023-01-02 14:00:00` respectively, assigning the 3-row `(user_id, login_timestamp)` DataFrame to `result`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM user_logins`**
- `FROM` — specifies the input relation read by the query before any grouping or aggregation executes.
- `user_logins` — event-level login table containing one row per login occurrence (`user_id`, `login_timestamp`).

#### 2. Grouping (`GROUP BY`)

**`GROUP BY user_id`**
- `GROUP BY` — collapses all rows sharing the same grouping key into a single bucket so aggregate functions can summarize each user independently.
- `user_id` — grouping key defining the target output grain of one row per distinct user (`1`, `2`, `3`).

#### 3. Projection & Aggregation (`SELECT`)

**`SELECT`**
- `SELECT` — declares the columns and aggregate expressions emitted for each user group.

**`user_id,`**
- `user_id` — outputs the grouping key identifying which user each summary row represents; the trailing comma separates it from the next projected expression.

**`MAX(login_timestamp) AS login_timestamp`**
- `MAX(login_timestamp)` — aggregate function scanning all `login_timestamp` values inside each user's group and returning the latest (largest) timestamp.
- `AS login_timestamp` — aliases the computed aggregate back to `login_timestamp` so the output schema matches the expected column name cleanly.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY user_id;`**
- `ORDER BY` — sorts the post-aggregation result rows deterministically.
- `user_id` — ascending sort key (default `ASC`) returning users in `1, 2, 3` order; `;` terminates the SQL statement.

#### Putting It Together
The query starts at the event grain of 5 rows in `user_logins` (two logins for user `1`, two for user `2`, and one for user `3`). `GROUP BY user_id` reduces the table grain to 3 user buckets, and `MAX(login_timestamp)` extracts `2023-01-02 09:15:00` for user `1`, `2023-01-01 11:30:00` for user `2`, and `2023-01-02 14:00:00` for user `3`. Finally, `ORDER BY user_id` emits those 3 deduplicated rows sorted cleanly by user ID.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "login_timestamp": pd.to_datetime([
                        "2023-01-02 09:15:00", 
                        "2023-01-01 11:30:00", 
                        "2023-01-02 14:00:00"
                    ])
                }),
                "big_o_explanation": "Time Complexity: O(N). A `GROUP BY` with an aggregation function (`MAX`) performs a single linear pass over the dataset hashing the keys and tracking the highest value. Space Complexity: O(U) where U is the number of unique users, determining the size of the final output. This leverages SQL/Pandas highly optimized hash maps instead of sorting, offering exceptional performance when contextual columns (like 'device_type') are not needed.",
                "follow_up_probes": [
                    "What is the time complexity of this operation in Python and SQL?",
                    "If a user logged in exactly at the same time from two different devices, what does this output?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Full Record Deduplication",
                "scenario": "Now we need the ENTIRE login record (including the device type) for the latest login. A simple GROUP BY MAX won't work anymore without joins. How can you get the full row?",
                "hint": "Sort the data by the timestamp first, then use a strategy to drop duplicate rows based on user_id while keeping the last occurrence. In SQL, use the ROW_NUMBER() window function.",
                "data": pd.DataFrame({
                    "user_id": [1, 2, 1, 3, 2],
                    "login_timestamp": [
                        "2023-01-01 10:00:00", 
                        "2023-01-01 11:30:00", 
                        "2023-01-02 09:15:00", 
                        "2023-01-02 14:00:00", 
                        "2023-01-01 08:00:00"
                    ],
                    "device_type": ["Mobile", "Tablet", "Desktop", "Desktop", "Mobile"]
                }),
                "evaluation_criteria": [
                    "Candidate recognizes that retaining other columns requires a different approach than simple aggregation.",
                    "In Python, candidate uses `sort_values` followed by `drop_duplicates(keep='last')`.",
                    "In SQL, candidate utilizes `ROW_NUMBER() OVER(PARTITION BY ... ORDER BY ... DESC)`."
                ],
                "solution_code": """\\
df["login_timestamp"] = pd.to_datetime(df["login_timestamp"])
result = df.sort_values(["user_id", "login_timestamp"]).drop_duplicates(subset=["user_id"], keep="last").reset_index(drop=True)
""",
                "solution_sql": """
WITH RankedLogins AS (
    SELECT 
        user_id, 
        login_timestamp,
        device_type,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY login_timestamp DESC) as rank
    FROM user_logins
)
SELECT 
    user_id, 
    login_timestamp,
    device_type
FROM RankedLogins 
WHERE rank = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Type Conversion

**`df["login_timestamp"] = pd.to_datetime(df["login_timestamp"])`**
- `df["login_timestamp"] =` — replaces the raw string column `"login_timestamp"` in `df` with parsed datetime values in place.
- `pd.to_datetime(...)` — converts ISO timestamp strings into native `datetime64[ns]` objects so sorting compares true chronological order rather than raw text.
- `df["login_timestamp"]` — selects the `"login_timestamp"` Series from `df` as input to the parser.

#### 2. Full-Row Sort, Deduplication & Index Reset

**`result = df.sort_values(["user_id", "login_timestamp"]).drop_duplicates(subset=["user_id"], keep="last").reset_index(drop=True)`**
- `result =` — stores the final deduplicated 3-column DataFrame in `result`.
- `df.sort_values(["user_id", "login_timestamp"])` — sorts whole rows ascending first by `"user_id"` (ensuring deterministic `1, 2, 3` output order) and second by `"login_timestamp"` (placing each user's most recent login at the bottom of that user's slice while keeping `"device_type"` aligned with its timestamp).
- `.drop_duplicates(subset=["user_id"], keep="last")` — removes duplicate rows sharing the same `"user_id"`; `subset=["user_id"]` restricts duplicate detection to the user key alone, and `keep="last"` retains the final row per user (the latest login and its matching `"device_type"`).
- `.reset_index(drop=True)` — replaces the scattered original row indices (e.g., `2`, `1`, `3`) with a contiguous `0, 1, 2` `RangeIndex`; `drop=True` discards the old index instead of inserting it as a new column.

#### Putting It Together
All 5 input rows first convert `"login_timestamp"` to `datetime64[ns]`. Sorting by `["user_id", "login_timestamp"]` orders user `1` as `2023-01-01 10:00:00 (Mobile)` followed by `2023-01-02 09:15:00 (Desktop)`, user `2` as `2023-01-01 08:00:00 (Mobile)` followed by `2023-01-01 11:30:00 (Tablet)`, and user `3` as `2023-01-02 14:00:00 (Desktop)`. `.drop_duplicates(subset=["user_id"], keep="last")` keeps the final row of each user block (`Desktop`, `Tablet`, `Desktop`), and `.reset_index(drop=True)` produces the clean 3-row DataFrame assigned to `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RankedLogins` (Per-User Recency Ranking)

**`WITH RankedLogins AS (`**
- `WITH` — opens a Common Table Expression (CTE) block so window-function ranks can be filtered in an outer `WHERE` clause (SQL forbids filtering window outputs directly in the same `WHERE`).
- `RankedLogins` — descriptive CTE name representing login rows annotated with per-user recency ranks.
- `AS (` — begins the subquery definition for `RankedLogins`.

**`SELECT`**
- `SELECT` — projects all original login attributes alongside the newly computed window rank.

**`user_id,`**
- `user_id` — carries the user identifier through to the outer query; the comma separates projected columns.

**`login_timestamp,`**
- `login_timestamp` — retains each event's timestamp alongside its user and device metadata.

**`device_type,`**
- `device_type` — preserves the paired device column (`'Mobile'`, `'Tablet'`, `'Desktop'`) that a plain `GROUP BY user_id` could not carry without a join.

**`ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY login_timestamp DESC) as rank`**
- `ROW_NUMBER()` — window function assigning a unique sequential integer (`1, 2, 3...`) to each row inside its partition without collapsing rows.
- `OVER(...)` — defines the window frame over which `ROW_NUMBER()` evaluates.
- `PARTITION BY user_id` — resets the sequence counter back to `1` independently for every distinct `user_id`.
- `ORDER BY login_timestamp DESC` — sorts each user's logins from newest to oldest (`DESC`) so the most recent login receives `rank = 1`.
- `as rank` — aliases the generated window number so the outer query can filter on it.

**`FROM user_logins`**
- `FROM user_logins` — reads all 5 raw event rows from the `user_logins` table into the window calculation.

**`)`**
- `)` — closes the `RankedLogins` CTE definition.

#### 2. Outer Query: Source & Filtering (`FROM` / `WHERE`)

**`FROM RankedLogins`**
- `FROM RankedLogins` — reads the rank-annotated rows produced by the CTE.

**`WHERE rank = 1`**
- `WHERE` — filters out older login records after window evaluation completes.
- `rank = 1` — keeps strictly the top-ranked (most recent) login row per user, deduplicating the dataset to one row per `user_id`.

#### 3. Final Projection (`SELECT`)

**`SELECT`**
- `SELECT` — specifies the final columns returned to the caller, intentionally omitting the helper `rank` column.

**`user_id,`**
- `user_id` — outputs the deduplicated user ID.

**`login_timestamp,`**
- `login_timestamp` — outputs that user's latest login timestamp.

**`device_type`**
- `device_type` — outputs the exact device used during that latest login.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY user_id;`**
- `ORDER BY user_id` — sorts the surviving deduplicated rows in ascending `user_id` order (`1, 2, 3`); `;` terminates the query.

#### Putting It Together
`user_logins` starts at 5 event-level rows. Inside `RankedLogins`, grain stays at 5 rows while `ROW_NUMBER()` labels user `1`'s `2023-01-02 09:15:00` (`Desktop`) as `rank = 1` and `2023-01-01 10:00:00` (`Mobile`) as `rank = 2`, user `2`'s `11:30:00` (`Tablet`) as `1` and `08:00:00` (`Mobile`) as `2`, and user `3`'s `14:00:00` (`Desktop`) as `1`. The outer `WHERE rank = 1` collapses grain to 1 row per user (3 rows), strips the helper `rank` column, and `ORDER BY user_id` returns users `1`, `2`, and `3` with their full latest records intact.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "login_timestamp": pd.to_datetime([
                        "2023-01-02 09:15:00", 
                        "2023-01-01 11:30:00", 
                        "2023-01-02 14:00:00"
                    ]),
                    "device_type": ["Desktop", "Tablet", "Desktop"]
                }),
                "big_o_explanation": "Time Complexity: O(N log N). Because we need to retain an adjacent column ('device_type'), a simple linear aggregate is impossible without complex joins. We must sort the dataset first (O(N log N)) using `.sort_values()` or `ROW_NUMBER()`. Space Complexity: O(N) to hold the sorted partitions. This is a crucial trade-off: we sacrifice O(N) speed for O(N log N) speed to guarantee the integrity of full-row extraction context.",
                "follow_up_probes": [
                    "Why is `ROW_NUMBER()` preferred over a self-join with a subquery of max timestamps in modern data warehouses?",
                    "How does the performance of sorting compare to a hash-based group by?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Handling Ties",
                "scenario": "What if a user's device sends two login events at the EXACT same second? We want the deduplication to be deterministic. If timestamps are tied, prioritize the login based on 'device_type' alphabetically descending (e.g., 'Mobile' beats 'Desktop').",
                "hint": "You need to add a secondary sorting key to your existing logic.",
                "data": pd.DataFrame({
                    "user_id": [1, 1, 2, 3],
                    "login_timestamp": [
                        "2023-01-02 09:15:00", 
                        "2023-01-02 09:15:00", 
                        "2023-01-01 11:30:00", 
                        "2023-01-02 14:00:00"
                    ],
                    "device_type": ["Desktop", "Mobile", "Tablet", "Desktop"]
                }),
                "evaluation_criteria": [
                    "Candidate successfully implements multiple sorting conditions.",
                    "Candidate correctly considers the sort order required to make 'Mobile' (M) rank higher than 'Desktop' (D) when kept last or ranked number one."
                ],
                "solution_code": """\\
df["login_timestamp"] = pd.to_datetime(df["login_timestamp"])
result = df.sort_values(["user_id", "login_timestamp", "device_type"]).drop_duplicates(subset=["user_id"], keep="last").reset_index(drop=True)
""",
                "solution_sql": """
WITH RankedLogins AS (
    SELECT 
        user_id, 
        login_timestamp,
        device_type,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY login_timestamp DESC, device_type DESC) as rank
    FROM user_logins
)
SELECT 
    user_id, 
    login_timestamp,
    device_type
FROM RankedLogins 
WHERE rank = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Type Conversion

**`df["login_timestamp"] = pd.to_datetime(df["login_timestamp"])`**
- `df["login_timestamp"] =` — overwrites the `"login_timestamp"` column in `df` with native datetime objects.
- `pd.to_datetime(...)` — parses raw ISO timestamp strings into `datetime64[ns]` values so chronological tie detection and sorting are accurate and match `expected_output`.
- `df["login_timestamp"]` — selects the input string Series of login timestamps.

#### 2. Multi-Key Deterministic Sort, Deduplication & Index Reset

**`result = df.sort_values(["user_id", "login_timestamp", "device_type"]).drop_duplicates(subset=["user_id"], keep="last").reset_index(drop=True)`**
- `result =` — assigns the deterministically deduplicated DataFrame to `result`.
- `df.sort_values(["user_id", "login_timestamp", "device_type"])` — sorts every row ascending across three priority keys:
  - `"user_id"` groups each user's rows together in ascending `1, 2, 3` order.
  - `"login_timestamp"` places the latest timestamp at the end of each user's block.
  - `"device_type"` acts as the deterministic tie-breaker when timestamps match: sorting ascending puts `"Desktop"` (`'D'`) before `"Mobile"` (`'M'`), placing the alphabetically highest device last so `keep="last"` prioritizes `"Mobile"` over `"Desktop"`.
- `.drop_duplicates(subset=["user_id"], keep="last")` — deduplicates solely on `"user_id"` (`subset=["user_id"]`) and retains the final row in each user's sorted group (`keep="last"`), which is guaranteed to be the latest timestamp and, on ties, the alphabetically greatest `"device_type"`.
- `.reset_index(drop=True)` — renumbers the surviving rows to a clean `0, 1, 2` `RangeIndex` while `drop=True` prevents the previous index labels from becoming an extra column.

#### Putting It Together
The 4 input rows first convert `"login_timestamp"` to `datetime64[ns]`. For user `1`, both rows share the exact timestamp `2023-01-02 09:15:00`, one with `"Desktop"` and one with `"Mobile"`. Sorting ascending by `["user_id", "login_timestamp", "device_type"]` orders user `1`'s `"Desktop"` row before `"Mobile"`, followed by user `2` (`2023-01-01 11:30:00`, `"Tablet"`) and user `3` (`2023-01-02 14:00:00`, `"Desktop"`). `.drop_duplicates(subset=["user_id"], keep="last")` selects user `1`'s `"Mobile"` row along with users `2` and `3`, and `.reset_index(drop=True)` assigns the final 3-row DataFrame to `result`.
""",
                "full_explanation_sql": r"""
#### 1. CTE: `RankedLogins` (Recency Ranking with Deterministic Tie-Breaking)

**`WITH RankedLogins AS (`**
- `WITH` — begins a Common Table Expression (CTE) so the window rank computed inside can be filtered by the outer query's `WHERE` clause.
- `RankedLogins` — names the temporary ranked result set.
- `AS (` — opens the CTE body.

**`SELECT`**
- `SELECT` — declares the columns carried forward from `user_logins` plus the deterministic rank column.

**`user_id,`**
- `user_id` — preserves the user identifier on each row.

**`login_timestamp,`**
- `login_timestamp` — preserves each event's login timestamp.

**`device_type,`**
- `device_type` — preserves the device label so full login context survives deduplication.

**`ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY login_timestamp DESC, device_type DESC) as rank`**
- `ROW_NUMBER()` — assigns a unique rank (`1, 2, ...`) per row inside each partition, ensuring strictly one winner even when timestamps tie.
- `OVER(...)` — defines the partitioning and multi-key sort order for the window.
- `PARTITION BY user_id` — restarts ranking at `1` separately for every user.
- `ORDER BY login_timestamp DESC, device_type DESC` — orders each user's rows primarily by newest timestamp first (`login_timestamp DESC`) and breaks exact timestamp ties by sorting `device_type` alphabetically descending (`device_type DESC`), guaranteeing `'Mobile'` ranks ahead of `'Desktop'`.
- `as rank` — names the window-function output column so the outer `WHERE` clause can filter it.

**`FROM user_logins`**
- `FROM user_logins` — supplies all 4 raw login events (including user `1`'s two tied events) into the window computation.

**`)`**
- `)` — closes the `RankedLogins` CTE.

#### 2. Outer Query: Source & Filtering (`FROM` / `WHERE`)

**`FROM RankedLogins`**
- `FROM RankedLogins` — reads the ranked rows produced by the CTE.

**`WHERE rank = 1`**
- `WHERE rank = 1` — keeps only the single highest-priority login per user, dropping losing tie rows and older logins.

#### 3. Final Projection (`SELECT`)

**`SELECT`**
- `SELECT` — chooses the exact three columns required in the output, excluding the internal `rank` helper column.

**`user_id,`**
- `user_id` — outputs each unique user ID.

**`login_timestamp,`**
- `login_timestamp` — outputs the winning login timestamp.

**`device_type`**
- `device_type` — outputs the winning tie-broken device type.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY user_id;`**
- `ORDER BY user_id` — orders the deduplicated rows ascending by `user_id` (`1, 2, 3`); `;` terminates the SQL statement.

#### Putting It Together
`user_logins` begins at 4 event-level rows, with user `1` having two identical timestamps (`2023-01-02 09:15:00`) for `'Desktop'` and `'Mobile'`. `RankedLogins` keeps all 4 rows at event grain while assigning `rank = 1` to `(1, 2023-01-02 09:15:00, 'Mobile')` and `rank = 2` to `(1, 2023-01-02 09:15:00, 'Desktop')` via `device_type DESC`, plus `rank = 1` to user `2` (`'Tablet'`) and user `3` (`'Desktop'`). Filtering `WHERE rank = 1` shrinks grain to 1 row per user (3 rows), drops `rank`, and `ORDER BY user_id` outputs users `1`, `2`, and `3` deterministically.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [1, 2, 3],
                    "login_timestamp": pd.to_datetime([
                        "2023-01-02 09:15:00", 
                        "2023-01-01 11:30:00", 
                        "2023-01-02 14:00:00"
                    ]),
                    "device_type": ["Mobile", "Tablet", "Desktop"]
                }),
                "big_o_explanation": "Time Complexity: O(N log N). Adding an additional column (`device_type`) to the sorting directive mathematically increases the number of evaluations the sorting algorithm must make, but it doesn't change the asymptotic O(N log N) bounds. Space Complexity: O(N). Consolidating all tie-breaking deterministic rules into the single initial sorting pass remains vastly superior to running multiple filtering query waves.",
                "follow_up_probes": [
                    "Are sorting operations stable in Pandas / SQL by default?",
                    "What if there are 3 fully identical rows with the exact same timestamp and device_type, does your solution still work perfectly?"
                ]
            }
        ]
    }
