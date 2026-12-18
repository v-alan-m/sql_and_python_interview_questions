import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'data-structures', 'hash-maps'],
        "title": "Data Structures",
        "subtitle": "Data Structures",
        "description": "Compare membership lookups using a `set` versus a `list` in the snippet below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": "No specific code required.",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = "Sets use hash tables, providing average O(1) time for membership testing."',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question strikes at the core of understanding Python's underlying data structures and their algorithmic complexities. For a Lead Python Engineer, algorithmic efficiency is paramount when processing large datasets.

Here is the technical breakdown of why this is correct:

* **The Underlying Data Structure:** Python's `set` is implemented using a hash table (similar to the keys in a `dict`). When you check for membership using the `in` operator (`if item in my_set`), Python calculates the hash of the item and immediately jumps to the corresponding bucket in memory. 
* **Time Complexity:** Because of this hashing mechanism, the average time complexity for a lookup in a set is $O(1)$ (constant time). Regardless of whether the set has 10 elements or 10 million elements, the lookup time remains roughly the same.
* **Contrast with Lists:** A `list` is a dynamic array. To determine if an item exists in an unsorted list, Python must perform a linear scan, checking each element one by one. The average and worst-case time complexity for this is $O(n)$, where $n$ is the number of elements. 

While sets consume slightly more memory due to hash table overhead (sparse arrays to minimize collisions), the exponential speedup in lookups makes them indispensable for deduplication and membership checking.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "What is the primary performance benefit of using a set instead of a list to check for the existence of an item?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """Sets consume significantly less memory for the same number of elements.""", "is_correct": False},
                     {"label": "B", "text": """Sets use hash tables, providing average O(1) time for membership testing.""", "is_correct": True},
                     {"label": "C", "text": """Sets maintain their elements in a sorted order, which allows for faster binary searching.""", "is_correct": False},
                     {"label": "D", "text": """Lists require a linear scan, which has a best-case time complexity of O(n).""", "is_correct": False},
                 ],
                 "explanation": r"""**Why B is correct:** Python's `set` is backed by a hash table, so `item in my_set` hashes the target once and probes its bucket directly for average `O(1)` membership lookup rather than scanning every element.
- **A — Wrong:** Sets actually consume *more* memory per element than lists because CPython over-allocates sparse hash table arrays to keep the load factor low and minimize collisions.
- **C — Wrong:** Sets are unordered hash tables, not sorted trees or sorted arrays, so Python does not maintain element order or run binary search on them.
- **D — Wrong:** A linear scan over a `list` has an *average* and *worst-case* time complexity of `O(n)`, while its *best-case* complexity is `O(1)` when the target sits at index `0`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Compare membership lookups using a `set` versus a `list` in the snippet below:",
                "hint": "Think about how Python sets are implemented under the hood. Do they rely on contiguous memory arrays, or something else?",
                "data": "No specific code required.",
                "evaluation_criteria": ["Knowledge of internal memory structures (Hash Tables vs Arrays)", "Time complexity analysis capabilities", "Trade-off evaluation (Time vs Memory)"],
                "solution_code": 'result = "Sets use hash tables, providing average O(1) time for membership testing."',
                "expected_output": "Sets use hash tables, providing average O(1) time for membership testing.",
                "big_o_explanation": "O(1) Time on average for lookups. O(N) Space due to the underlying hash table allocation.",
                "full_explanation": r"""#### 1. Stage Spec & Workload Breakdown

This conceptual stage compares membership testing (`item in collection`) across two built-in Python container types: `set` and `list`.

- **Operation under evaluation:** Existence lookup (`in` operator) checking whether a target value is present in a collection of `n` elements.
- **Scale sensitivity:** At `n = 10`, both structures feel instantaneous; at `n = 10,000,000` (or inside a loop executing `k` lookups), asymptotic complexity dominates runtime.
- **Key engineering trade-offs:** Lookup speed (`O(1)` average vs. `O(n)`), memory overhead (sparse hash table vs. dense pointer array), element ordering (unordered vs. insertion-ordered), and element constraints (hashable-only vs. any Python object).

#### 2. Core Mechanism

CPython implements `set` and `list` with fundamentally different memory layouts, which directly dictates how `in` executes:

- **`set` (Open-Addressing Hash Table):**
  - Stores entries in an over-allocated hash table array of `(hash, key_pointer)` slots.
  - When evaluating `item in my_set`, CPython computes `hash(item)` once, masks the hash to a table index, and checks the target bucket directly (probing nearby slots only on hash collision and confirming identity/equality with `==`).
  - Because bucket access does not scale with collection size `n`, membership testing runs in **average `O(1)` time**. (Worst case degrades to `O(n)` only under extreme hash collisions.)
  - To keep collisions rare, CPython resizes the table once the load factor approaches roughly two-thirds, leaving empty slots that increase memory footprint relative to a `list`.
  - Every element must be hashable (immutable hash value over its lifetime), which excludes unhashable containers such as `dict` and `list`.
- **`list` (Contiguous Dynamic Array):**
  - Stores a compact array of `PyObject*` pointers in index order (`0` through `n - 1`).
  - Because elements are not indexed by value, `item in my_list` performs a sequential linear scan from index `0`, comparing each element until a match is found or the list ends.
  - **Best case:** `O(1)` when `item` is located at index `0`.
  - **Average & worst case:** `O(n)` when `item` is near the middle, at the end, or absent from the list.

#### 3. Option-by-Option Breakdown

- **A — Incorrect:** Sets consume *more* memory than lists for the same number of elements because open-addressing hash tables intentionally keep empty buffer slots and store cached hash values alongside object pointers.
- **B — Correct:** Hash-table indexing computes the target slot directly from `hash(item)`, delivering average `O(1)` constant-time membership checks regardless of collection size.
- **C — Incorrect:** Python sets do not keep elements in sorted order and never run `O(log n)` binary search; iteration order is determined by hash table slot layout.
- **D — Incorrect:** Although lists do require a linear scan, their *best-case* complexity is `O(1)` (match at index `0`), not `O(n)`; `O(n)` describes the average and worst cases.

#### Putting It Together

When a pipeline performs repeated existence checks, deduplication, or allowlist/blocklist filtering over `m` reference items against `k` incoming records, scanning a `list` costs `O(k * m)` time. Converting that reference collection into a `set` once in `O(m)` time trades modest extra RAM for `O(1)` average lookups, collapsing total work to `O(m + k)`.""",
                "follow_up_probes": ["What happens to the O(1) time complexity if there are massive hash collisions?", "Why can't you put a dictionary inside a set?"]
            }
        ]
    }
