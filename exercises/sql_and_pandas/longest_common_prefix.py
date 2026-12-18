import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['strings', 'joins', 'left-join', 'aggregation', 'sql', 'pandas'],
        "title": "Longest Common Prefix",
        "subtitle": "GROUP BY, JOINs, Pandas Aggregation",
        "description": "Write a function to find the longest common prefix string amongst an array of strings. If there is no common prefix, return an empty string.",
        "data": pd.DataFrame({
            "group_id": [1, 1, 1, 2, 2, 2],
            "string": ["flower", "flow", "flight", "dog", "racecar", "car"]
        }),
        "table_name": "string_groups",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Group by the ID. For each group, take the first string as a reference prefix. Iterate through its characters and check if the other strings in the group match at that position.",
        "hint_sql": "SQL isn't naturally great at dynamic substring matching across rows like this without complex recursive CTEs, but you can use string functions like `LEFT()` and standard aggregation if the prefix length is known or bounded.",
        "solution_python": """
def get_longest_prefix(strings):
    strings = list(strings)
    if not strings:
        return ""
    
    # Sort strings to easily compare the most different strings first
    strings = sorted(strings)
    first = strings[0]
    last = strings[-1]
    
    prefix = []
    # Compare first and last string since they will differ the most
    for i in range(min(len(first), len(last))):
        if first[i] == last[i]:
            prefix.append(first[i])
        else:
            break
            
    return "".join(prefix)

# Group by ID and apply the prefix function
result = df.groupby("group_id")["string"].apply(get_longest_prefix).reset_index()
result.rename(columns={"string": "longest_prefix"}, inplace=True)
""",
        "solution_sql": """\
-- Getting true longest common prefix in pure SQL across arbitrary rows is complex.
-- It typically requires a Numbers/Tally table or a Recursive CTE to iterate character by character.
-- Here is a robust recursive CTE approach using a Numbers CTE:

WITH RECURSIVE Numbers AS (
    SELECT 1 as n
    UNION ALL
    SELECT n + 1 FROM Numbers WHERE n < 100
),
PrefixCheck AS (
    SELECT 
        sg.group_id,
        num.n,
        MIN(LEFT(sg.string, num.n)) as prefix,
        COUNT(DISTINCT LEFT(sg.string, num.n)) as distinct_count,
        COUNT(sg.string) as total_count,
        (SELECT COUNT(*) FROM string_groups WHERE group_id = sg.group_id) as group_size
    FROM string_groups sg
    JOIN Numbers num ON num.n <= LENGTH(sg.string) OR LENGTH(sg.string) = 0
    GROUP BY sg.group_id, num.n
)
SELECT 
    g.group_id,
    COALESCE(MAX(CASE WHEN pc.distinct_count = 1 AND pc.total_count = g.group_size THEN pc.prefix ELSE '' END), '') as longest_prefix
FROM (SELECT group_id, COUNT(*) as group_size FROM string_groups GROUP BY group_id) g
LEFT JOIN PrefixCheck pc ON g.group_id = pc.group_id
GROUP BY g.group_id
ORDER BY g.group_id;
""",
        "deep_dive": "In Pandas/Python, sorting the array of strings first takes O(N log N * M) time where M is max string length. But it simplifies the problem to only comparing the bounds (first and last strings), making the final check O(M). Total time is dominated by the sort. Pure SQL struggles with this problem type because SQL sets are inherently unordered and string manipulation across sets isn't a native paradigm like aggregations are.",
        "big_o_explanation": "Time Complexity: Python approach takes O(N log N * M) where N is the number of strings and M is the max string length, dominated by sorting. SQL recursive CTE is O(N * M) because it processes each character position sequence-by-sequence. Space Complexity: O(N * M) in Python to hold data structures in memory. Sorting the strings is the critical optimization here because it allows us to bypass checking all string pairs by strictly comparing the alphabetically first and last strings. Any common prefix among the group must be present in both boundary strings.",
        
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Identical Strings",
                "scenario": "The easiest base case. All strings within a group are exactly the same. We just need to find that string.",
                "hint": "Use a simple `.first()`, `.max()`, or `MIN()` aggregation per group.",
                "data": pd.DataFrame({
                    "group_id": [1, 1, 2, 2, 2],
                    "string": ["car", "car", "banana", "banana", "banana"]
                }),
                "evaluation_criteria": [
                    "Basic grouping and aggregations.",
                    "Handling group-level operations without loops."
                ],
                "solution_code": """\
result = df.groupby('group_id')['string'].first().reset_index()
result.rename(columns={'string': 'longest_prefix'}, inplace=True)
""",
                "solution_sql": """\
SELECT group_id, MIN(string) as longest_prefix
FROM string_groups
GROUP BY group_id
ORDER BY group_id;
""",
                "full_explanation": r"""
#### 1. Grouping & First-Value Extraction

**`result = df.groupby('group_id')['string'].first().reset_index()`**
- `result =` — binds the resulting two-column DataFrame to `result`, the variable expected by the grading harness.
- `df.groupby('group_id')` — partitions all rows of `df` into independent groups sharing the same `'group_id'` value (`1` and `2`), avoiding any manual Python loop.
- `['string']` — selects only the `'string'` column inside the `GroupBy` object so the aggregation operates on a single `SeriesGroupBy` rather than every column.
- `.first()` — grabs the first non-null `'string'` value from each group; because Stage 1 guarantees all strings in a group are identical, the very first entry is already the exact longest common prefix.
- `.reset_index()` — converts the `group_id` index created by `groupby()` back into a regular DataFrame column so the output matches the tabular schema.

#### 2. Output Column Renaming

**`result.rename(columns={'string': 'longest_prefix'}, inplace=True)`**
- `result.rename(...)` — updates column headers on the DataFrame without touching row values.
- `columns={'string': 'longest_prefix'}` — maps the source column name `'string'` to the required output name `'longest_prefix'`.
- `inplace=True` — mutates `result` directly instead of returning a new DataFrame copy, leaving `result` with columns `['group_id', 'longest_prefix']`.

#### Putting It Together
The 5 input rows in `df` are grouped by `group_id`: group `1` (`["car", "car"]`) yields its first entry `"car"`, and group `2` (`["banana", "banana", "banana"]`) yields `"banana"`. Calling `.reset_index()` restores `group_id` as a column, and `.rename(...)` changes `'string'` to `'longest_prefix'`, producing the 2-row `result` DataFrame `[(1, "car"), (2, "banana")]`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM string_groups`**
- `FROM` — specifies the base relation scanned by the query.
- `string_groups` — input table containing one row per `(group_id, string)` observation (5 rows in Stage 1).

#### 2. Grouping (`GROUP BY`)

**`GROUP BY group_id`**
- `GROUP BY` — collapses rows that share an identical key into one logical bucket per group before any aggregate function runs.
- `group_id` — grouping key separating the dataset into two buckets: `group_id = 1` (2 rows) and `group_id = 2` (3 rows).

#### 3. Projection & Aggregation (`SELECT`)

**`SELECT group_id, MIN(string) as longest_prefix`**
- `SELECT` — declares the two output columns produced for each grouped bucket.
- `group_id` — passes through the group identifier (valid in `SELECT` because it appears in `GROUP BY`).
- `MIN(string)` — aggregate function returning the lexicographically smallest non-null string in the bucket; since every string in a Stage 1 group is identical, `MIN(string)` returns that shared string in a single scan.
- `as longest_prefix` — aliases the aggregated expression to the exact output column name expected by the evaluator.

#### 4. Final Ordering (`ORDER BY`)

**`ORDER BY group_id;`**
- `ORDER BY group_id` — sorts the aggregated output rows in ascending order of `group_id` (default `ASC`), guaranteeing deterministic row order across SQL engines; `;` terminates the SQL statement.

#### Putting It Together
The table grain starts at 5 individual string rows in `string_groups` (`(1, 'car')`, `(1, 'car')`, `(2, 'banana')`, `(2, 'banana')`, `(2, 'banana')`). `GROUP BY group_id` reduces the grain to 1 row per unique `group_id`, `MIN(string)` extracts `'car'` for group `1` and `'banana'` for group `2`, and `ORDER BY group_id` outputs the final 2-row table ordered `1` then `2`.
""",
                "expected_output": pd.DataFrame({
                    "group_id": [1, 2],
                    "longest_prefix": ["car", "banana"]
                }),
                "big_o_explanation": "Time Complexity: O(N) where N is the total number of rows across all groups. Python's `groupby().first()` and SQL's `MIN()` both require a single pass through the data. Space Complexity: O(G) where G is the number of unique groups, needed to store the grouped results. This is highly optimized because we avoid character-by-character comparisons completely.",
                "follow_up_probes": [
                    "Why did you use `first()` vs `max()`? Does one have a performance benefit?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Single-Character Common Prefix Check",
                "scenario": "Strings might differ now. Let's build up to the solution: check if they at least share the very first character. If they do, return that character; otherwise, return an empty string. Let's assume there are no empty strings in this dataset.",
                "hint": "You can extract just the first character. If the minimum first character equals the maximum in the group, they all share it.",
                "data": pd.DataFrame({
                    "group_id": [1, 1, 1, 2, 2, 3, 3],
                    "string": ["apple", "apricot", "ape", "dog", "cat", "banana", "boat"]
                }),
                "evaluation_criteria": [
                    "String indexing and substring functions.",
                    "Conditional logic checking sets of data."
                ],
                "solution_code": """\
def check_first(strings):
    first_char = strings.iloc[0][0]
    for s in strings:
        if s[0] != first_char:
            return ""
    return first_char

result = df.groupby("group_id")["string"].apply(check_first).reset_index(name="longest_prefix")
""",
                "solution_sql": """\
SELECT group_id, 
       CASE WHEN MIN(SUBSTRING(string, 1, 1)) = MAX(SUBSTRING(string, 1, 1)) 
            THEN MIN(SUBSTRING(string, 1, 1)) 
            ELSE '' END as longest_prefix
FROM string_groups
GROUP BY group_id
ORDER BY group_id;
""",
                "full_explanation": r"""
#### 1. Helper Function: `check_first`

**`def check_first(strings):`**
- `def` — Python keyword declaring a reusable helper function.
- `check_first` — descriptive function name encapsulating the single-character prefix check for one group.
- `(strings)` — accepts the Pandas `Series` of strings belonging to a single `group_id`; `:` starts the function body.

**`first_char = strings.iloc[0][0]`**
- `first_char =` — stores the reference character that every other string in the group must match.
- `strings.iloc[0]` — positional index lookup grabbing the first string in the group `Series` (safe regardless of the original DataFrame row index labels).
- `[0]` — string index extracting the very first character of that reference string (valid because Stage 2 guarantees no empty strings).

**`for s in strings:`**
- `for ... in` — iterates sequentially through every string value in the group `Series`.
- `s` — loop variable bound to the current string on each iteration; `:` opens the loop block.

**`if s[0] != first_char:`**
- `if` — conditional guard checking for any disagreement at index `0`.
- `s[0]` — first character of the current string `s`.
- `!= first_char` — inequality check against the reference character; a single mismatch proves no common prefix exists.

**`return ""`**
- `return ""` — immediately short-circuits the loop and returns an empty string `""` as soon as a conflicting first character is found, avoiding unnecessary checks on remaining rows.

**`return first_char`**
- `return first_char` — reached only when every string in the group matched `first_char` at index `0`, returning that shared single-character prefix.

#### 2. Group-Level Execution & Result Assembly

**`result = df.groupby("group_id")["string"].apply(check_first).reset_index(name="longest_prefix")`**
- `result =` — assigns the final two-column DataFrame required by the test runner.
- `df.groupby("group_id")["string"]` — partitions `df` by `"group_id"` and isolates the `"string"` `Series` for each group.
- `.apply(check_first)` — invokes `check_first` once per group `Series`, producing a `Series` indexed by `group_id` with each group's single-character result.
- `.reset_index(name="longest_prefix")` — converts the `Series` into a DataFrame with `group_id` as a regular column and names the computed values column `"longest_prefix"` in one step.

#### Putting It Together
Group `1` (`["apple", "apricot", "ape"]`) sets `first_char = "a"`, matches every entry's `s[0]`, and returns `"a"`. Group `2` (`["dog", "cat"]`) sets `first_char = "d"`, sees `"c" != "d"` on `"cat"`, and immediately returns `""`. Group `3` (`["banana", "boat"]`) matches `"b"` across both entries and returns `"b"`. `.reset_index(name="longest_prefix")` assembles the 3-row `result` DataFrame `[(1, "a"), (2, ""), (3, "b")]`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table & Grouping (`FROM` / `GROUP BY`)

**`FROM string_groups`**
- `FROM` — declares the input table being read.
- `string_groups` — source table holding 7 rows across 3 groups (`group_id` `1`, `2`, and `3`).

**`GROUP BY group_id`**
- `GROUP BY group_id` — partitions rows into one aggregate bucket per unique `group_id` so `MIN()` and `MAX()` evaluate across all strings within each group independently.

#### 2. Projection & Single-Character Consensus Check (`SELECT` / `CASE`)

**`SELECT group_id,`**
- `SELECT` — starts the output projection list.
- `group_id,` — emits the grouping key as the first output column.

**`CASE WHEN MIN(SUBSTRING(string, 1, 1)) = MAX(SUBSTRING(string, 1, 1))`**
- `CASE WHEN` — begins a conditional expression evaluated once per grouped bucket.
- `SUBSTRING(string, 1, 1)` — extracts the 1-character substring starting at 1-based position `1` (the first letter of `string`).
- `MIN(...) = MAX(...)` — mathematical consensus test: if the lexicographically smallest first character equals the lexicographically largest first character in the group, then every row in the group shares that exact first character.

**`THEN MIN(SUBSTRING(string, 1, 1))`**
- `THEN` — branch returned when the `WHEN` condition is true.
- `MIN(SUBSTRING(string, 1, 1))` — returns the agreed-upon first character (using an aggregate function is required because `string` is not in `GROUP BY`).

**`ELSE '' END as longest_prefix`**
- `ELSE ''` — fallback branch returning the empty string literal `''` whenever at least two strings in the group start with different characters.
- `END` — closes the `CASE` expression.
- `as longest_prefix` — aliases the computed column to `longest_prefix`.

#### 3. Final Ordering (`ORDER BY`)

**`ORDER BY group_id;`**
- `ORDER BY group_id` — sorts the grouped result in ascending order of `group_id` for deterministic output; `;` ends the query.

#### Putting It Together
Starting from 7 rows in `string_groups`, `GROUP BY group_id` changes the grain to 3 group buckets. For group `1` (`'apple'`, `'apricot'`, `'ape'`), `MIN` and `MAX` of the first letter are both `'a'`, so `CASE` returns `'a'`. For group `2` (`'dog'`, `'cat'`), `MIN` is `'c'` and `MAX` is `'d'`, which differ, so `ELSE ''` triggers. For group `3` (`'banana'`, `'boat'`), both `MIN` and `MAX` equal `'b'`, returning `'b'`. `ORDER BY group_id` yields the final 3 rows `(1, 'a')`, `(2, '')`, `(3, 'b')`.
""",
                "expected_output": pd.DataFrame({
                    "group_id": [1, 2, 3],
                    "longest_prefix": ["a", "", "b"]
                }),
                "big_o_explanation": "Time Complexity: O(N). We iterate through each string taking only the first character, or in SQL apply the `SUBSTRING` function to each row once. The `MIN()` and `MAX()` evaluations run in linear time per group. Space Complexity: O(G) for the output dataframe. This is very efficient as it avoids generating multiple substrings or sorting.",
                "follow_up_probes": [
                    "Is an explicit loop needed in Python here, or could you use Series operations?",
                    "What are the edge cases with `SUBSTRING` or indexing if strings are empty?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Bounded Prefix Length (Max 5)",
                "scenario": "What if you're not allowed to use recursion or complex iteration, but you are guaranteed the maximum string length across all datasets will never exceed 5 characters? Write a solution that checks prefixes up to length 5.",
                "hint": "You can use a bounded loop from 5 down to 1 in Python. In SQL, you can use a sequential `CASE` statement checking prefixes of length 5, then 4, etc.",
                "data": pd.DataFrame({
                    "group_id": [1, 1, 1, 2, 2, 2, 3, 3, 4, 4],
                    "string": ["flower", "flow", "flight", "dog", "racecar", "car", "apple", "apple", "smart", "smash"]
                }),
                "evaluation_criteria": [
                    "Understanding prefix evaluation progressively.",
                    "Brute-force logic when lengths are bounded."
                ],
                "solution_code": """\
def bounded_prefix(strings):
    strings = list(strings)
    for i in range(5, 0, -1):
        prefixes = {s[:i] for s in strings}
        if len(prefixes) == 1:
            return list(prefixes)[0]
    return ""

result = df.groupby("group_id")["string"].apply(bounded_prefix).reset_index(name="longest_prefix")
""",
                "solution_sql": """\
SELECT group_id,
  CASE 
    WHEN MIN(SUBSTR(string, 1, 5)) = MAX(SUBSTR(string, 1, 5)) THEN MIN(SUBSTR(string, 1, 5))
    WHEN MIN(SUBSTR(string, 1, 4)) = MAX(SUBSTR(string, 1, 4)) THEN MIN(SUBSTR(string, 1, 4))
    WHEN MIN(SUBSTR(string, 1, 3)) = MAX(SUBSTR(string, 1, 3)) THEN MIN(SUBSTR(string, 1, 3))
    WHEN MIN(SUBSTR(string, 1, 2)) = MAX(SUBSTR(string, 1, 2)) THEN MIN(SUBSTR(string, 1, 2))
    WHEN MIN(SUBSTR(string, 1, 1)) = MAX(SUBSTR(string, 1, 1)) THEN MIN(SUBSTR(string, 1, 1))
    ELSE ''
  END AS longest_prefix
FROM string_groups
GROUP BY group_id
ORDER BY group_id;
""",
                "full_explanation": r"""
#### 1. Helper Function: `bounded_prefix`

**`def bounded_prefix(strings):`**
- `def` — Python keyword declaring a function.
- `bounded_prefix` — function name reflecting the capped maximum prefix length (`5`).
- `(strings)` — accepts a Pandas `Series` of strings belonging to one `group_id`; `:` opens the function body.

**`strings = list(strings)`**
- `strings =` — rebinds the local variable to a plain Python `list`.
- `list(strings)` — materializes the Pandas `Series` into a native Python `list` once before the loop so repeated iterations avoid Pandas per-element overhead.

**`for i in range(5, 0, -1):`**
- `for i in` — iterates candidate prefix lengths `i` from longest to shortest.
- `range(5, 0, -1)` — produces the descending sequence `5, 4, 3, 2, 1` (start `5` inclusive, stop `0` exclusive, step `-1`); checking longest first guarantees the very first consensus hit is the **longest** common prefix.

**`prefixes = {s[:i] for s in strings}`**
- `prefixes =` — stores all unique length-`i` prefixes observed across the group.
- `{... for s in strings}` — set comprehension automatically deduplicating prefixes so consensus becomes a simple cardinality check.
- `s[:i]` — Python slice taking up to the first `i` characters of `s` (safe without raising `IndexError` even when `len(s) < i`, e.g., `"dog"[:5]` cleanly returns `"dog"`).

**`if len(prefixes) == 1:`**
- `if` — checks whether all strings in the group collapsed to one identical prefix at length `i`.
- `len(prefixes) == 1` — true if and only if every string produced the exact same `s[:i]` slice.

**`return list(prefixes)[0]`**
- `list(prefixes)[0]` — converts the single-element set to a list and indexes `[0]` to extract that sole common prefix string.
- `return` — exits immediately at the largest valid `i` without testing shorter lengths.

**`return ""`**
- `return ""` — fallback executed only after all lengths `5` down to `1` fail to reach consensus, indicating no shared prefix exists.

#### 2. Group-Level Execution & Result Assembly

**`result = df.groupby("group_id")["string"].apply(bounded_prefix).reset_index(name="longest_prefix")`**
- `result =` — binds the final output DataFrame.
- `df.groupby("group_id")["string"]` — partitions `df` by `"group_id"` and selects the `"string"` `Series` per group.
- `.apply(bounded_prefix)` — runs `bounded_prefix` on each group's string `Series`, returning a `Series` indexed by `group_id`.
- `.reset_index(name="longest_prefix")` — promotes `group_id` from the index to a column and names the aggregated values column `"longest_prefix"`.

#### Putting It Together
Group `1` (`["flower", "flow", "flight"]`) produces multiple prefixes at `i=5, 4, 3`, then collapses to `{"fl"}` (`len == 1`) at `i=2`, returning `"fl"`. Group `2` (`["dog", "racecar", "car"]`) has 3 distinct prefixes at every `i` down to `1`, falling through to `""`. Group `3` (`["apple", "apple"]`) matches immediately at `i=5` with `"apple"`. Group `4` (`["smart", "smash"]`) fails at `i=5, 4` (`{"smart", "smash"}`, `{"smar", "smas"}`) and hits `{"sma"}` at `i=3`, returning `"sma"`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table & Grouping (`FROM` / `GROUP BY`)

**`FROM string_groups`**
- `FROM string_groups` — reads the 10-row input table containing `(group_id, string)` pairs across 4 groups.

**`GROUP BY group_id`**
- `GROUP BY group_id` — buckets rows by `group_id` (`1`, `2`, `3`, `4`) so each `MIN()` and `MAX()` evaluates over one group's strings at a time.

#### 2. Descending Bounded Prefix Check (`SELECT` / `CASE`)

**`SELECT group_id,`**
- `SELECT` — starts the projection list.
- `group_id,` — outputs the group identifier for each aggregated bucket.

**`CASE`**
- `CASE` — opens a short-circuiting conditional chain evaluated top-to-bottom; the first `WHEN` clause that evaluates to true wins, which is why lengths are ordered strictly descending from `5` down to `1`.

**`WHEN MIN(SUBSTR(string, 1, 5)) = MAX(SUBSTR(string, 1, 5)) THEN MIN(SUBSTR(string, 1, 5))`**
- `SUBSTR(string, 1, 5)` — extracts up to the first 5 characters of `string` starting at 1-based position `1`.
- `MIN(...) = MAX(...)` — checks whether every string in the group has the exact same 5-character prefix.
- `THEN MIN(SUBSTR(string, 1, 5))` — returns that shared 5-character prefix when all rows agree (matches group `3`: `'apple'`).

**`WHEN MIN(SUBSTR(string, 1, 4)) = MAX(SUBSTR(string, 1, 4)) THEN MIN(SUBSTR(string, 1, 4))`**
- `SUBSTR(string, 1, 4)` — extracts up to the first 4 characters of `string`.
- `MIN(...) = MAX(...)` — tests unanimous 4-character prefix agreement if the 5-character check failed.
- `THEN MIN(SUBSTR(string, 1, 4))` — returns the shared 4-character prefix if all rows match at length 4.

**`WHEN MIN(SUBSTR(string, 1, 3)) = MAX(SUBSTR(string, 1, 3)) THEN MIN(SUBSTR(string, 1, 3))`**
- `SUBSTR(string, 1, 3)` — extracts up to the first 3 characters of `string`.
- `MIN(...) = MAX(...)` — tests unanimous 3-character prefix agreement if lengths 5 and 4 failed.
- `THEN MIN(SUBSTR(string, 1, 3))` — returns the shared 3-character prefix (matches group `4`: `'sma'`).

**`WHEN MIN(SUBSTR(string, 1, 2)) = MAX(SUBSTR(string, 1, 2)) THEN MIN(SUBSTR(string, 1, 2))`**
- `SUBSTR(string, 1, 2)` — extracts up to the first 2 characters of `string`.
- `MIN(...) = MAX(...)` — tests unanimous 2-character prefix agreement if lengths 5, 4, and 3 failed.
- `THEN MIN(SUBSTR(string, 1, 2))` — returns the shared 2-character prefix (matches group `1`: `'fl'`).

**`WHEN MIN(SUBSTR(string, 1, 1)) = MAX(SUBSTR(string, 1, 1)) THEN MIN(SUBSTR(string, 1, 1))`**
- `SUBSTR(string, 1, 1)` — extracts the first character of `string`.
- `MIN(...) = MAX(...)` — final prefix test checking whether all strings share at least their opening letter.
- `THEN MIN(SUBSTR(string, 1, 1))` — returns that shared 1-character prefix if matched.

**`ELSE ''`**
- `ELSE ''` — fallback returning the empty string `''` when even the first character disagrees across the group (matches group `2`).

**`END AS longest_prefix`**
- `END` — closes the `CASE` expression.
- `AS longest_prefix` — assigns the required output column name.

#### 3. Final Ordering (`ORDER BY`)

**`ORDER BY group_id;`**
- `ORDER BY group_id` — orders the 4 grouped rows by `group_id` ascending; `;` terminates the statement.

#### Putting It Together
The 10 rows in `string_groups` collapse via `GROUP BY group_id` into 4 buckets. Group `1` (`'flower'`, `'flow'`, `'flight'`) fails lengths 5, 4, and 3 and matches at length 2 (`'fl'`). Group `2` (`'dog'`, `'racecar'`, `'car'`) fails every `WHEN` branch and falls into `ELSE ''`. Group `3` (`'apple'`, `'apple'`) matches immediately at length 5 (`'apple'`). Group `4` (`'smart'`, `'smash'`) matches at length 3 (`'sma'`). `ORDER BY group_id` produces the final 4-row table.
""",
                "expected_output": pd.DataFrame({
                    "group_id": [1, 2, 3, 4],
                    "longest_prefix": ["fl", "", "apple", "sma"]
                }),
                "big_o_explanation": "Time Complexity: O(N * L) where N is number of strings and L is the bounded max length (5). In Python, generating length-L prefixes down to 1 scales linearly with L. In SQL, evaluating up to 5 `CASE` statements per group is similarly O(N * L). Space Complexity: O(N) in Python to store the set of prefixes temporarily, and O(G) for final output. Constraining the problem size bounds the worst-case performance.",
                "follow_up_probes": [
                    "Why iterate backwards from 5 down to 1 instead of 1 up to 5?",
                    "What happens if a string is shorter than the substring index in Python vs SQL?"
                ]
            },
            {
                "stage_number": 4,
                "title": "Full Problem and Edge Cases",
                "scenario": "Now solve it for any dynamic string length, including proper handling of empty strings and no-matching prefixes.",
                "hint": "For Python, sorting the strings limits combinations—you only need to compare the alphabetically first and last strings! For SQL, use a Recursive CTE using a Numbers/Tally structure to increment substring length dynamically.",
                "data": pd.DataFrame({
                    "group_id": [1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5],
                    "string": [
                        "interview", "intervene", "internet",
                        "abc", "",
                        "same", "same",
                        "prefix", "prefixes",
                        "cat", "dog"
                    ]
                }),
                "evaluation_criteria": [
                    "Optimal time-complexity solutions (Python sort).",
                    "Advanced SQL recursive query logic.",
                    "Robust edge case handling (empty strings, complete mismatch)."
                ],
                "solution_code": """\
def get_longest_prefix(strings):
    strings = list(strings)
    if not strings:
        return ""
    
    strings = sorted(strings)
    first = strings[0]
    last = strings[-1]
    
    prefix = []
    for i in range(min(len(first), len(last))):
        if first[i] == last[i]:
            prefix.append(first[i])
        else:
            break
            
    return "".join(prefix)

result = df.groupby("group_id")["string"].apply(get_longest_prefix).reset_index(name="longest_prefix")
""",
                "solution_sql": """\
WITH RECURSIVE Numbers AS (
    SELECT 1 as n
    UNION ALL
    SELECT n + 1 FROM Numbers WHERE n < 100
),
PrefixCheck AS (
    SELECT 
        sg.group_id,
        num.n,
        MIN(LEFT(sg.string, num.n)) as prefix,
        COUNT(DISTINCT LEFT(sg.string, num.n)) as distinct_count,
        COUNT(sg.string) as total_count,
        (SELECT COUNT(*) FROM string_groups WHERE group_id = sg.group_id) as group_size
    FROM string_groups sg
    JOIN Numbers num ON num.n <= LENGTH(sg.string) OR LENGTH(sg.string) = 0
    GROUP BY sg.group_id, num.n
)
SELECT 
    g.group_id,
    COALESCE(MAX(CASE WHEN pc.distinct_count = 1 AND pc.total_count = g.group_size THEN pc.prefix ELSE '' END), '') as longest_prefix
FROM (SELECT group_id, COUNT(*) as group_size FROM string_groups GROUP BY group_id) g
LEFT JOIN PrefixCheck pc ON g.group_id = pc.group_id
GROUP BY g.group_id
ORDER BY g.group_id;
""",
                "full_explanation": r"""
#### 1. Helper Function Signature & Empty-Input Guard

**`def get_longest_prefix(strings):`**
- `def` — Python keyword declaring the group-level prefix solver.
- `get_longest_prefix` — descriptive function name for finding the dynamic longest common prefix of any collection of strings.
- `(strings)` — accepts one group's Pandas `Series` (or iterable) of strings; `:` opens the function body.

**`strings = list(strings)`**
- `strings = list(strings)` — converts the incoming `Series` into a native Python `list` so truthiness checks and sorting operate predictably without Pandas Series ambiguity errors.

**`if not strings:`**
- `if not strings:` — guards against an empty group (`len == 0`) before any indexing (`strings[0]`) is attempted, preventing `IndexError`.

**`return ""`**
- `return ""` — returns the empty string `""` when no strings exist in the group.

#### 2. Lexicographic Boundary Reduction

**`strings = sorted(strings)`**
- `sorted(strings)` — returns a new list sorted in ascending lexicographic (alphabetical) order.
- Why this works: in lexicographic order, the two strings that diverge earliest across the entire group are guaranteed to sit at the two extreme ends (`strings[0]` and `strings[-1]`), eliminating the need to compare interior strings.

**`first = strings[0]`**
- `first =` — binds the lexicographically smallest string in the group (e.g., `""` in `["", "abc"]`, or `"internet"` in `["internet", "intervene", "interview"]`).
- `strings[0]` — index `0` retrieves the lower boundary after sorting.

**`last = strings[-1]`**
- `last =` — binds the lexicographically largest string in the group (e.g., `"abc"` or `"interview"`).
- `strings[-1]` — negative index `-1` retrieves the upper boundary after sorting.

#### 3. Character-by-Character Comparison Loop

**`prefix = []`**
- `prefix = []` — initializes an empty list buffer to collect matching characters in `O(1)` amortized append time (avoiding repeated quadratic string concatenation inside the loop).

**`for i in range(min(len(first), len(last))):`**
- `len(first)`, `len(last)` — compute the lengths of both boundary strings.
- `min(...)` — caps the iteration count at the shorter boundary string so `first[i]` and `last[i]` never raise `IndexError` (and if either is `""`, `range(0)` executes zero iterations).
- `for i in range(...)` — steps index `i` sequentially from `0` up to `min_len - 1`.

**`if first[i] == last[i]:`**
- `first[i] == last[i]` — checks whether both extreme strings have the exact same character at position `i` (which guarantees every string sorted between them also has that character at position `i`).

**`prefix.append(first[i])`**
- `prefix.append(first[i])` — records the matching character into the `prefix` list buffer.

**`else:`**
- `else:` — branch entered at the very first character index where `first` and `last` diverge.

**`break`**
- `break` — terminates the `for` loop immediately so later matching characters after a mismatch are never appended.

**`return "".join(prefix)`**
- `"".join(prefix)` — concatenates all collected characters with an empty delimiter `""` into a single string (returning `""` when `prefix` is empty).
- `return` — sends the group's longest common prefix back to `.apply()`.

#### 4. Group-Level Execution & Result Assembly

**`result = df.groupby("group_id")["string"].apply(get_longest_prefix).reset_index(name="longest_prefix")`**
- `result =` — stores the final output DataFrame expected by the grader.
- `df.groupby("group_id")["string"]` — partitions `df` into 5 groups (`group_id` `1` through `5`) and selects the `"string"` column.
- `.apply(get_longest_prefix)` — executes `get_longest_prefix` on each group's strings.
- `.reset_index(name="longest_prefix")` — restores `group_id` as a regular column and names the computed column `"longest_prefix"`.

#### Putting It Together
Group `1` sorts to `["internet", "intervene", "interview"]`; comparing `first="internet"` and `last="interview"` matches indices `0..4` (`"inter"`) and breaks at `'n' != 'v'`. Group `2` sorts to `["", "abc"]`; `min(0, 3)` is `0`, so the loop skips and returns `""`. Group `3` (`["same", "same"]`) matches all 4 chars (`"same"`). Group `4` (`["prefix", "prefixes"]`) caps at `min(6, 8) = 6` and returns `"prefix"`. Group `5` (`["cat", "dog"]`) breaks at index `0` and returns `""`. `.reset_index(...)` outputs all 5 rows in `result`.
""",
                "full_explanation_sql": r"""
#### 1. Recursive Tally CTE: `Numbers`

**`WITH RECURSIVE Numbers AS (`**
- `WITH RECURSIVE` — introduces a Common Table Expression allowed to reference itself iteratively to generate sequential rows.
- `Numbers AS (` — names the generated tally table that supplies candidate prefix lengths `n = 1, 2, ..., 100`.

**`SELECT 1 as n`**
- `SELECT 1 as n` — anchor (base) member of the recursion, emitting the starting prefix length `1` in column `n`.

**`UNION ALL`**
- `UNION ALL` — appends each recursive iteration's row onto the previous set without duplicate-elimination overhead (safe because `n` strictly increases).

**`SELECT n + 1 FROM Numbers WHERE n < 100`**
- `SELECT n + 1` — recursive step incrementing the previous length by `1`.
- `FROM Numbers` — reads the rows generated in the prior recursion step.
- `WHERE n < 100` — termination guard stopping recursion once `n` reaches `100` (preventing an infinite loop and bounding maximum tested prefix length to `100`).

**`),`**
- `),` — closes `Numbers` and chains into the next CTE `PrefixCheck`.

#### 2. Per-Length Prefix Evaluation CTE: `PrefixCheck`

**`PrefixCheck AS (`**
- `PrefixCheck AS (` — defines a CTE that tests every candidate prefix length `n` for each `group_id`.

**`SELECT`**
- `SELECT` — opens the per-`(group_id, n)` metric projection.

**`sg.group_id,`**
- `sg.group_id,` — emits the group identifier from aliased base table `sg`.

**`num.n,`**
- `num.n,` — emits the candidate prefix length currently being tested.

**`MIN(LEFT(sg.string, num.n)) as prefix,`**
- `LEFT(sg.string, num.n)` — slices the first `num.n` characters of each string in the group.
- `MIN(...) as prefix` — picks the candidate prefix string for this `(group_id, n)` bucket (when `distinct_count = 1`, `MIN` equals the sole unanimous prefix).

**`COUNT(DISTINCT LEFT(sg.string, num.n)) as distinct_count,`**
- `COUNT(DISTINCT ...)` — counts how many unique length-`n` prefixes exist inside this group; a value of `1` means all participating strings agree at length `n`.

**`COUNT(sg.string) as total_count,`**
- `COUNT(sg.string)` — counts how many rows from the group joined at length `n`; comparing this against `group_size` prevents shorter strings that dropped out of the join from falsely letting longer strings claim consensus.

**`(SELECT COUNT(*) FROM string_groups WHERE group_id = sg.group_id) as group_size`**
- `(SELECT COUNT(*) ...)` — correlated scalar subquery computing the total row count of `sg.group_id` in `string_groups`, stored as `group_size`.

**`FROM string_groups sg`**
- `FROM string_groups sg` — scans the raw input rows and aliases `string_groups` as `sg`.

**`JOIN Numbers num ON num.n <= LENGTH(sg.string) OR LENGTH(sg.string) = 0`**
- `JOIN Numbers num` — expands each string row across candidate prefix lengths `num.n`.
- `ON num.n <= LENGTH(sg.string)` — keeps only lengths up to the string's actual length so a short string like `"prefix"` (length `6`) stops contributing at `n = 7` (making `total_count < group_size` for `n >= 7`).
- `OR LENGTH(sg.string) = 0` — explicitly keeps empty strings `""` paired with `Numbers` so an empty string inside a group (like group `2`: `["abc", ""]`) contributes `''` to `LEFT(sg.string, num.n)`, forcing `distinct_count = 2` (`'a'` vs `''`) instead of silently disappearing.

**`GROUP BY sg.group_id, num.n`**
- `GROUP BY sg.group_id, num.n` — aggregates expanded rows to one summary row per `(group_id, n)` pair.

**`)`**
- `)` — closes the `PrefixCheck` CTE definition.

#### 3. Outer Query: Selecting the Longest Valid Prefix

**`SELECT`**
- `SELECT` — opens the final per-group output projection.

**`g.group_id,`**
- `g.group_id,` — emits every `group_id` from the master group table `g`.

**`COALESCE(MAX(CASE WHEN pc.distinct_count = 1 AND pc.total_count = g.group_size THEN pc.prefix ELSE '' END), '') as longest_prefix`**
- `CASE WHEN pc.distinct_count = 1 AND pc.total_count = g.group_size` — accepts a candidate prefix only if (1) all participating strings matched (`distinct_count = 1`) **and** (2) every row in the group participated (`total_count = g.group_size`).
- `THEN pc.prefix ELSE '' END` — yields the valid prefix string when both checks pass, or `''` otherwise.
- `MAX(...)` — among all valid prefixes for one group (e.g., `'i'`, `'in'`, `'int'`, `'inte'`, `'inter'`), every longer prefix is lexicographically strictly greater than its shorter prefixes, so `MAX()` deterministically selects the longest valid prefix.
- `COALESCE(..., '')` — converts a `NULL` result (if a group had no matching `PrefixCheck` rows) into `''`.
- `as longest_prefix` — aliases the final expression to `longest_prefix`.

**`FROM (SELECT group_id, COUNT(*) as group_size FROM string_groups GROUP BY group_id) g`**
- `(SELECT group_id, COUNT(*) as group_size FROM string_groups GROUP BY group_id) g` — derived table producing 1 row per unique `group_id` with its true `group_size`, ensuring no group is ever lost even if it has zero valid prefixes.

**`LEFT JOIN PrefixCheck pc ON g.group_id = pc.group_id`**
- `LEFT JOIN PrefixCheck pc` — attaches all candidate length summaries for each group while preserving groups that produce no valid matches.
- `ON g.group_id = pc.group_id` — join predicate aligning group metadata with its prefix evaluations.

**`GROUP BY g.group_id`**
- `GROUP BY g.group_id` — collapses all candidate lengths for a group back into one final row per `group_id`.

**`ORDER BY g.group_id;`**
- `ORDER BY g.group_id` — sorts the 5 output groups in ascending `group_id` order; `;` terminates the query.

#### Putting It Together
The grain begins at 11 rows in `string_groups`, expands in `PrefixCheck` to one row per `(group_id, n)` where `n` ranges over string lengths, and collapses back to 1 row per `group_id` in the outer query. Group `1` (`'interview'`, `'intervene'`, `'internet'`) passes `distinct_count = 1` and `total_count = 3` for `n = 1..5`, so `MAX()` picks `'inter'`. Group `2` (`'abc'`, `''`) yields `distinct_count = 2` for `n = 1..3` and `total_count = 1 < 2` beyond that, resolving to `''`. Group `3` resolves to `'same'`, group `4` (`'prefix'`, `'prefixes'`) drops `total_count` from `2` to `1` at `n = 7` and stops at `'prefix'`, and group `5` (`'cat'`, `'dog'`) fails at `n = 1`, returning `''`.
""",
                "expected_output": pd.DataFrame({
                    "group_id": [1, 2, 3, 4, 5],
                    "longest_prefix": ["inter", "", "same", "prefix", ""]
                }),
                "big_o_explanation": "Time Complexity: O(N log N * M) in Python due to the `.sorted()` operation on strings of max length M. Comparing only the first and last takes O(M). In SQL, the recursive CTE scales to O(N * M) as it builds character rows. Space Complexity: O(N * M) in memory to store the strings/lists. Sorting optimizes the comparisons by reducing them from testing every string against every other string (O(N * M)) to just checking the two bounds.",
                "follow_up_probes": [
                    "In Python, what is the time complexity of sorting vs checking character by character?",
                    "In SQL, why do we need to compare `total_count` to the original `group_size`? (To ensure all strings actually contributed to a prefix of length n)."
                ]
            }
        ]
    }
