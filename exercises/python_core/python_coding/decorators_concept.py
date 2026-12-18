import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['python-core', 'python', 'mcq', 'decorators', 'functions'],
        "title": "Decorator Fundamentals",
        "subtitle": "decorators",
        "description": "Review how Python decorators wrap and extend functions.",
        "difficulty_level": "easy",
        "source_inspiration": "Anki Deck",
        "data": None,
        "hide_data": True,
        "allowed_modes": ["Python"],
        "hint_python": "Think about why decorators are used. Are they strictly limited to certain functions, or are they a general-purpose design pattern?",
        "solution_python": 'result = "Decorators are primarily used to modify or enhance the behavior of a function without explicitly modifying its internal implementation."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

At a system architecture level, decorators implement the **Decorator Design Pattern**. They provide a clean, Pythonic way to adhere to the Open/Closed Principle (software entities should be open for extension, but closed for modification).

By wrapping a function with a decorator, you dynamically inject new behavior (like authentication checks, logging, caching, or timing) before, during, or after the target function executes. You accomplish this without ever touching the source code of the target function itself.

Because Python functions are first-class objects, a decorator is simply a higher-order function that takes a function as input and returns a new callable wrapper.

- Option A is incorrect because decorators can accept functions with any number of arguments (using `*args, **kwargs`).
- Option B is incorrect because the `@decorator` syntax is just "syntactic sugar." You can manually apply a decorator by executing `func = my_decorator(func)`.
- Option D is incorrect because decorators can absolutely be stacked or chained (e.g., applying `@login_required` and then `@log_activity`). When stacked, they evaluate from the bottom up.""",
        "big_o_explanation": "O(1) - Applying a decorator takes constant time during module initialization.",
        
        "mcq_questions": [
             {
                 "question": "Which of the given statements about Python decorators is true?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "Decorators can only be applied to functions that do not take any arguments.", "is_correct": False},
                     {"label": "B", "text": "Decorators can only be defined using the @decorator syntax in Python.", "is_correct": False},
                     {"label": "C", "text": "Decorators are primarily used to modify or enhance the behavior of a function without explicitly modifying its internal implementation.", "is_correct": True},
                     {"label": "D", "text": "Decorators cannot be stacked, i.e., you can not apply multiple decorators to a single function.", "is_correct": False},
                 ],
                 "explanation": r"""**Why C is correct:** A Python decorator is a higher-order callable that wraps a target function to add cross-cutting behavior (such as logging, caching, or auth checks) without altering the target's internal source code.
- **A — Wrong:** Decorators handle functions with arbitrary positional and keyword parameters by forwarding `*args, **kwargs` inside the wrapper.
- **B — Wrong:** `@decorator` is purely syntactic sugar for manual reassignment (`func = decorator(func)`), so decorators do not require `@` syntax.
- **D — Wrong:** Multiple decorators can be stacked on a single function and are applied from the innermost (bottom) decorator upward."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Decorator Fundamentals",
                "scenario": "Review how Python decorators wrap and extend functions.",
                "hint": "Think about why decorators are used. Are they strictly limited to certain functions, or are they a general-purpose design pattern?",
                "data": None,
                "hide_data": True,
                "evaluation_criteria": ["Understanding of the decorator design pattern", "Knowledge of decorator flexibility and syntactic sugar mechanics"],
                "solution_code": 'result = "Decorators are primarily used to modify or enhance the behavior of a function without explicitly modifying its internal implementation."',
                "expected_output": 'Decorators are primarily used to modify or enhance the behavior of a function without explicitly modifying its internal implementation.',
                "big_o_explanation": "O(1) - Applying a decorator takes constant time during module initialization.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown

- **Scenario:** Reviewing the core architectural purpose, syntax rules, and composition capabilities of Python decorators.
- **Question Focus:** Distinguish the true design intent of Python decorators from three common misconceptions about function arguments, `@` syntax requirements, and decorator stacking.

#### 2. Core Mechanism

- **First-Class & Higher-Order Functions:** Because Python functions are first-class objects, a decorator is simply a callable that accepts a function `func`, defines an inner `wrapper(*args, **kwargs)` closure around `func`, and returns `wrapper`.
- **Open/Closed Extension Without Mutation:** The wrapper intercepts incoming calls to execute cross-cutting logic (timing, retries, logging, access control, memoization) before and/or after delegating to `func(*args, **kwargs)`—leaving `func`'s internal implementation untouched.
- **Syntactic Sugar Equivalence:** Writing `@dec` above `def target(): ...` is compiled identically to defining `target` and immediately executing `target = dec(target)` at definition time.
- **Arbitrary Signatures & Stacking:** Using `*args, **kwargs` lets a single decorator wrap zero-arg, positional, or keyword-heavy functions. Stacking `@outer` above `@inner` evaluates bottom-up as `target = outer(inner(target))` at definition time, and executes top-down (`outer` → `inner` → `target`) when called.

#### 3. Option-by-Option Breakdown

- **A — Wrong:** Decorators are not limited to zero-argument functions; standard wrappers accept `(*args, **kwargs)` and forward them transparently to the wrapped callable.
- **B — Wrong:** `@decorator` is optional syntactic sugar—any decorator can be defined as a regular function (or callable class) and applied manually via `fn = my_decorator(fn)`.
- **C — Correct:** Accurately states the primary purpose of decorators: enhancing or modifying a function's observable behavior cleanly from the outside without modifying its internal implementation.
- **D — Wrong:** Python explicitly supports stacking multiple decorators on one function (for example, `@login_required` over `@cache`), chaining each wrapper around the previous callable.

#### Putting It Together

In production Python systems, decorators separate cross-cutting infrastructure concerns (telemetry, caching, authorization, validation) from core business logic. Remembering that `@dec` is simply `func = dec(func)` immediately clarifies why decorators support arbitrary signatures via `*args, **kwargs`, work with or without `@` syntax, and compose cleanly when stacked.""",
                "follow_up_probes": ["What happens if you stack two decorators? Which one executes first?", "How do you pass arguments to a decorator itself?"]
            }
        ]
    }
