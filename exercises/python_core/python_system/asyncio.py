import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'concurrency', 'asyncio'],
        "title": "Asyncio",
        "subtitle": "Asyncio",
        "description": "Consider the asynchronous Python script below handling API requests using asyncio:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": "No specific code required.",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": """result = "The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish." """,
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question tests your architectural understanding of Python's asynchronous I/O model. As a lead engineer, choosing between multi-threading, multi-processing, or asyncio dictates the scalability of your entire backend.

1. **Cooperative Multitasking:** Unlike OS-level threads where the operating system forcibly pauses threads (preemptive multitasking), `asyncio` uses *cooperative* multitasking. The coroutines themselves must explicitly declare when they are ready to pause.
2. **The Yield Point:** The `await` keyword is that declaration. It acts similarly to a `yield` in a generator. When the interpreter hits `await fetch_data()`, the current coroutine is suspended, its local state is preserved, and control is explicitly handed back to the central Event Loop.
3. **Concurrency on a Single Thread:** Because control was returned, the single OS thread is not blocked waiting for the network response. The Event Loop immediately switches to executing other queued coroutines. 
4. **Resumption:** Once the OS signals that the I/O for `fetch_data()` is ready, the Event Loop schedules the original coroutine to resume exactly where it left off.

This model allows a single Python thread to handle tens of thousands of concurrent network connections, massively outperforming standard threading for I/O bound workloads.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "When the interpreter encounters an `await` expression (e.g., `await fetch_data()`), what happens behind the scenes at the system level?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """The current thread is blocked entirely until the I/O operation completes, mimicking synchronous execution.""", "is_correct": False},
                     {"label": "B", "text": """A new thread is instantly spawned to handle the I/O request to bypass the Global Interpreter Lock (GIL).""", "is_correct": False},
                     {"label": "C", "text": """The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish.""", "is_correct": True},
                     {"label": "D", "text": """The function triggers an immediate interrupt signal at the OS level to force I/O prioritization.""", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** `asyncio` relies on single-threaded cooperative multitasking, so `await` suspends the current coroutine, saves its execution frame, and yields control to the event loop to run other ready tasks while non-blocking I/O completes.
- **A — Wrong:** Blocking the OS thread describes synchronous I/O (such as `requests.get()`), defeating `asyncio`'s non-blocking event-loop concurrency.
- **B — Wrong:** `await` does not spawn OS threads or bypass the GIL; coroutines multiplex on a single event-loop thread unless explicitly offloaded via `asyncio.to_thread()`.
- **D — Wrong:** `await` registers non-blocking socket/I/O readiness with OS selectors (`epoll`/`kqueue`/`IOCP`) rather than sending an OS interrupt signal to prioritize I/O."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the asynchronous Python script below handling API requests using asyncio:",
                "hint": "Asyncio runs on a single thread. How does it manage to handle multiple network requests concurrently without blocking?",
                "data": "No specific code required.",
                "evaluation_criteria": ["Deep understanding of Event Loops and Cooperative Multitasking", "Differentiating Asyncio from Multithreading", "Scalability architecture"],
                "solution_code": """result = "The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish." """,
                "expected_output": "The function yields control back to the event loop, suspending its state and allowing the event loop to run other scheduled coroutines while waiting for the I/O to finish.",
                "big_o_explanation": "O(1) Context Switch Time. Switching between coroutines is vastly cheaper than switching OS-level threads.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** An asynchronous Python backend script handles multiple concurrent API requests using `asyncio` on a single OS thread.
- **Trigger Expression:** The interpreter reaches an `await` expression inside a coroutine, such as `await fetch_data()`, which initiates an I/O-bound network call.
- **Architectural Constraint:** Network API calls spend almost all wall-clock time waiting on remote sockets rather than consuming local CPU cycles. The runtime must keep the single Python thread productive instead of idling while waiting for packets.

#### 2. Core Mechanism
- **Cooperative Multitasking vs. Preemption:** OS threads rely on *preemptive* scheduling where the kernel interrupts threads unpredictably and pays OS context-switch overhead. `asyncio` uses *cooperative* multitasking on one OS thread: a coroutine runs uninterrupted until it explicitly hits an `await` suspension point.
- **Coroutine Frame Suspension:** When Python evaluates `await fetch_data()`, the awaitable registers a non-blocking socket/file descriptor with the event loop's OS I/O multiplexer (`epoll` on Linux, `kqueue` on macOS, `IOCP` on Windows) and returns control to the loop. The paused coroutine's local variables and instruction pointer remain intact in its heap-allocated coroutine frame.
- **Event Loop Scheduling:** With control returned, the event loop immediately pops the next ready coroutine from its ready queue and executes it on the same thread—requiring zero thread creation and O(1) user-space switching.
- **Completion & Resumption:** Once the OS multiplexer signals that `fetch_data()`'s socket has data ready to read, the event loop marks the waiting coroutine's `Future`/`Task` as done and re-queues the coroutine to resume right after the `await` expression with the returned result.

#### 3. Option-by-Option Breakdown
- **A (Current thread blocked until I/O finishes) — Wrong:** Describes blocking synchronous I/O; freezing the event-loop thread would stall every other concurrent API request queued on that loop.
- **B (New thread spawned per I/O request to bypass the GIL) — Wrong:** `asyncio` executes coroutines on a single thread without spawning worker threads on `await`; thread pools are only used if you explicitly call `asyncio.to_thread()` or `loop.run_in_executor()`.
- **C (Yields control to the event loop, suspending state so other coroutines run) — Correct:** Accurately captures `await` as a cooperative yield point that preserves coroutine frame state and multiplexes non-blocking I/O on the event loop.
- **D (Triggers an immediate OS interrupt signal for I/O prioritization) — Wrong:** User-space coroutines cannot issue hardware/OS prioritization interrupts; `asyncio` passively awaits readiness notifications from standard OS event selectors.

#### Putting It Together
In an `asyncio` API client, calling `await fetch_data()` does not spin up a thread or freeze the process. Instead, it hands control back to the single-threaded event loop, which schedules other ready coroutines while the OS monitors the open sockets in the background. Use `asyncio` for high-concurrency I/O-bound workloads (thousands of simultaneous HTTP/DB calls), keep blocking CPU work off the loop, and reach for multiprocessing when you actually need parallel CPU execution across cores.""",
                "follow_up_probes": ["What happens if you run a heavy CPU-bound calculation (like computing primes) inside an async function?", "How do you safely mix synchronous legacy code with asyncio?"]
            }
        ]
    }
