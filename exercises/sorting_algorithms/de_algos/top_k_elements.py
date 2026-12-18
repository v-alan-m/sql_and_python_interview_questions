import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['algorithms', 'sorting', 'python', 'de-algorithms', 'heaps', 'priority-queue'],
        "title": "Top K Elements Priority Queue (9/10)",
        "subtitle": "Queues / Priority Queues, Loops, Arrays / Lists",
        "description": "Given a large, unsorted stream of user login attempts (represented as a DataFrame column 'login_counts'), write a function to find the top K most active users without completely sorting the list. Return the result as a sorted descending list. Let K = 3.",
        "data": pd.DataFrame({"login_counts": [2, 11, 4, 18, 9, 3, 21, 14, 1, 7]}),
        "allowed_modes": ["Python"],
        "hint_python": "Use Python's built-in `heapq` module. Maintain a min-heap of size K. If a new element is larger than the root of the min-heap, pop the root and push the new element.",
        "solution_python": """import heapq

def top_k_elements(arr, k):
    # Maintain a min-heap of size K
    min_heap = []
    
    for num in arr:
        heapq.heappush(min_heap, num)
        if len(min_heap) > k:
            heapq.heappop(min_heap)
            
    # The min-heap contains the top K elements, but in ascending/heap order.
    # To return descending (most active first), sort backward:
    return sorted(min_heap, reverse=True)

counts = df['login_counts'].tolist()
result = top_k_elements(counts, 3)
""",
        "deep_dive": "This is a quintessential Data Engineering problem. Finding the Top K elements using a Min-Heap of size K takes O(N * log K) time and O(K) space, heavily outperforming sorting the entire array first (which would be O(N log N)). It allows you to process infinite data streams efficiently.",
        "big_o_explanation": "### Time Complexity: $O(N \\log K)$\nWhere **$N$** is the total number of elements in the array and **$K$** is the number of top elements we want to find.\n- For each of the $N$ elements, we push it onto the heap.\n- If the heap exceeds size $K$, we pop the smallest element. Both push and pop operations on a heap of size $K$ take $O(\\log K)$ time.\n- Doing this for all $N$ elements results in a time complexity of $O(N \\log K)$.\n- The final sort of the $K$ elements takes $O(K \\log K)$ time, but since $K \\le N$, this is dominated by $O(N \\log K)$.\n\n### Space Complexity: $O(K)$\n- The min-heap stores exactly $K$ elements at any given time.\n- Therefore, the auxiliary space used is $O(K)$, which is highly efficient compared to loading the entire dataset into memory.\n\n### Optimization Context\nA naive solution would be to sort the entire array and then slice the last $K$ elements. Sorting takes $O(N \\log N)$ time and $O(N)$ space. By using a Min-Heap of fixed size $K$, we drastically reduce both bounds. For instance, if you process 1 billion login attempts to find the top 100, $O(N \\log K)$ runs extremely fast and uses virtually no memory, whereas $O(N \\log N)$ would be computationally massive and require loading 1 billion integers into memory.",
        "full_explanation": r"""#### 1. Imports

**`import heapq`**
- `import heapq` — imports Python's standard-library min-heap module so we can maintain a fixed-size `K`-element frontier in `O(log K)` per stream element.

#### 2. Bounded Min-Heap Stream Filter: `top_k_elements`

**`def top_k_elements(arr, k):`**
- `def` — Python keyword declaring the top-K selection function.
- `top_k_elements` — identifies the `k` largest values from an unsorted stream without sorting all `N` elements.
- `(arr, k)` — `arr` is the input iterable/list of login counts and `k` is the desired top-count cutoff; `:` opens the function body.

**`min_heap = []`**
- `min_heap` — list managed by `heapq` storing the `k` largest numbers seen so far; because it is a *min*-heap, the weakest (smallest) member of the current top-`k` sits at `min_heap[0]` for `O(1)` eviction access.

**`for num in arr:`**
- `for num in arr` — streams through each login count `num` in a single pass, making the algorithm viable even for unbounded streams.

**`heapq.heappush(min_heap, num)`**
- `heapq.heappush(min_heap, num)` — inserts `num` into the min-heap in `O(log K)` time, temporarily growing the heap to at most `k + 1` elements.

**`if len(min_heap) > k:`**
- `len(min_heap) > k` — checks whether inserting `num` exceeded our strict capacity cap `k`; for the first `k` elements this is `False` so the heap fills up cleanly.

**`heapq.heappop(min_heap)`**
- `heapq.heappop(min_heap)` — immediately evicts the smallest element from the `(k + 1)`-item heap in `O(log K)` time; guarantees that only the `k` largest numbers encountered so far survive inside `min_heap`.

**`return sorted(min_heap, reverse=True)`**
- `sorted(min_heap, ...)` — sorts only the final `k` surviving elements (`O(K log K)` instead of `O(N log N)`), because a heap guarantees parent-child order rather than full descending list order.
- `reverse=True` — orders the top `k` values from largest to smallest (most active user first).
- `return` — hands the descending top-`k` list back to the caller.

#### 3. Execution & Result Assembly

**`counts = df['login_counts'].tolist()`**
- `df['login_counts'].tolist()` — extracts the `'login_counts'` column from DataFrame `df` into a plain Python list of integers.

**`result = top_k_elements(counts, 3)`**
- `top_k_elements(counts, 3)` — invokes the bounded min-heap filter with `k = 3`.
- `result = ...` — stores the descending top-3 list in `result` for evaluation.

#### Putting It Together
From `df['login_counts'].tolist()`, `counts` is `[2, 11, 4, 18, 9, 3, 21, 14, 1, 7]` with `k = 3`. The first three numbers fill `min_heap` to `[2, 11, 4]`. Pushing `18` triggers an eviction of `2` (leaving `{4, 11, 18}`); `9` evicts `4` (`{9, 11, 18}`); `3` is pushed and immediately evicted as the smallest; `21` evicts `9` (`{11, 18, 21}`); `14` evicts `11` (`{14, 18, 21}`); and finally `1` and `7` are each pushed and immediately popped. After the loop, `sorted(min_heap, reverse=True)` turns `{14, 18, 21}` into `[21, 18, 14]`, which is returned and assigned to `result`.
"""
    }
