import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "Caesar Cipher",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement a Caesar cipher that shifts every alphabet character in a string by a given integer offset. The shift should wrap around the alphabet (e.g., shifting 'z' by 1 gives 'a'). Preserve the case of the characters and leave non-alphabet characters unchanged.",
        "data": pd.DataFrame({
            "string": ["Hello, World!", "abc", "XYZ", "Python 3!"],
            "shift_amount": [3, 1, 5, -2]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Iterate through the string. Use the `ord()` function to get the numeric ASCII value of a character and `chr()` to convert back. Use modulo `% 26` to handle wrapping around the alphabet.",
        "hint_sql": "Not applicable",
        "solution_python": """\
def caesar_cipher(text, shift):
    result = []
    
    for char in text:
        if char.isalpha():
            # Determine base ASCII value based on case
            base = ord('a') if char.islower() else ord('A')
            
            # Apply shift, wrap with modulo, and convert back
            shifted_ord = (ord(char) - base + shift) % 26 + base
            result.append(chr(shifted_ord))
        else:
            # Leave non-alphabetic chars as is
            result.append(char)
            
    return "".join(result)

df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "This string mutation algorithm requires looking at every character in the string once, resulting in an O(N) time complexity where N is the length of the string. Space complexity is O(N) due to the use of a list to build up the mutated string before joining it, which avoids the O(N^2) trap of immutable string concatenations inside a loop.",
        "big_o_explanation": "Operating linearly on a string means examining each character exactly once. This yields an O(N) Time Complexity. The Space Complexity is also O(N) because a new list of characters is stored in memory to build the final string result.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Lowercase Shift (No Wrapping)",
                "scenario": "Let's implement a simplified Caesar cipher. Write a function that takes a lowercase string and shifts each character forward in the alphabet by a given integer offset. For this first step, assume the string only contains lowercase English letters, and the shift will never push a character past 'z'.",
                "hint": "You can iterate through the characters of the string. The built-in functions `ord()` will get the numeric ASCII value of a character, and `chr()` will convert an integer value back to a character.",
                "data": pd.DataFrame({
                    "string": ["abc", "hello"],
                    "shift_amount": [1, 3]
                }),
                "evaluation_criteria": [
                    "Basic string iteration.",
                    "Understanding and manipulating ASCII values using `ord()` and `chr()`.",
                    "Building a new string efficiently."
                ],
                "solution_code": """\
def caesar_cipher(text, shift):
    result = []
    for char in text:
        shifted_ord = ord(char) + shift
        result.append(chr(shifted_ord))
    return "".join(result)

df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "hello"],
                    "shift_amount": [1, 3],
                    "ciphered": ["bcd", "khoor"]
                }),
                "follow_up_probes": [
                    "Why did you use a list `[]` and `\"\".join()` rather than concatenating strings with `+=`? (Strings are immutable, concatenation in a loop is O(N^2) in worst case, while lists are O(N))."
                ],
                "big_o_explanation": "Iterating over each character takes **O(N) Time**, where N is the length of the string. Storing the characters in an auxiliary array (a list in Python) requires **O(N) Space**. Note: Building a list and using `.join()` is much faster than string concatenation `+=` which creates a new string in memory copying all characters each time, leading to O(N^2) time complexity.",
                "full_explanation": r"""#### 1. Cipher Function: `caesar_cipher`

**`def caesar_cipher(text, shift):`**
- `def` — declares a reusable Python function.
- `caesar_cipher` — descriptive function name encapsulating the character-shifting algorithm.
- `(text, shift)` — parameters accepting the lowercase input string `text` and the integer offset `shift`; `:` opens the indented function body.

**`result = []`**
- `result` — local list accumulator scoped inside `caesar_cipher` (separate from the outer `result = df` variable).
- `= []` — initializes an empty Python list so shifted characters can be appended in amortized `O(1)` time instead of repeatedly copying immutable strings with `+=`.

**`for char in text:`**
- `for ... in` — iterates sequentially through every single-character string in `text` from left to right.
- `char` — loop variable bound to the current lowercase letter on each iteration; `:` opens the loop body.

**`shifted_ord = ord(char) + shift`**
- `ord(char)` — built-in function converting `char` to its integer Unicode/ASCII code point (for example, `ord('a')` is `97`, `ord('h')` is `104`).
- `+ shift` — advances the numeric code point forward by `shift` positions (safe without modulo here because Stage 1 guarantees no letter shifts past `'z'`).
- `shifted_ord =` — stores the resulting shifted integer code point.

**`result.append(chr(shifted_ord))`**
- `chr(shifted_ord)` — built-in inverse of `ord()`, converting the shifted integer back into a 1-character string.
- `result.append(...)` — appends the shifted character to the end of the `result` list in amortized `O(1)` time.

**`return "".join(result)`**
- `""` — empty string separator indicating characters should be concatenated with nothing between them.
- `.join(result)` — joins all accumulated characters into one final string in a single `O(N)` memory allocation.
- `return` — returns the ciphered string to the caller.

#### 2. DataFrame Application & Result Assembly

**`df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)`**
- `df["ciphered"] =` — assigns the resulting Series of encrypted strings to a new `"ciphered"` column on `df`.
- `df.apply(..., axis=1)` — invokes the lambda once per DataFrame row (`axis=1` selects row-wise evaluation).
- `lambda row:` — inline function accepting the current row as a Pandas `Series`.
- `caesar_cipher(row["string"], row["shift_amount"])` — extracts both column values from `row` and passes them into `caesar_cipher()`.

**`result = df`**
- `result = df` — assigns the updated DataFrame (now including `"ciphered"`) to the outer `result` variable expected by the grading harness.

#### Putting It Together
For row 0 `("abc", 1)`, `ord()` maps `'a'`, `'b'`, `'c'` to `97`, `98`, `99`; adding `1` yields `98`, `99`, `100`, which `chr()` converts to `['b', 'c', 'd']`, joining into `"bcd"`. For row 1 `("hello", 3)`, each character shifts forward by `3` (`'h'(104)->'k'(107)`, `'e'->'h'`, `'l'->'o'`, `'l'->'o'`, `'o'->'r'`), producing `"khoor"`. Both outputs populate `df["ciphered"]` as `["bcd", "khoor"]` in `result`."""
            },
            {
                "stage_number": 2,
                "title": "Alphabet Wrapping",
                "scenario": "Excellent. Now, suppose the shift _can_ push a character past 'z'. For instance, shifting 'z' by 1 should result in 'a', wrapping around the alphabet. Update your function to handle wrapping while still assuming everything is lowercase.",
                "hint": "To wrap properly, you need to normalise the ASCII value so 'a' is 0, 'b' is 1... up to 25. Then you can use the modulo operator `% 26` to wrap around, before converting back to the actual ASCII range.",
                "data": pd.DataFrame({
                    "string": ["abc", "xyz", "zebra", "python"],
                    "shift_amount": [1, 1, 2, 5]
                }),
                "evaluation_criteria": [
                    "Using modulo arithmetic for cyclic shifts.",
                    "Mathematical normalisation (subtracting the base ASCII value before modulo, then adding it back).",
                    "Still handles non-wrapping shifts correctly."
                ],
                "solution_code": """\
def caesar_cipher(text, shift):
    result = []
    for char in text:
        shifted_ord = (ord(char) - ord('a') + shift) % 26 + ord('a')
        result.append(chr(shifted_ord))
    return "".join(result)

df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "xyz", "zebra", "python"],
                    "shift_amount": [1, 1, 2, 5],
                    "ciphered": ["bcd", "yza", "bgdtc", "udymts"]
                }),
                "follow_up_probes": [
                    "Will the modulo `% 26` still work effectively if `shift` is a massive number like 1000? (Yes, modulo handles extremely large rotations seamlessly)."
                ],
                "big_o_explanation": "Mathematically wrapping with the modulo `% 26` uses constant time operations `O(1)` per character inside the loop. Therefore, the overall **Time and Space complexities remain exactly O(N) and O(N)**.",
                "full_explanation": r"""#### 1. Cipher Function with Alphabet Wrapping: `caesar_cipher`

**`def caesar_cipher(text, shift):`**
- `def` — declares a reusable Python function.
- `caesar_cipher` — descriptive name for the cyclic lowercase shift transformation.
- `(text, shift)` — parameters accepting the lowercase input string `text` and integer `shift`; `:` starts the function body.

**`result = []`**
- `result = []` — initializes a local empty list to collect each transformed character efficiently in amortized `O(1)` per append, avoiding `O(N^2)` string concatenation.

**`for char in text:`**
- `for char in text:` — walks through `text` one character at a time in original order, binding each character to `char`.

**`shifted_ord = (ord(char) - ord('a') + shift) % 26 + ord('a')`**
- `ord(char) - ord('a')` — normalizes a lowercase ASCII letter (`97`–`122`) into a zero-based alphabet index (`0` for `'a'` through `25` for `'z'`).
- `+ shift` — offsets that 0–25 index forward by `shift` positions.
- `(...)` — parentheses ensure the subtraction and shift addition evaluate before `%`, since `%` has higher operator precedence than `+` and `-`.
- `% 26` — wraps any index `>= 26` cyclically back into `0`–`25` so shifting past `'z'` loops cleanly around to `'a'`.
- `+ ord('a')` — translates the wrapped 0–25 index back into the lowercase ASCII range (`97`–`122`).
- `shifted_ord =` — stores the final wrapped ASCII code point.

**`result.append(chr(shifted_ord))`**
- `chr(shifted_ord)` — converts the wrapped ASCII integer back to its lowercase character.
- `result.append(...)` — appends the character to `result`.

**`return "".join(result)`**
- `"".join(result)` — merges the list of shifted characters into a single output string in `O(N)` time with an empty separator.
- `return` — returns the completed ciphered string.

#### 2. DataFrame Application & Result Assembly

**`df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)`**
- `df["ciphered"] =` — stores the row-wise encrypted strings in a new `"ciphered"` column on `df`.
- `df.apply(..., axis=1)` — applies the inline row callback across every row (`axis=1`).
- `lambda row:` — anonymous helper receiving each row `Series`.
- `caesar_cipher(row["string"], row["shift_amount"])` — passes the row's `"string"` and `"shift_amount"` into `caesar_cipher()`.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result` for output validation.

#### Putting It Together
For `("xyz", 1)`, `'x'` (`23`) becomes `'y'` (`24`), `'y'` (`24`) becomes `'z'` (`25`), and `'z'` (`25`) computes `(25 + 1) % 26 + 97 = 97`, wrapping cleanly to `'a'` to produce `"yza"`. Similarly, `("abc", 1)` yields `"bcd"`, `("zebra", 2)` wraps `'z'` (`25 + 2 = 27 % 26 = 1 -> 'b'`) to produce `"bgdtc"`, and `("python", 5)` wraps `'y'` (`24 + 5 = 29 % 26 = 3 -> 'd'`) to produce `"udymts"`. All four encrypted strings populate `df["ciphered"]` in `result`."""
            },
            {
                "stage_number": 3,
                "title": "Mixed Case Support",
                "scenario": "That handles the full lowercase alphabet. In reality, text has proper nouns and capitals. Upgrade your function so it correctly preserves casing: uppercase letters remain uppercase, and lowercase remain lowercase.",
                "hint": "You'll need an `if` condition to determine the base offset (`ord('a')` vs `ord('A')`) depending on whether the current character is uppercase or lowercase.",
                "data": pd.DataFrame({
                    "string": ["abc", "xyz", "Xyz", "ZeBra", "Python"],
                    "shift_amount": [1, 1, 1, 2, 5]
                }),
                "evaluation_criteria": [
                    "Conditional logic based on character properties (`.islower()` or `.isupper()`).",
                    "Generalising the modulo algorithm to dynamic bases.",
                    "Still handles plain lowercase and wrapping correctly."
                ],
                "solution_code": """\
def caesar_cipher(text, shift):
    result = []
    for char in text:
        base = ord('a') if char.islower() else ord('A')
        shifted_ord = (ord(char) - base + shift) % 26 + base
        result.append(chr(shifted_ord))
    return "".join(result)

df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "xyz", "Xyz", "ZeBra", "Python"],
                    "shift_amount": [1, 1, 1, 2, 5],
                    "ciphered": ["bcd", "yza", "Yza", "BgDtc", "Udymts"]
                }),
                "follow_up_probes": [
                    "If this function processes millions of characters and the casing is completely randomized, what impact might `if char.islower()` have on performance at a low level?"
                ],
                "big_o_explanation": "Checking casing and performing conditional variable assignments (`base = ord(...)`) are `O(1)` operations per character. Thus, the loop continues to run in **O(N) Time**. Space is still **O(N)** to store the conditionally shifted output.",
                "full_explanation": r"""#### 1. Case-Preserving Cipher Function: `caesar_cipher`

**`def caesar_cipher(text, shift):`**
- `def` — declares a reusable Python function.
- `caesar_cipher` — function name for the mixed-case cyclic shift algorithm.
- `(text, shift)` — parameters accepting a mixed-case alphabetic string `text` and integer offset `shift`; `:` starts the function body.

**`result = []`**
- `result = []` — creates a local empty list accumulator so characters are appended in `O(1)` amortized time before a single final join.

**`for char in text:`**
- `for char in text:` — iterates over every character in `text` from index `0` to `len(text) - 1`.

**`base = ord('a') if char.islower() else ord('A')`**
- `char.islower()` — returns `True` when `char` is a lowercase letter (`'a'`–`'z'`), and `False` for uppercase letters (`'A'`–`'Z'`).
- `ord('a') if ... else ord('A')` — Python ternary conditional expression selecting the ASCII floor `97` (`'a'`) for lowercase letters or `65` (`'A'`) for uppercase letters, preventing shifted uppercase letters from overflowing into the punctuation range (`91`–`96`) or switching case.
- `base =` — binds the chosen ASCII origin for this character.

**`shifted_ord = (ord(char) - base + shift) % 26 + base`**
- `ord(char) - base` — maps `char` into its case-independent `0`–`25` alphabet offset.
- `+ shift` — shifts the 0–25 offset forward by `shift`.
- `% 26` — wraps values `>= 26` back into `0`–`25` so both `'z'` and `'Z'` wrap within their own 26-letter alphabet.
- `+ base` — restores the wrapped index into the original case's ASCII block (`97`–`122` for lowercase, `65`–`90` for uppercase).
- `shifted_ord =` — stores the final shifted code point.

**`result.append(chr(shifted_ord))`**
- `chr(shifted_ord)` — converts the numeric code point back into a 1-character string in its preserved case.
- `result.append(...)` — appends that character to `result`.

**`return "".join(result)`**
- `"".join(result)` — concatenates all characters in `result` into a single string with zero separator characters.
- `return` — outputs the encrypted mixed-case string.

#### 2. DataFrame Application & Result Assembly

**`df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)`**
- `df["ciphered"] =` — writes the encrypted strings into the `"ciphered"` column of `df`.
- `df.apply(..., axis=1)` — evaluates the lambda once per row (`axis=1` iterates row-wise).
- `lambda row:` — inline adapter receiving the current row `Series`.
- `caesar_cipher(row["string"], row["shift_amount"])` — supplies each row's string and shift value to `caesar_cipher()`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
For `("ZeBra", 2)`, `'Z'` has `char.islower() == False`, so `base = 65` (`'A'`) and `(90 - 65 + 2) % 26 + 65 = 66` (`'B'`); `'e'` uses `base = 97` to become `'g'`; `'B'` uses `base = 65` to become `'D'`; `'r'` becomes `'t'`; and `'a'` becomes `'c'`, forming `"BgDtc"`. Across all rows, `("abc", 1)` -> `"bcd"`, `("xyz", 1)` -> `"yza"`, `("Xyz", 1)` -> `"Yza"`, `("ZeBra", 2)` -> `"BgDtc"`, and `("Python", 5)` -> `"Udymts"` fill `df["ciphered"]` in `result`."""
            },
            {
                "stage_number": 4,
                "title": "Non-Alphabetic Characters & Negative Shifts",
                "scenario": "For the final version, strings will also contain spaces, punctuation, and numbers. Your function should leave any non-alphabet character untouched. Additionally, what happens if the shift is negative (e.g., decrypting)? Make sure your algorithm is robust for negative shifts too.",
                "hint": "Use `.isalpha()` to check whether to shift a character or append it as-is. In Python, the `%` operator elegantly correctly handles negative numbers (e.g., `-1 % 26` is `25`), so your math shouldn't need changing!",
                "data": pd.DataFrame({
                    "string": ["abc", "Xyz", "Hello, World!", "Python 3.9", "Yza"],
                    "shift_amount": [1, 1, 3, 5, -1]
                }),
                "evaluation_criteria": [
                    "Handling edge cases safely (`.isalpha()`).",
                    "Recognition of negative modulo behaviour in Python.",
                    "Still handles plain lowercase, mixed case, and wrapping correctly."
                ],
                "solution_code": """\
def caesar_cipher(text, shift):
    result = []
    for char in text:
        if char.isalpha():
            base = ord('a') if char.islower() else ord('A')
            shifted_ord = (ord(char) - base + shift) % 26 + base
            result.append(chr(shifted_ord))
        else:
            result.append(char)
    return "".join(result)

df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "Xyz", "Hello, World!", "Python 3.9", "Yza"],
                    "shift_amount": [1, 1, 3, 5, -1],
                    "ciphered": ["bcd", "Yza", "Khoor, Zruog!", "Udymts 3.9", "Xyz"]
                }),
                "follow_up_probes": [
                    "In Python, `-2 % 26 = 24`. In languages like C++ or Java, it might evaluate to `-2` unless handled. How would you handle negative wrap-around if your language didn't smoothly perform modulo on negatives? (Add 26 before the modulo)."
                ],
                "big_o_explanation": "Checking `.isalpha()` is an `O(1)` operation and Python's modulo arithmetic elegantly handles negative values natively in constant time. The final, robust algorithm continues to run in **O(N) Time** and **O(N) Space**, seamlessly managing every edge case in a single pass.",
                "full_explanation": r"""#### 1. Full Caesar Cipher Function: `caesar_cipher`

**`def caesar_cipher(text, shift):`**
- `def` — declares a reusable Python function.
- `caesar_cipher` — function name for the complete cipher supporting mixed case, punctuation/digits, and negative shifts.
- `(text, shift)` — parameters accepting an arbitrary string `text` and positive, zero, or negative integer `shift`; `:` opens the indented body.

**`result = []`**
- `result = []` — initializes an empty local list to accumulate output characters in amortized `O(1)` time per append.

**`for char in text:`**
- `for char in text:` — inspects every character of `text` sequentially from start to finish.

**`if char.isalpha():`**
- `if` — branches execution based on whether the character is an alphabetic letter.
- `char.isalpha()` — returns `True` only for alphabetic characters and `False` for spaces, commas, periods, digits, and exclamation marks, preventing ASCII math from corrupting non-letter symbols.

**`base = ord('a') if char.islower() else ord('A')`**
- `char.islower()` — detects whether the alphabetic character is lowercase (`'a'`–`'z'`) or uppercase (`'A'`–`'Z'`).
- `ord('a') if ... else ord('A')` — picks ASCII `97` for lowercase or `65` for uppercase so shifting preserves each letter's original case.
- `base =` — stores that case-specific ASCII floor.

**`shifted_ord = (ord(char) - base + shift) % 26 + base`**
- `ord(char) - base` — converts `char` to its `0`–`25` alphabet position.
- `+ shift` — applies either a positive forward shift or a negative backward (decryption) shift.
- `% 26` — Python's Euclidean modulo always returns a non-negative remainder in `0`–`25` even when `ord(char) - base + shift` is negative (for instance, `-1 % 26 == 25`, wrapping `'a'` backward to `'z'`).
- `+ base` — restores the wrapped index into the ASCII range of the original case.
- `shifted_ord =` — stores the resulting code point.

**`result.append(chr(shifted_ord))`**
- `chr(shifted_ord)` — converts the shifted ASCII integer back into a single letter.
- `result.append(...)` — appends the shifted letter to `result`.

**`else:`**
- `else:` — fallback branch executed whenever `char.isalpha()` is `False` (spaces, punctuation, digits).

**`result.append(char)`**
- `result.append(char)` — appends the non-alphabetic character unchanged, preserving formatting and numbers verbatim.

**`return "".join(result)`**
- `"".join(result)` — joins all shifted letters and preserved non-letter characters into one string in `O(N)` time.
- `return` — returns the completed ciphered string to the caller.

#### 2. DataFrame Application & Result Assembly

**`df["ciphered"] = df.apply(lambda row: caesar_cipher(row["string"], row["shift_amount"]), axis=1)`**
- `df["ciphered"] =` — writes the per-row ciphered outputs to the `"ciphered"` column of `df`.
- `df.apply(..., axis=1)` — invokes the lambda for each row (`axis=1` iterates across rows).
- `lambda row:` — inline adapter receiving the current row `Series`.
- `caesar_cipher(row["string"], row["shift_amount"])` — passes both column values from `row` into `caesar_cipher()`.

**`result = df`**
- `result = df` — exposes the completed DataFrame as `result`.

#### Putting It Together
For `("Hello, World!", 3)`, letters shift while preserving case (`'H'->'K'`, `'e'->'h'`, `'W'->'Z'`) while `','`, `' '`, and `'!'` hit the `else` branch untouched, producing `"Khoor, Zruog!"`. For `("Python 3.9", 5)`, `"Python"` shifts to `"Udymts"` while `" 3.9"` passes through unchanged as `"Udymts 3.9"`. For the decryption row `("Yza", -1)`, `'Y'` becomes `'X'`, `'z'` becomes `'y'`, and `'a'` computes `(97 - 97 - 1) % 26 + 97 = 25 + 97 = 122` (`'z'`), yielding `"Xyz"`. Combined with `("abc", 1) -> "bcd"` and `("Xyz", 1) -> "Yza"`, `df["ciphered"]` holds all five outputs in `result`."""
            }
        ]
    }
