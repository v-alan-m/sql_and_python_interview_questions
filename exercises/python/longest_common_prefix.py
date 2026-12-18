import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "Longest Common Prefix",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Given a dataset where each row contains a list of words, find the longest common prefix string amongst the array of strings. If there is no common prefix, return an empty string.",
        "data": pd.DataFrame({
            "word_list": [
                ["flower", "flow", "flight"],
                ["dog", "racecar", "car"],
                ["interview", "internet", "internal"]
            ]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "You can sort the array of strings and just compare the first and the last string in the sorted array. Alternatively, iterating character by character through the first string and checking other strings works well.",
        "hint_sql": "",
        "solution_python": '''\ndef longest_common_prefix(strs):\n    if not strs:\n        return ""\n        \n    # Sorting alphabetically makes it so we only need to compare\n    # the first and last words to find the max common prefix.\n    strs.sort()\n    first = strs[0]\n    last = strs[-1]\n    \n    prefix = []\n    for i in range(min(len(first), len(last))):\n        if first[i] == last[i]:\n            prefix.append(first[i])\n        else:\n            break\n            \n    return "".join(prefix)\n\ndf["common_prefix"] = df["word_list"].apply(longest_common_prefix)\nresult = df\n''',
        "solution_sql": "",
        "deep_dive": "Lexicographical sorting takes O(N log N) where N is the number of strings. Comparing only the first and last strings takes O(M) time, where M is the minimum length of the two strings. This sorting trick avoids the need for a nested loop structure doing vertical character-by-character scanning across all words, providing an elegant and terse Pythonic solution.",
        "big_o_explanation": "Time Complexity: O(N * M * log N) where N is the number of words and M is the maximum word length, due to sorting the strings lexicographically. The subsequent comparison step takes O(M) time. Space Complexity: O(M) to store the result string/array. Sorting first avoids doing a nested character-by-character scan across all strings, resulting in concise Pythonic code.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Two Words Only",
                "scenario": "The input arrays will always contain exactly two strings. Write a simple character-by-character comparison to find their common prefix.",
                "hint": "Iterate over the indices from 0 to the minimum length of the two words, and check if the characters match. If they don't, you've found the end of the prefix.",
                "data": pd.DataFrame({
                    "word_list": [
                        ["flow", "flower"],
                        ["dog", "racecar"],
                        ["cat", "cat"]
                    ]
                }),
                "evaluation_criteria": [
                    "Basic array indexing and string slicing.",
                    "Correctly identifying the loop bounds (min length).",
                    "Early loop termination upon finding a mismatch."
                ],
                "solution_code": """\
def extract_prefix(strs):
    first, second = strs[0], strs[1]
    prefix = []
    for i in range(min(len(first), len(second))):
        if first[i] == second[i]:
            prefix.append(first[i])
        else:
            break
    return "".join(prefix)

df["common_prefix"] = df["word_list"].apply(extract_prefix)
result = df
""",
                "expected_output": pd.DataFrame({
                    "word_list": [
                        ["flow", "flower"],
                        ["dog", "racecar"],
                        ["cat", "cat"]
                    ],
                    "common_prefix": ["flow", "", "cat"]
                }),
                "big_o_explanation": "Time Complexity: O(min(N, M)) where N and M are the lengths of the two words, because we only iterate up to in the length of the shorter word. Space Complexity: O(min(N, M)) to hold the characters in the `prefix` list before joining them into the final returned string. Using a list then `.join()` is an efficient O(K) space/time operation compared to string concatenation `+=` which rebuilds the string each time in O(K^2).",
                "follow_up_probes": [
                    "Time Complexity: What is the Big-O time complexity of your solution? (O(min(N, M)) where N and M are the lengths of the two words).",
                    "String Concatenation: Why use a list and `\"\".join()` instead of `+=` for building the string in Python?"
                ],
                "full_explanation": r"""
#### 1. Two-Word Prefix Function: `extract_prefix`

**`def extract_prefix(strs):`**
- `def` — Python keyword declaring a reusable function.
- `extract_prefix` — function name expressing that it extracts the shared leading substring from a pair of words.
- `(strs)` — parameter receiving a two-element list of strings from each row of `df["word_list"]`; `:` opens the function body.

**`first, second = strs[0], strs[1]`**
- `first, second` — tuple-unpacking targets binding each word to a clear local variable name.
- `strs[0], strs[1]` — positional index lookups fetching the first and second strings guaranteed by the Stage 1 two-word contract.

**`prefix = []`**
- `prefix` — mutable accumulator list that collects matching prefix characters in `O(1)` amortized time per append. Using a list instead of repeated string concatenation (`+=`) avoids `O(K^2)` string reallocation overhead.

**`for i in range(min(len(first), len(second))):`**
- `len(first)` and `len(second)` — compute the character lengths of both words.
- `min(...)` — clamps the upper loop bound to the shorter string's length so `first[i]` and `second[i]` can never raise an `IndexError`, and because a common prefix cannot be longer than the shorter word.
- `range(...)` — generates consecutive integer indices `0, 1, ..., min_len - 1`.
- `for i in ...:` — steps through matching character positions left-to-right.

**`if first[i] == second[i]:`**
- `first[i]` and `second[i]` — index into both strings at the same offset `i`.
- `==` — checks exact character equality at position `i`.

**`prefix.append(first[i])`**
- `.append(first[i])` — appends the matched character to the end of `prefix`, extending the known common prefix by one character.

**`else:`**
- `else:` — branch triggered on the very first index where `first[i]` and `second[i]` differ.

**`break`**
- `break` — immediately halts the loop upon the first mismatch; any later matching characters after a divergence are not part of a **prefix**.

**`return "".join(prefix)`**
- `"".join(prefix)` — joins every collected single-character string in `prefix` with an empty separator `""` in a single `O(K)` pass (returning `""` if `prefix` is empty).
- `return` — returns the assembled prefix string to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["common_prefix"] = df["word_list"].apply(extract_prefix)`**
- `df["word_list"]` — selects the Series where each cell holds a two-string Python list.
- `.apply(extract_prefix)` — invokes `extract_prefix` on every row list, returning a Series of prefix strings.
- `df["common_prefix"] = ...` — attaches those results to `df` as the `"common_prefix"` column.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result`.

#### Putting It Together
Tracing the Stage 1 rows:
- `["flow", "flower"]` → `min(4, 6) = 4`; indices `0..3` match `'f'`, `'l'`, `'o'`, `'w'` → `"".join(['f', 'l', 'o', 'w'])` = `"flow"`.
- `["dog", "racecar"]` → `min(3, 7) = 3`; at `i = 0`, `'d' != 'r'` triggers `break` immediately → `"".join([])` = `""`.
- `["cat", "cat"]` → `min(3, 3) = 3`; all 3 indices match → `"cat"`.
`df["common_prefix"]` receives `["flow", "", "cat"]`, and `result = df` returns the complete table.
"""
            },
            {
                "stage_number": 2,
                "title": "Multiple Words",
                "scenario": "The arrays can now contain more than two strings, and they might include multi-word phrases. Find the longest common prefix across *all* strings in the array. Note that one of the test cases has multi-word elements.",
                "hint": "You could repeatedly apply your two-word prefix logic across the array. Alternatively, try sorting the array alphabetically first. If the array is sorted lexicographically, which words dictate the maximum possible prefix?",
                "data": pd.DataFrame({
                    "word_list": [
                        ["flower", "flow", "flight"],
                        ["dog", "racecar", "car"],
                        ["interview", "internet", "internal"],
                        ["data science", "data engineer", "data analyst"]
                    ]
                }),
                "evaluation_criteria": [
                    "Iterating across variable-length lists.",
                    "Ability to extend previous logic or invent a new optimal approach (e.g. lexicographical sorting).",
                    "Handling mixed data where some lists have common prefixes and others don't."
                ],
                "solution_code": """\
def longest_common_prefix(strs):
    # Sorting alphabetically makes it so we only need to compare
    # the first and last words to find the max common prefix.
    strs_sorted = sorted(strs)
    first = strs_sorted[0]
    last = strs_sorted[-1]
    
    prefix = []
    for i in range(min(len(first), len(last))):
        if first[i] == last[i]:
            prefix.append(first[i])
        else:
            break
            
    return "".join(prefix)

df["common_prefix"] = df["word_list"].apply(longest_common_prefix)
result = df
""",
                "expected_output": pd.DataFrame({
                    "word_list": [
                        ["flower", "flow", "flight"],
                        ["dog", "racecar", "car"],
                        ["interview", "internet", "internal"],
                        ["data science", "data engineer", "data analyst"]
                    ],
                    "common_prefix": ["fl", "", "inter", "data "]
                }),
                "big_o_explanation": "Time Complexity: O(N * M * log N) where N is the number of words and M is the maximum length of a word. Sorting the array lexicographically dictates the overall time. The comparison of just the first and last words takes O(M). Space Complexity: O(N * M) if `sorted()` creates a new list of all strings, plus O(M) for the prefix list. This approach is highly optimized for readability and leverages Python's fast C-based Timsort.",
                "follow_up_probes": [
                    "Algorithm Analysis: Compare the time complexity of the sorting approach vs the iterative sequential comparison. (Sorting is O(N*M log N) whereas sequential is O(N*M)). Which one is better?",
                    "Optimisation: Can this be done using a Divide and Conquer approach? Or a Trie?"
                ],
                "full_explanation": r"""
#### 1. Multi-Word Prefix Function: `longest_common_prefix`

**`def longest_common_prefix(strs):`**
- `def` — Python keyword declaring a reusable function.
- `longest_common_prefix` — function name indicating prefix extraction across an arbitrary number of strings in a list.
- `(strs)` — parameter receiving a non-empty list of strings from `df["word_list"]`; `:` opens the function body.

**`strs_sorted = sorted(strs)`**
- `sorted(strs)` — returns a **new** lexicographically sorted copy of `strs` without mutating the original list stored inside the DataFrame cell.
- Why sorting works: in lexicographical order, the first string and the last string are the two most maximally divergent entries in the list. Any prefix shared by `strs_sorted[0]` and `strs_sorted[-1]` is mathematically guaranteed to be shared by every string in between.
- `strs_sorted = ...` — stores the sorted list locally.

**`first = strs_sorted[0]`**
- `strs_sorted[0]` — accesses the lexicographically smallest string in the sorted list.
- `first` — binds that boundary string for character comparison.

**`last = strs_sorted[-1]`**
- `strs_sorted[-1]` — negative index selecting the lexicographically largest string in the sorted list.
- `last` — binds the opposite extreme boundary string.

**`prefix = []`**
- `prefix` — empty list accumulator built in `O(1)` per matched character to avoid quadratic `O(K^2)` string concatenation.

**`for i in range(min(len(first), len(last))):`**
- `len(first)` and `len(last)` — measure both extreme strings' lengths.
- `min(...)` — caps iteration at the shorter string so neither `first[i]` nor `last[i]` can go out of bounds.
- `for i in range(...):` — scans character offsets from `0` upward until the shorter length is exhausted.

**`if first[i] == last[i]:`**
- `first[i] == last[i]` — verifies whether the characters at index `i` match between the two most distant strings (and therefore across every string in `strs_sorted`).

**`prefix.append(first[i])`**
- `.append(first[i])` — records the shared character into `prefix` (including spaces when phrases share a trailing space, such as `"data "`).

**`else:`**
- `else:` — executes as soon as `first[i]` and `last[i]` diverge.

**`break`**
- `break` — exits the loop immediately because no character past the first mismatch can belong to the common prefix.

**`return "".join(prefix)`**
- `"".join(prefix)` — concatenates all matched characters into the final prefix string in linear time (producing `""` when `prefix` is empty).
- `return` — returns that string back to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["common_prefix"] = df["word_list"].apply(longest_common_prefix)`**
- `df["word_list"]` — selects the column of variable-length string lists.
- `.apply(longest_common_prefix)` — runs the sort-and-compare algorithm on each row, producing a Series of prefix strings.
- `df["common_prefix"] = ...` — adds the resulting Series to `df` as `"common_prefix"`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
Tracing the four Stage 2 lists:
- `["flower", "flow", "flight"]` → sorted: `["flight", "flow", "flower"]` → compare `"flight"` vs `"flower"`: `'f'`, `'l'` match, `'i' != 'o'` breaks → `"fl"`.
- `["dog", "racecar", "car"]` → sorted: `["car", "dog", "racecar"]` → `'c' != 'r'` breaks at `i = 0` → `""`.
- `["interview", "internet", "internal"]` → sorted: `["internal", "internet", "interview"]` → `"internal"` vs `"interview"` match through `"inter"`, then `'n' != 'v'` breaks → `"inter"`.
- `["data science", "data engineer", "data analyst"]` → sorted: `["data analyst", "data engineer", "data science"]` → `"data analyst"` vs `"data science"` match `'d','a','t','a',' '` (including the space), then `'a' != 's'` breaks → `"data "`.
These values populate `df["common_prefix"] = ["fl", "", "inter", "data "]`, assigned to `result`.
"""
            },
            {
                "stage_number": 3,
                "title": "Edge Cases & Robustness",
                "scenario": "The pipeline can provide messy arrays. The arrays might be completely empty, contain only a single word, or contain empty strings. Make your function robust to handle these edge cases without crashing.",
                "hint": "Add guard clauses before accessing indices. Think about how `min()` behaves with empty sequences, and how sorting handles empty strings.",
                "data": pd.DataFrame({
                    "word_list": [
                        ["flower", "flow", "flight"],
                        [],
                        ["singleword"],
                        ["", "empty"],
                        ["prefix", "prefix", "prefix", ""]
                    ]
                }),
                "evaluation_criteria": [
                    "Safe array access and guard clauses (checking if `strs` is empty).",
                    "Complete awareness of Python language edge cases (e.g. accessing `strs[0]` on `[]`)."
                ],
                "solution_code": """\
def longest_common_prefix_robust(strs):
    if not strs:
        return ""
        
    strs_sorted = sorted(strs)
    first = strs_sorted[0]
    last = strs_sorted[-1]
    
    prefix = []
    for i in range(min(len(first), len(last))):
        if first[i] == last[i]:
            prefix.append(first[i])
        else:
            break
            
    return "".join(prefix)

df["common_prefix"] = df["word_list"].apply(longest_common_prefix_robust)
result = df
""",
                "expected_output": pd.DataFrame({
                    "word_list": [
                        ["flower", "flow", "flight"],
                        [],
                        ["singleword"],
                        ["", "empty"],
                        ["prefix", "prefix", "prefix", ""]
                    ],
                    "common_prefix": ["fl", "", "singleword", "", ""]
                }),
                "big_o_explanation": "Time Complexity: O(N * M * log N) for sorting the array of strings. The guard clauses (`if not strs:`) run in O(1) time. Space Complexity: O(N * M) for the sorted list copy and O(M) for building the prefix. Adding early exits for edge cases guards against unnecessary computations or exceptions, without degrading the asymptotic performance.",
                "follow_up_probes": [
                    "Empty Sequences: In python, how does `if not strs:` behave for empty lists vs arrays with empty strings?",
                    "Empty Strings during Sorting: Lexicographically, where do empty strings sort relative to populated strings? (They sort first)."
                ],
                "full_explanation": r"""
#### 1. Defensive Prefix Function: `longest_common_prefix_robust`

**`def longest_common_prefix_robust(strs):`**
- `def` — Python keyword declaring a reusable function.
- `longest_common_prefix_robust` — function name signaling full edge-case protection for empty lists, single-element lists, and empty-string elements.
- `(strs)` — parameter accepting a list of strings (potentially empty `[]`) from `df["word_list"]`; `:` opens the function body.

**`if not strs:`**
- `if` — guard clause evaluated before any indexing or sorting.
- `not strs` — evaluates to `True` when `strs` is an empty list `[]` (falsy in Python), preventing `strs_sorted[0]` and `strs_sorted[-1]` from crashing with `IndexError`. Note that a list containing an empty string like `[""]` is **truthy** (length 1) and safely proceeds past this guard.

**`return ""`**
- `return ""` — immediately returns the empty string `""` when there are no words to compare.

**`strs_sorted = sorted(strs)`**
- `sorted(strs)` — creates a new lexicographically ordered list without mutating the DataFrame's original list. Any empty string `""` sorts before all non-empty strings, placing it at index `0`.
- `strs_sorted = ...` — stores the sorted copy locally.

**`first = strs_sorted[0]`**
- `strs_sorted[0]` — retrieves the lexicographically smallest string. For a single-word list `["singleword"]`, this is `"singleword"`; if any `""` exists in the list, `first` is guaranteed to be `""`.
- `first` — local reference to the lower boundary string.

**`last = strs_sorted[-1]`**
- `strs_sorted[-1]` — retrieves the lexicographically largest string (for a 1-element list, `last` is the exact same string as `first`, so every character matches itself).
- `last` — local reference to the upper boundary string.

**`prefix = []`**
- `prefix` — empty list accumulator collecting matching prefix characters in `O(1)` amortized time per append.

**`for i in range(min(len(first), len(last))):`**
- `min(len(first), len(last))` — computes the maximum safe prefix length. When `first == ""`, `min(0, len(last))` evaluates to `0`, so `range(0)` performs zero iterations cleanly without crashing.
- `for i in range(...):` — iterates index `i` from `0` up to one less than the shorter boundary string's length.

**`if first[i] == last[i]:`**
- `first[i] == last[i]` — checks whether the character at position `i` matches across the two extreme strings (and thus every string sorted between them).

**`prefix.append(first[i])`**
- `.append(first[i])` — appends the confirmed common character to `prefix`.

**`else:`**
- `else:` — branch executed on the first diverging character index.

**`break`**
- `break` — exits the loop immediately so characters after the first mismatch are never included.

**`return "".join(prefix)`**
- `"".join(prefix)` — builds the final string from the accumulated characters in linear time, naturally returning `""` whenever `prefix` is empty.
- `return` — sends the computed prefix back to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["common_prefix"] = df["word_list"].apply(longest_common_prefix_robust)`**
- `df["word_list"]` — selects the `"word_list"` column containing both normal and edge-case lists.
- `.apply(longest_common_prefix_robust)` — executes the robust function row-by-row, producing a Series of common prefix strings.
- `df["common_prefix"] = ...` — stores the output Series in `df["common_prefix"]`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
Tracing every Stage 3 test row:
- `["flower", "flow", "flight"]` → sorted `["flight", "flow", "flower"]` → `"flight"` vs `"flower"` yields `"fl"`.
- `[]` → `if not strs:` triggers immediately and returns `""` without attempting `strs_sorted[0]`.
- `["singleword"]` → `first = last = "singleword"` → all 10 characters match → `"singleword"`.
- `["", "empty"]` → sorted `["", "empty"]` → `first = ""`, `min(0, 5) = 0` → loop runs 0 times → `""`.
- `["prefix", "prefix", "prefix", ""]` → `""` sorts first (`first = ""`, `last = "prefix"`), `min(0, 6) = 0` → `""`.
`df["common_prefix"]` becomes `["fl", "", "singleword", "", ""]`, returned via `result = df`.
"""
            }
        ]
    }
