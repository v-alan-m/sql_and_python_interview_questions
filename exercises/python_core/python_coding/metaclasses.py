import pandas as pd

def get_exercise():
    return {
        "levels": ['senior'],
        "tags": ['python-core', 'python', 'mcq', 'oop', 'metaclasses'],
        "title": "Metaclasses and the Singleton Pattern",
        "subtitle": "metaclasses",
        "description": "Consider the following Singleton implementation utilizing a metaclass:",
        "difficulty_level": "hard",
        "source_inspiration": "Anki Deck",
        "data": """class SingletonMeta(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Database(metaclass=SingletonMeta):
    pass

db1 = Database()
db2 = Database()""",
        "hide_data": False,
        "allowed_modes": ["Python"],
        "hint_python": "When you call `Database()`, which method of the metaclass gets invoked? Does `__new__` execute first, or does the metaclass intercept it?",
        "solution_python": 'result = "The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**

To understand metaclasses, you must remember that **classes are just objects too**. In Python, the default metaclass for all classes is `type`. When you define `class Database:`, Python uses `type` to create the `Database` class object.

By specifying `metaclass=SingletonMeta`, we tell Python to use our custom metaclass instead of `type`. 

When you instantiate an object by running `Database()`, you are actually executing the `__call__` method of its metaclass (`SingletonMeta`). 
This is the critical interception point. Inside `SingletonMeta.__call__`:
1. We check if `cls` (the `Database` class) is already a key in the `_instances` dictionary.
2. If it is NOT, we call `super().__call__(*args, **kwargs)`. This delegates back to `type.__call__`, which formally triggers `Database.__new__` (to allocate memory) and `Database.__init__` (to initialize the instance). We save this new instance.
3. If it IS in the dictionary, we skip creation entirely and return the cached instance.

Therefore, `db1` and `db2` both point to the exact same memory address.

- Option A is incorrect because `__init__` does not clear memory; it initializes variables after memory is allocated.
- Option C is incorrect as Python has no built-in automatic class caching mechanism for this.
- Option D is incorrect because the interception happens *before* `Database.__new__` is even invoked. It happens at the metaclass level via `__call__`.""",
        "big_o_explanation": "O(1) - Checking the `_instances` dictionary operates in constant time.",
        
        "mcq_questions": [
             {
                 "question": "What is the underlying mechanism that ensures `db1 is db2` evaluates to True?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": "The metaclass overrides __init__ to clear previously allocated memory blocks.", "is_correct": False},
                     {"label": "B", "text": "The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist.", "is_correct": True},
                     {"label": "C", "text": "Python's memory manager automatically caches classes without defined variables.", "is_correct": False},
                     {"label": "D", "text": "The __new__ method of the Database class intercepts the creation.", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Calling `Database()` invokes `SingletonMeta.__call__` on the class object, which checks `cls._instances` and only delegates to `super().__call__` (`type.__call__`) on the first call, returning the cached instance thereafter so `db1 is db2`.
- **A — Wrong:** `SingletonMeta` does not override `__init__`, and `__init__` only initializes an already-allocated object rather than clearing memory blocks.
- **C — Wrong:** Python's memory manager does not automatically cache or deduplicate instances of empty classes—each `ClassName()` call normally allocates a distinct object.
- **D — Wrong:** `Database` defines only `pass` with no custom `__new__`, and `SingletonMeta.__call__` intercepts instantiation *before* `type.__call__` ever invokes `Database.__new__`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Metaclasses and the Singleton Pattern",
                "scenario": "Consider the following Singleton implementation utilizing a metaclass:",
                "hint": "When you call `Database()`, which method of the metaclass gets invoked? Does `__new__` execute first, or does the metaclass intercept it?",
                "data": """class SingletonMeta(type):
    _instances = {}
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Database(metaclass=SingletonMeta):
    pass

db1 = Database()
db2 = Database()""",
                "hide_data": False,
                "evaluation_criteria": ["Understanding of Python's object model and metaclasses", "Differentiating between class instantiation methods like __call__, __new__, and __init__"],
                "solution_code": 'result = "The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist."',
                "full_explanation": r"""#### 1. Metaclass Definition & Instance Registry

**`class SingletonMeta(type):`**
- `class` — declares a new class whose instances will themselves be classes (a metaclass).
- `SingletonMeta` — metaclass identifier describing the Singleton instantiation policy.
- `(type)` — inherits from Python's built-in root metaclass `type`, which supplies default class creation and instantiation (`type.__call__`); `:` opens the class body.

**`_instances = {}`**
- `_instances` — leading-underscore convention signals an internal registry attribute stored on `SingletonMeta` and shared across all classes created with this metaclass.
- `= {}` — initializes an empty `dict` mapping each managed class object (`cls`, e.g., `Database`) to its single live instance.

#### 2. Intercepting Class Calls (`__call__`)

**`def __call__(cls, *args, **kwargs):`**
- `def __call__` — overrides `type.__call__`. Because `Database` is an instance of `SingletonMeta`, invoking `Database(...)` dispatches directly to `SingletonMeta.__call__(Database, ...)`.
- `cls` — receives the target class object being instantiated (`Database`), playing the role `self` plays in ordinary methods.
- `*args, **kwargs` — forwards arbitrary positional and keyword constructor arguments transparently to `super().__call__` so any subclass constructor signature works; `:` opens the method body.

**`if cls not in cls._instances:`**
- `if` — lazy-initialization guard ensuring allocation occurs at most once per class.
- `cls not in cls._instances` — performs an `O(1)` hash lookup using the class object `cls` itself as the key (class objects are hashable by identity). Accessing `cls._instances` resolves to `SingletonMeta._instances` via attribute lookup on the metaclass.

**`cls._instances[cls] = super().__call__(*args, **kwargs)`**
- `super().__call__(*args, **kwargs)` — delegates upward to `type.__call__(cls, *args, **kwargs)`, which executes the standard two-step Python object lifecycle: `cls.__new__(cls, *args, **kwargs)` (allocating memory) followed by `instance.__init__(*args, **kwargs)` (initializing state).
- `cls._instances[cls] =` — caches the newly constructed instance under key `cls` so all subsequent calls bypass `super().__call__` completely (avoiding even re-running `__init__`).

**`return cls._instances[cls]`**
- `return cls._instances[cls]` — unconditionally returns the cached singleton instance for `cls`, whether freshly created on the first call or retrieved directly on subsequent calls.

#### 3. Applying the Metaclass & Instantiating

**`class Database(metaclass=SingletonMeta):`**
- `class Database` — creates the `Database` class object.
- `(metaclass=SingletonMeta)` — keyword argument instructing Python to construct `Database` via `SingletonMeta` instead of default `type`, making `type(Database) is SingletonMeta`; `:` opens the class body.

**`pass`**
- `pass` — syntactic no-op placeholder satisfying Python's requirement for a non-empty class suite; `Database` defines no custom `__new__` or `__init__`.

**`db1 = Database()`**
- `Database()` — triggers `SingletonMeta.__call__(Database)`. Since `Database` is not yet in `_instances`, `super().__call__()` allocates and initializes one `Database` object, caches it at `_instances[Database]`, and returns it.
- `db1 =` — binds `db1` to that newly allocated `Database` instance.

**`db2 = Database()`**
- `Database()` — triggers `SingletonMeta.__call__(Database)` a second time. Now `Database in cls._instances` is `True`, so the `if` branch is skipped and the exact same cached object is returned without calling `__new__` or `__init__`.
- `db2 =` — binds `db2` to the identical memory address as `db1`, making `db1 is db2` evaluate to `True`.

#### Option-by-Option Breakdown
- **Option A — Incorrect:** `SingletonMeta` never overrides `__init__`, and `__init__` cannot prevent allocation or clear previously allocated memory blocks.
- **Option B — Correct:** Overriding `__call__` on the metaclass intercepts `Database()` *before* object creation, ensuring `super().__call__` allocates and initializes an instance only when `cls` is absent from `_instances`.
- **Option C — Incorrect:** Python does not automatically cache or coalesce instances of classes lacking attributes; ordinary empty classes allocate a fresh heap object on every call.
- **Option D — Incorrect:** `Database` has no `__new__` override, and on the second call `Database.__new__` is never even reached because `SingletonMeta.__call__` short-circuits first.

#### Putting It Together
When `class Database(metaclass=SingletonMeta)` executes at definition time, `Database` becomes an instance of `SingletonMeta` with `_instances = {}`. On `db1 = Database()`, `SingletonMeta.__call__` sees `Database` is missing from `_instances`, invokes `type.__call__` to allocate one `Database` object (say at address `0x100`), stores `{Database: <Database @ 0x100>}`, and binds `db1` to `0x100`. On `db2 = Database()`, `SingletonMeta.__call__` hits the cache immediately and returns `<Database @ 0x100>` without allocating a second object, so `db1 is db2` is `True`.""",
                "expected_output": 'The metaclass overrides __call__, intercepting the instantiation process of the Database class so it only allocates memory and initializes an instance if one does not already exist.',
                "big_o_explanation": "O(1) - Checking the `_instances` dictionary operates in constant time.",
                "follow_up_probes": ["How does this approach compare to overriding `__new__` on the class itself?", "Is this metaclass thread-safe? How would you make it thread-safe?"]
            }
        ]
    }
