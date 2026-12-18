import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'generators', 'iterators', 'memory'],
        "title": "Generators",
        "subtitle": "Generators",
        "description": "Analyze the script below that uses a generator function:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
def count_up_to(max):
    count = 1
    while count <= max:
        yield count
        count += 1

counter = count_up_to(3)
next(counter)
print(next(counter))""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = 2',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question tests your understanding of Python generators, specifically how they manage state and implement lazy evaluation using the `yield` keyword. As a Lead Engineer, understanding how to leverage generators for memory-efficient data processing is essential.

Here is the step-by-step execution breakdown:

* **Generator Initialization:** `counter = count_up_to(3)` does *not* execute the function body. Instead, it creates a generator object and assigns it to the variable `counter`.
* **First `next()` Call:** The standalone `next(counter)` statement triggers the execution of the generator body. It yields `1`, and the generator's state is now suspended at this exact line. The yielded value `1` is discarded because it wasn't assigned or printed.
* **Second `next()` Call:** The statement `print(next(counter))` evaluates the inner `next(counter)` first. 
    * The generator resumes execution immediately *after* the previous `yield` statement.
    * It updates the local variable to `2`.
    * The function hits `yield` again, yielding `2`, and suspends its state once more.
* **The Output:** The value `2` returned by the second `next()` call is passed directly to the `print()` function, outputting `2` to the console.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "What is the output of this script?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """1""", "is_correct": False},
                     {"label": "B", "text": """3""", "is_correct": False},
                     {"label": "C", "text": """2""", "is_correct": True},
                     {"label": "D", "text": """A StopIteration exception is raised.""", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** Calling `count_up_to(3)` returns a paused generator object, the first `next(counter)` yields and discards `1`, and the second `next(counter)` inside `print(...)` resumes the frame, increments `count` to `2`, and yields `2`.
- **A — Wrong:** The value `1` is yielded by the standalone `next(counter)` on the previous line and discarded because it is neither printed nor assigned.
- **B — Wrong:** Only two `next(counter)` calls execute, so the generator suspends at `count == 2` and never advances to `3`.
- **D — Wrong:** `StopIteration` is only raised once `count` exceeds `max` (`3`), which would require a fourth `next(counter)` call after `1`, `2`, and `3` have all been yielded."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the script below that uses a generator function:",
                "hint": "Evaluate how the 'yield' keyword suspends a function's execution state, and how 'next()' resumes it.",
                "data": """\
def count_up_to(max):
    count = 1
    while count <= max:
        yield count
        count += 1

counter = count_up_to(3)
next(counter)
print(next(counter))""",
                "evaluation_criteria": ["Understanding of lazy evaluation", "Knowledge of generator state retention", "Memory optimization principles"],
                "solution_code": 'result = 2',
                "expected_output": 2,
                "big_o_explanation": "O(1) Space Complexity. A generator yields one item at a time, preventing memory exhaustion even for infinite sequences.",
                "full_explanation": r"""#### 1. Generator Function Definition: `count_up_to`

**`def count_up_to(max):`**
- `def` — declares a function; because its body contains `yield`, Python compiles it into a **generator function** rather than an ordinary eager function.
- `count_up_to` — function identifier representing an incremental counter up to an upper bound.
- `(max)` — single parameter receiving the inclusive stopping bound (`3` in this script; note that naming a parameter `max` shadows Python's built-in `max()` inside the local scope); `:` opens the function body.

**`count = 1`**
- `count` — local state variable stored inside the generator's persistent stack frame (`gi_frame`).
- `= 1` — initializes the starting value to `1`; this line does *not* execute when `count_up_to(3)` is called, only when the first `next()` starts the generator.

**`while count <= max:`**
- `while` — loop construct repeatedly producing values until the upper bound is surpassed.
- `count <= max` — inclusive boundary condition ensuring `1`, `2`, and `3` are all valid outputs when `max` is `3`, and terminating the loop once `count` reaches `4`; `:` opens the loop body.

**`yield count`**
- `yield` — suspends execution of the generator frame, emits the current value of `count` to the caller of `next()`, and preserves both local variables (`count`, `max`) and the exact instruction pointer for the next resume.
- `count` — value returned by the active `next(counter)` call.

**`count += 1`**
- `count += 1` — augmented addition (`count = count + 1`) executed only *after* a subsequent `next()` call resumes the generator from the paused `yield count` line, advancing state before re-evaluating the `while` condition.

#### 2. Instantiation & Lazy Advancement

**`counter = count_up_to(3)`**
- `count_up_to(3)` — allocates and returns a new generator object bound to argument `max = 3` in the `GEN_CREATED` state without running a single line of the function body.
- `counter =` — binds that generator iterator to `counter`.

**`next(counter)`**
- `next(...)` — built-in function that invokes `counter.__next__()`, starting the generator body from `count = 1`.
- Execution checks `1 <= 3` (`True`), hits `yield count`, suspends the frame, and returns `1`.
- Because this call is a standalone statement with no assignment or `print()`, the returned `1` is discarded immediately.

**`print(next(counter))`**
- `next(counter)` — evaluated first as the argument to `print()`; resumes the frozen generator immediately after `yield count`, runs `count += 1` (`count` becomes `2`), checks `2 <= 3` (`True`), hits `yield count`, suspends again, and returns `2`.
- `print(...)` — receives `2` and writes `2` to standard output.

#### Option-by-Option Breakdown

- **A — Incorrect:** `1` was already consumed and discarded by the first standalone `next(counter)` call before `print(...)` runs.
- **B — Incorrect:** `3` would only be yielded on a *third* `next(counter)` call; the script performs only two calls.
- **C — Correct:** The first `next(counter)` consumes `1` and pauses; the second `next(counter)` increments `count` to `2` and yields `2` directly into `print()`, outputting `2`.
- **D — Incorrect:** `StopIteration` is raised only when the `while count <= max` loop exits naturally (on a fourth `next(counter)` call when `count` becomes `4 > 3`).

#### Putting It Together

1. `counter = count_up_to(3)` creates a paused generator (`max = 3`, body not started).
2. First `next(counter)` executes `count = 1` → `1 <= 3` (`True`) → `yield 1` (frame suspends right at `yield`; returned `1` is discarded).
3. Second `next(counter)` resumes inside `print(...)` → runs `count += 1` (`count = 2`) → loops back to `2 <= 3` (`True`) → `yield 2` (frame suspends again; `2` is passed to `print()`).
4. `print(2)` outputs `2`, leaving the generator suspended with `3` still unconsumed in `O(1)` memory.""",
                "follow_up_probes": ["How do generators differ from standard iterators that implement __iter__ and __next__?", "How would you chain multiple generators together for a data pipeline?"]
            }
        ]
    }
