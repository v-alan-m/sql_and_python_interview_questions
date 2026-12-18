import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['python-core', 'python', 'mcq', 'memory', 'references'],
        "title": "Object References and Mutability",
        "subtitle": "references",
        "description": "Consider the following Python code:",
        "difficulty_level": "easy",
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
        "hint_python": "When you assign `sample2 = sample1`, are you creating a brand new object, or are you creating an alias (a new name tag) pointing to the exact same object in memory?",
        "solution_python": "result = [10, 20]",
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

A fundamental concept in Python is that variables are not buckets that hold data; they are **labels (references)** pointing to objects in memory.

When the line `sample1 = Sample()` executes, Python allocates memory for a new `Sample` instance on the heap and creates a label named `sample1` that points to it. This instance initializes an empty list `_data = []`.

When the line `sample2 = sample1` executes, Python **does not** create a copy of the `Sample` object. Instead, it creates a second label, `sample2`, and attaches it to the exact same object in memory that `sample1` is pointing to. 

This is known as **aliasing**. Because `sample1` and `sample2` point to the identical instance:
1. `sample1.add_data(10)` accesses the instance's `_data` list and appends `10`. The list is now `[10]`.
2. `sample2.add_data(20)` accesses the *same instance's* `_data` list and appends `20`. The list is now `[10, 20]`.

Since both variables operate on the same shared state, calling `sample1.get_data()` returns the fully modified list `[10, 20]`.

- Option B ([10]) is incorrect because it implies `sample2` modified a different object.
- Option C ([20]) is incorrect because it implies `sample1` modifications were overwritten or isolated.
- Option D (None of the above) is incorrect as the behavior is completely deterministic.""",
        "big_o_explanation": "O(1) - Reference assignment and list appends are constant-time operations.",
        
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
                 "explanation": r"""**Why A is correct:** Assignment `sample2 = sample1` binds a second name (alias) to the exact same `Sample` instance in memory rather than copying it, so appending `10` via `sample1` and `20` via `sample2` mutates the same `_data` list into `[10, 20]`.
- **B — Wrong:** `[10]` would only occur if `sample2` pointed to an independent deep copy of `sample1` with its own separate `_data` list.
- **C — Wrong:** `[20]` assumes `sample2.add_data(20)` overwrote `_data` instead of calling `.append()`, which adds to the existing list without discarding `10`.
- **D — Wrong:** The runtime behavior is fully deterministic and produces `[10, 20]`, which matches Option A."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Object References and Mutability",
                "scenario": "Consider the following Python code:",
                "hint": "When you assign `sample2 = sample1`, are you creating a brand new object, or are you creating an alias (a new name tag) pointing to the exact same object in memory?",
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
                "evaluation_criteria": ["Understanding of object references vs deep copies", "Recognizing side effects on mutable shared state"],
                "solution_code": "result = [10, 20]",
                "full_explanation": r"""#### 1. Class Definition & Mutable State (`Sample`)

**`class Sample:`**
- `class Sample:` — defines a mutable user-defined class that wraps an internal Python list.

**`def __init__(self):`**
- `def __init__(self):` — instance initializer executed automatically when `Sample()` constructs a new object; `self` refers to the newly allocated instance.

**`self._data = []`**
- `self._data` — attaches a protected-by-convention (`_` prefix) instance attribute directly to `self`'s attribute dictionary (`self.__dict__`).
- `= []` — allocates a fresh, empty **mutable** `list` object on the heap belonging to this specific `Sample` instance.

**`def add_data(self, value):`**
- `def add_data(self, value):` — defines a mutator method taking `self` (the target `Sample` instance) and `value` (the item to insert).

**`self._data.append(value)`**
- `self._data.append(value)` — invokes `list.append()` to mutate the underlying `_data` list **in place** in amortized `O(1)` time without rebinding `self._data` to a new list. Any alias pointing to the same `Sample` instance immediately observes this mutation.

**`def get_data(self):`**
- `def get_data(self):` — defines an accessor method on `Sample`.

**`return self._data`**
- `return self._data` — returns a direct reference to the instance's live `_data` list (not a defensive copy).

#### 2. Instantiation, Aliasing & Shared Mutation

**`sample1 = Sample()`**
- `Sample()` — allocates one `Sample` object on the heap (say at address `0xA0`) and runs `__init__`, creating one empty list `[]` stored at `0xA0._data`.
- `sample1 =` — binds the variable name `sample1` as a reference pointing to `0xA0`.

**`sample2 = sample1`**
- `sample2 = sample1` — copies the **object reference**, NOT the object itself. No second `Sample` instance or second `_data` list is allocated; `sample1` and `sample2` are now aliases pointing to the exact same object (`sample1 is sample2` is `True`).

**`sample1.add_data(10)`**
- `sample1.add_data(10)` — looks up `0xA0` through `sample1` and appends `10` in place to `0xA0._data`. The shared list is now `[10]`.

**`sample2.add_data(20)`**
- `sample2.add_data(20)` — follows `sample2` to the **identical** `Sample` instance `0xA0` and appends `20` in place to the same `0xA0._data` list. The shared list is now `[10, 20]`.

#### Option-by-Option Breakdown
- **Option A (`[10, 20]`) — Correct:** Both `sample1` and `sample2` reference the single `Sample` instance and its single `_data` list, so `print(sample1.get_data())` prints `[10, 20]`.
- **Option B (`[10]`) — Incorrect:** Falsely assumes `sample2 = sample1` performed a deep copy giving `sample2` an isolated `_data` list.
- **Option C (`[20]`) — Incorrect:** Falsely assumes `sample2.add_data(20)` replaced or reset `_data` rather than appending to it.
- **Option D (`None of the above`) — Incorrect:** Python's reference semantics deterministically yield `[10, 20]`, directly matching Option A.

#### Putting It Together
`sample1 = Sample()` creates a single `Sample` object on the heap with `_data = []`. Executing `sample2 = sample1` attaches a second label to that exact same heap address (`id(sample1) == id(sample2)`). Consequently, `sample1.add_data(10)` mutates `_data` to `[10]`, `sample2.add_data(20)` mutates the same `_data` to `[10, 20]`, and calling `print(sample1.get_data())` outputs `[10, 20]`.""",
                "expected_output": [10, 20],
                "big_o_explanation": "O(1) - Reference assignment and list appends are constant-time operations.",
                "follow_up_probes": ["How would you rewrite this code to ensure `sample2` gets an independent copy of the object?", "Does `copy.copy()` create an independent copy of `_data` inside the class?"]
            }
        ]
    }
