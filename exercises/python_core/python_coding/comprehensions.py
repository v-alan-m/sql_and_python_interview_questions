import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['python-core', 'python', 'mcq', 'comprehensions', 'data-structures'],
        "title": "List Comprehensions with Conditionals",
        "subtitle": "comprehensions",
        "description": "You are given a list of dictionaries representing student records below:",
        "difficulty_level": "easy",
        "source_inspiration": "Anki Deck",
        "data": """records = [
    {"name": "Alice", "math_score": 92},
    {"name": "Bob", "math_score": 85},
    {"name": "Charlie", "math_score": 88},
    {"name": "David", "math_score": 91},
    {"name": "Eve", "math_score": 95}
]""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Review the syntax of list comprehensions: `[expression for item in iterable if condition]`.",
        "solution_python": 'result = "Options A and B"',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

List comprehensions provide a highly optimized, C-level implementation for mapping and filtering iterables in Python. They are inherently faster and more readable than equivalent `for` loops combined with `.append()` calls.

The standard syntax is: `[expression for item in iterable if condition]`.

Let's evaluate the correct options (A and B):
`[student['name'] for student in records if student['math_score'] > 90]`
`[record['name'] for record in records if record['math_score'] > 90]`

1. `for student in records`: This dictates the iteration over the list of dictionaries. The chosen variable name (`student` vs `record`) is arbitrary and merely acts as a local alias for the current item in the iteration.
2. `if student['math_score'] > 90`: This acts as the filter constraint. If the condition evaluates to `False`, the item is skipped.
3. `student['name']`: This is the evaluation expression that determines exactly what gets placed into the resulting list. We extract the string mapped to the `name` key.

- Option C is incorrect because it uses the list variable `records` in the condition instead of the item variable, which will raise a `TypeError`. It also references a non-existent `subject` key.
- Option D is incorrect because it uses `>= 90`, which includes students who scored exactly 90, violating the "above 90" requirement.""",
        "big_o_explanation": "O(N) - The comprehension must iterate through the entire list of N dictionaries exactly once to apply the filter and extract the names.",
        
        "mcq_questions": [
             {
                 "question": "Select the correct list comprehension syntaxes to extract names of students who scored above 90.",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "[student['name'] for student in records if student['math_score'] > 90]", "is_correct": True},
                     {"label": "B", "text": "[record['name'] for record in records if record['math_score'] > 90]", "is_correct": True},
                     {"label": "C", "text": "[name for name in records if records['math_score'] > 90 and name['subject'] == 'Mathematics']", "is_correct": False},
                     {"label": "D", "text": "[student['name'] for student in records if student['math_score'] >= 90]", "is_correct": False},
                 ],
                 "explanation": r"""**Why A and B are correct:** Both follow `[expression for item in iterable if condition]`, iterating over each dictionary in `records`, filtering with strict `> 90` on `'math_score'`, and projecting `'name'`—the loop variable name (`student` vs. `record`) is an arbitrary local alias.
- **C — Wrong:** Indexing the outer list `records['math_score']` raises a `TypeError` (lists require integer indices), and `'subject'` does not exist in any record dictionary.
- **D — Wrong:** Using `>= 90` includes scores equal to `90`, violating the requirement to extract students who scored strictly *above* 90."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "List Comprehensions with Conditionals",
                "scenario": "You are given a list of dictionaries representing student records below:",
                "hint": "Review the syntax of list comprehensions: `[expression for item in iterable if condition]`.",
                "data": """records = [
    {"name": "Alice", "math_score": 92},
    {"name": "Bob", "math_score": 85},
    {"name": "Charlie", "math_score": 88},
    {"name": "David", "math_score": 91},
    {"name": "Eve", "math_score": 95}
]""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of list comprehension syntax", "Ability to map and filter data simultaneously"],
                "solution_code": 'result = "Options A and B"',
                "expected_output": 'Options A and B',
                "big_o_explanation": "O(N) - The comprehension must iterate through the entire list of N dictionaries exactly once to apply the filter and extract the names.",
                "full_explanation": r"""#### 1. Input Dataset Structure: `records`

**`records = [`**
- `records` — variable name bound to the input list of student dictionaries.
- `=` — binds the newly allocated list object to `records`.
- `[` — opens a Python list literal whose elements are ordered dictionaries.

**`{"name": "Alice", "math_score": 92},`**
- `{...}` — dictionary literal mapping string keys to values for one student record.
- `"name": "Alice"` — string key `"name"` mapped to student name `"Alice"`.
- `"math_score": 92` — string key `"math_score"` mapped to integer `92` (strictly `> 90`, so Alice passes the filter).

**`{"name": "Bob", "math_score": 85},`**
- Dictionary for `"Bob"` with `"math_score": 85` (`85 > 90` is `False`, so Bob is filtered out).

**`{"name": "Charlie", "math_score": 88},`**
- Dictionary for `"Charlie"` with `"math_score": 88` (`88 > 90` is `False`, so Charlie is filtered out).

**`{"name": "David", "math_score": 91},`**
- Dictionary for `"David"` with `"math_score": 91` (`91 > 90` is `True`, so David passes the filter).

**`{"name": "Eve", "math_score": 95}`**
- Final dictionary element for `"Eve"` with `"math_score": 95` (`95 > 90` is `True`, so Eve passes the filter).

**`]`**
- Closes the 5-element list literal assigned to `records`. Notice there is no `"subject"` key anywhere in this schema—only `"name"` and `"math_score"`.

#### 2. Target List Comprehension Breakdown

**`[student['name'] for student in records if student['math_score'] > 90]`**
- `[` ... `]` — list comprehension delimiters that allocate and return a new `list` in a single optimized C-level pass.
- `for student in records` — executes first logically: iterates through each `dict` element in `records`, binding the current dictionary to the local loop variable `student` (renaming `student` to `record` as in Option B produces identical bytecode semantics).
- `if student['math_score'] > 90` — filter guard evaluated per item before the output expression; looks up the integer under key `'math_score'` on the *current dictionary* and keeps the element only when strictly greater than `90`.
- `student['name']` — projection expression evaluated only for surviving records, extracting the student's name string into the output list.

#### Option-by-Option Breakdown

- **A — Correct:** Uses valid `[expr for item in iterable if condition]` syntax, checks `student['math_score'] > 90` strictly, and extracts `student['name']`.
- **B — Correct:** Semantically identical to A; Python treats the comprehension loop variable name (`record` vs. `student`) purely as a local identifier scoped to the comprehension.
- **C — Wrong:** Fails on three counts: `records['math_score']` attempts string-key indexing on a `list` (raising `TypeError: list indices must be integers or slices, not str`), `name` holds the whole dictionary instead of a name string, and `name['subject']` would raise `KeyError` because no `'subject'` key exists.
- **D — Wrong:** Uses `>= 90` instead of `> 90`, which incorrectly includes boundary scores of exactly `90` even though the prompt specifies students who scored *above* 90.

#### Putting It Together

Both Option A and Option B scan `records` once from index 0 to 4: `"Alice"` (`92 > 90` → keep `"Alice"`), `"Bob"` (`85 > 90` → skip), `"Charlie"` (`88 > 90` → skip), `"David"` (`91 > 90` → keep `"David"`), and `"Eve"` (`95 > 90` → keep `"Eve"`). The resulting list is `['Alice', 'David', 'Eve']` in `O(N)` time, confirming that **Options A and B** are both valid solutions.""",
                "follow_up_probes": ["How would you rewrite this as a dictionary comprehension?", "Why are list comprehensions generally faster than `for` loops in Python?"]
            }
        ]
    }
