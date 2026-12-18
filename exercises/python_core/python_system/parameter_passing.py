import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'memory', 'references', 'functions'],
        "title": "Parameter Passing",
        "subtitle": "Parameter Passing",
        "description": "Analyze the function argument passing behavior shown below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": "No specific code required.",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = "By \"pass-by-assignment,\" where the function gets a copy of the reference to the object."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
In Python, the terminology "pass-by-value" or "pass-by-reference" (common in languages like C++ or Java) doesn't strictly apply in the traditional sense. Instead, Python uses a mechanism best described as "pass-by-assignment" or "pass-by-object-reference." 

Here is the breakdown of why this happens:
* **Everything is an Object:** In Python, everything (including integers and strings) is an object. There are no "primitive types" that are treated differently from a memory management perspective.
* **Copy of the Reference:** When you pass an argument to a function, a local variable (the parameter) is created in the function's local namespace. This local variable points to the *exact same object* in memory as the original argument. It is essentially receiving a copy of the reference.
* **Mutable vs. Immutable Behavior:** 
    * If you pass a **mutable object** (like a `list` or `dict`) and modify it *in-place* (e.g., `my_list.append(1)`), the caller will see the change because both the local variable and the original variable point to the same modified object.
    * If you pass an **immutable object** (like an `int`, `string`, or `tuple`) and try to change it (e.g., `x += 1`), Python creates a completely *new* object and rebinds the local variable to this new object. The original variable outside the function continues to point to the original, unchanged object. 
* **Reassignment:** If you completely reassign the parameter inside the function, it simply breaks the local reference to the original object and binds the local name to a new object. It does *not* affect the caller's variable.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "How are arguments passed to functions in Python?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """Always by value; a copy of the argument is passed, and the original is never modified.""", "is_correct": False},
                     {"label": "B", "text": """Always by reference; a pointer to the original argument is passed and can always be changed.""", "is_correct": False},
                     {"label": "C", "text": """By \"pass-by-assignment,\" where the function gets a copy of the reference to the object.""", "is_correct": True},
                     {"label": "D", "text": """Primitive types are passed by value, while all objects are passed by reference.""", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** Python binds each parameter name in the callee's local frame to the same heap object reference passed by the caller ("pass-by-assignment" or "pass-by-object-reference"), so in-place mutations on mutable objects are visible to the caller while local rebindings are not.
- **A — Wrong:** Python does not deep-copy arguments on call; mutating a passed `list` or `dict` in-place directly modifies the caller's object.
- **B — Wrong:** Python does not pass an alias to the caller's variable slot, so reassigning the parameter inside the function never rebinds the caller's variable.
- **D — Wrong:** Python has no primitive types separate from objects; integers, strings, and containers all follow the exact same object-reference assignment rule."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the function argument passing behavior shown below:",
                "hint": "Focus on how Python treats object references under the hood, specifically the difference between mutable and immutable objects when passed to a local namespace.",
                "data": "No specific code required.",
                "evaluation_criteria": ["Understanding of pass-by-assignment", "Ability to distinguish mutable vs immutable behavior", "Clarity on namespace bindings"],
                "solution_code": 'result = "By \"pass-by-assignment,\" where the function gets a copy of the reference to the object."',
                "expected_output": "By \"pass-by-assignment,\" where the function gets a copy of the reference to the object.",
                "big_o_explanation": "O(1) Memory Overhead. Passing arguments only requires copying references, regardless of the underlying object size.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** Evaluate how Python passes arguments from a caller's scope into a function's parameter names without any special syntax such as C++ `&` references or C pointer dereferences.
- **Core Distinction Tested:** Separating **object mutation** (altering the heap object's internal state) from **name rebinding** (pointing a local parameter name at a different object).
- **Workload Property:** Passing a 10-byte `int` or a 1 GB `list` incurs the same `O(1)` argument-passing overhead because Python copies only the object pointer, never the underlying object payload.

#### 2. Core Mechanism
1. **Everything Is a Heap Object:** In CPython, numbers (`int`, `float`), strings (`str`), tuples, lists, dictionaries, and functions are all heap-allocated `PyObject` structures referenced by pointers stored in namespaces.
2. **Call-Time Binding (`pass-by-assignment`):** When calling `func(arg)`, Python creates a new local frame and performs the exact equivalent of `param = arg`. The local name `param` receives a copy of the reference pointing to the identical object in memory (`id(param) == id(arg)`).
3. **In-Place Mutation on Mutable Objects:** Calling a mutating method (such as `param.append(1)` on a `list` or `param["k"] = v` on a `dict`) modifies the shared heap object in place. Because the caller's variable still points to that same object, the caller observes the change.
4. **Rebinding & Immutable Operations:** Executing `param = new_value` or an operation on an immutable object like `param += 1` (which resolves to `param = param + 1` for `int`) creates or selects another object and rebinds only the local name `param` in the callee's frame. The caller's binding continues pointing to the original object untouched.

#### 3. Option-by-Option Breakdown
- **A — Wrong:** Classical pass-by-value copies the object's data so the caller can never be affected; in Python, mutating a passed `list` or `dict` in place visibly alters the caller's object.
- **B — Wrong:** Classical pass-by-reference aliases the caller's variable slot so reassigning `param = 99` would overwrite the caller's variable; in Python, rebinding a parameter only updates the callee's local namespace.
- **C — Correct:** "Pass-by-assignment" (also called "pass-by-object-reference") accurately captures both halves of Python's behavior: the function receives a copy of the object reference, enabling shared in-place mutations while isolating local reassignments.
- **D — Wrong:** Unlike Java or C#, Python does not split values into stack primitives vs. heap objects; an `int` is passed by the exact same reference-copy mechanism as a `list`, and merely appears value-like because `int` instances are immutable.

#### Putting It Together
Every Python function call behaves identically to local assignment: `param` starts pointing to the caller's exact object in `O(1)` time without copying data. If the function mutates a mutable object in place, the caller sees the mutation; if the function rebinds the parameter name (including operations on immutable objects like `int`, `str`, or `tuple`), only the local frame changes and the caller's reference stays intact.""",
                "follow_up_probes": ["How would this behavior affect a large pandas DataFrame passed into a function?", "How do you enforce immutability for a dictionary-like structure?"]
            }
        ]
    }
