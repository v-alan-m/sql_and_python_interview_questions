import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'hash-maps'],
        "title": "Roman to Int",
        "subtitle": "Loops, Hash Maps / Dictionaries",
        "description": "Convert a Roman numeral string to an integer. Roman numerals are standard (I, V, X, L, C, D, M). Subtraction rules apply (e.g., IX is 9, XL is 40).",
        "data": pd.DataFrame({
            "roman": ["III", "LVIII", "MCMXCIV", "IV"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Create a dictionary mapping each Roman numeral character to its integer value. Iterate through the string from left to right. If the current character is smaller than the *next* character, subtract its value; otherwise, add it.",
        "hint_sql": "Not applicable",
        "solution_python": """
def roman_to_int(s):
    roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    # Store length to avoid calculating inside loop
    n = len(s)
    
    for i in range(n):
        value = roman_map[s[i]]
        # If we are not at the final character and the current value is less 
        # than the next value, it's a subtractive notation (e.g., IV)
        if i < n - 1 and value < roman_map[s[i+1]]:
            total -= value
        else:
            total += value
            
    return total

df["integer_value"] = df["roman"].apply(roman_to_int)
result = df
""",
        "solution_sql": "Not applicable",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of the string. The mapping dictionary ensures lookups take O(1) time. Space Complexity: O(1) because the hash map's size is fixed at 7 characters and the algorithm only needs a few isolated integer variables (`total`, `value`) to run.",
        "deep_dive": "Dictionary lookups in Python are O(1). The algorithm iterates through the string exactly once, giving an O(N) time complexity where N is the length of the string. The space complexity is O(1) because the mapping dictionary is a constant size (7 characters) regardless of the input.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Additive Numerals",
                "scenario": "Let's start with basic Roman numerals where each symbol is simply added to the total. There are no subtractive combinations like 'IV' or 'IX' yet. Convert the column of Roman numeral strings to integers.",
                "hint": "Create a dictionary mapping each character to its integer value. Loop through the string and add each character's value to a running total.",
                "data": pd.DataFrame({
                    "roman": ["III", "VI", "LX", "MD"]
                }),
                "evaluation_criteria": [
                    "Using a dictionary mapping for O(1) character lookups.",
                    "Basic loop structure and accumulation.",
                    "Using pandas `.apply()` for row-wise transformation."
                ],
                "solution_code": """\
def roman_to_int(s):
    roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    for char in s:
        total += roman_map[char]
    return total

df["integer_value"] = df["roman"].apply(roman_to_int)
result = df
""",
                "expected_output": pd.DataFrame({
                    "roman": ["III", "VI", "LX", "MD"],
                    "integer_value": [3, 6, 60, 1500]
                }),
                "big_o_explanation": "Time Complexity: O(N) due to iterating through every character in the Roman string once. Space Complexity: O(1) strictly speaking, as our constant 7-item dictionary acts as the sole memory anchor independent of input volume.",
                "full_explanation": r"""#### 1. Function Definition & Lookup Table Setup

**`def roman_to_int(s):`**
- `def` — Python keyword declaring a reusable function.
- `roman_to_int` — descriptive snake_case function name representing the conversion of a Roman numeral string into its decimal integer value.
- `(s)` — single parameter accepting one Roman numeral string (e.g., `"III"`, `"MD"`); `:` opens the indented function body.

**`roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}`**
- `roman_map` — local dictionary storing the constant mapping from each of the 7 Roman numeral symbols to its integer value.
- `{'I': 1, ..., 'M': 1000}` — dictionary literal keyed by single uppercase characters so every character lookup runs in O(1) average time instead of an `if`/`elif` chain.

**`total = 0`**
- `total` — integer accumulator initialized to `0` so each symbol's numeric value can be added cleanly as we scan the string.

#### 2. Additive Character Accumulation

**`for char in s:`**
- `for` / `in` — iterates directly over every character in `s` from left to right without managing manual indices.
- `char` — loop variable bound to the current single-character Roman symbol on each iteration.

**`total += roman_map[char]`**
- `roman_map[char]` — hash-map index lookup retrieving the integer value corresponding to the current Roman numeral character (e.g., `'X'` -> `10`).
- `+=` — augmented addition assignment adding that symbol's value into the running `total` because Stage 1 guarantees purely additive numerals with no subtractive pairs.

**`return total`**
- `return` — exits `roman_to_int` after all characters have been accumulated and hands the final integer sum back to the caller.

#### 3. DataFrame Application & Result Assembly

**`df["integer_value"] = df["roman"].apply(roman_to_int)`**
- `df["roman"]` — selects the input pandas `Series` containing Roman numeral strings.
- `.apply(roman_to_int)` — invokes `roman_to_int` once per cell in the `"roman"` column and collects the returned integers into a new `Series`.
- `df["integer_value"] = ...` — attaches that new `Series` onto `df` as the `"integer_value"` column.

**`result = df`**
- `result` — assigns the updated DataFrame (now holding both `"roman"` and `"integer_value"`) to the expected output variable.

#### Putting It Together
Each row of `df["roman"]` is passed into `roman_to_int()`. For `"III"`, the loop adds `1 + 1 + 1` to return `3`; for `"VI"`, it adds `5 + 1` to return `6`; for `"LX"`, it adds `50 + 10` to return `60`; and for `"MD"`, it adds `1000 + 500` to return `1500`. `.apply()` assembles `[3, 6, 60, 1500]` into `df["integer_value"]`, and `df` is assigned to `result`.""",
                "follow_up_probes": [
                    "Complexity: What is the Time and Space complexity of your solution?",
                    "Dictionary Creation: Does creating the dictionary inside the function affect performance? Where else could you place it?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Subtractive Rules",
                "scenario": "Great. Now let's introduce the subtractive rules. In standard Roman numerals, a smaller value placed immediately before a larger value means subtraction (e.g., 'IV' is 4, 'IX' is 9). Update your logic to handle this while continuing to support the additive cases.",
                "hint": "You'll need to look ahead to the next character in the string. If the current character's value is less than the next character's value, you subtract it instead of adding it.",
                "data": pd.DataFrame({
                    "roman": ["III", "IV", "IX", "LVIII", "MCMXCIV"]
                }),
                "evaluation_criteria": [
                    "Checking array bounds to avoid `IndexError`.",
                    "Logic for comparing current and next values.",
                    "Combining logic that works for both scenarios concurrently."
                ],
                "solution_code": """\
def roman_to_int(s):
    roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    n = len(s)
    
    for i in range(n):
        value = roman_map[s[i]]
        # Check bounds and subtractive rule
        if i < n - 1 and value < roman_map[s[i+1]]:
            total -= value
        else:
            total += value
            
    return total

df["integer_value"] = df["roman"].apply(roman_to_int)
result = df
""",
                "expected_output": pd.DataFrame({
                    "roman": ["III", "IV", "IX", "LVIII", "MCMXCIV"],
                    "integer_value": [3, 4, 9, 58, 1994]
                }),
                "big_o_explanation": "Time Complexity: O(N) as each character requires 1 mapping lookup and max 1 lookahead comparison check — both strictly O(1) per iteration step. Space Complexity: O(1) matching our previous stage.",
                "full_explanation": r"""#### 1. Function Definition, Lookup Table & Length Setup

**`def roman_to_int(s):`**
- `def` — declares a reusable function converting a standard Roman numeral string (including subtractive pairs) into an integer.
- `roman_to_int(s)` — accepts a single Roman numeral string `s` (e.g., `"IV"`, `"MCMXCIV"`); `:` opens the function body.

**`roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}`**
- `roman_map` — fixed 7-entry dictionary mapping every Roman symbol to its decimal value for O(1) lookups during both current-character reads and lookahead checks.

**`total = 0`**
- `total` — running integer sum initialized to `0`, updated by subtracting or adding each symbol's value.

**`n = len(s)`**
- `len(s)` — computes the string length once before the loop so the loop range and the right-hand boundary check (`i < n - 1`) reuse the cached integer `n`.

#### 2. Index-Based Lookahead & Subtractive Rule

**`for i in range(n):`**
- `range(n)` — yields integer indices `0` through `n - 1` so we can inspect both the current symbol `s[i]` and the next symbol `s[i + 1]`.
- `for i in ...` — binds each index position to `i` from left to right.

**`value = roman_map[s[i]]`**
- `s[i]` — indexes into `s` to fetch the current Roman character at position `i`.
- `roman_map[s[i]]` — looks up its numeric value once and stores it in `value` to avoid repeated dictionary lookups in the `if` condition and body.

**`if i < n - 1 and value < roman_map[s[i+1]]:`**
- `i < n - 1` — bounds guard ensuring `i` is not the final character before accessing `s[i+1]`; Python's short-circuit `and` prevents an `IndexError` at `i == n - 1`.
- `value < roman_map[s[i+1]]` — tests the Roman numeral subtractive rule: whenever a smaller symbol immediately precedes a larger symbol (such as `'I'` before `'V'` or `'C'` before `'M'`), its value must be subtracted rather than added.

**`total -= value`**
- `-=` — subtracts `value` from `total` when the lookahead detects a subtractive pair (e.g., subtracting `1` for `'I'` before adding `5` for `'V'` on the next iteration to yield `4`).

**`else:`**
- `else` — executes for every non-subtractive symbol, including the final character of the string (where `i < n - 1` is `False`).

**`total += value`**
- `+=` — adds `value` to `total` for normal additive symbols and for the larger second half of a subtractive pair.

**`return total`**
- `return` — returns the accumulated integer after the index loop finishes processing every character.

#### 3. DataFrame Application & Result Assembly

**`df["integer_value"] = df["roman"].apply(roman_to_int)`**
- `df["roman"].apply(roman_to_int)` — evaluates `roman_to_int` on each Roman numeral string in the `"roman"` column.
- `df["integer_value"] = ...` — stores the resulting integer `Series` in a new `"integer_value"` column on `df`.

**`result = df`**
- `result` — assigns the enriched DataFrame to the final output variable.

#### Putting It Together
For `"IV"`, `i = 0` sees `'I'` (`1`) < `'V'` (`5`), so `total` becomes `-1`; then `i = 1` is the last index (`1 < 1` is `False`), so `5` is added to yield `4`. For `"MCMXCIV"`, the loop evaluates `+1000 - 100 + 1000 - 10 + 100 - 1 + 5 = 1994`, while `"III"`, `"IX"`, and `"LVIII"` produce `3`, `9`, and `58`, populating `df["integer_value"]` in `result`.""",
                "follow_up_probes": [
                    "Loop Optimization: How does calculating `len(s)` once outside the loop compare to doing it inside the `range()` call?",
                    "Alternative Approaches: Could you do this by replacing substrings first (e.g., `s.replace('IV', 'IIII')`)? What are the tradeoffs?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Validation & Error Handling",
                "scenario": "Finally, our incoming production data might be messy. Some rows might contain invalid characters, numbers, or be entirely empty. Let's make the function robust. If a string contains invalid Roman numeral characters or is empty/null, return `0`.",
                "hint": "Ensure you handle types safely before iteration. You'll need to check if each character exists in your map and fail gracefully rather than throwing a KeyError.",
                "data": pd.DataFrame({
                    "roman": ["MCMXCIV", "IV", "A", "IIB", " ", None, 123]
                }),
                "evaluation_criteria": [
                    "Defensive type casting and null checks.",
                    "Handling unexpected input lengths gracefully.",
                    "Checking keys against a dictionary safely."
                ],
                "solution_code": """\
def roman_to_int(s):
    roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    
    # Cast to string and strip whitespace
    s_str = str(s).strip()
    
    # Explicitly check for empty or "None" values
    if not s_str or s_str == "None":
        return 0
        
    n = len(s_str)
    for i in range(n):
        char = s_str[i]
        
        # Validate character
        if char not in roman_map:
            return 0
            
        value = roman_map[char]
        
        # Safe lookahead with validation
        if i < n - 1 and s_str[i+1] in roman_map and value < roman_map[s_str[i+1]]:
            total -= value
        else:
            total += value
            
    return total

df["integer_value"] = df["roman"].apply(roman_to_int)
result = df
""",
                "expected_output": pd.DataFrame({
                    "roman": ["MCMXCIV", "IV", "A", "IIB", " ", None, 123],
                    "integer_value": [1994, 4, 0, 0, 0, 0, 0]
                }),
                "big_o_explanation": "Time Complexity: O(N). String casting forces a single linear iteration before loop checking even begins, but O(2N) reduces effectively back to O(N). Validation steps against the map hash are O(1). Space Complexity: O(N) since we allocate a new copied string during the `.strip()` & type casting phase inside Python memory.",
                "full_explanation": r"""#### 1. Function Definition, Lookup Table & Input Sanitization

**`def roman_to_int(s):`**
- `def` — declares a defensive Roman-to-integer conversion function capable of handling messy production values.
- `roman_to_int(s)` — accepts an untrusted cell value `s` that may be a valid string, whitespace, `None`, or a non-string type such as an `int`.

**`roman_map = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}`**
- `roman_map` — constant dictionary of the 7 valid Roman numeral symbols, serving both as the O(1) value lookup table and as the membership allowlist for input validation.

**`total = 0`**
- `total` — integer accumulator initialized to `0` to collect the converted total as validated characters are processed.

**`s_str = str(s).strip()`**
- `str(s)` — coerces any input type (`None` -> `"None"`, `123` -> `"123"`) to a string so string methods and indexing will never raise a `TypeError`.
- `.strip()` — removes leading and trailing whitespace so strings like `" "` collapse to `""` and padded numerals are normalized before scanning.
- `s_str` — stores the sanitized string used for all subsequent checks.

**`if not s_str or s_str == "None":`**
- `not s_str` — truthiness guard that catches empty strings (`""`) and whitespace-only strings (`" "` after `.strip()`).
- `or s_str == "None"` — catches Python `None` values that were converted to the literal 4-character string `"None"` by `str(s)`.

**`return 0`**
- `return 0` — exits early with the fallback value `0` whenever the sanitized input is empty or represents a null value.

#### 2. Validated Lookahead Loop

**`n = len(s_str)`**
- `len(s_str)` — stores the sanitized string's length in `n` once so the loop and lookahead bounds check stay concise and O(1) per iteration.

**`for i in range(n):`**
- `range(n)` — generates indices `0` through `n - 1` so each character can be validated and compared against its successor.

**`char = s_str[i]`**
- `s_str[i]` — extracts the current character into `char` for both validation and dictionary lookup.

**`if char not in roman_map:`**
- `not in` — O(1) hash membership check verifying whether `char` is a recognized Roman numeral; blocks invalid letters (`'A'`, `'B'`) and digits (`'1'`, `'2'`, `'3'`) before dictionary indexing can raise a `KeyError`.

**`return 0`**
- `return 0` — fails gracefully by immediately aborting conversion and returning `0` as soon as any invalid character is encountered (e.g., `'B'` in `"IIB"`).

**`value = roman_map[char]`**
- `roman_map[char]` — safely retrieves the numeric value of the already-validated symbol `char` and caches it in `value`.

**`if i < n - 1 and s_str[i+1] in roman_map and value < roman_map[s_str[i+1]]:`**
- `i < n - 1` — ensures `s_str[i+1]` stays within string bounds to avoid `IndexError` on the last character.
- `and s_str[i+1] in roman_map` — guards the lookahead dictionary access so an invalid next character (such as `'B'` when `i = 1` in `"IIB"`) will not trigger a `KeyError` before the next loop iteration rejects it.
- `and value < roman_map[s_str[i+1]]` — applies the subtractive Roman rule when the current symbol's value is strictly smaller than the next valid symbol's value.

**`total -= value`**
- `-=` — subtracts `value` from `total` for the smaller leading symbol of a subtractive pair (e.g., `'I'` before `'V'`).

**`else:`**
- `else` — runs when the current symbol is not smaller than a valid next symbol or sits at the end of the string.

**`total += value`**
- `+=` — adds `value` to `total` for additive symbols and the second symbol of subtractive pairs.

**`return total`**
- `return` — returns the fully validated integer sum once every character passes validation.

#### 3. DataFrame Application & Result Assembly

**`df["integer_value"] = df["roman"].apply(roman_to_int)`**
- `df["roman"].apply(roman_to_int)` — applies the defensive parser to every row in `df["roman"]`, including dirty rows (`"A"`, `"IIB"`, `" "`, `None`, `123`).
- `df["integer_value"] = ...` — writes the resulting integer `Series` into `df["integer_value"]`.

**`result = df`**
- `result` — binds the final DataFrame containing both original values and safe integer outputs to `result`.

#### Putting It Together
`"MCMXCIV"` and `"IV"` pass sanitization and character validation to produce `1994` and `4`. `" "` strips to `""` and `None` becomes `"None"`, both triggering the early `return 0` guard. `"A"` and `123` (coerced to `"123"`) fail `char not in roman_map` on index `0` and return `0`; `"IIB"` adds `1` at `i = 0`, skips the subtractive branch safely at `i = 1` because `'B' not in roman_map`, and returns `0` at `i = 2`, giving `[1994, 4, 0, 0, 0, 0, 0]` in `result`.""",
                "follow_up_probes": [
                    "Validation Design: Do you think silently returning `0` is better than raising an exception here? Why or why not in a data pipeline context?",
                    "Strictness: This code allows invalid combinations like 'IIII' or 'VX'. How much harder would it be to validate strict standard Roman numeral syntax?"
                ]
            }
        ]
    }
