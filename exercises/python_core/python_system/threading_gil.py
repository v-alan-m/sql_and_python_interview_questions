import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'concurrency', 'gil', 'threading'],
        "title": "The Global Interpreter Lock (GIL)",
        "subtitle": "threading",
        "description": "Review Python's Global Interpreter Lock (GIL) and its impact on multi-threaded execution.",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "Think about the main criticism of Python's threading model when dealing with heavy CPU tasks.",
        "solution_python": 'result = "The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs."',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question probes a fundamental architectural constraint of the standard Python implementation (CPython).\n\n* **What is the GIL?** The Global Interpreter Lock is a mutex that protects access to Python objects, preventing multiple native threads from executing Python bytecodes at once.\n* **The Impact on CPU-Bound Tasks:** For pure computational tasks (like image processing or math calculations), multithreading in Python does not provide true parallelism. The threads will just take turns holding the GIL, and the overhead of context switching can actually make a multi-threaded CPU-bound program slower than a single-threaded one.\n* **When Threads Work in Python:** The GIL *is* released during I/O operations (like network requests or file reads). Thus, Python threads are highly effective for I/O-bound tasks where threads spend most of their time waiting for external responses.\n\nTo achieve true parallelism for CPU-bound tasks in Python, you must use the `multiprocessing` module, which creates separate processes, each with its own Python interpreter and its own GIL.",
        "big_o_explanation": "N/A - This is an architectural limitation, not an algorithmic complexity.",
        "mcq_questions": [
             {
                 "question": "Which of the given statements is true regarding Python's Global Interpreter Lock (GIL)?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "The GIL allows Python to efficiently utilize multi-core processors.", "is_correct": False},
                     {"label": "B", "text": "The GIL is a feature designed to prevent race conditions in multi-threaded programs.", "is_correct": False},
                     {"label": "C", "text": "The GIL is released whenever I/O-bound operations are performed.", "is_correct": False},
                     {"label": "D", "text": "The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs.", "is_correct": True},
                 ],
                 "explanation": r"""**Why D is correct:** CPython's Global Interpreter Lock allows only one thread to execute Python bytecode at a time, preventing CPU-bound multi-threaded programs from scaling across multiple cores.
- **A — Wrong:** Because only one thread holds the GIL at a time for Python bytecode execution, multi-threaded pure-Python code cannot utilize multiple CPU cores in parallel.
- **B — Wrong:** The GIL protects CPython's internal memory management (such as reference counts), not application-level compound operations, so user code still suffers race conditions without explicit locks.
- **C — Wrong:** Releasing the GIL is not automatic for every I/O-bound operation—it occurs only when blocking C/OS calls explicitly release it via `Py_BEGIN_ALLOW_THREADS`, whereas D states the core architectural limitation of the GIL."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Review Python's Global Interpreter Lock (GIL) and its impact on multi-threaded execution.",
                "hint": "Think about the main criticism of Python's threading model when dealing with heavy CPU tasks.",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of Python's GIL constraint", "Knowledge of CPU-bound vs I/O-bound limits"],
                "solution_code": 'result = "The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs."',
                "expected_output": 'The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs.',
                "big_o_explanation": "N/A - Architectural limitation.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** Evaluate how CPython's Global Interpreter Lock (GIL) governs thread execution across multi-core hardware for CPU-bound vs. I/O-bound workloads.
- **Workload Contrast:**
  - **CPU-Bound:** Tight Python loops, pure-Python math, hashing, or JSON parsing where threads continuously execute Python bytecode.
  - **I/O-Bound:** Network sockets, disk reads, or database queries where threads spend most of their wall-clock time blocked waiting on OS system calls.
- **Architectural Scope:** Applies to standard CPython (prior to experimental free-threaded PEP 703 builds) where thread safety of reference counting relies on a single interpreter-wide mutex.

#### 2. Core Mechanism
1. **Single-Bytecode-At-A-Time Execution:** The GIL is a process-wide mutex inside CPython that protects internal interpreter structures—most notably `PyObject` reference counts (`ob_refcnt`)—from concurrent corruption without needing fine-grained locks on every object.
2. **CPU-Bound Bottleneck:** Even on an 8-core machine, two threads running pure-Python computation cannot execute bytecode simultaneously. CPython switches the GIL between threads roughly every `sys.getswitchinterval()` (default 5 ms), adding lock contention and context-switch overhead that can make multi-threaded CPU-bound code *slower* than single-threaded code.
3. **Why Application Race Conditions Still Exist:** The interpreter can switch the GIL between individual bytecode instructions (for example, between reading a variable, incrementing it, and storing it back in `counter += 1`). Therefore, the GIL does **not** eliminate user-level race conditions; shared mutable state still requires `threading.Lock`.
4. **Explicit GIL Release in C/I/O Calls:** Blocking standard-library I/O calls and C extensions like NumPy can voluntarily release the GIL using CPython's `Py_BEGIN_ALLOW_THREADS` macro while waiting on the OS or running pure C loops, then reacquire it before touching Python objects—making `threading` effective for many I/O-bound tasks, though not guaranteed automatically for every I/O-bound wrapper or third-party C extension.

#### 3. Option-by-Option Breakdown
- **A — Wrong:** The GIL serializes Python bytecode execution onto one thread at a time, preventing pure-Python threads from utilizing multiple CPU cores in parallel.
- **B — Wrong:** The GIL protects CPython's internal memory allocator and reference counts, not compound Python operations; multi-threaded Python programs still experience race conditions and require explicit synchronization locks.
- **C — Wrong:** Saying the GIL is released "whenever" I/O-bound operations occur overstates the rule—GIL release is an explicit opt-in inside C/OS-level blocking calls (not guaranteed in pure-Python busy-waits or non-releasing C wrappers), and it misses the core architectural limitation tested by the question.
- **D — Correct:** The GIL directly bottlenecks CPU-bound multi-threaded Python programs by forcing all threads to contend for a single interpreter lock rather than executing Python bytecode in parallel across cores.

#### Putting It Together
In CPython, use `threading` or `asyncio` for I/O-bound concurrency where blocking OS calls release the GIL, and use `multiprocessing` (separate OS processes, each with its own interpreter and GIL) or GIL-releasing native extensions (such as NumPy/Cython/Rust) to achieve true multi-core parallelism for CPU-bound workloads.""",
                "follow_up_probes": ["What module would you use instead of threading to achieve true parallelism for CPU-bound tasks?"]
            }
        ]
    }
