import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['algorithms', 'sorting', 'python', 'de-algorithms', 'heaps', 'priority-queue', 'divide-and-conquer'],
        "title": "Merge K Sorted Arrays (9/10)",
        "subtitle": "Queues / Priority Queues, Loops, Arrays / Lists",
        "description": "Imagine 3 parallel distributed worker nodes outputting individually sorted IDs. You are given a DataFrame where each row is a list of these sorted IDs from a worker. Efficiently merge all these arrays into one single sorted list.",
        "data": pd.DataFrame({"worker_arrays": [[1, 4, 7], [2, 5, 8], [3, 6, 9, 10]]}),
        "allowed_modes": ["Python"],
        "hint_python": "Use a Priority Queue (Min-Heap). Insert the first element of each array into the heap alongside its array index and element index. Pop the minimum, add to result, and insert the next element from that specific array into the heap.",
        "solution_python": """import heapq

def merge_k_sorted_arrays(arrays):
    min_heap = []
    result = []
    
    # Intialize heap with the first element of each array
    # Tuple format: (value, array_index, element_index)
    for i, arr in enumerate(arrays):
        if arr:
            heapq.heappush(min_heap, (arr[0], i, 0))
            
    while min_heap:
        val, arr_idx, ele_idx = heapq.heappop(min_heap)
        result.append(val)
        
        # If the array has more elements, push the next one
        if ele_idx + 1 < len(arrays[arr_idx]):
            next_val = arrays[arr_idx][ele_idx + 1]
            heapq.heappush(min_heap, (next_val, arr_idx, ele_idx + 1))
            
    return result

worker_arrays = df['worker_arrays'].tolist()
result = merge_k_sorted_arrays(worker_arrays)
""",
        "deep_dive": "This mimics the 'Shuffle & Sort' phase of distributed compute engines like Apache Hadoop or Spark. Using a Min-Heap guarantees an O(N log K) time complexity where N is the total elements and K is the number of arrays, maintaining a very small O(K) memory footprint.",
        "big_o_explanation": "### Time Complexity: $O(N \\log K)$\nWhere **$N$** is the total number of elements across all arrays and **$K$** is the number of sorted arrays.\n- The priority queue (min-heap) contains at most $K$ elements at any given time.\n- Extracting the minimum element and inserting the next element from the same array takes $O(\\log K)$ time.\n- Since we perform this operation for all $N$ elements, the total time complexity is $O(N \\log K)$.\n\n### Space Complexity: $O(K)$\n- The heap stores exactly one element from each of the $K$ arrays (plus their indices to track which array to pull from next).\n- Therefore, the auxiliary space required is $O(K)$, ignoring the space required for the output array.\n\n### Optimization Context\nA naive approach would be to concatenate all the arrays into a single list and then sort it, which would take $O(N \\log N)$ time. By leveraging the fact that the individual arrays are *already sorted* and using a Min-Heap, we optimize the sorting process to $O(N \\log K)$ while keeping memory usage extremely low at $O(K)$. This is highly advantageous in distributed computing scenarios where $N$ is massive but $K$ (number of workers) is relatively small.",
        "full_explanation": r"""#### 1. Imports

**`import heapq`**
- `import heapq` — loads Python's standard-library binary min-heap module, providing `O(log K)` `heappush` and `heappop` operations over a regular Python list.

#### 2. Function Setup & Heap Seeding

**`def merge_k_sorted_arrays(arrays):`**
- `def` — Python keyword declaring the k-way merge function.
- `merge_k_sorted_arrays` — merges `K` individually ascending lists into one globally sorted list.
- `(arrays)` — parameter accepting a list of sorted lists (one per distributed worker node); `:` starts the function body.

**`min_heap = []`**
- `min_heap` — backing Python list managed by `heapq`; always holds at most one frontier element per non-empty worker array so the global minimum is at `min_heap[0]`.

**`result = []`**
- `result` — output accumulator list that collects merged values in strictly ascending order.

**`for i, arr in enumerate(arrays):`**
- `enumerate(arrays)` — yields `(index, sub_list)` pairs so each worker array gets a stable identifier `i`.
- `for i, arr in` — unpacks the worker array index into `i` and the array itself into `arr`.

**`if arr:`**
- `if arr` — truthiness guard that skips any empty worker list `[]`; prevents `arr[0]` from raising an `IndexError`.

**`heapq.heappush(min_heap, (arr[0], i, 0))`**
- `heapq.heappush(...)` — inserts the tuple into `min_heap` while preserving the min-heap invariant in `O(log K)` time.
- `(arr[0], i, 0)` — 3-tuple `(value, array_index, element_index)`: Python compares tuples lexicographically, so `arr[0]` drives priority ordering, `i` breaks ties deterministically between equal values from different workers, and `0` marks that we just loaded element `0` of worker `i`.

#### 3. Iterative Min-Heap Extraction & Replenishment

**`while min_heap:`**
- `while min_heap` — loops until every element from every worker array has been popped and emitted (an empty list evaluates to `False`).

**`val, arr_idx, ele_idx = heapq.heappop(min_heap)`**
- `heapq.heappop(min_heap)` — removes and returns the smallest tuple across all active worker frontiers in `O(log K)` time.
- `val, arr_idx, ele_idx = ...` — unpacks the winning value (`val`), which worker list it came from (`arr_idx`), and its position within that worker list (`ele_idx`).

**`result.append(val)`**
- `.append(val)` — appends the guaranteed next-smallest global value to `result` in `O(1)` amortized time.

**`if ele_idx + 1 < len(arrays[arr_idx]):`**
- `ele_idx + 1` — computes the index of the successor element inside the same worker array `arrays[arr_idx]`.
- `< len(arrays[arr_idx])` — bounds check verifying that worker `arr_idx` still has unread elements; prevents `IndexError` once a worker's stream is exhausted.

**`next_val = arrays[arr_idx][ele_idx + 1]`**
- `arrays[arr_idx][ele_idx + 1]` — fetches the next sorted element from the exact worker array that just supplied `val`.
- `next_val` — binds that value cleanly for readability before pushing.

**`heapq.heappush(min_heap, (next_val, arr_idx, ele_idx + 1))`**
- `heapq.heappush(...)` — replenishes `min_heap` with the successor tuple `(next_val, arr_idx, ele_idx + 1)`, advancing that worker's frontier cursor by one while keeping the heap size bounded by `K`.

**`return result`**
- `return result` — returns the fully merged ascending list once all workers are drained.

#### 4. Execution & Result Assembly

**`worker_arrays = df['worker_arrays'].tolist()`**
- `df['worker_arrays'].tolist()` — converts the DataFrame column of lists into a standard Python list of lists.

**`result = merge_k_sorted_arrays(worker_arrays)`**
- Calls `merge_k_sorted_arrays(worker_arrays)` and stores the merged list in the required `result` variable.

#### Putting It Together
`df['worker_arrays'].tolist()` extracts `[[1, 4, 7], [2, 5, 8], [3, 6, 9, 10]]`. Seeding pushes one head tuple per worker: `min_heap` starts with `[(1, 0, 0), (2, 1, 0), (3, 2, 0)]`. Popping `(1, 0, 0)` appends `1` to `result` and pushes `(4, 0, 1)`; popping `(2, 1, 0)` appends `2` and pushes `(5, 1, 1)`; popping `(3, 2, 0)` appends `3` and pushes `(6, 2, 1)`. The loop continues pulling the minimum frontier element (`4, 5, 6, 7, 8, 9, 10`), stopping pushes for each array once `ele_idx + 1` hits its length, and returns `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]` as `result`.
"""
    }
