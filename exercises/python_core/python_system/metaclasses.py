import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'oop', 'metaclasses'],
        "title": "Metaclasses",
        "subtitle": "Metaclasses",
        "description": "Consider the following code utilizing a metaclass:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
class SingletonMeta(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Database(metaclass=SingletonMeta):
    pass

db1 = Database()
db2 = Database()""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = "The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question evaluates your understanding of Python's class creation mechanics and the Singleton design pattern. As a lead engineer, you must understand how instantiation works at the interpreter level to design robust system architectures.

Here is the step-by-step architectural breakdown:
1. **The Role of __call__:** In Python, putting parentheses after an object (like `Database()`) invokes its `__call__` method. Since `Database` is an instance of `SingletonMeta`, `Database()` triggers `SingletonMeta.__call__`.
2. **Interception:** Before Python's default memory allocator (`__new__`) or initializer (`__init__`) runs for the `Database` class, the metaclass steps in.
3. **The State Dictionary:** The metaclass checks its own `_instances` dictionary. If `Database` is not in there, it calls `super().__call__` to actually allocate memory and initialize the object, storing the result in the dictionary.
4. **Returning the Singleton:** When `db2 = Database()` is executed, the metaclass sees that the instance already exists in the dictionary and simply returns the cached reference. Thus, `db1 is db2` evaluates to True.

Understanding metaclasses allows leads to write highly abstracted framework-level code (like Django models or ORMs) that handle boilerplate logic automatically.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "What is the underlying mechanism that ensures `db1 is db2` evaluates to True?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """The metaclass overrides __init__ to clear previously allocated memory blocks.""", "is_correct": False},
                     {"label": "B", "text": """The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist.""", "is_correct": True},
                     {"label": "C", "text": """Python's memory manager automatically caches classes without defined variables.""", "is_correct": False},
                     {"label": "D", "text": """The __new__ method of the Database class intercepts the creation.""", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Calling `Database()` invokes `SingletonMeta.__call__`, which checks `cls._instances` before delegating to `super().__call__(*args, **kwargs)` so `Database` allocates and initializes only one shared instance.
- **A — Wrong:** A metaclass `__init__` runs once when the class object itself is created, not during instance creation, and it does not clear memory blocks.
- **C — Wrong:** Python's memory manager does not automatically turn attribute-free classes into singletons; each `Class()` call normally allocates a distinct instance.
- **D — Wrong:** `Database` does not define a custom `__new__` method, so interception happens earlier in `SingletonMeta.__call__` before `type.__call__` can invoke `__new__`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Consider the following code utilizing a metaclass:",
                "hint": "Examine the __call__ method in the metaclass. When does a metaclass's __call__ fire relative to a standard class's __init__?",
                "data": """\
class SingletonMeta(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Database(metaclass=SingletonMeta):
    pass

db1 = Database()
db2 = Database()""",
                "evaluation_criteria": ["Advanced OOP comprehension", "Understanding of the class instantiation lifecycle", "Familiarity with the Singleton pattern"],
                "solution_code": 'result = "The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist."',
                "expected_output": "The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist.",
                "big_o_explanation": "O(1) Time and Space for subsequent instantiations, due to dictionary lookups.",
                "full_explanation": r"""#### 1. Metaclass Definition & Instance Registry

**`class SingletonMeta(type):`**
- `class` — declares a new class object at runtime.
- `SingletonMeta` — identifier for the custom metaclass that will control how classes using it behave when called.
- `(type)` — inherits from Python's built-in base metaclass `type`, which owns the default class creation and instantiation pipeline (`type.__call__`).
- `:` — opens the indented metaclass body.

**`_instances = {}`**
- `_instances` — class-level attribute on `SingletonMeta` (leading underscore signals internal state) shared across all classes instantiated through this metaclass.
- `=` — binds the attribute name to the newly created empty mapping.
- `{}` — empty dictionary literal mapping each managed class object (`cls`, used as a hashable key) to its single cached instance.

#### 2. Instantiation Interception: `__call__`

**`def __call__(cls, *args, **kwargs):`**
- `def` — declares a method on `SingletonMeta`.
- `__call__` — dunder method invoked automatically whenever an instance of `SingletonMeta` (namely a class such as `Database`) is called with parentheses (`Database()`).
- `cls` — receives the class object being instantiated (`Database`), playing the role `self` plays on ordinary instances because classes are instances of their metaclass.
- `*args, **kwargs` — forwards arbitrary positional and keyword arguments unchanged to the class's underlying `__new__` and `__init__` via `super().__call__`.
- `:` — opens the method body.

**`if cls not in cls._instances:`**
- `if` — guard branch ensuring instantiation runs at most once per class.
- `cls not in cls._instances` — `O(1)` hash-table membership check verifying whether `Database` already has a cached instance stored in `_instances`; keying by `cls` lets multiple distinct classes share `SingletonMeta` without colliding.
- `:` — opens the cache-miss branch.

**`cls._instances[cls] = super().__call__(*args, **kwargs)`**
- `cls._instances[cls]` — dictionary slot keyed by the class object `Database` that stores the newly created singleton instance.
- `=` — caches the returned instance so future calls hit the fast path.
- `super().__call__(*args, **kwargs)` — delegates upward to `type.__call__(cls, *args, **kwargs)`, which executes the standard Python instantiation sequence: `cls.__new__(cls, *args, **kwargs)` followed by `instance.__init__(*args, **kwargs)`.

**`return cls._instances[cls]`**
- `return` — hands the resolved instance back to the caller of `Database()`.
- `cls._instances[cls]` — retrieves the cached reference on both the first call (just populated) and every subsequent call, guaranteeing reference identity (`db1 is db2`).

#### 3. Managed Class Declaration & Instantiation

**`class Database(metaclass=SingletonMeta):`**
- `class Database` — creates the `Database` class object.
- `(metaclass=SingletonMeta)` — keyword argument directing Python to construct `Database` using `SingletonMeta` instead of the default `type`, making `type(Database) is SingletonMeta`.
- `:` — opens the class body.

**`pass`**
- `pass` — no-op placeholder satisfying Python's syntax requirement for a non-empty indented suite; `Database` defines no custom `__new__` or `__init__`.

**`db1 = Database()`**
- `Database()` — triggers `SingletonMeta.__call__(Database)` rather than jumping directly to `Database.__new__`.
- `db1 =` — binds `db1` to the newly allocated `Database` object created on the first (cache-miss) call and stored under `_instances[Database]`.

**`db2 = Database()`**
- `Database()` — triggers `SingletonMeta.__call__(Database)` a second time; `Database in cls._instances` is now `True`, so `super().__call__` is skipped completely.
- `db2 =` — binds `db2` to the exact same cached object reference returned from `cls._instances[Database]`.

#### Option-by-Option Breakdown
- **A — Wrong:** Overriding `__init__` on a metaclass customizes class object initialization when `class Database` is defined, not object instantiation when `Database()` is called, and it never clears memory blocks.
- **B — Correct:** Because `Database` is an instance of `SingletonMeta`, calling `Database()` executes `SingletonMeta.__call__`, which checks `_instances` and only delegates to `super().__call__` when no instance exists yet.
- **C — Wrong:** Python's memory manager does not auto-cache instances of empty classes; without the metaclass, `db1` and `db2` would be two separate objects with different `id()` values.
- **D — Wrong:** `Database` contains only `pass` and defines no `__new__` override; interception occurs inside `SingletonMeta.__call__` before `type.__call__` ever invokes `__new__`.

#### Putting It Together
When Python executes `class Database(metaclass=SingletonMeta):`, it creates `Database` as an instance of `SingletonMeta` with `SingletonMeta._instances` initially empty (`{}`). On `db1 = Database()`, Python invokes `SingletonMeta.__call__(Database)`; `Database` is absent from `_instances`, so `super().__call__()` allocates and initializes one `Database` object, caches it at `_instances[Database]`, and binds `db1` to it. On `db2 = Database()`, `SingletonMeta.__call__(Database)` finds `Database` already in `_instances`, bypasses `super().__call__()` entirely, and returns the identical cached object—making `db1 is db2` evaluate to `True`.""",
                "follow_up_probes": ["Is this Singleton implementation thread-safe? How would you make it so?", "Why use a metaclass here instead of a simple class decorator?"]
            }
        ]
    }
