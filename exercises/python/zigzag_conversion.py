import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "ZigZag Conversion",
        "subtitle": "Loops, Arrays / Lists",
        "description": "The string 'PAYPALISHIRING' is written in a zigzag pattern on a given number of rows like this:\nP   A   H   N\nA P L S I I G\nY   I   R\nAnd then read line by line: 'PAHNAPLSIIGYIR'. Write the code that takes a string and makes this conversion given a number of rows.",
        "data": pd.DataFrame({
            "string": ["PAYPALISHIRING", "PAYPALISHIRING", "A"],
            "num_rows": [3, 4, 1]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Create an array of strings (or lists) to represent each row. Iterate through the string, appending characters to the current row. Use a boolean flag to track whether you are moving 'down' or 'up' the zigzag, changing direction when you hit the top or bottom row.",
        "hint_sql": "Not applicable",
        "solution_python": """
def convert_zigzag(s, numRows):
    if numRows == 1 or numRows >= len(s):
        return s
        
    # Initialize a list of strings for each row
    rows = ["" for _ in range(min(numRows, len(s)))]
    current_row = 0
    going_down = False
    
    for char in s:
        rows[current_row] += char
        
        # Change direction at boundaries
        if current_row == 0 or current_row == numRows - 1:
            going_down = not going_down
            
        current_row += 1 if going_down else -1
        
    return "".join(rows)

df["zigzag_result"] = df.apply(lambda row: convert_zigzag(row["string"], row["num_rows"]), axis=1)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "This approach simulates the ZigZag traversal directly. By keeping track of the current row and direction, we iterate through the sequence of characters exactly once. Time complexity is O(N) where N is the length of the string. Space complexity is O(N) because the result string and intermediate row array store no more than N total characters.",
        "big_o_explanation": "### ⏱️ Optimal Big O Notation\n**Time Complexity:** `O(N)` where N is the length of the string. We look at every character exactly one time.\n**Space Complexity:** `O(N)`. We build a string (or array of rows) that stores exactly N characters. The array containing the rows is limited to `min(numRows, N)` which scales at worst case exactly to `O(N)`.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Two-Row Alternation",
                "scenario": "To start, let's write a function that takes a string and distributes its characters alternately between two rows (like dealing cards into two hands), then combines them into a single string. Assume `numRows` is always exactly 2 for now.",
                "hint": "Create two string variables or a list of two empty strings. Iterate through the input string, appending characters to the first row, then the second row, then back to the first. You can use a toggle variable or `index % 2`.",
                "data": pd.DataFrame({
                    "string": ["HELLO", "WORLD", "PYTHON"],
                    "num_rows": [2, 2, 2]
                }),
                "evaluation_criteria": [
                    "Basic String iteration and string building",
                    "State toggling or modulo arithmetic"
                ],
                "solution_code": """\
def process_stage(s):
    rows = ["", ""]
    current = 0
    for char in s:
        rows[current] += char
        current = 1 - current
    return "".join(rows)

df["zigzag_result"] = df.apply(lambda row: process_stage(row["string"]), axis=1)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["HELLO", "WORLD", "PYTHON"],
                    "num_rows": [2, 2, 2],
                    "zigzag_result": ["HLOEL", "WRDOL", "PTOYHN"]
                }),
                "follow_up_probes": [
                    "What is the time and space complexity of your approach?",
                    "Can you write this using python slice notation `s[::2] + s[1::2]` instead of a loop?"
                ],
                "big_o_explanation": "#### Stage 1: Two-Row Alternation\n**Time Complexity:** `O(N)`. We iterate through the string once, performing constant `O(1)` string concatenation steps.\n**Space Complexity:** `O(N)`. We create two separate string buffers whose combined lengths equal the original string `N`.",
                "full_explanation": r"""#### 1. Helper Function: `process_stage`

**`def process_stage(s):`**
- `def` — declares the two-row alternating zigzag helper function.
- `process_stage(s)` — accepts a single input string `s` (assuming `numRows == 2` for this stage) and returns the reordered string; `:` opens the function body.

**`rows = ["", ""]`**
- `rows` — two-element list holding string accumulators for row `0` (even-indexed characters) and row `1` (odd-indexed characters).
- `["", ""]` — initializes both row buffers as empty strings so characters can be appended directly via `+=`.

**`current = 0`**
- `current` — integer row index pointer indicating which bucket in `rows` receives the next character.
- `= 0` — starts at row `0` so the first character (`s[0]`) lands in the top row.

**`for char in s:`**
- `for ... in` — traverses `s` sequentially from index `0` to `len(s) - 1`.
- `char` — holds the current character to deal into the active row; `:` opens the loop body.

**`rows[current] += char`**
- `rows[current]` — indexes into either row `0` or row `1` depending on the current toggle state.
- `+= char` — appends `char` to the end of the selected row string.

**`current = 1 - current`**
- `1 - current` — branchless arithmetic toggle that flips `0 -> 1` and `1 -> 0` on every iteration, guaranteeing strict alternation between the two rows without an `if`/`else` statement.
- `current = ...` — updates the active row index for the next character.

**`return "".join(rows)`**
- `"".join(rows)` — concatenates row `0` followed immediately by row `1` with an empty delimiter `""`, reading the two-row zigzag pattern line by line.
- `return` — returns the combined output string.

#### 2. Execution & Result Assembly

**`df["zigzag_result"] = df.apply(lambda row: process_stage(row["string"]), axis=1)`**
- `df.apply(..., axis=1)` — iterates row-by-row (`axis=1`) across `df`, passing each row as a Series to the callback.
- `lambda row: process_stage(row["string"])` — anonymous function extracting the `"string"` cell from each row and invoking `process_stage`.
- `df["zigzag_result"] = ...` — stores the transformed strings in a new `"zigzag_result"` column on `df`.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result` for verification.

#### Putting It Together
For `"HELLO"`, `current` alternates `0, 1, 0, 1, 0`, dealing `'H'`, `'L'`, `'O'` into `rows[0]` (`"HLO"`) and `'E'`, `'L'` into `rows[1]` (`"EL"`). `"".join(rows)` produces `"HLOEL"`. Applying the same alternation to `"WORLD"` gives `"WRD" + "OL" = "WRDOL"` and to `"PYTHON"` gives `"PTO" + "YHN" = "PTOYHN"`. These three strings populate `df["zigzag_result"]` in `result`."""
            },
            {
                "stage_number": 2,
                "title": "Full ZigZag Pattern",
                "scenario": "Now let's generalize this. Instead of strictly alternating between two rows, the characters should move down the rows until they hit `numRows`, then move diagonally up until they hit the first row, repeating this zigzag pattern.",
                "hint": "You'll need an array of strings `rows` of size `num_rows`. Keep track of the `current_row` and a boolean `going_down`. When you hit the top (0) or bottom (`numRows - 1`), reverse the direction.",
                "data": pd.DataFrame({
                    "string": ["PAYPALISHIRING", "PAYPALISHIRING", "PYTHON"],
                    "num_rows": [3, 4, 2]
                }),
                "evaluation_criteria": [
                    "Advanced state tracking (direction flag)",
                    "Boundary detection within an array",
                    "Extensibility of the previous logic"
                ],
                "solution_code": """\
def process_stage(s, numRows):
    rows = ["" for _ in range(numRows)]
    current_row = 0
    going_down = False
    
    for char in s:
        rows[current_row] += char
        if current_row == 0 or current_row == numRows - 1:
            going_down = not going_down
        current_row += 1 if going_down else -1
        
    return "".join(rows)

df["zigzag_result"] = df.apply(lambda row: process_stage(row["string"], row["num_rows"]), axis=1)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["PAYPALISHIRING", "PAYPALISHIRING", "PYTHON"],
                    "num_rows": [3, 4, 2],
                    "zigzag_result": ["PAHNAPLSIIGYIR", "PINALSIGYAHRPI", "PTOYHN"]
                }),
                "follow_up_probes": [
                    "Why is creating an array of strings better than evaluating the math behind the string indices?",
                    "What bug might happen if `numRows` is 1? Walk through your loop logic."
                ],
                "big_o_explanation": "#### Stage 2: Full ZigZag Pattern\n**Time Complexity:** `O(N)`. Still a single pass through the sequence of characters.\n**Space Complexity:** `O(N)`. We create an array of `numRows` elements, but collectively they only store `N` characters.",
                "full_explanation": r"""#### 1. Helper Function: `process_stage`

**`def process_stage(s, numRows):`**
- `def` — declares the general multi-row zigzag conversion function.
- `(s, numRows)` — accepts the source string `s` and target row count `numRows` (with `numRows >= 2` in this stage's dataset); `:` begins the function body.

**`rows = ["" for _ in range(numRows)]`**
- `range(numRows)` — generates `numRows` iterations to allocate one string slot per horizontal row.
- `["" for _ in ...]` — list comprehension creating `numRows` independent empty strings; `_` signals the loop index itself is unused.
- `rows = ...` — binds the array of row accumulators.

**`current_row = 0`**
- `current_row` — zero-based index tracking which row receives the next character in the zigzag sweep.
- `= 0` — starts at the top row (`rows[0]`).

**`going_down = False`**
- `going_down` — boolean direction flag (`True` means stepping downward `+1`; `False` means stepping diagonally upward `-1`).
- `= False` — intentionally initialized to `False` so that on the very first iteration (when `current_row == 0`), the boundary check flips it to `True` and moves downward cleanly from row `0` to row `1`.

**`for char in s:`**
- `for ... in` — scans every character in `s` once from left to right.
- `char` — current character placed onto the zigzag grid; `:` opens the loop body.

**`rows[current_row] += char`**
- `rows[current_row]` — selects the string accumulator for the active row.
- `+= char` — appends `char` to the right end of that row's string, preserving left-to-right column order within each row.

**`if current_row == 0 or current_row == numRows - 1:`**
- `current_row == 0` — detects hitting the top boundary of the zigzag.
- `or` — logical disjunction triggering whenever either vertical extreme is reached.
- `current_row == numRows - 1` — detects hitting the bottom boundary (the last valid index of `rows`).

**`going_down = not going_down`**
- `not going_down` — negates the boolean direction flag, reversing traversal from down to up at the bottom row and from up to down at the top row.
- `going_down = ...` — persists the reversed direction for subsequent steps.

**`current_row += 1 if going_down else -1`**
- `1 if going_down else -1` — conditional (ternary) expression evaluating to `+1` when moving down the vertical column and `-1` when climbing diagonally back up.
- `current_row += ...` — advances the row cursor by one step in the active direction.

**`return "".join(rows)`**
- `"".join(rows)` — stitches all `numRows` row strings together from top (`rows[0]`) to bottom (`rows[numRows - 1]`) with no separator.
- `return` — returns the final line-by-line zigzag string.

#### 2. Execution & Result Assembly

**`df["zigzag_result"] = df.apply(lambda row: process_stage(row["string"], row["num_rows"]), axis=1)`**
- `df.apply(..., axis=1)` — evaluates each row of `df` as a Series because the transformation depends on two columns (`"string"` and `"num_rows"`).
- `lambda row: process_stage(row["string"], row["num_rows"])` — passes both column values into `process_stage` for every row.
- `df["zigzag_result"] = ...` — stores the resulting strings in a new `"zigzag_result"` column.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result` for grading.

#### Putting It Together
For `"PAYPALISHIRING"` with `numRows = 3`, `current_row` walks `0 -> 1 -> 2 -> 1 -> 0 -> 1 -> 2 -> ...`, distributing characters into `rows = ["PAHN", "APLSIIG", "YIR"]` and joining them into `"PAHNAPLSIIGYIR"`. With `numRows = 4`, the path bounces between `0` and `3`, yielding `["PIN", "ALSIG", "YAHR", "PI"]` -> `"PINALSIGYAHRPI"`. For `"PYTHON"` with `numRows = 2`, it alternates `0, 1` to yield `"PTOYHN"`. All three populate `df["zigzag_result"]` in `result`."""
            },
            {
                "stage_number": 3,
                "title": "Handling Edge Cases",
                "scenario": "Your code works great for standard zigzag patterns, but what if `numRows` is 1? Or what if the input string is shorter than `numRows`? Update your logic to handle these edge cases robustly.",
                "hint": "If `numRows` is 1, the `current_row` becomes 0, and the direction changes back and forth, but it will try to increment/decrement out of bounds or get stuck. Add a guard clause early or prevent out of bounds when allocating `rows` array.",
                "data": pd.DataFrame({
                    "string": ["A", "AB", "PAYPALISHIRING", "X", "SHORT"],
                    "num_rows": [1, 1, 3, 5, 10]
                }),
                "evaluation_criteria": [
                    "Edge case identification and handling",
                    "Short-circuit early returns",
                    "Array memory optimization"
                ],
                "solution_code": """\
def process_stage(s, numRows):
    if numRows == 1 or numRows >= len(s):
        return s
        
    rows = ["" for _ in range(min(numRows, len(s)))]
    current_row = 0
    going_down = False
    
    for char in s:
        rows[current_row] += char
        if current_row == 0 or current_row == numRows - 1:
            going_down = not going_down
        current_row += 1 if going_down else -1
        
    return "".join(rows)

df["zigzag_result"] = df.apply(lambda row: process_stage(row["string"], row["num_rows"]), axis=1)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["A", "AB", "PAYPALISHIRING", "X", "SHORT"],
                    "num_rows": [1, 1, 3, 5, 10],
                    "zigzag_result": ["A", "AB", "PAHNAPLSIIGYIR", "X", "SHORT"]
                }),
                "follow_up_probes": [
                    "Why do we check `numRows >= len(s)` in the guard clause? What does it save us?",
                    "What is the final space and time complexity for the optimal solution?"
                ],
                "big_o_explanation": "#### Stage 3: Handling Edge Cases\n**Time Complexity:** `O(N)`. If a case gets caught early by the guard clause, it bypasses computation but does not fundamentally alter the worst-case `N` loop.\n**Space Complexity:** `O(N)`. The guard clauses efficiently prevent out of bounds memory allocation errors.",
                "full_explanation": r"""#### 1. Helper Function: `process_stage` & Boundary Guard

**`def process_stage(s, numRows):`**
- `def` — declares the edge-case-safe zigzag conversion function.
- `(s, numRows)` — accepts the input string `s` and requested row count `numRows`; `:` opens the function body.

**`if numRows == 1 or numRows >= len(s):`**
- `numRows == 1` — catches single-row inputs where `current_row == 0` and `current_row == numRows - 1` would both be `0`, causing `current_row += 1` to step to index `1` and crash with `IndexError` on `rows[1]`.
- `or` — short-circuit logical OR so either degenerate condition triggers the early exit.
- `numRows >= len(s)` — catches cases where there are at least as many rows as characters (e.g., `"SHORT"` with `numRows = 10`): every character would sit alone in its own row and rejoin into `s` unchanged, so skipping the loop avoids wasted allocations and iterations.

**`return s`**
- `return s` — returns the original string unchanged in `O(1)` time for single-row or short-string edge cases.

#### 2. Row Buffer & Direction State Initialization

**`rows = ["" for _ in range(min(numRows, len(s)))]`**
- `min(numRows, len(s))` — caps the number of allocated row buffers at `len(s)` as an extra defensive memory bound so oversized `numRows` values can never allocate empty rows beyond the string length.
- `["" for _ in range(...)]` — creates a list of independent empty string buffers, one per active row; `_` marks the loop counter as unused.
- `rows = ...` — stores the row accumulator list.

**`current_row = 0`**
- `current_row` — integer index pointing to the active row buffer.
- `= 0` — starts placement at the top row (`rows[0]`).

**`going_down = False`**
- `going_down` — boolean flag controlling vertical step direction (`True` for down, `False` for diagonally up).
- `= False` — starts `False` so that at `current_row == 0` on the first character, the boundary check toggles it to `True`, sending the next step to row `1`.

#### 3. ZigZag Traversal Loop & String Assembly

**`for char in s:`**
- `for ... in` — scans `s` character-by-character in a single `O(N)` pass.
- `char` — current character being appended to the zigzag layout; `:` opens the loop body.

**`rows[current_row] += char`**
- `rows[current_row]` — indexes the string buffer for the current row.
- `+= char` — appends `char` to that row in left-to-right order.

**`if current_row == 0 or current_row == numRows - 1:`**
- `current_row == 0` — detects reaching the top row boundary.
- `current_row == numRows - 1` — detects reaching the bottom row boundary.
- `or` — triggers a direction reversal at either extreme.

**`going_down = not going_down`**
- `not going_down` — flips the boolean flag so movement bounces back inside `[0, numRows - 1]`.
- `going_down = ...` — updates the direction state.

**`current_row += 1 if going_down else -1`**
- `1 if going_down else -1` — ternary step expression returning `+1` while descending and `-1` while ascending diagonally.
- `current_row += ...` — shifts the row pointer to the next row for the upcoming character.

**`return "".join(rows)`**
- `"".join(rows)` — concatenates all row strings sequentially from row `0` down to row `numRows - 1` with no separator.
- `return` — returns the assembled zigzag conversion string.

#### 4. Execution & Result Assembly

**`df["zigzag_result"] = df.apply(lambda row: process_stage(row["string"], row["num_rows"]), axis=1)`**
- `df.apply(..., axis=1)` — applies the row-wise function across every row of `df` so both `"string"` and `"num_rows"` are accessible together.
- `lambda row: process_stage(row["string"], row["num_rows"])` — feeds each row's string and row count into `process_stage`.
- `df["zigzag_result"] = ...` — writes the results into a new `"zigzag_result"` column.

**`result = df`**
- `result = df` — assigns the finished DataFrame to `result`.

#### Putting It Together
`"A"` (`num_rows = 1`) and `"AB"` (`num_rows = 1`) hit `numRows == 1` and immediately return `"A"` and `"AB"` without crashing. `"X"` (`num_rows = 5`) and `"SHORT"` (`num_rows = 10`) hit `numRows >= len(s)` and return `"X"` and `"SHORT"` in `O(1)` time without allocating 5 or 10 row buffers. `"PAYPALISHIRING"` (`num_rows = 3`) bypasses the guard, traverses `rows` as `["PAHN", "APLSIIG", "YIR"]`, and joins into `"PAHNAPLSIIGYIR"`. The column `["A", "AB", "PAHNAPLSIIGYIR", "X", "SHORT"]` is stored in `df["zigzag_result"]` and assigned to `result`."""
            }
        ]
    }
