import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'decorators', 'functions'],
        "title": "Preserving Function Metadata in Decorators",
        "subtitle": "decorators",
        "description": "You are writing a logging decorator for a framework, but users complain that their function docstrings and names are disappearing. Analyze the code below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """import functools

def log_call(func):
    def wrapper(*args, **kwargs):
        \"\"\"Wrapper docstring\"\"\"
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_call
def calculate_tax(amount):
    \"\"\"Calculates standard tax.\"\"\"
    return amount * 0.2

print(calculate_tax.__name__)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Decorators fundamentally replace the target function with the wrapper function. How do you copy the metadata from the original function back to the wrapper?",
        "solution_python": 'result = "Output: wrapper. Fix: Add @functools.wraps(func) directly above the \'def wrapper\' definition to copy the original function\'s metadata."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

To master decorators, you must recognize that the `@decorator` syntax is simply syntactic sugar for `calculate_tax = log_call(calculate_tax)`. 

When `log_call` executes, it dynamically defines and returns a brand-new function called `wrapper`. This `wrapper` function completely overrides the original `calculate_tax` reference. Because it is a completely separate function, it carries its own metadata—namely, its name (`"wrapper"`) and its docstring (`"Wrapper docstring"`).

This is highly problematic for frameworks, introspection tools (like `help()`), and debuggers, which rely heavily on accurate docstrings and function names.

The standard library `functools` provides the solution: `@functools.wraps`.
When you decorate the `wrapper` function with `@wraps(func)`, you are instructing Python to intelligently copy critical dunder attributes (`__module__`, `__name__`, `__qualname__`, `__doc__`, and `__annotations__`) from the original `func` directly onto the `wrapper`. 

This creates a seamless illusion: the function behaves with the new wrapper logic, but introspection tools see the original function's identity.

- Option A is incorrect because `calculate_tax` is unequivocally replaced, so it will output `wrapper`.
- Option C is incorrect because while manually reassigning `wrapper.__name__ = func.__name__` works for the name, it fails to comprehensively copy docstrings, annotations, and other critical metadata.
- Option D is syntactically invalid and misunderstands how decorators accept callable arguments.""",
        "big_o_explanation": "O(1) - Applying `@functools.wraps` performs a simple constant-time attribute copy during function definition.",
        
        "mcq_questions": [
             {
                 "question": "What does the print statement currently output, and how do you fix it at the system level?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "Output: calculate_tax. Fix: No fix needed.", "is_correct": False},
                     {"label": "B", "text": "Output: wrapper. Fix: Add @functools.wraps(func) directly above the 'def wrapper' definition to copy the original function's metadata.", "is_correct": True},
                     {"label": "C", "text": "Output: log_call. Fix: Add wrapper.__name__ = func.__name__ inside the wrapper function body.", "is_correct": False},
                     {"label": "D", "text": "Output: wrapper. Fix: Pass the calculate_tax function as an explicit string to the decorator.", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** `@log_call` rebinds `calculate_tax` to the `wrapper` function object, so `calculate_tax.__name__` prints `wrapper`; placing `@functools.wraps(func)` on `wrapper` copies the original `__name__`, `__doc__`, `__qualname__`, and `__wrapped__` metadata.
- **A — Wrong:** Without `@functools.wraps(func)`, `calculate_tax` points directly to `wrapper`, so `__name__` is `'wrapper'`, not `'calculate_tax'`.
- **C — Wrong:** `log_call` is the outer decorator factory, not the returned function, and mutating `wrapper.__name__` inside `wrapper`'s body only runs after a call and misses docstrings/annotations.
- **D — Wrong:** Passing `calculate_tax` as a string breaks decorator invocation because `log_call` expects a callable function object to execute `func(*args, **kwargs)`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Preserving Function Metadata in Decorators",
                "scenario": "You are writing a logging decorator for a framework, but users complain that their function docstrings and names are disappearing. Analyze the code below:",
                "hint": "Decorators fundamentally replace the target function with the wrapper function. How do you copy the metadata from the original function back to the wrapper?",
                "data": """import functools

def log_call(func):
    def wrapper(*args, **kwargs):
        \"\"\"Wrapper docstring\"\"\"
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_call
def calculate_tax(amount):
    \"\"\"Calculates standard tax.\"\"\"
    return amount * 0.2

print(calculate_tax.__name__)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of function wrappers and metadata", "Proper application of functools.wraps"],
                "solution_code": 'result = "Output: wrapper. Fix: Add @functools.wraps(func) directly above the \'def wrapper\' definition to copy the original function\'s metadata."',
                "expected_output": "Output: wrapper. Fix: Add @functools.wraps(func) directly above the 'def wrapper' definition to copy the original function's metadata.",
                "big_o_explanation": "O(1) - Applying `@functools.wraps` performs a simple constant-time attribute copy during function definition.",
                "full_explanation": r'''#### 1. Imports

**`import functools`**
- `import` — loads a standard library module into the current namespace.
- `functools` — module providing higher-order function utilities, including `functools.wraps`; notably imported here as a hint, yet **unused** in the buggy decorator below.

#### 2. Decorator & Wrapper Definition: `log_call`

**`def log_call(func):`**
- `def log_call` — defines the decorator factory function.
- `(func)` — accepts the target function object (`calculate_tax`) at decoration time; `:` starts the decorator body.

**`def wrapper(*args, **kwargs):`**
- `def wrapper` — creates a brand-new function object whose own `__name__` is `"wrapper"` and whose own `__doc__` is `"Wrapper docstring"`. Because `@functools.wraps(func)` is missing above this line, none of `func`'s metadata is copied onto `wrapper`.
- `(*args, **kwargs)` — collects arbitrary positional arguments into tuple `args` and keyword arguments into dict `kwargs` so the decorator works on any function signature.

**`"""Wrapper docstring"""`**
- String literal appearing as the first statement of `wrapper`; Python automatically binds it to `wrapper.__doc__`, shadowing the decorated function's docstring when introspected.

**`print(f"Calling {func.__name__}")`**
- `f"Calling {func.__name__}"` — f-string reading `func.__name__` from the closure-captured original function (`"calculate_tax"`) when `wrapper` is called.
- `print(...)` — logs the function invocation before forwarding execution (note: this line only runs when `calculate_tax(...)` is actually called, which does not happen in this snippet).

**`return func(*args, **kwargs)`**
- `func(*args, **kwargs)` — unpacks `args` and `kwargs` and invokes the original wrapped function.
- `return` — passes the original function's return value transparently back to the caller.

**`return wrapper`**
- `return wrapper` — hands the newly created `wrapper` function object back to the `@log_call` binding step, replacing the original function name in module scope.

#### 3. Decorated Target Function & Introspection

**`@log_call`**
- `@log_call` — decorator syntactic sugar executed immediately after `def calculate_tax` completes, equivalent to `calculate_tax = log_call(calculate_tax)`.

**`def calculate_tax(amount):`**
- Defines the original function object with `__name__ == "calculate_tax"` and single parameter `amount`, which is passed as `func` to `log_call`.

**`"""Calculates standard tax."""`**
- Docstring attached to the original `calculate_tax.__doc__`, which becomes hidden once `calculate_tax` is rebound to `wrapper`.

**`return amount * 0.2`**
- Computes 20% tax (`amount * 0.2`) and returns the numeric result when invoked.

**`print(calculate_tax.__name__)`**
- `calculate_tax` — now references the `wrapper` function returned by `log_call`, not the original function.
- `.__name__` — reads the function object's name attribute, evaluating to `"wrapper"`.
- `print(...)` — outputs `wrapper` to stdout.

#### Option-by-Option Breakdown

- **A — Wrong:** Claims `calculate_tax` is printed and no fix is needed, overlooking that `@log_call` replaces `calculate_tax` with `wrapper` and overwrites its metadata.
- **B — Correct:** Correctly identifies the runtime output as `wrapper` and prescribes the idiomatic fix: decorating `def wrapper` with `@functools.wraps(func)` so `functools.update_wrapper` copies `__module__`, `__name__`, `__qualname__`, `__doc__`, `__annotations__`, and sets `__wrapped__ = func`.
- **C — Wrong:** `log_call` is never assigned to `calculate_tax` (its return value `wrapper` is), and setting `wrapper.__name__` inside `wrapper`'s body both executes too late (only after a call) and leaves `__doc__` and `__annotations__` broken.
- **D — Wrong:** Passing a string instead of a callable breaks the decorator protocol (`func(*args, **kwargs)` would raise `TypeError: 'str' object is not callable`).

#### Putting It Together

At module import/execution time, Python defines `log_call`, then defines the original `calculate_tax` function and immediately runs `calculate_tax = log_call(calculate_tax)`. `log_call` returns the newly created `wrapper` function without copying any attributes from `func`. Consequently, `print(calculate_tax.__name__)` prints `wrapper`. Adding `@functools.wraps(func)` directly above `def wrapper(*args, **kwargs):` copies all dunder metadata from `func` onto `wrapper` at decoration time, restoring `calculate_tax.__name__ == "calculate_tax"` and `calculate_tax.__doc__ == "Calculates standard tax."`.''',
                "follow_up_probes": ["Can you retrieve the original, unwrapped function if `@functools.wraps` was used?", "How would you handle this in a class-based decorator?"]
            }
        ]
    }
