import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings'],
        "title": "String Rotation",
        "subtitle": "Logic / Problem Solving",
        "description": "Assume you have a method `isSubstring` which checks if one word is a substring of another. Given two strings, `s1` and `s2`, write code to check if `s2` is a rotation of `s1` using only one call to `isSubstring` (e.g., 'waterbottle' is a rotation of 'erbottlewat').",
        "data": pd.DataFrame({
            "s1": ["waterbottle", "hello", "apple", "abc"],
            "s2": ["erbottlewat", "llohe", "pleap", "cab"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "If `s2` is a rotation of `s1`, then `s2` will always be a substring of `s1 + s1`. First, check that they are the same length and not empty.",
        "hint_sql": "Not applicable",
        "solution_python": """
def is_rotation(s1, s2):
    # Must be same length and not empty
    if len(s1) == len(s2) and len(s1) > 0:
        # Concatenate s1 with itself
        s1s1 = s1 + s1
        # Check if s2 is a substring of s1s1
        return s2 in s1s1
    return False

df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)
result = df
""",
        "solution_sql": "Not applicable",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of `s1`. Creating `s1+s1` effectively evaluates string components in O(N). Running `in` executes highly efficient internal algorithms bounding average searches in roughly O(N) ranges. Space Complexity: O(N) tracking exactly `2*N` characters spanning one concatenated string token.",
        "deep_dive": "This elegant trick reduces the problem from potentially O(N^2) manual rotation checks to a single substring search on a concatenated string. In Python, the `in` operator uses efficient substring search algorithms (like Boyer-Moore or variations), typically running in O(N+M) time, where N is `len(s1s1)` and M is `len(s2)`. Therefore, the time complexity is O(N). The space Complexity is also O(N) to store the concatenated string.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "The Core Substring Trick",
                "scenario": "You are given two non-empty strings `s1` and `s2` that are guaranteed to be the exact same length. Write a function to check if `s2` is a rotation of `s1`. You may only use an efficient substring check (e.g., `in`), rather than manually rotating the string character by character.",
                "hint": "If `s2` is a rotation of `s1`, imagine writing `s1` twice in a row (i.e., `s1 + s1`). Where would `s2` appear inside it?",
                "data": pd.DataFrame({
                    "s1": ["waterbottle", "hello", "data engineer", "python"],
                    "s2": ["erbottlewat", "llohe", "neerdata engi", "nophty"]
                }),
                "evaluation_criteria": [
                    "Understanding of the optimal math/string property (`s2` in `s1 + s1`).",
                    "Ability to correctly apply a substring check.",
                    "Comfort with multi-word strings and maintaining spaces."
                ],
                "solution_code": """\
def is_rotation(s1, s2):
    # s1 + s1 trick to easily find rotations
    s1s1 = s1 + s1
    return s2 in s1s1

df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s1": ["waterbottle", "hello", "data engineer", "python"],
                    "s2": ["erbottlewat", "llohe", "neerdata engi", "nophty"],
                    "is_rotation": [True, True, True, False]
                }),
                "big_o_explanation": "Time Complexity: O(N) tracking exactly standard string operations across sequence evaluations under python `in` optimizations against generated `s1+s1` frames. Space Complexity: O(N) building dynamic allocations equivalent to concatenating duplicate variables matching bounds.",
                "full_explanation": r"""#### 1. Function Definition & Doubled-String Rotation Trick

**`def is_rotation(s1, s2):`**
- `def` — declares a reusable predicate function testing whether one string is a cyclic shift of another.
- `is_rotation(s1, s2)` — accepts two non-empty, equal-length strings `s1` (reference) and `s2` (candidate rotation); `:` opens the function body.

**`s1s1 = s1 + s1`**
- `s1 + s1` — concatenates `s1` with itself; mathematically, if `s1 = x + y` and a rotation is `s2 = y + x`, then `s1 + s1 = x + y + x + y`, which always contains `y + x` as a contiguous substring.
- `s1s1` — stores the doubled string of length `2 * len(s1)` so every possible cyclic shift of `s1` can be checked with a single substring scan.

**`return s2 in s1s1`**
- `in` — Python's built-in substring membership operator (acting as the single allowed `isSubstring` call), returning `True` if `s2` appears anywhere contiguously inside `s1s1` and `False` otherwise.
- `return` — immediately delivers that boolean result without manually shifting characters in a loop.

#### 2. Row-Wise DataFrame Application & Result Assembly

**`df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)`**
- `df.apply(..., axis=1)` — iterates across `df` row by row (`axis=1`) because `is_rotation` requires two columns (`"s1"` and `"s2"`) simultaneously.
- `lambda row: is_rotation(row["s1"], row["s2"])` — inline anonymous function unpacking each row's `"s1"` and `"s2"` cells into `is_rotation`.
- `df["is_rotation"] = ...` — stores the resulting boolean `Series` in a new `"is_rotation"` column on `df`.

**`result = df`**
- `result` — assigns the enriched DataFrame to the expected output variable.

#### Putting It Together
For `("waterbottle", "erbottlewat")`, `s1s1` becomes `"waterbottlewaterbottle"`, which contains `"erbottlewat"` starting at index `3`, returning `True`. For `("data engineer", "neerdata engi")`, `s1s1` is `"data engineerdata engineer"` and preserves the embedded space, so `s2 in s1s1` returns `True`. `"hello"`/`"llohe"` also returns `True`, whereas `"nophty"` is scrambled rather than rotated and does not appear in `"pythonpython"`, returning `False` for `[True, True, True, False]` in `result`.""",
                "follow_up_probes": [
                    "Time Complexity: What is the time complexity of the `in` operator in Python under the hood?",
                    "Space Complexity: Generating `s1 + s1` takes O(N) space. Is there a way to do this in purely O(1) space if we manually verify characters with modulo arithmetic?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Length Validation",
                "scenario": "Now, the function might receive strings of different lengths. For example, `s2` might just be a shorter substring of `s1 + s1` but not a full rotation. Ensure your logic only returns `True` for actual valid rotations.",
                "hint": "A valid rotation must have the exact same length as the original string.",
                "data": pd.DataFrame({
                    "s1": ["waterbottle", "hello", "data engineer", "python", "waterbottle", "apple"],
                    "s2": ["erbottlewat", "llohe", "neerdata engi", "nophty", "water", "pleapp"]
                }),
                "evaluation_criteria": [
                    "Recognizing false positives caused by the `s1 + s1` trick.",
                    "Adding boundary checks (length condition) seamlessly into existing logic."
                ],
                "solution_code": """\
def is_rotation(s1, s2):
    # A rotation must have the exact same length as the original
    if len(s1) != len(s2):
        return False
        
    s1s1 = s1 + s1
    return s2 in s1s1

df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s1": ["waterbottle", "hello", "data engineer", "python", "waterbottle", "apple"],
                    "s2": ["erbottlewat", "llohe", "neerdata engi", "nophty", "water", "pleapp"],
                    "is_rotation": [True, True, True, False, False, False]
                }),
                "big_o_explanation": "Time Complexity: O(N). Bounding out false constraints through `len()` lookups immediately blocks mismatched tests operating sequentially via independent O(N) `in` search triggers only on proper matching sets. Space Complexity: O(N).",
                "full_explanation": r"""#### 1. Function Definition & Length Equality Guard

**`def is_rotation(s1, s2):`**
- `def` — declares the rotation checker updated to reject length mismatches.
- `is_rotation(s1, s2)` — accepts two strings `s1` and `s2` that may now have different lengths; `:` opens the function body.

**`if len(s1) != len(s2):`**
- `len(s1) != len(s2)` — O(1) guard checking whether the two strings have unequal character counts; without this check, a proper substring like `"water"` would falsely pass `"water" in "waterbottlewaterbottle"`, and a longer string like `"pleapp"` (length 6 vs. `"apple"` length 5) would falsely match inside `"appleapple"`.

**`return False`**
- `return False` — short-circuits immediately in O(1) time without allocating `s1 + s1` whenever a rotation is mathematically impossible due to differing lengths.

#### 2. Doubled-String Substring Check

**`s1s1 = s1 + s1`**
- `s1 + s1` — concatenates `s1` with itself so every rotation `y + x` of `s1 = x + y` exists as a contiguous slice of `s1s1`.
- `s1s1` — binds that doubled string once both inputs are verified to have identical length.

**`return s2 in s1s1`**
- `s2 in s1s1` — checks in a single substring search whether `s2` occurs contiguously inside `s1s1`; paired with `len(s1) == len(s2)`, membership here is both necessary and sufficient for `s2` to be a rotation of `s1`.
- `return` — returns the boolean result to the caller.

#### 3. Row-Wise DataFrame Application & Result Assembly

**`df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)`**
- `df.apply(..., axis=1)` — evaluates each row as a pandas `Series` so both `"s1"` and `"s2"` are passed together.
- `lambda row: is_rotation(row["s1"], row["s2"])` — feeds the two cell values from each row into `is_rotation`.
- `df["is_rotation"] = ...` — attaches the computed boolean `Series` to `df`.

**`result = df`**
- `result` — assigns the updated DataFrame to `result`.

#### Putting It Together
Valid equal-length rotations `("waterbottle", "erbottlewat")`, `("hello", "llohe")`, and `("data engineer", "neerdata engi")` pass the length check and match inside `s1s1` (`True`), while equal-length non-rotation `("python", "nophty")` fails `s2 in s1s1` (`False`). Both length-mismatch traps — `("waterbottle", "water")` (`11 != 5`) and `("apple", "pleapp")` (`5 != 6`) — return `False` immediately at `if len(s1) != len(s2):`, producing `[True, True, True, False, False, False]` in `result`.""",
                "follow_up_probes": [
                    "Order of Evaluation: Does it matter if you check the length before or after the concatenation and substring check?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Empty Strings & Edge Cases",
                "scenario": "Handling absolute edge cases perfectly is critical for production code. Update your function to handle empty strings gracefully. For the context of this exercise, an empty string should not be considered a valid rotation (`is_rotation` should return `False` if both strings are empty).",
                "hint": "Ensure both strings have a length strictly greater than 0 before checking rotations.",
                "data": pd.DataFrame({
                    "s1": ["waterbottle", "hello", "data engineer", "python", "waterbottle", "apple", "", "a", " ", ""],
                    "s2": ["erbottlewat", "llohe", "neerdata engi", "nophty", "water", "pleapp", "", "a", " ", "a"]
                }),
                "evaluation_criteria": [
                    "Handling edge cases flawlessly (empty strings, single characters, purely empty space strings).",
                    "Preventing illogical positive returns for zero-length strings."
                ],
                "solution_code": """\
def is_rotation(s1, s2):
    # Must be same length and strictly greater than 0
    if len(s1) == len(s2) and len(s1) > 0:
        s1s1 = s1 + s1
        return s2 in s1s1
    return False

df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s1": ["waterbottle", "hello", "data engineer", "python", "waterbottle", "apple", "", "a", " ", ""],
                    "s2": ["erbottlewat", "llohe", "neerdata engi", "nophty", "water", "pleapp", "", "a", " ", "a"],
                    "is_rotation": [True, True, True, False, False, False, False, True, True, False]
                }),
                "big_o_explanation": "Time Complexity: O(N). Defensive guard blocks validating exact sizes and bounding lengths process strictly in O(1) intervals before initiating standard linear `in` logic comparisons. Space Complexity: O(N). Edge-guard returns execute under strictly O(1) parameters keeping total frames tightly optimized.",
                "full_explanation": r"""#### 1. Function Definition & Combined Preconditions

**`def is_rotation(s1, s2):`**
- `def` — declares the complete, edge-case-hardened rotation predicate.
- `is_rotation(s1, s2)` — accepts any two strings `s1` and `s2`, including empty strings, single-character strings, and whitespace strings.

**`if len(s1) == len(s2) and len(s1) > 0:`**
- `len(s1) == len(s2)` — enforces that both strings have the exact same character count, blocking false positives like `"water"` inside `"waterbottlewaterbottle"` or `"pleapp"` inside `"appleapple"`.
- `and len(s1) > 0` — requires at least one character so two empty strings `("", "")` are explicitly rejected; without this check, `"" in "" + ""` would evaluate to `True`. Because `len(s1) == len(s2)` already passed, `len(s1) > 0` also guarantees `len(s2) > 0`.

#### 2. Doubled-String Check & Fallback Return

**`s1s1 = s1 + s1`**
- `s1 + s1` — duplicates `s1` end-to-end so all `len(s1)` possible cyclic rotations appear as contiguous substrings of `s1s1`.
- `s1s1` — stores the doubled search space only when the length and non-empty preconditions hold.

**`return s2 in s1s1`**
- `s2 in s1s1` — performs the single substring search verifying whether `s2` is a valid cyclic shift of `s1`.
- `return` — exits with `True` or `False` for valid non-empty, equal-length inputs.

**`return False`**
- `return False` — fallback path reached whenever `len(s1) != len(s2)` or `len(s1) == 0`, returning `False` cleanly in O(1) time.

#### 3. Row-Wise DataFrame Application & Result Assembly

**`df["is_rotation"] = df.apply(lambda row: is_rotation(row["s1"], row["s2"]), axis=1)`**
- `df.apply(..., axis=1)` — iterates row-wise across `df` so each row's `"s1"` and `"s2"` columns are evaluated as a pair.
- `lambda row: is_rotation(row["s1"], row["s2"])` — passes both column values into `is_rotation`.
- `df["is_rotation"] = ...` — writes the boolean results into `df["is_rotation"]`.

**`result = df`**
- `result` — assigns the final DataFrame to `result`.

#### Putting It Together
Rows `("waterbottle", "erbottlewat")`, `("hello", "llohe")`, `("data engineer", "neerdata engi")`, `("a", "a")`, and `(" ", " ")` all satisfy `len(s1) == len(s2) and len(s1) > 0` and match inside `s1s1` (`True`). `("python", "nophty")` fails `s2 in s1s1` (`False`), while length mismatches `("waterbottle", "water")`, `("apple", "pleapp")`, `("", "a")` and the empty pair `("", "")` skip the `if` block and hit `return False`, producing `[True, True, True, False, False, False, False, True, True, False]` in `result`.""",
                "follow_up_probes": [
                    "Validation Constraints: Why might an interviewer define an empty string not being a rotation of an empty string?",
                    "Reviewing Code: Is this solution complete? Is there any input you could pass that would cause a runtime error?"
                ]
            }
        ]
    }
