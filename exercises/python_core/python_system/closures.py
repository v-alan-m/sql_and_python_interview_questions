import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'closures', 'scoping', 'functions'],
        "title": "Lexical Closures",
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
        "hint_python": "Consider what value `outer_func(5)` returns, and what variables that returned function remembers from its environment.",
        "solution_python": 'result = 8',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your understanding of closures in Python.\n\n* **Higher-Order Functions:** `outer_func` is a higher-order function because it returns another function (`inner_func`).\n* **The Closure:** When `outer_func(5)` is called, it creates `inner_func` locally. However, `inner_func` references the variable `x` from its enclosing scope. Python recognizes this and creates a **closure**—a function object that retains the bindings of the free variables that exist in the lexical environment when it is created. It 'remembers' that `x` is 5.\n* **Execution:** `outer_func(5)` returns the `inner_func` closure. Then, we immediately invoke that returned closure with the argument `(3)`. Inside the closure, `x` is 5 (from memory) and `y` is 3 (from the current call), returning `5 + 3 = 8`.\n\nClosures are the foundational concept behind Python decorators and are widely used for data hiding and factory functions.",
        "big_o_explanation": "O(1) - Returning a function and executing an addition are both constant time operations.",
        "mcq_questions": [
             {
                 "question": "What will be the value of the result after executing the above code?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "8", "is_correct": True},
                     {"label": "B", "text": "15", "is_correct": False},
                     {"label": "C", "text": "53", "is_correct": False},
                     {"label": "D", "text": "35", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** Calling `outer_func(5)` returns `inner_func` as a lexical closure that retains `x = 5` in its enclosing cell, so immediately invoking `(3)` binds `y = 3` and evaluates `5 + 3 = 8`.
- **B — Wrong:** `15` assumes multiplication (`5 * 3`) instead of the addition operator (`x + y`) inside `inner_func`.
- **C — Wrong:** `53` assumes string concatenation (`"5" + "3"`) rather than integer addition on `5` and `3`.
- **D — Wrong:** `35` assumes reversed string concatenation (`"3" + "5"`) rather than numeric addition."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the following Python code:",
                "hint": "Consider what value `outer_func(5)` returns, and what variables that returned function remembers from its environment.",
                "data": """def outer_func(x):
    def inner_func(y):
        return x + y
    return inner_func

result = outer_func(5)(3)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of lexical closures", "Understanding of higher-order functions"],
                "solution_code": 'result = 8',
                "expected_output": 8,
                "big_o_explanation": "O(1) - Constant execution time.",
                "full_explanation": r"""#### 1. Outer Factory Function & Nested Closure Definition

**`def outer_func(x):`**
- `def` — declares a higher-order function that constructs and returns another function.
- `outer_func` — identifier bound in the module's global namespace.
- `(x)` — parameter bound in `outer_func`'s local frame; because `inner_func` references `x`, Python compiles `x` into a shared **cell variable** rather than destroying it when `outer_func` returns.

**`def inner_func(y):`**
- `def inner_func` — creates a brand-new function object each time `outer_func` is called, attaching a `__closure__` tuple that holds a cell pointing to `x`.
- `(y)` — local parameter supplied later when the returned closure is invoked.

**`return x + y`**
- `x` — free variable resolved via Python's LEGB (Local -> Enclosing -> Global -> Built-in) lookup from the enclosing closure cell (`5`).
- `+` — integer addition operator combining the captured `x` and the call-time argument `y`.
- `return` — sends the computed sum back to the caller of `inner_func`.

**`return inner_func`**
- `return inner_func` — returns the `inner_func` function object itself (note the absence of parentheses `()`), handing the live closure back to the caller instead of executing it immediately.

#### 2. Chained Invocation & Result Binding

**`result = outer_func(5)(3)`**
- `outer_func(5)` — evaluated first from left to right: binds `x = 5` in a closure cell and returns the `inner_func` closure object.
- `(3)` — immediately invokes that returned closure object with `y = 3`, computing `5 + 3` (`8`).
- `result =` — binds the returned integer `8` to `result`.

#### Option-by-Option Breakdown
- **A (`8`) — Correct:** `outer_func(5)` captures `x = 5`, and invoking the returned closure with `(3)` computes `5 + 3 = 8`.
- **B (`15`) — Wrong:** Applies multiplication (`5 * 3`) instead of the `x + y` addition in `inner_func`.
- **C (`53`) — Wrong:** Treats integer literals `5` and `3` as strings concatenated as `'5' + '3'`.
- **D (`35`) — Wrong:** Concatenates the arguments as strings in reverse order (`'3' + '5'`) instead of adding two `int` values.

#### Putting It Together
First, `outer_func(5)` runs, stores `5` in a heap-allocated closure cell for `x`, creates `inner_func` referencing that cell, and returns `inner_func` while `outer_func`'s stack frame exits. Second, the trailing `(3)` calls that returned `inner_func` with `y = 3`, which dereferences `x` (`5`) from its `__closure__`, computes `5 + 3 = 8`, and assigns `8` to `result`.""",
                "follow_up_probes": ["Can a closure modify the value of a variable in its enclosing scope? If so, how?"]
            }
        ]
    }
