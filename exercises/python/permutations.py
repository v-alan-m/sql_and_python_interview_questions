import pandas as pd

def get_exercise():
    return {
        "levels": ['mid', 'senior'],
        "tags": ['python', 'pandas', 'strings', 'sets', 'recursion', 'arrays'],
        "title": "Permutations",
        "subtitle": "Recursion, Loops, Arrays / Lists, Sets",
        "description": "Given a string, print or return a list of all its valid permutations. You can assume all characters in the string are unique.",
        "data": pd.DataFrame({
            "string": ["abc", "ab", "a"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "You can use recursion. The base case is when the string is length 1. Otherwise, for each character in the string, extract it and recursively find permutations of the remaining characters, then prepend the extracted character. Alternatively, use `itertools.permutations`.",
        "hint_sql": "Not applicable",
        "solution_python": """
import itertools

def get_permutations(s):
    # Using itertools logic (Optimal for Python)
    # permutations returns tuples of characters, so we join them
    perms = itertools.permutations(s)
    return ["".join(p) for p in perms]

    # Recursive approach (good to know for interviews):
    # if len(s) <= 1:
    #     return [s]
    # result = []
    # for i, char in enumerate(s):
    #     remaining = s[:i] + s[i+1:]
    #     for p in get_permutations(remaining):
    #         result.append(char + p)
    # return result

df["permutations"] = df["string"].apply(get_permutations)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "Generating permutations is computationally heavy. For a string of length N, there are N! (N factorial) permutations. Therefore, both the time and space complexity are O(N * N!), as we must generate N! combinations and each combination takes O(N) space. `itertools.permutations` is implemented in C and is significantly faster than purely manual recursive approaches in Python.",
        "big_o_explanation": "Time Complexity: O(N * N!) where N is the length of the string. There are N! permutations, and creating each permutation (joining the characters) takes O(N) time. Space Complexity: O(N * N!) to store all the generated permutations in the final list. Using Python's built-in `itertools.permutations` is highly optimized in C and avoids the overhead of manual recursion.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Unique Characters",
                "scenario": "Implement a function to return a list of all valid permutations of a string. You can assume all characters in the string are unique, and you should output the permutations in a deterministic (sorted) order. Using built-in combinations libraries is allowed for this first step.",
                "hint": "You can use `itertools.permutations`. Alternatively, you can use recursion by picking one character at a time and permuting the remainder of the string.",
                "data": pd.DataFrame({
                    "string": ["abc", "ab", "a"]
                }),
                "evaluation_criteria": [
                    "Understanding of combinatorial generation.",
                    "Correct use of standard library tools or recursive approach.",
                    "Correct formatting of the output (list of strings)."
                ],
                "solution_code": """\
import itertools

def get_permutations(s):
    # Using standard library
    perms = itertools.permutations(s)
    # Join the tuples and sort to ensure deterministic deterministic order
    return sorted(["".join(p) for p in perms])

df["permutations"] = df["string"].apply(get_permutations)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "ab", "a"],
                    "permutations": [
                        ['abc', 'acb', 'bac', 'bca', 'cab', 'cba'],
                        ['ab', 'ba'],
                        ['a']
                    ]
                }),
                "big_o_explanation": "Time Complexity: O(N * N!) to generate and join all permutations, plus O((N!) log(N!)) to sort them lexicographically. Space Complexity: O(N * N!) to store the resulting list of strings. Providing a deterministic (sorted) output increases the time complexity but does not increase the overall space bound.",
                "full_explanation": r"""#### 1. Imports

**`import itertools`**
- `import` — Python statement that loads a standard-library module into the current namespace.
- `itertools` — Python's built-in iterator building-blocks module implemented in C; exposes `itertools.permutations()` so we can generate every character ordering without writing manual recursive backtracking.

#### 2. Permutation Generator Function: `get_permutations`

**`def get_permutations(s):`**
- `def` — keyword declaring a reusable function applied to each row of the DataFrame.
- `get_permutations` — snake_case function name describing its contract: return all sorted string permutations of a single input string.
- `(s)` — parameter receiving one string value from `df["string"]` (such as `"abc"`), whose characters are assumed unique in this stage; `:` opens the indented function body.

**`perms = itertools.permutations(s)`**
- `perms` — local variable bound to the lazy iterator object returned by `itertools.permutations(s)`.
- `=` — binds the iterator reference without materializing all `N!` tuples upfront.
- `itertools.permutations(s)` — iterates over every `len(s)`-length ordering of the characters in `s`, yielding each permutation as a tuple of single-character strings (for example, `('a', 'b', 'c')`, `('a', 'c', 'b')`).

**`return sorted(["".join(p) for p in perms])`**
- `return` — exits `get_permutations` and hands the finalized list of strings back to the caller (`.apply()`).
- `sorted(...)` — built-in function that sorts the generated permutation strings in ascending lexicographical order so the output is deterministic regardless of the input character order.
- `["".join(p) for p in perms]` — list comprehension iterating over every character tuple `p` yielded by `perms`.
  - `""` — empty string delimiter ensuring characters are concatenated directly with no spaces or separators between them.
  - `.join(p)` — merges the tuple of characters `p` (such as `('b', 'a', 'c')`) into a single Python `str` (`"bac"`).
  - `for p in perms` — consumes the lazy `itertools.permutations` iterator one tuple at a time.

#### 3. DataFrame Application & Result Assembly

**`df["permutations"] = df["string"].apply(get_permutations)`**
- `df["permutations"]` — creates (or overwrites) the `"permutations"` column on `df` to store the list of permutation strings for each input row.
- `=` — assigns the newly computed pandas `Series` into that column.
- `df["string"]` — selects the source `Series` holding the raw input strings (`"abc"`, `"ab"`, `"a"`).
- `.apply(get_permutations)` — invokes `get_permutations(s)` once per element in `df["string"]`, collecting each returned `list[str]` into the corresponding row of the new column.

**`result = df`**
- `result` — output variable expected by the grading harness.
- `=` — binds `result` to the updated DataFrame `df` now containing both `"string"` and `"permutations"` columns.

#### Putting It Together
Each string in `df["string"]` is passed into `get_permutations()`. For `"abc"`, `itertools.permutations("abc")` yields 6 character tuples, `["".join(p) for p in perms]` joins them into strings, and `sorted(...)` guarantees `['abc', 'acb', 'bac', 'bca', 'cab', 'cba']`. For `"ab"`, it returns `['ab', 'ba']`, and for the single-character `"a"`, it returns `['a']`. Pandas stores these lists in `df["permutations"]` and assigns the completed DataFrame to `result`.""",
                "follow_up_probes": [
                    "Time Complexity: What is the time and space complexity of generating all permutations?",
                    "Alternative approach: If `itertools` was not available, how would you implement this recursively?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Duplicate Characters",
                "scenario": "Now assume the input string can contain duplicate characters (e.g., 'aba'). Your function should still return all **unique** permutations of the string, sorted alphabetically.",
                "hint": "Generating permutations for a string with identical characters will produce duplicates. Consider using a `set` to collect the permutations before returning them as a sorted list.",
                "data": pd.DataFrame({
                    "string": ["abc", "aba", "aa"]
                }),
                "evaluation_criteria": [
                    "Ability to handle state across iterations/recursions.",
                    "Knowledge of Data Structures (using Sets for fast deduplication).",
                    "Edge case handling for fully identical strings (like 'aa')."
                ],
                "solution_code": """\
import itertools

def get_permutations(s):
    # Use a set comprehension to automatically deduplicate
    perms = set(["".join(p) for p in itertools.permutations(s)])
    return sorted(list(perms))

df["permutations"] = df["string"].apply(get_permutations)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "aba", "aa"],
                    "permutations": [
                        ['abc', 'acb', 'bac', 'bca', 'cab', 'cba'],
                        ['aab', 'aba', 'baa'],
                        ['aa']
                    ]
                }),
                "big_o_explanation": "Time Complexity: O(N * N!) to generate all permutations, even the duplicate ones. Sorting the unique permutations takes time proportional to the number of unique variations. Space Complexity: O(N * N!) because `itertools.permutations` still generates all combinations in memory, and the `set` stores the unique ones. Generating duplicates and filtering them is computationally wasteful compared to a backtracking algorithm that skips duplicates at generation time.",
                "full_explanation": r"""#### 1. Imports

**`import itertools`**
- `import` — Python statement loading a standard-library module into the module scope.
- `itertools` — C-backed iterator utility module providing `itertools.permutations()`, which produces all positional arrangements of an iterable's elements.

#### 2. Deduplicating Permutation Function: `get_permutations`

**`def get_permutations(s):`**
- `def` — keyword defining a function to compute unique sorted permutations for one string.
- `get_permutations` — function identifier invoked row-by-row via pandas `.apply()`.
- `(s)` — single input string parameter that may now contain repeated characters (such as `"aba"` or `"aa"`); `:` begins the function body.

**`perms = set(["".join(p) for p in itertools.permutations(s)])`**
- `perms` — local variable storing the deduplicated `set` of permutation strings.
- `=` — assigns the constructed set to `perms`.
- `set(...)` — built-in hash-set constructor that eliminates duplicate strings in average O(1) lookup per insertion; critical because `itertools.permutations` treats characters by position rather than value, so identical letters produce duplicate strings.
- `["".join(p) for p in itertools.permutations(s)]` — inner list comprehension converting every generated character tuple into a joined string before deduplication.
  - `itertools.permutations(s)` — yields all `len(s)!` positional tuples of `s` (including visually identical permutations whenever characters repeat).
  - `"".join(p)` — concatenates each character tuple `p` using the empty string `""` separator into a full permutation string.
  - `for p in ...` — iterates across all generated tuples from `itertools.permutations(s)`.

**`return sorted(list(perms))`**
- `return` — exits `get_permutations` with the final alphabetically ordered list of unique permutations.
- `sorted(...)` — sorts the unique permutation strings lexicographically so the output order is deterministic rather than depending on hash-set iteration order.
- `list(perms)` — explicitly converts the unordered `set` into a `list` prior to sorting (making the conversion from set to sequence explicit, while `sorted(...)` returns a new sorted `list`).

#### 3. DataFrame Application & Result Assembly

**`df["permutations"] = df["string"].apply(get_permutations)`**
- `df["permutations"]` — target column added to `df` to hold each row's unique sorted permutation list.
- `=` — writes the `Series` returned by `.apply()` into `df["permutations"]`.
- `df["string"]` — selects the input column containing `"abc"`, `"aba"`, and `"aa"`.
- `.apply(get_permutations)` — calls `get_permutations(s)` on each string element in `df["string"]` and aligns the returned lists by row index.

**`result = df`**
- `result` — final variable read by the evaluator.
- `=` — binds `result` to the mutated DataFrame `df` containing both `"string"` and `"permutations"`.

#### Putting It Together
Each row of `df["string"]` flows through `get_permutations()`. For `"abc"`, all 6 joined strings are unique, yielding `['abc', 'acb', 'bac', 'bca', 'cab', 'cba']`. For `"aba"`, `itertools.permutations("aba")` produces 6 positional tuples (`'aba'`, `'aab'`, `'baa'`, `'baa'`, `'aab'`, `'aba'`), `set(...)` collapses duplicates down to 3 unique strings, and `sorted(list(perms))` returns `['aab', 'aba', 'baa']`. For `"aa"`, both raw `'aa'` strings collapse into `['aa']`. These lists populate `df["permutations"]` and are assigned to `result`.""",
                "follow_up_probes": [
                    "Optimisation: Removing duplicates using a set works, but it generates all N! permutations first. How could you avoid generating the duplicates entirely during the recursive step?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Filtering Adjacent Characters",
                "scenario": "Let's add a custom constraint. We only want to keep permutations where **no two adjacent characters are identical**. Filter the unique permutations to remove any that have identical characters sitting next to each other.",
                "hint": "After generating your unique permutations, iterate through the list. For each permutation, loop through its characters and check if `p[i] == p[i+1]`. Only keep those where this is never true.",
                "data": pd.DataFrame({
                    "string": ["abc", "aba", "aa", "mmo"]
                }),
                "evaluation_criteria": [
                    "Conditional iteration patterns (looping and evaluating rules over strings).",
                    "Correct boolean flag usage / early stopping when an adjacent duplicate is found."
                ],
                "solution_code": """\
import itertools

def get_permutations(s):
    perms = set(["".join(p) for p in itertools.permutations(s)])
    
    valid_perms = []
    for p in sorted(list(perms)):
        has_adjacent = False
        for i in range(len(p) - 1):
            if p[i] == p[i+1]:
                has_adjacent = True
                break
        
        if not has_adjacent:
            valid_perms.append(p)
            
    return valid_perms

df["permutations"] = df["string"].apply(get_permutations)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["abc", "aba", "aa", "mmo"],
                    "permutations": [
                        ['abc', 'acb', 'bac', 'bca', 'cab', 'cba'],
                        ['aba'],
                        [],
                        ['mom']
                    ]
                }),
                "big_o_explanation": "Time Complexity: O(N * N!) to generate and deduplicate permutations, plus an O(N) check per unique permutation to filter out adjacent identical characters. Space Complexity: O(N * N!) for initially storing all combinations before filtering. The naive 'generate then filter' approach is easy to write but highly inefficient; a backtracking algorithm that never generating invalid branches (early pruning) would be far more optimal.",
                "full_explanation": r"""#### 1. Imports

**`import itertools`**
- `import` — Python keyword importing a standard-library module.
- `itertools` — standard module supplying `itertools.permutations()`, which enumerates all positional character orderings of the input string.

#### 2. Permutation Generation & Adjacency Filtering: `get_permutations`

**`def get_permutations(s):`**
- `def` — keyword defining the per-row transformation function.
- `get_permutations` — function name representing the two-step workflow: generate unique permutations, then keep only those without adjacent duplicate characters.
- `(s)` — input string parameter (such as `"aba"`, `"aa"`, or `"mmo"`); `:` opens the function block.

**`perms = set(["".join(p) for p in itertools.permutations(s)])`**
- `perms` — local variable storing the deduplicated `set` of all distinct permutation strings for `s`.
- `=` — binds the resulting set to `perms`.
- `set(...)` — removes identical strings produced when `s` contains repeated characters so each distinct permutation is evaluated only once.
- `["".join(p) for p in itertools.permutations(s)]` — list comprehension joining every character tuple yielded by `itertools.permutations(s)` with `""` into a complete string.

**`valid_perms = []`**
- `valid_perms` — accumulator list initialized to hold only permutations that satisfy the no-adjacent-duplicates constraint.
- `=` — binds `valid_perms` to an empty list literal `[]`; if every permutation fails the filter (as with `"aa"`), returning `valid_perms` naturally yields `[]`.

**`for p in sorted(list(perms)):`**
- `for ... in` — outer loop iterating through each candidate permutation string `p`.
- `sorted(list(perms))` — converts the `set` into a `list` and sorts it lexicographically before filtering, guaranteeing that surviving items appended to `valid_perms` remain in deterministic alphabetical order.
- `:` — opens the loop body that inspects one permutation `p` at a time.

**`has_adjacent = False`**
- `has_adjacent` — boolean flag reset on every outer iteration, assuming optimistically that `p` has no matching neighbors until proven otherwise.
- `=` — assigns the boolean literal `False` to `has_adjacent`.

**`for i in range(len(p) - 1):`**
- `for i in` — inner index loop scanning every neighboring character pair `(p[i], p[i+1])` inside `p`.
- `range(len(p) - 1)` — stops at `len(p) - 2` (exclusive upper bound `len(p) - 1`) so that `p[i+1]` never raises an `IndexError` on the last character; for a 1-character string, `range(0)` executes zero times and keeps `has_adjacent` as `False`.

**`if p[i] == p[i+1]:`**
- `if` — conditional predicate checking whether two consecutive characters violate the adjacency constraint.
- `p[i] == p[i+1]` — compares the character at index `i` with its immediate right neighbor at index `i + 1` using value equality (`==`).

**`has_adjacent = True`**
- `has_adjacent = True` — flips the boolean flag to record that `p` contains at least one identical adjacent pair and must be excluded.

**`break`**
- `break` — immediately terminates the inner `for i` loop on the first violation; once one adjacent pair is found, scanning the remainder of `p` cannot change its rejection status.

**`if not has_adjacent:`**
- `if not` — guard evaluated after the inner loop finishes (or breaks early), checking that the flag remained `False`.
- `has_adjacent` — boolean state indicating whether any adjacent duplicate was detected; `not has_adjacent` is `True` only for valid permutations.

**`valid_perms.append(p)`**
- `valid_perms.append(p)` — appends the verified permutation `p` to the end of `valid_perms`, preserving the alphabetical order established by `sorted(list(perms))`.

**`return valid_perms`**
- `return` — exits `get_permutations` and returns the filtered list of valid permutations for `s`.

#### 3. DataFrame Application & Result Assembly

**`df["permutations"] = df["string"].apply(get_permutations)`**
- `df["permutations"]` — creates the output column storing each row's filtered list of valid permutations.
- `=` — assigns the transformed `Series` onto `df`.
- `df["string"].apply(get_permutations)` — runs `get_permutations(s)` for each string in `df["string"]` (`"abc"`, `"aba"`, `"aa"`, `"mmo"`).

**`result = df`**
- `result` — final DataFrame variable checked against `expected_output`.
- `=` — binds `result` to `df` with both `"string"` and `"permutations"` columns.

#### Putting It Together
Each string in `df["string"]` enters `get_permutations()`. For `"abc"`, all 6 unique sorted permutations have no adjacent identical letters, so all 6 survive. For `"aba"`, the sorted unique set is `['aab', 'aba', 'baa']`: `'aab'` fails at `i=0` (`'a' == 'a'`), `'baa'` fails at `i=1` (`'a' == 'a'`), and only `['aba']` is appended. For `"aa"`, the sole unique permutation `'aa'` trips `has_adjacent = True` and yields `[]`. For `"mmo"`, `'mmo'` and `'omm'` fail on `'m' == 'm'`, leaving `['mom']`. The resulting lists populate `df["permutations"]` and `result` receives `df`.""",
                "follow_up_probes": [
                    "Regex Alternative: How could you solve the adjacency check using regular expressions instead of a loop?",
                    "Early Pruning: Instead of generating and then filtering, how could you integrate this condition directly into your recursive backtracking function?"
                ]
            }
        ]
    }
