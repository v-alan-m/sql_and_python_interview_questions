import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'decorators', 'functions'],
        "title": "Decorators",
        "subtitle": "Decorators",
        "description": "You are writing a logging decorator for a framework, but users complain that their function docstrings and names are disappearing. Analyze the code below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
import functools

def log_call(func):
    def wrapper(*args, **kwargs):
        \"\"\"Wrapper docstring\"\"\"
        print(f\"Calling {func.__name__}\")
        return func(*args, **kwargs)
    return wrapper

@log_call
def calculate_tax(amount):
    \"\"\"Calculates standard tax.\"\"\"
    return amount * 0.2

print(calculate_tax.__name__)""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": """result = "Output: wrapper. Fix: Add @functools.wraps(func) directly above the 'def wrapper' definition to copy the original function's metadata." """,
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question tests your mastery of the Decorator design pattern and Python introspection. When building SDKs or frameworks, decorators are essential, but poorly written ones destroy developer experience by obfuscating debugging information.

Here is why this happens and how to fix it:
1. **The Replacement:** A decorator like `@log_call` essentially executes `calculate_tax = log_call(calculate_tax)`. The original `calculate_tax` function is completely replaced by the `wrapper` function returned by the decorator.
2. **Lost Metadata:** Because the variable now points to the `wrapper` function, any introspection tool (like calling `help()`, checking `__name__`, or reading stack traces) will see the name "wrapper" and the "Wrapper docstring". The original function's identity is lost.
3. **The Solution:** The standard library provides `functools.wraps`. By applying `@wraps(func)` to your inner wrapper function, Python safely copies crucial metadata (`__module__`, `__name__`, `__qualname__`, `__doc__`, and type annotations) from the original function over to the wrapper. 

Always mandate the use of `functools.wraps` in code reviews to ensure logs, stack traces, and IDE tooltips remain accurate and developer-friendly.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "What does the print statement currently output, and how do you fix it at the system level?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """Output: calculate_tax. Fix: No fix needed.""", "is_correct": False},
                     {"label": "B", "text": """Output: wrapper. Fix: Add @functools.wraps(func) directly above the 'def wrapper' definition to copy the original function's metadata.""", "is_correct": True},
                     {"label": "C", "text": """Output: log_call. Fix: Add wrapper.__name__ = func.__name__ inside the wrapper function body.""", "is_correct": False},
                     {"label": "D", "text": """Output: wrapper. Fix: Pass the calculate_tax function as an explicit string to the decorator.""", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Applying `@log_call` rebinds `calculate_tax` to the returned `wrapper` function, so `calculate_tax.__name__` prints `wrapper`; placing `@functools.wraps(func)` above `def wrapper` copies `__name__`, `__doc__`, `__qualname__`, `__module__`, `__annotations__`, and sets `__wrapped__` at decoration time.
- **A — Wrong:** Without `@functools.wraps(func)`, `calculate_tax` points to `wrapper` rather than the original function, so `calculate_tax.__name__` outputs `wrapper` instead of `calculate_tax`.
- **C — Wrong:** `log_call` returns `wrapper` (not itself), and assigning `wrapper.__name__` inside `wrapper`'s body both runs too late (only after calling the decorated function) and misses other metadata like `__doc__` and `__wrapped__`.
- **D — Wrong:** A decorator must receive the callable function object itself so `wrapper` can invoke `func(*args, **kwargs)`; passing a string breaks execution and cannot preserve metadata."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "You are writing a logging decorator for a framework, but users complain that their function docstrings and names are disappearing. Analyze the code below:",
                "hint": "When a decorator wraps a function, what happens to the original function's name and docstring unless explicitly preserved?",
                "data": """\
import functools

def log_call(func):
    def wrapper(*args, **kwargs):
        \"\"\"Wrapper docstring\"\"\"
        print(f\"Calling {func.__name__}\")
        return func(*args, **kwargs)
    return wrapper

@log_call
def calculate_tax(amount):
    \"\"\"Calculates standard tax.\"\"\"
    return amount * 0.2

print(calculate_tax.__name__)""",
                "evaluation_criteria": ["Understanding of the Decorator pattern", "Fluency with functools and introspection", "Commitment to Developer Experience (DX)"],
                "solution_code": """result = "Output: wrapper. Fix: Add @functools.wraps(func) directly above the 'def wrapper' definition to copy the original function's metadata." """,
                "expected_output": "Output: wrapper. Fix: Add @functools.wraps(func) directly above the 'def wrapper' definition to copy the original function's metadata.",
                "big_o_explanation": "O(1) Time/Space overhead. The decorator simply adds a thin execution wrapper.",
                "full_explanation": r'''#### 1. Module Import

**`import functools`**
- `import` — loads Python's standard library `functools` module into the current namespace.
- `functools` — provides higher-order function utilities, specifically `functools.wraps`, which is imported here as the standard fix for preserving wrapped-function metadata (though it has not yet been applied to `wrapper` in the buggy snippet).

#### 2. Decorator Definition: `log_call`

**`def log_call(func):`**
- `def` — declares the outer decorator function.
- `log_call` — decorator name applied with `@log_call` at function-definition time.
- `(func)` — accepts the target function object (here, the original `calculate_tax` function) and captures it in a closure for `wrapper`; `:` opens the decorator body.

**`def wrapper(*args, **kwargs):`**
- `def wrapper` — defines the inner replacement function that will be returned and bound to the decorated function's name.
- `*args` — collects any number of positional arguments into a tuple so `log_call` works with functions of any signature.
- `**kwargs` — collects any number of keyword arguments into a dictionary for full signature forwarding; `:` opens the wrapper body.
- *Missing safeguard:* Placing `@functools.wraps(func)` immediately above this line would copy `__name__`, `__doc__`, `__qualname__`, `__module__`, `__annotations__`, and `__dict__` from `func` onto `wrapper`, while setting `wrapper.__wrapped__ = func`.

**`"""Wrapper docstring"""`**
- Triple-quoted string literal as the first statement of `wrapper` — sets `wrapper.__doc__` to `"Wrapper docstring"`, which shadows the original function's docstring when `@functools.wraps(func)` is omitted.

**`print(f"Calling {func.__name__}")`**
- `print(...)` — logs the invocation to standard output whenever the decorated function is called.
- `f"Calling {func.__name__}"` — f-string interpolating `func.__name__` from the closed-over original function object; note that inside the call, `func` still knows its own name, even though external callers inspecting `calculate_tax.__name__` see `wrapper`.

**`return func(*args, **kwargs)`**
- `return` — forwards the original function's return value back to the caller so the decorator stays transparent to return types.
- `func(*args, **kwargs)` — invokes the closed-over original function, unpacking `*args` positionally and `**kwargs` by keyword.

**`return wrapper`**
- `return wrapper` — returns the newly created `wrapper` function object (without calling it) so Python can rebind the decorated function's identifier to `wrapper`.

#### 3. Decorated Function: `calculate_tax`

**`@log_call`**
- `@log_call` — decorator syntactic sugar applied immediately after `calculate_tax` is defined, equivalent to executing `calculate_tax = log_call(calculate_tax)`.

**`def calculate_tax(amount):`**
- `def calculate_tax(amount):` — creates the original function object with `__name__ == "calculate_tax"` and single parameter `amount`, then immediately passes it into `log_call`.

**`"""Calculates standard tax."""`**
- Docstring literal assigned to the original function's `__doc__` attribute, which becomes hidden behind `"Wrapper docstring"` once `calculate_tax` is rebound to `wrapper`.

**`return amount * 0.2`**
- `amount * 0.2` — multiplies the input numeric value by the 20% tax rate `0.2`.
- `return` — returns the computed tax amount to `wrapper`, which returns it to the caller.

#### 4. Introspection & Output

**`print(calculate_tax.__name__)`**
- `calculate_tax` — now references the `wrapper` function returned by `log_call`, not the original `calculate_tax` function.
- `.__name__` — reads the function object's name attribute, which resolves to `"wrapper"`.
- `print(...)` — outputs `wrapper` to stdout; adding `@functools.wraps(func)` directly above `def wrapper(*args, **kwargs):` updates `wrapper.__name__` to `"calculate_tax"` and `wrapper.__doc__` to `"Calculates standard tax."`.

#### Option-by-Option Breakdown

- **A — Incorrect:** Because `@log_call` replaces `calculate_tax` with `wrapper` without copying metadata, `calculate_tax.__name__` prints `wrapper`, not `calculate_tax`.
- **B — Correct:** `calculate_tax` currently points to `wrapper` (printing `wrapper`), and decorating `wrapper` with `@functools.wraps(func)` is the standard, system-level fix that preserves `__name__`, `__doc__`, signature metadata, and `__wrapped__`.
- **C — Incorrect:** `log_call` returns `wrapper` (never `log_call` itself), and mutating `wrapper.__name__ = func.__name__` inside `wrapper` would only run after a call occurs while still leaving `__doc__` and other introspection attributes broken.
- **D — Incorrect:** Passing `"calculate_tax"` as a string prevents `wrapper` from calling `func(*args, **kwargs)` and does not preserve function metadata.

#### Putting It Together

When Python executes the script from top to bottom, `import functools` loads the module and `def log_call(func):` defines the decorator factory. Upon reaching `@log_call` over `def calculate_tax(amount):`, Python constructs the original `calculate_tax` function, invokes `log_call(calculate_tax)`, closes over `func`, constructs `wrapper` (with `__name__ = "wrapper"` and `__doc__ = "Wrapper docstring"`), and rebinds the module-level name `calculate_tax` to `wrapper`. Finally, `print(calculate_tax.__name__)` reads `wrapper.__name__` without ever calling `calculate_tax`, printing `wrapper`. Adding `@functools.wraps(func)` directly above `def wrapper(*args, **kwargs):` copies all metadata at decoration time so introspection returns `calculate_tax` and its true docstring.''',
                "follow_up_probes": ["How would you write a decorator that accepts its own arguments (e.g., @log_call(level='DEBUG'))?", "How do decorators interact with class methods vs static methods?"]
            }
        ]
    }
