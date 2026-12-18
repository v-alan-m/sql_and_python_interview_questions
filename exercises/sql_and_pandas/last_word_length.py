import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['strings', 'sql', 'pandas'],
        "title": "Last Word Length",
        "subtitle": "Pandas Aggregation",
        "description": "Given a string `s` consisting of words and spaces, return the length of the last word in the string. A word is a maximal substring consisting of non-space characters only.",
        "data": pd.DataFrame({
            "string": ["Hello World", "   fly me   to   the moon  ", "luffy is still joyboy"]
        }),
        "table_name": "text_data",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "The `.split()` method in Python handles trailing whitespaces automatically if used without arguments. Alternatively, `.strip()` the string first.",
        "hint_sql": "SQL string manipulation varies by dialect. You typically need to `TRIM()` trailing spaces first, then find the position of the last space using `REVERSE()` and `CHARINDEX()` or `STRPOS()`. The difference is the last word length.",
        "solution_python": """
def get_last_word_length(s):
    # .strip() removes leading and trailing whitespace
    # .split(' ') splits strictly by space
    # words = s.strip().split(' ')
    # return len(words[-1])
    
    # Even simpler: .split() with no args handles all contiguous whitespace
    words = s.split()
    return len(words[-1]) if words else 0

df["last_word_length"] = df["string"].apply(get_last_word_length)
result = df
""",
        "solution_sql": """
-- Example for PostgreSQL / standard SQL functions
-- 1. Trim trailing spaces
-- 2. Reverse the trimmed string so the target word is at the beginning
-- 3. Find the position of the first space in the reversed string
-- 4. If there's no space, the whole trimmed string is the word. Else, it's the index - 1.

SELECT 
    string,
    CASE 
        WHEN POSITION(' ' IN REVERSE(TRIM(string))) = 0 
        THEN LENGTH(TRIM(string))
        ELSE POSITION(' ' IN REVERSE(TRIM(string))) - 1
    END AS last_word_length
FROM text_data;
""",
        "deep_dive": "Python makes tokenization incredibly easy; `.split()` is an internal O(N) C-implementation that perfectly handles variable length whitespace natively. Doing string parsing backwards conceptually (without creating an array of strings first) is standard in SQL or lower-level languages like C to avoid massive memory allocations or when arrays aren't natively supported.",
        "big_o_explanation": "Regardless of dialect, characters must be inspected sequentially equating to a linear bounds process. **Time Complexity natively hits O(N)** since `.split()` maps the string or `REVERSE()` inverts all individual bytes structurally. **Space Complexity remains O(N)** bounded respectively to string or split array instantiations.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Single Word Evaluation",
                "scenario": "Calculate the length of the string, assuming it contains exactly one word without any spaces.",
                "hint": "In Python, use `len()`. In SQL, use `LENGTH()`.",
                "data": pd.DataFrame({
                    "string": ["Hello", "world", "Python"]
                }),
                "evaluation_criteria": [
                    "Basic string length calculation."
                ],
                "solution_code": """\
def get_last_word_length(s):
    return len(s)

df["last_word_length"] = df["string"].apply(get_last_word_length)
result = df
""",
                "solution_sql": """\
SELECT 
    string,
    LENGTH(string) AS last_word_length
FROM text_data;
""",
                "full_explanation": r"""
#### 1. Helper Function: `get_last_word_length`

**`def get_last_word_length(s):`**
- `def` — Python keyword defining a reusable row-level transformation function.
- `get_last_word_length` — snake_case identifier encapsulating the length calculation so the interface stays consistent as spacing complexity grows.
- `(s)` — single parameter receiving one string value from the DataFrame column; `:` opens the indented function body.

**`return len(s)`**
- `return` — sends the computed integer back to `.apply(...)` for the current row.
- `len(s)` — built-in Python function returning the exact character count of single-word string `s` in `O(1)` time (because Python `str` objects cache their length internally); since Stage 1 guarantees no spaces, the entire string is the last word.

#### 2. Column Assignment & Result Output

**`df["last_word_length"] = df["string"].apply(get_last_word_length)`**
- `df["last_word_length"] =` — creates a new integer column `"last_word_length"` on `df` alongside the existing `"string"` column.
- `df["string"]` — selects the input text Series (`"Hello"`, `"world"`, `"Python"`).
- `.apply(get_last_word_length)` — passes the function object itself (no parentheses) so Pandas invokes `get_last_word_length(s)` once per element and collects the returned integers into an aligned Series.

**`result = df`**
- `result = df` — binds the augmented 2-column DataFrame (`string`, `last_word_length`) to the expected output variable `result`.

#### Putting It Together
Each row of `df["string"]` enters `get_last_word_length(s)` via `.apply(...)`: `"Hello"` returns `5`, `"world"` returns `5`, and `"Python"` returns `6`. Pandas stores `[5, 5, 6]` in `df["last_word_length"]` and binds the resulting 3-row, 2-column DataFrame to `result`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM text_data;`**
- `FROM` — identifies the input relation supplying one string per row.
- `text_data` — source table containing the `string` column (`'Hello'`, `'world'`, `'Python'`); `;` terminates the SQL statement.

#### 2. Projection & String Length Calculation (`SELECT`)

**`SELECT`**
- `SELECT` — declares the columns returned for each input row without changing table grain.

**`string,`**
- `string` — outputs the original input word verbatim so each row's length remains paired with its source text; the comma separates projected expressions.

**`LENGTH(string) AS last_word_length`**
- `LENGTH(string)` — standard SQL string function returning the character count of `string`; because Stage 1 guarantees single words with zero spaces, the full string length equals the last word's length.
- `AS last_word_length` — aliases the computed column to match the required output schema.

#### Putting It Together
`text_data` starts with 3 rows at 1-row-per-string grain (`'Hello'`, `'world'`, `'Python'`). The query preserves that exact 3-row grain while evaluating `LENGTH(string)` on each row to append `last_word_length` values `5`, `5`, and `6` alongside the original `string` column.
""",
                "expected_output": pd.DataFrame({
                    "string": ["Hello", "world", "Python"],
                    "last_word_length": [5, 5, 6]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)** or **O(1)**. Python's `len()` accesses pre-calculated lengths instantly yielding *O(1)*. A strictly compliant SQL iteration executes linearly scanning terminators inherently reflecting *O(N)* scaling natively.\n**Space Complexity:** **O(1)** assessing pure length references without new string generation dynamically avoids extra byte memory allocation.",
                "follow_up_probes": [
                    "What is the time complexity of the length function in Python?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Clean Sentence",
                "scenario": "The string now contains multiple words separated by single spaces. There are no leading or trailing spaces. Find the length of the last word.",
                "hint": "In Python, split the string by space and take the last element. In SQL, you can reverse the string and find the first space.",
                "data": pd.DataFrame({
                    "string": ["Hello World", "Data Engineering", "SQL and Python", "Python"]
                }),
                "evaluation_criteria": [
                    "Splitting strings into arrays/lists.",
                    "Accessing the last element.",
                    "SQL string manipulation functions (REVERSE, POSITION)."
                ],
                "solution_code": """\
def get_last_word_length(s):
    words = s.split(' ')
    return len(words[-1])

df["last_word_length"] = df["string"].apply(get_last_word_length)
result = df
""",
                "solution_sql": """\
SELECT 
    string,
    CASE 
        WHEN POSITION(' ' IN REVERSE(string)) = 0 THEN LENGTH(string)
        ELSE POSITION(' ' IN REVERSE(string)) - 1
    END AS last_word_length
FROM text_data;
""",
                "full_explanation": r"""
#### 1. Helper Function: `get_last_word_length`

**`def get_last_word_length(s):`**
- `def` — declares a reusable Python function for row-level sentence parsing.
- `get_last_word_length` — descriptive function name matching the problem contract.
- `(s)` — single parameter receiving one clean space-delimited sentence (with no leading or trailing spaces); `:` begins the function body.

**`words = s.split(' ')`**
- `words =` — stores the list of extracted word tokens in a local variable.
- `s.split(' ')` — splits string `s` on every single space `' '`; for multi-word strings like `"SQL and Python"` it returns `["SQL", "and", "Python"]`, and for single-word strings with no spaces like `"Python"` it still returns a 1-element list `["Python"]`.

**`return len(words[-1])`**
- `return` — returns the final integer character count for the row.
- `words[-1]` — Python negative indexing selecting the last element of `words` regardless of how many words the sentence contains (works uniformly for 1-word, 2-word, and 3-word inputs).
- `len(...)` — counts the characters in that final word string.

#### 2. Column Assignment & Result Output

**`df["last_word_length"] = df["string"].apply(get_last_word_length)`**
- `df["last_word_length"] =` — adds the computed `"last_word_length"` column to `df`.
- `df["string"]` — selects the Series of clean sentences.
- `.apply(get_last_word_length)` — invokes `get_last_word_length` on each string value in `df["string"]` and builds an aligned integer Series of results.

**`result = df`**
- `result = df` — assigns the updated 2-column DataFrame (`string`, `last_word_length`) to `result`.

#### Putting It Together
`.apply(get_last_word_length)` processes all 4 rows of `df["string"]`: `"Hello World"` splits into `["Hello", "World"]` and `len("World")` yields `5`; `"Data Engineering"` yields `11`; `"SQL and Python"` splits into `["SQL", "and", "Python"]` and yields `6`; and single-word `"Python"` splits into `["Python"]` so `words[-1]` is `"Python"` with length `6`. The resulting `[5, 11, 6, 6]` column is attached to `df` and returned via `result`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM text_data;`**
- `FROM text_data` — reads the 4 clean sentence rows from `text_data` (`'Hello World'`, `'Data Engineering'`, `'SQL and Python'`, `'Python'`); `;` terminates the SQL statement.

#### 2. Projection & Conditional Reverse-Search (`SELECT` / `CASE`)

**`SELECT`**
- `SELECT` — projects the original text alongside the computed last-word length at the same 1-row-per-string grain.

**`string,`**
- `string` — emits the raw input sentence verbatim; the comma separates projected expressions.

**`CASE`**
- `CASE` — opens a conditional expression branching between single-word strings (no spaces) and multi-word sentences (at least one space).

**`WHEN POSITION(' ' IN REVERSE(string)) = 0 THEN LENGTH(string)`**
- `WHEN` — defines the single-word guard condition.
- `REVERSE(string)` — reverses all characters of `string` so the last word moves to the very front (e.g., `'Python'` becomes `'nohtyP'`, `'Hello World'` becomes `'dlroW olleH'`).
- `POSITION(' ' IN ...)` — scans left-to-right for the first space `' '` and returns its 1-based character index, or `0` when no space exists in the string.
- `= 0` — matches single-word rows containing zero spaces (preventing `0 - 1 = -1` from being returned).
- `THEN LENGTH(string)` — returns the full character count of `string` when no space is present.

**`ELSE POSITION(' ' IN REVERSE(string)) - 1`**
- `ELSE` — handles every multi-word sentence where at least one space exists.
- `POSITION(' ' IN REVERSE(string))` — finds the 1-based index of the first space in the reversed string, which sits immediately after the reversed last word (e.g., in `'dlroW olleH'`, the space is at index `6`).
- `- 1` — subtracts `1` to exclude the space itself, leaving the exact character length of the last word (`6 - 1 = 5`).

**`END AS last_word_length`**
- `END` — closes the `CASE` expression.
- `AS last_word_length` — aliases the resulting integer column to `last_word_length`.

#### Putting It Together
`text_data` enters at 4 rows (1 row per sentence) and keeps that exact grain throughout. `'Hello World'` reverses to `'dlroW olleH'` (first space at position `6` -> `6 - 1 = 5`); `'Data Engineering'` reverses to `'gnireenignE ataD'` (position `12` -> `11`); `'SQL and Python'` reverses to `'nohtyP dna LQS'` (position `7` -> `6`); and `'Python'` reverses to `'nohtyP'` (position `0` -> hits `WHEN` branch -> `LENGTH('Python') = 6`). The query outputs all 4 rows with `last_word_length` `[5, 11, 6, 6]`.
""",
                "expected_output": pd.DataFrame({
                    "string": ["Hello World", "Data Engineering", "SQL and Python", "Python"],
                    "last_word_length": [5, 11, 6, 6]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Splicing text blocks commands inspecting each underlying character guaranteeing deterministic linear processing execution constraints.\n**Space Complexity:** **O(N)** scaling directly proportionally since Python conceptually generates entirely fresh fragmented word tuples, while SQL enforces creating comprehensive reverse copied memory copies internally.",
                "follow_up_probes": [
                    "How does splitting the entire string affect memory usage if the string is extremely large?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Messy Spacing",
                "scenario": "The input string may contain leading spaces, trailing spaces, and multiple spaces between words. Return the length of the last non-space word.",
                "hint": "In Python, consider how `.split()` behaves with and without arguments, or use `.strip()`. In SQL, use `TRIM()`.",
                "data": pd.DataFrame({
                    "string": ["Hello World", "   fly me   to   the moon  ", "luffy is still joyboy", "   a   "]
                }),
                "evaluation_criteria": [
                    "Robust whitespace handling.",
                    "Python's default `split()` behavior.",
                    "SQL `TRIM()` function."
                ],
                "solution_code": """\
def get_last_word_length(s):
    words = s.split()
    return len(words[-1]) if words else 0

df["last_word_length"] = df["string"].apply(get_last_word_length)
result = df
""",
                "solution_sql": """\
SELECT 
    string,
    CASE 
        WHEN POSITION(' ' IN REVERSE(TRIM(string))) = 0 THEN LENGTH(TRIM(string))
        ELSE POSITION(' ' IN REVERSE(TRIM(string))) - 1
    END AS last_word_length
FROM text_data;
""",
                "full_explanation": r"""
#### 1. Helper Function: `get_last_word_length`

**`def get_last_word_length(s):`**
- `def` — defines a reusable Python helper function for robust word extraction.
- `get_last_word_length` — clear snake_case function name representing the row transformation.
- `(s)` — single string parameter accepting text with arbitrary leading, trailing, or repeated internal spaces; `:` opens the function body.

**`words = s.split()`**
- `words =` — binds the cleaned list of non-empty word tokens to a local variable.
- `s.split()` — calling `.split()` with **no arguments** (unlike `.split(' ')`) both strips all leading/trailing whitespace and collapses arbitrary runs of consecutive whitespace into a single delimiter; this prevents empty `""` strings from landing at `words[-1]` when a string has trailing spaces (such as `"   a   "` or `"   fly me   to   the moon  "`).

**`return len(words[-1]) if words else 0`**
- `return` — emits the final integer length back to the caller.
- `len(words[-1])` — indexes the last non-empty word with `-1` and returns its character count when at least one word exists.
- `if words else 0` — inline conditional guard checking truthiness of `words` (an empty list `[]` is falsy); if an input string is empty `""` or whitespace-only `"   "`, this branch safely returns `0` instead of crashing with `IndexError` on `words[-1]`.

#### 2. Column Assignment & Result Output

**`df["last_word_length"] = df["string"].apply(get_last_word_length)`**
- `df["last_word_length"] =` — appends the computed `"last_word_length"` integer column to `df`.
- `df["string"]` — selects the Series of messy input strings.
- `.apply(get_last_word_length)` — executes `get_last_word_length` on each row of `df["string"]` and stores the returned lengths in an aligned Series.

**`result = df`**
- `result = df` — binds the final 2-column DataFrame (`string`, `last_word_length`) to `result`.

#### Putting It Together
Each string in `df["string"]` passes through `get_last_word_length(s)`: `"Hello World"` splits into `["Hello", "World"]` (`5`); `"   fly me   to   the moon  "` collapses all irregular spaces into `["fly", "me", "to", "the", "moon"]` (`4`); `"luffy is still joyboy"` yields `["luffy", "is", "still", "joyboy"]` (`6`); and `"   a   "` yields `["a"]` (`1`) — while an all-spaces string would produce `[]` and safely return `0`. Pandas writes `[5, 4, 6, 1]` into `df["last_word_length"]` and assigns the 4-row DataFrame to `result`.
""",
                "full_explanation_sql": r"""
#### 1. Source Table (`FROM`)

**`FROM text_data;`**
- `FROM text_data` — reads all 4 messy-spacing rows from `text_data`; `;` terminates the SQL statement.

#### 2. Projection & Trimmed Reverse-Search (`SELECT` / `CASE`)

**`SELECT`**
- `SELECT` — outputs the raw string alongside its last-word length without altering row grain.

**`string,`**
- `string` — preserves the original untrimmed input text so output rows match the input schema verbatim; the comma separates projected expressions.

**`CASE`**
- `CASE` — begins conditional logic separating single-word inputs (after trimming) from multi-word inputs.

**`WHEN POSITION(' ' IN REVERSE(TRIM(string))) = 0 THEN LENGTH(TRIM(string))`**
- `WHEN` — guards rows that contain only one word once outer spaces are stripped.
- `TRIM(string)` — strips all leading and trailing spaces first; this is essential so trailing spaces do not appear at index `1` after reversing (which would wrongly compute `1 - 1 = 0`) and so `'   a   '` reduces cleanly to `'a'`.
- `REVERSE(...)` — reverses the trimmed string so the final word moves to position `1`.
- `POSITION(' ' IN ...) = 0` — checks whether zero internal spaces remain in the trimmed string (matching single-word inputs like `'   a   '` -> `'a'`).
- `THEN LENGTH(TRIM(string))` — measures the length of the **trimmed** string (not raw `string`), returning `1` for `'   a   '` instead of `7`.

**`ELSE POSITION(' ' IN REVERSE(TRIM(string))) - 1`**
- `ELSE` — runs for multi-word strings that still contain at least one internal space after trimming.
- `POSITION(' ' IN REVERSE(TRIM(string)))` — locates the 1-based index of the first space immediately following the reversed final word; repeated internal spaces between earlier words do not affect this result because the scan stops at the very first space after the last word.
- `- 1` — subtracts the space's own position to yield the exact length of the last word.

**`END AS last_word_length`**
- `END` — closes the `CASE` block.
- `AS last_word_length` — aliases the computed integer column to `last_word_length`.

#### Putting It Together
`text_data` enters and exits at a 4-row, 1-row-per-string grain. `'Hello World'` trims to `'Hello World'` and reverses to `'dlroW olleH'` (first space at `6` -> `5`); `'   fly me   to   the moon  '` trims to `'fly me   to   the moon'` and reverses to `'noom eht   ot   em ylf'` (first space at `5` -> `4`, unaffected by triple spaces later in the reversed string); `'luffy is still joyboy'` yields position `7` -> `6`; and `'   a   '` trims to `'a'` (position `0` -> hits `WHEN` branch -> `LENGTH('a') = 1`). The query emits all 4 rows paired with `[5, 4, 6, 1]`.
""",
                "expected_output": pd.DataFrame({
                    "string": ["Hello World", "   fly me   to   the moon  ", "luffy is still joyboy", "   a   "],
                    "last_word_length": [5, 4, 6, 1]
                }),
                "big_o_explanation": "**Time Complexity:** **O(N)**. Advancing whitespace management (e.g. `strip()` trimming sequences or sequential delimitation iterations) scales uniformly relative to total foundational text sizes strictly mirroring structural *O(N)* performance curves.\n**Space Complexity:** **O(N)** ensuring parsing logic extracts tokens natively to independently isolated block elements securely separated from earlier text structures.",
                "follow_up_probes": [
                    "Can you solve this in Python without creating a new list of words?",
                    "What is the time complexity of reversing the string in SQL and is there an alternative?"
                ]
            }
        ]
    }
