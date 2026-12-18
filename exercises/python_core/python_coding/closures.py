import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'closures', 'scoping', 'functions'],
        "title": "Lexical Scoping and Closures",
        "subtitle": "closures",
        "description": "Consider the following Python code:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """def outer_func(x):
    def inner_func(y):
        return x + y
    return inner_func

result = outer_func(5)(3)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Notice that `outer_func(5)` returns a function. The `(3)` immediately calls that returned function. What value of `x` does `inner_func` remember?",
        "solution_python": "result = 8",
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

This exercise targets the concept of **Closures**. A closure occurs when an inner function "closes over" or remembers the state of variables in its enclosing scope, even after the outer function has finished executing.

When we evaluate `outer_func(5)`:
1. Python creates the local variable `x = 5`.
2. Python defines the nested function `inner_func(y)`.
3. Because `inner_func` references `x`, Python creates a closure binding the value `5` to the `x` variable inside `inner_func`'s `__closure__` attribute.
4. The outer function returns the *reference* to `inner_func` and immediately exits. The local scope of `outer_func` is destroyed, but the bound value of `x` survives inside the closure.

The second set of parentheses `(3)` immediately invokes that returned function, passing `3` as `y`.
Inside `inner_func`, it evaluates `x + y`. It pulls `x` (which is `5`) from its closure, and uses the local argument `y` (which is `3`). `5 + 3 = 8`.

Closures are the foundational mechanism that allows function decorators to work in Python.

- Option B, C, and D are incorrect as they evaluate different arithmetic combinations not represented by `5 + 3`.""",
        "big_o_explanation": "O(1) - Defining and executing the closure operates in constant time.",
        
        "mcq_questions": [
             {
                 "question": "What will be the value of the result after executing the closure code?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "8", "is_correct": True},
                     {"label": "B", "text": "15", "is_correct": False},
                     {"label": "C", "text": "53", "is_correct": False},
                     {"label": "D", "text": "35", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** `outer_func(5)` returns `inner_func` with `x = 5` captured in its closure cell, and the chained call `(3)` binds `y = 3`, evaluating `5 + 3` to `8`.
- **B — Wrong:** `15` would result from multiplying `5 * 3`, whereas `inner_func` performs addition (`x + y`).
- **C — Wrong:** `53` would result from string concatenation (`"5" + "3"`), but both arguments `5` and `3` are integers.
- **D — Wrong:** `35` reverses the digits as strings (`"3" + "5"`), ignoring both integer arithmetic and the addition operator."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Lexical Scoping and Closures",
                "scenario": "Consider the following Python code:",
                "hint": "Notice that `outer_func(5)` returns a function. The `(3)` immediately calls that returned function. What value of `x` does `inner_func` remember?",
                "data": """def outer_func(x):
    def inner_func(y):
        return x + y
    return inner_func

result = outer_func(5)(3)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of function closures", "Knowledge of lexical scoping and variable lifetime"],
                "solution_code": "result = 8",
                "expected_output": 8,
                "big_o_explanation": "O(1) - Defining and executing the closure operates in constant time.",
                "full_explanation": r"""#### 1. Enclosing Function & Nested Closure Definition

**`def outer_func(x):`**
- `def` — Python keyword declaring a function object in the current namespace.
- `outer_func` — enclosing (factory) function name that creates and returns a configured inner function.
- `(x)` — parameter bound in `outer_func`'s local scope; because `inner_func` references `x`, Python compiles `x` as a **cell variable** rather than a normal stack-only local so it can outlive `outer_func`'s return.
- `:` — terminates the function header and opens the indented suite.

**`def inner_func(y):`**
- `def` — creates a brand-new `inner_func` function object each time `outer_func` is called.
- `inner_func` — nested function name defined inside `outer_func`'s scope.
- `(y)` — local parameter supplied later when the returned closure is invoked; `:` starts the inner function body.

**`return x + y`**
- `return` — exits `inner_func` and hands the evaluated expression back to its caller.
- `x` — **free variable** resolved via Python's LEGB (Local → Enclosing → Global → Built-in) rule from `inner_func.__closure__`, where `outer_func`'s bound value `5` is stored in a `cell` object.
- `+` — integer addition operator (not string concatenation, because both operands are `int`).
- `y` — local parameter passed into `inner_func` at call time (`3`).

**`return inner_func`**
- `return` — exits `outer_func` and hands back the `inner_func` function **object itself** (note the absence of `()`—it is not called here).
- `inner_func` — carries its attached `__closure__` tuple referencing the `cell` holding `x = 5`, even after `outer_func`'s activation frame finishes.

#### 2. Chained Invocation & Result Binding

**`result = outer_func(5)(3)`**
- `outer_func(5)` — evaluates first (left-to-right call chaining): enters `outer_func` with `x = 5`, constructs `inner_func` capturing `x = 5`, and returns that callable function object.
- `(3)` — immediately invokes the returned `inner_func` object with `y = 3`, executing `x + y` (`5 + 3` → `8`).
- `result =` — binds the final integer `8` to the variable `result`.

#### Option-by-Option Breakdown

- **A (`8`) — Correct:** `outer_func(5)` captures `x = 5` in a closure cell and returns `inner_func`; calling it with `(3)` computes `5 + 3 = 8`.
- **B (`15`) — Wrong:** Misreads `+` as multiplication (`5 * 3 = 15`).
- **C (`53`) — Wrong:** Treats integer arguments as strings and concatenates `"5" + "3"` instead of performing numeric addition.
- **D (`35`) — Wrong:** Concatenates the arguments in reverse order (`"3" + "5"`), which neither matches the integer types nor the `+` arithmetic operation.

#### Putting It Together

Execution starts at `outer_func(5)(3)`. Python first calls `outer_func(5)`, allocating a closure cell containing `x = 5`, creating `inner_func` with `__closure__` pointing to that cell, and returning `inner_func` while popping `outer_func`'s call frame. Next, `(3)` calls that returned `inner_func(3)`, binding `y = 3`, reading `x = 5` out of its closure cell, computing `5 + 3 = 8`, and storing `8` in `result`.""",
                "follow_up_probes": ["Where exactly does Python store the bound variable `x` on the function object?", "How does the `nonlocal` keyword interact with closures?"]
            }
        ]
    }
