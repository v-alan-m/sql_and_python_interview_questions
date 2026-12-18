import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['algorithms', 'sorting', 'python'],
        "title": "Stable Selection Sort (3/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement a 'Stable' Selection Sort. You are given a DataFrame listing dictionaries of `{'id': int, 'val': int}`. Sort the array so that numerical 'val's are in ascending order. However, if two 'val's are equal, their original relative 'id' order must be preserved. Return the list.",
        "data": pd.DataFrame({"records": [{"id": 1, "val": 4}, {"id": 2, "val": 4}, {"id": 3, "val": 2}]}),
        "allowed_modes": ["Python"],
        "hint_python": "Standard Selection Sort is unstable because swapping distant elements can skip over equal items. To make it stable, instead of swapping the minimum element, insert it at its correct position and shift the rest of the array elements down by one.",
        "solution_python": """def stable_selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[min_idx]['val'] > arr[j]['val']:
                min_idx = j
                
        # Move minimum element at current i.
        key = arr[min_idx]
        while min_idx > i:
            arr[min_idx] = arr[min_idx - 1]
            min_idx -= 1
        arr[i] = key
        
    return arr

records = df['records'].tolist()
sorted_records = stable_selection_sort(records)
result = sorted_records
""",
        "full_explanation": r"""
#### 1. Core Sorting Function: `stable_selection_sort`

**`def stable_selection_sort(arr):`**
- `def` — Python keyword declaring the stable sorting function.
- `stable_selection_sort` — descriptive snake_case identifier signaling that equal keys keep their original relative ordering.
- `(arr)` — accepts a mutable Python `list` of record dictionaries (`{'id': int, 'val': int}`) sorted in place; `:` opens the function body.

**`n = len(arr)`**
- `n =` — caches the number of records (`3` for the sample dataset) to reuse across loop ranges.
- `len(arr)` — built-in returning the total element count in `arr`.

**`for i in range(n):`**
- `for` / `in` — outer loop advancing the sorted prefix `arr[0:i]` one slot at a time.
- `i` — target slot that will receive the minimum-`'val'` record from the unsorted suffix `arr[i:n]`.
- `range(n)` — covers indices `0` through `n - 1`; `:` opens the outer loop block.

**`min_idx = i`**
- `min_idx = i` — initializes the minimum record pointer to the first index of the unsorted suffix.

**`for j in range(i + 1, n):`**
- `for` / `in` — inner scan comparing every subsequent record in the unsorted suffix against `arr[min_idx]`.
- `j` — candidate index ranging from `i + 1` up to `n - 1`; `:` opens the inner loop body.

**`if arr[min_idx]['val'] > arr[j]['val']:`**
- `if` — conditional guard deciding whether to update the minimum pointer.
- `arr[min_idx]['val']` and `arr[j]['val']` — nested indexing accessing the `'val'` sort key inside each record dictionary.
- `>` — strict greater-than comparison (crucial for stability!): if two records share the same `'val'`, `>` evaluates `False`, so the earlier record remains chosen first; `:` starts the update block.

**`min_idx = j`**
- `min_idx = j` — updates the index of the smallest-`'val'` record discovered so far.

#### 2. Stable Shift-and-Insert (Replacing Unstable Swap)

**`key = arr[min_idx]`**
- `key =` — saves a reference to the minimum record dictionary before shifting overwrites `arr[min_idx]`.
- `arr[min_idx]` — the winning minimum record to be moved to index `i`.

**`while min_idx > i:`**
- `while` — cascades every element strictly between `i` and `min_idx` one slot to the right instead of swapping `arr[i]` past equal records.
- `min_idx > i` — stops as soon as `min_idx` reaches target slot `i` (and skips immediately if the minimum was already at `i`); `:` opens the shift loop.

**`arr[min_idx] = arr[min_idx - 1]`**
- `arr[min_idx] =` — writes the preceding neighbor into the current gap, shifting the entire sub-range `arr[i : min_idx]` right by one position while keeping all relative orders intact.
- `arr[min_idx - 1]` — fetches the adjacent record immediately to the left.

**`min_idx -= 1`**
- `min_idx -= 1` — steps the write cursor one position left toward `i`.

**`arr[i] = key`**
- `arr[i] = key` — places the saved minimum record into the vacated target slot `i`.

**`return arr`**
- `return arr` — returns the stably sorted list of record dictionaries after all iterations complete.

#### 3. DataFrame Extraction & Result Assembly

**`records = df['records'].tolist()`**
- `df['records']` — selects the `'records'` Series containing the record dictionaries from `df`.
- `.tolist()` — extracts a mutable Python `list` of dicts.
- `records =` — binds the unsorted list of records.

**`sorted_records = stable_selection_sort(records)`**
- `stable_selection_sort(records)` — stably sorts `records` in place by `'val'` ascending and returns the list.
- `sorted_records =` — stores the sorted list reference.

**`result = sorted_records`**
- `result =` — assigns the final list of dicts to `result` for grading verification.

#### Putting It Together
Starting with `records = [{"id": 1, "val": 4}, {"id": 2, "val": 4}, {"id": 3, "val": 2}]`, pass `i = 0` scans `j = 1` (`4 > 4` is `False`, keeping `id: 1` ahead of `id: 2`) and `j = 2` (`4 > 2` is `True`, setting `min_idx = 2`). Instead of swapping `arr[0]` (`id: 1`) past `arr[1]` (`id: 2`), `key` saves `{"id": 3, "val": 2}`, the `while` loop shifts `id: 2` to index `2` and `id: 1` to index `1`, and `arr[0] = key` yields `[{"id": 3, "val": 2}, {"id": 1, "val": 4}, {"id": 2, "val": 4}]`. Passes `i = 1` and `i = 2` find no strictly smaller `'val'` (`4 > 4` is `False`), leaving `id: 1` strictly before `id: 2` in the final `result`.
""",
        "deep_dive": "Understanding 'stability' in sorting is critical. When you query a database using `ORDER BY name, age`, the query engine applies a stable sort on `name` first, and then on `age`, guaranteeing that the alphabetical order within the same ages remains intact.",
        "big_o_explanation": "### Time & Space Complexity\n\n- **Time Complexity:** **O(N²)** in all scenarios. Just like standard Selection Sort, finding the minimum takes $O(N)$ operations for each element. However, shifting the remaining array elements by one spot instead of directly swapping them *also* takes $O(N)$ time per cycle. Adding these together still results in a quadratic $O(N²)$ bound.\n- **Space Complexity:** **O(1)**. Despite the mechanical complexity of shifting elements rightwards, this is entirely conducted in-place without needing external container lists.\n\n### Optimization Context\n\nThe optimization here isn't regarding raw speed, but **data integrity**. By sacrificing the $O(1)$ fast-swap operation for a slower $O(N)$ cascade shift, we guarantee the structural coherence of duplicate records. This is foundational in SQL where chaining `ORDER BY Primary, Secondary` commands naturally expects a stable sort algorithm under the hood."
    }
