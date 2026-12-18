import pandas as pd

def get_exercise():
    return {
        "levels": ['senior'],
        "tags": ['algorithms', 'sorting', 'python'],
        "title": "Bucket Sort (1/10)",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Implement the Bucket Sort algorithm for floating point numbers in range [0, 1). You are given a DataFrame with a single column 'numbers'. Sort the numbers in ascending order and return the result as a list.",
        "data": pd.DataFrame({"numbers": [0.897, 0.565, 0.656, 0.1234, 0.665, 0.3434]}),
        "allowed_modes": ["Python"],
        "hint_python": "Distribute elements into a number of buckets. Sort these buckets individually, and then concatenate the sorted buckets.",
        "solution_python": """def bucket_sort(arr):
    if len(arr) == 0:
        return arr
        
    bucket = []
    slot_num = 10 
    for i in range(slot_num):
        bucket.append([])
        
    for j in arr:
        index_b = int(slot_num * j)
        # edge case if j == 1
        if index_b == slot_num:
             index_b -= 1
        bucket[index_b].append(j)
        
    for i in range(slot_num):
        bucket[i] = sorted(bucket[i])
        
    k = 0
    for i in range(slot_num):
        for j in range(len(bucket[i])):
            arr[k] = bucket[i][j]
            k += 1
    return arr

num_list = df['numbers'].tolist()
sorted_list = bucket_sort(num_list)
result = sorted_list
""",
        "deep_dive": "Bucket sort works best when elements are uniformly distributed over a range. Its average time complexity is O(n + k), making it very efficient for specific data distributions.",
        "big_o_explanation": "**Time Complexity:** `O(N + K)` average, `O(N^2)` worst case.\n**Space Complexity:** `O(N + K)`.\n\n**Explanation:** Bucket Sort achieves average `O(N + K)` time complexity by distributing `N` elements into `K` buckets. Assumed uniform distribution results in a constant number of items per bucket, making the individual bucket sorting step take `O(1)` time each. This is a massive optimization over `O(N log N)` algorithms specifically for uniformly distributed floating-point numbers. Space complexity is `O(N + K)` due to the supplemental bucket arrays storing all elements.",
        "full_explanation": r"""#### 1. Function Definition & Empty-Input Guard

**`def bucket_sort(arr):`**
- `def` — Python keyword declaring a reusable function.
- `bucket_sort` — function name implementing the scatter-sort-gather Bucket Sort routine.
- `(arr)` — single parameter accepting a mutable list of floats in `[0, 1)`; `:` begins the indented function body.

**`if len(arr) == 0:`**
- `if` — conditional guard preventing unnecessary bucket allocation on an empty input list.
- `len(arr) == 0` — checks whether `arr` contains zero elements before attempting indexing or scattering.

**`return arr`**
- `return` — exits `bucket_sort` immediately.
- `arr` — returns the empty list unchanged so callers always receive a valid list.

#### 2. Bucket Initialization

**`bucket = []`**
- `bucket` — outer list that will hold `slot_num` independent sub-lists (one per value range interval).
- `[]` — initializes `bucket` as empty before populating sub-lists dynamically.

**`slot_num = 10`**
- `slot_num` — configures the total number of buckets (`10`), partitioning `[0, 1)` into equal tenth-wide intervals (`[0.0, 0.1)`, `[0.1, 0.2)`, ..., `[0.9, 1.0)`).
- `10` — integer constant reused for allocation, index scaling, sorting, and gathering so every phase agrees on the exact bucket count.

**`for i in range(slot_num):`**
- `for i in` — loop iterating `slot_num` times (`i` takes values `0` through `9`).
- `range(slot_num)` — lazy integer sequence generating `10` iterations without building an intermediate index list.

**`bucket.append([])`**
- `.append([])` — appends a brand-new, independent empty list `[]` at each slot; avoids the common Python pitfall `[[]] * slot_num` where every slot would alias the same list object in memory.

#### 3. Scattering Elements into Buckets

**`for j in arr:`**
- `for j in arr` — iterates directly over every floating-point value `j` in the input list `arr`.

**`index_b = int(slot_num * j)`**
- `slot_num * j` — scales a float in `[0, 1)` up to `[0, 10)` so its integer part corresponds directly to its tenth-wide interval.
- `int(...)` — truncates toward zero, mapping e.g. `0.656` to `6` and `0.1234` to `1`.
- `index_b` — stores the computed target bucket index.

**`if index_b == slot_num:`**
- `if` — defensive boundary guard executed on every scattered element.
- `index_b == slot_num` — catches the edge case where `j == 1.0` (which produces `int(10 * 1.0) == 10`, one past the last valid index `9`) to prevent an `IndexError`.

**`index_b -= 1`**
- `-=` — decrements `index_b` in place from `10` to `9` so a boundary value of `1.0` lands safely in the highest bucket.

**`bucket[index_b].append(j)`**
- `bucket[index_b]` — indexes into the sub-list dedicated to `j`'s numeric range.
- `.append(j)` — places the original float `j` into that bucket in `O(1)` amortized time.

#### 4. Sorting Individual Buckets

**`for i in range(slot_num):`**
- `for i in range(slot_num)` — visits every bucket index `0` through `9` in ascending range order.

**`bucket[i] = sorted(bucket[i])`**
- `sorted(bucket[i])` — returns a newly sorted list of the elements inside bucket `i` using Python's Timsort (which runs near-linearly on tiny buckets).
- `bucket[i] = ...` — replaces the unsorted sub-list at slot `i` with its sorted counterpart.

#### 5. Gathering Sorted Buckets Back into `arr`

**`k = 0`**
- `k` — write cursor tracking the next position in `arr` to overwrite while concatenating buckets.
- `0` — starts overwriting from the beginning of `arr`.

**`for i in range(slot_num):`**
- `for i in range(slot_num)` — iterates buckets from lowest numeric range (`0`) to highest (`9`), guaranteeing global ascending order across buckets.

**`for j in range(len(bucket[i])):`**
- `len(bucket[i])` — determines how many elements landed in bucket `i` (empty buckets yield `range(0)` and are skipped cleanly).
- `for j in range(...)` — steps through each element index inside the already-sorted bucket `i`.

**`arr[k] = bucket[i][j]`**
- `bucket[i][j]` — reads the `j`-th sorted float from bucket `i`.
- `arr[k] = ...` — writes that float into the original `arr` list at position `k`, rebuilding `arr` in sorted order.

**`k += 1`**
- `+= 1` — advances the write cursor by one after each element is placed so the next element fills the following slot without overwriting prior output.

**`return arr`**
- `return arr` — returns the now-sorted `arr` list to the caller.

#### 6. Execution & Result Assembly

**`num_list = df['numbers'].tolist()`**
- `df['numbers']` — selects the `'numbers'` column Series from the input DataFrame `df`.
- `.tolist()` — converts the pandas Series into a plain Python `list` of floats so index assignment inside `bucket_sort` operates directly on native Python lists.
- `num_list` — binds the extracted unsorted list.

**`sorted_list = bucket_sort(num_list)`**
- `bucket_sort(num_list)` — invokes the Bucket Sort function on `num_list` and captures the returned sorted list in `sorted_list`.

**`result = sorted_list`**
- `result` — required output variable read by the exercise evaluator, assigned the final ascending list of floats.

#### Putting It Together
Extracting `df['numbers'].tolist()` produces `[0.897, 0.565, 0.656, 0.1234, 0.665, 0.3434]`. `bucket_sort()` allocates 10 empty sub-lists (`0`–`9`) and scatters each float via `int(10 * j)`: `0.1234` goes to bucket `1`, `0.3434` to bucket `3`, `0.565` to bucket `5`, both `0.656` and `0.665` to bucket `6`, and `0.897` to bucket `8` (remaining buckets stay empty). Each bucket is individually sorted (`bucket[6]` stays `[0.656, 0.665]`), and the nested gather loops copy buckets `0` through `9` sequentially into `arr[0..5]`, returning `[0.1234, 0.3434, 0.565, 0.656, 0.665, 0.897]` as `result`.
"""
    }
