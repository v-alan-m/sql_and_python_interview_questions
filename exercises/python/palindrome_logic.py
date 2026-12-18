import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'two-pointers', 'arrays'],
        "title": "Palindrome Logic",
        "subtitle": "Loops, Arrays / Lists, Two Pointers",
        "description": "Given a string, verify if it is a palindrome. Consider only alphanumeric characters and ignore case (e.g., 'A man, a plan, a canal: Panama' is a palindrome).",
        "data": pd.DataFrame({
            "string": [
                "A man, a plan, a canal: Panama", 
                "race a car", 
                " ", 
                "No 'x' in Nixon"
            ]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "First, filter out any non-alphanumeric characters and convert the string to lowercase. You can use `.isalnum()` for filtering. Then check if the cleaned string reads the same forwards and backwards using slicing `[::-1]` or two pointers.",
        "hint_sql": "Not applicable",
        "solution_python": """
def is_palindrome(s):
    # Filter alphanumeric & convert to lowercase
    cleaned = [char.lower() for char in s if char.isalnum()]
    
    # Check if string matches its reverse
    return cleaned == cleaned[::-1]

df["is_palindrome"] = df["string"].apply(is_palindrome)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "Creating the cleaned list of characters takes O(N) time and O(N) space. Reversing the list and comparing it also takes O(N) time and requires another O(N) space. For extreme memory constraints, a two-pointer approach (one pointer at the start, one at the end, iterating inward and skipping non-alphanumeric chars) can achieve O(N) time and O(1) extra space.",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of the string. Creating the cleaned list and reversing it both require a full pass over the characters. Space Complexity: O(N) since we allocate a new list `cleaned` and a sliced reversed list `cleaned[::-1]`. A two-pointer approach could reduce the space complexity to O(1) by skipping non-alphanumeric characters in-place.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Strings",
                "scenario": "Verify if a given string is a palindrome (reads the same forwards and backwards). Assume the input strings only contain lowercase alphabetic characters and no spaces.",
                "hint": "You can easily reverse a string (or a list) in Python using slicing with a step of `-1` (e.g., `s[::-1]`). Compare the original string to the reversed one.",
                "data": pd.DataFrame({
                    "string": [
                        "racecar", 
                        "hello", 
                        "madam", 
                        "python"
                    ]
                }),
                "evaluation_criteria": [
                    "Simple string manipulation and comparison.",
                    "Knowledge of Python's slicing mechanics."
                ],
                "solution_code": """\
def is_palindrome(s):
    return s == s[::-1]

df["is_palindrome"] = df["string"].apply(is_palindrome)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": [
                        "racecar", 
                        "hello", 
                        "madam", 
                        "python"
                    ],
                    "is_palindrome": [True, False, True, False]
                }),
                "big_o_explanation": "Time Complexity: O(N) to traverse the string of length N for reversing and checking equality. Space Complexity: O(N) because the slice `[::-1]` allocates a completely new string in memory. While computationally efficient, this is not optimal for extreme memory constraints compared to an in-place two-pointer approach.",
                "follow_up_probes": [
                    "Time Complexity: What is the time and space complexity of string slicing in Python? (O(N) time and O(N) space to create the new string).",
                    "Alternative Approaches: How would you do this without slicing or creating a new string, using only O(1) extra space? (Using two pointers from opposite ends)."
                ],
                "full_explanation": r"""
#### 1. Palindrome Check Function: `is_palindrome`

**`def is_palindrome(s):`**
- `def` — Python keyword declaring a reusable predicate function.
- `is_palindrome` — boolean-style function name indicating it returns `True` if `s` reads identically forward and backward.
- `(s)` — single parameter receiving a clean lowercase alphabetic string with no spaces from `df["string"]`; `:` starts the function body.

**`return s == s[::-1]`**
- `s[::-1]` — Python extended slice syntax `[start:stop:step]` with omitted `start` and `stop` and a negative step of `-1`, creating a brand-new string containing every character of `s` in exact reverse order.
- `s == ...` — compares the original string against its reversed copy character-by-character, evaluating to `True` only when every mirror pair matches.
- `return` — passes that boolean verdict back to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["is_palindrome"] = df["string"].apply(is_palindrome)`**
- `df["string"]` — selects the `"string"` Series from DataFrame `df`.
- `.apply(is_palindrome)` — invokes `is_palindrome` on every string row, returning a boolean Series aligned to `df`'s index.
- `df["is_palindrome"] = ...` — attaches the boolean results as a new column named `"is_palindrome"` on `df`.

**`result = df`**
- `result = df` — assigns the updated DataFrame containing both `"string"` and `"is_palindrome"` to `result`.

#### Putting It Together
Evaluating the four Stage 1 strings:
- `"racecar"` vs `"racecar"[::-1]` (`"racecar"`) → `True`.
- `"hello"` vs `"hello"[::-1]` (`"olleh"`) → `False`.
- `"madam"` vs `"madam"[::-1]` (`"madam"`) → `True`.
- `"python"` vs `"python"[::-1]` (`"nohtyp"`) → `False`.
`df["is_palindrome"]` is populated with `[True, False, True, False]` and returned via `result = df`.
"""
            },
            {
                "stage_number": 2,
                "title": "Case & Spaces",
                "scenario": "Now the input strings can contain spaces and mixed capitalisation. You need to ignore spaces and make the comparison case-insensitive.",
                "hint": "Use `.lower()` to handle case sensitivity. You can iterate through the characters and assemble a new list or string filtering out explicit space characters `' '`.",
                "data": pd.DataFrame({
                    "string": [
                        "Race car", 
                        "hello", 
                        "Madam", 
                        "python code"
                    ]
                }),
                "evaluation_criteria": [
                    "String methods (`.lower()`).",
                    "Filtering logic using list comprehensions or standard loops.",
                    "Mixing old test case logic (already contiguous lowercase) with new logic."
                ],
                "solution_code": """\
def is_palindrome_spaces(s):
    cleaned = [c.lower() for c in s if c != ' ']
    return cleaned == cleaned[::-1]

df["is_palindrome"] = df["string"].apply(is_palindrome_spaces)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": [
                        "Race car", 
                        "hello", 
                        "Madam", 
                        "python code"
                    ],
                    "is_palindrome": [True, False, True, False]
                }),
                "big_o_explanation": "Time Complexity: O(N) where N is the length of the string. The list comprehension iterates through all N characters, and reversing/comparing the list also takes O(N) time. Space Complexity: O(N) because we build a new list `cleaned` to store the valid lowercase characters, plus another O(N) for the reversed list. Using `.lower()` on each character individually inside the loop is slightly slower than lowering the entire string upfront but still O(N).",
                "follow_up_probes": [
                    "String Construction vs Lists: Why build a list of characters and compare those, rather than using string concatenation (`+=`)? (Strings are immutable so `+=` rebuilds the string every iteration taking O(N^2) time, whereas a list comprehension is O(N))."
                ],
                "full_explanation": r"""
#### 1. Space- & Case-Insensitive Predicate: `is_palindrome_spaces`

**`def is_palindrome_spaces(s):`**
- `def` — Python keyword declaring a reusable predicate function.
- `is_palindrome_spaces` — function name signaling that spaces are ignored and letter case is normalized before checking palindrome symmetry.
- `(s)` — single parameter accepting a string that may contain spaces and uppercase letters; `:` starts the function body.

**`cleaned = [c.lower() for c in s if c != ' ']`**
- `[...]` — list comprehension constructing a filtered list of single-character strings in a single `O(N)` pass (avoiding quadratic `O(N^2)` string `+=` rebuilding).
- `for c in s` — iterates over every character `c` in the input string `s` from left to right.
- `if c != ' '` — filter condition dropping explicit space characters `' '` so word spacing cannot break symmetry (e.g., `"Race car"` aligns `'r'` with `'r'`).
- `c.lower()` — transforms each surviving character to lowercase so uppercase letters match their lowercase counterparts (e.g., `'R'` → `'r'`, `'M'` → `'m'`).
- `cleaned = ...` — binds the normalized character list locally.

**`return cleaned == cleaned[::-1]`**
- `cleaned[::-1]` — slices the `cleaned` list with step `-1`, producing a reversed copy of the character list.
- `cleaned == ...` — checks element-by-element equality between the forward character sequence and its reverse.
- `return` — returns `True` if symmetric and `False` otherwise.

#### 2. Column Enrichment & Output Assignment

**`df["is_palindrome"] = df["string"].apply(is_palindrome_spaces)`**
- `df["string"]` — accesses the `"string"` column Series from `df`.
- `.apply(is_palindrome_spaces)` — executes `is_palindrome_spaces` on every row, yielding a boolean Series.
- `df["is_palindrome"] = ...` — assigns that boolean Series as the new `"is_palindrome"` column on `df`.

**`result = df`**
- `result = df` — sets `result` to the enriched DataFrame.

#### Putting It Together
Tracing the four Stage 2 strings:
- `"Race car"` → drops `' '` and lowercases → `['r', 'a', 'c', 'e', 'c', 'a', 'r']`; equals its reverse → `True`.
- `"hello"` → `['h', 'e', 'l', 'l', 'o'] != ['o', 'l', 'l', 'e', 'h']` → `False`.
- `"Madam"` → lowercases `'M'` → `['m', 'a', 'd', 'a', 'm']`; equals its reverse → `True`.
- `"python code"` → drops `' '` → `['p', 'y', 't', 'h', 'o', 'n', 'c', 'o', 'd', 'e']`; does not match its reverse → `False`.
`df["is_palindrome"]` receives `[True, False, True, False]`, and `result = df` outputs the complete DataFrame.
"""
            },
            {
                "stage_number": 3,
                "title": "Alphanumeric & Punctuation",
                "scenario": "The input can now contain full sentences with punctuation, numbers, and special characters. Verify if it's a palindrome, considering *only* alphanumeric characters and ignoring everything else.",
                "hint": "Python strings have built-in methods to check for character types. Look into `.isalnum()`.",
                "data": pd.DataFrame({
                    "string": [
                        "A man, a plan, a canal: Panama", 
                        "race a car", 
                        "racecar",
                        "Race car",
                        " ", 
                        "No 'x' in Nixon"
                    ]
                }),
                "evaluation_criteria": [
                    "Usage of the `.isalnum()` built-in method (or regex/ascii ranges).",
                    "Final robustness on all edge cases."
                ],
                "solution_code": """\
def is_palindrome_alnum(s):
    # Filter alphanumeric & convert to lowercase
    cleaned = [char.lower() for char in s if char.isalnum()]
    
    # Check if string matches its reverse
    return cleaned == cleaned[::-1]

df["is_palindrome"] = df["string"].apply(is_palindrome_alnum)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": [
                        "A man, a plan, a canal: Panama", 
                        "race a car", 
                        "racecar",
                        "Race car",
                        " ", 
                        "No 'x' in Nixon"
                    ],
                    "is_palindrome": [True, False, True, True, True, True]
                }),
                "big_o_explanation": "Time Complexity: O(N) because we evaluate `.isalnum()` and `.lower()` for each character, followed by a reverse and compare operation. Space Complexity: O(N) due to the list comprehension creating the `cleaned` character list. While optimal time-wise, the extra memory allocation can be avoided entirely in memory-constrained environments by using a two-pointer approach that evaluates `.isalnum()` on the fly from the ends inward.",
                "follow_up_probes": [
                    "Empty Spaces Context: Look at the row containing `\" \"`. The cleaned structure became empty `[]`, yet the output is `True`. Why does an empty string/list equal a reversed empty list?",
                    "Two Pointers Complexity: If you converted this logic to a two-pointer approach, what happens when a pointer lands on punctuation? (You increment/decrement that pointer until it hits an alphanumeric char, keeping memory strictly O(1))."
                ],
                "full_explanation": r"""
#### 1. Alphanumeric Palindrome Predicate: `is_palindrome_alnum`

**`def is_palindrome_alnum(s):`**
- `def` — Python keyword declaring a reusable boolean predicate function.
- `is_palindrome_alnum` — function name specifying that only alphanumeric characters participate in the case-insensitive palindrome check.
- `(s)` — parameter accepting any full sentence string containing spaces, punctuation, quotes, digits, or mixed casing; `:` opens the function body.

**`cleaned = [char.lower() for char in s if char.isalnum()]`**
- `[...]` — list comprehension building a sanitized sequence of characters in a single `O(N)` pass.
- `for char in s` — visits every character `char` in `s` in order.
- `if char.isalnum()` — built-in string method returning `True` only for letters and digits, automatically stripping spaces, commas `,`, colons `:`, apostrophes `'`, and all other punctuation without needing manual character blacklists.
- `char.lower()` — converts each retained alphabetic character to lowercase (leaving digits unchanged) so capitalization differences never cause false negatives.
- `cleaned = ...` — stores the resulting filtered character list locally.

**`return cleaned == cleaned[::-1]`**
- `cleaned[::-1]` — reverses `cleaned` using slice step `-1` to build a mirrored character list.
- `cleaned == ...` — compares the sanitized character list against its reverse element-by-element. When `s` contains no alphanumeric characters (such as `" "`), `cleaned` is `[]` and `[] == []` evaluates to `True`, satisfying the standard empty-palindrome convention.
- `return` — returns the boolean result to `.apply()`.

#### 2. Column Enrichment & Output Assignment

**`df["is_palindrome"] = df["string"].apply(is_palindrome_alnum)`**
- `df["string"]` — selects the `"string"` Series from `df`.
- `.apply(is_palindrome_alnum)` — evaluates `is_palindrome_alnum` over each input string, returning a boolean Series aligned to `df`'s index.
- `df["is_palindrome"] = ...` — writes the boolean Series into the `"is_palindrome"` column on `df`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
Tracing all six Stage 3 inputs:
- `"A man, a plan, a canal: Panama"` → removes spaces, `,`, and `:` and lowercases → `"amanaplanacanalpanama"` (as a character list), matching its reverse → `True`.
- `"race a car"` → becomes `['r', 'a', 'c', 'e', 'a', 'c', 'a', 'r']`; reverse is `['r', 'a', 'c', 'a', 'e', 'c', 'a', 'r']` → `False`.
- `"racecar"` → stays `['r', 'a', 'c', 'e', 'c', 'a', 'r']` → `True`.
- `"Race car"` → becomes `['r', 'a', 'c', 'e', 'c', 'a', 'r']` → `True`.
- `" "` → `.isalnum()` drops the space → `cleaned = []` → `[] == []` → `True`.
- `"No 'x' in Nixon"` → strips spaces and apostrophes and lowercases → `['n', 'o', 'x', 'i', 'n', 'n', 'i', 'x', 'o', 'n']`, matching its reverse → `True`.
`df["is_palindrome"]` becomes `[True, False, True, True, True, True]`, returned via `result = df`.
"""
            }
        ]
    }
