import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "String Compression",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement a method to perform basic string compression using the counts of repeated characters. For example, the string 'aabcccccaaa' would become 'a2b1c5a3'. If the 'compressed' string would not become smaller than the original string, your method should return the original string. You can assume the string has only uppercase and lowercase letters (a - z).",
        "data": pd.DataFrame({
            "string": ["aabcccccaaa", "abcdef", "aabbcc", "wwwwwaaaaabbbbb"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Iterate through the string, keeping a count of consecutively repeating characters. When the character changes (or you reach the end), append the character and its count to a list. Finally, `.join()` the list and compare its length with the original string.",
        "hint_sql": "Not applicable",
        "solution_python": """
def compress_string(s):
    if not s:
        return ""
        
    compressed = []
    count = 1
    
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            compressed.append(s[i - 1] + str(count))
            count = 1
            
    # Add the last character and its count
    compressed.append(s[-1] + str(count))
    
    compressed_str = "".join(compressed)
    
    return compressed_str if len(compressed_str) < len(s) else s

df["compressed"] = df["string"].apply(compress_string)
result = df
""",
        "solution_sql": "Not applicable",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of the string, tracking state via loop. List iteration and `\"\".join()` logic prevents O(N^2) breakdown in Python string manipulation. Space Complexity: O(N) to explicitly store both the dynamically constructed list tokens and the final string equivalent.",
        "deep_dive": "String concatenation in Python creates a new string each time, which can take O(N^2) time if done repeatedly. By appending to a list and then using `''.join()`, the algorithm runs in O(N) time complexity where N is the length of the string. The space complexity is also O(N) to store the compressed representation.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Character Grouping",
                "scenario": "Let's start by building the core compression logic. Write a function that takes a string and returns a compressed version where consecutive identical characters are replaced by the character and its count. Don't worry about the length constraint yet—just return the compressed version unconditionally.",
                "hint": "Iterate through the string from the second character. Compare each character to the previous one to keep a running count. When it changes, store the previous character and its count. Don't forget to handle the very last character group after the loop ends!",
                "data": pd.DataFrame({
                    "string": ["aaabbc", "zzzzzz", "aaxyz"]
                }),
                "evaluation_criteria": [
                    "Maintains a count correctly when comparing current and previous character.",
                    "Properly handles the state transition when the character changes.",
                    "Correctly adds the final counting block after the loop terminates.",
                    "Avoids out of bounds errors during iteration."
                ],
                "solution_code": """\
def compress_string(s):
    compressed = []
    count = 1
    
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            compressed.append(s[i - 1] + str(count))
            count = 1
            
    compressed.append(s[-1] + str(count))
    return "".join(compressed)

df["compressed"] = df["string"].apply(compress_string)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["aaabbc", "zzzzzz", "aaxyz"],
                    "compressed": ["a3b2c1", "z6", "a2x1y1z1"]
                }),
                "big_o_explanation": "Time Complexity: O(N). Iterating through every character natively executes linearly, while accessing `s[i - 1]` resolves memory in O(1) blocks. Space Complexity: O(N). If character variances are high (e.g. \"abcdef\"), the list scales to O(2N) size temporarily returning an O(N) envelope overall.",
                "full_explanation": r"""#### 1. Function Definition & State Initialization

**`def compress_string(s):`**
- `def` — declares a reusable run-length encoding function.
- `compress_string(s)` — accepts a non-empty input string `s` (e.g., `"aaabbc"`) to compress into character-count pairs; `:` starts the function body.

**`compressed = []`**
- `compressed` — empty list acting as an O(1)-amortized buffer for encoded chunks (like `"a3"`, `"b2"`), avoiding O(N^2) repeated string concatenation inside the loop.

**`count = 1`**
- `count` — tracks the length of the current run of identical consecutive characters; starts at `1` because `s[0]` has already been seen once before the loop begins at index `1`.

#### 2. Adjacent Character Comparison Loop

**`for i in range(1, len(s)):`**
- `range(1, len(s))` — starts at index `1` instead of `0` so comparing `s[i]` against `s[i - 1]` is always in bounds and never wraps around to `s[-1]`.
- `for i in ...` — steps index `i` from the second character through the last character of `s`.

**`if s[i] == s[i - 1]:`**
- `s[i] == s[i - 1]` — checks whether the current character continues the same run as the immediately preceding character.

**`count += 1`**
- `+=` — increments the current run length by `1` without emitting a token yet, because more copies of the same character may still follow.

**`else:`**
- `else` — triggers on a run boundary whenever `s[i]` differs from `s[i - 1]`, meaning the previous character's run just ended.

**`compressed.append(s[i - 1] + str(count))`**
- `s[i - 1]` — the character whose run just concluded.
- `str(count)` — converts the integer run length to text so it can be concatenated with `s[i - 1]` (e.g., `'a' + '3'` -> `"a3"`).
- `compressed.append(...)` — appends the finished run token to the output list in O(1) amortized time.

**`count = 1`**
- `count = 1` — resets the counter to `1` for the new run that starts at `s[i]`.

#### 3. Flushing the Final Run & Joining

**`compressed.append(s[-1] + str(count))`**
- `s[-1]` — accesses the last character of `s`; because the loop only flushes a run when a *different* character arrives, the final run is always still open when the loop terminates.
- `compressed.append(...)` — appends that trailing character and its accumulated `count` so the last group is never lost.

**`return "".join(compressed)`**
- `"".join(compressed)` — concatenates every chunk in `compressed` with an empty delimiter in a single O(N) memory allocation.
- `return` — unconditionally returns the compressed string as specified in Stage 1.

#### 4. DataFrame Application & Result Assembly

**`df["compressed"] = df["string"].apply(compress_string)`**
- `df["string"].apply(compress_string)` — runs `compress_string` on every cell in `df["string"]`.
- `df["compressed"] = ...` — stores the resulting compressed strings in a new `"compressed"` column.

**`result = df`**
- `result` — assigns the updated DataFrame to the expected output variable.

#### Putting It Together
For `"aaabbc"`, the loop counts three `'a'`s and appends `"a3"` when `'b'` arrives, counts two `'b'`s and appends `"b2"` when `'c'` arrives, and after the loop flushes `"c1"`, joining to `"a3b2c1"`. For `"zzzzzz"`, every iteration hits the `if` branch until `count` reaches `6`, so only the post-loop flush appends `"z6"`. For `"aaxyz"`, the chunks `["a2", "x1", "y1", "z1"]` join to `"a2x1y1z1"`, populating `df["compressed"]` in `result`.""",
                "follow_up_probes": [
                    "What is the time complexity of your approach? Why did you choose a list instead of concatenating strings directly?",
                    "What happens if we pass an empty string to your function right now?",
                    "Can you walk through your iteration exactly to show how the very last character gets processed?"
                ]
            },
            {
                "stage_number": 2,
                "title": "The Length Constraint",
                "scenario": "Great, the basic logic works. However, the goal of string compression is to save space! If the compressed version isn't strictly shorter than the original string, we shouldn't use it. Update your function to return the original string if the compressed string does not save any space.",
                "hint": "Keep your existing logic, but assign the joined compressed result to a variable. Compare its length to the length of the input string `s`. Return it only if `len(compressed_string) < len(s)`.",
                "data": pd.DataFrame({
                    "string": ["aabcccccaaa", "abcdef", "aabb", "aaabbc"]
                }),
                "evaluation_criteria": [
                    "Successfully implements the length check logic.",
                    "Does not disrupt the existing character grouping code.",
                    "Handles cases where lengths are exactly equal by appropriately returning the original string."
                ],
                "solution_code": """\
def compress_string(s):
    compressed = []
    count = 1
    
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            compressed.append(s[i - 1] + str(count))
            count = 1
            
    compressed.append(s[-1] + str(count))
    compressed_str = "".join(compressed)
    
    return compressed_str if len(compressed_str) < len(s) else s

df["compressed"] = df["string"].apply(compress_string)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["aabcccccaaa", "abcdef", "aabb", "aaabbc"],
                    "compressed": ["a2b1c5a3", "abcdef", "aabb", "aaabbc"]
                }),
                "big_o_explanation": "Time Complexity: O(N) primarily executing the loop iteration framework. Checking length `len(compressed_str)` relies on pre-tracked counts internally via Python taking only O(1) logic. Space Complexity: O(N) tracking list blocks and rendering final string comparison constraints out.",
                "full_explanation": r"""#### 1. Function Definition & State Initialization

**`def compress_string(s):`**
- `def` — declares the run-length compression function that now enforces the strict length-savings requirement.
- `compress_string(s)` — accepts a non-empty string `s` (e.g., `"aabcccccaaa"` or `"abcdef"`); `:` opens the function body.

**`compressed = []`**
- `compressed` — list buffer collecting encoded `<char><count>` segments in O(1) amortized time per segment, preventing quadratic string copying.

**`count = 1`**
- `count` — tracks how many consecutive times the current character has appeared, initialized to `1` to account for `s[0]`.

#### 2. Adjacent Character Comparison Loop

**`for i in range(1, len(s)):`**
- `range(1, len(s))` — iterates from the second index (`1`) through `len(s) - 1` so looking back at `s[i - 1]` is always a valid non-negative index.
- `for i in ...` — visits each adjacent pair `(s[i - 1], s[i])` exactly once.

**`if s[i] == s[i - 1]:`**
- `s[i] == s[i - 1]` — detects when the current character extends the active consecutive run.

**`count += 1`**
- `+=` — increments the active run length without finalizing the token yet.

**`else:`**
- `else` — runs whenever a character change occurs, signaling the end of the previous run.

**`compressed.append(s[i - 1] + str(count))`**
- `s[i - 1] + str(count)` — formats the completed character and its stringified count (e.g., `'c' + '5'` -> `"c5"`).
- `compressed.append(...)` — appends the finished token onto `compressed`.

**`count = 1`**
- `count = 1` — resets the run counter to `1` for the new character now seen at `s[i]`.

#### 3. Final Run Flush & Strict Length Comparison

**`compressed.append(s[-1] + str(count))`**
- `s[-1]` — grabs the final character of `s`, whose run was still active when the `for` loop finished.
- `compressed.append(...)` — appends the trailing `<char><count>` token so the end of the string is included.

**`compressed_str = "".join(compressed)`**
- `"".join(compressed)` — builds the candidate compressed string in one linear pass and binds it to `compressed_str` so we can measure its length before deciding what to return.

**`return compressed_str if len(compressed_str) < len(s) else s`**
- `len(compressed_str) < len(s)` — strict less-than comparison (`<`, not `<=`) checking whether compression genuinely reduced length; equal-length candidates like `"a2b2"` (length 4) vs. `"aabb"` (length 4) must NOT replace the original string.
- `compressed_str if ... else s` — Python conditional (ternary) expression returning `compressed_str` only when strictly shorter, and falling back to the original `s` otherwise.
- `return` — delivers the winning string back to the caller.

#### 4. DataFrame Application & Result Assembly

**`df["compressed"] = df["string"].apply(compress_string)`**
- `df["string"].apply(compress_string)` — applies `compress_string` row by row across the `"string"` column.
- `df["compressed"] = ...` — writes the chosen outputs into a new `"compressed"` column on `df`.

**`result = df`**
- `result` — assigns the updated DataFrame to `result`.

#### Putting It Together
For `"aabcccccaaa"` (length 11), `compressed_str` is `"a2b1c5a3"` (length 8), and because `8 < 11`, `"a2b1c5a3"` is returned. For `"abcdef"` (length 6), `compressed_str` expands to `"a1b1c1d1e1f1"` (length 12), so the ternary returns `"abcdef"`. Both `"aabb"` (candidate `"a2b2"`, length `4 == 4`) and `"aaabbc"` (candidate `"a3b2c1"`, length `6 == 6`) tie the original length and therefore return `"aabb"` and `"aaabbc"` unchanged in `result`.""",
                "follow_up_probes": [
                    "If we are comparing lengths, do we still need to process the entire string all the way to the end? (Optimization discussion)",
                    "How could you optimize the space complexity if we expect many inputs to be longer when 'compressed'?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Empty Strings and Mixed Contexts",
                "scenario": "Now we need to ensure our function is robust enough for real-world scenarios. We might receive empty strings, or strings that contain spaces and numbers alongside letters. Ensure your function gracefully handles empty strings without throwing an index error, and groups numbers/spaces correctly.",
                "hint": "Add an early return guard check for empty strings. Make sure your main counting loop relies on generic string equality so it natively supports digits and spaces too.",
                "data": pd.DataFrame({
                    "string": ["", "aabcccccaaa", "abcdef", "aaa   bb222"]
                }),
                "evaluation_criteria": [
                    "Includes a guard clause to immediately process empty string inputs and avoid an IndexError.",
                    "Proves the prior structural logic naturally accommodates numbers and space characters without specific letter validations."
                ],
                "solution_code": """\
def compress_string(s):
    if not s:
        return ""
        
    compressed = []
    count = 1
    
    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            compressed.append(s[i - 1] + str(count))
            count = 1
            
    compressed.append(s[-1] + str(count))
    compressed_str = "".join(compressed)
    
    return compressed_str if len(compressed_str) < len(s) else s

df["compressed"] = df["string"].apply(compress_string)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["", "aabcccccaaa", "abcdef", "aaa   bb222"],
                    "compressed": ["", "a2b1c5a3", "abcdef", "a3 3b223"]
                }),
                "big_o_explanation": "Time Complexity: O(N). The guard evaluation block terminates execution completely in O(1) minimizing effort, maintaining N looping operations identically against pure standard strings vs spacing/numbers structure variables. Space Complexity: O(N) logic preserves identically against memory blocks required.",
                "full_explanation": r"""#### 1. Function Definition & Empty-Input Guard

**`def compress_string(s):`**
- `def` — declares the production-ready run-length compression function.
- `compress_string(s)` — accepts any string `s`, including empty strings, spaces, digits, and letters; `:` opens the indented body.

**`if not s:`**
- `if not s` — truthiness guard checking whether `s` is empty (`""`) before any indexing runs; without this check, `s[-1]` after the loop would raise an `IndexError` on an empty string.

**`return ""`**
- `return ""` — immediately exits with an empty string in O(1) time when given empty input.

#### 2. Buffer Initialization & Character-Agnostic Run Loop

**`compressed = []`**
- `compressed` — list accumulator storing `<char><count>` tokens so string assembly stays O(N) rather than O(N^2).

**`count = 1`**
- `count` — tracks consecutive occurrences of the active character, starting at `1` because `s[0]` is guaranteed to exist after the `if not s:` guard.

**`for i in range(1, len(s)):`**
- `range(1, len(s))` — iterates from index `1` to `len(s) - 1`; for a 1-character string, the range is empty and execution falls straight to the final flush.

**`if s[i] == s[i - 1]:`**
- `s[i] == s[i - 1]` — compares any two adjacent characters via generic string equality (`==`), so letters (`'a'`), spaces (`' '`), and digits (`'2'`) are all grouped identically without character-type filtering.

**`count += 1`**
- `+=` — increments the current run length whenever the adjacent characters match.

**`else:`**
- `else` — executes whenever `s[i]` starts a new character group.

**`compressed.append(s[i - 1] + str(count))`**
- `s[i - 1] + str(count)` — builds the token for the completed run (for example, `' ' + '3'` -> `" 3"` or `'2' + '3'` -> `"23"`).
- `compressed.append(...)` — appends that token to `compressed`.

**`count = 1`**
- `count = 1` — resets the counter to `1` for the new run beginning at `s[i]`.

#### 3. Final Run Flush & Strict Length Comparison

**`compressed.append(s[-1] + str(count))`**
- `s[-1]` — safely reads the final character (guaranteed to exist because empty strings already returned) and pairs it with its remaining `count`.
- `compressed.append(...)` — pushes the final run token onto `compressed`.

**`compressed_str = "".join(compressed)`**
- `"".join(compressed)` — joins every buffered chunk into a single candidate string `compressed_str`.

**`return compressed_str if len(compressed_str) < len(s) else s`**
- `len(compressed_str) < len(s)` — enforces strict space savings: only returns the compressed form if it uses strictly fewer characters than `s`.
- `compressed_str if ... else s` — conditional expression choosing `compressed_str` when shorter and preserving `s` otherwise.
- `return` — sends the selected string back to pandas `.apply()`.

#### 4. DataFrame Application & Result Assembly

**`df["compressed"] = df["string"].apply(compress_string)`**
- `df["string"].apply(compress_string)` — invokes `compress_string` on every row in `df["string"]`.
- `df["compressed"] = ...` — stores the resulting `Series` in `df["compressed"]`.

**`result = df`**
- `result` — assigns the finished DataFrame to `result`.

#### Putting It Together
Row 0 (`""`) triggers `if not s:` and returns `""` without touching `s[-1]`. Row 1 (`"aabcccccaaa"`, length 11) compresses to `"a2b1c5a3"` (length 8 < 11). Row 2 (`"abcdef"`, length 6) expands to `"a1b1c1d1e1f1"` (length 12), so it returns `"abcdef"`. Row 3 (`"aaa   bb222"`, length 11) groups letters, spaces, and digits into `["a3", " 3", "b2", "23"]`, joining to `"a3 3b223"` (length 8 < 11), yielding `["", "a2b1c5a3", "abcdef", "a3 3b223"]` in `result`.""",
                "follow_up_probes": [
                    "If `s` is None instead of an empty string, does your guard clause catch it safely?",
                    "How would this function need to change if we wanted it to be completely case-insensitive?"
                ]
            }
        ]
    }
