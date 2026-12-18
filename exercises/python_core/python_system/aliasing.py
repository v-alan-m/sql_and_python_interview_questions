import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'memory', 'references'],
        "title": "Understanding Object Aliasing",
        "subtitle": "aliasing",
        "description": "Consider the following Python code:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """class Sample:
    def __init__(self):
        self._data = []

    def add_data(self, value):
        self._data.append(value)

    def get_data(self):
        return self._data

sample1 = Sample()
sample2 = sample1
sample1.add_data(10)
sample2.add_data(20)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Think about what happens in memory when you assign `sample2 = sample1`.",
        "solution_python": 'result = "[10, 20]"',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question tests your understanding of object references and aliasing in Python.\n\n* **Assignment Operator:** In Python, the assignment operator `=` does not create a copy of the object. When executing `sample2 = sample1`, `sample2` simply becomes an alias for the exact same instance in memory that `sample1` refers to.\n* **Shared State:** Because both variables point to the same `Sample` object, they share the same internal `_data` list. \n* **Mutating Operations:** Calling `add_data(10)` via `sample1` appends `10` to this shared list. Subsequently, calling `add_data(20)` via `sample2` appends `20` to the same list. \n\nTherefore, accessing the list through either reference will yield `[10, 20]`.",
        "big_o_explanation": "O(1) - Appending to a list is an O(1) operation on average. Variable assignment simply copies the reference, which is also O(1).",

        # --- MULTICHOICE CONCEPTUAL QUESTIONS ---
        "mcq_questions": [
             {
                 "question": "What will be the output of `print(sample1.get_data())`?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "[10, 20]", "is_correct": True},
                     {"label": "B", "text": "[10]", "is_correct": False},
                     {"label": "C", "text": "[20]", "is_correct": False},
                     {"label": "D", "text": "None of the above", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** In Python, `sample2 = sample1` copies the object reference rather than cloning the `Sample` instance, so both names alias the same object and mutate the same `_data` list to `[10, 20]`.
- **B — Wrong:** `[10]` would only occur if `sample2` referenced an independent copy of `Sample` instead of sharing `sample1._data`.
- **C — Wrong:** `[20]` ignores that `sample1.add_data(10)` already appended `10` to the shared list before `sample2.add_data(20)` ran.
- **D — Wrong:** `sample1.get_data()` returns the mutated list `[10, 20]`, which directly matches option A."""
             }
        ],

        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the following Python code:",
                "hint": "Think about what happens in memory when you assign `sample2 = sample1`.",
                "data": """class Sample:
    def __init__(self):
        self._data = []

    def add_data(self, value):
        self._data.append(value)

    def get_data(self):
        return self._data

sample1 = Sample()
sample2 = sample1
sample1.add_data(10)
sample2.add_data(20)""",
                "hide_data": False,
                "evaluation_criteria": ["Lead Engineer Concept 1", "Deep understanding of object references"],
                "solution_code": 'result = "[10, 20]"',
                "expected_output": '[10, 20]',
                "big_o_explanation": "O(1) - Modifying a shared list reference is O(1).",
                "full_explanation": r"""#### 1. Class Definition & Instance State (`Sample`)

**`class Sample:`**
- `class` — keyword defining a new user-defined type (blueprint) for objects allocated on the heap.
- `Sample` — PascalCase class name that creates a callable constructor returning distinct `Sample` instances; `:` opens the class body.

**`def __init__(self):`**
- `def` — declares an instance method bound to the `Sample` class.
- `__init__` — Python's initializer dunder method invoked automatically right after a new `Sample` instance is allocated.
- `(self)` — receives a reference to the newly created `Sample` object so attributes attach to that specific instance.

**`self._data = []`**
- `self._data` — creates an instance attribute named `_data` (leading underscore signals internal/private-by-convention state) stored inside the instance's `__dict__`.
- `= []` — binds `_data` to a brand-new, empty, mutable `list` object owned by this `Sample` instance.

#### 2. Mutator & Accessor Methods

**`def add_data(self, value):`**
- `add_data` — mutator method that updates the instance's internal list in place.
- `(self, value)` — `self` identifies the target `Sample` object, and `value` accepts the element to append (`10` or `20`).

**`self._data.append(value)`**
- `self._data` — looks up the mutable `list` stored on the receiver instance.
- `.append(value)` — mutates that existing list in place in amortized O(1) time without replacing the list object or creating a copy.

**`def get_data(self):`**
- `get_data` — accessor method taking only `self` to expose the stored list.

**`return self._data`**
- `return` — hands back a direct reference to the instance's `_data` list to the caller (`print(sample1.get_data())`).

#### 3. Object Instantiation, Aliasing & Shared Mutation

**`sample1 = Sample()`**
- `Sample()` — allocates one `Sample` instance on the heap and runs `__init__`, initializing its `_data` list to `[]`.
- `sample1 =` — binds the local name `sample1` to that object's memory address (reference).

**`sample2 = sample1`**
- `sample2 = sample1` — copies only the **reference** held by `sample1`, NOT the underlying object; no `__init__` call or memory clone happens (`sample1 is sample2` evaluates to `True`).
- Both `sample1` and `sample2` are now aliases pointing to the exact same `Sample` object and its single `_data` list.

**`sample1.add_data(10)`**
- Resolves `sample1` to the shared `Sample` instance and invokes `add_data(10)`, mutating the shared `_data` list from `[]` to `[10]`.

**`sample2.add_data(20)`**
- Resolves `sample2` to that **same** `Sample` instance and invokes `add_data(20)`, appending `20` to the same `_data` list so it becomes `[10, 20]`.

#### Option-by-Option Breakdown
- **A (`[10, 20]`) — Correct:** Because `sample2` is an alias for `sample1`, both `.add_data()` calls mutate the exact same `_data` list, so `sample1.get_data()` returns `[10, 20]`.
- **B (`[10]`) — Wrong:** Assumes `sample2 = sample1` performed a value copy (as in C++ copy constructors) that isolated `sample2.add_data(20)` from `sample1`.
- **C (`[20]`) — Wrong:** Assumes `sample2.add_data(20)` overwrote `self._data` instead of calling `.append()`, discarding `10`.
- **D (`None of the above`) — Wrong:** Option A matches the exact list returned by `sample1.get_data()`.

#### Putting It Together
Calling `Sample()` allocates one object at address `X` with `_data = []` and binds `sample1 -> X`. Executing `sample2 = sample1` creates a second name pointing to the same object (`sample2 -> X`). Next, `sample1.add_data(10)` mutates `X._data` in place to `[10]`, and `sample2.add_data(20)` mutates the very same `X._data` in place to `[10, 20]`. Finally, `print(sample1.get_data())` reads `X._data` and prints `[10, 20]`.""",
                "follow_up_probes": ["How would you create a deep copy of the Sample object if needed?"]
            }
        ]
    }
