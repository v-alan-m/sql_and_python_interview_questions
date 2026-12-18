import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'memory', 'garbage-collection'],
        "title": "Cyclic Garbage Collection",
        "subtitle": "garbage-collection",
        "description": "In Python, standard memory management relies heavily on reference counting alongside a generational cyclic garbage collector.",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "Consider what happens when reference counting fails. Reference counting goes to zero when an object has no references. What if two unreachable objects reference each other?",
        "solution_python": 'result = "Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Python's primary memory management system is reference counting. Every time you create a reference to an object, its reference count increments; when that reference goes out of scope or is reassigned, the count decrements. Once the count reaches zero, the memory is immediately deallocated.

However, reference counting has a fatal flaw: **reference cycles**.
If `object A` has an attribute pointing to `object B`, and `object B` has an attribute pointing to `object A`, their reference counts will both be at least `1`. Even if you delete all external variables referencing these objects, they form an "isolated island" of memory that reference counting alone can never reclaim, leading to a memory leak.

To solve this, CPython includes a supplemental **generational cyclic garbage collector** (`gc` module). The GC periodically pauses the application to scan for these unreachable isolated islands and reclaims the memory. 

- Option A is incorrect because overwriting variables simply decrements old reference counts and increments new ones; the old integers are properly cleaned up via standard reference counting.
- Option C is incorrect because a `RecursionError` exhausts the C call stack, which is unrelated to garbage collection.
- Option D is incorrect because unclosed files cause resource leaks (file descriptors), not necessarily memory leaks handled by the cyclic GC.""",
        "big_o_explanation": "O(N) - The cyclic garbage collector must traverse all tracked container objects (lists, dicts, instances) to detect and resolve cycles.",
        
        "mcq_questions": [
             {
                 "question": "Which of the following scenarios specifically requires Python's generational cyclic garbage collector to intervene to prevent memory leaks?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "A large list of immutable integers being repeatedly overwritten.", "is_correct": False},
                     {"label": "B", "text": "Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted.", "is_correct": True},
                     {"label": "C", "text": "Deeply nested recursive function calls that exceed the recursion depth limit.", "is_correct": False},
                     {"label": "D", "text": "Opening a file connection without using a context manager or explicitly calling close().", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** When two custom instances hold attributes referencing each other, their reference counts stay at least `1` even after all external names are deleted, forming an unreachable reference cycle that only CPython's generational cyclic garbage collector (`gc`) can detect and reclaim.
- **A — Wrong:** Reassigning elements in a list of immutable integers simply decrements old reference counts to zero, so standard reference counting reclaims them immediately without cyclic GC.
- **C — Wrong:** Deep recursion exhausts the interpreter's call stack and raises `RecursionError`, which is a stack-depth limit unrelated to cyclic heap garbage collection.
- **D — Wrong:** Leaving files open leaks operating-system file descriptors until finalization or process exit rather than creating an unreachable reference cycle requiring cyclic GC."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Cyclic Garbage Collection",
                "scenario": "In Python, standard memory management relies heavily on reference counting alongside a generational cyclic garbage collector.",
                "hint": "Consider what happens when reference counting fails. Reference counting goes to zero when an object has no references. What if two unreachable objects reference each other?",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of Python's memory management", "Differentiating between reference counting and cyclic GC"],
                "solution_code": 'result = "Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted."',
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** CPython manages heap memory with two cooperating subsystems: immediate **reference counting** (`Py_INCREF` / `Py_DECREF`) and a supplemental **generational cyclic garbage collector** (`gc` module).
- **Question focus:** Identify the exact runtime memory pattern where reference counting alone fails and allows a leak unless the cyclic collector intervenes.
- **Key constraint:** Reference counting reclaims any acyclic object graph the instant its reference count drops to `0`, so the cyclic GC is specifically needed for **mutually referencing container objects** that become unreachable from program roots.

#### 2. Core Mechanism
- **Reference counting (primary path):** Every CPython object stores an integer `ob_refcnt` in its header. Binding a variable, storing an item in a container, or passing an argument increments `ob_refcnt`; deleting a name, overwriting a slot, or exiting a scope decrements it. When `ob_refcnt == 0`, CPython immediately runs finalizers and frees the object's memory in `O(1)` time per deallocation.
- **Why reference cycles break reference counting:** Suppose instance `a` stores `a.peer = b` and instance `b` stores `b.peer = a`. Each object has `ob_refcnt == 2` (one external variable plus one internal attribute reference). Executing `del a; del b` drops both counts from `2` to `1`—never `0`—leaving an unreachable "island" pinned on the heap forever under pure reference counting.
- **How CPython's generational cyclic GC resolves cycles:**
  - Only **container objects** capable of holding references to other objects (custom instances, `dict`, `list`, `set`, `tuple`, closures) are tracked by `gc`; atomic immutable objects like `int`, `float`, and `str` cannot form cycles on their own.
  - Tracked containers are partitioned into three generations (`0`, `1`, `2`) based on survival age (the generational hypothesis: most objects die young).
  - When allocation counts minus deallocation counts cross a generation threshold, CPython computes tentative reference counts (`gc_refs`) by subtracting internal references coming from other containers in the scanned generation. Any container island whose remaining `gc_refs` drops to `0` has zero external roots and is collected by invoking `tp_clear` to break the references.

#### 3. Option-by-Option Breakdown
- **Option A — Incorrect:** Repeatedly overwriting immutable integers in a `list` only replaces object pointers inside a single container. Each replaced `int` has its reference count decremented immediately and freed (unless interned) with zero cyclic references involved.
- **Option B — Correct:** Two custom object instances pointing to each other through instance attributes maintain `ob_refcnt >= 1` after their external variables are deleted. Reference counting cannot reach `0`, so the generational cyclic GC must traverse tracked containers, detect the isolated cycle, and reclaim both objects.
- **Option C — Incorrect:** Exceeding `sys.getrecursionlimit()` raises `RecursionError` to protect the C execution stack from overflow. Unwinding frames releases local references via standard reference counting; this is a call-stack limit, not a cyclic heap leak.
- **Option D — Incorrect:** Opening a file without a `with` context manager or `.close()` risks leaking OS file descriptors (and delaying buffer flushes) until the file object's destructor runs, which is a resource-lifecycle issue rather than a cyclic reference graph.

#### Putting It Together
In CPython, reference counting handles the overwhelming majority of deallocations deterministically and immediately whenever `ob_refcnt` hits `0`. The generational cyclic GC exists specifically as a safety net for **isolated reference cycles among container objects** (Option B)—such as mutually linked custom instances, parent-child DOM/tree nodes without `weakref`, or self-referential closures—preventing unbounded heap growth in long-running services.""",
                "expected_output": 'Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted.',
                "big_o_explanation": "O(N) - The cyclic garbage collector must traverse all tracked container objects (lists, dicts, instances) to detect and resolve cycles.",
                "follow_up_probes": ["How can you manually trigger or disable Python's garbage collector?", "Can you explain how generational garbage collection optimizes performance?"]
            }
        ]
    }
