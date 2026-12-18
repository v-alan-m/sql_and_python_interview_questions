import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'scoping', 'closures'],
        "title": "The nonlocal Keyword and Scoping",
        "subtitle": "scoping",
        "description": "Analyze the script below that uses the `nonlocal` keyword:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """def outer_func():
    x = "outer"
    def inner_func():
        nonlocal x
        x = "inner"
    inner_func()
    print(x)

outer_func()""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Review the LEGB (Local, Enclosing, Global, Built-in) rule and what `nonlocal` explicitly targets.",
        "solution_python": 'result = "inner"',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your understanding of Python's LEGB variable resolution scoping rules and closure mutation.\n\n* **Default Scope Behavior:** Normally, if you assign a value to a variable inside a function (`x = \"inner\"`), Python assumes you are creating a completely new local variable. It will shadow the `x` defined in the outer scope, leaving the original `x` untouched.\n* **The `nonlocal` Keyword:** By declaring `nonlocal x` inside `inner_func`, you are explicitly instructing Python: 'Do not create a new local variable. Instead, look up the scope chain to the nearest enclosing function (`outer_func`), find the variable `x` there, and bind my local operations to that existing variable.'\n* **Mutation:** The line `x = \"inner\"` therefore mutates the variable `x` existing in `outer_func`. When `print(x)` is subsequently called in the outer scope, the value has been permanently altered to `'inner'`.\n\nThis is a critical pattern when maintaining state in decorator functions without resorting to class-based objects or risky global variables.",
        "big_o_explanation": "O(1) - Variable resolution and assignment occur in constant time.",
        "mcq_questions": [
             {
                 "question": "What is the output of this script?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "outer", "is_correct": False},
                     {"label": "B", "text": "It raises a SyntaxError.", "is_correct": False},
                     {"label": "C", "text": "inner", "is_correct": True},
                     {"label": "D", "text": "The script has no output.", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** Declaring `nonlocal x` binds `inner_func`'s assignment directly to the enclosing `outer_func` cell variable `x`, so `x = "inner"` mutates it before `print(x)` executes.
- **A — Wrong:** Printing `"outer"` would only happen if `nonlocal x` were omitted so `inner_func` shadowed `x` with a separate local variable.
- **B — Wrong:** `nonlocal x` is syntactically valid here because `x` is defined in an enclosing function scope (`outer_func`), not at module global scope.
- **D — Wrong:** `outer_func()` is explicitly invoked on the final line and executes `print(x)`, producing standard output."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the script below that uses the `nonlocal` keyword:",
                "hint": "Review the LEGB (Local, Enclosing, Global, Built-in) rule and what `nonlocal` explicitly targets.",
                "data": """def outer_func():
    x = "outer"
    def inner_func():
        nonlocal x
        x = "inner"
    inner_func()
    print(x)

outer_func()""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of Python scope (LEGB)", "Knowledge of nonlocal vs global"],
                "solution_code": 'result = "inner"',
                "expected_output": 'inner',
                "big_o_explanation": "O(1) - Constant execution time.",
                "full_explanation": r"""#### 1. Outer Function & Enclosing Variable Setup

**`def outer_func():`**
- `def` — declares the enclosing function that establishes an **E**nclosing scope in Python's LEGB (Local, Enclosing, Global, Built-in) lookup hierarchy.
- `outer_func` — identifier for the outer function.
- `():` — takes zero parameters and opens the indented function body.

**`x = "outer"`**
- `x` — variable bound in `outer_func`'s scope; because `inner_func` references it via `nonlocal`, CPython compiles `x` as a shared **cell variable** rather than an isolated fast local.
- `=` — initializes the cell's reference to the string object `"outer"`.
- `"outer"` — initial string literal value stored in `x` prior to calling `inner_func()`.

#### 2. Nested Closure & `nonlocal` Rebinding

**`def inner_func():`**
- `def` — defines a nested function object each time `outer_func()` runs, capturing a closure reference to `outer_func`'s cell for `x`.
- `inner_func` — local function name inside `outer_func`.
- `():` — takes zero parameters and opens the nested function body.

**`nonlocal x`**
- `nonlocal` — compile-time scope directive instructing Python **not** to create a new local variable `x` inside `inner_func`, and instead to bind reads and writes of `x` to the nearest enclosing non-global function scope (`outer_func`).
- `x` — target identifier that must already exist in an enclosing function scope (otherwise Python raises a `SyntaxError` at compile time).

**`x = "inner"`**
- `x` — resolves to the shared cell variable from `outer_func` due to `nonlocal x`.
- `=` — updates the cell's pointer in place from `"outer"` to `"inner"` instead of creating a shadowed local variable.
- `"inner"` — new string literal now visible to `outer_func` after `inner_func()` returns.

#### 3. Invocation & Output Verification

**`inner_func()`**
- `inner_func()` — executes the nested function inside `outer_func`, triggering the `nonlocal` reassignment that changes the shared cell `x` from `"outer"` to `"inner"`.

**`print(x)`**
- `print(...)` — built-in function writing the string representation of its argument to standard output.
- `x` — reads the current value stored in `outer_func`'s cell variable, which is now `"inner"`.

**`outer_func()`**
- `outer_func()` — top-level call that runs the entire sequence; without this invocation, `outer_func` would only be defined and nothing would print.

#### Option-by-Option Breakdown
- **A — Wrong:** `"outer"` would print only if `nonlocal x` were removed, in which case `x = "inner"` would create a separate local variable inside `inner_func` and leave `outer_func`'s `x` unchanged.
- **B — Wrong:** `nonlocal x` raises `SyntaxError` only when no enclosing function defines `x` (for example, if `x` exists only at global scope); here `outer_func` defines `x`, so compilation succeeds.
- **C — Correct:** `nonlocal x` causes `inner_func()` to rebind `outer_func`'s `x` to `"inner"`, so `print(x)` outputs `inner`.
- **D — Wrong:** The script explicitly calls `outer_func()`, which runs `print(x)` and prints `inner` to stdout.

#### Putting It Together
At module execution time, Python defines `outer_func` and immediately calls `outer_func()`. Inside `outer_func`, Python allocates a closure cell for `x` holding `"outer"`, defines `inner_func` bound to that same cell, and invokes `inner_func()`. Because `inner_func` declares `nonlocal x`, `x = "inner"` replaces the cell's reference with `"inner"`. Control returns to `outer_func`, where `print(x)` reads the updated cell and prints `inner`.""",
                "follow_up_probes": ["What is the difference between `nonlocal` and `global`?"]
            }
        ]
    }
