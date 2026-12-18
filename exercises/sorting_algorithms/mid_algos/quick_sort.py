import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['algorithms', 'sorting', 'python', 'divide-and-conquer'],
        "title": "Quick Sort (3/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Quick Sort algorithm. You are given a DataFrame with a single column 'numbers'. Sort the numbers in ascending order and return the result as a list.",
        "data": pd.DataFrame({"numbers": [10, 7, 8, 9, 1, 5]}),
        "allowed_modes": ["Python"],
        "hint_python": "Pick a pivot element and partition the array around the pivot, placing smaller elements before it and larger after it.",
        "solution_python": """def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)

num_list = df['numbers'].tolist()
sorted_list = quick_sort(num_list)
result = sorted_list
""",
        "full_explanation": r"""
#### 1. Recursive Three-Way Partitioning: `quick_sort`

**`def quick_sort(arr):`**
- `def` — Python keyword declaring the functional-style recursive Quick Sort.
- `quick_sort` — descriptive snake_case identifier.
- `(arr)` — accepts a Python `list` of comparable numbers without mutating it in place (returns a brand-new sorted list); `:` opens the function body.

**`if len(arr) <= 1:`**
- `if` — base-case guard terminating recursion.
- `len(arr) <= 1` — catches both empty partitions (`[]`, length `0`) and single-element lists (`[10]`, length `1`), which are trivially sorted; `:` opens the base-case return.

**`return arr`**
- `return arr` — returns the 0- or 1-element list immediately so recursive calls bottom out cleanly.

**`pivot = arr[len(arr) // 2]`**
- `pivot =` — binds the chosen partitioning value used to split `arr`.
- `len(arr) // 2` — integer floor division picking the middle index rather than index `0` or `-1`, which avoids O(N^2) worst-case splits on already-sorted or reverse-sorted inputs.
- `arr[...]` — reads the pivot element at that middle index.

**`left = [x for x in arr if x < pivot]`**
- `left =` — builds a new list containing every element strictly smaller than `pivot`.
- `[x for x in arr if x < pivot]` — list comprehension scanning `arr` and filtering by `x < pivot`; because `pivot` itself fails `<`, `left` is strictly smaller than `arr`, guaranteeing recursive progress.

**`middle = [x for x in arr if x == pivot]`**
- `middle =` — collects all elements equal to `pivot` (including duplicates, if any) in one already-sorted bucket.
- `[x for x in arr if x == pivot]` — three-way partitioning (`<`, `==`, `>`) prevents duplicate keys from causing unbalanced recursion or infinite loops.

**`right = [x for x in arr if x > pivot]`**
- `right =` — builds a new list containing every element strictly greater than `pivot`.
- `[x for x in arr if x > pivot]` — list comprehension filtering elements strictly larger than `pivot`, also guaranteed strictly shorter than `arr`.

**`return quick_sort(left) + middle + quick_sort(right)`**
- `quick_sort(left)` — recursively sorts all elements smaller than `pivot`.
- `quick_sort(right)` — recursively sorts all elements larger than `pivot`.
- `+ middle +` — list concatenation stitching the sorted smaller elements, the equal-to-pivot bucket (no further sorting needed), and the sorted larger elements into one ascending list; `return` hands back the new combined list.

#### 2. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — accesses the `'numbers'` Series column from DataFrame `df`.
- `.tolist()` — converts the Series into a Python `list` (`[10, 7, 8, 9, 1, 5]`).
- `num_list =` — binds the unsorted list.

**`sorted_list = quick_sort(num_list)`**
- `quick_sort(num_list)` — runs the recursive three-way Quick Sort and returns a newly constructed sorted list.
- `sorted_list =` — stores the sorted list.

**`result = sorted_list`**
- `result =` — assigns the sorted list to `result` for verification by the grading harness.

#### Putting It Together
Starting with `num_list = [10, 7, 8, 9, 1, 5]` (`len = 6`), the root call selects `pivot = arr[6 // 2] = arr[3] = 9`, partitioning into `left = [7, 8, 1, 5]`, `middle = [9]`, and `right = [10]`. `quick_sort([10])` hits the base case `len <= 1` and returns `[10]`. On `left = [7, 8, 1, 5]`, `pivot = arr[2] = 1` splits into `[]`, `[1]`, and `[7, 8, 5]`; `[7, 8, 5]` picks `pivot = 8` -> `[7, 5]`, `[8]`, `[]`; `[7, 5]` picks `pivot = 5` -> `[]`, `[5]`, `[7]` -> `[5, 7]`. Unwinding concatenates `[5, 7] + [8] + []` -> `[5, 7, 8]`, then `[] + [1] + [5, 7, 8]` -> `[1, 5, 7, 8]`, and finally `[1, 5, 7, 8] + [9] + [10]` -> `[1, 5, 7, 8, 9, 10]` as `result`.
""",
        "deep_dive": "Quick sort has an average time complexity of O(n log n) and is very fast in practice due to contiguous memory access. Its worst-case is O(n^2), usually avoided with good pivot selection.",
        "big_o_explanation": "**Time Complexity:** `O(N log N)` average, `O(N^2)` worst case.\n**Space Complexity:** `O(N)` auxiliary space for this specific implementation.\n\n**Explanation:** Quick Sort efficiently divides elements into smaller and larger subarrays in `O(N)` time around a pivot. The average depth of the recursive tree is `O(log N)`, yielding an overall `O(N log N)` average time complexity, which optimizes the `O(N^2)` bound of naive sorts. However, this specific Python implementation creates new lists for `left`, `middle`, and `right` partitions at each step, resulting in `O(N)` space. An in-place implementation would optimize space to `O(log N)`."
    }
