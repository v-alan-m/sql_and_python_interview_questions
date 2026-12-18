import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'context-managers', 'resource-management'],
        "title": "Context Managers and Exception Suppression",
        "subtitle": "context-managers",
        "description": "Analyze the custom context manager below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """class SuppressError:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is ValueError:
            print("ValueError suppressed")
            return True
        return False

with SuppressError():
    int("Not a number")
print("Execution continues")""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Look at what the `__exit__` method returns when a `ValueError` is encountered. How does Python interpret a `True` return value from `__exit__`?",
        "solution_python": 'result = "ValueError suppressed\\nExecution continues"',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Context managers are predominantly used for resource management (like acquiring/releasing locks or opening/closing files) via the `with` statement. The protocol consists of `__enter__` and `__exit__` methods.

A lesser-known, yet incredibly powerful feature of context managers is their ability to act as selective exception handlers. When an exception is raised inside the `with` block, Python immediately pauses execution and calls the `__exit__` method, passing the exception type, value, and traceback as arguments.

The return value of `__exit__` dictates what happens next:
1. If `__exit__` returns `False` (or `None`, which is implicitly false), Python assumes the exception was not handled and propagates it upward.
2. If `__exit__` returns `True`, Python assumes the exception was intentionally swallowed and fully resolved. It suppresses the exception entirely, and execution resumes normally on the next line immediately *after* the `with` block.

In this code, `int("Not a number")` throws a `ValueError`. The `__exit__` method catches it, prints `"ValueError suppressed"`, and returns `True`. Because it returns `True`, the program does not crash, and the subsequent `print("Execution continues")` executes flawlessly.

- Option A is incorrect because the return `True` intercepts and suppresses the traceback.
- Option C is incorrect because it misses the `print` statement inside the `__exit__` block.
- Option D is incorrect because returning `None` is standard behavior (which propagates exceptions), it does not trigger a `TypeError`.""",
        "big_o_explanation": "O(1) - Context manager setup and teardown are constant-time operations.",
        
        "mcq_questions": [
             {
                 "question": "What is the console output when this script runs?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "A standard ValueError traceback crashing the program.", "is_correct": False},
                     {"label": "B", "text": "ValueError suppressed\nExecution continues", "is_correct": True},
                     {"label": "C", "text": "Execution continues", "is_correct": False},
                     {"label": "D", "text": "A TypeError, because __exit__ does not return None.", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** `int("Not a number")` raises `ValueError`, triggering `SuppressError.__exit__`, which prints `"ValueError suppressed"` and returns `True` to suppress the exception so `print("Execution continues")` runs next.
- **A — Wrong:** The `ValueError` traceback is swallowed rather than crashing the program because `__exit__` explicitly returns `True`.
- **C — Wrong:** Omits `"ValueError suppressed"`, which is printed inside `__exit__` right before `return True`.
- **D — Wrong:** Returning a boolean (`True`/`False`) from `__exit__` is the standard context-manager protocol—not a `TypeError`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Context Managers and Exception Suppression",
                "scenario": "Analyze the custom context manager below:",
                "hint": "Look at what the `__exit__` method returns when a `ValueError` is encountered. How does Python interpret a `True` return value from `__exit__`?",
                "data": """class SuppressError:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is ValueError:
            print("ValueError suppressed")
            return True
        return False

with SuppressError():
    int("Not a number")
print("Execution continues")""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of the context management protocol (__enter__, __exit__)", "Knowledge of exception suppression mechanics using return values in __exit__"],
                "solution_code": 'result = "ValueError suppressed\\nExecution continues"',
                "expected_output": 'ValueError suppressed\nExecution continues',
                "big_o_explanation": "O(1) - Context manager setup and teardown are constant-time operations.",
                "full_explanation": r"""#### 1. Custom Context Manager Class: `SuppressError`

**`class SuppressError:`**
- `class` — Python keyword defining a new user-defined type.
- `SuppressError` — class name implementing the context management protocol via `__enter__` and `__exit__`; `:` opens the class body.

**`def __enter__(self):`**
- `def __enter__` — special dunder method invoked automatically when execution enters a `with` block.
- `(self)` — receives the newly instantiated `SuppressError` object; `:` starts the method body.

**`return self`**
- `return self` — returns the context manager instance itself (which would be bound to `as var` if an `as` clause were used, though here it is ignored).

**`def __exit__(self, exc_type, exc_value, traceback):`**
- `def __exit__` — teardown dunder method guaranteed to run when leaving the `with` block, whether normally or due to an exception.
- `self` — the `SuppressError` instance.
- `exc_type` — exception class (e.g., `ValueError`) if an error occurred inside the `with` block, or `None` if the block succeeded cleanly.
- `exc_value` — the raised exception instance (e.g., `ValueError("invalid literal for int() with base 10: 'Not a number'")`), or `None`.
- `traceback` — traceback object capturing the call stack at the failure point, or `None`.

**`if exc_type is ValueError:`**
- `if` — conditional guard checking whether the raised exception matches the target type to suppress.
- `exc_type is ValueError` — identity check comparing the exception class object against the built-in `ValueError` class; prevents accidentally swallowing unrelated exceptions like `TypeError` or `ZeroDivisionError`.

**`print("ValueError suppressed")`**
- `print(...)` — writes `"ValueError suppressed"` followed by a newline to stdout as a side effect inside the matching branch.

**`return True`**
- `return True` — truthy return value signaling to the `with` statement machinery that the exception has been handled and must be **suppressed** rather than re-raised.

**`return False`**
- `return False` — fallback path reached for any non-`ValueError` exception (or when `exc_type is None`); returning a falsy value instructs Python to propagate any active exception normally.

#### 2. Context Block Execution & Post-Block Continuation

**`with SuppressError():`**
- `with` — opens a context-managed block; first instantiates `SuppressError()` and immediately calls its `__enter__()` method.
- `:` — introduces the managed block body.

**`int("Not a number")`**
- `int(...)` — built-in integer constructor called with non-numeric string `"Not a number"`, immediately raising a `ValueError` and aborting the rest of the `with` suite to invoke `__exit__(ValueError, exc_value, traceback)`.

**`print("Execution continues")`**
- `print(...)` — statement immediately following the `with` block; executes normally because `__exit__` returned `True` and cleared the active `ValueError`.

#### Option-by-Option Breakdown

- **A — Wrong:** A `ValueError` traceback would only crash the script if `__exit__` returned `False` (or `None`); returning `True` explicitly suppresses propagation.
- **B — Correct:** Captures both printed lines in exact runtime order: `"ValueError suppressed"` emitted inside `__exit__`, followed by `"Execution continues"` after the `with` block exits cleanly.
- **C — Wrong:** Misses the `"ValueError suppressed"` output produced by `print("ValueError suppressed")` inside `__exit__` before returning `True`.
- **D — Wrong:** Python's context manager protocol expects `__exit__` to return a truthy or falsy value (commonly `bool` or `None`) to control suppression; returning `True`/`False` never raises `TypeError`.

#### Putting It Together

`with SuppressError():` constructs a `SuppressError` instance and runs `__enter__()`. Inside the block, `int("Not a number")` raises `ValueError`. Python intercepts the exception before it leaves the `with` block and calls `__exit__(ValueError, err, tb)`. Because `exc_type is ValueError` evaluates to `True`, `__exit__` prints `"ValueError suppressed"` and returns `True`. Python suppresses the exception and resumes on the next line after the `with` block, printing `"Execution continues"`.""",
                "follow_up_probes": ["What happens if `int()` did not raise an exception? What would `exc_type` evaluate to?", "How does `contextlib.suppress` work under the hood?"]
            }
        ]
    }
