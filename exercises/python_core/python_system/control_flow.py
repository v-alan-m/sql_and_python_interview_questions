import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'control-flow'],
        "title": "Control Flow and State Tracking",
        "subtitle": "control-flow",
        "description": "Consider the following Python code:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """def calculate_total_score(scores):
    total = 0
    for score in scores:
        if score % 2 == 0:
            total += score * 2
        else:
            total += score
    return total

student_scores = [10, 15, 20, 25, 30]
result = calculate_total_score(student_scores)
print(result)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Walk through the loop, noting the total when each score (even vs. odd) is processed.",
        "solution_python": 'result = 160',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question ensures you can mentally trace conditional logic within iterative loops, a fundamental debugging skill.\n\n* **Even Numbers Handling:** The `if score % 2 == 0` check targets 10, 20, and 30. These are doubled before adding to the total: `(10 * 2) + (20 * 2) + (30 * 2) = 20 + 40 + 60 = 120`.\n* **Odd Numbers Handling:** The `else` block targets 15 and 25. These are added directly: `15 + 25 = 40`.\n* **Final Calculation:** Combining both logic branches gives the result: `120 + 40 = 160`.\n\nWhile simple, recognizing patterns like modulo arithmetic and accumulating state is central to almost all algorithms.",
        "big_o_explanation": "O(n) - We perform a constant time O(1) mathematical operation for each element in the input list.",
        "mcq_questions": [
             {
                 "question": "What will be the output of the following Python code?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "145", "is_correct": False},
                     {"label": "B", "text": "160", "is_correct": True},
                     {"label": "C", "text": "155", "is_correct": False},
                     {"label": "D", "text": "165", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** The loop doubles even scores (`10`, `20`, `30` -> `20 + 40 + 60 = 120`) via `score % 2 == 0` and adds odd scores (`15`, `25` -> `40`) unchanged, yielding `120 + 40 = 160`.
- **A — Wrong:** `145` is 15 short of `160`, as if the odd score `15` were dropped instead of added in the `else` branch.
- **C — Wrong:** `155` undercounts the accumulated sum by `5` due to an arithmetic slip while tracking the running `total`.
- **D — Wrong:** `165` overcounts the accumulated sum by `5`, since neither branch adds any extra constant offset."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the following Python code:",
                "hint": "Walk through the loop, noting the total when each score (even vs. odd) is processed.",
                "data": """def calculate_total_score(scores):
    total = 0
    for score in scores:
        if score % 2 == 0:
            total += score * 2
        else:
            total += score
    return total

student_scores = [10, 15, 20, 25, 30]
result = calculate_total_score(student_scores)
print(result)""",
                "hide_data": False,
                "evaluation_criteria": ["Ability to mentally trace code execution", "Understanding of modulo operator"],
                "solution_code": 'result = 160',
                "expected_output": 160,
                "big_o_explanation": "O(n) - Single loop over the elements.",
                "full_explanation": r"""#### 1. Function Definition & Accumulator Setup

**`def calculate_total_score(scores):`**
- `def` — defines a reusable function encapsulating the weighted scoring logic.
- `calculate_total_score` — snake_case identifier describing the aggregated return value.
- `(scores)` — single parameter accepting an iterable of numeric scores (here the list `[10, 15, 20, 25, 30]`).

**`total = 0`**
- `total = 0` — initializes an integer accumulator to `0` before iteration begins so incremental `+=` updates start from a clean additive identity (and an empty input list safely returns `0`).

#### 2. Parity-Based Conditional Loop

**`for score in scores:`**
- `for ... in` — sequentially binds each element of `scores` (`10`, `15`, `20`, `25`, `30`) to the loop variable `score` in O(n) time.

**`if score % 2 == 0:`**
- `if` — opens the branch handling even numbers.
- `score % 2` — modulo operator returning the remainder of dividing `score` by `2` (`0` for even integers, `1` for odd integers).
- `== 0` — equality check evaluating to `True` for `10`, `20`, and `30`, and `False` for `15` and `25`.

**`total += score * 2`**
- `score * 2` — doubles the even score (`20`, `40`, `60`) before accumulation; multiplication binds tighter than `+=`.
- `total +=` — adds the doubled value into the running accumulator `total`.

**`else:`**
- `else:` — catches every score where `score % 2 == 0` was `False` (all odd scores: `15` and `25`).

**`total += score`**
- Adds the odd score unmodified (`15`, then `25`) to `total`.

**`return total`**
- `return total` — exits `calculate_total_score` after all elements have been visited and returns the final accumulated integer (`160`).

#### 3. Input Data, Invocation & Output

**`student_scores = [10, 15, 20, 25, 30]`**
- Binds a five-element list literal containing three even numbers (`10`, `20`, `30`) and two odd numbers (`15`, `25`).

**`result = calculate_total_score(student_scores)`**
- Calls `calculate_total_score` with `student_scores` and stores the returned integer `160` in `result`.

**`print(result)`**
- Writes `160` to standard output.

#### Option-by-Option Breakdown
- **A (`145`) — Wrong:** Undercounts by `15`, which matches mistakenly skipping `15` instead of executing the `else` branch.
- **B (`160`) — Correct:** Even scores contribute `20 + 40 + 60 = 120` and odd scores contribute `15 + 25 = 40`, summing to `120 + 40 = 160`.
- **C (`155`) — Wrong:** Off by `-5` from the true sum `160`.
- **D (`165`) — Wrong:** Off by `+5` from the true sum `160`.

#### Putting It Together
Starting with `total = 0` over `[10, 15, 20, 25, 30]`:
- `10` is even -> `total = 0 + (10 * 2) = 20`
- `15` is odd -> `total = 20 + 15 = 35`
- `20` is even -> `total = 35 + (20 * 2) = 75`
- `25` is odd -> `total = 75 + 25 = 100`
- `30` is even -> `total = 100 + (30 * 2) = 160`

`calculate_total_score` returns `160`, binds it to `result`, and `print(result)` outputs `160`.""",
                "follow_up_probes": ["Could you refactor this into a single return statement using a list comprehension or generator expression?"]
            }
        ]
    }
