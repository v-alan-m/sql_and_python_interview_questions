import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'memory', 'garbage-collection'],
        "title": "Garbage Collection",
        "subtitle": "Garbage Collection",
        "description": "In Python, standard memory management relies heavily on reference counting alongside a generational cyclic garbage collector. Analyze the example below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": "No specific code required.",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = "Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question tests your knowledge of Python's dual-strategy memory management. As a lead engineer, diagnosing memory leaks in long-running services requires understanding how cyclic references occur and how they are resolved.

1. **Primary Strategy (Reference Counting):** Python primarily manages memory by keeping a count of how many references point to an object. When you delete a variable (`del x`), the count drops. If it hits zero, the memory is instantly freed.
2. **The Cyclic Flaw:** If `Object A` has an attribute pointing to `Object B`, and `Object B` has an attribute pointing to `Object A`, their internal reference counts are `1`. If you delete the global variables pointing to A and B, their counts remain at `1`. Standard reference counting will *never* free them because the count never reaches zero. They form an unreachable "island" in memory.
3. **The Fallback Strategy (Generational GC):** To solve this, Python utilizes a background Generational Garbage Collector. It periodically sweeps through objects in memory to detect these isolated cycles and safely tear them down.

While recursive calls cause a stack overflow and file connections leak file descriptors, only the cyclic reference specifically triggers the intervention of the generational cyclic GC.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "Which of the following scenarios specifically requires Python's generational cyclic garbage collector to intervene to prevent memory leaks?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """A large list of immutable integers being repeatedly overwritten.""", "is_correct": False},
                     {"label": "B", "text": """Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted.""", "is_correct": True},
                     {"label": "C", "text": """Deeply nested recursive function calls that exceed the recursion depth limit.""", "is_correct": False},
                     {"label": "D", "text": """Opening a file connection without using a context manager or explicitly calling close().""", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Mutual references keep both objects' reference counts at `>= 1` even after all external variables are deleted, so standard reference counting cannot free them and CPython's generational cyclic GC must detect and reclaim the unreachable cycle.
- **A — Wrong:** Overwriting elements or rebinding a list of immutable integers drops the old objects' reference counts to `0` immediately, allowing reference counting alone to reclaim memory without cyclic GC.
- **C — Wrong:** Exceeding Python's call stack limit raises `RecursionError` and unwinds stack frames deterministically rather than creating an unreachable reference cycle for the cyclic GC.
- **D — Wrong:** Failing to close a file handle leaks an OS file descriptor until the file object is finalized (not a reference cycle); preventing this requires a `with` context manager or explicit `close()`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "In Python, standard memory management relies heavily on reference counting alongside a generational cyclic garbage collector. Analyze the example below:",
                "hint": "Standard reference counting fails when objects hold references to each other but are disconnected from the main program scope.",
                "data": "No specific code required.",
                "evaluation_criteria": ["Deep understanding of Python memory management", "Ability to diagnose memory leaks", "Knowledge of Reference Counting vs Generational GC"],
                "solution_code": 'result = "Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted."',
                "expected_output": "Two custom object instances that maintain attributes pointing to each other, creating an isolated island after their original variables are deleted.",
                "big_o_explanation": "O(1) concept. However, running the cyclic GC is computationally expensive and runs asynchronously.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown

This conceptual stage examines CPython's two-layer memory-management architecture and asks you to isolate the exact failure mode that reference counting alone cannot solve:

- **Layer 1 — Reference Counting (`ob_refcnt`):** Primary, deterministic allocator/deallocator active on every object assignment, argument pass, container insertion, and variable deletion.
- **Layer 2 — Generational Cyclic Garbage Collector (`gc` module):** Secondary background collector that periodically inspects container objects to break unreachable reference cycles.
- **Diagnostic task:** Distinguish a true cyclic heap leak from normal object churn, call-stack overflow, and OS file-descriptor leaks.

#### 2. Core Mechanism

Understanding *when* the cyclic GC must intervene requires tracing how object reference counts behave in memory:

- **Deterministic Reference Counting:**
  - Every `PyObject` header carries an integer `ob_refcnt` tracking how many pointers reference it.
  - Binding a name or inserting into a container increments `ob_refcnt`; rebinding, leaving scope, or running `del` decrements it.
  - The instant `ob_refcnt` hits `0`, CPython immediately invokes the object's deallocator and returns its memory—no cyclic GC sweep is needed.
- **Why Reference Cycles Defeat Reference Counting:**
  - Suppose instance `a` stores `a.partner = b` and instance `b` stores `b.partner = a`.
  - Each instance now has `ob_refcnt == 2` (one from its local/global variable, one from the other instance's `__dict__`).
  - Executing `del a` and `del b` removes all program-reachable pointers, decrementing both counts from `2` to `1`.
  - Because neither count reaches `0`, reference counting leaves both objects allocated indefinitely as an unreachable "island" in heap memory.
- **How CPython's Generational Cyclic GC Reclaims Cycles:**
  - Tracks only container objects capable of holding references to other objects (custom instances, `dict`, `list`, `set`, `tuple`, closures) across three generations (`0`, `1`, `2`), collecting younger objects most frequently under the weak generational hypothesis.
  - During a collection pass, the GC copies each tracked container's `ob_refcnt` into a temporary `gc_refs` counter and subtracts `1` for every internal reference originating from another tracked container in the same collection set.
  - Any object whose adjusted `gc_refs` drops to `0` (and is not reachable from a container with `gc_refs > 0`) belongs to an unreachable cycle. The GC executes finalizers, breaks the cyclic pointers, and reclaims the heap blocks.

#### 3. Option-by-Option Breakdown

- **A — Incorrect:** Integers are immutable atomic values that cannot hold references to other objects; overwriting entries in a list immediately drops unreferenced integers' counts to `0`, which reference counting reclaims on the spot.
- **B — Correct:** Mutual attribute references between two custom instances keep both `ob_refcnt` values at `1` after external variables are deleted, making the generational cyclic GC strictly necessary to detect and reclaim the isolated cycle.
- **C — Incorrect:** Deep recursion exhausts Python's call stack limit (`sys.getrecursionlimit()`), raising `RecursionError` and unwinding stack frames deterministically—not creating an unreachable heap cycle.
- **D — Incorrect:** Leaving a file open without `with` or `close()` leaks an operating-system file descriptor (an external resource management bug); it does not create a reference cycle requiring cyclic GC intervention.

#### Putting It Together

In production Python services, reference counting handles the vast majority of acyclic memory reclamation deterministically with zero pause time. Only container reference cycles—such as parent-child DOM/graph nodes, observer callbacks, or mutually referencing custom instances—escape reference counting and require the generational cyclic GC (or preventive design via `weakref`) to avoid steady heap growth.""",
                "follow_up_probes": ["How can you manually trigger or disable the cyclic garbage collector?", "What is the weakref module and how does it prevent this issue?"]
            }
        ]
    }
