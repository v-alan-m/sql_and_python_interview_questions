import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'recursion', 'python-internals'],
        "title": "Recursion Depth Limits",
        "subtitle": "recursion",
        "description": "Consider the following Python code snippet:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
def calculate_factorial(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * calculate_factorial(n - 1)""",
        "allowed_modes": ["Python"],
        "hint_python": "Consider how Python handles the call stack and whether it supports Tail Call Optimization.",
        "solution_python": 'result = "The code has a high likelihood of encountering a stack overflow error for large input values of n."',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your understanding of Python's recursion limits and stack management.\n\n* **No Tail Call Optimization (TCO):** Unlike some functional languages, Python does not natively optimize tail-recursive calls. Each recursive call adds a new frame to the call stack.\n* **Recursion Limit:** Python has a strict default recursion depth limit (typically 1000). If you attempt to calculate `calculate_factorial(2000)`, the stack will overflow before reaching the base case, raising a `RecursionError`.\n\nFor large-scale processing, an iterative approach or techniques like trampolining are required in Python to bypass these constraints.",
        "big_o_explanation": "O(n) - The time and space complexity are both O(n), where n is the input number, because each step requires an additional stack frame.",

        # --- MULTICHOICE CONCEPTUAL QUESTIONS ---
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
                 "explanation": r"""**Why D is correct:** Each recursive call keeps a live stack frame waiting to multiply by `n`, and CPython enforces a default recursion limit of 1,000 frames without Tail Call Optimization, causing `RecursionError` for large `n`.
- **A — Wrong:** Linear stack-frame allocation per step and the 1,000-frame limit make this far slower and less scalable than an iterative loop or `math.factorial`.
- **B — Wrong:** The call is not tail-recursive because `n * ...` must execute after the recursive call returns, and Python does not perform Tail Call Optimization regardless.
- **C — Wrong:** Each call decrements `n` by `1` in a single branch, resulting in `n` calls (`O(n)` call count), not `O(n^2)` recursive calls."""
             }
        ],

        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the following Python code snippet:",
                "hint": "Consider how Python handles the call stack and whether it supports Tail Call Optimization.",
                "data": """\
def calculate_factorial(n):
    if n == 0 or n == 1:
        return 1
    else:
        return n * calculate_factorial(n - 1)""",
                "evaluation_criteria": ["Understanding of RecursionError", "Knowledge of Python's lack of TCO"],
                "solution_code": 'result = "The code has a high likelihood of encountering a stack overflow error for large input values of n."',
                "expected_output": 'The code has a high likelihood of encountering a stack overflow error for large input values of n.',
                "big_o_explanation": "O(n) Space - A new stack frame is created for each call up to n.",
                "full_explanation": r"""#### 1. Function Signature & Base-Case Guard

**`def calculate_factorial(n):`**
- `def` — declares a reusable Python function.
- `calculate_factorial` — descriptive identifier for the recursive factorial routine.
- `(n)` — single non-negative integer parameter whose factorial (`n!`) is computed; `:` opens the function body.

**`if n == 0 or n == 1:`**
- `if` — base-case guard required to halt recursion before `n` drops into negative integers (which would recurse infinitely until crashing).
- `n == 0` — handles the mathematical definition `0! = 1`.
- `or` — short-circuit boolean operator that evaluates `n == 1` only when `n == 0` is `False`.
- `n == 1` — stops one frame earlier than `n == 0` alone since `1! = 1`; `:` opens the base-case branch.

**`return 1`**
- `return` — unwinds the current stack frame and hands the base result back to its immediate caller.
- `1` — identity element for multiplication, anchoring the deferred product chain accumulated on the call stack.

#### 2. Recursive Step & Deferred Multiplication

**`else:`**
- `else` — fallback branch executed for any `n` other than `0` or `1`; `:` opens the recursive block.

**`return n * calculate_factorial(n - 1)`**
- `return` — yields the completed product to the parent frame only after the recursive call finishes.
- `n *` — deferred multiplication that forces Python to retain the current frame's local variable `n` on the call stack until `calculate_factorial(n - 1)` returns (this is why the function is **not** tail-recursive).
- `calculate_factorial(n - 1)` — pushes a brand-new stack frame with argument `n - 1`, growing stack memory linearly as `O(n)` until either the base case (`1`) is reached or CPython's `sys.getrecursionlimit()` (default `1000`) is exceeded and raises `RecursionError`.

#### Option-by-Option Breakdown
- **A — Wrong:** Creating a Python stack frame for every decrement of `n` adds substantial per-call overhead and crashes once `n` exceeds ~1,000, making it poor for large inputs compared to an iterative loop or `math.factorial`.
- **B — Wrong:** Two reasons make this false: `n * calculate_factorial(n - 1)` performs a multiplication *after* the recursive call returns (so it is not in tail position), and Python intentionally does not implement Tail Call Optimization even for true tail-recursive functions.
- **C — Wrong:** Each invocation makes exactly one recursive call (`T(n) = T(n - 1) + O(1)` for call count), which is `O(n)` calls—not `O(n^2)` recursive branches.
- **D — Correct:** Because each step allocates a new frame and holds it until unwinding, large values of `n` (such as `2000`) exceed CPython's default 1,000-frame recursion limit and raise `RecursionError` (Python's managed stack overflow error).

#### Putting It Together
Calling `calculate_factorial(4)` pushes frames for `n = 4`, `n = 3`, `n = 2`, and `n = 1` onto the call stack simultaneously, because each outer frame must keep its `n` alive waiting to multiply the inner return value. Once `n == 1` returns `1`, the stack unwinds upward: `2 * 1 = 2`, `3 * 2 = 6`, and `4 * 6 = 24`. For large `n` (e.g., `n = 2000`), the stack hits CPython's default limit of `1000` nested frames long before reaching `1` and terminates with `RecursionError`.""",
                "follow_up_probes": ["How would you rewrite this function to prevent a RecursionError?"]
            }
        ]
    }
