import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'comprehensions', 'hash-maps', 'data-structures'],
        "title": "Dictionary Comprehensions",
        "subtitle": "comprehensions",
        "description": "Analyze the dictionary comprehension below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """keys = ['a', 'b', 'c', 'd']
values = [1, 2, 3, 4]
new_dict = {k: v*v for k, v in zip(keys, values) if v % 2 == 0}""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "First evaluate the `zip` pairing, then apply the `if` filter, and finally calculate the key-value mapping `k: v*v`.",
        "solution_python": 'result = "{''b'': 4, ''d'': 16}"',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your ability to trace complex data structure transformations using dictionary comprehensions.\n\n* **Zipping:** The `zip(keys, values)` function lazily aggregates the lists into tuples: `('a', 1), ('b', 2), ('c', 3), ('d', 4)`.\n* **Filtering:** The condition `if v % 2 == 0` filters the tuples, keeping only those where the value is even. This discards `'a'` and `'c'`, leaving `('b', 2)` and `('d', 4)`.\n* **Mapping:** The expression `k: v*v` determines the final output structure. For `'b'`, the value `2` is squared to `4`. For `'d'`, the value `4` is squared to `16`.\n\nCombining these operations yields `{'b': 4, 'd': 16}`. Dictionary comprehensions are highly preferred over initializing an empty `dict()` and running a `for` loop, as they are both more readable and performant.",
        "big_o_explanation": "O(n) - A single pass over the lists of length n.",
        "mcq_questions": [
             {
                 "question": "What is the content of `new_dict` after this dictionary comprehension runs?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "{'a': 1, 'b': 4, 'c': 9, 'd': 16}", "is_correct": False},
                     {"label": "B", "text": "{'b': 4, 'd': 16}", "is_correct": True},
                     {"label": "C", "text": "{'b': 2, 'd': 4}", "is_correct": False},
                     {"label": "D", "text": "{'a': 1, 'c': 9}", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** `zip(keys, values)` pairs each key with its corresponding integer, `if v % 2 == 0` retains only the even pairs `('b', 2)` and `('d', 4)`, and `k: v*v` squares their values to produce `{'b': 4, 'd': 16}`.
- **A — Wrong:** Including `'a'` and `'c'` ignores the `if v % 2 == 0` guard that filters out odd values `1` and `3`.
- **C — Wrong:** Keeping `2` and `4` omits the `v*v` squaring expression applied to each surviving value.
- **D — Wrong:** Retaining `'a'` and `'c'` inverts the parity check, selecting odd values (`v % 2 != 0`) instead of even values (`v % 2 == 0`)."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the dictionary comprehension below:",
                "hint": "First evaluate the `zip` pairing, then apply the `if` filter, and finally calculate the key-value mapping `k: v*v`.",
                "data": """keys = ['a', 'b', 'c', 'd']
values = [1, 2, 3, 4]
new_dict = {k: v*v for k, v in zip(keys, values) if v % 2 == 0}""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of dict comprehensions", "Understanding of zip behavior"],
                "solution_code": 'result = "{''b'': 4, ''d'': 16}"',
                "expected_output": '{\'b\': 4, \'d\': 16}',
                "big_o_explanation": "O(n) - Iterates through both lists simultaneously.",
                "full_explanation": r"""#### 1. Input Sequence Setup

**`keys = ['a', 'b', 'c', 'd']`**
- `keys` — variable referencing a 4-element `list` of string keys.
- `=` — binds the list object to `keys`.
- `['a', 'b', 'c', 'd']` — ordered list literal supplying the candidate dictionary keys at indices `0` through `3`.

**`values = [1, 2, 3, 4]`**
- `values` — variable referencing a 4-element `list` of integers aligned positionally with `keys`.
- `[1, 2, 3, 4]` — ordered list literal containing two odd integers (`1`, `3`) and two even integers (`2`, `4`).

#### 2. Dictionary Comprehension: Zip, Filter & Map

**`new_dict = {k: v*v for k, v in zip(keys, values) if v % 2 == 0}`**
- `new_dict =` — binds the resulting dictionary constructed by the comprehension to `new_dict`.
- `{...}` — dictionary comprehension delimiters that allocate a new `dict` and insert key-value entries in a single pass.
- `for k, v in zip(keys, values)` — outer iteration clause evaluated first:
  - `zip(keys, values)` — returns a lazy iterator yielding paired 2-tuples by index: `('a', 1)`, `('b', 2)`, `('c', 3)`, `('d', 4)` (stopping at the shortest iterable if lengths differ).
  - `k, v` — tuple unpacking assigns the string element to `k` and the paired integer to `v` on every step.
- `if v % 2 == 0` — filter predicate evaluated *before* the `k: v*v` expression:
  - `v % 2` — modulo operator returning the remainder of dividing `v` by `2` (`0` for even integers, `1` for odd integers).
  - `== 0` — equality comparison that passes only when `v` is even; pairs failing this check are skipped immediately.
- `k: v*v` — key-value projection evaluated only for pairs that pass the `if` filter:
  - `k` — becomes the dictionary key (preserved unchanged as `'b'` or `'d'`).
  - `:` — separates the key expression from the value expression inside the dictionary comprehension.
  - `v*v` — multiplies `v` by itself to compute the squared value inserted under key `k`.

#### Option-by-Option Breakdown

- **A — Incorrect:** `{'a': 1, 'b': 4, 'c': 9, 'd': 16}` squares every value without applying the `if v % 2 == 0` even-only filter.
- **B — Correct:** Filtering for even `v` keeps `('b', 2)` and `('d', 4)`, and squaring via `v*v` maps `'b'` to `4` and `'d'` to `16`, yielding `{'b': 4, 'd': 16}`.
- **C — Incorrect:** `{'b': 2, 'd': 4}` applies the even filter properly but forgets to compute `v*v`, leaving raw values `2` and `4`.
- **D — Incorrect:** `{'a': 1, 'c': 9}` reverses the filter condition, keeping odd values (`v % 2 == 1`) instead of even values (`v % 2 == 0`).

#### Putting It Together

Execution binds `keys` and `values`, then creates a `zip` iterator that yields four pairs in sequence:
1. `('a', 1)` → `1 % 2 == 0` is `False` → discarded.
2. `('b', 2)` → `2 % 2 == 0` is `True` → evaluates `'b': 2*2` → inserts `'b': 4`.
3. `('c', 3)` → `3 % 2 == 0` is `False` → discarded.
4. `('d', 4)` → `4 % 2 == 0` is `True` → evaluates `'d': 4*4` → inserts `'d': 16`.

When `zip` exhausts after four items, the comprehension completes and assigns `{'b': 4, 'd': 16}` to `new_dict`.""",
                "follow_up_probes": ["How would you structure this using a traditional loop? Is the time complexity different?"]
            }
        ]
    }
