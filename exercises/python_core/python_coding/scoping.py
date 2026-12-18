import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['python-core', 'python', 'mcq', 'scoping', 'closures'],
        "title": "Global Variable Scoping",
        "subtitle": "scoping",
        "description": "Review how Python's `global` keyword controls variable scope inside functions.",
        "difficulty_level": "easy",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "By default, variables created inside a function belong exclusively to that function. What happens if you want to modify a variable defined at the top level of the module?",
        "solution_python": 'result = "It allows you to define a variable as global within a function, meaning it can be accessed from any scope."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

Python resolves variable names using the **LEGB rule** (Local, Enclosing, Global, Built-in). 

When you *read* a variable inside a function, Python automatically checks these scopes inside-out. You do not need any special keywords to read a global variable. However, when you *assign* a value to a variable inside a function (`my_var = 10`), Python's default behavior is to create a brand new **Local** variable, masking the global one.

The `global` keyword explicitly disables this default behavior. When you declare `global my_var` inside a function, you are telling the interpreter: *"Do not create a local variable named my_var. Instead, bind all assignments directly to the module-level variable named my_var."*

This makes the variable accessible and mutable across any scope within that module. However, relying heavily on `global` is considered an anti-pattern in software architecture, as it introduces hidden side-effects, makes testing difficult, and breaks encapsulation.

- Option B is incorrect because `global` explicitly *allows* outside variables to be modified.
- Option C is incorrect because `global` binds to the module's namespace, regardless of whether it is the "main" module or an imported one.
- Option D is incorrect because `global` declarations must occur *before* the variable is assigned within the function.""",
        "big_o_explanation": "O(1) - Namespace lookup and variable binding are constant time operations.",
        
        "mcq_questions": [
             {
                 "question": "Which of the following is True about Python's `global` keyword?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "It allows you to define a variable as global within a function, meaning it can be accessed from any scope.", "is_correct": True},
                     {"label": "B", "text": "It restricts the use of global variables inside a function, ensuring that no outside variable can be modified.", "is_correct": False},
                     {"label": "C", "text": "It can only be used within the main module of a Python program.", "is_correct": False},
                     {"label": "D", "text": "It is used to convert a local variable into a global one after a function has completed.", "is_correct": False},
                 ],
                 "explanation": r"""**Why A is correct:** Inside a function, assigning to a name creates a local variable by default, so declaring `global x` redirects all reads and assignments for `x` to the module's global namespace, making it accessible and mutable across scopes in that module.
- **B — Wrong:** `global` enables—rather than restricts—re-binding module-level variables from inside a function body.
- **C — Wrong:** `global` works inside functions in any Python module (whether imported or `__main__`), always binding to that defining module's global namespace.
- **D — Wrong:** `global` is a compile-time parser directive that must appear *before* assignment inside the function body, not a post-execution conversion of a local variable."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Global Variable Scoping",
                "scenario": "Review how Python's `global` keyword controls variable scope inside functions.",
                "hint": "By default, variables created inside a function belong exclusively to that function. What happens if you want to modify a variable defined at the top level of the module?",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of Python's LEGB scope resolution rule", "Appropriate use-cases and anti-patterns regarding global variables"],
                "solution_code": 'result = "It allows you to define a variable as global within a function, meaning it can be accessed from any scope."',
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown
- **Scenario:** Understand how Python's **LEGB** name-resolution model interacts with variable assignment inside functions, and what role the `global` keyword plays.
- **Question focus:** Identify the exact scoping effect of declaring `global <name>` inside a Python function body.
- **Key distinction:** Reading a module-level variable inside a function requires *no* keyword, whereas **rebinding (assigning)** a module-level variable from inside a function requires `global` to prevent Python from creating a shadowing local variable.

#### 2. Core Mechanism
- **LEGB resolution order:** When Python evaluates a bare variable name, it resolves scopes inside-out: **L**ocal (current function frame) -> **E**nclosing (outer nested functions) -> **G**lobal (current module's `__dict__`) -> **B**uilt-in (`builtins` module).
- **Compile-time local binding rule:** During bytecode compilation of a `def` block, Python scans the entire function body for assignment targets (`x = ...`, `x += 1`, `for x in ...`, `import x`). Any assigned name is statically compiled as a **Local** slot (`LOAD_FAST` / `STORE_FAST`). That is why assigning `x = x + 1` inside a function without `global x` raises `UnboundLocalError`, even if a module-level `x` exists.
- **What `global x` changes:** Placing `global x` in a function instructs the compiler to emit `LOAD_GLOBAL` and `STORE_GLOBAL` bytecodes for `x` instead of local slots. Even if `x` did not previously exist at module level, assigning to `x` inside that function creates `x` in the module's global namespace so any other function or code in that module can read or update it.
- **Scope boundary (`global` vs. `nonlocal`):** `global` always targets the **defining module's** namespace (not cross-module process-wide globals and not an outer enclosing function—that requires `nonlocal`).

#### 3. Option-by-Option Breakdown
- **Option A — Correct:** Declaring `global var` inside a function binds `var` directly to the module's global namespace—creating it globally if absent and allowing rebinding—so other functions and module-level scopes can access that variable.
- **Option B — Incorrect:** `global` explicitly permits a function to mutate module-level bindings rather than sandboxing or blocking outside modifications.
- **Option C — Incorrect:** Every `.py` module has its own global namespace; `global` works identically inside imported helper modules and inside `__main__`.
- **Option D — Incorrect:** `global` is parsed at function compile time and must precede any use or assignment of that name in the function body; it never retroactively promotes a local variable after the function returns.

#### Putting It Together
Python compiles any variable assigned inside a function as strictly local unless instructed otherwise. Adding `global <name>` switches the compiler to read and write the module-level namespace directly (Option A)—letting a function define or mutate a module-global variable visible across scopes—though in production Python, passing explicit parameters and returning values (or encapsulating state in a class) is strongly preferred over mutable globals.""",
                "expected_output": 'It allows you to define a variable as global within a function, meaning it can be accessed from any scope.',
                "big_o_explanation": "O(1) - Namespace lookup and variable binding are constant time operations.",
                "follow_up_probes": ["What is the difference between `global` and `nonlocal`?", "Why is using global variables considered a bad practice in large codebases?"]
            }
        ]
    }
