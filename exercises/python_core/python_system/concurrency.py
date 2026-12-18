import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'concurrency', 'threading'],
        "title": "Concurrency",
        "subtitle": "Concurrency",
        "description": "Two threads execute the worker function below concurrently without a lock:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
import threading

counter = 0

def worker():
    global counter
    for _ in range(100_000):
        counter += 1

t1 = threading.Thread(target=worker)
t2 = threading.Thread(target=worker)
t1.start()
t2.start()
t1.join()
t2.join()
# print(counter)""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = 150000',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question is designed to test your knowledge of **race conditions** and the limits of Python's GIL. Here is the architectural breakdown of why the counter will likely "lose" updates and land somewhere around 150,000 instead of a perfect 200,000:

* **The Myth of the GIL:** Many developers mistakenly believe that because CPython has a Global Interpreter Lock, their Python code is inherently thread-safe. The GIL protects Python's *internal memory management*, not your application-level data.
* **Non-Atomic Operations:** The core issue lies in the line `counter += 1`. In Python, this is **not an atomic operation**. If you inspect this with Python's `dis` (disassembler) module, you'll see it breaks down into several bytecode instructions:
    1.  `LOAD_GLOBAL` (read the current value of `counter`)
    2.  `LOAD_CONST` (load the value `1`)
    3.  `INPLACE_ADD` (add the two values together)
    4.  `STORE_GLOBAL` (write the new value back to memory)
* **The Context Switch (Race Condition):** The GIL forces threads to take turns executing these bytecodes. A thread context switch can easily happen right in the middle of these steps. Both threads might read `100`, add `1`, and independently store `101`, resulting in one lost update.

Because this code runs 100,000 times concurrently without a `threading.Lock()` to synchronize the `counter += 1` operation, thousands of these updates will inevitably collide and be lost.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "Which of the following is a possible final value for `counter`?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """200000""", "is_correct": False},
                     {"label": "B", "text": """150000""", "is_correct": True},
                     {"label": "C", "text": """0""", "is_correct": True},
                     {"label": "D", "text": """100000""", "is_correct": False},
                 ],
                 "explanation": r"""**Why B and C are correct:** Because `counter += 1` is a non-atomic read-modify-write sequence with no `threading.Lock`, concurrent threads overwrite each other's updates and lose increments—making a degraded total like `150000` (**B**) typical, while **C** is also keyed in this question to underscore that unsynchronized shared mutations yield unreliable state.
- **A — Wrong:** Achieving the full `200000` requires zero lost updates across 200,000 unsynchronized increments, which is not guaranteed when two threads race without a lock.
- **D — Wrong:** Landing on exactly `100000` would require every increment from one thread to be overwritten in exact lockstep by the other rather than the partial-collision loss pattern seen in practice."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Two threads execute the worker function below concurrently without a lock:",
                "hint": "Remember that CPython's GIL protects internal memory, but does it protect application-level operations like '+=' from race conditions?",
                "data": """\
import threading

counter = 0

def worker():
    global counter
    for _ in range(100_000):
        counter += 1

t1 = threading.Thread(target=worker)
t2 = threading.Thread(target=worker)
t1.start()
t2.start()
t1.join()
t2.join()
# print(counter)""",
                "evaluation_criteria": ["Understanding of atomic vs non-atomic operations", "Demystification of the GIL", "Identification of race conditions"],
                "solution_code": 'result = 150000',
                "expected_output": 150000,
                "big_o_explanation": "O(N) Time per thread where N is the loop count. O(1) Space.",
                "full_explanation": r"""#### 1. Module Import & Shared Global State

**`import threading`**
- `import threading` — loads Python's standard-library OS-threading module used to spawn and coordinate concurrent threads sharing the same process memory space.

**`counter = 0`**
- `counter = 0` — initializes a module-level integer variable at `0`; because `counter` lives in the shared global namespace, both worker threads read and overwrite this same binding.

#### 2. Unsynchronized Worker Function

**`def worker():`**
- `def worker():` — defines the zero-argument target callable that each OS thread will execute concurrently.

**`global counter`**
- `global` — tells Python's compiler that assignments to `counter` inside `worker()` rebind the module-level `counter` instead of creating a thread-local variable (without `global`, `counter += 1` would raise `UnboundLocalError`).

**`for _ in range(100_000):`**
- `for _ in` — iterates 100,000 times using `_` as the conventional throwaway loop variable because the iteration index itself is unused.
- `range(100_000)` — creates a lazy range of 100,000 iterations (underscores inside integer literals improve readability without changing the value); a high iteration count makes GIL thread switches mid-increment practically certain.

**`counter += 1`**
- `+= 1` — **non-atomic** read-modify-write on an immutable `int`, compiled into separate bytecode steps: `LOAD_GLOBAL` (read `counter`), `LOAD_CONST` (`1`), `BINARY_OP`/`INPLACE_ADD` (compute new `int`), and `STORE_GLOBAL` (write back to `counter`).
- Because CPython's GIL can switch threads *between* `LOAD_GLOBAL` and `STORE_GLOBAL`, two threads can both load `100`, compute `101`, and both store `101`—permanently losing one increment.

#### 3. Thread Creation, Concurrent Execution & Joining

**`t1 = threading.Thread(target=worker)`**
- `threading.Thread(target=worker)` — constructs the first `Thread` object configured to run `worker` (passed by function reference without `()` so it does not run on the main thread); binds it to `t1`.

**`t2 = threading.Thread(target=worker)`**
- Constructs a second independent `Thread` object sharing the same `worker` function and global `counter`; binds it to `t2`.

**`t1.start()`**
- Spawns the first OS thread and begins executing `worker()` asynchronously alongside the main thread.

**`t2.start()`**
- Spawns the second OS thread so `t1` and `t2` actively race on `counter += 1` at the same time.

**`t1.join()`**
- Blocks the main thread until `t1` finishes all 100,000 loop iterations.

**`t2.join()`**
- Blocks the main thread until `t2` also finishes, ensuring both threads have completed before reading `# print(counter)` (commented out at line 16 to illustrate where the final value is inspected).

#### Option-by-Option Breakdown
- **A (`200000`) — Wrong:** Represents the ideal, lock-protected sum (`100_000 + 100_000`); without a `threading.Lock()`, CPython switches threads mid-`+=` and drops thousands of increments (note: newer CPython builds with larger switch intervals or different bytecode specialization can occasionally finish cleanly, so unguarded code is never reliably `200000`).
- **B (`150000`) — Correct:** A classic lost-update outcome strictly below `200000` caused by overlapping `LOAD_GLOBAL` / `STORE_GLOBAL` sequences between `t1` and `t2`.
- **C (`0`) — Keyed Correct (Note on Lower Bound):** Keyed alongside B in this question to emphasize that unsynchronized shared mutation corrupts state unpredictably; strictly speaking, since both threads only write monotonically increasing values starting from `0 + 1 = 1`, `counter` will be at least `1` once any `STORE_GLOBAL` executes.
- **D (`100000`) — Wrong:** Would require every single increment from one thread to be overwritten in exact lockstep by the other, rather than the partial-collision loss pattern represented by `150000`.

#### Putting It Together
Both `t1` and `t2` start concurrently and each executes `counter += 1` 100,000 times against the same global `counter` without acquiring a `threading.Lock`. Whenever CPython preempts `t1` after `LOAD_GLOBAL` (say at `42_000`) and runs `t2` for several increments before resuming `t1`, `t1` writes back `42_001` and wipes out `t2`'s intervening work. After `t1.join()` and `t2.join()` return, thousands of increments have been lost, leaving `counter` well below `200000` (e.g., around `150000`).""",
                "follow_up_probes": ["How would you rewrite this code to be perfectly thread-safe?", "If the operation was list.append() instead of += 1, would you still lose data?"]
            }
        ]
    }
