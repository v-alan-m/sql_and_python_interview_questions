import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['python-core', 'python', 'mcq', 'functions', 'decorators'],
        "title": "First-Class Functions",
        "subtitle": "first-class-functions",
        "description": "Consider the following Python function implementing a custom map operation:",
        "difficulty_level": "easy",
        "source_inspiration": "Anki Deck",
        "data": """def custom_map(func, lst):
    return [func(item) for item in lst]

def add_ten(num):
    return num + 10

numbers = [1, 2, 3, 4, 5]
result = custom_map(add_ten, numbers)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Notice how the `add_ten` function is passed without parentheses. It is being executed dynamically inside `custom_map` via a list comprehension.",
        "solution_python": "result = [11, 12, 13, 14, 15]",
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

One of Python's most powerful paradigms is that **functions are first-class citizens**. This means that under the hood, a function is just an object (specifically, an instance of the `function` class). 

Because functions are just objects, you can do anything with them that you would do with an integer or a string:
1. Assign them to variables.
2. Store them in data structures (like lists or dictionaries).
3. **Pass them as arguments to other functions** (Higher-Order Functions).
4. Return them from other functions (Closures/Decorators).

In this script, `add_ten` is passed to `custom_map` as an argument without parentheses. We are passing the *reference* to the function, not invoking it.

Inside `custom_map`, the list comprehension `[func(item) for item in lst]` iterates through `[1, 2, 3, 4, 5]`. For each `item`, it invokes the passed function (`add_ten(item)`). 
- `add_ten(1)` -> 11
- `add_ten(2)` -> 12
- `add_ten(3)` -> 13
- `add_ten(4)` -> 14
- `add_ten(5)` -> 15

The resulting list is `[11, 12, 13, 14, 15]`. This mimics the behavior of Python's built-in `map()` function.

- Option A is incorrect as it multiplies by 10 instead of adding 10.
- Option C is incorrect as it returns the original list unmodified.
- Option D is incorrect as it adds 20 instead of 10.""",
        "big_o_explanation": "O(N) - The list comprehension must iterate through each of the N items in the list exactly once.",
        
        "mcq_questions": [
             {
                 "question": "What will be the output of the result list?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "[10, 20, 30, 40, 50]", "is_correct": False},
                     {"label": "B", "text": "[11, 12, 13, 14, 15]", "is_correct": True},
                     {"label": "C", "text": "[1, 2, 3, 4, 5]", "is_correct": False},
                     {"label": "D", "text": "[21, 22, 23, 24, 25]", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Passing the first-class function object `add_ten` (without parentheses) into `custom_map` invokes `add_ten(item)` on every element of `[1, 2, 3, 4, 5]`, adding `10` to each to produce `[11, 12, 13, 14, 15]`.
- **A — Wrong:** `[10, 20, 30, 40, 50]` multiplies each element by `10`, whereas `add_ten` computes `num + 10`.
- **C — Wrong:** `[1, 2, 3, 4, 5]` is the unmodified input list, ignoring the `add_ten(item)` transformation inside the comprehension.
- **D — Wrong:** `[21, 22, 23, 24, 25]` adds `20` to each item instead of `10`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "First-Class Functions",
                "scenario": "Consider the following Python function implementing a custom map operation:",
                "hint": "Notice how the `add_ten` function is passed without parentheses. It is being executed dynamically inside `custom_map` via a list comprehension.",
                "data": """def custom_map(func, lst):
    return [func(item) for item in lst]

def add_ten(num):
    return num + 10

numbers = [1, 2, 3, 4, 5]
result = custom_map(add_ten, numbers)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of functions as first-class objects", "Ability to trace higher-order function execution and list comprehensions"],
                "solution_code": "result = [11, 12, 13, 14, 15]",
                "expected_output": [11, 12, 13, 14, 15],
                "big_o_explanation": "O(N) - The list comprehension must iterate through each of the N items in the list exactly once.",
                "full_explanation": r"""#### 1. Higher-Order Function: `custom_map`

**`def custom_map(func, lst):`**
- `def custom_map` — declares a **higher-order function** (a function that accepts another function as an argument).
- `func` — parameter expecting a callable object (here, the function reference `add_ten`).
- `lst` — parameter expecting an iterable of values to transform; `:` starts the function body.

**`return [func(item) for item in lst]`**
- `return` — hands the newly constructed list back to the caller.
- `[` ... `]` — list comprehension building a fresh `list` without mutating the original `lst`.
- `for item in lst` — iterates sequentially through every element in `lst`.
- `func(item)` — dynamically invokes the passed-in callable `func` on each `item`, collecting each return value into the output list.

#### 2. First-Class Callback Function: `add_ten`

**`def add_ten(num):`**
- `def add_ten` — creates a `function` object bound to the identifier `add_ten`.
- `(num)` — single numeric parameter; `:` opens the body.

**`return num + 10`**
- `num + 10` — adds integer literal `10` to `num`.
- `return` — returns the incremented number to `custom_map`'s list comprehension.

#### 3. Input Data & Function Reference Invocation

**`numbers = [1, 2, 3, 4, 5]`**
- `numbers` — binds a 5-element input list of integers.

**`result = custom_map(add_ten, numbers)`**
- `add_ten` — passed **without parentheses** so Python passes the first-class function object itself rather than calling it immediately (calling `add_ten()` with no arguments would raise `TypeError`).
- `numbers` — passed as the second argument `lst`.
- `result =` — binds the returned list `[11, 12, 13, 14, 15]` to `result`.

#### Option-by-Option Breakdown

- **A (`[10, 20, 30, 40, 50]`) — Wrong:** Applies multiplication (`num * 10`) instead of the addition (`num + 10`) defined in `add_ten`.
- **B (`[11, 12, 13, 14, 15]`) — Correct:** Applies `add_ten` to each of the five elements (`1+10`, `2+10`, `3+10`, `4+10`, `5+10`), producing `[11, 12, 13, 14, 15]`.
- **C (`[1, 2, 3, 4, 5]`) — Wrong:** Leaves the original `numbers` list unchanged, as if `func(item)` were never called.
- **D (`[21, 22, 23, 24, 25]`) — Wrong:** Adds `20` to each element (as if `add_ten` were applied twice), whereas `custom_map` calls `func(item)` once per element.

#### Putting It Together

Python binds `custom_map`, `add_ten`, and `numbers = [1, 2, 3, 4, 5]`, then invokes `custom_map(add_ten, numbers)`. Inside `custom_map`, the list comprehension calls `add_ten(1) -> 11`, `add_ten(2) -> 12`, `add_ten(3) -> 13`, `add_ten(4) -> 14`, and `add_ten(5) -> 15`, assembling the new list `[11, 12, 13, 14, 15]` and binding it to `result` while leaving `numbers` untouched.""",
                "follow_up_probes": ["Can you rewrite this using Python's built-in `map()` and a `lambda` function?", "What is the difference between a first-class function and a higher-order function?"]
            }
        ]
    }
