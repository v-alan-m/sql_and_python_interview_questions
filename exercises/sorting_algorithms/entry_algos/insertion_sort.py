import pandas as pd

def get_exercise():
    return {
        "levels": ['entry'],
        "tags": ['algorithms', 'sorting', 'python'],
        "title": "Insertion Sort (1/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Insertion Sort algorithm. You are given a DataFrame with a single column 'numbers'. Sort the numbers in ascending order and return the result as a list.",
        "data": pd.DataFrame({"numbers": [12, 11, 13, 5, 6]}),
        "allowed_modes": ["Python"],
        "hint_python": "Build the final sorted array one item at a time by taking elements from the unsorted part and inserting them into their correct position in the sorted part.",
        "solution_python": """def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr

num_list = df['numbers'].tolist()
sorted_list = insertion_sort(num_list)
result = sorted_list
""",
        "full_explanation": r"""
#### 1. Core Sorting Function: `insertion_sort`

**`def insertion_sort(arr):`**
- `def` — Python keyword declaring the sorting function.
- `insertion_sort` — descriptive snake_case function name reflecting the incremental card-insertion strategy.
- `(arr)` — accepts a mutable Python `list` of numbers sorted in place; `:` opens the function body.

**`for i in range(1, len(arr)):`**
- `for` / `in` — outer loop advancing the boundary between the sorted left prefix (`arr[0:i]`) and the unsorted right suffix (`arr[i:]`).
- `i` — index of the next unsorted element to insert into the sorted prefix.
- `range(1, len(arr))` — starts at `1` (not `0`) because a single-element prefix `arr[0:1]` is trivially already sorted, and runs through `len(arr) - 1`; `:` starts the loop block.

**`key = arr[i]`**
- `key =` — saves the current value in a temporary local variable before shifting overwrites slot `i`.
- `arr[i]` — reads the element being inserted into the sorted left portion.

**`j = i - 1`**
- `j =` — initializes a backward scan pointer at the rightmost (largest) element of the already-sorted prefix `arr[0..i-1]`.
- `i - 1` — guarantees `j` begins immediately to the left of `key`'s original position.

**`while j >= 0 and key < arr[j]:`**
- `while` — shifts sorted elements rightward until either the start of the list is reached or an element `<= key` is found.
- `j >= 0` — lower-bound guard evaluated first via short-circuit `and` so Python never evaluates `arr[-1]` (which would wrap around to the end of the list instead of raising an error!).
- `and` — short-circuit logical conjunction requiring both conditions to hold.
- `key < arr[j]` — strict less-than check that shifts only strictly larger elements right, stopping early on nearly sorted data and preserving stability for equal values; `:` opens the shift body.

**`arr[j + 1] = arr[j]`**
- `arr[j + 1] =` — copies the larger sorted element one slot to the right to open a gap for `key`.
- `arr[j]` — value currently at index `j` that must sit to the right of `key` in ascending order.

**`j -= 1`**
- `j -= 1` — augmented subtraction stepping `j` one position left to compare `key` against the next earlier element in the sorted prefix.

**`arr[j + 1] = key`**
- `arr[j + 1] =` — places `key` into the exact vacated slot: when the `while` loop stops, `j` is either `-1` (so `j + 1 == 0`, the front of the list) or the index of the first element `<= key` (so `j + 1` is immediately after it).
- `key` — restores the saved element into its final sorted position within `arr[0..i]`.

**`return arr`**
- `return arr` — returns the in-place sorted `list` after every element from index `1` onward has been inserted.

#### 2. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — extracts the `'numbers'` Series from the exercise DataFrame `df`.
- `.tolist()` — converts the Series into a standard Python `list` (`[12, 11, 13, 5, 6]`).
- `num_list =` — binds the unsorted list for processing.

**`sorted_list = insertion_sort(num_list)`**
- `insertion_sort(num_list)` — sorts `num_list` in ascending order in place and returns it.
- `sorted_list =` — binds the returned sorted list.

**`result = sorted_list`**
- `result =` — assigns the final list to `result` for verification by the test harness.

#### Putting It Together
Starting with `num_list = [12, 11, 13, 5, 6]`, the prefix `[12]` is treated as sorted. At `i = 1`, `key = 11` shifts `12` right and lands at index `0` -> `[11, 12, 13, 5, 6]`. At `i = 2`, `key = 13` fails `13 < 12` immediately, skipping the `while` loop -> `[11, 12, 13, 5, 6]`. At `i = 3`, `key = 5` shifts `13`, `12`, and `11` right until `j = -1`, placing `5` at `arr[0]` -> `[5, 11, 12, 13, 6]`. Finally, at `i = 4`, `key = 6` shifts `13`, `12`, and `11` right, stops at `j = 0` (`6 < 5` is `False`), and inserts `6` at `arr[1]`, producing `[5, 6, 11, 12, 13]` as `result`.
""",
        "deep_dive": "Insertion sort is highly efficient for small data sets or partially sorted arrays, with an adaptive time complexity of O(n) in the best case.",
        "big_o_explanation": "### Time & Space Complexity\n\n- **Time Complexity:** **O(N²)** in the worst and average cases, where $N$ is the length of the array. This happens because for each element, we might need to compare and shift it past all previously sorted elements. However, in the **best case** (when the array is already sorted), it's **O(N)** since we only check the precedent element once per iteration.\n- **Space Complexity:** **O(1)**. The algorithm sorts the array entirely in-place and only requires a few variable pointers (like `key` and `j`), minimizing memory overhead.\n\n### Optimization Context\n\nUnlike Selection Sort, Insertion Sort allows for early termination of the inner loop when the correct position is found, making it extremely fast (`O(N)`) for partially sorted or nearly sorted datasets."
    }
