import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'concurrency', 'gil', 'threading'],
        "title": "The Global Interpreter Lock (GIL)",
        "subtitle": "GIL",
        "description": "Review Python's Global Interpreter Lock (GIL) and its impact on multi-threaded execution.",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "Think about how Python handles multithreading. Does the GIL help or hinder performance when doing heavy mathematical computations (CPU-bound tasks) on a multi-core processor?",
        "solution_python": 'result = "The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

The Global Interpreter Lock (GIL) is one of the most controversial and misunderstood components of the default Python implementation (CPython). 

At its core, the GIL is a massive C-level mutex (lock) that protects access to Python objects. Because CPython's memory management (reference counting) is not thread-safe, the GIL ensures that only **one thread can execute Python bytecodes at any given time**, regardless of how many CPU cores your machine possesses.

This architectural decision has profound performance implications:
1. **CPU-bound tasks (e.g., number crunching, image processing):** If you spawn 4 threads to do heavy math on a 4-core processor, the GIL will force them to take turns running on a single core. The overhead of context switching actually makes the multi-threaded CPU-bound program *slower* than a single-threaded one. Thus, the GIL is a severe limitation here. To achieve true parallelism for CPU-bound tasks, developers must use the `multiprocessing` module, which spawns entirely separate OS processes (each with their own memory and GIL).
2. **I/O-bound tasks (e.g., network requests, file reading):** The GIL is intentionally released by the interpreter when a thread sits idle waiting for I/O. Therefore, multithreading *is* still highly effective for I/O-bound programs in Python.

- Option A is incorrect because the GIL actively prevents Python threads from efficiently utilizing multiple cores.
- Option B is incorrect because the GIL prevents race conditions at the *interpreter memory level*, not the *application level*. You still need `threading.Lock()` to protect your own data structures from race conditions.
- Option C is factually true in mechanics but does not capture the defining characteristic/statement posed in the correct answer regarding performance impact.""",
        "big_o_explanation": "O(1) - The GIL acts as a constant bottleneck, locking the interpreter state regardless of algorithmic complexity.",
        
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
                 "explanation": r"""**Why D is correct:** CPython's GIL is a process-wide mutex allowing only one thread to execute Python bytecode at a time, which serializes CPU-bound multi-threaded workloads onto a single core and often makes them slower due to lock contention and context switching.
- **A — Wrong:** The GIL actively prevents pure-Python threads within one process from running bytecode in parallel across multiple CPU cores.
- **B — Wrong:** The GIL protects CPython's internal interpreter state (like reference counts), not compound application-level read-modify-write operations, so user code still needs explicit locks to avoid race conditions.
- **C — Wrong:** Although CPython releases the GIL around blocking C-level I/O syscalls, the Python-level wrapper code around I/O still contends for the GIL, and this statement does not capture the defining architectural limitation tested here."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "The Global Interpreter Lock (GIL)",
                "scenario": "Review Python's Global Interpreter Lock (GIL) and its impact on multi-threaded execution.",
                "hint": "Think about how Python handles multithreading. Does the GIL help or hinder performance when doing heavy mathematical computations (CPU-bound tasks) on a multi-core processor?",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of Python's concurrency model", "Differentiating between CPU-bound and I/O-bound performance limitations caused by the GIL"],
                "solution_code": 'result = "The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs."',
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** Evaluate how CPython's **Global Interpreter Lock (GIL)** governs thread scheduling and multi-core execution across CPU-bound and I/O-bound workloads.
- **Question focus:** Identify the accurate engineering characterization of the GIL's impact on multi-threaded Python programs.
- **Workload contrast:**
  - **CPU-bound tasks** (tight loops, pure-Python math, parsing, compression in Python bytecode) stay inside the Python eval loop and compete continuously for the GIL.
  - **I/O-bound tasks** (network sockets, disk reads, database calls) spend most wall-clock time waiting in OS kernel syscalls where the C runtime temporarily drops the GIL.

#### 2. Core Mechanism
- **Why the GIL exists in CPython:** CPython's memory manager relies on non-atomic reference count increments and decrements (`ob_refcnt`) scattered across nearly every bytecode instruction. Protecting every object individually with fine-grained locks would slow single-threaded execution and risk deadlocks, so CPython historically serialized interpreter access with one global mutex.
- **Bytecode execution & switch interval:** Only the single thread currently holding the GIL may execute Python bytecodes. Periodically (controlled by `sys.getswitchinterval()`, defaulting to `5 ms`), a waiting thread requests the GIL so the interpreter can cooperatively interleave threads on a single logical execution lane.
- **Impact on CPU-bound multithreading:** Spawning 4 threads on a 4-core CPU for pure-Python computation yields zero parallel speedup. Threads take turns executing one at a time while incurring extra OS scheduling, lock acquisition, and cache-invalidation overhead—often making the multi-threaded version *slower* than single-threaded execution.
- **Bypassing the GIL for CPU parallelism:** Engineers use `multiprocessing` (separate OS processes with independent heaps and GILs), C/Rust extensions (`NumPy`, `Polars`, `Cython`) that release the GIL during tight native loops, or experimental free-threaded CPython builds (`PEP 703`).

#### 3. Option-by-Option Breakdown
- **Option A — Incorrect:** The GIL does the exact opposite for Python bytecode: it prevents threads inside a single CPython process from executing Python code simultaneously across multiple CPU cores.
- **Option B — Incorrect:** The GIL only guards CPython's internal memory structures, not application invariants. A non-atomic Python operation such as `counter += 1` compiles to multiple bytecodes (`LOAD`, `BINARY_OP`, `STORE`) and can still suffer thread-interleaving race conditions without `threading.Lock()`.
- **Option C — Incorrect:** While blocking C-level I/O syscalls release the GIL while awaiting kernel completion, any surrounding Python bytecode (request setup, response decoding, callback logic) still requires holding the GIL—and in this question's contract, Option D states the defining performance limitation of the GIL.
- **Option D — Correct:** Because only one thread can execute Python bytecode at any instant, CPU-bound multi-threaded programs cannot scale across cores and suffer direct throughput degradation from GIL serialization and lock contention.

#### Putting It Together
Choose concurrency primitives in CPython by workload type: use `threading` or `asyncio` for I/O-bound concurrency where threads spend most time waiting on external syscalls, and reach for `multiprocessing` or GIL-releasing native extensions for CPU-bound workloads where the GIL's single-thread bytecode bottleneck (Option D) otherwise prevents multi-core scaling.""",
                "expected_output": 'The GIL is a limitation that affects the performance of CPU-bound multi-threaded programs.',
                "big_o_explanation": "O(1) - The GIL acts as a constant bottleneck, locking the interpreter state regardless of algorithmic complexity.",
                "follow_up_probes": ["Why didn't the creators of Python just remove the GIL entirely?", "How does the `multiprocessing` module bypass the GIL limitations?"]
            }
        ]
    }
