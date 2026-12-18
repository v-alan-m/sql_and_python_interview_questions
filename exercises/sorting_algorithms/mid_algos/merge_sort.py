import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['algorithms', 'sorting', 'python', 'divide-and-conquer'],
        "title": "Merge Sort (4/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Merge Sort algorithm. You are given a DataFrame with a column 'numbers'. Sort the numbers in ascending order and return the result as a list.",
        "data": pd.DataFrame({"numbers": [38, 27, 43, 3, 9, 82, 10]}),
        "allowed_modes": ["Python"],
        "hint_python": "Divide the array into two halves, recursively sort them, and then merge the two sorted halves.",
        "solution_python": """def merge_sort(arr):
    if len(arr) > 1:
        mid = len(arr) // 2
        L = arr[:mid]
        R = arr[mid:]

        merge_sort(L)
        merge_sort(R)

        i = j = k = 0

        while i < len(L) and j < len(R):
            if L[i] < R[j]:
                arr[k] = L[i]
                i += 1
            else:
                arr[k] = R[j]
                j += 1
            k += 1

        while i < len(L):
            arr[k] = L[i]
            i += 1
            k += 1

        while j < len(R):
            arr[k] = R[j]
            j += 1
            k += 1
    return arr

num_list = df['numbers'].tolist()
sorted_list = merge_sort(num_list)
result = sorted_list
""",
        "full_explanation": r"""
#### 1. Recursive Divide Phase: `merge_sort`

**`def merge_sort(arr):`**
- `def` — Python keyword declaring the recursive divide-and-conquer sorting function.
- `merge_sort` — descriptive snake_case identifier.
- `(arr)` — mutable Python `list` sorted in place by writing merged values back into `arr`; `:` opens the function body.

**`if len(arr) > 1:`**
- `if` — recursion guard separating the recursive case from the base case.
- `len(arr) > 1` — only splits and merges when `arr` has 2 or more elements; lists of length `0` or `1` are already sorted and skip directly to `return arr`, preventing infinite recursion; `:` opens the divide-and-merge block.

**`mid = len(arr) // 2`**
- `mid =` — stores the integer midpoint splitting `arr` into two nearly equal halves.
- `len(arr) // 2` — floor division (`//`) guarantees an `int` index suitable for slicing (e.g., `7 // 2 == 3`), unlike float division `/`.

**`L = arr[:mid]`**
- `L =` — binds a newly allocated left subarray copy.
- `arr[:mid]` — slice copying elements from index `0` up to `mid - 1` inclusive so overwriting `arr` during the merge never corrupts the unread left half.

**`R = arr[mid:]`**
- `R =` — binds a newly allocated right subarray copy.
- `arr[mid:]` — slice copying elements from index `mid` through the end of `arr`.

**`merge_sort(L)`**
- `merge_sort(L)` — recursively sorts the left half `L` in place until its sub-slices shrink to length `1`.

**`merge_sort(R)`**
- `merge_sort(R)` — recursively sorts the right half `R` in place before the two sorted halves are woven back together.

#### 2. Two-Pointer Conquer (Merge) Phase

**`i = j = k = 0`**
- `i = j = k = 0` — chained assignment initializing three zero-based indices: `i` reads from `L`, `j` reads from `R`, and `k` writes merged elements back into `arr`.

**`while i < len(L) and j < len(R):`**
- `while` — core merge loop comparing the current smallest unread elements from both halves.
- `i < len(L) and j < len(R)` — runs only while both `L` and `R` still contain unread items so neither `L[i]` nor `R[j]` raises `IndexError`; `:` opens the comparison block.

**`if L[i] < R[j]:`**
- `if` — tests whether the next left element is strictly smaller than the next right element.
- `L[i] < R[j]` — selects whichever front value is smaller for ascending order; `:` opens the left-pick branch.

**`arr[k] = L[i]`**
- `arr[k] = L[i]` — writes the smaller left element into the current destination slot `arr[k]`.

**`i += 1`**
- `i += 1` — advances the read pointer `i` to the next element in `L`.

**`else:`**
- `else:` — branch taken when `R[j] <= L[i]`.

**`arr[k] = R[j]`**
- `arr[k] = R[j]` — writes the right element into `arr[k]`.

**`j += 1`**
- `j += 1` — advances the read pointer `j` to the next element in `R`.

**`k += 1`**
- `k += 1` — advances the destination write pointer `k` by one after either branch writes a value.

#### 3. Draining Remaining Elements & Return

**`while i < len(L):`**
- `while i < len(L):` — copies any remaining tail of `L` after `R` runs out of elements (these remaining items are already sorted and greater than or equal to everything written so far).

**`arr[k] = L[i]`**
- `arr[k] = L[i]` — copies the next unconsumed element from `L` into `arr[k]`.

**`i += 1`**
- `i += 1` — increments the left buffer cursor.

**`k += 1`**
- `k += 1` — increments the destination cursor in `arr`.

**`while j < len(R):`**
- `while j < len(R):` — copies any remaining tail of `R` after `L` runs out of elements.

**`arr[k] = R[j]`**
- `arr[k] = R[j]` — copies the next unconsumed element from `R` into `arr[k]`.

**`j += 1`**
- `j += 1` — increments the right buffer cursor.

**`k += 1`**
- `k += 1` — increments the destination cursor in `arr`.

**`return arr`**
- `return arr` — returns the sorted `list` reference for both base-case calls (`len(arr) <= 1`) and completed merge calls.

#### 4. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — accesses the `'numbers'` Series column from `df`.
- `.tolist()` — converts the Series into a Python `list` (`[38, 27, 43, 3, 9, 82, 10]`).
- `num_list =` — binds the unsorted list.

**`sorted_list = merge_sort(num_list)`**
- `merge_sort(num_list)` — triggers the top-level recursive sort on `num_list` and returns the sorted list.
- `sorted_list =` — stores the returned sorted list.

**`result = sorted_list`**
- `result =` — binds the sorted list to `result` for verification by the grading harness.

#### Putting It Together
Starting from `num_list = [38, 27, 43, 3, 9, 82, 10]`, the top call computes `mid = 7 // 2 = 3`, splitting into `L = [38, 27, 43]` and `R = [3, 9, 82, 10]`. Recursing on `L` splits `[38]` and `[27, 43]` (which splits into `[27]` and `[43]` and merges back into `[27, 43]`), then merges `[38]` with `[27, 43]` into `[27, 38, 43]`. Recursing on `R` sorts `[3, 9]` into `[3, 9]` and `[82, 10]` into `[10, 82]`, then merges them into `[3, 9, 10, 82]`. Finally, the top-level merge compares `L = [27, 38, 43]` and `R = [3, 9, 10, 82]`, writing `3, 9, 10`, then `27, 38, 43` (exhausting `L`), and draining the leftover `82` from `R` via `while j < len(R)` to return `[3, 9, 10, 27, 38, 43, 82]` as `result`.
""",
        "deep_dive": "Merge sort is a divide-and-conquer algorithm with a guaranteed time complexity of O(n log n). It is a stable sort but requires O(n) extra space.",
        "big_o_explanation": "### Time & Space Complexity\n\n- **Time Complexity:** **O(N log N)** in all cases (best, worst, average). The array is constantly bisected in half until 1-element lengths are reached (which spans $O(\\log N)$ levels). Traversing the branches to merge the components together takes $O(N)$ iterations at every nested level.\n- **Space Complexity:** **O(N)** auxiliary space. Unlike in-place algorithms (like Insertion/Selection Sort), Merge Sort mathematically requires temporary subarrays (`L` and `R`) to weave values together correctly. Additionally, the Call Stack consumes $O(\\log N)$ memory frames due to the recursive nature.\n\n### Optimization Context\n\nMerge Sort fundamentally trades memory allocation for massive efficiency gains on processing speed. It is significantly faster than quadratic $O(N²)$ operations and acts as the conceptual backbone for large-scale distributed computations in frameworks like Apache Spark (where data nodes literally map and merge sorted data)."
    }
