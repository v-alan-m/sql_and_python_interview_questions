import pandas as pd

def get_exercise():
    return {
        "levels": ['senior'],
        "tags": ['python-core', 'python', 'mcq', 'oop', 'inheritance'],
        "title": "Multiple Inheritance and MRO",
        "subtitle": "mro",
        "description": "Consider the following Python code demonstrating multiple inheritance:",
        "difficulty_level": "hard",
        "source_inspiration": "Anki Deck",
        "data": """class A:
    def process(self): return "A"
class B(A):
    def process(self): return "B" + super().process()
class C(A):
    def process(self): return "C" + super().process()
class D(B, C):
    def process(self): return "D" + super().process()

obj = D()
print(obj.process())""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "Do not assume `super()` always calls the immediate parent class. `super()` traverses the Method Resolution Order (MRO) dynamically. Check `D.mro()`.",
        "solution_python": 'result = "DBCA"',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Multiple inheritance in Python relies on an algorithm known as **C3 Linearization** to generate a consistent Method Resolution Order (MRO). The MRO is a flat, ordered list of classes that Python searches when a method is invoked.

For `class D(B, C)`, the C3 linearization algorithm guarantees two things:
1. Children precede their parents (D comes before B and C; B and C come before A).
2. The order of base classes is preserved (B comes before C because it was declared as `D(B, C)`).

This resolves the MRO of `D` to: `[D, B, C, A, object]`.

The biggest misconception among developers is that `super()` refers to the direct textual parent of the class it resides in. **This is false.** `super()` dynamically looks at the *instance's* MRO and delegates the call to the next class in that sequence.

Let's trace the execution of `obj.process()`:
1. `obj` is an instance of `D`. The call lands in `D.process()`, which returns `"D" + super().process()`. Here, `super()` finds `B` as the next class in the MRO.
2. We jump to `B.process()`, which returns `"B" + super().process()`. **Crucially**, `super()` here looks at the MRO `[D, B, C, A, object]`. The next class after `B` is **`C`**, not `A`.
3. We jump to `C.process()`, returning `"C" + super().process()`. The next class after `C` is `A`.
4. We jump to `A.process()`, which simply returns `"A"`.

Bubbling back up, we get `"D" + "B" + "C" + "A"`, resulting in `"DBCA"`. This specific arrangement prevents the "Diamond Problem" where `A`'s method might be called twice.

- Options A, C, and D are incorrect because they fail to properly evaluate the C3 Linearization order and the dynamic delegation behavior of `super()`.""",
        "big_o_explanation": "O(L) where L is the depth of the class hierarchy. MRO generation and attribute lookup occur linearly along the inheritance chain.",
        
        "mcq_questions": [
             {
                 "question": "What is the output printed to the console?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "DBCA", "is_correct": True},
                     {"label": "B", "text": "DBAC", "is_correct": False},
                     {"label": "C", "text": "DBA", "is_correct": False},
                     {"label": "D", "text": "DCBA", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** C3 linearization computes `D.__mro__` as `(D, B, C, A, object)`, and `super()` dynamically delegates to the next class in the runtime instance's MRO, so `D -> B -> C -> A` concatenates `"D" + "B" + "C" + "A"` into `"DBCA"`.
- **B — Wrong:** `"DBAC"` assumes `B`'s `super()` jumps directly to its textual parent `A` before visiting `C`, violating C3 linearization where shared ancestor `A` must wait until after all subclasses (`B` and `C`).
- **C — Wrong:** `"DBA"` completely skips `C.process()`, ignoring that `super()` inside `B` traverses `D`'s full MRO rather than halting along the `B -> A` branch alone.
- **D — Wrong:** `"DCBA"` reverses the left-to-right base-class declaration order in `class D(B, C)`, where `B` is explicitly listed ahead of `C`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Multiple Inheritance and MRO",
                "scenario": "Consider the following Python code demonstrating multiple inheritance:",
                "hint": "Do not assume `super()` always calls the immediate parent class. `super()` traverses the Method Resolution Order (MRO) dynamically. Check `D.mro()`.",
                "data": """class A:
    def process(self): return "A"
class B(A):
    def process(self): return "B" + super().process()
class C(A):
    def process(self): return "C" + super().process()
class D(B, C):
    def process(self): return "D" + super().process()

obj = D()
print(obj.process())""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of C3 Linearization algorithm", "Dynamic delegation behavior of super() across multiple inheritance diamonds"],
                "solution_code": 'result = "DBCA"',
                "full_explanation": r"""#### 1. Base Class (`A`)

**`class A:`**
- `class A:` — defines the root class at the top of the diamond hierarchy (implicitly inheriting from `object`), providing the base case that terminates the `super()` call chain.

**`def process(self): return "A"`**
- `def process(self):` — defines the cooperative method signature shared across all four classes, receiving the runtime instance `self` (which will be an instance of `D`).
- `return "A"` — returns the string literal `"A"` without calling `super()`, ending recursive delegation along the MRO.

#### 2. Left & Right Diamond Branches (`B` and `C`)

**`class B(A):`**
- `class B(A):` — declares `B` as a direct subclass of `A`, giving `B` an isolated MRO of `[B, A, object]`.

**`def process(self): return "B" + super().process()`**
- `def process(self):` — overrides `A.process` on `B`.
- `"B" +` — prefixes `"B"` onto the string returned by the next class in `type(self).__mro__`.
- `super().process()` — creates a `super(B, self)` proxy. Because `self` is an instance of `D`, `super()` searches `D.__mro__` right after `B`, which resolves to **`C.process`**—not `A.process`.

**`class C(A):`**
- `class C(A):` — declares `C` as a second direct subclass of `A`, forming the right arm of the diamond with an isolated MRO of `[C, A, object]`.

**`def process(self): return "C" + super().process()`**
- `def process(self):` — overrides `A.process` on `C`.
- `"C" +` — prefixes `"C"` onto the result of the next class in `type(self).__mro__`.
- `super().process()` — creates a `super(C, self)` proxy; inside `D.__mro__ = [D, B, C, A, object]`, the class immediately following `C` is `A`, so this delegates to `A.process()`.

#### 3. Diamond Subclass (`D`)

**`class D(B, C):`**
- `class D(B, C):` — inherits from both `B` and `C` in left-to-right local precedence order. C3 linearization merges `[D] + merge([B, A, object], [C, A, object], [B, C])` into `[D, B, C, A, object]`, ensuring `B` precedes `C` and both precede their shared base `A`.

**`def process(self): return "D" + super().process()`**
- `def process(self):` — overrides `process` on `D`, serving as the entry point when invoked on a `D` instance.
- `"D" +` — prefixes `"D"` onto the concatenated result bubbled back from the rest of the MRO.
- `super().process()` — creates `super(D, self)` and dispatches to the class immediately after `D` in `D.__mro__`, which is `B.process()`.

#### 4. Instantiation & Execution

**`obj = D()`**
- `D()` — instantiates `D`, setting `type(obj)` to `D` and locking in `D.__mro__ = (D, B, C, A, object)` for every `super()` lookup on `obj`.
- `obj =` — binds the new `D` instance to `obj`.

**`print(obj.process())`**
- `obj.process()` — initiates the cooperative `super()` chain starting at `D.process(obj)` and returns `"DBCA"`.
- `print(...)` — writes `"DBCA"` to standard output.

#### Option-by-Option Breakdown
- **Option A (`DBCA`) — Correct:** Follows `D.__mro__` exactly (`D -> B -> C -> A`), concatenating `"D" + "B" + "C" + "A"` into `"DBCA"` while calling `A.process` only once.
- **Option B (`DBAC`) — Incorrect:** Assumes `B`'s `super()` jumps directly to `A` before `C`, which violates C3 linearization's monotonicity rule (shared parent `A` cannot appear before subclass `C`).
- **Option C (`DBA`) — Incorrect:** Treats `super()` as static single-parent dispatch (`D -> B -> A`), silently dropping `C` from the inheritance chain.
- **Option D (`DCBA`) — Incorrect:** Reverses the base-class order in `class D(B, C)`; `"DCBA"` would only be produced if `D` were declared as `class D(C, B)`.

#### Putting It Together
When `obj = D()` is created, Python uses `D`'s C3-linearized MRO `[D, B, C, A, object]`. Calling `obj.process()` enters `D.process` (`"D" + ...`), delegates via `super()` to `B.process` (`"B" + ...`), delegates across the diamond to `C.process` (`"C" + ...`), and reaches the base case `A.process` (`"A"`). As the call stack unwinds, string concatenation evaluates `"C" + "A"` -> `"CA"`, `"B" + "CA"` -> `"BCA"`, and `"D" + "BCA"` -> `"DBCA"`, which `print()` outputs.""",
                "expected_output": 'DBCA',
                "big_o_explanation": "O(L) where L is the depth of the class hierarchy. MRO generation and attribute lookup occur linearly along the inheritance chain.",
                "follow_up_probes": ["What happens if you define `class D(C, B)` instead?", "Can a class hierarchy be rejected by Python? If so, why?"]
            }
        ]
    }
