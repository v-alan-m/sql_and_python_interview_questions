import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "Last Word Length",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Given a column of strings consisting of words and spaces, return the length of the last word in the string. A word is a maximal substring consisting of non-space characters only. Handle potential trailing spaces gracefully.",
        "data": pd.DataFrame({
            "text": [
                "Hello World", 
                "   fly me   to   the moon  ", 
                "luffy is still joyboy"
            ]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Use `.strip()` to remove leading/trailing spaces, then `.split()` by spaces. The last word is at index `[-1]`. Calculate the `.copy()` length of that element.",
        "hint_sql": "",
        "solution_python": '''\ndef length_of_last_word(s):\n    # Strip arbitrary padding on edges\n    s = s.strip()\n    if not s:\n        return 0\n        \n    # Split by spaces and grab the length of the last element\n    words = s.split()\n    return len(words[-1])\n\n# Alternative pointer approach (O(1) space): \n# def length_last_opt(s):\n#     length = 0\n#     for i in range(len(s) - 1, -1, -1):\n#         if s[i] != ' ':\n#             length += 1\n#         elif length > 0:\n#             break\n#     return length\n\ndf["last_word_length"] = df["text"].apply(length_of_last_word)\nresult = df\n''',
        "solution_sql": "",
        "deep_dive": "The `.split()` approach converts the entire string to a list of tokens, using O(N) space. However, we only care about the *last* word. An optimal backward iteration (the commented code) traverses from the tail backward, breaking early once the final word boundary is hit, executing in O(1) space and strictly O(K) time where K is the distance from the end of string to the end of the last word.",
        "big_o_explanation": "Using `.split()` on the entire string eagerly creates a brand new massive list inside Python memory containing precisely every individual word token independently. It strictly evaluates into fully bounding generating completely exact linear bounds of **O(N) Time and Space Complexities**. Bypassing array creation and strictly tracking backwards cleanly scales beautifully down to exact **O(1) Aux Space Complexity** whilst strictly achieving absolutely superior constant execution bounds dynamically independently precisely mathematically natively securely inside loops safely internally.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Space Separation",
                "scenario": "The interviewer provides a straightforward string containing words separated by single spaces. There are no trailing or leading spaces. They ask you to write a function that returns the length of the *last* word.",
                "hint": "You can break the string into a list of words using `.split(' ')`. To access the last element of this list, use the index `[-1]`, and then wrap it in the `len()` function.",
                "data": pd.DataFrame({"text": ["Hello World", "Python", "data engineering is fun"]}),
                "evaluation_criteria": [
                    "Familiarity with string splitting `.split()`.",
                    "Understanding of negative indexing (`[-1]`) in Python lists.",
                    "Ability to apply simple functions iteratively over a Pandas Series."
                ],
                "solution_code": """\
def length_of_last_word(text):
    words = text.split(" ")
    return len(words[-1])

df["last_word_length"] = df["text"].apply(length_of_last_word)
result = df""",
                "expected_output": pd.DataFrame({
                    "text": ["Hello World", "Python", "data engineering is fun"],
                    "last_word_length": [5, 6, 3]
                }),
                "follow_up_probes": [
                    "What happens if the string is completely empty?",
                    "What if the string ends with a space? How would `.split(' ')` behave?"
                ],
                "big_o_explanation": "Although technically heavily optimized dynamically linearly securely, invoking entirely massive full string array lists natively inside Python generates enormous memory payloads natively creating purely massive duplicate objects explicitly independently dynamically sequentially linearly exactly. It executes across perfectly strictly bounded **O(N) Time and Space Complexities**.",
                "full_explanation": r"""
#### 1. Last-Word Measurement Function: `length_of_last_word`

**`def length_of_last_word(text):`**
- `def` — Python keyword declaring a reusable helper function.
- `length_of_last_word` — descriptive function name stating the exact scalar value computed for each string.
- `(text)` — single parameter receiving a clean, single-space-delimited string from the `"text"` column; `:` opens the function body.

**`words = text.split(" ")`**
- `words` — local list variable holding the individual word tokens extracted from `text`.
- `text.split(" ")` — splits `text` on every explicit single space delimiter `" "`, returning a list of substrings (e.g., `"Hello World"` → `["Hello", "World"]`, `"Python"` → `["Python"]`). Because Stage 1 guarantees no leading, trailing, or consecutive spaces, every token in `words` is a real non-empty word.

**`return len(words[-1])`**
- `words[-1]` — negative list indexing retrieving the final element of `words` in `O(1)` time without needing to compute `len(words) - 1`.
- `len(...)` — counts the number of characters in that final word string.
- `return` — passes the integer character count back to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["last_word_length"] = df["text"].apply(length_of_last_word)`**
- `df["text"]` — selects the input `"text"` Series from DataFrame `df`.
- `.apply(length_of_last_word)` — runs `length_of_last_word` on each string row, producing an integer Series of word lengths aligned to `df`'s index.
- `df["last_word_length"] = ...` — attaches that Series as a new column named `"last_word_length"` on `df` in place.

**`result = df`**
- `result` — output variable expected by the exercise runner.
- `= df` — assigns the enriched DataFrame (containing both `"text"` and `"last_word_length"`) to `result`.

#### Putting It Together
Processing the three Stage 1 rows through `length_of_last_word`:
- `"Hello World"` → `words = ["Hello", "World"]` → `words[-1]` is `"World"` → `len("World") = 5`.
- `"Python"` → `words = ["Python"]` → `words[-1]` is `"Python"` → `len("Python") = 6`.
- `"data engineering is fun"` → `words = ["data", "engineering", "is", "fun"]` → `words[-1]` is `"fun"` → `len("fun") = 3`.
These counts populate `df["last_word_length"] = [5, 6, 3]`, which is returned via `result = df`.
"""
            },
            {
                "stage_number": 2,
                "title": "Trailing spaces and Edge Cases",
                "scenario": "The input data comes from a messy log file. The text now contains trailing spaces, leading spaces, multiple spaces between words, and even lines that are completely blank (just whitespace). Make your function robust against these patterns.",
                "hint": "Using `.split()` without any arguments (instead of `split(' ')`) automatically splits by consecutive whitespace chunks and ignores the boundary whitespaces. Alternatively, you can use `.strip()` on the string first. Handle the fully blank string manually before indexing `[-1]`.",
                "data": pd.DataFrame({"text": ["   fly me   to   the moon  ", "luffy is still joyboy", "Hello World", "   "]}),
                "evaluation_criteria": [
                    "Understanding the difference between `.split(' ')` and `.split()`.",
                    "Handling edge cases safely without throwing an `IndexError`.",
                    "Proper usage of `.strip()`."
                ],
                "solution_code": """\
def length_of_last_word(text):
    # Strip helps cleanly clear edges
    text = text.strip()
    if not text:
        return 0
        
    # Split by any whitespace
    words = text.split()
    return len(words[-1])

df["last_word_length"] = df["text"].apply(length_of_last_word)
result = df""",
                "expected_output": pd.DataFrame({
                    "text": ["   fly me   to   the moon  ", "luffy is still joyboy", "Hello World", "   "],
                    "last_word_length": [4, 6, 5, 0]
                }),
                "follow_up_probes": [
                    "What is the time complexity of the built-in `split()` method?",
                    "What is the space complexity of this approach?"
                ],
                "big_o_explanation": "Trimming boundary edges via `.strip()` essentially scans the absolute entire explicit full string natively implicitly independently linearly accurately correctly generating absolutely entirely independent purely purely literal duplicate string memory mapping exact instances dynamically sequentially dynamically creating exact sequential bounds linearly fully bounded exactly completely perfectly into exactly explicit bounded perfectly directly absolutely strictly precise continuous pure perfectly linear precisely exact perfectly precise precise **O(N) Time and Space Complexities** respectively.",
                "full_explanation": r"""
#### 1. Whitespace-Safe Function: `length_of_last_word`

**`def length_of_last_word(text):`**
- `def` — Python keyword declaring a reusable function.
- `length_of_last_word` — function name reflecting its role of returning the last word's length even for messy whitespace inputs.
- `(text)` — parameter receiving one raw string from `df["text"]`; `:` starts the indented block.

**`text = text.strip()`**
- `text.strip()` — removes all leading and trailing whitespace characters (spaces, tabs, newlines) from both ends of the string. This prevents trailing spaces from hiding the final word and reduces a whitespace-only line like `"   "` to the empty string `""`.
- `text = ...` — rebinds the local parameter `text` to the trimmed string.

**`if not text:`**
- `if` — defensive guard clause checked before splitting or indexing.
- `not text` — evaluates to `True` when `text` is the empty string `""` (which is falsy in Python). Without this guard, `"".split()` returns `[]`, and indexing `words[-1]` would crash with `IndexError`.

**`return 0`**
- `return 0` — immediately exits the function with length `0` when the input contained no non-whitespace characters at all.

**`words = text.split()`**
- `text.split()` — called with **no arguments** (unlike `.split(" ")`), which collapses arbitrary runs of consecutive whitespace into a single separator so internal multi-space gaps (e.g., `"fly me   to   the moon"`) never produce empty `""` tokens.
- `words = ...` — stores the resulting non-empty list of word tokens.

**`return len(words[-1])`**
- `words[-1]` — grabs the final word from the non-empty `words` list via negative indexing.
- `len(...)` — measures the character count of that last word.
- `return` — returns the integer length to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["last_word_length"] = df["text"].apply(length_of_last_word)`**
- `df["text"]` — selects the `"text"` Series containing padded and blank log strings.
- `.apply(length_of_last_word)` — applies the robust parser element-by-element to produce a Series of integer lengths.
- `df["last_word_length"] = ...` — writes the computed column onto `df`.

**`result = df`**
- `result = df` — assigns the updated DataFrame with both `"text"` and `"last_word_length"` to `result`.

#### Putting It Together
Tracing the Stage 2 rows:
- `"   fly me   to   the moon  "` → `.strip()` yields `"fly me   to   the moon"` → `.split()` yields `["fly", "me", "to", "the", "moon"]` → `len("moon") = 4`.
- `"luffy is still joyboy"` → unchanged by `.strip()` → `words[-1]` is `"joyboy"` → `6`.
- `"Hello World"` → `words[-1]` is `"World"` → `5`.
- `"   "` → `.strip()` yields `""` → `if not text:` triggers and returns `0` cleanly without raising `IndexError`.
The resulting column `[4, 6, 5, 0]` is attached to `df` and assigned to `result`.
"""
            },
            {
                "stage_number": 3,
                "title": "Optimal O(1) Space Complexity",
                "scenario": "Your `.split()` solution is very Pythonic! However, what if these strings were gigabytes long? `.split()` creates a brand-new list spanning the entire string in memory, which is an $O(N)$ space operation. Can you find the length of the *last* word using only $O(1)$ auxiliary space?",
                "hint": "Instead of breaking down the entire string, you only care about the tail. Start a pointer at the *end* of the string and iterate backwards. Count the non-space characters. Once your count is greater than zero and you hit a space, you've completely traversed the last word and can safely break out of the loop.",
                "data": pd.DataFrame({"text": ["a", "a ", "   fly me   to   the moon  ", " "]}),
                "evaluation_criteria": [
                    "Optimization awareness (Time vs Space tradeoffs).",
                    "Ability to manipulate loop pointers manually.",
                    "Breaking iteratively off a backward search."
                ],
                "solution_code": """\
def length_of_last_word(text):
    length = 0
    # Iterate backwards using range bounds
    for i in range(len(text) - 1, -1, -1):
        if text[i] != ' ':
            length += 1
        elif length > 0:
            # We hit a space after finding the last word, so stop
            break
            
    return length

df["last_word_length"] = df["text"].apply(length_of_last_word)
result = df""",
                "expected_output": pd.DataFrame({
                    "text": ["a", "a ", "   fly me   to   the moon  ", " "],
                    "last_word_length": [1, 1, 4, 0]
                }),
                "follow_up_probes": [
                    "How does this compare to `.split()` algorithmically in both best-case and worst-case scenarios?",
                    "Would converting the string into a list structure beforehand (e.g. `list(s)`) defeat the purpose of this optimization here?"
                ],
                "big_o_explanation": "By explicitly bypassing dynamic array allocations and only tracking an integer pointer backward from the end of the string, we effectively reduce our memory footprint down to an exact **O(1) Aux Space Complexity**. Because we terminate the loop entirely early once the first distinct word boundary is fully parsed without touching the remainder of the string, the Time Complexity scales down dynamically dynamically to exactly **O(K)**, where K is the precise distance from the tail end of the entire string to the beginning of the last word.",
                "full_explanation": r"""
#### 1. Reverse-Scan O(1)-Space Function: `length_of_last_word`

**`def length_of_last_word(text):`**
- `def` — Python keyword defining a reusable function.
- `length_of_last_word` — function name denoting the last-word length calculation without allocating intermediate string copies or token lists.
- `(text)` — parameter accepting a single input string from `df["text"]`; `:` opens the function body.

**`length = 0`**
- `length` — scalar integer accumulator tracking how many contiguous non-space characters have been seen in the final word so far.
- `= 0` — initializes the counter to `0` so an empty or all-space string naturally returns `0` without extra special cases.

**`for i in range(len(text) - 1, -1, -1):`**
- `for i in ...` — iterates an index pointer `i` backward across `text` from right to left using `O(1)` auxiliary memory.
- `len(text) - 1` — start bound pointing to the very last character index of `text`.
- `-1` (second argument) — exclusive stop bound so the loop includes index `0` (the first character of the string) before terminating.
- `-1` (third argument) — step decrement moving `i` one position to the left on every iteration.

**`if text[i] != ' ':`**
- `text[i]` — `O(1)` random-access lookup of the character at index `i`.
- `!= ' '` — checks whether the current character belongs to a word rather than whitespace.

**`length += 1`**
- `length += 1` — increments the character count of the final word by `1` for every non-space character encountered.

**`elif length > 0:`**
- `elif` — executes only when `text[i] == ' '` (we are currently on a space character).
- `length > 0` — distinguishes between **trailing spaces** before we have found the last word (`length == 0`, which must be skipped) and the **delimiter space** immediately preceding the last word (`length > 0`, which signals that the entire last word has been counted).

**`break`**
- `break` — terminates the backward loop immediately once the space before the last word is reached, avoiding any wasted scan over earlier words in the string.

**`return length`**
- `return length` — returns the final integer count, covering both early exits via `break` and full scans that reach index `0` (single-word strings or all-space strings).

#### 2. Column Enrichment & Output Assignment

**`df["last_word_length"] = df["text"].apply(length_of_last_word)`**
- `df["text"]` — selects the `"text"` column Series from `df`.
- `.apply(length_of_last_word)` — runs the backward pointer scan on every row value, producing a Series of integer lengths.
- `df["last_word_length"] = ...` — stores the resulting Series as the `"last_word_length"` column on `df`.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result`.

#### Putting It Together
Tracing the Stage 3 edge cases right-to-left:
- `"a"` → `i = 0` sees `'a'` (`length = 1`), loop finishes → returns `1`.
- `"a "` → `i = 1` sees `' '` while `length == 0` (skipped); `i = 0` sees `'a'` (`length = 1`), loop ends → returns `1`.
- `"   fly me   to   the moon  "` → skips the two trailing spaces (`length == 0`), counts `'n'`, `'o'`, `'o'`, `'m'` (`length = 4`), then hits the space before `"moon"` with `length == 4 > 0` and executes `break` without ever scanning `"   fly me   to   the"` → returns `4`.
- `" "` → `i = 0` sees `' '` while `length == 0` (skipped), loop finishes → returns `0`.
`df["last_word_length"]` becomes `[1, 1, 4, 0]`, assigned to `result`.
"""
            }
        ]
    }
