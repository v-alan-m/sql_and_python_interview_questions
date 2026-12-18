import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'exceptions', 'control-flow'],
        "title": "Exception Handling and the Finally Block",
        "subtitle": "exception-handling",
        "description": "Analyze the function below, which includes a return statement inside a `finally` block:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """def fetch_data():
    try:
        return "Try Block"
    except Exception:
        return "Except Block"
    finally:
        return "Finally Block"

print(fetch_data())""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Consider the execution guarantee of the `finally` block. If `finally` contains a return statement, how does it interact with return statements triggered earlier in the `try` block?",
        "solution_python": 'result = "Finally Block"',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

The `try/except/finally` construct is the backbone of robust error handling and resource cleanup in Python. The core contract of the `finally` block is that it is **guaranteed to execute**, regardless of whether an exception was raised, caught, or completely avoided.

However, a critical edge case arises when `return`, `break`, or `continue` statements are placed directly inside the `finally` block.
When Python executes the `try` block and encounters `return "Try Block"`, it evaluates the return value and prepares to exit the function. But before it can actually hand control back to the caller, it realizes there is a `finally` block pending.

Execution jumps to the `finally` block. Inside `finally`, Python encounters another `return` statement: `return "Finally Block"`. Because the `finally` block represents the absolute last step of the function's lifecycle, its control-flow statements take strict precedence. The original pending return value (`"Try Block"`) is permanently discarded and overwritten by `"Finally Block"`.

As a lead engineer, you should **never** place `return` statements inside a `finally` block in production code. It silently swallows exceptions (even if an error occurred in the `try` block, returning from `finally` cancels the exception propagation) and leads to incredibly confusing bugs where expected return values mysteriously disappear.

- Option A is incorrect because the `finally` block intercepts and overrides the `try` block's return.
- Option B is incorrect because no exception was raised to trigger the `except` block.
- Option D is incorrect; the syntax is perfectly valid Python.""",
        "big_o_explanation": "O(1) - Exception handling and block transitions operate in constant time.",
        
        "mcq_questions": [
             {
                 "question": "What will be the output of the provided function call?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "Try Block", "is_correct": False},
                     {"label": "B", "text": "Except Block", "is_correct": False},
                     {"label": "C", "text": "Finally Block", "is_correct": True},
                     {"label": "D", "text": "A SyntaxError is raised.", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** Python guarantees the `finally` suite runs before `fetch_data()` exits, and a `return` inside `finally` supersedes any pending return value from `try`, returning `"Finally Block"`.
- **A — Wrong:** `"Try Block"` is evaluated as a pending return, but it is discarded when `finally` executes its own `return "Finally Block"`.
- **B — Wrong:** No exception is raised inside `try`, so the `except Exception:` handler never runs.
- **D — Wrong:** Placing `return` inside a `finally` block is syntactically valid Python (even though it is a discouraged anti-pattern in production)."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Exception Handling and the Finally Block",
                "scenario": "Analyze the function below, which includes a return statement inside a `finally` block:",
                "hint": "Consider the execution guarantee of the `finally` block. If `finally` contains a return statement, how does it interact with return statements triggered earlier in the `try` block?",
                "data": """def fetch_data():
    try:
        return "Try Block"
    except Exception:
        return "Except Block"
    finally:
        return "Finally Block"

print(fetch_data())""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of the `finally` execution guarantee", "Knowledge of control flow overrides and return statement precedence"],
                "solution_code": 'result = "Finally Block"',
                "expected_output": 'Finally Block',
                "big_o_explanation": "O(1) - Exception handling and block transitions operate in constant time.",
                "full_explanation": r"""#### 1. Function & `try`/`except`/`finally` Control Flow: `fetch_data`

**`def fetch_data():`**
- `def` — declares a function object.
- `fetch_data` — function name taking zero parameters `()`; `:` opens the function body.

**`try:`**
- `try:` — begins the guarded execution block monitored for runtime exceptions.

**`return "Try Block"`**
- `return` — schedules `"Try Block"` as the function's pending return value and initiates exiting the `try` suite.
- `"Try Block"` — string literal queued for return, **not** immediately delivered to the caller because a `finally` clause is attached to the same `try` statement.

**`except Exception:`**
- `except Exception:` — exception handler catching subclasses of `Exception`; completely skipped here because `return "Try Block"` raises no error.

**`return "Except Block"`**
- Unreachable statement in this run because control never enters the `except` clause.

**`finally:`**
- `finally:` — guaranteed cleanup clause that Python **always** runs before leaving the `try` statement, whether exiting normally, via `return`/`break`/`continue`, or via an unhandled exception.

**`return "Finally Block"`**
- `return "Finally Block"` — executes during the forced `finally` transition; per Python's language specification, a `return` inside `finally` replaces the pending `"Try Block"` return (and would even swallow an active exception) and immediately returns `"Finally Block"` to the caller.

#### 2. Invocation & Output

**`print(fetch_data())`**
- `fetch_data()` — calls the function, which resolves to `"Finally Block"`.
- `print(...)` — outputs `Finally Block` to standard output.

#### Option-by-Option Breakdown

- **A (`Try Block`) — Wrong:** Although `return "Try Block"` runs first, Python suspends function exit to execute `finally`, where `return "Finally Block"` overwrites the pending return value.
- **B (`Except Block`) — Wrong:** Nothing inside `try:` raises an exception, so the `except Exception:` block is never entered.
- **C (`Finally Block`) — Correct:** The `finally` block always runs prior to function exit, and its explicit `return` takes strict precedence over the earlier `return` in `try`.
- **D (`A SyntaxError is raised.`) — Wrong:** Returning from `finally` is legal Python syntax (and only a linter/code-review anti-pattern, not a parser error).

#### Putting It Together

Calling `fetch_data()` enters `try:`, evaluates `return "Try Block"`, and pauses exit because a `finally:` block is registered on the frame. Control skips `except Exception:` (no error occurred) and jumps directly into `finally:`. Executing `return "Finally Block"` discards the pending `"Try Block"` result and returns `"Finally Block"` to `print(...)`, which outputs `Finally Block`.""",
                "follow_up_probes": ["What happens if an exception is raised in the `try` block, but the `finally` block returns a value instead of re-raising it?", "Why is it considered an anti-pattern to return from a `finally` block?"]
            }
        ]
    }
