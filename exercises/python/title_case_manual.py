import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "Title Case Manual",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Convert a string to title case manually (capitalize the first letter of each word and lowercase the rest) WITHOUT using Python's built-in `.title()` method. Handle multiple spaces by preserving them.",
        "data": pd.DataFrame({
            "string": ["hello world", "PYTHON is AWESOME", "  spaces   everywhere  "]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "You can process the string character by character. Maintain a boolean flag variable indicating whether the current character is the start of a new word, toggling it when space characters are encountered.",
        "hint_sql": "Not applicable",
        "solution_python": """
def manual_title_case(s):
    result = []
    # Start of string counts as start of word
    new_word = True
    
    for char in s:
        if char.isspace():
            result.append(char)
            # Next character starts a new word
            new_word = True
        elif new_word:
            result.append(char.upper())
            # Inside word now
            new_word = False
        else:
            result.append(char.lower())
            
    return "".join(result)

df["title_cased"] = df["string"].apply(manual_title_case)
result = df
""",
        "solution_sql": "Not applicable",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of the string, evaluating each character exactly once sequentially against conditions. Space Complexity: O(N) maintaining distinct string results via dynamically scoped array lists preventing iterative string appending degradation.",
        "deep_dive": "Python's built-in `.title()` performs poorly on words starting with numbers or apostrophes (e.g., 'they\\'re' -> 'They\\'Re'). A manual implementation gives precise control over tokenization boundaries. The loop runs exactly N times yielding an O(N) time complexity. Using list appending instead of string concatenation ensures O(N) performance rather than decaying into O(N^2).",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Single-Space Title Casing",
                "scenario": "Write a function that accepts a string of purely lowercase words separated by exactly one space, and returns the string in Title Case. The first letter of each word must be capitalized. You may **not** use Python's built-in `.title()` method.",
                "hint": "You can process the string character by character. Use a boolean variable (like `is_new_word`) that starts as `True`, and toggle it when you hit a space character.",
                "data": pd.DataFrame({
                    "string": ["hello world", "python", "data engineering"]
                }),
                "evaluation_criteria": [
                    "Ability to implement a basic state-machine loop over a string.",
                    "Handling string concatenation or appending to a list efficiently."
                ],
                "solution_code": """\
def manual_title_case(s):
    result = []
    new_word = True
    
    for char in s:
        if char == ' ':
            result.append(char)
            new_word = True
        elif new_word:
            result.append(char.upper())
            new_word = False
        else:
            result.append(char)
            
    return "".join(result)

df["title_cased"] = df["string"].apply(manual_title_case)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["hello world", "python", "data engineering"],
                    "title_cased": ["Hello World", "Python", "Data Engineering"]
                }),
                "big_o_explanation": "Time Complexity: O(N) navigating directly through loop elements token by token. Checking state variables is perfectly efficient O(1) mapping logic evaluating boolean toggles natively. Space Complexity: O(N) bounding array building loops tightly against expected token matching.",
                "full_explanation": r"""#### 1. Function Definition & State-Machine Initialization

**`def manual_title_case(s):`**
- `def` — declares a reusable function implementing manual title casing without calling `.title()`.
- `manual_title_case(s)` — accepts a lowercase, single-space-delimited string `s` (e.g., `"hello world"`); `:` opens the function body.

**`result = []`**
- `result` — empty list buffering transformed single characters in O(1) amortized time per `.append()`, avoiding O(N^2) repeated string allocations from `+=` inside a loop.

**`new_word = True`**
- `new_word` — boolean state flag tracking whether the next non-space character begins a new word; initialized to `True` because the very first character of the string starts the first word.

#### 2. Character-by-Character State Machine

**`for char in s:`**
- `for` / `in` — scans `s` one character at a time from left to right, binding each character to `char`.

**`if char == ' ':`**
- `char == ' '` — detects a single space delimiter separating words in Stage 1.

**`result.append(char)`**
- `result.append(char)` — preserves the space character verbatim in the output buffer.

**`new_word = True`**
- `new_word = True` — arms the state flag so the immediately following character will be capitalized as the start of the next word.

**`elif new_word:`**
- `elif new_word` — runs only when `char` is NOT a space AND `new_word` is currently `True`, identifying the exact first character of a word.

**`result.append(char.upper())`**
- `char.upper()` — converts that word-initial letter to uppercase (e.g., `'h'` -> `'H'`).
- `result.append(...)` — appends the capitalized character to `result`.

**`new_word = False`**
- `new_word = False` — flips the flag off so remaining letters inside the same word fall into the `else` branch instead of being uppercased.

**`else:`**
- `else` — handles interior letters of a word (non-space characters encountered while `new_word` is `False`).

**`result.append(char)`**
- `result.append(char)` — appends the interior character unchanged since Stage 1 inputs are guaranteed lowercase.

#### 3. String Assembly & DataFrame Application

**`return "".join(result)`**
- `"".join(result)` — joins all buffered characters into a single string in one O(N) pass and returns it to the caller.

**`df["title_cased"] = df["string"].apply(manual_title_case)`**
- `df["string"].apply(manual_title_case)` — runs `manual_title_case` on each cell in `df["string"]`.
- `df["title_cased"] = ...` — stores the transformed `Series` in `df["title_cased"]`.

**`result = df`**
- `result` — assigns the updated DataFrame to the output variable.

#### Putting It Together
For `"hello world"`, `new_word` starts `True`, so `'h'` becomes `'H'` and flips `new_word` to `False`; `'e'`, `'l'`, `'l'`, `'o'` pass through the `else` branch unchanged; `' '` is appended and resets `new_word = True`; `'w'` becomes `'W'` and `'o'`, `'r'`, `'l'`, `'d'` pass through, joining to `"Hello World"`. Similarly, `"python"` becomes `"Python"` and `"data engineering"` becomes `"Data Engineering"`, filling `df["title_cased"]` in `result`.""",
                "follow_up_probes": [
                    "Performance: Why do we append to a list and use `\"\".join(result)` instead of doing `result_string += char` in the loop?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Mixed Case Inputs",
                "scenario": "Now assume the input strings can have mixed upper and lower casing (e.g., \"pYTHON\"). Your function must ensure that inside a word, only the first letter is capitalized, and the rest are explicitly lowercased.",
                "hint": "You'll need an `else` branch in your logic when you're inside a word but NOT at the first character.",
                "data": pd.DataFrame({
                    "string": ["hello world", "pYTHON", "dAtA EnGiNeErInG"]
                }),
                "evaluation_criteria": [
                    "Modifying conditional iteration to selectively transform characters based on their position in a word.",
                    "Gracefully building upon the existing state-machine."
                ],
                "solution_code": """\
def manual_title_case(s):
    result = []
    if not s: return ""
    
    new_word = True
    
    for char in s:
        if char == ' ':
            result.append(char)
            new_word = True
        elif new_word:
            result.append(char.upper())
            new_word = False
        else:
            result.append(char.lower())
            
    return "".join(result)

df["title_cased"] = df["string"].apply(manual_title_case)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["hello world", "pYTHON", "dAtA EnGiNeErInG"],
                    "title_cased": ["Hello World", "Python", "Data Engineering"]
                }),
                "big_o_explanation": "Time Complexity: O(N) matching exactly prior bounds without regression. State mappings process natively `char.lower()` triggers in completely isolated O(1) sequence loops maintaining structural validation perfectly. Space Complexity: O(N).",
                "full_explanation": r"""#### 1. Function Definition, Guard & State Initialization

**`def manual_title_case(s):`**
- `def` — declares the manual title-casing function enhanced to normalize mixed-case words.
- `manual_title_case(s)` — accepts a string `s` that may contain uppercase letters anywhere inside words (e.g., `"pYTHON"`, `"dAtA EnGiNeErInG"`); `:` begins the body.

**`result = []`**
- `result` — character list accumulator ensuring linear O(N) string assembly via a final `.join()`.

**`if not s: return ""`**
- `if not s` — early guard detecting empty strings (`""`) before starting the state-machine loop.
- `return ""` — inline single-statement return exiting immediately with an empty string in O(1) time.

**`new_word = True`**
- `new_word` — boolean flag indicating whether the next non-space character starts a new word; initialized to `True` for the start of the string.

#### 2. Mixed-Case State-Machine Loop

**`for char in s:`**
- `for` / `in` — traverses each character of `s` sequentially from index `0` to the end.

**`if char == ' ':`**
- `char == ' '` — detects a word boundary marked by a space character.

**`result.append(char)`**
- `result.append(char)` — copies the space directly into `result`.

**`new_word = True`**
- `new_word = True` — resets the state machine so the next non-space character will be uppercased.

**`elif new_word:`**
- `elif new_word` — executes for the first character after the start of the string or after a space.

**`result.append(char.upper())`**
- `char.upper()` — forces the first letter of the word to uppercase regardless of whether it arrived lowercase (`'p'` -> `'P'`) or uppercase (`'E'` -> `'E'`).
- `result.append(...)` — appends the uppercased character to `result`.

**`new_word = False`**
- `new_word = False` — marks the state machine as inside a word so subsequent letters are normalized to lowercase.

**`else:`**
- `else` — executes for every non-space character after the first character of a word.

**`result.append(char.lower())`**
- `char.lower()` — explicitly lowercases interior characters (e.g., `'Y'`, `'T'`, `'H'`, `'O'`, `'N'` in `"pYTHON"` -> `'y'`, `'t'`, `'h'`, `'o'`, `'n'`), fixing mixed-case inputs that an unchanged append would leave uppercase.
- `result.append(...)` — appends the lowercased character to `result`.

#### 3. String Assembly & DataFrame Application

**`return "".join(result)`**
- `"".join(result)` — merges the character list into a single string in O(N) time and returns it.

**`df["title_cased"] = df["string"].apply(manual_title_case)`**
- `df["string"].apply(manual_title_case)` — applies `manual_title_case` to every row in `df["string"]`.
- `df["title_cased"] = ...` — assigns the transformed `Series` to `df["title_cased"]`.

**`result = df`**
- `result` — binds the final DataFrame to `result`.

#### Putting It Together
For `"pYTHON"`, `'p'` hits `elif new_word:` -> `'P'` (`new_word` becomes `False`), and `'Y'`, `'T'`, `'H'`, `'O'`, `'N'` all enter `else:` and call `.lower()`, joining to `"Python"`. For `"dAtA EnGiNeErInG"`, `'d'` -> `'D'`, `'A'`, `'t'`, `'A'` -> `'a'`, `'t'`, `'a'`, `' '` resets `new_word = True`, `'E'` -> `'E'`, and the remaining letters lowercase to `"ngineering"`, yielding `["Hello World", "Python", "Data Engineering"]` in `result`.""",
                "follow_up_probes": [
                    "Edge Cases: Does your code handle an entirely empty string correctly?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Multiple and Irregular Spaces",
                "scenario": "Real-world data is messy. Your function needs to handle multiple consecutive spaces, leading/trailing spaces, and even tabs or newlines. The exact whitespace structure must be preserved in the output string.",
                "hint": "Instead of explicitly checking against `' '`, Python has a built-in string method to check if a character is *any* kind of whitespace.",
                "data": pd.DataFrame({
                    "string": ["hello world", "pYTHON", "  spaces   everywhere  ", "\ttabs\nand spaces "]
                }),
                "evaluation_criteria": [
                    "Handling arbitrary whitespace sequences correctly without breaking tokenization boundaries.",
                    "Knowledge of character evaluation methods like `.isspace()`."
                ],
                "solution_code": """\
def manual_title_case(s):
    result = []
    # Start of string counts as start of word
    new_word = True
    
    for char in s:
        if char.isspace():
            result.append(char)
            # Next character starts a new word
            new_word = True
        elif new_word:
            result.append(char.upper())
            # Inside word now
            new_word = False
        else:
            result.append(char.lower())
            
    return "".join(result)

df["title_cased"] = df["string"].apply(manual_title_case)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["hello world", "pYTHON", "  spaces   everywhere  ", "\ttabs\nand spaces "],
                    "title_cased": ["Hello World", "Python", "  Spaces   Everywhere  ", "\tTabs\nAnd Spaces "]
                }),
                "big_o_explanation": "Time Complexity: O(N). Replacing manual `' '` tests against abstract `isspace()` maintains purely optimal conditional logic testing under isolated Python `str` mapping bounds. Iterative arrays rebuild into O(N) `join()` constructs smoothly. Space Complexity: O(N).",
                "full_explanation": r"""#### 1. Function Definition & State Initialization

**`def manual_title_case(s):`**
- `def` — declares the whitespace-preserving manual title-casing function.
- `manual_title_case(s)` — accepts arbitrary text `s` containing mixed casing, multiple spaces, leading/trailing spaces, tabs (`"\t"`), or newlines (`"\n"`); `:` opens the body.

**`result = []`**
- `result` — output character list used to accumulate transformed characters and exact original whitespace in O(1) amortized time per character.

**`new_word = True`**
- `new_word` — boolean flag initialized to `True` so the very first non-whitespace character encountered starts a word (even if preceded by leading spaces or tabs).

#### 2. Whitespace-Aware State-Machine Loop

**`for char in s:`**
- `for` / `in` — iterates over every character in `s` once; if `s` is empty (`""`), the loop performs zero iterations and `"".join([])` naturally returns `""`.

**`if char.isspace():`**
- `char.isspace()` — Python string method returning `True` for *any* Unicode whitespace character — space (`' '`), tab (`'\t'`), newline (`'\n'`), carriage return (`'\r'`), or form feed (`'\f'`) — generalizing past the brittle `char == ' '` check.

**`result.append(char)`**
- `result.append(char)` — appends the exact whitespace character (space, tab, or newline) without collapsing runs or altering formatting.

**`new_word = True`**
- `new_word = True` — keeps the flag armed across one or multiple consecutive whitespace characters so the first non-whitespace character after any gap is capitalized.

**`elif new_word:`**
- `elif new_word` — runs on the first non-whitespace character at the start of the string or immediately following any whitespace character.

**`result.append(char.upper())`**
- `char.upper()` — capitalizes the word-initial character.
- `result.append(...)` — appends the capitalized character to `result`.

**`new_word = False`**
- `new_word = False` — transitions state to inside-word so subsequent non-whitespace characters are lowercased.

**`else:`**
- `else` — runs for all interior characters of a word (`not char.isspace()` and `not new_word`).

**`result.append(char.lower())`**
- `char.lower()` — lowercases interior characters so mixed-case strings normalize consistently.
- `result.append(...)` — appends the lowercased character to `result`.

#### 3. String Assembly & DataFrame Application

**`return "".join(result)`**
- `"".join(result)` — concatenates every preserved whitespace and cased letter into one final string in O(N) time and returns it.

**`df["title_cased"] = df["string"].apply(manual_title_case)`**
- `df["string"].apply(manual_title_case)` — runs `manual_title_case` on each entry in `df["string"]`.
- `df["title_cased"] = ...` — stores the resulting `Series` in `df["title_cased"]`.

**`result = df`**
- `result` — assigns the updated DataFrame to `result`.

#### Putting It Together
For `"  spaces   everywhere  "`, the two leading spaces append unchanged while keeping `new_word = True`; `'s'` becomes `'S'` and `'paces'` lowercases; the three middle spaces each append and re-arm `new_word = True`; `'e'` becomes `'E'`, followed by `'verywhere'` and the two trailing spaces, producing `"  Spaces   Everywhere  "`. For `"\ttabs\nand spaces "`, `'\t'` and `'\n'` both match `.isspace()`, preserving them and capitalizing `'T'`, `'A'`, and `'S'` to yield `"\tTabs\nAnd Spaces "` alongside `"Hello World"` and `"Python"` in `result`.""",
                "follow_up_probes": [
                    "Built-in method limits: Why are we writing this manually instead of just using Python's built-in `.title()` method?",
                    "Space complexity: Can this be done with strictly O(1) extra space outside the returned string?"
                ]
            }
        ]
    }
