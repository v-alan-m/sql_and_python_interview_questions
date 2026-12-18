import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['algorithms', 'sorting', 'python', 'divide-and-conquer'],
        "title": "Quick Select (5/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Find the K-th smallest element in an unordered list 'numbers'. Instead of returning the sorted list, return the exact integer. K=3. Use Quick Select to achieve this in O(N) average time.",
        "data": pd.DataFrame({"numbers": [7, 10, 4, 3, 20, 15]}),
        "allowed_modes": ["Python"],
        "hint_python": "Quick Select uses the partition logic from Quick Sort. Instead of recursing into both halves of the array, only recurse into the half that contains the K-th index.",
        "solution_python": """def partition(arr, l, r):
    x = arr[r]
    i = l
    for j in range(l, r):
        if arr[j] <= x:
            arr[i], arr[j] = arr[j], arr[i]
            i += 1
    arr[i], arr[r] = arr[r], arr[i]
    return i

def quick_select(arr, l, r, k):
    if (k > 0 and k <= r - l + 1):
        index = partition(arr, l, r)

        if (index - l == k - 1):
            return arr[index]

        if (index - l > k - 1):
            return quick_select(arr, l, index - 1, k)

        return quick_select(arr, index + 1, r, k - index + l - 1)
        
    return None

num_list = df['numbers'].tolist()
# Looking for the 3rd smallest element
k_value = 3
kth_element = quick_select(num_list, 0, len(num_list) - 1, k_value)
result = kth_element
""",
        "full_explanation": r"""
#### 1. Lomuto Partition Helper: `partition`

**`def partition(arr, l, r):`**
- `def` — Python keyword declaring the in-place Lomuto partition helper.
- `partition` — descriptive function name encapsulating pivot placement for a subrange of `arr`.
- `(arr, l, r)` — parameters taking the list `arr`, inclusive left boundary `l`, and inclusive right boundary `r`; `:` opens the body.

**`x = arr[r]`**
- `x = arr[r]` — selects the rightmost element of the active subarray `arr[l..r]` as the pivot value `x`.

**`i = l`**
- `i = l` — initializes the boundary pointer `i` to the start of the active window; every element strictly before `i` (`arr[l..i-1]`) will hold values `<= x`.

**`for j in range(l, r):`**
- `for` / `in` — scans every element in `arr[l..r-1]`, stopping right before the pivot slot `r`.
- `j` — scanner index evaluating each candidate element against pivot `x`; `:` opens the loop body.

**`if arr[j] <= x:`**
- `if` — conditional test deciding whether `arr[j]` belongs in the left (`<= pivot`) partition.
- `arr[j] <= x` — includes elements smaller than or equal to the pivot in the left partition; `:` opens the swap block.

**`arr[i], arr[j] = arr[j], arr[i]`**
- `arr[i], arr[j] = arr[j], arr[i]` — simultaneous tuple-unpacking swap moving the qualifying element `arr[j]` into the next available left-partition slot at index `i`.

**`i += 1`**
- `i += 1` — expands the `<= x` region by advancing the partition boundary one slot to the right.

**`arr[i], arr[r] = arr[r], arr[i]`**
- `arr[i], arr[r] = arr[r], arr[i]` — places the pivot `arr[r]` directly into its final sorted slot `i`, ensuring all elements in `arr[l..i-1]` are `<= x` and all elements in `arr[i+1..r]` are `> x`.

**`return i`**
- `return i` — returns the pivot's final index inside `arr` so `quick_select` knows its exact rank within the current subarray.

#### 2. Single-Branch Selection: `quick_select`

**`def quick_select(arr, l, r, k):`**
- `def` — declares the recursive K-th smallest selection function.
- `(arr, l, r, k)` — accepts the list `arr`, inclusive search bounds `l` and `r`, and 1-based target rank `k` relative to the subarray `arr[l..r]`; `:` opens the body.

**`if (k > 0 and k <= r - l + 1):`**
- `if` — bounds guard verifying that `k` is a valid 1-based rank for the current window size `r - l + 1`.
- `k > 0 and k <= r - l + 1` — prevents out-of-range recursion if a caller passes `k = 0`, negative `k`, or `k` larger than the subarray length; `:` opens the selection logic.

**`index = partition(arr, l, r)`**
- `partition(arr, l, r)` — rearranges `arr[l..r]` around its pivot and returns the pivot's absolute index `index`.
- `index =` — stores that pivot index so its 0-based offset inside `arr[l..r]` can be computed as `index - l`.

**`if (index - l == k - 1):`**
- `if` — base-case check testing whether the pivot landed on the exact target rank.
- `index - l == k - 1` — converts both sides to 0-based positions relative to `l` (since `k` is 1-based, the `k`-th smallest element sits at relative offset `k - 1`); `:` opens the return branch.

**`return arr[index]`**
- `return arr[index]` — immediately returns the exact K-th smallest integer without sorting the rest of the array.

**`if (index - l > k - 1):`**
- `if` — checks whether the pivot's relative rank is strictly greater than the target rank `k - 1`, meaning the target must lie strictly to the left of `index`; `:` opens the left-recursion branch.

**`return quick_select(arr, l, index - 1, k)`**
- `quick_select(arr, l, index - 1, k)` — discards the entire right half (`arr[index..r]`) and recurses only into `arr[l..index-1]`; `k` stays unchanged because we did not discard any elements smaller than the target.
- `return` — propagates the found integer back up the call stack.

**`return quick_select(arr, index + 1, r, k - index + l - 1)`**
- `quick_select(arr, index + 1, r, ...)` — executes when `index - l < k - 1`, discarding the left partition plus the pivot (`index - l + 1` elements total) and searching only `arr[index+1..r]`.
- `k - index + l - 1` — algebraically equals `k - (index - l + 1)`, adjusting the 1-based target rank `k` by subtracting the exact count of smaller-or-equal elements discarded to the left; `return` bubbles up the result.

**`return None`**
- `return None` — fallback executed only when the initial `k` bounds guard fails (`k <= 0` or `k > r - l + 1`), returning `None` cleanly instead of crashing.

#### 3. DataFrame Extraction & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — extracts the `'numbers'` Series from DataFrame `df`.
- `.tolist()` — converts the Series into a native Python `list` (`[7, 10, 4, 3, 20, 15]`).
- `num_list =` — binds the unsorted list.

**`k_value = 3`**
- `k_value = 3` — sets the 1-based target rank to `3` (the 3rd smallest element).

**`kth_element = quick_select(num_list, 0, len(num_list) - 1, k_value)`**
- `0` and `len(num_list) - 1` — initial inclusive left (`0`) and right (`5`) indices spanning the full list.
- `quick_select(...)` — invokes Quick Select with `k = 3` and returns the target integer.
- `kth_element =` — stores the returned integer.

**`result = kth_element`**
- `result =` — assigns the exact integer to `result`, matching the exercise contract.

#### Putting It Together
Starting with `num_list = [7, 10, 4, 3, 20, 15]`, `l = 0`, `r = 5`, and `k = 3`:
- **Call 1 (`l=0, r=5, k=3`):** `partition` picks pivot `x = 15`, keeping `7, 10, 4, 3` on the left and swapping `15` into `index = 4` -> `[7, 10, 4, 3, 15, 20]`. Because `index - l (4) > k - 1 (2)`, it discards `[15, 20]` and recurses left with `(l=0, r=3, k=3)`.
- **Call 2 (`l=0, r=3, k=3`):** `partition` picks pivot `x = 3`, finds zero elements `<= 3`, and swaps `3` to `index = 0` -> `[3, 10, 4, 7, 15, 20]`. Since `0 < 2`, it discards `3` (`1` element) and recurses right with `(l=1, r=3, k = 3 - 0 + 0 - 1 = 2)`.
- **Call 3 (`l=1, r=3, k=2`):** `partition` picks pivot `x = 7`, swaps `4` ahead of `10`, and places `7` at `index = 2` -> `[3, 4, 7, 10, 15, 20]`. Now `index - l (2 - 1 = 1) == k - 1 (2 - 1 = 1)`, so it returns `arr[2] = 7` as `result` without ever sorting the entire array.
""",
        "deep_dive": "Quick Select relies on Lomuto partition scheme. It is extremely useful in big data for finding medians and percentiles because we only do work on ONE side of the pivot, dropping our average time complexity down to O(N) instead of O(N log N) sorting.",
        "big_o_explanation": "**Time Complexity:** `O(N)` average, `O(N^2)` worst case.\n**Space Complexity:** `O(log N)` average.\n\n**Explanation:** Quick Select optimizes finding the K-th element compared to a naive `O(N log N)` full sort by only recursing into the partition that contains the target index. It partitions the array using a pivot in `O(N)` time. On average, the partition splits the data in half, leading to a recurrence relation of `T(N) = T(N/2) + O(N)`, which resolves to `O(N)` average time. Space complexity is `O(log N)` due to the recursive call stack on average."
    }
