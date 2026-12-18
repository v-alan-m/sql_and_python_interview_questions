import pandas as pd

def get_exercise():
    return {
        "levels": ['senior'],
        "tags": ['algorithms', 'sorting', 'python', 'heaps', 'priority-queue'],
        "title": "Heap Sort (6/10)",
        "subtitle": "Queues / Priority Queues, Loops, Arrays / Lists",
        "description": "Implement the Heap Sort algorithm. You are given a DataFrame with a single column 'numbers'. Sort the numbers in ascending order and return the result as a list.",
        "data": pd.DataFrame({"numbers": [12, 11, 13, 5, 6, 7]}),
        "allowed_modes": ["Python"],
        "hint_python": "First build a max heap from the input data. Then repeatedly extract the maximum element and place it at the end of the sorted array.",
        "solution_python": """def heapify(arr, n, i):
    largest = i
    l = 2 * i + 1
    r = 2 * i + 2
    
    if l < n and arr[l] > arr[largest]:
        largest = l
        
    if r < n and arr[r] > arr[largest]:
        largest = r
        
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        heapify(arr, n, largest)

def heap_sort(arr):
    n = len(arr)
    
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)
        
    for i in range(n - 1, 0, -1):
        arr[i], arr[0] = arr[0], arr[i]
        heapify(arr, i, 0)
    return arr

num_list = df['numbers'].tolist()
sorted_list = heap_sort(num_list)
result = sorted_list
""",
        "deep_dive": "Heap sort is an in-place algorithm with O(n log n) time complexity. It is not a stable sort, but its strictly bounded memory footprint makes it useful in certain system scenarios.",
        "big_o_explanation": "**Time Complexity:** `O(N log N)` across all cases.\n**Space Complexity:** `O(1)` auxiliary space.\n\n**Explanation:** Heap Sort optimizes comparison-based sorting by taking advantage of a binary heap structure. It builds a max-heap in `O(N)` time, then repeatedly extracts the maximum and restores the heap property in `O(log N)` time for each of the `N` elements. This strict `O(N log N)` bound makes it incredibly predictable compared to Quick Sort's worst case. Since elements are swapped in place without creating copies, space is optimized to an absolute minimum of `O(1)`.",
        "full_explanation": r"""#### 1. Helper Function: `heapify` (Restore Max-Heap Subtree)

**`def heapify(arr, n, i):`**
- `def` — Python keyword defining the recursive sift-down helper.
- `heapify` — restores the max-heap invariant (parent `>=` both children) for the subtree rooted at index `i`.
- `(arr, n, i)` — `arr` is the list modified in place, `n` is the active heap boundary (excluding already-sorted trailing elements), and `i` is the root index of the subtree to fix; `:` opens the function body.

**`largest = i`**
- `largest` — tracks the index of the maximum value among the root `i` and its two children; starts by assuming the current root `i` is already the largest.

**`l = 2 * i + 1`**
- `2 * i + 1` — zero-based binary-tree array formula computing the index of node `i`'s left child.
- `l` — binds the left child index for bounds checking and value comparison.

**`r = 2 * i + 2`**
- `2 * i + 2` — zero-based binary-tree array formula computing the index of node `i`'s right child.
- `r` — binds the right child index for bounds checking and value comparison.

**`if l < n and arr[l] > arr[largest]:`**
- `l < n` — short-circuit bounds check ensuring the left child exists inside the active heap prefix `[0, n)` before indexing `arr[l]` (prevents `IndexError` and prevents touching already-sorted suffix elements).
- `and` — evaluates `arr[l] > arr[largest]` only when `l < n` is true.
- `arr[l] > arr[largest]` — tests whether the left child violates the max-heap rule by exceeding the current `largest` node.

**`largest = l`**
- `largest = l` — updates `largest` to the left child's index so it becomes the candidate to promote into position `i`.

**`if r < n and arr[r] > arr[largest]:`**
- `r < n` — short-circuit bounds check ensuring the right child lies within the active heap prefix `[0, n)`.
- `arr[r] > arr[largest]` — compares the right child against the winner of `i` and `l` so the true maximum of all three nodes is selected.

**`largest = r`**
- `largest = r` — records the right child as the largest of the trio when it beats both the root and left child.

**`if largest != i:`**
- `largest != i` — checks whether either child was strictly greater than the root `i`; if false, the subtree already satisfies the max-heap property and recursion terminates.

**`arr[i], arr[largest] = arr[largest], arr[i]`**
- Tuple-unpacking swap — exchanges the root value and its larger child in place in `O(1)` without a temporary variable, putting the largest value at parent index `i`.

**`heapify(arr, n, largest)`**
- Recursive call — pushes the demoted original root value further down the affected child subtree (`largest`) until it settles at a position where both children are smaller or it reaches a leaf.

#### 2. Core Sorting Routine: `heap_sort`

**`def heap_sort(arr):`**
- `def heap_sort(arr):` — declares the main in-place sorting function taking list `arr`.

**`n = len(arr)`**
- `len(arr)` — measures the total number of elements once so both heap-building and extraction phases share the exact array length `n`.

**`for i in range(n // 2 - 1, -1, -1):`**
- `n // 2 - 1` — index of the last non-leaf (internal) node in a 0-indexed binary heap; leaf nodes (`n // 2` through `n - 1`) trivially satisfy the heap property on their own.
- `-1, -1` — exclusive stop `-1` with step `-1` walks backward down to index `0` inclusive, building the max-heap bottom-up in `O(N)` total time.

**`heapify(arr, n, i)`**
- Calls `heapify` on each internal node `i` with full heap size `n`, guaranteeing that when the loop finishes, `arr[0]` holds the global maximum.

**`for i in range(n - 1, 0, -1):`**
- `n - 1` to `0` (exclusive) with step `-1` — iterates the extraction target slot `i` from the last index down to `1`; once `n - 1` maximums are locked at the end, the single remaining element at `arr[0]` is automatically the smallest.

**`arr[i], arr[0] = arr[0], arr[i]`**
- Swaps the current maximum at the heap root (`arr[0]`) with the last active heap element (`arr[i]`), locking that maximum into its final sorted position at index `i`.

**`heapify(arr, i, 0)`**
- Passes `i` (shrunk by 1 on each iteration) as the new active heap size `n` and `0` as the root index — sifts the newly swapped root down to restore the max-heap over `[0, i)` without disturbing the sorted suffix `[i, n)`.

**`return arr`**
- `return arr` — returns the in-place ascending sorted list.

#### 3. Execution & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers'].tolist()` — extracts the `'numbers'` Series from DataFrame `df` into a mutable Python list for in-place swapping.

**`sorted_list = heap_sort(num_list)`**
- `heap_sort(num_list)` — runs the two-phase heap construction and extraction sort on `num_list` and stores the returned list in `sorted_list`.

**`result = sorted_list`**
- `result` — assigns the final sorted list to the evaluation variable `result`.

#### Putting It Together
Starting from `num_list = [12, 11, 13, 5, 6, 7]` (`n = 6`), the build phase runs `heapify` at `i = 2, 1, 0`: nodes `2` (`13 > 7`) and `1` (`11 > 5, 6`) already hold valid heaps, while `i = 0` swaps `12` with `13` to form max-heap `[13, 11, 12, 5, 6, 7]`. In the extraction phase, `i = 5` swaps `13` to the end and re-heapifies `[7, 11, 12, 5, 6]` into `[12, 11, 7, 5, 6]`; `i = 4` locks `12`, `i = 3` locks `11`, `i = 2` locks `7`, and `i = 1` locks `6`, leaving `5` at index `0`. The function returns `[5, 6, 7, 11, 12, 13]`, which is stored in `result`.
"""
    }
