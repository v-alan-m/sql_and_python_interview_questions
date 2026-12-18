import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'comprehensions', 'data-structures'],
        "title": "List Comprehensions and Filtering",
        "subtitle": "comprehensions",
        "description": "You are given a list of dictionaries representing student records below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
records = [
    {"name": "Alice", "math_score": 92},
    {"name": "Bob", "math_score": 85},
    {"name": "Charlie", "math_score": 88},
    {"name": "David", "math_score": 91},
    {"name": "Eve", "math_score": 95}
]""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the syntax for list comprehensions: `[expression for item in iterable if condition]`.",
        "solution_python": "result = [student['name'] for student in records if student['math_score'] > 90]",
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis tests your ability to fluently write list comprehensions while respecting Python's dictionary access patterns.\n\n* **Syntax Breakdown:** The structure `[expression for item in iterable if condition]` allows you to filter and map in a single pass. \n* **Correct Access:** `student['name']` is the correct way to access values in a dictionary. \n* **Common Pitfalls:** \n    * Option B is incorrect because Python dictionaries do not support dot notation (e.g., `record.name`) for key access; this would raise an `AttributeError`.\n    * Option C is incorrect because it tries to index the list `records` directly instead of the loop variable, and references a non-existent `subject` key.\n    * Option D is incorrect because it uses `>= 90`, which would include students who scored exactly 90, violating the \"above 90\" requirement.",
        "big_o_explanation": "O(n) - The list comprehension iterates through the `records` list once, evaluating the condition and mapping the output.",
        "mcq_questions": [
             {
                 "question": "Which list comprehension correctly extracts the names of students who scored above 90 in their mathematics exam?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "[student['name'] for student in records if student['math_score'] > 90]", "is_correct": True},
                     {"label": "B", "text": "[record.name for record in records if record['math_score'] > 90]", "is_correct": False},
                     {"label": "C", "text": "[name for name in records if records['math_score'] > 90 and name['subject'] == 'Mathematics']", "is_correct": False},
                     {"label": "D", "text": "[student['name'] for student in records if student['math_score'] >= 90]", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** `[student['name'] for student in records if student['math_score'] > 90]` iterates over each dictionary in `records`, filters strictly above `90` with `>`, and accesses both `'math_score'` and `'name'` via valid dictionary bracket notation.
- **B — Wrong:** Python `dict` objects do not expose keys as attributes, so `record.name` raises an `AttributeError` at runtime.
- **C — Wrong:** Indexing the outer `list` with a string (`records['math_score']`) raises a `TypeError`, referencing `name['subject']` assumes a missing key, and projecting `name` returns whole dictionaries instead of student name strings.
- **D — Wrong:** Using `>= 90` includes scores equal to `90`, violating the strict "above 90" (`> 90`) requirement."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "You are given a list of dictionaries representing student records below:",
                "hint": "Review the syntax for list comprehensions: `[expression for item in iterable if condition]`.",
                "data": """\
records = [
    {"name": "Alice", "math_score": 92},
    {"name": "Bob", "math_score": 85},
    {"name": "Charlie", "math_score": 88},
    {"name": "David", "math_score": 91},
    {"name": "Eve", "math_score": 95}
]""",
                "evaluation_criteria": ["Ability to write pythonic list comprehensions", "Understanding of iterable unpacking"],
                "solution_code": "result = [student['name'] for student in records if student['math_score'] > 90]",
                "expected_output": 'Options A and B',
                "big_o_explanation": "O(n) - Single pass through the iterable.",
                "full_explanation": r"""#### 1. Input Dataset: `records`

**`records = [`**
- `records` — variable holding the list of student dictionary objects.
- `= [` — assigns and opens a Python `list` literal containing five structured records.

**`{"name": "Alice", "math_score": 92},`**
- `{...}` — dictionary literal mapping string keys `"name"` and `"math_score"` to `"Alice"` and integer `92` (`92 > 90` qualifies).
- Trailing `,` — separates this dictionary element from the next entry in `records`.

**`{"name": "Bob", "math_score": 85},`**
- Dictionary representing `"Bob"` with `"math_score": 85` (`85 > 90` is `False`, so Bob is excluded).

**`{"name": "Charlie", "math_score": 88},`**
- Dictionary representing `"Charlie"` with `"math_score": 88` (`88 > 90` is `False`, so Charlie is excluded).

**`{"name": "David", "math_score": 91},`**
- Dictionary representing `"David"` with `"math_score": 91` (`91 > 90` is `True`, so David qualifies).

**`{"name": "Eve", "math_score": 95}`**
- Final dictionary element representing `"Eve"` with `"math_score": 95` (`95 > 90` is `True`, so Eve qualifies).

**`]`**
- `]` — closes the `records` list literal; note that every element is a plain Python `dict` with exactly two keys (`"name"` and `"math_score"`), and no `"subject"` key exists.

#### 2. Winning List Comprehension Mechanics

**`[student['name'] for student in records if student['math_score'] > 90]`**
- `[...]` — list comprehension delimiters that allocate and return a new `list` in a single `O(n)` pass.
- `for student in records` — iteration clause evaluated first; binds each dictionary in `records` to the loop variable `student` in order.
- `if student['math_score'] > 90` — filter guard evaluated before projection:
  - `student['math_score']` — standard dictionary subscript lookup retrieving the integer score by key.
  - `> 90` — strict greater-than operator enforcing "above 90" so a boundary score of exactly `90` is rejected.
- `student['name']` — output expression evaluated only for dictionaries passing the `if` guard; extracts the string value stored under `'name'` and appends it to the resulting list.

#### Option-by-Option Breakdown

- **A — Correct:** Uses valid list-comprehension syntax, accesses both `'math_score'` and `'name'` via dictionary bracket indexing (`dict[key]`), and applies the strict `> 90` comparison required by "above 90".
- **B — Incorrect:** `record.name` attempts attribute access (dot notation) on a plain `dict`, which immediately raises `AttributeError: 'dict' object has no attribute 'name'`.
- **C — Incorrect:** Fails in three ways: `records['math_score']` indexes a `list` with a string (raising `TypeError`), `name['subject']` looks up a key that does not exist in any record (`KeyError`), and yielding `name` outputs whole dictionaries instead of student name strings.
- **D — Incorrect:** `>= 90` includes students who scored *exactly* `90`, violating the specification "scored above 90" even though it happens to return the same names on this specific 5-row sample.

#### Putting It Together

Iterating across `records` with Option A's comprehension evaluates each dictionary sequentially:
1. `{"name": "Alice", "math_score": 92}` → `92 > 90` (`True`) → appends `'Alice'`.
2. `{"name": "Bob", "math_score": 85}` → `85 > 90` (`False`) → skipped.
3. `{"name": "Charlie", "math_score": 88}` → `88 > 90` (`False`) → skipped.
4. `{"name": "David", "math_score": 91}` → `91 > 90` (`True`) → appends `'David'`.
5. `{"name": "Eve", "math_score": 95}` → `95 > 90` (`True`) → appends `'Eve'`.

The comprehension finishes in one linear pass and evaluates to `['Alice', 'David', 'Eve']`, while strict `> 90` guarantees correctness even when future records include boundary scores of `90`.""",
                "follow_up_probes": ["What if the math_score key is missing from some dictionaries? How would you handle it?"]
            }
        ]
    }
