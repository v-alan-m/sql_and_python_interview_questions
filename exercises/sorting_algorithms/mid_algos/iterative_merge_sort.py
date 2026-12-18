import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['algorithms', 'sorting', 'python', 'divide-and-conquer', 'recursion'],
        "title": "Iterative Merge Sort (5/10)",
        "subtitle": "Stacks, Recursion, Loops, Arrays / Lists",
        "description": "Implement the Merge Sort algorithm ITERATIVELY (without recursion) to prevent call stack issues on massive datasets. You are given a DataFrame with a single column 'numbers'. Sort and return the result as a list.",
        "data": pd.DataFrame({"numbers": [4, 2, 3, 1, 6, 5]}),
        "allowed_modes": ["Python"],
        "hint_python": "Start by merging sub-arrays of size 1 to create sorted sub-arrays of size 2. Then merge those to create size 4, and so on until the entire array is sorted.",
        "solution_python": """def iterative_merge_sort(arr):
    current_size = 1
    
    # Outer loop for traversing each sub array of current_size
    while current_size < len(arr) - 1:
        left = 0
        # Inner loop for merge call in a sub array
        while left < len(arr)-1:
            # mid index = left index of sub array + current sub array size - 1
            mid = min((left + current_size - 1), (len(arr)-1))
            
            # (False if this is the last element
            # and no partner exists for merge)
            # right index = mid + current_size
            right = ((2 * current_size + left - 1, len(arr) - 1)[2 * current_size + left - 1 > len(arr)-1])
            
            # Merge call for each sub array
            # Logic for merge is identical to recursive version
            n1 = mid - left + 1
            n2 = right - mid
            L = [0] * n1
            R = [0] * n2
            
            for i in range(0, n1):
                L[i] = arr[left + i]
            for i in range(0, n2):
                R[i] = arr[mid + 1 + i]

            i, j, k = 0, 0, left
            while i < n1 and j < n2:
                if L[i] <= R[j]:
                    arr[k] = L[i]
                    i += 1
                else:
                    arr[k] = R[j]
                    j += 1
                k += 1

            while i < n1:
                arr[k] = L[i]
                i += 1
                k += 1

            while j < n2:
                arr[k] = R[j]
                j += 1
                k += 1
            left = left + current_size*2
            
        current_size = 2 * current_size
    return arr

num_list = df['numbers'].tolist()
sorted_list = iterative_merge_sort(num_list)
result = sorted_list
""",
        "full_explanation": r"""
#### 1. Bottom-Up Subarray Sizing: `iterative_merge_sort`

**`def iterative_merge_sort(arr):`**
- `def` — Python keyword declaring the bottom-up iterative merge sort function.
- `iterative_merge_sort` — descriptive snake_case name highlighting that no recursive call stack frames are used.
- `(arr)` — mutable Python `list` of integers sorted in place across doubling block passes; `:` opens the function body.

**`current_size = 1`**
- `current_size = 1` — sets the initial sorted subarray width to `1` because every 1-element slice is already sorted, forming the base level for bottom-up merging (`1 -> 2 -> 4 -> 8 ...`).

**`while current_size < len(arr) - 1:`**
- `while` — outer pass loop doubling the subarray merge size on each pass.
- `current_size < len(arr) - 1` — continues merging while `current_size` is smaller than the last valid index `len(arr) - 1` (for length `6`, runs for `current_size = 1, 2, 4` and stops at `8`); `:` opens the outer loop.

**`left = 0`**
- `left = 0` — resets the starting index to the beginning of `arr` at the start of each size pass so pairs of adjacent subarrays are merged from left to right.

**`while left < len(arr)-1:`**
- `while` — inner sweep stepping across adjacent subarray pairs of width `current_size`.
- `left < len(arr)-1` — ensures at least two indices remain from `left` onward (a lone trailing element at `left == len(arr) - 1` has no right partner to merge); `:` opens the inner loop.

#### 2. Clamping Subarray Boundaries (`mid` & `right`)

**`mid = min((left + current_size - 1), (len(arr)-1))`**
- `mid =` — computes the inclusive end index of the left subarray `arr[left..mid]`.
- `left + current_size - 1` — exact end index of a full left block of length `current_size`.
- `min(..., (len(arr)-1))` — clamps `mid` to the final index `len(arr) - 1` when the tail of the list is shorter than `current_size`, preventing out-of-bounds reads.

**`right = ((2 * current_size + left - 1, len(arr) - 1)[2 * current_size + left - 1 > len(arr)-1])`**
- `right =` — computes the inclusive end index of the right subarray `arr[mid+1..right]`.
- `(2 * current_size + left - 1, len(arr) - 1)` — 2-element tuple holding the unclamped right end (`index 0`) and the array's last valid index (`index 1`).
- `[2 * current_size + left - 1 > len(arr)-1]` — boolean-as-integer tuple indexing (`False == 0`, `True == 1`): selects the unclamped index when in range, or `len(arr) - 1` when the right block extends past the end of `arr`.

#### 3. Temporary Buffers & Copying Left/Right Halves

**`n1 = mid - left + 1`**
- `n1 =` — length of the left subarray `arr[left..mid]` (`+ 1` because both endpoints are inclusive).

**`n2 = right - mid`**
- `n2 =` — length of the right subarray `arr[mid+1..right]` (evaluates to `0` when `mid == right`, cleanly handling an unpaired trailing block).

**`L = [0] * n1`**
- `L = [0] * n1` — pre-allocates a temporary buffer list of length `n1` to hold a copy of the left half while `arr` is overwritten during the merge.

**`R = [0] * n2`**
- `R = [0] * n2` — pre-allocates a temporary buffer list of length `n2` to hold a copy of the right half.

**`for i in range(0, n1):`**
- `for i in range(0, n1):` — loops index `i` across `0` through `n1 - 1` to populate buffer `L`.

**`L[i] = arr[left + i]`**
- `L[i] = arr[left + i]` — copies each element from slice `arr[left..mid]` into `L[0..n1-1]`.

**`for i in range(0, n2):`**
- `for i in range(0, n2):` — loops index `i` across `0` through `n2 - 1` to populate buffer `R`.

**`R[i] = arr[mid + 1 + i]`**
- `R[i] = arr[mid + 1 + i]` — copies each element from slice `arr[mid+1..right]` into `R[0..n2-1]`.

#### 4. Two-Pointer Merge & Stride Advancement

**`i, j, k = 0, 0, left`**
- `i, j, k = 0, 0, left` — parallel tuple assignment initializing read cursor `i = 0` for `L`, read cursor `j = 0` for `R`, and write cursor `k = left` pointing into the destination region of `arr`.

**`while i < n1 and j < n2:`**
- `while` — merges elements while both temporary buffers still have unconsumed values.
- `i < n1 and j < n2` — guards both `L[i]` and `R[j]` against `IndexError`; `:` opens the comparison block.

**`if L[i] <= R[j]:`**
- `if` — compares the front elements of both sorted buffers.
- `L[i] <= R[j]` — uses `<=` (not strict `<`) so ties pull from `L` first, preserving relative order (sort stability); `:` opens the left-pick branch.

**`arr[k] = L[i]`**
- `arr[k] = L[i]` — writes the smaller (or equal) left value into the current merged slot `arr[k]`.

**`i += 1`**
- `i += 1` — advances the left buffer read cursor by one slot.

**`else:`**
- `else:` — branch executed whenever `R[j]` is strictly smaller than `L[i]`.

**`arr[k] = R[j]`**
- `arr[k] = R[j]` — writes the smaller right value into `arr[k]`.

**`j += 1`**
- `j += 1` — advances the right buffer read cursor by one slot.

**`k += 1`**
- `k += 1` — advances the destination write cursor in `arr` after either branch writes an element.

**`while i < n1:`**
- `while i < n1:` — drains any remaining elements in `L` once `R` is exhausted (all remaining elements in `L` are already sorted).

**`arr[k] = L[i]`**
- `arr[k] = L[i]` — copies the next leftover left-half element directly into `arr[k]`.

**`i += 1`**
- `i += 1` — steps forward through the leftover elements in `L`.

**`k += 1`**
- `k += 1` — steps the destination cursor in `arr` forward by one.

**`while j < n2:`**
- `while j < n2:` — drains any remaining elements in `R` once `L` is exhausted.

**`arr[k] = R[j]`**
- `arr[k] = R[j]` — copies the next leftover right-half element directly into `arr[k]`.

**`j += 1`**
- `j += 1` — steps forward through the leftover elements in `R`.

**`k += 1`**
- `k += 1` — steps the destination cursor in `arr` forward by one.

**`left = left + current_size*2`**
- `left = left + current_size*2` — jumps `left` past both just-merged subarrays (combined width `2 * current_size`) to the start of the next adjacent pair.

**`current_size = 2 * current_size`**
- `current_size = 2 * current_size` — doubles the sorted block width (`1 -> 2 -> 4 -> 8`) after completing a full sweep across `arr`.

**`return arr`**
- `return arr` — returns the fully sorted `list` once the outer loop finishes.

#### 5. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — extracts the `'numbers'` Series from DataFrame `df`.
- `.tolist()` — converts the Series to a native Python `list` (`[4, 2, 3, 1, 6, 5]`).
- `num_list =` — binds the input list.

**`sorted_list = iterative_merge_sort(num_list)`**
- `iterative_merge_sort(num_list)` — sorts `num_list` bottom-up without recursion and returns it.
- `sorted_list =` — captures the sorted list.

**`result = sorted_list`**
- `result =` — assigns the sorted list to `result` for test verification.

#### Putting It Together
Starting with `num_list = [4, 2, 3, 1, 6, 5]` (`len = 6`, so `len(arr) - 1 = 5`):
- **Pass 1 (`current_size = 1`):** Merges adjacent 1-element pairs `(0..1)` `[4]` & `[2]` -> `[2, 4]`, `(2..3)` `[3]` & `[1]` -> `[1, 3]`, and `(4..5)` `[6]` & `[5]` -> `[5, 6]`, transforming `arr` into `[2, 4, 1, 3, 5, 6]`.
- **Pass 2 (`current_size = 2`):** Merges `(0..3)` `[2, 4]` & `[1, 3]` -> `[1, 2, 3, 4]`; at `left = 4`, `mid = 5` and `right = 5` (clamped by the boolean tuple index), so `n2 = 0` leaves `[5, 6]` intact -> `[1, 2, 3, 4, 5, 6]`.
- **Pass 3 (`current_size = 4`):** Merges `(0..5)` `[1, 2, 3, 4]` & `[5, 6]` -> `[1, 2, 3, 4, 5, 6]`, then `current_size` doubles to `8`, exiting the outer loop and returning `[1, 2, 3, 4, 5, 6]` as `result`.
""",
        "deep_dive": "Iterative Merge Sort operates purely bottom-up. It's an important concept in DE because functional/recursive programming patterns scale poorly memory-wise (due to stack frames) when sorting billions of rows across distributed clusters.",
        "big_o_explanation": "### Time & Space Complexity\n\n- **Time Complexity:** **O(N log N)** overall. We treat elements as blocks of sizes 1, 2, 4, 8... increasing exponentially. There are exactly $\\log_2(N)$ halving/doubling levels. At each level, merging everything across the entire array takes exactly $O(N)$ comparisons.\n- **Space Complexity:** **O(N)**. During the merge phase, temporary `L` and `R` arrays must be allocated to hold the elements before they are stitched back into the main array.\n\n### Optimization Context\n\nA traditional Merge Sort relies on recursion, putting pressure on the system's Call Stack size. If a Data Engineer sorts a billion records locally, the recursive stack can quickly hit a `RecursionError` or overflow memory limits. Constructing the algorithm **iteratively** (Bottom-Up) sidesteps recursion entirely, substituting implicit Stack memory consumption for purely predictable Heap container structures."
    }
