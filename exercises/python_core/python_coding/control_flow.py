import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['python-core', 'python', 'mcq', 'control-flow'],
        "title": "Control Flow and Iteration",
        "subtitle": "control-flow",
        "description": "Consider the following Python code calculating total scores:",
        "difficulty_level": "easy",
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
        "hint_python": "Trace the loop step by step. If a number is even, double it and add it. If it is odd, add it as-is.",
        "solution_python": "result = 160",
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Control flow structures (loops and conditionals) form the basic logic of any program. This specific exercise tests the ability to mentally trace state mutation inside a `for` loop combined with a modulus conditional.

Let's break down the iteration over `[10, 15, 20, 25, 30]`:
1. **10**: `10 % 2 == 0` evaluates to `True`. `total += 10 * 2` -> `total` is `20`.
2. **15**: `15 % 2 == 0` evaluates to `False`. `total += 15` -> `total` is `20 + 15 = 35`.
3. **20**: `20 % 2 == 0` evaluates to `True`. `total += 20 * 2` -> `total` is `35 + 40 = 75`.
4. **25**: `25 % 2 == 0` evaluates to `False`. `total += 25` -> `total` is `75 + 25 = 100`.
5. **30**: `30 % 2 == 0` evaluates to `True`. `total += 30 * 2` -> `total` is `100 + 60 = 160`.

The final accumulated total is `160`.

- Option A (145) is incorrect because it fails to properly accumulate the odds or evens.
- Option C (155) is incorrect; an arithmetic tracing error.
- Option D (165) is incorrect; another arithmetic tracing error.""",
        "big_o_explanation": "O(N) - The algorithm iterates over the list of N scores exactly once, performing constant-time arithmetic operations in each step.",
        
        "mcq_questions": [
             {
                 "question": "What will be the output of the provided Python code?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "145", "is_correct": False},
                     {"label": "B", "text": "160", "is_correct": True},
                     {"label": "C", "text": "155", "is_correct": False},
                     {"label": "D", "text": "165", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Even scores (`10`, `20`, `30`) are doubled (`20 + 40 + 60 = 120`) while odd scores (`15`, `25`) are added unchanged (`15 + 25 = 40`), yielding `120 + 40 = 160`.
- **A — Wrong:** `145` is off by `15`, which occurs if an odd score or part of a doubled even score is dropped during tracing.
- **C — Wrong:** `155` undercounts the running sum by `5` due to an arithmetic accumulation mistake.
- **D — Wrong:** `165` overcounts the running sum by `5`, exceeding the exact total of `160`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Control Flow and Iteration",
                "scenario": "Consider the following Python code calculating total scores:",
                "hint": "Trace the loop step by step. If a number is even, double it and add it. If it is odd, add it as-is.",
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
                "evaluation_criteria": ["Ability to mentally trace loops and conditionals", "Understanding of the modulus operator"],
                "solution_code": "result = 160",
                "expected_output": 160,
                "big_o_explanation": "O(N) - The algorithm iterates over the list of N scores exactly once, performing constant-time arithmetic operations in each step.",
                "full_explanation": r"""#### 1. Accumulator Function: `calculate_total_score`

**`def calculate_total_score(scores):`**
- `def` — declares a reusable function object.
- `calculate_total_score` — descriptive function name encapsulating the weighted summation rule.
- `(scores)` — parameter accepting any iterable of numeric scores; `:` starts the function body.

**`total = 0`**
- `total` — accumulator variable holding the running sum across loop iterations.
- `= 0` — initializes the sum to the additive identity `0` so an empty input list cleanly returns `0`.

**`for score in scores:`**
- `for ... in` — iterates sequentially over each element of `scores` from left to right.
- `score` — loop variable bound to the current integer on each pass; `:` opens the loop body.

**`if score % 2 == 0:`**
- `if` — branches execution based on parity.
- `score % 2` — modulo operator computing the remainder after dividing `score` by `2` (`0` for even integers, `1` for odd integers).
- `== 0` — equality test returning `True` exclusively when `score` is even.

**`total += score * 2`**
- `score * 2` — multiplies the even score by `2` (evaluated before `+=` because `*` has higher precedence).
- `total +=` — in-place augmented addition (`total = total + (score * 2)`), adding the doubled value to the running total.

**`else:`**
- `else:` — mutually exclusive branch executed whenever `score % 2 == 0` is `False` (i.e., `score` is odd).

**`total += score`**
- `total += score` — adds the odd score unchanged to `total`.

**`return total`**
- `return total` — executes once the `for` loop exhausts `scores`, returning the final accumulated integer to the caller.

#### 2. Input Setup, Invocation & Output

**`student_scores = [10, 15, 20, 25, 30]`**
- `student_scores` — binds a 5-element integer list containing three even numbers (`10`, `20`, `30`) and two odd numbers (`15`, `25`).

**`result = calculate_total_score(student_scores)`**
- `calculate_total_score(student_scores)` — invokes the function passing the list reference as `scores`.
- `result =` — captures the returned integer (`160`).

**`print(result)`**
- `print(result)` — writes `160` to standard output.

#### Option-by-Option Breakdown

- **A (`145`) — Wrong:** Undercounts the true sum by `15`, as if `15` were skipped or an even value were not doubled properly.
- **B (`160`) — Correct:** Matches the exact accumulation: `(10 * 2) + 15 + (20 * 2) + 25 + (30 * 2) = 20 + 15 + 40 + 25 + 60 = 160`.
- **C (`155`) — Wrong:** Off by `-5` from a mental arithmetic error while summing the intermediate totals.
- **D (`165`) — Wrong:** Off by `+5` from overcounting one of the loop iterations.

#### Putting It Together

Starting with `total = 0` on `[10, 15, 20, 25, 30]`:
- `score = 10` (even): `total = 0 + 20 = 20`.
- `score = 15` (odd): `total = 20 + 15 = 35`.
- `score = 20` (even): `total = 35 + 40 = 75`.
- `score = 25` (odd): `total = 75 + 25 = 100`.
- `score = 30` (even): `total = 100 + 60 = 160`.

After the fifth iteration, `calculate_total_score` returns `160`, `result` is assigned `160`, and `print(result)` outputs `160`.""",
                "follow_up_probes": ["Can you rewrite this using a generator expression inside `sum()`?", "What happens if a floating point number is passed in?"]
            }
        ]
    }
