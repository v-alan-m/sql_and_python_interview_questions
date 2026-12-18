import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'sets', 'data-structures'],
        "title": "Set Operations and Intersections",
        "subtitle": "sets",
        "description": "Analyze the set operations in the snippet below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """s1 = {10, 20, 30, 40}
s2 = {30, 40, 50, 60}
result = (s1 | s2) - (s1 & s2)
print(result)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Calculate the Union `|` first, then calculate the Intersection `&`, and finally subtract the two sets.",
        "solution_python": 'result = "{10, 20, 50, 60}"',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your fluency with native mathematical set operations, which are heavily utilized in data engineering and cleaning.\n\n* **Union (`|`):** The expression `s1 | s2` merges the two sets, retaining only unique elements. The result is `{10, 20, 30, 40, 50, 60}`.\n* **Intersection (`&`):** The expression `s1 & s2` identifies the elements that exist in *both* sets. The result is `{30, 40}`.\n* **Difference (`-`):** The difference operator subtracts the elements of the right set from the left set. Therefore, removing `{30, 40}` from `{10, 20, 30, 40, 50, 60}` leaves `{10, 20, 50, 60}`.\n\n*Pro-tip:* The formula `(A | B) - (A & B)` calculates the **Symmetric Difference** (elements in either set A or set B, but not both). In Python, this operation is built-in and can be optimized using the caret operator: `s1 ^ s2`.",
        "big_o_explanation": "O(N) - Set operations run in O(len(s1) + len(s2)) time.",
        "mcq_questions": [
             {
                 "question": "What is the result of these set operations?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "{10, 20, 50, 60}", "is_correct": True},
                     {"label": "B", "text": "{30, 40}", "is_correct": False},
                     {"label": "C", "text": "{10, 20, 30, 40, 50, 60}", "is_correct": False},
                     {"label": "D", "text": "{}", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** The union `s1 | s2` produces `{10, 20, 30, 40, 50, 60}` and the intersection `s1 & s2` produces `{30, 40}`, so subtracting them removes the overlap and yields the symmetric difference `{10, 20, 50, 60}`.
- **B — Wrong:** `{30, 40}` is only the intersection `s1 & s2`, which is the exact subset being subtracted out rather than kept.
- **C — Wrong:** `{10, 20, 30, 40, 50, 60}` is only the union `s1 | s2` before removing the shared elements `{30, 40}`.
- **D — Wrong:** `{}` would require the union and intersection to be identical (which only happens when `s1 == s2`), and an empty set prints as `set()`, not `{}`."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the set operations in the snippet below:",
                "hint": "Calculate the Union `|` first, then calculate the Intersection `&`, and finally subtract the two sets.",
                "data": """s1 = {10, 20, 30, 40}
s2 = {30, 40, 50, 60}
result = (s1 | s2) - (s1 & s2)
print(result)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of set union, intersection, difference", "Knowledge of symmetric difference"],
                "solution_code": 'result = "{10, 20, 50, 60}"',
                "expected_output": '{10, 20, 50, 60}',
                "big_o_explanation": "O(N) - The operations require hashing and iterating elements of both sets.",
                "full_explanation": r"""#### 1. Set Initialization

**`s1 = {10, 20, 30, 40}`**
- `s1` — variable storing the first hash-based `set` object.
- `=` — binds `s1` to the newly constructed set.
- `{10, 20, 30, 40}` — non-empty set literal containing four unique integers (`10`, `20`, `30`, `40`) with `O(1)` average-case membership lookup.

**`s2 = {30, 40, 50, 60}`**
- `s2` — variable storing the second `set` object.
- `=` — binds `s2` to the second set.
- `{30, 40, 50, 60}` — set literal sharing `{30, 40}` with `s1` while introducing unique elements `{50, 60}`.

#### 2. Compound Set Expression (Symmetric Difference)

**`result = (s1 | s2) - (s1 & s2)`**
- `result =` — binds the final computed `set` to `result` without mutating `s1` or `s2`.
- `(s1 | s2)` — set **union** operator (`|`) evaluated first inside parentheses; merges all distinct elements from both sets into `{10, 20, 30, 40, 50, 60}` in `O(len(s1) + len(s2))` time.
- `(s1 & s2)` — set **intersection** operator (`&`) evaluated inside the second pair of parentheses; retains only elements present in both `s1` and `s2`, producing `{30, 40}` in `O(min(len(s1), len(s2)))` time.
- `-` — set **difference** operator subtracting every element of the right-hand set `{30, 40}` from the left-hand union `{10, 20, 30, 40, 50, 60}`, yielding `{10, 20, 50, 60}` (mathematically identical to the single-operator symmetric difference `s1 ^ s2`).

#### 3. Displaying the Computed Set

**`print(result)`**
- `print(...)` — built-in function emitting the `repr` of the `set` object to standard output.
- `result` — evaluates to the set containing `10`, `20`, `50`, and `60` (unordered hash set whose elements match `{10, 20, 50, 60}`).

#### Option-by-Option Breakdown
- **A — Correct:** Removing the common elements `{30, 40}` from the combined union `{10, 20, 30, 40, 50, 60}` leaves exactly `{10, 20, 50, 60}`.
- **B — Wrong:** `{30, 40}` is the intermediate intersection `(s1 & s2)`, which is subtracted away instead of returned.
- **C — Wrong:** `{10, 20, 30, 40, 50, 60}` is the intermediate union `(s1 | s2)` before the `-` subtraction runs.
- **D — Wrong:** The result is empty only when `s1` and `s2` contain identical elements; furthermore, Python represents an empty set as `set()`, whereas `{}` denotes an empty dictionary.

#### Putting It Together
Python allocates `s1 = {10, 20, 30, 40}` and `s2 = {30, 40, 50, 60}`. Evaluating `(s1 | s2)` constructs `{10, 20, 30, 40, 50, 60}`, and evaluating `(s1 & s2)` constructs `{30, 40}`. The `-` operator removes `30` and `40` from the union, binding `{10, 20, 50, 60}` to `result`, which `print(result)` displays (equivalent to the direct built-in `s1 ^ s2`).""",
                "follow_up_probes": ["Is there a single operator that can perform this exact operation in Python?"]
            }
        ]
    }
