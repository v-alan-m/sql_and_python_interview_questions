import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'iterators', 'generators'],
        "title": "Custom Iterators and Magic Methods",
        "subtitle": "iterators",
        "description": "Consider the following custom iterator code:",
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
        "hint_python": "Walk through the `__next__` method calls. What values are yielded before `self.current` hits or exceeds the `limit` of 10?",
        "solution_python": "result = 30",
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

To build an iterator in Python, an object must adhere to the Iterator Protocol by implementing two magic methods:
1. `__iter__(self)`: Must return the iterator object itself. This makes the object compatible with `for` loops, comprehensions, and functions like `sum()`.
2. `__next__(self)`: Must return the next item in the sequence. When the sequence is exhausted, it must raise a `StopIteration` exception.

When the built-in `sum()` function receives the `numbers` object, it implicitly calls `iter(numbers)` (which triggers `__iter__`) and then repeatedly calls `next(numbers)` (which triggers `__next__`) until `StopIteration` is raised.

Let's trace the state of `self.current`:
- Initial state: `self.current = 0`
- 1st `__next__` call: `0 < 10`, increments to `2`, returns `2`.
- 2nd `__next__` call: `2 < 10`, increments to `4`, returns `4`.
- 3rd `__next__` call: `4 < 10`, increments to `6`, returns `6`.
- 4th `__next__` call: `6 < 10`, increments to `8`, returns `8`.
- 5th `__next__` call: `8 < 10`, increments to `10`, returns `10`.
- 6th `__next__` call: `10 >= 10`, raises `StopIteration`.

The sequence yielded is `[2, 4, 6, 8, 10]`.
The `sum()` function accumulates these values: `2 + 4 + 6 + 8 + 10 = 30`.

- Option A (20) is incorrect; it misses the last two items.
- Option B (25) is incorrect; it assumes odd numbers or a different step.
- Option D (35) is incorrect; it includes a value past the limit.""",
        "big_o_explanation": "O(N) - The iterator must generate N elements linearly up to the limit, and `sum` processes them in O(N) time.",
        
        "mcq_questions": [
             {
                 "question": "What will be the value of the result after executing the code?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "20", "is_correct": False},
                     {"label": "B", "text": "25", "is_correct": False},
                     {"label": "C", "text": "30", "is_correct": True},
                     {"label": "D", "text": "35", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** `sum(numbers)` calls `__iter__` once and repeatedly invokes `__next__`, which checks `self.current >= 10` *before* incrementing by `2`, yielding `2, 4, 6, 8, 10` whose sum is `30`.
- **A — Wrong:** `20` stops summing after `8` (`2 + 4 + 6 + 8`), overlooking that when `self.current` is `8`, `8 >= 10` is `False`, so `10` is also yielded before termination.
- **B — Wrong:** `25` sums the first five odd numbers (`1 + 3 + 5 + 7 + 9`), whereas `self.current` starts at `0` and steps by `+= 2`, producing strictly even integers.
- **D — Wrong:** `35` exceeds the sum of all yielded even numbers and cannot be formed by summing multiples of `2` (any sum of even numbers must be even)."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Custom Iterators and Magic Methods",
                "scenario": "Consider the following custom iterator code:",
                "hint": "Walk through the `__next__` method calls. What values are yielded before `self.current` hits or exceeds the `limit` of 10?",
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
                "evaluation_criteria": ["Understanding of the Iterator Protocol (__iter__, __next__)", "Tracing state mutations across repeated method calls"],
                "solution_code": "result = 30",
                "full_explanation": r"""#### 1. Class Declaration & Initializer (`__init__`)

**`class CustomIterator:`**
- `class` — declares a new user-defined type encapsulating iterator state and protocol methods.
- `CustomIterator` — CamelCase class identifier; implicitly inherits from `object`; `:` opens the class body.

**`def __init__(self, limit):`**
- `def` — defines an instance method inside `CustomIterator`.
- `__init__` — initializer dunder method invoked automatically right after a new `CustomIterator` instance is allocated.
- `(self, limit)` — `self` binds the newly created instance; `limit` receives the inclusive upper stopping threshold (`10` in this snippet); `:` opens the method body.

**`self.limit = limit`**
- `self.limit` — creates an instance attribute on `self` storing the stopping boundary so subsequent `__next__` calls can check termination.
- `= limit` — binds the attribute to the integer argument passed at construction (`10`).

**`self.current = 0`**
- `self.current` — initializes the mutable cursor tracking the most recently generated number across calls.
- `= 0` — starts at `0` so the first `+= 2` step yields `2` rather than `0`.

#### 2. Advancing State & Exhaustion (`__next__`)

**`def __next__(self):`**
- `def __next__(self):` — implements the core Iterator Protocol method invoked on every step of `next(numbers)` or inside built-in consumers like `sum()`.

**`if self.current >= self.limit:`**
- `if` — termination guard evaluated *before* mutating `self.current`.
- `self.current >= self.limit` — compares the current cursor against `10` using greater-than-or-equal (`>=`). Because the check happens pre-increment, when `self.current` is `8` (`8 >= 10` is `False`), the iterator still enters the `else` branch and yields `10`; only on the *following* call (`10 >= 10` is `True`) does it terminate.

**`raise StopIteration`**
- `raise` — transfers control out of `__next__` with an exception signal.
- `StopIteration` — built-in sentinel exception required by Python's Iterator Protocol to tell loops and `sum()` that no further items remain (automatically caught by the consumer, not surfaced to the caller).

**`else:`**
- `else:` — executes whenever `self.current < self.limit`, advancing and emitting the next even value.

**`self.current += 2`**
- `self.current += 2` — in-place augmented addition advancing the instance cursor by `2` (`0 -> 2 -> 4 -> 6 -> 8 -> 10`). Mutating *before* `return` means `0` is skipped and `10` is included.

**`return self.current`**
- `return self.current` — hands the newly incremented integer back to the caller (`sum()`) while preserving `self.current` on `self` for the next call.

#### 3. Self-Iterability (`__iter__`)

**`def __iter__(self):`**
- `def __iter__(self):` — completes the Iterator Protocol so `CustomIterator` instances are accepted anywhere an iterable is expected (`for`, `list()`, `sum()`).

**`return self`**
- `return self` — returns the iterator instance itself, confirming it is a single-pass stateful iterator rather than a reusable container spawning fresh cursors.

#### 4. Instantiation & Aggregation

**`numbers = CustomIterator(10)`**
- `CustomIterator(10)` — allocates a `CustomIterator` object and runs `__init__(numbers, 10)`, setting `numbers.limit = 10` and `numbers.current = 0`.
- `numbers =` — binds the live iterator instance to the variable `numbers`.

**`result = sum(numbers)`**
- `sum(numbers)` — built-in accumulator starting from `0`; internally calls `iter(numbers)` (invoking `__iter__`, returning `numbers`) and loops `next(numbers)` (invoking `__next__`) adding each yielded integer until `StopIteration` halts the loop.
- `result =` — stores the final accumulated total (`30`).

#### Option-by-Option Breakdown
- **Option A (`20`) — Incorrect:** Equals `2 + 4 + 6 + 8`, which would only occur if `self.current >= self.limit` triggered at `8` or if the increment occurred *after* returning (yielding `0, 2, 4, 6, 8`).
- **Option B (`25`) — Incorrect:** Equals `1 + 3 + 5 + 7 + 9` (odd numbers up to 10), ignoring that `self.current` begins at `0` and steps by `2`.
- **Option C (`30`) — Correct:** Matches `2 + 4 + 6 + 8 + 10 = 30`, the exact sequence emitted before `10 >= 10` raises `StopIteration`.
- **Option D (`35`) — Incorrect:** Cannot result from summing strictly even integers and overcounts beyond the `limit` of `10`.

#### Putting It Together
Calling `CustomIterator(10)` initializes `self.limit = 10` and `self.current = 0`. When `sum(numbers)` runs, it calls `numbers.__iter__()` once and then calls `numbers.__next__()` six times:
- Call 1: `0 >= 10` is `False` -> `self.current` becomes `2`, returns `2` (running sum: `2`).
- Call 2: `2 >= 10` is `False` -> `self.current` becomes `4`, returns `4` (running sum: `6`).
- Call 3: `4 >= 10` is `False` -> `self.current` becomes `6`, returns `6` (running sum: `12`).
- Call 4: `6 >= 10` is `False` -> `self.current` becomes `8`, returns `8` (running sum: `20`).
- Call 5: `8 >= 10` is `False` -> `self.current` becomes `10`, returns `10` (running sum: `30`).
- Call 6: `10 >= 10` is `True` -> raises `StopIteration`, which `sum()` catches to return `30` into `result`.""",
                "expected_output": 30,
                "big_o_explanation": "O(N) - The iterator must generate N elements linearly up to the limit, and `sum` processes them in O(N) time.",
                "follow_up_probes": ["How could you rewrite this custom class using a generator function (`yield`)?", "Why does Python require `__iter__` to return `self` for iterators?"]
            }
        ]
    }
