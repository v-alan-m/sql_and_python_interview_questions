import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'context-managers', 'resource-management'],
        "title": "Context Managers",
        "subtitle": "Context Managers",
        "description": "Analyze the custom context manager below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
class SuppressError:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is ValueError:
            print(\"ValueError suppressed\")
            return True
        return False

with SuppressError():
    int(\"Not a number\")
print(\"Execution continues\")""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = "Execution continues"',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question evaluates your understanding of the Context Manager protocol (`__enter__` and `__exit__`), which is fundamental for writing robust, resource-safe Python code. 

Here is the exact execution flow at the interpreter level:
1. **The Exception:** Inside the `with` block, `int("Not a number")` throws a `ValueError`.
2. **The Hand-off:** Python immediately halts the block and passes the exception details (`exc_type`, `exc_value`, `traceback`) into the context manager's `__exit__` method.
3. **The Interception:** Inside `__exit__`, the code checks `if exc_type is ValueError:`. This evaluates to True. It prints the suppression message and, crucially, **returns `True`**.
4. **The Suppression:** In Python's Context Manager protocol, if the `__exit__` method returns `True`, it acts as a signal to the interpreter: *"I have successfully handled this exception, do not propagate it further."* Python gracefully suppresses the crash.
5. **Resumption:** Execution resumes immediately *after* the `with` block, hitting the final `print("Execution continues")` statement.

As a lead, leveraging custom context managers is the cleanest way to abstract away repetitive setup/teardown logic (like database transactions, lock acquisition, or API session handling).""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "What is the console output when this script runs?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """A standard ValueError traceback crashing the program.""", "is_correct": False},
                     {"label": "B", "text": """ValueError suppressedExecution continues""", "is_correct": False},
                     {"label": "C", "text": """Execution continues""", "is_correct": True},
                     {"label": "D", "text": """A TypeError, because __exit__ does not return None.""", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** Inside the `with` block, `int("Not a number")` raises `ValueError`, which `__exit__` catches, logs on its own line, and suppresses by returning `True` so execution resumes after the `with` block and prints `Execution continues`.
- **A — Wrong:** Returning `True` from `__exit__` explicitly instructs Python to suppress the `ValueError` instead of propagating a crash traceback.
- **B — Wrong:** Python's `print()` appends a newline (`"\n"`) by default, so the two outputs never concatenate onto one line as `ValueError suppressedExecution continues`.
- **D — Wrong:** The context manager protocol expects `__exit__` to return a boolean/truthy-or-falsy signal (`True` to suppress, `False`/`None` to propagate) and never raises `TypeError` for returning `True`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the custom context manager below:",
                "hint": "Look at the return value of the __exit__ method. How does Python handle exceptions inside a 'with' block based on that boolean?",
                "data": """\
class SuppressError:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is ValueError:
            print(\"ValueError suppressed\")
            return True
        return False

with SuppressError():
    int(\"Not a number\")
print(\"Execution continues\")""",
                "evaluation_criteria": ["Mastery of the Context Manager Protocol", "Understanding of exception propagation and suppression", "Clean code practices"],
                "solution_code": 'result = "Execution continues"',
                "expected_output": "Execution continues",
                "big_o_explanation": "O(1) Time/Space overhead for the context management block.",
                "full_explanation": r"""#### 1. Context Manager Class & Entry Hook (`__enter__`)

**`class SuppressError:`**
- `class SuppressError:` — defines a custom context manager implementing Python's context manager protocol (`__enter__` and `__exit__`).

**`def __enter__(self):`**
- `__enter__` — dunder method invoked automatically when Python enters the `with` statement block.
- `(self)` — receives the newly instantiated `SuppressError` object.

**`return self`**
- `return self` — hands the context manager instance back as the optional `as <target>` value (unused here since the `with` clause has no `as` binding).

#### 2. Exception Interception & Suppression Hook (`__exit__`)

**`def __exit__(self, exc_type, exc_value, traceback):`**
- `__exit__` — dunder method guaranteed to run whenever the `with` block exits, whether normally or via an exception.
- `exc_type, exc_value, traceback` — three exception metadata arguments passed by the interpreter: the exception class (`ValueError`), the exception instance, and the traceback object (all `None` if no error occurred).

**`if exc_type is ValueError:`**
- `if` — guards suppression so only `ValueError` exceptions are intercepted while unexpected exceptions (e.g., `KeyError`, `ZeroDivisionError`) still propagate.
- `exc_type is ValueError` — identity check comparing the raised exception class directly against the built-in `ValueError` class object.

**`print("ValueError suppressed")`**
- `print(...)` — writes `"ValueError suppressed"` followed by Python's default newline (`"\n"`) to stdout before suppression completes.

**`return True`**
- `return True` — the decisive context manager protocol signal: returning any truthy value from `__exit__` tells Python to **swallow** the active exception instead of re-raising it outside the `with` block.

**`return False`**
- `return False` — fallback path for any non-`ValueError` exception (or normal exit), instructing Python to re-raise any other exception untouched.

#### 3. Using the Context Manager & Post-Block Resumption

**`with SuppressError():`**
- `with` — opens a managed runtime context: instantiates `SuppressError()`, calls `__enter__()`, and guarantees `__exit__()` runs when the indented suite finishes or raises.

**`int("Not a number")`**
- `int(...)` — attempts to parse the non-numeric string `"Not a number"` as a base-10 integer, immediately raising `ValueError` and transferring control to `SuppressError.__exit__`.

**`print("Execution continues")`**
- Runs only because `__exit__` returned `True` and prevented the `ValueError` from propagating out of the `with` block; prints `"Execution continues"` on a fresh line.

#### Option-by-Option Breakdown
- **A (`A standard ValueError traceback crashing the program.`) — Wrong:** Would only happen if `__exit__` returned `False` or `None`; returning `True` suppresses the `ValueError`.
- **B (`ValueError suppressedExecution continues`) — Wrong:** Concatenates both messages with no line break, ignoring that `print()` appends `"\n"` by default so the two messages print on separate lines.
- **C (`Execution continues`) — Correct:** Captures that the `ValueError` is cleanly suppressed inside `__exit__` (which prints its notice on the preceding line) and execution safely continues past the `with` block to print `Execution continues`.
- **D (`A TypeError, because __exit__ does not return None.`) — Wrong:** Returning a `bool` (`True`/`False`) is the standard documented contract of `__exit__`—it never triggers a `TypeError`.

#### Putting It Together
Entering `with SuppressError():` constructs a `SuppressError` instance and runs `__enter__()`. Inside the block, `int("Not a number")` raises `ValueError`, aborting the block and invoking `__exit__(ValueError, ..., ...)`. Because `exc_type is ValueError` is `True`, `__exit__` prints `ValueError suppressed` (with a trailing newline) and returns `True`. Python swallows the exception, resumes at the statement immediately after the `with` block, and prints `Execution continues`.""",
                "follow_up_probes": ["How would you write this exact same context manager using the @contextlib.contextmanager decorator?", "What happens if __exit__ returns None instead of False?"]
            }
        ]
    }
