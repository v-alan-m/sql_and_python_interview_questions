import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'recursion', 'python-internals'],
        "title": "Recursion and Stack Limits",
        "subtitle": "recursion",
        "description": "Consider the following recursive factorial Python code snippet:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """def calculate_factorial(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * calculate_factorial(n - 1)""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Unlike functional languages like Haskell or Elixir, Python does not natively optimize tail recursion. What happens to the C call stack if `n` is 10,000?",
        "solution_python": 'result = "The code has a high likelihood of encountering a stack overflow error for large input values of n."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Recursion is an elegant mathematical concept, but in Python, it comes with a severe architectural limitation: **the call stack limit**.

Every time a function is called, Python allocates a new "stack frame" in memory. This frame holds the function's local variables, arguments, and the return address (where to go back to when the function finishes).
In our `calculate_factorial` function, the `return n * calculate_factorial(n - 1)` line forces Python to keep the current stack frame alive while waiting for the inner function call to finish.

If you call this with a large number (e.g., `calculate_factorial(5000)`), Python will attempt to create 5,000 stacked frames in memory simultaneously. Because CPython's execution stack is bounded to prevent unbounded memory consumption from crashing the host machine, Python artificially limits recursion (defaulting to 1000 frames). Exceeding this triggers a `RecursionError`.

Furthermore, Python **does not support Tail Call Optimization (TCO)**. Even if you wrote this algorithm in a tail-recursive manner, Python's creator deliberately decided against implementing TCO in order to preserve accurate, complete tracebacks for debugging.

- Option A is incorrect because iteration (loops) provides far more optimal performance for large numbers in Python.
- Option B is incorrect; Python does not implement tail recursion optimization.
- Option C is incorrect; the time complexity is O(N), not O(N^2).""",
        "big_o_explanation": "O(N) Time and O(N) Space - The algorithm must perform N multiplications and allocate N stack frames.",
        
        "mcq_questions": [
             {
                 "question": "Based on the code, which of the given statements is accurate regarding its performance?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "The code has optimal performance for calculating factorials of large numbers.", "is_correct": False},
                     {"label": "B", "text": "The code uses tail recursion and ensures optimal memory usage for calculating factorials.", "is_correct": False},
                     {"label": "C", "text": "The code has a time complexity of O(n^2) for calculating factorials.", "is_correct": False},
                     {"label": "D", "text": "The code has a high likelihood of encountering a stack overflow error for large input values of n.", "is_correct": True},
                 ],
                 "explanation": r"""**Why D is correct:** Each recursive call keeps its stack frame alive to perform the pending multiplication `n * ...` upon return, and CPython enforces a finite call-stack limit (`sys.getrecursionlimit()`, default `1000`) without Tail Call Optimization, raising `RecursionError` for large `n`.
- **A — Wrong:** Recursion incurs per-call stack-frame allocation and function-call overhead in Python, making an iterative loop or `math.factorial` far faster and safer for large `n`.
- **B — Wrong:** This function is not even tail-recursive because `n *` executes *after* the recursive call returns, and CPython deliberately does not implement Tail Call Optimization anyway.
- **C — Wrong:** Each call decrements `n` by `1` and spawns exactly one recursive subcall, yielding `O(n)` calls rather than `O(n^2)` recursive branches."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Recursion and Stack Limits",
                "scenario": "Consider the following recursive factorial Python code snippet:",
                "hint": "Unlike functional languages like Haskell or Elixir, Python does not natively optimize tail recursion. What happens to the C call stack if `n` is 10,000?",
                "data": """def calculate_factorial(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * calculate_factorial(n - 1)""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of recursion limits in Python", "Knowledge of stack frame allocation and lack of tail-call optimization"],
                "solution_code": 'result = "The code has a high likelihood of encountering a stack overflow error for large input values of n."',
                "full_explanation": r"""#### 1. Function Signature & Base Case Guard

**`def calculate_factorial(n):`**
- `def` — declares a named Python function object.
- `calculate_factorial` — identifier bound in the enclosing namespace, allowing the function body to reference and invoke itself recursively.
- `(n)` — single integer parameter representing the factorial input `n!` (expected `n >= 0`); `:` opens the function body.

**`if n == 0 or n == 1:`**
- `if` — base-case termination guard checked on every stack frame before spawning another recursive call.
- `n == 0` — handles the mathematical identity `0! = 1` so valid zero inputs terminate immediately.
- `or` — short-circuiting logical disjunction; skips evaluating `n == 1` if `n == 0` is already `True`.
- `n == 1` — stops recursion one step earlier at `1! = 1`, avoiding an unnecessary extra frame for `n = 0`; `:` opens the base-case branch. Note that negative inputs bypass both checks and recurse forever until hitting `RecursionError`.

**`return 1`**
- `return 1` — unwinds the deepest stack frame by returning the multiplicative identity `1` back to its caller without allocating any further frames.

#### 2. Recursive Step & Pending Frame Retention

**`else:`**
- `else:` — executes for every call where `n` is neither `0` nor `1`, driving the recursive descent toward the base case.

**`return n * calculate_factorial(n - 1)`**
- `calculate_factorial(n - 1)` — invokes a brand-new call frame with argument `n - 1`. Python must push this new frame onto the call stack and evaluate it to completion before the current frame can finish.
- `n *` — deferred multiplication applied *after* the inner recursive call returns. Because this work remains pending after the recursive call, the function is **not tail-recursive**—each frame must stay allocated in memory holding its local `n`.
- `return` — passes the multiplied product up to the parent frame, freeing the current frame only during stack unwinding.

#### Option-by-Option Breakdown
- **Option A — Incorrect:** In CPython, allocating `n` Python frames (plus arbitrary-precision integer multiplications) has heavy memory and call overhead and crashes around `n >= 1000`; an iterative loop or C-backed `math.factorial(n)` is vastly more performant.
- **Option B — Incorrect:** First, `return n * calculate_factorial(n - 1)` is non-tail-recursive because multiplication occurs after the call returns; second, CPython explicitly omits Tail Call Optimization (TCO) to preserve complete stack tracebacks, so recursion always consumes `O(n)` stack space.
- **Option C — Incorrect:** The recurrence `T(n) = T(n - 1) + O(1)` makes `n` linear recursive calls (counting call steps), not `O(n^2)` calls.
- **Option D — Correct:** Every step from `n` down to `1` keeps an active stack frame open simultaneously; once depth crosses `sys.getrecursionlimit()` (default `1000`), CPython aborts with `RecursionError` to prevent an OS C-stack overflow.

#### Putting It Together
Calling `calculate_factorial(4)` pushes four simultaneous frames: `4 * calculate_factorial(3)` -> `3 * calculate_factorial(2)` -> `2 * calculate_factorial(1)` -> base case returns `1`, then unwinds as `2 * 1 = 2`, `3 * 2 = 6`, and `4 * 6 = 24`. Scaling the exact same trace to `calculate_factorial(2000)` tries to stack `2000` live frames concurrently because none can return until the base case completes, breaching CPython's `1000`-frame guard and raising `RecursionError`.""",
                "expected_output": 'The code has a high likelihood of encountering a stack overflow error for large input values of n.',
                "big_o_explanation": "O(N) Time and O(N) Space - The algorithm must perform N multiplications and allocate N stack frames.",
                "follow_up_probes": ["How would you rewrite this to be iterative?", "How can you manually change the recursion limit in Python?"]
            }
        ]
    }
