import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'two-pointers', 'arrays'],
        "title": "Remove Duplicates",
        "subtitle": "Loops, Arrays / Lists, Two Pointers",
        "description": "Given a text column, remove all consecutive duplicate characters from the string. For example, 'aabbcc' becomes 'abc', and 'mississippi' becomes 'misisipi'.",
        "data": pd.DataFrame({
            "text": [
                "aabbcc", 
                "mississippi", 
                "hello world",
                "a"
            ]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Iterate through the string and append characters to a new list only if the character is different from the last character added to that list.",
        "hint_sql": "",
        "solution_python": '''\ndef remove_consecutive_duplicates(text):\n    if not text:\n        return text\n        \n    result = [text[0]]\n    \n    for i in range(1, len(text)):\n        # Only append if it's different from the most recently added char\n        if text[i] != result[-1]:\n            result.append(text[i])\n            \n    return "".join(result)\n\ndf["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)\nresult = df\n''',
        "solution_sql": "",
        "deep_dive": "This is a simple state-tracking algorithm. By using the end of the `result` list `result[-1]` as our state tracker, we avoid needing a separate variable to keep track of the 'previous' character. The time complexity is exactly O(N) because we iterate through the sequence precisely once, and list appends in Python are amortized O(1).",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of the string. We iterate exactly once through the characters. Space Complexity: O(N) to build the `result` list. Checking `result[-1]` acts as an implicit state tracker in O(1) time without requiring a dedicated 'previous char' variable.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Consecutive Characters",
                "scenario": "Given a text string, write a function that removes all consecutive duplicate characters. For example, 'aabbcc' becomes 'abc', and 'hello' becomes 'helo'. The string can contain multiple words.",
                "hint": "You don't need to keep track of characters seen globally — only the most recently added character. Try iterating through the string and appending characters to a result list only if they differ from the last character in the list.",
                "data": pd.DataFrame({
                    "text": ["aabbcc", "mississippi", "hello world", "a"]
                }),
                "evaluation_criteria": [
                    "Simple state tracking using a result list.",
                    "Handling edge cases (empty strings, single characters).",
                    "Efficient string building (using a list + `join()` rather than concatenating strings in a loop)."
                ],
                "solution_code": """\
def remove_consecutive_duplicates(text):
    if not text:
        return text
        
    result = [text[0]]
    
    for i in range(1, len(text)):
        # Only append if it's different from the most recently added char
        if text[i] != result[-1]:
            result.append(text[i])
            
    return "".join(result)

df["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)
result = df
""",
                "expected_output": pd.DataFrame({
                    "text": ["aabbcc", "mississippi", "hello world", "a"],
                    "deduped_text": ["abc", "misisipi", "helo world", "a"]
                }),
                "big_o_explanation": "Time Complexity: O(N) because we perform a single linear scan of the string of length N. Space Complexity: O(N) because in the worst-case (no duplicates), we store all characters in the `result` list. Appending to a list and calling `.join()` is an efficient O(N) operation, whereas using `+=` string concatenation inside a loop would degrade to O(N^2).",
                "full_explanation": r"""#### 1. Deduplication Function: `remove_consecutive_duplicates`

**`def remove_consecutive_duplicates(text):`**
- `def` — Python keyword defining a reusable row-level string deduplication function.
- `remove_consecutive_duplicates` — descriptive function name stating that only adjacent repeated characters are collapsed, leaving non-adjacent repeats intact.
- `(text)` — single string parameter receiving one value from `df["text"]`; `:` starts the indented function block.

**`if not text:`**
- `if not text:` — emptiness guard checking whether `text` is falsy (such as `""`); prevents `text[0]` on the next line from raising an `IndexError`.

**`return text`**
- `return text` — returns the empty string immediately without allocating a list or running the loop.

**`result = [text[0]]`**
- `result` — mutable list accumulator used instead of repeated `+=` string concatenation so building the output stays O(N) rather than O(N^2).
- `[text[0]]` — seeds `result` with the first character of `text`; the first character can never be a duplicate of a preceding character, and seeding ensures `result[-1]` is always valid inside the loop.

**`for i in range(1, len(text)):`**
- `for i in` — linear scan over each remaining character index of `text`.
- `range(1, len(text))` — starts at index `1` (since index `0` is already in `result`) and stops at `len(text) - 1`; for a 1-character string like `"a"`, `range(1, 1)` is empty and the loop body executes zero times.

**`if text[i] != result[-1]:`**
- `if` — conditional filter that admits only non-repeating consecutive characters.
- `text[i]` — the current character being inspected at position `i`.
- `!=` — strict inequality comparison (case-sensitive in Stage 1).
- `result[-1]` — negative index retrieving the most recently kept character in O(1) time, acting as an implicit previous-character tracker without needing an extra variable.

**`result.append(text[i])`**
- `result.append(text[i])` — appends the non-duplicate character `text[i]` to the end of `result` in amortized O(1) time, updating `result[-1]` for the next iteration.

**`return "".join(result)`**
- `"".join(result)` — joins all kept single-character strings in `result` with the empty delimiter `""` into one final Python `str` in a single O(N) allocation.
- `return` — hands the deduplicated string back to `.apply()`.

#### 2. DataFrame Application & Result Assembly

**`df["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)`**
- `df["deduped_text"]` — creates the output column storing each row's deduplicated string.
- `df["text"].apply(remove_consecutive_duplicates)` — invokes `remove_consecutive_duplicates` on every string in `df["text"]` and stores the returned `Series` in `df["deduped_text"]`.

**`result = df`**
- `result = df` — binds `result` to the updated DataFrame expected by the evaluator.

#### Putting It Together
Each string in `df["text"]` runs through `remove_consecutive_duplicates()`. For `"aabbcc"`, `result` starts as `['a']`; index `1` (`'a'`) matches `result[-1]` and is skipped, index `2` (`'b'`) is appended, index `3` (`'b'`) is skipped, index `4` (`'c'`) is appended, and index `5` (`'c'`) is skipped, joining to `"abc"`. For `"mississippi"`, consecutive pairs `'ss'`, `'ss'`, and `'pp'` collapse while non-adjacent `'i'`s and `'s'`s remain, yielding `"misisipi"`. `"hello world"` collapses `'ll'` into `"helo world"`, and `"a"` skips the loop entirely to return `"a"`. These values populate `df["deduped_text"]` and `result` receives `df`.""",
                "follow_up_probes": [
                    "Time/Space Complexity: What is the time and space complexity of your solution?",
                    "String Immutability: Why did you use a list and `join()` instead of just doing `result_str += text[i]`?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Case-Insensitive Deduplication",
                "scenario": "Let's make it case-insensitive. If an uppercase 'E' follows a lowercase 'e', they should be treated as duplicates. However, you should preserve the case of the *first* character you encounter in that sequence. For example, 'HeEllo' should become 'Helo'.",
                "hint": "You can still compare the current character to the last character in your result list, but you'll need to convert both to lowercase before doing the comparison.",
                "data": pd.DataFrame({
                    "text": ["aAabbcc", "HeEllo World", "mississippi"]
                }),
                "evaluation_criteria": [
                    "String manipulation and case transformation methods (`.lower()`).",
                    "Ensuring the original case is appended to the result, not the lowercase version."
                ],
                "solution_code": """\
def remove_consecutive_duplicates(text):
    if not text:
        return text
        
    result = [text[0]]
    
    for i in range(1, len(text)):
        # Compare lowercase versions, but append the original character
        if text[i].lower() != result[-1].lower():
            result.append(text[i])
            
    return "".join(result)

df["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)
result = df
""",
                "expected_output": pd.DataFrame({
                    "text": ["aAabbcc", "HeEllo World", "mississippi"],
                    "deduped_text": ["abc", "Helo World", "misisipi"]
                }),
                "big_o_explanation": "Time Complexity: O(N) since we still only do one logical pass. Calling `.lower()` on each iteration scales linearly but adds a constant overhead. Space Complexity: O(N) for holding the list of deduplicated characters. Passing over the characters while keeping track of the previous state is inherently optimal for sequential deduplication.",
                "full_explanation": r"""#### 1. Case-Insensitive Deduplication Function: `remove_consecutive_duplicates`

**`def remove_consecutive_duplicates(text):`**
- `def` — Python keyword declaring the row-wise deduplication function.
- `remove_consecutive_duplicates` — function identifier applied to every string in `df["text"]`.
- `(text)` — parameter accepting a string that may contain mixed-case consecutive duplicates (such as `"aAabbcc"` or `"HeEllo World"`); `:` opens the function body.

**`if not text:`**
- `if not text:` — early guard checking for an empty string `""` before indexing `text[0]`, preventing an `IndexError`.

**`return text`**
- `return text` — returns the empty input immediately when the guard triggers.

**`result = [text[0]]`**
- `result` — list accumulator storing kept characters in their original case, avoiding quadratic string concatenation inside the loop.
- `[text[0]]` — seeds the accumulator with the exact first character of `text` (preserving its original case) so `result[-1]` is guaranteed to exist on the first loop comparison.

**`for i in range(1, len(text)):`**
- `for i in` — iterates sequentially through every remaining character index of `text`.
- `range(1, len(text))` — starts at index `1` because index `0` is already seeded into `result`, and stops before `len(text)` to stay in bounds.

**`if text[i].lower() != result[-1].lower():`**
- `if` — conditional test deciding whether the current character starts a new character run.
- `text[i].lower()` — produces a temporary lowercase copy of the current character solely for comparison, without mutating the original character.
- `!=` — inequality check that evaluates `True` only when the two characters differ even after case folding.
- `result[-1].lower()` — lowercases the most recently appended character in `result` for fair comparison while leaving the stored element in `result` in its original case.

**`result.append(text[i])`**
- `result.append(text[i])` — appends the original, unmodified `text[i]` (NOT `text[i].lower()`) to `result`, ensuring the first-seen casing of every consecutive run is preserved in the output.

**`return "".join(result)`**
- `"".join(result)` — concatenates the accumulated character list into a single string with no separator in O(N) time.
- `return` — returns the case-preserved deduplicated string to `.apply()`.

#### 2. DataFrame Application & Result Assembly

**`df["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)`**
- `df["deduped_text"]` — target column on `df` receiving the deduplicated text per row.
- `df["text"].apply(remove_consecutive_duplicates)` — executes `remove_consecutive_duplicates` across every entry in `df["text"]` and assigns the resulting `Series` to `df["deduped_text"]`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result` for grading verification.

#### Putting It Together
For `"aAabbcc"`, `result` begins as `['a']`; `'A'.lower() == 'a'.lower()` skips `'A'`, the next `'a'` is also skipped, `'b'` is kept while the second `'b'` is skipped, and `'c'` is kept while the second `'c'` is skipped, joining to `"abc"`. For `"HeEllo World"`, `'H'` seeds `result`, `'e'` is appended, `'E'` is skipped because `'e' == 'e'` (preserving lowercase `'e'`), `'l'` is appended while the second `'l'` is skipped, and `'o World'` passes through intact to yield `"Helo World"`. For `"mississippi"`, all duplicate adjacent letters collapse to `"misisipi"`. These strings populate `df["deduped_text"]` and `result` is set to `df`.""",
                "follow_up_probes": [
                    "Two Pointers: Could this be done in-place if strings were mutable in our language (like C++)? How would the two-pointer approach work?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Selective Deduplication (Letters Only)",
                "scenario": "Now let's add a selective rule: we only want to deduplicate *alphabetic letters*. If there are consecutive spaces, punctuation marks, or numbers, they should be left exactly as they are. Letters should still be deduplicated case-insensitively.",
                "hint": "Before deciding whether to skip a character, first check if both the current character and the previous character are alphabetic (`.isalpha()`). If they aren't both letters, you should always append the current character.",
                "data": pd.DataFrame({
                    "text": ["hello... world!!!", "HeEllo World!!", "aAabbcc..."]
                }),
                "evaluation_criteria": [
                    "Conditional logic combining character property checks (`.isalpha()`) with equality checks.",
                    "Cleanly structuring complex boolean conditions without deep nesting."
                ],
                "solution_code": """\
def remove_consecutive_duplicates(text):
    if not text:
        return text
        
    result = [text[0]]
    
    for i in range(1, len(text)):
        curr = text[i]
        prev = result[-1]
        
        # Only deduplicate if both are letters and match case-insensitively
        if curr.isalpha() and prev.isalpha() and curr.lower() == prev.lower():
            continue
            
        result.append(curr)
            
    return "".join(result)

df["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)
result = df
""",
                "expected_output": pd.DataFrame({
                    "text": ["hello... world!!!", "HeEllo World!!", "aAabbcc..."],
                    "deduped_text": ["helo... world!!!", "Helo World!!", "abc..."]
                }),
                "big_o_explanation": "Time Complexity: O(N) to traverse the string. The `.isalpha()` checks and `.lower()` comparisons execute in O(1) time per character. Space Complexity: O(N). Complex conditional checks inside the loop slow down the constant factor of the algorithm but do not change the linear O(N) scaling. A Regex-based approach like `re.sub(r'([A-Za-z])\\\\1+', ...)` could achieve similar logic potentially faster due to C optimizations.",
                "full_explanation": r"""#### 1. Selective Deduplication Function: `remove_consecutive_duplicates`

**`def remove_consecutive_duplicates(text):`**
- `def` — Python keyword declaring the selective deduplication helper.
- `remove_consecutive_duplicates` — function name matching the pipeline contract applied to `df["text"]`.
- `(text)` — string parameter that may contain repeated letters alongside repeated punctuation, spaces, or digits (such as `"hello... world!!!"`); `:` opens the function body.

**`if not text:`**
- `if not text:` — early emptiness guard preventing `text[0]` from raising `IndexError` on an empty string `""`.

**`return text`**
- `return text` — returns `""` directly when `text` has no characters to process.

**`result = [text[0]]`**
- `result` — list accumulator storing every retained character in original case and order for O(N) final string assembly.
- `[text[0]]` — initializes `result` with the first character of `text`, guaranteeing `result[-1]` is always valid inside the loop.

**`for i in range(1, len(text)):`**
- `for i in range(1, len(text)):` — loops over every subsequent index from `1` through `len(text) - 1`, scanning `text` in a single left-to-right pass.

**`curr = text[i]`**
- `curr = text[i]` — binds the current character at index `i` to a clear local alias so repeated checks (`.isalpha()` and `.lower()`) stay readable without repeating index expressions.

**`prev = result[-1]`**
- `prev = result[-1]` — captures the most recently retained character at the end of `result` in O(1) time for comparison against `curr`.

**`if curr.isalpha() and prev.isalpha() and curr.lower() == prev.lower():`**
- `if` — guard identifying the single case where `curr` must be dropped.
- `curr.isalpha()` — returns `True` only when `curr` is an alphabetic letter; immediately returns `False` for punctuation (`'.'`, `'!'`), spaces, or digits, short-circuiting the `and` chain so non-letters are never deduplicated.
- `and prev.isalpha()` — confirms the previous kept character is also a letter before comparing cases.
- `and curr.lower() == prev.lower()` — performs case-insensitive equality on the two letters so `'E'` after `'e'` (or `'A'` after `'a'`) is treated as a duplicate while preserving the first character's original casing in `result`.

**`continue`**
- `continue` — skips `result.append(curr)` and jumps straight to the next index `i`, effectively dropping the duplicate consecutive letter.

**`result.append(curr)`**
- `result.append(curr)` — executed whenever `curr` is NOT a case-insensitive duplicate of a preceding letter (including all punctuation, spaces, digits, and non-matching letters), appending `curr` verbatim to `result`.

**`return "".join(result)`**
- `"".join(result)` — merges the retained character list into the final deduplicated string in O(N) time.
- `return` — returns the finished string for the current DataFrame row.

#### 2. DataFrame Application & Result Assembly

**`df["deduped_text"] = df["text"].apply(remove_consecutive_duplicates)`**
- `df["deduped_text"]` — adds the output column holding each row's selectively deduplicated string.
- `df["text"].apply(remove_consecutive_duplicates)` — applies `remove_consecutive_duplicates` row-by-row over `df["text"]` and stores the resulting `Series` in `df["deduped_text"]`.

**`result = df`**
- `result = df` — exposes the updated DataFrame to the grading harness.

#### Putting It Together
For `"hello... world!!!"`, `'l'` followed by `'l'` satisfies `curr.isalpha() and prev.isalpha() and curr.lower() == prev.lower()` and triggers `continue`, while every repeated `'.'` and `'!'` fails `curr.isalpha()` and is appended, yielding `"helo... world!!!"`. For `"HeEllo World!!"`, `'E'` after `'e'` and the second `'l'` are skipped while both `'!'` marks remain, producing `"Helo World!!"`. For `"aAabbcc..."`, consecutive letters collapse case-insensitively to `"abc"` and the three dots stay intact as `"abc..."`. These results fill `df["deduped_text"]` and `result` receives `df`.""",
                "follow_up_probes": [
                    "Regular Expressions: If we wanted to solve this whole problem (Stage 3) using standard Regex substitution instead of a loop, what pattern would we use?"
                ]
            }
        ]
    }
