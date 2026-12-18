import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['algorithms', 'sorting', 'python'],
        "title": "Selection Sort (1/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Selection Sort algorithm. You are given a DataFrame with a single column 'numbers'. Sort the numbers in ascending order and specify the return value as a list.",
        "data": pd.DataFrame({"numbers": [29, 10, 14, 37, 14, 2, 7, 22]}),
        "allowed_modes": ["Python"],
        "hint_python": "Find the minimum element in the unsorted portion of the array and swap it with the first element of the unsorted portion.",
        "solution_python": """def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i+1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

num_list = df['numbers'].tolist()
sorted_list = selection_sort(num_list)
result = sorted_list
""",
        "full_explanation": r"""
#### 1. Core Sorting Function: `selection_sort`

**`def selection_sort(arr):`**
- `def` — Python keyword declaring the sorting function.
- `selection_sort` — descriptive snake_case identifier matching the minimum-selection strategy.
- `(arr)` — parameter accepting a mutable Python `list` sorted in place; `:` opens the function body.

**`n = len(arr)`**
- `n =` — stores the list length once so both loops reuse the integer bound cleanly.
- `len(arr)` — built-in computing the total count of elements (`8` for the sample input).

**`for i in range(n):`**
- `for` / `in` — outer loop partitioning `arr` into a finalized sorted prefix `arr[0:i]` and an unsorted suffix `arr[i:n]`.
- `i` — target index that will receive the smallest remaining element on this iteration.
- `range(n)` — iterates `i` from `0` to `n - 1`; `:` begins the outer loop body.

**`min_idx = i`**
- `min_idx = i` — assumes the first element of the unsorted suffix (`arr[i]`) is the minimum until a smaller value is discovered; tracks an **index** rather than just a value so we know which slot to swap afterward.

**`for j in range(i+1, n):`**
- `for` / `in` — inner linear scan inspecting every remaining element to the right of `i`.
- `j` — candidate index compared against the current minimum at `min_idx`.
- `range(i+1, n)` — starts at `i + 1` to avoid redundantly comparing `arr[i]` with itself and runs through `n - 1`; `:` opens the inner loop body.

**`if arr[j] < arr[min_idx]:`**
- `if` — conditional test checking whether candidate `arr[j]` beats the smallest value seen so far.
- `arr[j] < arr[min_idx]` — strict less-than comparison ensuring we only update `min_idx` when a genuinely smaller element is found; `:` starts the update block.

**`min_idx = j`**
- `min_idx = j` — records the index of the newly discovered minimum without moving any list elements yet (keeping swaps to at most one per outer iteration).

**`arr[i], arr[min_idx] = arr[min_idx], arr[i]`**
- `arr[min_idx], arr[i]` — evaluates the two values as an implicit tuple before writing to either index.
- `arr[i], arr[min_idx] =` — single in-place tuple-unpacking swap placing the true minimum of `arr[i:n]` directly into position `i` (and harmlessly self-swapping when `min_idx == i`).

**`return arr`**
- `return arr` — returns the in-place sorted `list` once all `n` positions have been filled.

#### 2. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — retrieves the `'numbers'` Series from DataFrame `df`.
- `.tolist()` — converts the Series into a Python `list` (`[29, 10, 14, 37, 14, 2, 7, 22]`).
- `num_list =` — binds the unsorted list.

**`sorted_list = selection_sort(num_list)`**
- `selection_sort(num_list)` — runs the in-place selection sort and returns the sorted list.
- `sorted_list =` — captures the returned list.

**`result = sorted_list`**
- `result =` — assigns the sorted list to `result`, the variable checked by the grading harness.

#### Putting It Together
Given `num_list = [29, 10, 14, 37, 14, 2, 7, 22]`, each outer pass selects the minimum from `arr[i:]` and performs one swap: `i = 0` swaps `29` with `2` (`[2, 10, 14, 37, 14, 29, 7, 22]`); `i = 1` swaps `10` with `7` (`[2, 7, 14, 37, 14, 29, 10, 22]`); `i = 2` swaps `14` with `10` (`[2, 7, 10, 37, 14, 29, 14, 22]`); `i = 3` swaps `37` with the `14` at index `4` (`[2, 7, 10, 14, 37, 29, 14, 22]`); `i = 4` swaps `37` with the `14` at index `6` (`[2, 7, 10, 14, 14, 29, 37, 22]`); `i = 5` swaps `29` with `22` (`[2, 7, 10, 14, 14, 22, 37, 29]`); `i = 6` swaps `37` with `29` (`[2, 7, 10, 14, 14, 22, 29, 37]`); and `i = 7` leaves `37` in place, returning `[2, 7, 10, 14, 14, 22, 29, 37]` as `result`.
""",
        "deep_dive": "Selection sort has an O(n^2) time complexity in all cases. It performs well on small lists and makes exactly O(n) swaps.",
        "big_o_explanation": "### Time & Space Complexity\n\n- **Time Complexity:** **O(N²)** in all cases (best, average, worst). This is because regardless of whether the array is initially sorted or scrambled, we must scan the entire remaining unsorted portion to find the true minimum element.\n- **Space Complexity:** **O(1)**. The algorithm performs all operations directly on the input array (in-place) and only stores a tiny amount of state (the `min_idx` pointer).\n\n### Optimization Context\n\nWhile Selection Sort is inherently slow for large datasets due to its quadratic time profile, it has one major redeeming quality: it performs a maximum of **O(N)** swaps. If writing to memory is an extremely slow or costly operation in your system architecture, Selection Sort mitigates the overhead better than Bubble Sort."
    }
