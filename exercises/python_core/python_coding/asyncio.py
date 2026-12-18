import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'concurrency', 'asyncio'],
        "title": "Asyncio Execution Model",
        "subtitle": "asyncio",
        "description": "Consider an asynchronous Python script handling API requests using asyncio.",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "Think about how asyncio differs from multi-threading. Does it spawn new OS threads, or does it multiplex within a single thread?",
        "solution_python": 'result = "The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Python's `asyncio` implements **cooperative multitasking** primarily within a single thread. This is a fundamentally different concurrency model compared to multi-threading or multi-processing. 

When the interpreter encounters the `await` keyword, it acts as a yield point. Instead of blocking the entire thread (which would freeze the application) or spawning an OS-level thread (which incurs heavy context-switching overhead and GIL contention), the coroutine effectively says: *"I'm going to wait for an I/O operation to complete. Here is my current state; pause me and let someone else run."*

Control is immediately handed back to the **Event Loop**. The event loop then looks at its queue of scheduled tasks and resumes the next ready coroutine. Once the underlying non-blocking I/O operation signals completion (via OS-level multiplexing primitives like `epoll` or `kqueue`), the event loop wakes the suspended coroutine back up to resume execution precisely where it left off.

- Option A describes synchronous, blocking execution, which is exactly what `asyncio` aims to avoid.
- Option B incorrectly suggests OS threads are used. `asyncio` is single-threaded by design.
- Option D incorrectly suggests OS-level interrupts are used to force prioritization, which is not how the user-space event loop operates.""",
        "big_o_explanation": "O(1) - Context switching between coroutines in the event loop is heavily optimized and generally operates in constant time per task switch, avoiding expensive OS-level thread context switches.",
        
        "mcq_questions": [
             {
                 "question": "When the interpreter encounters an `await` expression (e.g., `await fetch_data()`), what happens behind the scenes at the system level?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "The current thread is blocked entirely until the I/O operation completes, mimicking synchronous execution.", "is_correct": False},
                     {"label": "B", "text": "A new thread is instantly spawned to handle the I/O request to bypass the Global Interpreter Lock (GIL).", "is_correct": False},
                     {"label": "C", "text": "The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish.", "is_correct": True},
                     {"label": "D", "text": "The function triggers an immediate interrupt signal at the OS level to force I/O prioritization.", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** Encountering `await` suspends the current coroutine's execution frame and yields control back to the single-threaded event loop so other ready coroutines can run while the OS monitors non-blocking I/O readiness.
- **A — Wrong:** Blocking the entire thread until I/O finishes is synchronous execution, which `asyncio` specifically replaces with non-blocking suspension.
- **B — Wrong:** `asyncio` does not spawn OS threads per `await` call, and Python threads cannot bypass the GIL for Python bytecode anyway.
- **D — Wrong:** The event loop operates in user space using OS I/O multiplexing (`epoll`/`kqueue`/`IOCP`) rather than firing OS-level hardware interrupts to prioritize I/O."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Asyncio Execution Model",
                "scenario": "Consider an asynchronous Python script handling API requests using asyncio.",
                "hint": "Think about how asyncio differs from multi-threading. Does it spawn new OS threads, or does it multiplex within a single thread?",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of event loops", "Differentiating cooperative multitasking from threading"],
                "solution_code": 'result = "The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish."',
                "expected_output": 'The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish.',
                "big_o_explanation": "O(1) - Context switching between coroutines in the event loop is heavily optimized and generally operates in constant time per task switch, avoiding expensive OS-level thread context switches.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown

- **Workload:** An asynchronous Python script issuing concurrent network API requests with `asyncio` (an I/O-bound workload dominated by socket wait time rather than CPU computation).
- **Trigger Point:** The interpreter reaches an `await` expression inside an `async def` coroutine (for example, `await fetch_data()`).
- **Question Focus:** Identify what actually happens inside the Python runtime and OS boundary at that `await` suspension point, distinguishing cooperative multitasking from synchronous blocking, OS threading, and hardware interrupts.

#### 2. Core Mechanism

- **Cooperative Multitasking on One Thread:** `asyncio` runs a single-threaded **Event Loop** in user space. Only one coroutine executes Python bytecode at any instant, so there is no preemptive thread switching or GIL contention between coroutines.
- **Coroutine Suspension at `await`:** When a coroutine evaluates `await fetch_data()`, the awaitable registers its underlying non-blocking socket/future with the event loop's I/O selector (`epoll` on Linux, `kqueue` on macOS/BSD, `IOCP` on Windows) and yields control upward.
- **Frame Preservation:** Python freezes the suspended coroutine's local variables, instruction pointer, and call state on the heap inside the coroutine object—unlike a regular function whose stack frame is discarded on return.
- **Event Loop Scheduling:** While the pending network response travels over the wire, the event loop dequeues the next ready `Task` from its ready queue and runs it until *it* hits an `await` or finishes.
- **Resumption on I/O Readiness:** When the OS selector signals that the socket is readable or writable, the event loop marks the waiting future complete, re-enqueues the paused task, and resumes execution right after the `await` expression.

#### 3. Option-by-Option Breakdown

- **A — Wrong:** Describing the thread as completely blocked until I/O completes characterizes synchronous I/O (like `requests.get()` or `time.sleep()`). If `await` blocked the thread, concurrent API calls could never overlap on a single thread.
- **B — Wrong:** `asyncio` achieves concurrency without spawning an OS thread per request; creating threads adds kernel stack/context-switch overhead, and Python threads remain subject to the GIL for Python bytecode execution.
- **C — Correct:** Accurately captures all three parts of `await` semantics: yielding control to the event loop, preserving the coroutine's suspended execution state, and allowing other scheduled coroutines to make progress while non-blocking I/O completes.
- **D — Wrong:** `await` does not trigger an OS-level interrupt signal to force I/O prioritization; the event loop relies on standard user-space event notification polling (`select`/`epoll`/`kqueue`/`IOCP`).

#### Putting It Together

When a coroutine calls `await fetch_data()` for API Request 1, it registers a non-blocking socket with the event loop, saves its local execution state, and returns control to the loop. The same OS thread immediately advances API Request 2 and Request 3 up to their own `await` boundaries instead of sitting idle. Once the kernel reports that Request 1's response bytes have arrived, the event loop wakes Request 1's coroutine right where it paused—delivering high-concurrency I/O throughput with `O(1)` user-space task switches and zero thread-spawning overhead.""",
                "follow_up_probes": ["What happens if you accidentally write a blocking `time.sleep()` call inside a coroutine?", "How do you run blocking CPU-bound code within an asyncio application?"]
            }
        ]
    }
