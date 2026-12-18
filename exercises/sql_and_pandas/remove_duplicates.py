import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid', 'senior'],
        "tags": ['deduplication', 'window-functions', 'cte', 'sql', 'pandas'],
        "title": "Remove Duplicates",
        "subtitle": "Window Functions, GROUP BY, Common Table Expressions (CTEs), Pandas Aggregation",
        "description": "Given a dataset of users, some users appear multiple times with different email addresses. Keep only the row with the most recently updated email address for each user_id. Remove the duplicate user rows.",
        "data": pd.DataFrame({
            "user_id": [101, 101, 102, 103, 101, 102],
            "email": ["old@a.com", "new@a.com", "b@b.com", "c@c.com", "fail@a.com", "new_b@b.com"],
            "updated_at": [
                "2023-01-01", "2023-02-15", "2023-01-10", 
                "2023-03-01", "2022-12-01", "2023-04-20"
            ]
        }),
        "table_name": "user_records",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Sort the DataFrame by 'user_id' and 'updated_at' (descending). Then use the DataFrame `.drop_duplicates()` method, specifying a subset constraint on 'user_id' and keeping the 'first' instance.",
        "hint_sql": "Use the `ROW_NUMBER()` window function. Partition by 'user_id' and order by 'updated_at' descending. Then, filter where the row number equals 1. You will need a CTE or subquery.",
        "solution_python": """
df["updated_at"] = pd.to_datetime(df["updated_at"])

# Sort by user_id and then chronologically descending
df = df.sort_values(by=["user_id", "updated_at"], ascending=[True, False])

# Drop duplicates keeping the highest chronological value
result = df.drop_duplicates(subset=["user_id"], keep="first").reset_index(drop=True)
""",
        "solution_sql": """
WITH RankedUsers AS (
    SELECT 
        user_id,
        email,
        updated_at,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY updated_at DESC) as rn
    FROM user_records
)
SELECT 
    user_id,
    email,
    updated_at
FROM RankedUsers
WHERE rn = 1;
""",
        "deep_dive": "The Python `drop_duplicates` backed by sorting is highly readable. The sort dictates the O(N log N) performance hit. In SQL, the `ROW_NUMBER()` function allows us to maintain the entire row's context (like the email) while aggregating based on another column (`updated_at`). Using a simple `GROUP BY` and `MAX(updated_at)` makes it hard to fetch the correct corresponding email if multiple emails exist per user, which is why window functions are superior for contextual deduplication.",
        "big_o_explanation": "Time Complexity: O(N log N) in Python due to `.sort_values()` across the entire dataframe. In SQL, `ROW_NUMBER() OVER(PARTITION BY ... ORDER BY ...)` also inherently relies on a sorting operation under the hood, making it O(N log N) within each partition. Space Complexity: O(N) to hold the DataFrames and window partitions context in memory. The optimization here is replacing self-joins or nested queries with window functions/sorts, extracting the exact row context chronologically without Cartesian product explosions.",
        
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Latest Update Date per User",
                "scenario": "Before we retrieve the full user record, let's start simple. Can you return each `user_id` and their most recent `updated_at` date? We do not need the email yet.",
                "hint": "In Python, group by `user_id` and find the maximum of the `updated_at` column. In SQL, use a basic `GROUP BY`.",
                "data": pd.DataFrame({
                    "user_id": [101, 101, 102, 103, 101],
                    "email": ["old@a.com", "new@a.com", "b@b.com", "c@c.com", "fail@a.com"],
                    "updated_at": ["2023-01-01", "2023-02-15", "2023-01-10", "2023-03-01", "2022-12-01"]
                }),
                "evaluation_criteria": [
                    "Understands basic aggregation logic",
                    "Can correctly implement `groupby` + `max()` in Pandas or `MAX()` with `GROUP BY` in SQL"
                ],
                "solution_code": """\\
df["updated_at"] = pd.to_datetime(df["updated_at"])
result = df.groupby("user_id")["updated_at"].max().reset_index()
""",
                "solution_sql": """
SELECT 
    user_id, 
    MAX(updated_at) as updated_at
FROM user_records
GROUP BY user_id
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Normalization

**`df["updated_at"] = pd.to_datetime(df["updated_at"])`**
- `df["updated_at"] =` — overwrites the `"updated_at"` column in place with true datetime values.
- `pd.to_datetime(...)` — parses ISO date strings like `"2023-02-15"` into Pandas `datetime64[ns]` timestamps so chronological comparisons (`max()`) and the output column dtype match `expected_output` instead of relying on raw string ordering.

#### 2. Per-User Maximum Aggregation

**`result = df.groupby("user_id")["updated_at"].max().reset_index()`**
- `result =` — binds the final two-column DataFrame expected by the grading harness.
- `df.groupby("user_id")` — partitions all 5 rows into one group per distinct `user_id` (`101`, `102`, `103`), sorting group keys ascending by default.
- `["updated_at"]` — isolates only the timestamp column so `email` is omitted as requested in Stage 1.
- `.max()` — computes the latest chronological timestamp within each user's group in a single linear pass.
- `.reset_index()` — converts the `user_id` index back into a standard DataFrame column, producing columns `["user_id", "updated_at"]`.

#### Putting It Together
First, `pd.to_datetime` converts the 5 date strings into `datetime64[ns]` values. Grouping by `user_id` collects user `101`'s three dates (`2023-01-01`, `2023-02-15`, `2022-12-01`) and selects `2023-02-15`, keeps user `102`'s single date `2023-01-10`, and keeps user `103`'s single date `2023-03-01`. `.reset_index()` assembles the 3-row `result` DataFrame sorted by `user_id`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table & Grouping (`FROM` / `GROUP BY`)

**`FROM user_records`**
- `FROM user_records` — scans the base table holding 5 user email update rows across `user_id` `101`, `102`, and `103`.

**`GROUP BY user_id`**
- `GROUP BY user_id` — collapses multiple update rows for the same user into a single bucket per distinct `user_id` so aggregate functions compute one summary value per user.

#### 2. Projection & Aggregation (`SELECT`)

**`SELECT`**
- `SELECT` — declares the columns returned for each user bucket.

**`user_id,`**
- `user_id,` — outputs the grouping key identifying each user.

**`MAX(updated_at) as updated_at`**
- `MAX(updated_at)` — finds the most recent update date within each user's bucket (ISO `YYYY-MM-DD` dates sort identically chronologically and lexicographically).
- `as updated_at` — aliases the aggregated column back to `updated_at` to match the required output schema.

#### 3. Final Ordering (`ORDER BY`)

**`ORDER BY user_id;`**
- `ORDER BY user_id` — sorts the aggregated user rows in ascending `user_id` order (`101`, `102`, `103`) for deterministic output; `;` terminates the query.

#### Putting It Together
The grain starts at 5 individual event rows in `user_records` (three rows for `101`, one for `102`, one for `103`). `GROUP BY user_id` compresses the grain to 1 row per user (3 rows total), `MAX(updated_at)` picks `'2023-02-15'` for `101`, `'2023-01-10'` for `102`, and `'2023-03-01'` for `103`, and `ORDER BY user_id` returns them in ascending user order.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [101, 102, 103],
                    "updated_at": pd.to_datetime(["2023-02-15", "2023-01-10", "2023-03-01"])
                }),
                "big_o_explanation": "Time Complexity: O(N) in python `groupby(...).max()` and SQL `GROUP BY`. Aggregation functions perform a single pass over the dataset hashing and tracking the running maximum. Space Complexity: O(U) where U is the number of unique users for the output. Because we don't need the corresponding 'email' context column, avoiding a full table sort yields massive performance benefits.",
                "follow_up_probes": [
                    "What happens if a user has no records in the table? (Trick question: they wouldn't be grouped)",
                    "Is it guaranteed that the resulting records are sorted by user_id?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Full Record of Latest Update",
                "scenario": "Great. Now the product team actually needs the specific email address associated with that most recent update. Return the full row (`user_id`, `email`, `updated_at`) for the latest update per user.",
                "hint": "A simple `GROUP BY` won't work easily here to fetch the `email`. In Python, try sorting and dropping duplicates. In SQL, you will need a window function like `ROW_NUMBER()`.",
                "data": pd.DataFrame({
                    "user_id": [101, 101, 102, 103, 101, 102],
                    "email": ["old@a.com", "new@a.com", "b@b.com", "c@c.com", "fail@a.com", "new_b@b.com"],
                    "updated_at": [
                        "2023-01-01", "2023-02-15", "2023-01-10", 
                        "2023-03-01", "2022-12-01", "2023-04-20"
                    ]
                }),
                "evaluation_criteria": [
                    "Identifies that `GROUP BY` is insufficient for retrieving parallel context columns",
                    "Can implement `ROW_NUMBER()` in SQL",
                    "Understands how `.sort_values()` combined with `.drop_duplicates()` achieves contextual deduplication in Python"
                ],
                "solution_code": """\\
df["updated_at"] = pd.to_datetime(df["updated_at"])
df = df.sort_values(by=["user_id", "updated_at"], ascending=[True, False])
result = df.drop_duplicates(subset=["user_id"], keep="first").reset_index(drop=True)
""",
                "solution_sql": """
WITH RankedUsers AS (
    SELECT 
        user_id,
        email,
        updated_at,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY updated_at DESC) as rn
    FROM user_records
)
SELECT 
    user_id,
    email,
    updated_at
FROM RankedUsers
WHERE rn = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Normalization

**`df["updated_at"] = pd.to_datetime(df["updated_at"])`**
- `df["updated_at"] =` — replaces the raw string column with parsed timestamp values in place.
- `pd.to_datetime(df["updated_at"])` — converts strings like `"2023-04-20"` into `datetime64[ns]` objects so sorting is genuinely chronological and the output column dtype matches `expected_output`.

#### 2. Multi-Column Chronological Sorting

**`df = df.sort_values(by=["user_id", "updated_at"], ascending=[True, False])`**
- `df =` — binds the newly sorted DataFrame (since `sort_values` returns a new DataFrame by default).
- `.sort_values(...)` — reorders rows while keeping each row's `email` paired with its corresponding `updated_at` timestamp (solving the context-preservation problem that `groupby().max()` cannot handle directly).
- `by=["user_id", "updated_at"]` — sorts primarily by `"user_id"` so each user's records sit contiguously, and secondarily by `"updated_at"` within each user.
- `ascending=[True, False]` — orders `user_id` ascending (`101`, `102`, `103`) and `updated_at` **descending** (`False`), placing every user's newest update in the very first row for that user.

#### 3. Contextual Deduplication & Index Reset

**`result = df.drop_duplicates(subset=["user_id"], keep="first").reset_index(drop=True)`**
- `result =` — stores the deduplicated output DataFrame expected by the evaluator.
- `.drop_duplicates(...)` — scans the sorted DataFrame from top to bottom and eliminates repeated user rows while preserving all columns (`user_id`, `email`, `updated_at`).
- `subset=["user_id"]` — defines duplicate identity strictly by `"user_id"` (ignoring differences in `email` or `updated_at`).
- `keep="first"` — retains the first encountered row for each `user_id`, which the descending `updated_at` sort guaranteed is the most recent record.
- `.reset_index(drop=True)` — replaces the scrambled original row indices with a clean `0, 1, 2` `RangeIndex` and discards (`drop=True`) the old index instead of inserting it as an extra column.

#### Putting It Together
After parsing `updated_at` to timestamps, sorting orders user `101`'s rows as `2023-02-15 ("new@a.com")`, `2023-01-01 ("old@a.com")`, `2022-12-01 ("fail@a.com")`; user `102`'s rows as `2023-04-20 ("new_b@b.com")`, `2023-01-10 ("b@b.com")`; and user `103` as `2023-03-01 ("c@c.com")`. `drop_duplicates(subset=["user_id"], keep="first")` retains the top row per user, and `reset_index(drop=True)` yields the clean 3-row `result`.
""",
                "full_explanation_sql": r"""
#### 1. Ranking CTE: `RankedUsers`

**`WITH RankedUsers AS (`**
- `WITH RankedUsers AS (` — defines a Common Table Expression (CTE) that assigns a per-user recency rank to every row before filtering (necessary because SQL forbids window functions directly in a `WHERE` clause).

**`SELECT`**
- `SELECT` — opens the CTE's row-level projection.

**`user_id,`**
- `user_id,` — preserves the user identifier on every row.

**`email,`**
- `email,` — carries the full contextual `email` column along with its timestamp without needing an aggregation or self-join.

**`updated_at,`**
- `updated_at,` — carries the record's update timestamp into the output.

**`ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY updated_at DESC) as rn`**
- `ROW_NUMBER()` — window function assigning a unique sequential integer (`1, 2, 3, ...`) to each row inside its partition without collapsing rows.
- `OVER(...)` — defines the window frame over which `ROW_NUMBER()` operates.
- `PARTITION BY user_id` — restarts the row numbering independently at `1` for every distinct `user_id`.
- `ORDER BY updated_at DESC` — orders rows within each user's partition from most recent to oldest so the latest update always receives `rn = 1`.
- `as rn` — aliases the computed rank column so the outer query can filter on it.

**`FROM user_records`**
- `FROM user_records` — scans all 6 source rows from `user_records`.

**`)`**
- `)` — closes the `RankedUsers` CTE.

#### 2. Filtering to the Latest Record & Final Ordering

**`SELECT`**
- `SELECT` — begins the final output projection, deliberately omitting the helper column `rn`.

**`user_id,`**
- `user_id,` — outputs the user identifier.

**`email,`**
- `email,` — outputs the email address associated with the winning latest update.

**`updated_at`**
- `updated_at` — outputs the latest update timestamp.

**`FROM RankedUsers`**
- `FROM RankedUsers` — reads from the 6-row ranked CTE output.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps strictly the top-ranked (most recent) row per user and discards all older duplicates.

**`ORDER BY user_id;`**
- `ORDER BY user_id` — sorts the deduplicated users in ascending `user_id` order (`101`, `102`, `103`); `;` ends the statement.

#### Putting It Together
The grain starts at 6 rows in `user_records` and remains 6 rows inside `RankedUsers`, where each row gains an `rn` rank inside its `user_id` partition: `(101, 'new@a.com', '2023-02-15')` gets `rn = 1` (older `101` rows get `2` and `3`), `(102, 'new_b@b.com', '2023-04-20')` gets `rn = 1`, and `(103, 'c@c.com', '2023-03-01')` gets `rn = 1`. The outer `WHERE rn = 1` collapses the grain to 1 row per user (3 rows total), ordered by `user_id`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [101, 102, 103],
                    "email": ["new@a.com", "new_b@b.com", "c@c.com"],
                    "updated_at": pd.to_datetime(["2023-02-15", "2023-04-20", "2023-03-01"])
                }),
                "big_o_explanation": "Time Complexity: O(N log N). Whether using Python's `.sort_values()` or SQL's `ROW_NUMBER() OVER(ORDER BY ...)`, the engine must sort records before deduplication. Space Complexity: O(N) to hold the sorted dataset temporarily in memory. Keeping contextual columns forces us away from linear `GROUP BY` aggregations and into O(N log N) sorts, but it avoids O(N^2) naive subquery looping.",
                "follow_up_probes": [
                    "Why did you use `ROW_NUMBER()` instead of `RANK()` or `DENSE_RANK()`?",
                    "What is the time complexity of the sorting operation in Python?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Tie-Breaking Same-Day Updates",
                "scenario": "Sometimes our system registers two email updates on the exact same date for the same user. To ensure deterministic results, if a user has multiple updates on their most recent date, return the row with the email address that comes *last* alphabetically.",
                "hint": "You need to add a secondary sorting criteria. In Python, expand the `ascending` list. In SQL, add to the `ORDER BY` clause inside the window function.",
                "data": pd.DataFrame({
                    "user_id": [101, 101, 101, 102, 102],
                    "email": ["old@a.com", "apple@a.com", "zebra@a.com", "first@b.com", "second@b.com"],
                    "updated_at": [
                        "2023-01-01", "2023-02-15", "2023-02-15", 
                        "2023-04-20", "2023-04-20"
                    ]
                }),
                "evaluation_criteria": [
                    "Can modify existing sorting logic to accommodate multiple columns with different directional sorts (one descending by time, another descending alphabetically)",
                    "Understands tie-breaker mechanics"
                ],
                "solution_code": """\\
df["updated_at"] = pd.to_datetime(df["updated_at"])
df = df.sort_values(by=["user_id", "updated_at", "email"], ascending=[True, False, False])
result = df.drop_duplicates(subset=["user_id"], keep="first").reset_index(drop=True)
""",
                "solution_sql": """
WITH RankedUsers AS (
    SELECT 
        user_id,
        email,
        updated_at,
        ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY updated_at DESC, email DESC) as rn
    FROM user_records
)
SELECT 
    user_id,
    email,
    updated_at
FROM RankedUsers
WHERE rn = 1
ORDER BY user_id;
""",
                "full_explanation": r"""
#### 1. Datetime Normalization

**`df["updated_at"] = pd.to_datetime(df["updated_at"])`**
- `df["updated_at"] =` — updates the `"updated_at"` column in place with normalized timestamps.
- `pd.to_datetime(df["updated_at"])` — parses date strings like `"2023-02-15"` into `datetime64[ns]` values so date comparisons are chronologically accurate and match the expected output dtype.

#### 2. Multi-Key Sorting with Deterministic Tie-Breaker

**`df = df.sort_values(by=["user_id", "updated_at", "email"], ascending=[True, False, False])`**
- `df =` — reassigns the sorted DataFrame returned by `sort_values()`.
- `.sort_values(...)` — orders every row across three hierarchical sort keys in a single pass while keeping all row fields intact.
- `by=["user_id", "updated_at", "email"]` — groups records by `"user_id"` first, ranks by `"updated_at"` second, and breaks same-day ties using `"email"` third.
- `ascending=[True, False, False]` — pairs one direction per column: `user_id` ascending (`True`), `updated_at` descending (`False`, newest first), and `email` descending (`False`, reverse-alphabetical so `"zebra@a.com"` ranks ahead of `"apple@a.com"` on tied dates).

#### 3. Contextual Deduplication & Index Reset

**`result = df.drop_duplicates(subset=["user_id"], keep="first").reset_index(drop=True)`**
- `result =` — assigns the final deduplicated DataFrame expected by the test runner.
- `.drop_duplicates(...)` — eliminates duplicate records for each user while retaining the full row (`user_id`, `email`, `updated_at`).
- `subset=["user_id"]` — identifies duplicates solely by matching `"user_id"`.
- `keep="first"` — keeps only the very first row per user, which our three-key sort guarantees is the latest date and (on ties) the alphabetically last email.
- `.reset_index(drop=True)` — resets the surviving row index to a clean `0, 1` sequence and drops the pre-deduplication index labels.

#### Putting It Together
For user `101`, `updated_at` ties on `2023-02-15` between `"apple@a.com"` and `"zebra@a.com"`; sorting `email` descending places `"zebra@a.com"` first, `"apple@a.com"` second, and `"old@a.com"` (`2023-01-01`) last. For user `102`, `2023-04-20` ties between `"first@b.com"` and `"second@b.com"`, placing `"second@b.com"` first. `drop_duplicates(subset=["user_id"], keep="first")` keeps one winning row per user, and `reset_index(drop=True)` produces the 2-row `result`.
""",
                "full_explanation_sql": r"""
#### 1. Ranking CTE with Tie-Breaker: `RankedUsers`

**`WITH RankedUsers AS (`**
- `WITH RankedUsers AS (` — creates a CTE to compute window-function ranks before filtering (SQL evaluates `WHERE` before window functions, so ranking must happen in a CTE or subquery first).

**`SELECT`**
- `SELECT` — opens the CTE's projection list.

**`user_id,`**
- `user_id,` — retains the user identifier column.

**`email,`**
- `email,` — retains the email column alongside its timestamp so full row context is preserved.

**`updated_at,`**
- `updated_at,` — retains the update date column.

**`ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY updated_at DESC, email DESC) as rn`**
- `ROW_NUMBER()` — assigns a strict sequential rank (`1, 2, 3, ...`) within each user's partition, guaranteeing exactly one row gets `rn = 1` per user.
- `OVER(...)` — specifies the window partitioning and ordering rules.
- `PARTITION BY user_id` — isolates numbering per `user_id` so every user starts at `rn = 1`.
- `ORDER BY updated_at DESC, email DESC` — primary sort puts the newest `updated_at` first; when two rows share the exact same latest date, the secondary `email DESC` tie-breaker deterministically ranks the alphabetically last email (`'zebra@a.com'` over `'apple@a.com'`) as `rn = 1`.
- `as rn` — aliases the window rank column for outer filtering.

**`FROM user_records`**
- `FROM user_records` — scans all 5 input rows across users `101` and `102`.

**`)`**
- `)` — closes the `RankedUsers` CTE.

#### 2. Filtering to Winning Rows & Final Ordering

**`SELECT`**
- `SELECT` — declares the final output columns, dropping the internal `rn` column.

**`user_id,`**
- `user_id,` — projects the user identifier.

**`email,`**
- `email,` — projects the winning email address.

**`updated_at`**
- `updated_at` — projects the winning update date.

**`FROM RankedUsers`**
- `FROM RankedUsers` — reads the 5 ranked rows produced by the CTE.

**`WHERE rn = 1`**
- `WHERE rn = 1` — keeps only the single top-ranked record for each user, removing all older and tie-losing duplicates.

**`ORDER BY user_id;`**
- `ORDER BY user_id` — sorts the final deduplicated rows ascending by `user_id` (`101`, `102`); `;` ends the statement.

#### Putting It Together
The 5 raw rows in `user_records` remain 5 rows in `RankedUsers` with per-user ranks attached: for `101`, `(101, 'zebra@a.com', '2023-02-15')` wins `rn = 1` over `'apple@a.com'` (`rn = 2`) and `'old@a.com'` (`rn = 3`); for `102`, `(102, 'second@b.com', '2023-04-20')` wins `rn = 1` over `'first@b.com'` (`rn = 2`). `WHERE rn = 1` reduces the grain to 1 row per user (2 rows total), and `ORDER BY user_id` emits `101` then `102`.
""",
                "expected_output": pd.DataFrame({
                    "user_id": [101, 102],
                    "email": ["zebra@a.com", "second@b.com"],
                    "updated_at": pd.to_datetime(["2023-02-15", "2023-04-20"])
                }),
                "big_o_explanation": "Time Complexity: O(N log N). Adding an extra column (`email`) to the sort conditions slightly increases overhead during the sort comparisons but the overall complexity remains asymptotically O(N log N). Space Complexity: O(N) to keep the records in memory for final evaluation. The optimization here is consolidating all determinism rules into a single pass of the sorting algorithm rather than running secondary filtering passes.",
                "follow_up_probes": [
                    "If we used `RANK()` here instead of `ROW_NUMBER()`, would the result change?",
                    "Could we use `MAX() OVER()` combined with a `CASE` statement instead of sorting?"
                ]
            }
        ]
    }
