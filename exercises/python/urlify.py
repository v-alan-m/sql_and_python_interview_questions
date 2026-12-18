import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'two-pointers', 'arrays'],
        "title": "URLify",
        "subtitle": "Loops, Arrays / Lists, Two Pointers",
        "description": "Write a method to replace all spaces in a string with '%20'. You may assume that the string has sufficient space at the end to hold the additional characters, and that you are given the 'true' length of the string.",
        "data": pd.DataFrame({
            "string": ["Mr John Smith    ", "hello world  "],
            "true_length": [13, 11]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Normally in Python, you just use `.replace(' ', '%20')`. But to demonstrate algorithmic thinking (like in C or Java), you can convert the string to a character array (list), use two pointers starting from the end, and mutate the list in place.",
        "hint_sql": "Not applicable",
        "solution_python": """
def urlify(s, true_length):
    # The 'Pythonic' way:
    # return s[:true_length].replace(' ', '%20')
    
    # The Algorithmic (in-place list mutation) way:
    s_list = list(s)
    # Pointer to the end of the full string length (including space for %20)
    index = len(s) - 1
    
    # Iterate backwards from true_length
    for i in range(true_length - 1, -1, -1):
        if s_list[i] == ' ':
            s_list[index] = '0'
            s_list[index - 1] = '2'
            s_list[index - 2] = '%'
            index -= 3
        else:
            s_list[index] = s_list[i]
            index -= 1
            
    return "".join(s_list)

df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "In lower-level languages, mutating strings in place backwards prevents overwriting characters before they are processed. This runs in O(N) time with O(1) extra space (assuming the string array itself has the buffer). In Python, since strings are immutable, we convert it to a list first, making the space complexity O(N). The Pythonic `.replace()` method is heavily optimized in C and is preferred in production Python code.",
        "big_o_explanation": "### ⏱️ Optimal Big O Notation\n**Time Complexity:** `O(N)` where N is the length of the string. We iterate through the string a constant number of times.\n**Space Complexity:** `O(1)` auxiliary space if done in place (like in C/Java where the input buffer is modifiable). In Python, strings are immutable, so converting it to a list first requires `O(N)` space. The optimal algorithmic approach modifies the array in-place from back to front, avoiding shifting elements.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "The Built-in Pythonic Approach",
                "scenario": "Write a method to replace all spaces in a string with `'%20'`. You are given the string and its \"true\" length (the length of the string without any trailing buffer spaces). For this first stage, the interviewer just wants to see if you know the standard library. Implement this using Python's built-in string methods.",
                "hint": "You can slice the string to its `true_length` and then use string replacement.",
                "data": pd.DataFrame({
                    "string": ["Mr John Smith    ", "hello world  ", "python", "a b  "],
                    "true_length": [13, 11, 6, 3]
                }),
                "evaluation_criteria": [
                    "Knowledge of Python's string slicing (`s[:length]`).",
                    "Familiarity with the `.replace()` method."
                ],
                "solution_code": """\
def urlify(s, true_length):
    # Slice to true length and replace
    return s[:true_length].replace(' ', '%20')

df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["Mr John Smith    ", "hello world  ", "python", "a b  "],
                    "true_length": [13, 11, 6, 3],
                    "urlified": ["Mr%20John%20Smith", "hello%20world", "python", "a%20b"]
                }),
                "follow_up_probes": [
                    "Performance limits: Under the hood, how does `.replace()` manage memory?"
                ],
                "big_o_explanation": "#### Stage 1: Built-in string methods\n**Time Complexity:** `O(N)` since `.replace()` internally scans the string. Python's built-in methods are implemented in highly-optimized C code.\n**Space Complexity:** `O(N)` because a completely new string is allocated in memory to hold the replaced version. Strings in Python are immutable, so modifications always require new allocations.",
                "full_explanation": r"""#### 1. Function Definition & Slice-Then-Replace

**`def urlify(s, true_length):`**
- `def` — declares a reusable URL-encoding helper function using Python's standard library.
- `urlify(s, true_length)` — accepts two parameters: `s` (the full string including trailing padding spaces) and `true_length` (the integer count of meaningful characters excluding trailing buffer spaces); `:` opens the function body.

**`return s[:true_length].replace(' ', '%20')`**
- `s[:true_length]` — string slice keeping only indices `0` through `true_length - 1`, cleanly discarding the trailing buffer spaces so they do not get turned into extra `"%20"` sequences.
- `.replace(' ', '%20')` — built-in C-optimized string method that scans the sliced prefix and returns a new string with every remaining space `' '` replaced by the 3-character URL-escape literal `'%20'`.
- `return` — immediately returns the newly built URL-encoded string.

#### 2. Row-Wise DataFrame Application & Result Assembly

**`df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)`**
- `df.apply(..., axis=1)` — iterates across `df` row by row (`axis=1`) so both `"string"` and `"true_length"` from each row can be passed together.
- `lambda row: urlify(row["string"], row["true_length"])` — anonymous function extracting `row["string"]` and `row["true_length"]` as arguments to `urlify`.
- `df["urlified"] = ...` — stores the resulting `Series` of encoded strings in a new `"urlified"` column.

**`result = df`**
- `result` — assigns the updated DataFrame to the expected output variable.

#### Putting It Together
For `("Mr John Smith    ", 13)`, `s[:13]` trims the 4 trailing buffer spaces to `"Mr John Smith"`, and `.replace(' ', '%20')` turns the two internal spaces into `"Mr%20John%20Smith"`. Likewise, `("hello world  ", 11)` slices to `"hello world"` -> `"hello%20world"`, `("python", 6)` has no spaces and stays `"python"`, and `("a b  ", 3)` slices to `"a b"` -> `"a%20b"`, populating `df["urlified"]` in `result`."""
            },
            {
                "stage_number": 2,
                "title": "Forward Array Building",
                "scenario": "The interviewer restricts you from using `.replace()`. They want to see how you would manually process the characters. Build a new string character by character by iterating forward up to `true_length`, substituting spaces as you go.",
                "hint": "Create a new empty list. Iterate through the string from index `0` to `true_length - 1`, appending characters or the `%20` sequence.",
                "data": pd.DataFrame({
                    "string": ["Mr John Smith    ", "hello world  ", "python", "a b  "],
                    "true_length": [13, 11, 6, 3]
                }),
                "evaluation_criteria": [
                    "Manual iteration through string indices.",
                    "Efficiently building a string using list appending rather than loop concatenation."
                ],
                "solution_code": """\
def urlify(s, true_length):
    result = []
    
    for i in range(true_length):
        if s[i] == ' ':
            result.append('%20')
        else:
            result.append(s[i])
            
    return "".join(result)

df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["Mr John Smith    ", "hello world  ", "python", "a b  "],
                    "true_length": [13, 11, 6, 3],
                    "urlified": ["Mr%20John%20Smith", "hello%20world", "python", "a%20b"]
                }),
                "follow_up_probes": [
                    "Space Complexity: What is the space complexity of this approach?"
                ],
                "big_o_explanation": "#### Stage 2: Forward Array Building\n**Time Complexity:** `O(N)`. We iterate through the original array exactly once from start to finish.\n**Space Complexity:** `O(N)`. We instantiate an auxiliary list `result` to hold the characters and the `%20` expansions, and then call `\"\".join(result)` to build the final string, requiring additional memory proportional to the size of the final string.",
                "full_explanation": r"""#### 1. Function Definition & Buffer Initialization

**`def urlify(s, true_length):`**
- `def` — declares a manual URL-encoding function without relying on `.replace()`.
- `urlify(s, true_length)` — takes the buffered string `s` and the integer `true_length` specifying how many leading characters belong to the real content; `:` starts the body.

**`result = []`**
- `result` — empty list collecting output tokens (single characters or `'%20'`) in O(1) amortized time per `.append()`, preventing O(N^2) string reallocation inside the loop.

#### 2. Bounded Forward Character Loop

**`for i in range(true_length):`**
- `range(true_length)` — yields indices `0` through `true_length - 1`, stopping cleanly right before the trailing buffer spaces without slicing a copy of `s` first.
- `for i in ...` — advances index `i` forward across every meaningful character.

**`if s[i] == ' ':`**
- `s[i] == ' '` — tests whether the character at position `i` is a space that must be URL-encoded.

**`result.append('%20')`**
- `result.append('%20')` — appends the 3-character escape string `'%20'` as a single list element instead of the space.

**`else:`**
- `else` — executes for every non-space character within `true_length`.

**`result.append(s[i])`**
- `result.append(s[i])` — copies the original non-space character verbatim into `result`.

#### 3. String Assembly & DataFrame Application

**`return "".join(result)`**
- `"".join(result)` — joins all characters and `'%20'` chunks into one contiguous string in a single O(N) allocation and returns it.

**`df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)`**
- `df.apply(..., axis=1)` — processes each DataFrame row as a `Series` so both input columns can be supplied to `urlify`.
- `lambda row: urlify(row["string"], row["true_length"])` — unpacks `row["string"]` and `row["true_length"]` for each row.
- `df["urlified"] = ...` — writes the resulting encoded `Series` into `df["urlified"]`.

**`result = df`**
- `result` — assigns the updated DataFrame to `result`.

#### Putting It Together
For `("a b  ", 3)`, `i` takes values `0`, `1`, `2`: `s[0] == 'a'` appends `'a'`, `s[1] == ' '` appends `'%20'`, and `s[2] == 'b'` appends `'b'`, ignoring indices `3` and `4`; `"".join(['a', '%20', 'b'])` returns `"a%20b"`. The same forward scan turns `"Mr John Smith    "` (`true_length=13`) into `"Mr%20John%20Smith"`, `"hello world  "` (`11`) into `"hello%20world"`, and `"python"` (`6`) into `"python"` in `result`."""
            },
            {
                "stage_number": 3,
                "title": "Optimal Backwards In-Place Traversal",
                "scenario": "In lower-level languages like C or Java, allocating completely new arrays can be costly. The input string actually has extra buffer spaces at the end designed to hold the extra characters from `%20`. Mutate the array *in-place* to achieve O(1) auxiliary space.",
                "hint": "If you iterate forwards and mutate in place, you'll overwrite characters you haven't processed yet. Try iterating *backwards* from `true_length - 1` while keeping a second pointer at the very end of the full array buffer.",
                "data": pd.DataFrame({
                    "string": ["Mr John Smith    ", "hello world  ", "python", "a b  "],
                    "true_length": [13, 11, 6, 3]
                }),
                "evaluation_criteria": [
                    "Recognizing the \"overwrite\" risk of forward in-place modification.",
                    "Using two-pointer technique for backwards array shifting."
                ],
                "solution_code": """\
def urlify(s, true_length):
    s_list = list(s)
    # Pointer to the end of the full buffer string length
    index = len(s) - 1
    
    # Iterate backwards from true_length
    for i in range(true_length - 1, -1, -1):
        if s_list[i] == ' ':
            s_list[index] = '0'
            s_list[index - 1] = '2'
            s_list[index - 2] = '%'
            index -= 3
        else:
            s_list[index] = s_list[i]
            index -= 1
            
    return "".join(s_list)

df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["Mr John Smith    ", "hello world  ", "python", "a b  "],
                    "true_length": [13, 11, 6, 3],
                    "urlified": ["Mr%20John%20Smith", "hello%20world", "python", "a%20b"]
                }),
                "follow_up_probes": [
                    "Pointer Math: Why do we subtract 3 from the `index` when a space is found, but only subtract 1 for regular characters?",
                    "Real-world Application: In actual Python development, which of these 3 stages would you merge into production codebase?"
                ],
                "big_o_explanation": "#### Stage 3: Optimal Backwards In-Place Traversal\n**Time Complexity:** `O(N)`. We iterate backwards from the original `true_length` to index 0.\n**Space Complexity:** `O(1)` auxiliary space theoretically, assuming the array is already sized to hold the extra characters and we are mutating the array directly (as we would in C/C++). In Python, we start by doing `list(s)` which takes `O(N)` space initially due to immutability, but the actual algorithmic operation (the two-pointer technique) avoids allocating any *new* auxiliary arrays during the traversal.",
                "full_explanation": r"""#### 1. Function Definition, Mutable Buffer & Write Pointer Setup

**`def urlify(s, true_length):`**
- `def` — declares the two-pointer in-place backwards URL-encoding algorithm.
- `urlify(s, true_length)` — accepts `s` (sized with exact trailing buffer slots for every `' '` -> `'%20'` expansion) and `true_length` (the end of the real text); `:` opens the body.

**`s_list = list(s)`**
- `list(s)` — converts the immutable Python string `s` into a mutable list of single-character elements so we can mutate slots in place by index, simulating a mutable char buffer in C or Java.
- `s_list` — holds the fixed-size working character array.

**`index = len(s) - 1`**
- `len(s) - 1` — computes the rightmost index of the full buffer (including trailing spaces).
- `index` — the **write pointer**, starting at the far right end so characters written into the buffer never overwrite unread characters to their left.

#### 2. Backwards Two-Pointer In-Place Mutation Loop

**`for i in range(true_length - 1, -1, -1):`**
- `range(true_length - 1, -1, -1)` — steps the **read pointer** `i` backwards from `true_length - 1` down to `0` inclusive (`stop=-1` with `step=-1` ensures index `0` is included). Traversing right-to-left guarantees `index >= i` throughout the loop so unread characters are never clobbered.

**`if s_list[i] == ' ':`**
- `s_list[i] == ' '` — detects a space at the read pointer that must expand into 3 characters (`'%'`, `'2'`, `'0'`) inside the buffer.

**`s_list[index] = '0'`**
- `s_list[index] = '0'` — writes `'0'` at the rightmost free slot because we are filling the `'%20'` sequence from back to front.

**`s_list[index - 1] = '2'`**
- `s_list[index - 1] = '2'` — writes `'2'` immediately to the left of `'0'`.

**`s_list[index - 2] = '%'`**
- `s_list[index - 2] = '%'` — writes `'%'` two positions left of `index`, completing `['%', '2', '0']` in forward reading order.

**`index -= 3`**
- `-= 3` — shifts the write pointer left by 3 slots to account for all three characters just written.

**`else:`**
- `else` — handles every non-space character read from `s_list[i]`.

**`s_list[index] = s_list[i]`**
- `s_list[index] = s_list[i]` — copies the single non-space character into its final shifted slot at `index`.

**`index -= 1`**
- `-= 1` — moves the write pointer left by 1 slot for the next character.

#### 3. String Reconstruction & DataFrame Application

**`return "".join(s_list)`**
- `"".join(s_list)` — converts the mutated character array back into a Python string and returns it.

**`df["urlified"] = df.apply(lambda row: urlify(row["string"], row["true_length"]), axis=1)`**
- `df.apply(..., axis=1)` — invokes `urlify` row by row using each row's `"string"` and `"true_length"`.
- `lambda row: urlify(row["string"], row["true_length"])` — extracts both columns per row and forwards them to `urlify`.
- `df["urlified"] = ...` — stores the resulting URL-encoded `Series` in `df["urlified"]`.

**`result = df`**
- `result` — binds the final DataFrame to `result`.

#### Putting It Together
For `("a b  ", 3)`, `s_list` starts as `['a', ' ', 'b', ' ', ' ']` with `index = 4` and `i` stepping `2 -> 1 -> 0`. At `i = 2` (`'b'`), `s_list[4] = 'b'` and `index` becomes `3`. At `i = 1` (`' '`), `s_list[3] = '0'`, `s_list[2] = '2'`, `s_list[1] = '%'`, and `index` becomes `0`. At `i = 0` (`'a'`), `s_list[0] = 'a'` and `index` becomes `-1`, joining to `"a%20b"`. The same backwards shift produces `"Mr%20John%20Smith"`, `"hello%20world"`, and `"python"` for the remaining rows in `result`."""
            }
        ]
    }
