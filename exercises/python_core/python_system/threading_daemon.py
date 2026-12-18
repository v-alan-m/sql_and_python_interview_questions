import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'concurrency', 'threading'],
        "title": "Daemon Threads",
        "subtitle": "threading",
        "description": "Review how Python's `threading` module handles daemon threads during program shutdown.",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "Consider what happens to the main program when all non-daemon threads have finished executing.",
        "solution_python": 'result = "The program will exit even if the daemon thread is still running."',
        "deep_dive": "**Why this is correct (Lead Engineer Perspective):**\nThis question evaluates your knowledge of thread lifecycle management in Python.\n\n* **The Interpreter Lifespan:** By design, the Python interpreter remains alive and active as long as there is at least one non-daemon thread (including the main thread) actively running.\n* **The Role of Daemon Threads:** Setting `daemon=True` on a thread explicitly flags it as a background utility task (e.g., a background garbage collector, a heartbeat monitor, or a background cache refresher). \n* **Forceful Termination:** Once the main thread and all other standard threads conclude their execution, Python will not wait for daemon threads to finish. It will forcefully terminate them and exit the program immediately. \n\nUnderstanding this distinction is critical; if you spawn a thread to write critical data to a database and accidentally flag it as a daemon, the program might exit before the write completes, leading to data loss.",
        "big_o_explanation": "N/A - This is a concurrency lifecycle concept.",
        "mcq_questions": [
             {
                 "question": "In Python's threading module, what is the primary consequence of setting a thread as a \"daemon\" thread?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "The daemon thread is given a higher execution priority over non-daemon threads.", "is_correct": False},
                     {"label": "B", "text": "The program will exit even if the daemon thread is still running.", "is_correct": True},
                     {"label": "C", "text": "The daemon thread is not allowed to access any global variables.", "is_correct": False},
                     {"label": "D", "text": "The daemon thread runs in the background and cannot be manually joined.", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Python exits as soon as only daemon threads remain alive, abruptly terminating any still-running daemon threads without waiting for them to finish.
- **A — Wrong:** The `daemon` flag controls interpreter shutdown behavior only and does not change OS thread scheduling priority.
- **C — Wrong:** Daemon threads share the exact same process address space and global variables as non-daemon threads.
- **D — Wrong:** Calling `t.join()` on a daemon thread is completely legal and blocks the calling thread until the daemon finishes (or the optional timeout expires)."""
             }
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Review how Python's `threading` module handles daemon threads during program shutdown.",
                "hint": "Consider what happens to the main program when all non-daemon threads have finished executing.",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of daemon threads", "Knowledge of interpreter lifecycle"],
                "solution_code": 'result = "The program will exit even if the daemon thread is still running."',
                "expected_output": 'The program will exit even if the daemon thread is still running.',
                "big_o_explanation": "N/A",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** Evaluate how Python's `threading` module manages process termination when a `threading.Thread` is configured with `daemon=True` (either via `threading.Thread(target=..., daemon=True)` or by setting `t.daemon = True` before `t.start()`).
- **Shutdown Condition Tested:** Determining which threads block interpreter exit vs. which threads are killed immediately when the main program finishes.
- **Operational Risk:** Marking a thread that writes files, flushes database commits, or holds external locks as a daemon risks abrupt mid-operation termination and data corruption because `finally` blocks and context-manager `__exit__` hooks may never execute.

#### 2. Core Mechanism
1. **Non-Daemon Tracking:** On shutdown, after the main thread finishes its top-level code, CPython's `threading._shutdown()` iterates over all active non-daemon threads and calls `.join()` on each one, keeping the interpreter process alive until every non-daemon thread exits cleanly.
2. **Daemon Exemption:** Threads marked `daemon=True` are excluded from that shutdown join barrier. Once zero non-daemon threads remain alive, the Python process begins tearing down the interpreter immediately.
3. **Abrupt Termination:** Remaining daemon threads are terminated abruptly at process exit without graceful cancellation signals, meaning open buffers, temp files, or in-flight transactions may be left incomplete.
4. **Runtime Equivalence While Alive:** Prior to shutdown, a daemon thread behaves identically to a non-daemon thread—it shares the same heap, module globals, and GIL, runs at normal OS scheduling priority, and can still be awaited explicitly with `t.join()`.

#### 3. Option-by-Option Breakdown
- **A — Wrong:** Python's `threading` API does not expose OS thread priority controls through `daemon=True`; daemon and non-daemon threads are scheduled identically by the operating system.
- **B — Correct:** The defining consequence of `daemon=True` is that the interpreter will not wait for the thread at shutdown and will exit even while the daemon thread is still running.
- **C — Wrong:** All threads inside a Python process—daemon or non-daemon—share the same memory space and have full access to module-level global variables.
- **D — Wrong:** You can explicitly call `t.join()` on a daemon thread from the main thread to wait for it; `daemon=True` only prevents Python's automatic shutdown sequence from waiting on it implicitly.

#### Putting It Together
Use `daemon=True` strictly for stateless, expendable background tasks (such as periodic heartbeats, metrics polling, or cache warmers) that can safely vanish the instant the main program finishes. For any worker performing durable I/O or stateful cleanup, keep `daemon=False` and coordinate graceful shutdown via a `threading.Event` stop flag followed by `t.join()`.""",
                "follow_up_probes": ["Can you `join()` a daemon thread? What happens if you do?"]
            }
        ]
    }
