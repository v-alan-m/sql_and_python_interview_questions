import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['python', 'pandas', 'strings', 'hash-maps', 'stacks', 'recursion', 'arrays'],
        "title": "Valid Parentheses",
        "subtitle": "Stacks, Recursion, Loops, Arrays / Lists, Hash Maps / Dictionaries",
        "description": "Given a string containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid. Open brackets must be closed by the same type of brackets, and they must be closed in the correct order.",
        "data": pd.DataFrame({
            "string": ["()", "()[]{}", "(]", "([)]", "{[]}"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Use a Stack data structure (a Python list works perfectly using `.append()` and `.pop()`). When you see an opening bracket, push it to the stack. When you see a closing bracket, pop from the stack and ensure they form a matching pair.",
        "hint_sql": "Not applicable",
        "solution_python": """
def is_valid_parentheses(s):
    stack = []
    # Mapping of closing brackets to their corresponding opening brackets
    mapping = {")": "(", "}": "{", "]": "["}
    
    for char in s:
        if char in mapping.values():
            # If it's an opening bracket, push to stack
            stack.append(char)
        elif char in mapping.keys():
            # If it's a closing bracket
            if not stack:
                return False
            top_element = stack.pop()
            if mapping[char] != top_element:
                return False
        else:
            # Ignore non-bracket characters if any exist
            continue
            
    # Stack must be empty at the end for it to be valid
    return len(stack) == 0

df["is_valid"] = df["string"].apply(is_valid_parentheses)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "This is the classic Stack algorithmic problem. Because we process each character exactly once and stack operations (append/pop) are O(1), the time complexity is strictly linear O(N). Space complexity is O(N) in the worst case where the string is composed entirely of opening brackets e.g. '((((((', leading to all characters being pushed to the stack.",
        "big_o_explanation": "### ⏱️ Optimal Big O Notation\n**Time Complexity:** `O(N)` where N is the length of the string. We process each character in the string exactly once. Stack push and pop operations are `O(1)`.\n**Space Complexity:** `O(N)`. In the worst-case scenario (e.g., all opening brackets like `((((((( `), we will push every single character onto the stack, resulting in space proportional to the input size.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Single Bracket Type (Counter Approach)",
                "scenario": "You receive a DataFrame with a column 'string' containing strings composed only of '(' and ')'. Determine if each string has valid matching parentheses. Add a column 'is_valid' with True or False.",
                "hint": "With only one bracket type, you don't need a full stack. A simple counter that increments on '(' and decrements on ')' is sufficient. If the counter ever goes negative, the string is invalid. If it ends at zero, it's valid.",
                "data": pd.DataFrame({
                    "string": ["()", "(())", ")(", "(()"]
                }),
                "evaluation_criteria": [
                    "Can the candidate identify that a single bracket type can be solved with a counter?",
                    "Correct use of .apply() to add a new column.",
                    "Handling the 'goes negative' early-exit case — ')(' is invalid even though counts balance."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["()", "(())", ")(", "(()"]})

def is_valid_parentheses(s):
    count = 0
    for char in s:
        if char == '(':
            count += 1
        elif char == ')':
            count -= 1
        if count < 0:
            return False
    return count == 0

df["is_valid"] = df["string"].apply(is_valid_parentheses)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["()", "(())", ")(", "(()"],
                    "is_valid": [True, True, False, False]
                }),
                "follow_up_probes": [
                    "Why does ')(' fail even though it has equal numbers of '(' and ')'? → The closing bracket appears before any opening bracket, so count goes to -1.",
                    "What is the time and space complexity? → O(N) time, O(1) space — no stack needed.",
                    "Why is a counter sufficient here but won't work when we add more bracket types?"
                ],
                "big_o_explanation": "#### Stage 1: Single Bracket Type (Counter Approach)\n**Time Complexity:** `O(N)`. We iterate over the characters of the string a single time, performing `O(1)` arithmetic operations inside the loop.\n**Space Complexity:** `O(1)`. We only use a single integer counter variable, regardless of the size of the input string.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — loads the external `pandas` library into the module namespace so tabular operations are available.
- `as pd` — binds `pandas` to the standard alias `pd` used when constructing the input `DataFrame`.

**`df = pd.DataFrame({"string": ["()", "(())", ")(", "(()"]})`**
- `pd.DataFrame(...)` — instantiates a tabular DataFrame from a column-oriented dictionary.
- `{"string": ["()", "(())", ")(", "(()"]}` — creates a single column named `"string"` containing four single-bracket-type test cases: valid simple, valid nested, invalid inverted order, and invalid unclosed opener.
- `df = ...` — stores the DataFrame for row-wise validation.

#### 2. Helper Function: `is_valid_parentheses`

**`def is_valid_parentheses(s):`**
- `def` — declares a reusable validation function.
- `is_valid_parentheses` — predicate-style snake_case name signaling a boolean (`True`/`False`) return value.
- `(s)` — single string parameter representing one row's bracket sequence; `:` opens the indented function body.

**`count = 0`**
- `count` — integer balance accumulator tracking how many opening `'('` brackets are currently unmatched.
- `= 0` — starts at zero open brackets before scanning the string; avoids allocating a stack list because only one bracket type exists.

**`for char in s:`**
- `for ... in` — iterates left-to-right across every character in `s` in sequence order.
- `char` — single-character string bound on each iteration, enabling order-sensitive nesting checks; `:` opens the loop body.

**`if char == '(':`**
- `if` — checks whether the current character opens a new parenthesis pair.
- `char == '('` — exact equality comparison against the opening bracket literal `'('`.

**`count += 1`**
- `+= 1` — increments the unmatched-opener balance by one, recording that a matching `')'` is now required later in the string.

**`elif char == ')':`**
- `elif` — mutually exclusive branch evaluated only when `char` was not `'('`.
- `char == ')'` — detects a closing parenthesis that must pair with a previously opened `'('`.

**`count -= 1`**
- `-= 1` — decrements the unmatched-opener balance by one, closing the most recent open parenthesis.

**`if count < 0:`**
- `if` — critical ordering guard evaluated after every character update.
- `count < 0` — detects when a closing `')'` appears without any preceding unmatched `'('` (such as `")("`), which can never be repaired by later opening brackets.

**`return False`**
- `return False` — short-circuits immediately on negative balance, preventing inverted pairs like `")("` from falsely ending at `count == 0`.

**`return count == 0`**
- `return` — exits the function once all characters in `s` have been scanned.
- `count == 0` — evaluates to `True` only when every `'('` was closed (no leftover unclosed openers like `"(()"`), and `False` otherwise.

#### 3. Execution & Result Assembly

**`df["is_valid"] = df["string"].apply(is_valid_parentheses)`**
- `df["string"]` — selects the `"string"` Series from `df`.
- `.apply(is_valid_parentheses)` — invokes `is_valid_parentheses(s)` once per cell and collects the boolean return values into an aligned Series.
- `df["is_valid"] = ...` — attaches those boolean outcomes as a new `"is_valid"` column on `df`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame (containing both `"string"` and `"is_valid"`) to `result`, the variable expected by the grading harness.

#### Putting It Together
Each entry in `df["string"]` passes through `is_valid_parentheses()`. For `"(())"`, `count` moves `0 -> 1 -> 2 -> 1 -> 0` and returns `True`. For `")("`, the first `')'` drops `count` to `-1`, triggering `if count < 0:` to return `False` immediately. For `"(()"`, `count` ends at `1`, so `count == 0` returns `False`. The resulting Series `[True, True, False, False]` is stored in `df["is_valid"]` and assigned to `result`."""
            },
            {
                "stage_number": 2,
                "title": "Mixed Bracket Types (Stack + Mapping)",
                "scenario": "Now the strings can contain three bracket types: '()', '{}', and '[]'. A simple counter won't work anymore because '([)]' has balanced counts of each type but is not valid — the nesting order matters. Update your solution to handle all three types.",
                "hint": "Use a stack (Python list). Push opening brackets. When you see a closing bracket, pop from the stack and check that it matches. A dictionary mapping closing → opening brackets keeps this clean.",
                "data": pd.DataFrame({
                    "string": ["()", "()[]{}", "(]", "([)]", "{[]}"]
                }),
                "evaluation_criteria": [
                    "Transition from counter to stack-based approach.",
                    "Using a mapping dictionary for bracket pairs.",
                    "Handling the mismatch case ('(]') and interleaving case ('([)]')."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["()", "()[]{}", "(]", "([)]", "{[]}"]})

def is_valid_parentheses(s):
    stack = []
    mapping = {")": "(", "}": "{", "]": "["}

    for char in s:
        if char in mapping.values():
            stack.append(char)
        elif char in mapping:
            if not stack:
                return False
            if stack.pop() != mapping[char]:
                return False

    return len(stack) == 0

df["is_valid"] = df["string"].apply(is_valid_parentheses)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["()", "()[]{}", "(]", "([)]", "{[]}"],
                    "is_valid": [True, True, False, False, True]
                }),
                "follow_up_probes": [
                    "Walk through '([)]' step by step with the stack. → Push '(', push '[', see ')' → pop '[' → '[' ≠ '(' → return False.",
                    "Why is a dictionary the right data structure for the mapping? → O(1) lookup, clean code, easy to extend.",
                    "How much code changed from Stage 1? → The counter was replaced with a stack and mapping. The iteration structure stayed the same."
                ],
                "big_o_explanation": "#### Stage 2: Mixed Bracket Types (Stack + Mapping)\n**Time Complexity:** `O(N)`. We evaluate each character in the string once. Dictionary lookups and stack `append`/`pop` operations all execute in `O(1)` average time.\n**Space Complexity:** `O(N)`. We initialize a stack that can grow up to the length of the string `N` in the worst-case if the string contains only opening brackets.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — loads the `pandas` library for DataFrame construction and column-wise transformations.
- `as pd` — aliases `pandas` to `pd`.

**`df = pd.DataFrame({"string": ["()", "()[]{}", "(]", "([)]", "{[]}"]})`**
- `pd.DataFrame(...)` — builds a DataFrame with one column, `"string"`.
- `["()", "()[]{}", "(]", "([)]", "{[]}"]` — exercises multi-type brackets: single pair, sequential pairs, mismatched type (`"(]"`), interleaved invalid nesting (`"([)]"`), and valid nested pairs (`"{[]}"`).
- `df = ...` — binds the table to `df`.

#### 2. Helper Function: `is_valid_parentheses`

**`def is_valid_parentheses(s):`**
- `def` — declares the bracket-validation function.
- `is_valid_parentheses(s)` — accepts a single bracket string `s` and returns a boolean indicating structural validity; `:` opens the function body.

**`stack = []`**
- `stack` — Last-In, First-Out (LIFO) Python list storing unmatched opening brackets in the exact order they appeared.
- `= []` — initializes an empty stack; necessary because multiple bracket types require remembering *which* opener was opened most recently, not just a count.

**`mapping = {")": "(", "}": "{", "]": "["}`**
- `mapping` — dictionary mapping each closing bracket key (`")"`, `"}"`, `"]"`) to its required matching opening bracket value (`"("`, `"{"`, `"["`).
- Closing-to-opening direction allows `O(1)` lookup of the expected opener whenever a closing bracket is encountered.

**`for char in s:`**
- `for ... in` — scans `s` left-to-right one character at a time.
- `char` — holds the current bracket character; `:` opens the loop body.

**`if char in mapping.values():`**
- `if` — tests whether `char` is an opening bracket.
- `mapping.values()` — dynamic view containing `"("`, `"{"`, and `"["`.
- `char in ...` — membership test matching any of the three valid opening brackets.

**`stack.append(char)`**
- `.append(char)` — pushes the opening bracket onto the top (right end) of `stack` in `O(1)` amortized time, marking it as the innermost pending bracket that must close first.

**`elif char in mapping:`**
- `elif` — evaluated only if `char` was not an opening bracket.
- `char in mapping` — `O(1)` hash-table key lookup testing whether `char` is a closing bracket (`")"`, `"}"`, or `"]"`).

**`if not stack:`**
- `if not stack` — truthiness guard checking whether `stack` is empty (`len(stack) == 0`).
- Prevents `IndexError` on `.pop()` and immediately flags an unmatched closing bracket that appeared with no open bracket waiting.

**`return False`**
- `return False` — exits immediately because a stray closing bracket makes the entire string invalid.

**`if stack.pop() != mapping[char]:`**
- `stack.pop()` — removes and returns the most recently pushed opening bracket from the top of `stack` in `O(1)` time.
- `mapping[char]` — fetches the exact opening bracket required to match the current closer `char`.
- `!=` — detects type or nesting-order mismatches (e.g., popping `'['` when `char` is `')'` in `"([)]"`).

**`return False`**
- `return False` — short-circuits immediately when the popped opener does not match the closing bracket.

**`return len(stack) == 0`**
- `len(stack) == 0` — verifies that every opening bracket pushed during the loop was matched and popped; returns `True` if the stack is empty and `False` if any unclosed openers remain.

#### 3. Execution & Result Assembly

**`df["is_valid"] = df["string"].apply(is_valid_parentheses)`**
- `df["string"].apply(is_valid_parentheses)` — runs `is_valid_parentheses` on every row of the `"string"` column.
- `df["is_valid"] = ...` — stores the resulting boolean Series in a new `"is_valid"` column.

**`result = df`**
- `result = df` — exposes the completed DataFrame to the evaluation harness.

#### Putting It Together
For `"([)]"`, `'('` and `'['` push onto `stack` (`['(', '[']`); when `')'` arrives, `stack.pop()` returns `'['`, which does not equal `mapping[")"]` (`'('`), returning `False`. For `"{[]}"`, `'{'` then `'['` push; `']'` pops `'['` (match), `'}'` pops `'{'` (match), and `len(stack) == 0` returns `True`. Applying this across all five rows populates `df["is_valid"]` as `[True, True, False, False, True]` in `result`."""
            },
            {
                "stage_number": 3,
                "title": "Deep Nesting, Empty Strings & Edge Cases",
                "scenario": "The data now includes edge cases: empty strings (which are considered valid), deeply nested brackets, strings with only opening brackets, strings with only closing brackets, and single-character strings. Ensure your solution handles all of these robustly without special-casing.",
                "hint": "If your stack-based solution from Stage 2 is written cleanly, it should already handle most of these edge cases naturally. An empty string means zero iterations → empty stack → valid. A single closer means the stack is empty at pop time → invalid.",
                "data": pd.DataFrame({
                    "string": ["", "{[()]}", "(((", ")))", "{[({[()]})]()}", "]"]
                }),
                "evaluation_criteria": [
                    "Empty string handling — does the code crash or return True correctly?",
                    "Deeply nested valid brackets — the stack grows and unwinds correctly.",
                    "Only-openers and only-closers — testing both failure modes.",
                    "Single closing bracket — the 'not stack' guard triggers immediately.",
                    "Code stability — zero changes needed from Stage 2 for a well-written solution."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["", "{[()]}", "(((", ")))", "{[({[()]})]()}", "]"]})

def is_valid_parentheses(s):
    stack = []
    mapping = {")": "(", "}": "{", "]": "["}

    for char in s:
        if char in mapping.values():
            stack.append(char)
        elif char in mapping:
            if not stack:
                return False
            if stack.pop() != mapping[char]:
                return False

    return len(stack) == 0

df["is_valid"] = df["string"].apply(is_valid_parentheses)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["", "{[()]}", "(((", ")))", "{[({[()]})]()}", "]"],
                    "is_valid": [True, True, False, False, True, False]
                }),
                "follow_up_probes": [
                    "How many lines of code did you change from Stage 2? → Ideally zero. A well-designed stack solution handles all these cases inherently.",
                    "What is the worst-case space complexity? → O(N) when the entire string is opening brackets, e.g., '((((('.",
                    "Could you solve this with recursion instead of a stack? What are the trade-offs? → Yes, but recursion adds call-stack overhead and risks stack overflow on deeply nested inputs."
                ],
                "big_o_explanation": "#### Stage 3: Deep Nesting, Empty Strings & Edge Cases\n**Time Complexity:** `O(N)`. The operations within the loop remain identical to Stage 2 (`O(1)` operations per character).\n**Space Complexity:** `O(N)`. Deep nesting will cause the stack to grow relative to the depth of the nesting, which in the worst-case can be proportional to `N`.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — brings `pandas` into scope for constructing and updating the DataFrame.
- `as pd` — assigns the conventional short alias `pd`.

**`df = pd.DataFrame({"string": ["", "{[()]}", "(((", ")))", "{[({[()]})]()}", "]"]})`**
- `pd.DataFrame(...)` — creates a single-column DataFrame under key `"string"`.
- `["", "{[()]}", "(((", ")))", "{[({[()]})]()}", "]"]` — stress-tests boundary inputs: empty string `""`, clean nesting, opener-only `"((("`, closer-only `")))"`, deep mixed nesting `"{[({[()]})]()}"`, and single unmatched closer `"]"`.
- `df = ...` — stores the dataset for validation.

#### 2. Helper Function: `is_valid_parentheses`

**`def is_valid_parentheses(s):`**
- `def` — defines a reusable validation function.
- `is_valid_parentheses(s)` — accepts a single bracket string `s` (including `""`) and returns a boolean validity verdict; `:` opens the indented block.

**`stack = []`**
- `stack` — Python list operated as a LIFO stack tracking all currently open, unmatched brackets.
- `= []` — starts empty so that an empty input string `""` skips the loop and naturally evaluates as valid.

**`mapping = {")": "(", "}": "{", "]": "["}`**
- `mapping` — dictionary mapping each closing bracket character to its corresponding opening bracket.
- Enables `O(1)` lookup of the required opener on every closing bracket without repetitive `if`/`elif` chains.

**`for char in s:`**
- `for ... in` — iterates character-by-character from left to right across `s`; performs zero iterations when `s` is `""`.
- `char` — holds the current character being inspected; `:` starts the loop body.

**`if char in mapping.values():`**
- `if` — branches when the current character is an opening bracket.
- `mapping.values()` — view exposing `"("`, `"{"`, and `"["`.
- `char in ...` — checks membership among the three valid openers.

**`stack.append(char)`**
- `.append(char)` — pushes the opener onto the top of `stack` in `O(1)` amortized time; for deep nesting like `"{[({[()]})]()}"`, the stack grows proportionally to nesting depth and unwinds cleanly on matching closers.

**`elif char in mapping:`**
- `elif` — executes when `char` is not an opener.
- `char in mapping` — `O(1)` dictionary key lookup matching closing brackets (`")"`, `"}"`, `"]"`).

**`if not stack:`**
- `if not stack` — checks if `stack` is empty before popping.
- Crucial for closer-only inputs (`")))"`) and single-character closers (`"]"`): avoids `IndexError` from `.pop()` on an empty list and rejects the string immediately.

**`return False`**
- `return False` — terminates immediately because a closing bracket arrived with no matching opener on the stack.

**`if stack.pop() != mapping[char]:`**
- `stack.pop()` — pops and returns the top-most (innermost) opening bracket from `stack` in `O(1)` time.
- `mapping[char]` — retrieves the opening bracket that `char` is allowed to close.
- `!=` — verifies exact bracket-type pairing; any mismatch triggers immediate failure.

**`return False`**
- `return False` — exits immediately on a bracket-type mismatch.

**`return len(stack) == 0`**
- `len(stack) == 0` — final completeness check after the loop finishes.
- Returns `True` for `""` (never pushed anything) and fully unwound deep nesting, while returning `False` for opener-only strings like `"((("` whose stack still holds 3 unclosed `'('` characters.

#### 3. Execution & Result Assembly

**`df["is_valid"] = df["string"].apply(is_valid_parentheses)`**
- `df["string"].apply(is_valid_parentheses)` — applies the stack validator to every string in the `"string"` column.
- `df["is_valid"] = ...` — creates the boolean output column `"is_valid"`.

**`result = df`**
- `result = df` — assigns the final DataFrame to `result` for output verification.

#### Putting It Together
For `""`, the loop runs 0 times and `len(stack) == 0` returns `True`. For `"((("`, three `'('` characters remain on `stack`, so `len(stack) == 0` returns `False`. For `"]"` and `")))"`, `if not stack:` triggers on the first character and returns `False`. For `"{[({[()]})]()}"`, `stack` peaks at depth 6 (`['{', '[', '(', '{', '[', '(']`), unwinds completely, processes `"()"`, and closes `'}'` to finish empty (`True`). The resulting `df["is_valid"]` column `[True, True, False, False, True, False]` is returned in `result`."""
            },
            {
                "stage_number": 4,
                "title": "Non-Bracket Characters Interspersed",
                "scenario": "The input strings now contain non-bracket characters mixed in (e.g., letters, digits, spaces). Your solution should ignore any character that isn't one of the six bracket characters and only validate the bracket structure. This simulates validating bracket balance in real code snippets.",
                "hint": "Add a 'continue' or 'else' branch for characters that are neither openers nor closers. If your Stage 2/3 solution already uses 'elif' for closers, simply adding an 'else: continue' will skip non-bracket characters.",
                "data": pd.DataFrame({
                    "string": ["(a + b)", "func({x: [1, 2]})", "if (a > b] { go }", "123", "", "{arr[i] = (x + y)}"]
                }),
                "evaluation_criteria": [
                    "Ability to filter out irrelevant characters in a character-by-character scan.",
                    "Minimal code changes from Stage 3 — just an else: continue clause.",
                    "Robustness against strings with no brackets at all (should return True).",
                    "Mixed bracket types + non-bracket characters simultaneously."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["(a + b)", "func({x: [1, 2]})", "if (a > b] { go }", "123", "", "{arr[i] = (x + y)}"]})

def is_valid_parentheses(s):
    stack = []
    mapping = {")": "(", "}": "{", "]": "["}

    for char in s:
        if char in mapping.values():
            stack.append(char)
        elif char in mapping:
            if not stack:
                return False
            if stack.pop() != mapping[char]:
                return False
        else:
            continue

    return len(stack) == 0

df["is_valid"] = df["string"].apply(is_valid_parentheses)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["(a + b)", "func({x: [1, 2]})", "if (a > b] { go }", "123", "", "{arr[i] = (x + y)}"],
                    "is_valid": [True, True, False, True, True, True]
                }),
                "follow_up_probes": [
                    "How much code changed from Stage 3? → Only one line: else: continue. Core logic is identical.",
                    "In a real-world linter or code formatter, what additional considerations would you need? → String literals, comments, and escaped characters should be excluded from bracket matching.",
                    "Could you solve this problem without a stack using regex? → You could use iterative regex substitution (remove innermost valid pairs until none remain), but it's O(N²) vs O(N) with a stack."
                ],
                "big_o_explanation": "#### Stage 4: Non-Bracket Characters Interspersed\n**Time Complexity:** `O(N)`. We still just process each character exactly once. The only difference is skipping characters via an `else: continue` statement, which is an `O(1)` operation.\n**Space Complexity:** `O(m)` where `m` is strictly the number of opening brackets. Non-bracket characters are not added to the stack, so the space complexity relies solely on the depth of the bracket nesting.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — loads `pandas` for DataFrame creation and row-wise transformation.
- `as pd` — binds `pandas` to its standard alias `pd`.

**`df = pd.DataFrame({"string": ["(a + b)", "func({x: [1, 2]})", "if (a > b] { go }", "123", "", "{arr[i] = (x + y)}"]})`**
- `pd.DataFrame(...)` — builds a DataFrame with column `"string"` holding code-like expressions and non-bracket text.
- Includes valid expressions (`"(a + b)"`, `"func({x: [1, 2]})"`, `"{arr[i] = (x + y)}"`), a mismatched bracket inside code (`"if (a > b] { go }"`), digits-only (`"123"`), and an empty string (`""`).
- `df = ...` — stores the DataFrame for validation.

#### 2. Helper Function: `is_valid_parentheses`

**`def is_valid_parentheses(s):`**
- `def` — declares the bracket-checking function.
- `is_valid_parentheses(s)` — accepts a string `s` that may mix brackets with letters, digits, operators, and whitespace; `:` begins the function body.

**`stack = []`**
- `stack` — LIFO list storing only unmatched opening brackets; non-bracket characters are never pushed, keeping space proportional to bracket nesting depth rather than total string length.
- `= []` — initializes an empty stack.

**`mapping = {")": "(", "}": "{", "]": "["}`**
- `mapping` — dictionary mapping each closing bracket (`")"`, `"}"`, `"]"`) to its matching opening bracket (`"("`, `"{"`, `"["`).
- Serves double duty: its values define recognized openers, and its keys define recognized closers for `O(1)` lookup.

**`for char in s:`**
- `for ... in` — scans every character in `s` sequentially from left to right.
- `char` — binds each individual character (bracket or non-bracket); `:` opens the loop block.

**`if char in mapping.values():`**
- `if` — checks whether `char` is one of the three opening brackets (`"("`, `"{"`, `"["`).
- `mapping.values()` — view of opening brackets stored as dictionary values.

**`stack.append(char)`**
- `.append(char)` — pushes the opening bracket onto the top of `stack` in `O(1)` amortized time.

**`elif char in mapping:`**
- `elif` — evaluated when `char` is not an opening bracket.
- `char in mapping` — `O(1)` key lookup checking whether `char` is one of the three closing brackets (`")"`, `"}"`, `"]"`).

**`if not stack:`**
- `if not stack` — guards against popping from an empty list when a closing bracket has no preceding opener.

**`return False`**
- `return False` — immediately rejects the string on an unmatched closing bracket.

**`if stack.pop() != mapping[char]:`**
- `stack.pop()` — removes and returns the most recently opened bracket from the top of `stack`.
- `mapping[char]` — looks up the opener required to close `char`.
- `!=` — detects mismatched pairs even when separated by arbitrary code characters (such as `'('` followed by `a > b` and then `']'`).

**`return False`**
- `return False` — short-circuits immediately when the popped opener does not match `char`.

**`else:`**
- `else:` — catch-all branch matching any character that is neither an opening nor a closing bracket (letters, digits, spaces, colons, operators).

**`continue`**
- `continue` — explicitly skips the current non-bracket character and advances immediately to the next character in `s`, documenting the ignore-non-brackets intent cleanly.

**`return len(stack) == 0`**
- `len(stack) == 0` — returns `True` if every opening bracket was matched and closed (including strings with zero brackets such as `"123"` or `""`), and `False` if any opener remains unclosed.

#### 3. Execution & Result Assembly

**`df["is_valid"] = df["string"].apply(is_valid_parentheses)`**
- `df["string"].apply(is_valid_parentheses)` — runs the validator over every string in `df["string"]`.
- `df["is_valid"] = ...` — writes the resulting boolean Series to the new `"is_valid"` column.

**`result = df`**
- `result = df` — binds the final DataFrame to `result` for automated verification.

#### Putting It Together
For `"func({x: [1, 2]})"`, letters, spaces, digits, and punctuation hit `else: continue`, while brackets push and pop cleanly (`['(', '{', '[']` -> `[]`), returning `True`. For `"if (a > b] { go }"`, `'('` is pushed, `a > b` is skipped, and `']'` pops `'('` which does not equal `mapping["]"]` (`'['`), returning `False`. For `"123"`, every character hits `continue`, leaving `stack` empty and returning `True`. The resulting `df["is_valid"]` values `[True, True, False, True, True, True]` are stored in `result`."""
            }
        ]
    }
