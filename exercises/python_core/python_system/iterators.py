import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'iterators', 'generators'],
        "title": "Custom Iterators and the Iteration Protocol",
        "subtitle": "iterators",
        "description": "Consider the following Python code:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """class CustomIterator:
    def __init__(self, limit):
        self.limit = limit
        self.current = 0

    def __next__(self):
        if self.current >= self.limit:
            raise StopIteration
        else:
            self.current += 2
            return self.current

    def __iter__(self):
        return self

numbers = CustomIterator(10)
result = sum(numbers)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Trace the values yielded by `__next__` until `StopIteration` is raised.",
        "solution_python": 'result = 30',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your understanding of Python's iterator protocol, specifically the `__iter__` and `__next__` dunder methods.\n\n* **Iterator State:** `self.current` starts at 0. \n* **The `__next__` Loop:** Each call to `__next__` increments `self.current` by 2 *before* returning it. The yielded sequence is 2, 4, 6, 8, 10.\n* **Stop Condition:** Once `self.current` reaches `10`, the next iteration checks `if self.current >= self.limit:` (`10 >= 10`), which evaluates to `True`, raising `StopIteration`.\n* **Consumption:** The `sum()` function implicitly handles `StopIteration`, catching it to stop aggregating. `2 + 4 + 6 + 8 + 10 = 30`.\n\nIterators are incredibly powerful for managing memory when working with large data streams, generating items on the fly instead of loading everything into a list.",
        "big_o_explanation": "O(n) - The iterator yields n/2 items, which the sum function aggregates in linear time.",
        "mcq_questions": [
             {
                 "question": "What will be the value of the result after executing the above code?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "20", "is_correct": False},
                     {"label": "B", "text": "25", "is_correct": False},
                     {"label": "C", "text": "30", "is_correct": True},
                     {"label": "D", "text": "35", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** `__next__` checks `self.current >= 10` *before* adding `2`, so starting from `0` it yields `2, 4, 6, 8, 10` before raising `StopIteration`, and `sum(numbers)` totals `2 + 4 + 6 + 8 + 10 = 30`.
- **A — Wrong:** `20` (`2 + 4 + 6 + 8`) omits `10`, which is still yielded because when `self.current` is `8`, `8 >= 10` is `False` so `self.current` increments to `10` and returns `10`.
- **B — Wrong:** `25` is the sum of odd numbers (`1 + 3 + 5 + 7 + 9`), whereas `self.current` starts at `0` and steps by `2`, producing strictly even values.
- **D — Wrong:** `35` cannot be produced by summing multiples of `2` (an even sum is guaranteed), and iteration terminates as soon as `self.current` reaches `10`."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the following Python code:",
                "hint": "Trace the values yielded by `__next__` until `StopIteration` is raised.",
                "data": """class CustomIterator:
    def __init__(self, limit):
        self.limit = limit
        self.current = 0

    def __next__(self):
        if self.current >= self.limit:
            raise StopIteration
        else:
            self.current += 2
            return self.current

    def __iter__(self):
        return self

numbers = CustomIterator(10)
result = sum(numbers)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of python iterators", "Tracing program state changes"],
                "solution_code": 'result = 30',
                "expected_output": 30,
                "big_o_explanation": "O(n) - Iterates linearly based on the limit.",
                "full_explanation": r"""#### 1. Class Declaration & State Initialization

**`class CustomIterator:`**
- `class` — defines a new user-defined type implementing Python's iterator protocol (`__iter__` and `__next__`).
- `CustomIterator` — PascalCase class name; `:` opens the class body.

**`def __init__(self, limit):`**
- `def __init__` — constructor dunder method called automatically when `CustomIterator(10)` instantiates an object.
- `(self, limit)` — `self` binds the newly created instance; `limit` receives the stopping threshold (`10`); `:` opens the method body.

**`self.limit = limit`**
- `self.limit` — stores the upper threshold (`10`) on the instance so `__next__` can compare against it on every step.

**`self.current = 0`**
- `self.current` — initializes the mutable cursor state to `0`; because `__next__` increments *before* returning, `0` itself will not be yielded.

#### 2. Advancement & Termination: `__next__`

**`def __next__(self):`**
- `def __next__(self):` — protocol dunder method invoked repeatedly by `next()`, `for` loops, and built-ins like `sum()` to retrieve the next item or signal exhaustion.

**`if self.current >= self.limit:`**
- `if` — termination guard evaluated *before* incrementing `self.current`.
- `self.current >= self.limit` — checks whether the previously yielded value has already reached or exceeded `limit` (`10`); crucially, when `self.current == 8`, `8 >= 10` is `False`, so one more increment to `10` still executes.

**`raise StopIteration`**
- `raise StopIteration` — raises Python's standard iterator-exhaustion exception; consumers like `sum()` catch `StopIteration` internally to end aggregation cleanly.

**`else:`**
- `else:` — branch executed whenever `self.current < self.limit`, advancing the iterator state.

**`self.current += 2`**
- `self.current += 2` — adds `2` in-place to `self.current` *before* returning, transforming the sequence from `0` into `2, 4, 6, 8, 10`.

**`return self.current`**
- `return self.current` — yields the newly incremented even integer back to the caller (`sum()`).

#### 3. Iterable Protocol Compliance: `__iter__`

**`def __iter__(self):`**
- `def __iter__(self):` — protocol dunder method called once by `iter(numbers)` (implicitly invoked by `sum(numbers)`) to obtain an iterator object.

**`return self`**
- `return self` — returns the iterator instance itself, which is the standard contract making an iterator also an iterable (note: because state lives on `self`, the instance is single-pass and exhausted after `sum(numbers)` finishes).

#### 4. Instantiation & Consumption

**`numbers = CustomIterator(10)`**
- `CustomIterator(10)` — calls `__init__(self, 10)`, initializing `numbers.limit = 10` and `numbers.current = 0`.
- `numbers =` — binds the iterator instance to `numbers`.

**`result = sum(numbers)`**
- `sum(numbers)` — calls `iter(numbers)` (receiving `numbers`), then repeatedly calls `next(numbers)` and accumulates each returned integer starting from `0` until `StopIteration` is caught.
- `result =` — stores the final integer total (`30`) in `result`.

#### Option-by-Option Breakdown

- **A — Incorrect:** `20` (`2 + 4 + 6 + 8`) misses `10` by mistakenly treating the stopping condition as exclusive of `10` after incrementing rather than checking `self.current >= 10` *before* incrementing.
- **B — Incorrect:** `25` sums odd numbers (`1 + 3 + 5 + 7 + 9`), whereas starting at `0` with step `+2` only produces even numbers.
- **C — Correct:** The iterator yields `2, 4, 6, 8, 10` before `10 >= 10` triggers `StopIteration`, and `sum()` adds `2 + 4 + 6 + 8 + 10 = 30`.
- **D — Incorrect:** `35` is an odd total impossible to reach by summing even integers, and no value beyond `10` is ever yielded.

#### Putting It Together

`numbers = CustomIterator(10)` sets `limit = 10` and `current = 0`. When `sum(numbers)` runs:
1. Call 1: `0 >= 10` (`False`) → `current` becomes `2`, returns `2` (running sum: `2`).
2. Call 2: `2 >= 10` (`False`) → `current` becomes `4`, returns `4` (running sum: `6`).
3. Call 3: `4 >= 10` (`False`) → `current` becomes `6`, returns `6` (running sum: `12`).
4. Call 4: `6 >= 10` (`False`) → `current` becomes `8`, returns `8` (running sum: `20`).
5. Call 5: `8 >= 10` (`False`) → `current` becomes `10`, returns `10` (running sum: `30`).
6. Call 6: `10 >= 10` (`True`) → raises `StopIteration`; `sum()` catches it and assigns `result = 30`.""",
                "follow_up_probes": ["Could you implement the exact same logic using a generator instead of a class?"]
            }
        ]
    }
