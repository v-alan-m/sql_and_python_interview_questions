import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'sets', 'arrays'],
        "title": "Keyboard Row",
        "subtitle": "Loops, Arrays / Lists, Sets",
        "description": "Given an array of words, return the words that can be typed using letters of the alphabet on only one row of an American QWERTY keyboard (e.g., 'Alaska' is on the middle row, so it should be kept).",
        "data": pd.DataFrame({
            "word": ["Hello", "Alaska", "Dad", "Peace"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Define three `set`s of characters, one for each keyboard row. Convert each word into a `set` of its lowercase characters. Use the subset method (`<=` operator) to check if the word's characters are completely contained within any of the three row sets.",
        "hint_sql": "Not applicable",
        "solution_python": """
def check_single_row(word):
    # Define row sets (lowercase)
    row1 = set("qwertyuiop")
    row2 = set("asdfghjkl")
    row3 = set("zxcvbnm")
    
    # Convert word to a set of lowercase letters
    word_set = set(str(word).lower())
    
    # Check if the word set is a subset of any row
    # The <= operator checks for subset in Python sets
    return (word_set <= row1) or (word_set <= row2) or (word_set <= row3)

# Filter the dataframe keeping only rows that evaluate to True
df_filtered = df[df["word"].apply(check_single_row)].reset_index(drop=True)
result = df_filtered
""",
        "solution_sql": "Not applicable",
        "deep_dive": "Converting a word to a Set takes O(W) time where W is word length. Checking `subset <= row_set` also takes O(W) operations sequentially. Sets provide highly efficient subset and intersection calculations compared to iterating through arrays manually. Overall time complexity across N words of average length W is O(N * W).",
        "big_o_explanation": "Converting each exact word literal string to a Python `set` internally invokes an `O(W)` pass where W is the word's length. Evaluating dynamic subsets mathematically natively via `<= ` is also sequentially bound at `O(W)`. With `N` total strings being fed inside the dataset, it generates an overarching **O(N * W) Time Complexity**. Constructing sets produces an exact copy matching characters natively yielding roughly **O(N * W)** total Space representation footprint within memory.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Top Row Only",
                "scenario": "The interviewer asks you to write a function that only returns words that can be typed entirely on the *top row* of a QWERTY keyboard ('qwertyuiop'). All inputs are guaranteed to be lowercase strings.",
                "hint": "Define a `set` containing the letters of the top row. Convert each word to a `set` and use the subset operator (`<=`) to check if the word's letters are completely contained within the top row set. Use boolean indexing to filter the DataFrame.",
                "data": pd.DataFrame({"word": ["type", "hello", "power", "world"]}),
                "evaluation_criteria": [
                    "Ability to define character sets.",
                    "Usage of set operations (`<=` or `.issubset()`).",
                    "Familiarity with Pandas `.apply()` for filtering."
                ],
                "solution_code": """\
def is_top_row(word):
    top_row = set("qwertyuiop")
    word_set = set(word)
    return word_set <= top_row

result = df[df["word"].apply(is_top_row)].reset_index(drop=True)""",
                "expected_output": pd.DataFrame({"word": ["type", "power"]}),
                "follow_up_probes": [
                    "What is the time complexity of converting a string to a set?",
                    "Are there any edge cases with an empty string here?"
                ],
                "big_o_explanation": "Set creation is optimized deeply natively inside the Python interpreter core runtime. Extracting uniqueness iteratively inherently carries exactly `O(W)` time internally alongside `O(W)` auxiliary array mapping allocations. Total Time scaling across N words evaluates to precisely **O(N * W) Time Complexity** with very minimal footprint space.",
                "full_explanation": r"""
#### 1. Row-Membership Predicate: `is_top_row`

**`def is_top_row(word):`**
- `def` — Python keyword declaring a reusable predicate function that Pandas can run over each row value.
- `is_top_row` — descriptive snake_case name signaling a boolean return value (`True` if the word belongs exclusively to the top QWERTY row).
- `(word)` — single parameter receiving one lowercase string element from the `"word"` column; `:` starts the indented function body.

**`top_row = set("qwertyuiop")`**
- `top_row` — local variable storing the reference character alphabet for the top keyboard row.
- `=` — binds the constructed set object to `top_row`.
- `set("qwertyuiop")` — iterates over the 10-character string literal `"qwertyuiop"` and builds a hash-backed `set` (`{'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'}`), enabling `O(1)` average-case membership checks per character.

**`word_set = set(word)`**
- `word_set` — local variable holding the unique characters present in the candidate word.
- `set(word)` — deduplicates the characters of `word` into a `set` so repeated letters (like `'e'` in `"tree"`) are only checked once and character order is ignored.

**`return word_set <= top_row`**
- `return` — sends the boolean evaluation back to the caller (`.apply()`).
- `word_set <= top_row` — Python's set subset operator (equivalent to `word_set.issubset(top_row)`): returns `True` if and only if every distinct character in `word_set` also exists inside `top_row`. If even a single letter comes from another row, this evaluates to `False`.

#### 2. DataFrame Filtering & Index Reset

**`result = df[df["word"].apply(is_top_row)].reset_index(drop=True)`**
- `df["word"]` — selects the `"word"` Pandas `Series` from the input DataFrame `df`.
- `.apply(is_top_row)` — invokes `is_top_row` once per string in the Series, producing a boolean mask Series of `True`/`False` values aligned to `df`'s index.
- `df[...]` — boolean-indexes `df`, keeping only rows where the mask is `True` and dropping all others.
- `.reset_index(drop=True)` — renumbers the surviving rows cleanly from `0` to `k - 1`; `drop=True` discards the old scattered row indices instead of inserting them as an extra `"index"` column.
- `result = ...` — assigns the filtered, re-indexed DataFrame to the harness output variable `result`.

#### Putting It Together
Each row of `df["word"]` (`"type"`, `"hello"`, `"power"`, `"world"`) passes into `is_top_row()`:
- `"type"` becomes `{'t', 'y', 'p', 'e'}`, which is a subset of `top_row` → `True` (kept).
- `"hello"` becomes `{'h', 'e', 'l', 'o'}`; `'h'` and `'l'` are on the middle row → `False` (dropped).
- `"power"` becomes `{'p', 'o', 'w', 'e', 'r'}`, all in `top_row` → `True` (kept).
- `"world"` becomes `{'w', 'o', 'r', 'l', 'd'}`; `'l'` and `'d'` fail the subset check → `False` (dropped).
Boolean indexing retains rows `0` and `2`, and `.reset_index(drop=True)` compacts their indices to `0, 1`, producing `result` with `["type", "power"]`.
"""
            },
            {
                "stage_number": 2,
                "title": "All Three Rows (Lower Case)",
                "scenario": "Now extend your logic to support all letters. Return words that can be typed on *any single row* of the keyboard. Still lowercase words only.",
                "hint": "Define three separate sets, one for each row. Check if the word's character set is a subset of *any* of the three row sets using `or` conditions.",
                "data": pd.DataFrame({"word": ["tree", "dad", "peace", "cvs", "jazz"]}),
                "evaluation_criteria": [
                    "Extension of boolean logic to check multiple conditions (`or`).",
                    "Maintaining un-nested, clean logic."
                ],
                "solution_code": """\
def check_single_row(word):
    row1 = set("qwertyuiop")
    row2 = set("asdfghjkl")
    row3 = set("zxcvbnm")
    
    word_set = set(word)
    return (word_set <= row1) or (word_set <= row2) or (word_set <= row3)

result = df[df["word"].apply(check_single_row)].reset_index(drop=True)""",
                "expected_output": pd.DataFrame({"word": ["tree", "dad"]}),
                "follow_up_probes": [
                    "Is there a more dynamic way to check against the rows instead of hardcoding three `or` statements?",
                    "Would checking the rows in a specific order (e.g., top row first because it has the most vowels) improve the average performance?"
                ],
                "big_o_explanation": "While it requires evaluating exactly three rigid subset iterations conditionally independently in succession dynamically (e.g. `c <= row_1 OR c <= row_2 ...`), fixed constant limits of evaluating up to exactly 3 iterations behaves algorithmically constantly. So iterating across sets still stays squarely clamped underneath an **O(N * W) Time Complexity** boundary alongside identical identical string mapping Space Complexities securely.",
                "full_explanation": r"""
#### 1. Three-Row Predicate Function: `check_single_row`

**`def check_single_row(word):`**
- `def` — Python keyword declaring a reusable boolean predicate function.
- `check_single_row` — function name communicating that a word is valid if it fits entirely on any one of the three QWERTY rows.
- `(word)` — single parameter receiving one lowercase string from the `"word"` column; `:` begins the function body.

**`row1 = set("qwertyuiop")`**
- `row1` — set variable storing all 10 lowercase letters of the top QWERTY row.
- `set("qwertyuiop")` — expands the string into a hash set of single-character strings for fast `O(1)` per-letter membership tests.

**`row2 = set("asdfghjkl")`**
- `row2` — set variable storing all 9 lowercase letters of the middle (home) QWERTY row.
- `set("asdfghjkl")` — converts the middle-row alphabet string into a hash set.

**`row3 = set("zxcvbnm")`**
- `row3` — set variable storing all 7 lowercase letters of the bottom QWERTY row.
- `set("zxcvbnm")` — converts the bottom-row alphabet string into a hash set.

**`word_set = set(word)`**
- `word_set` — local set containing the unique characters in `word`.
- `set(word)` — removes duplicate characters and disregards letter order so subset tests operate strictly on the word's character vocabulary.

**`return (word_set <= row1) or (word_set <= row2) or (word_set <= row3)`**
- `return` — outputs the combined boolean result back to `.apply()`.
- `(word_set <= row1)`, `(word_set <= row2)`, `(word_set <= row3)` — three independent set subset checks verifying whether every character in `word_set` belongs entirely to `row1`, entirely to `row2`, or entirely to `row3`. Parentheses clarify operator grouping for readability.
- `or` — logical disjunction with short-circuit evaluation: as soon as one row check evaluates to `True`, Python immediately returns `True` without evaluating the remaining row sets; it returns `False` only if the word spans multiple rows (or contains characters absent from all three rows).

#### 2. DataFrame Filtering & Index Reset

**`result = df[df["word"].apply(check_single_row)].reset_index(drop=True)`**
- `df["word"]` — extracts the `"word"` Series from `df`.
- `.apply(check_single_row)` — runs `check_single_row` against every row value, returning a boolean Series mask.
- `df[...]` — filters `df` to retain only rows where the mask is `True`.
- `.reset_index(drop=True)` — replaces the non-contiguous post-filter index with a fresh `0..k-1` `RangeIndex` while discarding the previous index values (`drop=True`).
- `result = ...` — stores the final filtered DataFrame in `result`.

#### Putting It Together
Running `check_single_row` over `["tree", "dad", "peace", "cvs", "jazz"]`:
- `"tree"` → `{'t', 'r', 'e'} <= row1` is `True` (short-circuits and keeps row).
- `"dad"` → fails `row1`, then `{'d', 'a'} <= row2` is `True` (short-circuits and keeps row).
- `"peace"` → `{'p', 'e', 'a', 'c'}` mixes letters from `row1`, `row2`, and `row3` → `False` (dropped).
- `"cvs"` → `{'c', 'v', 's'}` mixes `row3` (`c`, `v`) with `row2` (`s`) → `False` (dropped).
- `"jazz"` → `{'j', 'a', 'z'}` mixes `row2` (`j`, `a`) with `row3` (`z`) → `False` (dropped).
After boolean filtering and `.reset_index(drop=True)`, `result` contains `["tree", "dad"]` at indices `0` and `1`.
"""
            },
            {
                "stage_number": 3,
                "title": "Mixed Case and Robustness",
                "scenario": "The input data is getting messier. Inputs now include capital letters, and some rows might theoretically contain missing values (NaN) or numeric types (like integers). Ensure your function safely handles these to return only valid words while safely rejecting bad types.",
                "hint": "Converting `np.nan` or integers directly to strings implicitly produces `'nan'` or numbers. They naturally fail keyboard row set matching (since numbers aren't in the alphabet sets, and `'nan'` uses letters from multiple rows). Force string conversion before lowercase conversion: `str(word).lower()`.",
                "data": pd.DataFrame({
                    "word": ["Alaska", "Dad", "Peace", 404, None, "Type"]
                }),
                "evaluation_criteria": [
                    "Understanding of data type conversion pitfalls (`str(NaN) == 'nan'`).",
                    "Usage of `.lower()` before set conversion safely.",
                    "Robustness against Non-String types in Pandas."
                ],
                "solution_code": """\
def check_single_row(word):
    # Define row sets (lowercase)
    row1 = set("qwertyuiop")
    row2 = set("asdfghjkl")
    row3 = set("zxcvbnm")
    
    # Convert word to a set of lowercase letters
    word_set = set(str(word).lower())
    
    # Check if the word set is a subset of any row
    # The <= operator checks for subset in Python sets
    return (word_set <= row1) or (word_set <= row2) or (word_set <= row3)

# Filter the dataframe keeping only rows that evaluate to True
result = df[df["word"].apply(check_single_row)].reset_index(drop=True)""",
                "expected_output": pd.DataFrame({"word": ["Alaska", "Dad", "Type"]}),
                "follow_up_probes": [
                    "How does `str(None)` behave, and why does your logic correctly discard it?",
                    "What's the overall time complexity of this filtered approach?",
                    "If we wanted to return a list of validity booleans instead of filtering the dataframe, how would you change it?"
                ],
                "big_o_explanation": "Performing safety string type coercions and dynamically standardizing case parameters eagerly by enforcing strict `.lower()` execution adds duplicate literal string copies simultaneously into Python runtime memory mappings, inflating explicit Space Complexities mathematically across entirely huge dataframe bounds securely. Yet algorithmically, resolving this dynamically continues generating absolutely exact **O(N * W) Time Complexity** outputs accurately smoothly.",
                "full_explanation": r"""
#### 1. Type-Safe & Case-Insensitive Predicate: `check_single_row`

**`def check_single_row(word):`**
- `def` — Python keyword defining a reusable predicate function applied per row.
- `check_single_row` — descriptive name indicating a single-row QWERTY check resilient to dirty inputs.
- `(word)` — accepts any cell value from `df["word"]`, including mixed-case strings (`"Alaska"`), integers (`404`), or missing values (`None` / `NaN`); `:` starts the function body.

**`row1 = set("qwertyuiop")`**
- `row1` — lowercase character set representing the top QWERTY keyboard row.
- `set("qwertyuiop")` — builds a hash set of the 10 lowercase letters `'q'` through `'p'`, excluding digits, punctuation, and uppercase letters.

**`row2 = set("asdfghjkl")`**
- `row2` — lowercase character set representing the middle QWERTY keyboard row.
- `set("asdfghjkl")` — builds a hash set of the 9 lowercase letters `'a'` through `'l'`.

**`row3 = set("zxcvbnm")`**
- `row3` — lowercase character set representing the bottom QWERTY keyboard row.
- `set("zxcvbnm")` — builds a hash set of the 7 lowercase letters `'z'` through `'m'`.

**`word_set = set(str(word).lower())`**
- `str(word)` — coerces non-string inputs safely into strings before any string method is invoked, preventing `AttributeError` when Pandas passes an integer (`404` → `"404"`) or `None` (`None` → `"None"`).
- `.lower()` — normalizes uppercase letters to lowercase (e.g., `"Alaska"` → `"alaska"`, `"None"` → `"none"`) so capitalized valid words match the lowercase row sets.
- `set(...)` — converts the normalized string into its unique character set and binds it to `word_set`. Because digits (`'4'`, `'0'`) do not appear in any row set, and `"none"` contains letters from multiple rows (`'n'` in `row3`, `'o'`/`'e'` in `row1`), dirty values are safely rejected without raising exceptions.

**`return (word_set <= row1) or (word_set <= row2) or (word_set <= row3)`**
- `return` — sends the final boolean verdict back to `.apply()`.
- `word_set <= row1`, `word_set <= row2`, `word_set <= row3` — subset operator checks verifying whether all characters of `word_set` lie inside a single keyboard row.
- `or` — short-circuit boolean OR returning `True` on the first matching row and `False` if none of the three rows fully contains `word_set`.

#### 2. DataFrame Filtering & Index Reset

**`result = df[df["word"].apply(check_single_row)].reset_index(drop=True)`**
- `df["word"]` — accesses the `"word"` column Series containing mixed types and missing values.
- `.apply(check_single_row)` — evaluates `check_single_row` on every element, returning a clean boolean mask Series.
- `df[...]` — retains only rows whose mask entry is `True`, preserving the original values (`"Alaska"`, `"Dad"`, `"Type"`) with their original capitalization intact.
- `.reset_index(drop=True)` — re-indexes the filtered rows sequentially from `0` without adding the old index as a column.
- `result = ...` — binds the cleaned output DataFrame to `result`.

#### Putting It Together
Tracing `["Alaska", "Dad", "Peace", 404, None, "Type"]` through `check_single_row`:
- `"Alaska"` → `"alaska"` → `{'a', 'l', 's', 'k'} <= row2` → `True` (kept as `"Alaska"`).
- `"Dad"` → `"dad"` → `{'d', 'a'} <= row2` → `True` (kept as `"Dad"`).
- `"Peace"` → `"peace"` → `{'p', 'e', 'a', 'c'}` spans three rows → `False` (dropped).
- `404` → `str(404).lower()` is `"404"` → `{'4', '0'}` is not a subset of any letter row → `False` (dropped).
- `None` → `str(None).lower()` is `"none"` → `{'n', 'o', 'e'}` mixes `row3` and `row1` → `False` (dropped).
- `"Type"` → `"type"` → `{'t', 'y', 'p', 'e'} <= row1` → `True` (kept as `"Type"`).
Filtering and resetting the index yields `result` containing `["Alaska", "Dad", "Type"]` at indices `0, 1, 2`.
"""
            }
        ]
    }
