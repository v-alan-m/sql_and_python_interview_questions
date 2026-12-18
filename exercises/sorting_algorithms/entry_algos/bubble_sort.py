import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['algorithms', 'sorting', 'python'],
        "title": "Bubble Sort (1/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Bubble Sort algorithm. You are given a DataFrame with a single column 'numbers' containing unsorted integers. Sort the list in ascending order and return a new list.",
        "data": pd.DataFrame({"numbers": [64, 34, 25, 12, 22, 11, 90]}),
        "allowed_modes": ["Python"],
        "hint_python": "Iterate through the list, comparing adjacent elements and swapping them if they are in the wrong order. Repeat until the list is sorted.",
        "solution_python": """def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr

# Extract list from dataframe
num_list = df['numbers'].tolist()
sorted_list = bubble_sort(num_list)
result = sorted_list
""",
        "full_explanation": r"""
#### 1. Core Sorting Function: `bubble_sort`

**`def bubble_sort(arr):`**
- `def` — Python keyword declaring a reusable sorting function.
- `bubble_sort` — descriptive snake_case identifier naming the algorithm.
- `(arr)` — single parameter accepting a mutable Python `list` of comparable numbers to sort in place; `:` opens the indented function body.

**`n = len(arr)`**
- `n =` — caches the list length in a local variable so `len(arr)` is not recomputed on every loop check.
- `len(arr)` — built-in returning the total element count (`7` for the sample input), which sets the upper bounds for both loops.

**`for i in range(n):`**
- `for` / `in` — outer loop controlling how many full passes we make across the list.
- `i` — zero-based pass counter (`0` through `n - 1`) that also tracks how many largest elements are already locked into their final positions at the right end of `arr`.
- `range(n)` — integer sequence `0, 1, ..., n - 1` guaranteeing enough passes for even the smallest element at the far right to bubble to index `0`; `:` starts the outer loop body.

**`for j in range(0, n-i-1):`**
- `for` / `in` — inner loop walking adjacent index pairs `(j, j + 1)` from left to right.
- `j` — index of the left element in the current adjacent pair.
- `range(0, n-i-1)` — stops at `n - i - 2` inclusive for two critical reasons: subtracting `1` prevents `arr[j+1]` from raising `IndexError` past the end of the list, and subtracting `i` skips the last `i` elements that are already sorted; `:` opens the inner loop body.

**`if arr[j] > arr[j+1]:`**
- `if` — conditional guard checking whether the adjacent pair is inverted.
- `arr[j]` and `arr[j+1]` — subscript indexing fetching the current element and its immediate right neighbor.
- `>` — strict greater-than comparison enforcing ascending order while leaving equal elements untouched (preserving sort stability); `:` opens the swap block.

**`arr[j], arr[j+1] = arr[j+1], arr[j]`**
- `arr[j+1], arr[j]` — evaluates the right-hand side first as an implicit 2-tuple containing the two values before either slot is overwritten.
- `arr[j], arr[j+1] =` — tuple unpacking assigns both positions simultaneously in place, eliminating the need for a manual temporary variable and bubbling the larger element one slot to the right.

**`return arr`**
- `return arr` — returns the now-sorted `list` reference to the caller after all passes finish.

#### 2. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — selects the `'numbers'` Pandas Series column from the exercise DataFrame `df`.
- `.tolist()` — converts the Series into a native Python `list` of ints so in-place element swaps run cleanly without modifying the DataFrame directly.
- `num_list =` — binds the extracted unsorted list (`[64, 34, 25, 12, 22, 11, 90]`).

**`sorted_list = bubble_sort(num_list)`**
- `bubble_sort(num_list)` — invokes the sorting function on `num_list`, sorting its elements in ascending order in place and returning the sorted list.
- `sorted_list =` — stores the returned sorted list.

**`result = sorted_list`**
- `result =` — binds the final sorted list to `result`, the exact variable name checked by the grading harness.

#### Putting It Together
Starting from `df['numbers']` extracted as `[64, 34, 25, 12, 22, 11, 90]` (`n = 7`), Pass `i = 0` scans `j = 0..5` and bubbles `64` past `34, 25, 12, 22, 11` before stopping at `90`, yielding `[34, 25, 12, 22, 11, 64, 90]` with `90` locked at index `6`. Pass `i = 1` scans `j = 0..4` and bubbles `34` to index `4` (`[25, 12, 22, 11, 34, 64, 90]`); Pass `i = 2` places `25` at index `3` (`[12, 22, 11, 25, 34, 64, 90]`); Pass `i = 3` places `22` at index `2` (`[12, 11, 22, 25, 34, 64, 90]`); and Pass `i = 4` swaps `12` and `11` (`[11, 12, 22, 25, 34, 64, 90]`). Passes `i = 5` and `i = 6` make no further swaps, and `bubble_sort` returns `[11, 12, 22, 25, 34, 64, 90]` as `result`.
""",
        "deep_dive": "Bubble sort has O(n^2) time complexity, making it inefficient for large datasets. However, it's easy to understand and implement.",
        "big_o_explanation": "### Time Complexity: $O(N^2)$\nWhere **$N$** is the number of elements in the array.\n- The algorithm uses nested loops. The outer loop runs $N$ times, and the inner loop runs roughly $N - i$ times.\n- For each pair, it performs a comparison and potentially a swap, which takes $O(1)$ time.\n- Total comparisons roughly equal $N \\times (N-1) / 2$, which scales non-linearly to $O(N^2)$.\n- The best-case scenario (if the array is already sorted and an early termination flag is implemented) is $O(N)$, but the standard implementation consistently hits $O(N^2)$ regardless of initial state.\n\n### Space Complexity: $O(1)$\n- Bubble Sort is an **in-place** sorting algorithm.\n- It only requires a nominal amount of extra memory for temporary variables during the swapping process. It modifies the original array directly without allocating secondary arrays.\n\n### Optimization Context\nBubble Sort is fundamentally considered an inefficient algorithm for large datasets; it is primarily used as an educational entry point to computer science logic. Its main optimization benefit is its $O(1)$ space complexity. However, practically every production system uses algorithms with $O(N \\log N)$ time complexity (like Quick Sort, Merge Sort, or Timsort) because processing power scales roughly exponentially worse with $O(N^2)$ algorithms as datasets grow."
    }
