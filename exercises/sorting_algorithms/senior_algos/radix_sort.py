import pandas as pd

def get_exercise():
    return {
        "levels": ['senior'],
        "tags": ['algorithms', 'sorting', 'python'],
        "title": "Radix Sort (1/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Radix Sort algorithm for positive integers. You are given a DataFrame with a single column 'numbers'. Sort the numbers in ascending order and return the result as a list.",
        "data": pd.DataFrame({"numbers": [170, 45, 75, 90, 802, 24, 2, 66]}),
        "allowed_modes": ["Python"],
        "hint_python": "Sort the elements digit by digit, starting from the least significant digit to the most significant digit, typically using counting sort as a subroutine.",
        "solution_python": """def counting_sort(arr, exp1):
    n = len(arr)
    output = [0] * (n)
    count = [0] * (10)
    
    for i in range(0, n):
        index = arr[i] // exp1
        count[index % 10] += 1
        
    for i in range(1, 10):
        count[i] += count[i - 1]
        
    i = n - 1
    while i >= 0:
        index = arr[i] // exp1
        output[count[index % 10] - 1] = arr[i]
        count[index % 10] -= 1
        i -= 1
        
    for i in range(0, len(arr)):
        arr[i] = output[i]

def radix_sort(arr):
    if not arr:
        return arr
    max1 = max(arr)
    exp = 1
    while max1 / exp >= 1:
        counting_sort(arr, exp)
        exp *= 10
    return arr

num_list = df['numbers'].tolist()
sorted_list = radix_sort(num_list)
result = sorted_list
""",
        "deep_dive": "Radix sort is a non-comparative integer sorting algorithm with O(d * (n + k)) time complexity. It can be faster than O(n log n) comparison sorts for large inputs with relatively few digits.",
        "big_o_explanation": "**Time Complexity:** `O(d * (N + b))`.\n**Space Complexity:** `O(N + b)` (where `d` is max digits, `b` is base 10).\n\n**Explanation:** Radix Sort is a non-comparative algorithm that processes numbers digit by digit. Instead of direct element comparisons (bounded at `O(N log N)`), it uses a stable subroutine like Counting Sort for each of the `d` digits, taking `O(N + b)` time per pass. This provides linear-comparable `O(N)` time when `d` is small, optimizing performance for large datasets of numbers. It requires `O(N + b)` space for output and count arrays.",
        "full_explanation": r"""#### 1. Stable Digit Subroutine: `counting_sort`

**`def counting_sort(arr, exp1):`**
- `def` — Python keyword declaring the stable Counting Sort subroutine called once per decimal digit position.
- `counting_sort` — sorts `arr` stably by a single base-10 digit without disrupting the ordering established by lower digits.
- `(arr, exp1)` — `arr` is the list updated in place; `exp1` is the current power of 10 (`1`, `10`, `100`, ...) identifying which digit place is being sorted.

**`n = len(arr)`**
- `len(arr)` — caches the number of elements so array sizing and forward/backward loops share a single length lookup.

**`output = [0] * (n)`**
- `[0] * (n)` — pre-allocates a temporary staging list of length `n` filled with `0`s so elements can be written directly into their exact final indices for this pass without mutating `arr` mid-read.

**`count = [0] * (10)`**
- `[0] * (10)` — creates a 10-element frequency table indexed `0` through `9`, one counter for each possible base-10 digit.

**`for i in range(0, n):`**
- `for i in range(0, n)` — scans every index `0` through `n - 1` of `arr` to tally digit frequencies.

**`index = arr[i] // exp1`**
- `//` — floor division shifts the target decimal digit of `arr[i]` down into the ones position (e.g., `170 // 10 == 17`).
- `index` — holds the shifted integer quotient ready for base-10 extraction.

**`count[index % 10] += 1`**
- `index % 10` — isolates the single least-significant digit (`0`–`9`) of `index`, which is the exact digit at place `exp1` in `arr[i]`.
- `count[...] += 1` — increments the frequency bucket for that digit.

**`for i in range(1, 10):`**
- `range(1, 10)` — loops over digits `1` through `9` (skipping `0`, whose cumulative count is already its own frequency).

**`count[i] += count[i - 1]`**
- Prefix-sum accumulation — converts raw digit frequencies into 1-based ending positions in `output`: after this loop, `count[d]` equals the total number of elements whose current digit is `<= d`.

**`i = n - 1`**
- `n - 1` — initializes the placement cursor at the very last element of `arr`.

**`while i >= 0:`**
- Backward traversal (`n - 1` down to `0`) — critical for **stability**: because `count[d]` points to the *rightmost* open slot for digit `d`, walking right-to-left preserves the relative order of elements sharing the same digit from earlier passes.

**`index = arr[i] // exp1`**
- Re-computes the shifted quotient for `arr[i]` so its digit at place `exp1` can be extracted again during placement.

**`output[count[index % 10] - 1] = arr[i]`**
- `count[index % 10] - 1` — converts the 1-based cumulative count into a 0-based target slot in `output`.
- `output[...] = arr[i]` — copies the full integer `arr[i]` into its stably sorted position for this digit pass.

**`count[index % 10] -= 1`**
- `-= 1` — decrements the slot pointer for that digit so the next earlier element sharing the same digit is placed immediately to the left.

**`i -= 1`**
- `-= 1` — moves the backward cursor one index toward `0` to advance the `while` loop toward termination.

**`for i in range(0, len(arr)):`**
- `for i in range(0, len(arr))` — iterates across all indices of `arr` to commit this pass's results.

**`arr[i] = output[i]`**
- Overwrites `arr` element-by-element with `output` in place so the next higher-digit pass reads the updated ordering.

#### 2. Driver Function: `radix_sort`

**`def radix_sort(arr):`**
- `def radix_sort(arr):` — declares the Least-Significant-Digit (LSD) Radix Sort orchestrator taking non-negative integer list `arr`.

**`if not arr:`**
- `if not arr` — guard clause catching an empty list before calling `max(arr)` (which would raise `ValueError: max() arg is an empty sequence`).

**`return arr`**
- `return arr` — immediately returns the empty list safely.

**`max1 = max(arr)`**
- `max(arr)` — finds the largest integer in `arr`; its number of decimal digits determines the exact number of `counting_sort` passes required.

**`exp = 1`**
- `exp = 1` — starts at the ones place (`10^0 = 1`) and advances through tens (`10`), hundreds (`100`), and higher powers of 10 on each pass.

**`while max1 / exp >= 1:`**
- `max1 / exp >= 1` — continues looping as long as `max1` still has at least one non-zero digit at or above place `exp` (stops once `exp` exceeds `max1`).

**`counting_sort(arr, exp)`**
- Invokes the stable digit sort on `arr` for the current place value `exp`, sorting `arr` by all digits processed up to and including `exp`.

**`exp *= 10`**
- `*= 10` — multiplies `exp` by `10` to shift focus to the next more significant decimal digit.

**`return arr`**
- `return arr` — returns the fully sorted list after the most significant digit pass completes.

#### 3. Execution & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers'].tolist()` — extracts the `'numbers'` column from DataFrame `df` into a plain Python list of integers.

**`sorted_list = radix_sort(num_list)`**
- `radix_sort(num_list)` — runs LSD Radix Sort on `num_list` and binds the sorted result to `sorted_list`.

**`result = sorted_list`**
- `result` — assigns the final ascending integer list to `result` for evaluation.

#### Putting It Together
From `df['numbers'].tolist()`, `num_list` is `[170, 45, 75, 90, 802, 24, 2, 66]` and `max1` is `802`, requiring 3 passes (`exp = 1, 10, 100`). Pass 1 (`exp = 1`, ones digit) stably groups numbers into `[170, 90, 802, 2, 24, 45, 75, 66]`, keeping `170` before `90`, `802` before `2`, and `45` before `75`. Pass 2 (`exp = 10`, tens digit) stably orders them into `[802, 2, 24, 45, 66, 170, 75, 90]`. Pass 3 (`exp = 100`, hundreds digit) places all `0`-hundreds values in their already-sorted tens/ones order (`2, 24, 45, 66, 75, 90`), followed by `170` (`1`) and `802` (`8`). When `exp` becomes `1000`, `802 / 1000 < 1` ends the loop and returns `[2, 24, 45, 66, 75, 90, 170, 802]` as `result`.
"""
    }
