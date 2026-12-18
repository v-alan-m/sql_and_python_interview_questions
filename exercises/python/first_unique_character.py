import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'hash-maps', 'arrays'],
        "title": "First Unique Character",
        "subtitle": "Loops, Arrays / Lists, Hash Maps / Dictionaries",
        "description": "Given a string, find the first non-repeating character in it and return its character. If it doesn't exist, return an empty string or None. Assume the string contains only lowercase English letters.",
        "data": pd.DataFrame({
            "string": ["leetcode", "loveleetcode", "aabb", "z"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "You can use a dictionary or `collections.Counter` to count the frequency of each character in a first pass. In a second pass through the string, return the first character that has a count of 1.",
        "hint_sql": "Not applicable",
        "solution_python": """
from collections import Counter

def first_unique_char(s):
    # Count frequencies of each character
    counts = Counter(s)
    
    # Second pass: find the first one with a count of 1
    for char in s:
        if counts[char] == 1:
            return char
            
    return None

df["first_unique"] = df["string"].apply(first_unique_char)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "This approach uses two passes over the string. The first pass builds the hash map (Counter), taking O(N) time. The second pass checks the characters in order, taking at most O(N) time. Overall time complexity is linear O(N). Space complexity is O(1) because the English alphabet has a fixed limit of 26 characters, meaning the hash map size is bounded.",
        "big_o_explanation": "This approach uses two distinct passes over the string. The first pass builds the frequency map using `O(N) Time`. The second pass checks each character in order, taking at most `O(N) Time`. Overall Time Complexity is linear **O(N)**. Space Complexity is **O(1)** because the English alphabet is strictly limited to 26 characters, so the hash map size never scales infinitely with longer inputs.",
        
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic First Unique",
                "scenario": "Find the first non-repeating character in a string. You can assume all inputs are lowercase and guaranteed to have at least one unique character.",
                "hint": "Count the frequency of each character, then find the first character with a count of 1.",
                "data": pd.DataFrame({"string": ["leetcode", "algorithm", "python code"]}),
                "evaluation_criteria": [
                    "Iterates over characters correctly",
                    "Uses appropriate data structure for frequency counting (like a dict or list)",
                    "Returns the correct character"
                ],
                "solution_code": """\\
from collections import Counter

def first_unique_stage_1(s):
    counts = Counter(s)
    for char in s:
        if counts[char] == 1:
            return char

df["first_unique"] = df["string"].apply(first_unique_stage_1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["leetcode", "algorithm", "python code"],
                    "first_unique": ["l", "a", "p"]
                }),
                "follow_up_probes": [
                    "What is the time and space complexity of your solution?",
                    "Could you do this without importing `Counter`?"
                ],
                "big_o_explanation": "By using two distinct, non-nested passes, the Time Complexity is **O(N) + O(N) = O(N)**. The dict tracking frequencies stores at most 26 key-value pairs regardless of string length N, thus Space Complexity is strictly bounded at **O(1)**.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — targets Python's standard-library `collections` module.
- `import Counter` — imports `Counter`, a dict subclass that builds a complete character-frequency table in one `O(N)` pass.

#### 2. Two-Pass Unique Search: `first_unique_stage_1`

**`def first_unique_stage_1(s):`**
- `def` — declares a reusable Python function.
- `first_unique_stage_1` — descriptive function name for Stage 1's basic unique-character lookup.
- `(s)` — single parameter accepting a lowercase string guaranteed to have at least one unique character; `:` opens the function body.

**`counts = Counter(s)`**
- `Counter(s)` — performs Pass 1 over `s`, mapping every distinct character to its total occurrence count (for example, `"leetcode"` produces `Counter({'l': 1, 'e': 3, 't': 1, 'c': 1, 'o': 1, 'd': 1})`).
- `counts =` — saves that frequency map so Pass 2 can query any character's total frequency in `O(1)` average time.

**`for char in s:`**
- `for char in s:` — performs Pass 2 over `s` from left to right so characters are tested in their exact first-appearance order.

**`if counts[char] == 1:`**
- `counts[char]` — retrieves the global frequency of `char` from the `Counter` hash map in `O(1)` time.
- `== 1` — checks whether `char` appears exactly once across the entire string (not merely once so far).
- `if ...:` — executes the early return only on the very first non-repeating character encountered.

**`return char`**
- `return char` — exits immediately with the first unique character, avoiding unnecessary checks on the rest of the string.

#### 3. DataFrame Application & Result Assembly

**`df["first_unique"] = df["string"].apply(first_unique_stage_1)`**
- `df["first_unique"] =` — assigns the resulting Series of unique characters to a new `"first_unique"` column on `df`.
- `df["string"]` — selects the `"string"` column as a Pandas `Series`.
- `.apply(first_unique_stage_1)` — passes the function object directly (without `()`) so Pandas invokes `first_unique_stage_1(s)` on every string entry in the Series.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result` for grading verification.

#### Putting It Together
For `"leetcode"`, Pass 1 builds `{'l': 1, 'e': 3, 't': 1, 'c': 1, 'o': 1, 'd': 1}`; Pass 2 checks `'l'` first, sees `counts['l'] == 1`, and immediately returns `"l"`. For `"algorithm"`, every letter appears once, so Pass 2 returns `"a"` on the first iteration. For `"python code"`, `'p'` has count `1` and returns `"p"`. Together they populate `df["first_unique"]` as `["l", "a", "p"]` in `result`."""
            },
            {
                "stage_number": 2,
                "title": "No Unique Character Edge Cases",
                "scenario": "Not all strings will have a unique character. Handle cases where every character repeats, or the string is empty. Return `None` in these situations.",
                "hint": "Ensure your loop safely finishes without returning if no character has a count of 1, and add a default return value.",
                "data": pd.DataFrame({"string": ["leetcode", "aabb", "zz", "", "algorithm", "no unique chars here either"]}),
                "evaluation_criteria": [
                    "Correctly returns None for completely repeating strings",
                    "Safely handles empty strings",
                    "Code remains clean without unnecessary nested if-statements"
                ],
                "solution_code": """\\
from collections import Counter

def first_unique_stage_2(s):
    counts = Counter(s)
    for char in s:
        if counts[char] == 1:
            return char
            
    return None

df["first_unique"] = df["string"].apply(first_unique_stage_2)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["leetcode", "aabb", "zz", "", "algorithm", "no unique chars here either"],
                    "first_unique": ["l", None, None, None, "a", "o"]
                }),
                "follow_up_probes": [
                    "How does `Counter` behave with an empty string?",
                    "Is the empty string check strictly necessary, or does the loop handle it naturally?"
                ],
                "big_o_explanation": "Providing a fallback `return None` does not alter the performance bounds. The algorithm safely skips iteration on empty strings and still reliably executes in **O(N) Time** and **O(1) Space** overall.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — accesses Python's built-in `collections` module.
- `import Counter` — imports `Counter` to count every character's total occurrences in a single `O(N)` pass.

#### 2. Edge-Case-Safe Unique Search: `first_unique_stage_2`

**`def first_unique_stage_2(s):`**
- `def` — declares a reusable Python function.
- `first_unique_stage_2` — function name for Stage 2's unique-character lookup handling all-repeating and empty strings.
- `(s)` — parameter accepting any lowercase string, including `""`; `:` begins the function body.

**`counts = Counter(s)`**
- `Counter(s)` — counts character frequencies across `s` in Pass 1; when `s` is `""`, `Counter("")` safely returns an empty `Counter()` without raising an error.
- `counts =` — binds the frequency dictionary for `O(1)` lookups in Pass 2.

**`for char in s:`**
- `for char in s:` — scans `s` left-to-right in Pass 2 to preserve original character order; when `s` is `""`, the loop runs zero times and falls straight through to `return None`.

**`if counts[char] == 1:`**
- `counts[char]` — fetches the total count of `char` across the full string in `O(1)` time.
- `== 1` — identifies characters that never repeat anywhere in `s`.
- `if ...:` — triggers the immediate return on the first qualifying character.

**`return char`**
- `return char` — exits the function immediately with the first non-repeating character found.

**`return None`**
- `return None` — explicit fallback reached only if the loop finishes without finding any character with frequency `1` (either because every character repeated or because `s` was empty), clearly signaling the absence of a unique character.

#### 3. DataFrame Application & Result Assembly

**`df["first_unique"] = df["string"].apply(first_unique_stage_2)`**
- `df["first_unique"] =` — stores the per-row character (or `None`) results in `df["first_unique"]`.
- `df["string"].apply(first_unique_stage_2)` — applies `first_unique_stage_2` element-by-element across the `"string"` Series.

**`result = df`**
- `result = df` — exposes the updated DataFrame as `result`.

#### Putting It Together
For `"leetcode"` and `"algorithm"`, Pass 2 immediately finds `"l"` and `"a"`. For `"aabb"` (`{'a': 2, 'b': 2}`) and `"zz"` (`{'z': 2}`), no character has count `1`, so the loop finishes and hits `return None`. For `""`, `Counter("")` is empty, the loop executes zero iterations, and `return None` executes. For `"no unique chars here either"`, `'n'` repeats in `"no"` and `"unique"` (`counts['n'] == 2`), while `'o'` appears only once, so it returns `"o"`. `df["first_unique"]` receives `["l", None, None, None, "a", "o"]` in `result`."""
            },
            {
                "stage_number": 3,
                "title": "Case-Insensitive Counting",
                "scenario": "Strings can now contain mixtures of uppercase and lowercase letters. 'A' and 'a' should be treated as the SAME character when counting frequencies. However, you must return the character in its original case.",
                "hint": "Convert the string to lowercase when building your frequency map, but iterate over the original string to return the original case.",
                "data": pd.DataFrame({"string": ["LeetCode", "Aabb", "Swiss", "Racecar", "aabb"]}),
                "evaluation_criteria": [
                    "Normalises case when counting",
                    "Maintains original case when returning the output",
                    "Handles edge cases from Stage 2 properly"
                ],
                "solution_code": """\\
from collections import Counter

def first_unique_stage_3(s):
    # Count frequencies using a lowercase version
    counts = Counter(s.lower())
    
    # Iterate through original string, but look up lowercase char in counts
    for char in s:
        if counts[char.lower()] == 1:
            return char
            
    return None

df["first_unique"] = df["string"].apply(first_unique_stage_3)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["LeetCode", "Aabb", "Swiss", "Racecar", "aabb"],
                    "first_unique": ["L", None, "w", "e", None]
                }),
                "follow_up_probes": [
                    "Does `s.lower()` create a new string in memory? How does that affect space complexity?",
                    "Could you do this by keeping counts manually in a dictionary without an extra fully lowercased string copy?"
                ],
                "big_o_explanation": "Using `.lower()` on the entire string eagerly allocating a brand-new string in memory. While technically bounded within the linear complexity group, this *does* alter our strict O(1) Auxiliary Space to **O(N) Space**, since the duplicate string scales precisely with input length. Time complexity is still **O(N)**.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — targets Python's standard-library `collections` module.
- `import Counter` — imports `Counter` to build a case-folded frequency table in one linear pass.

#### 2. Case-Insensitive Search Preserving Original Case: `first_unique_stage_3`

**`def first_unique_stage_3(s):`**
- `def` — declares a reusable Python function.
- `first_unique_stage_3` — function name for Stage 3's case-insensitive counting with original-case output.
- `(s)` — parameter accepting a mixed-case string; `:` opens the indented block.

**`counts = Counter(s.lower())`**
- `s.lower()` — creates a fully lowercased copy of `s` so `'A'` and `'a'` (or `'S'` and `'s'`) merge into the same key instead of being tallied separately.
- `Counter(...)` — counts frequencies over that lowercased string so all keys in `counts` are lowercase.
- `counts =` — saves the unified case-insensitive frequency map.

**`for char in s:`**
- `for char in s:` — iterates over the **original** string `s` (not `s.lower()`), preserving each character's original uppercase or lowercase form for the return value.

**`if counts[char.lower()] == 1:`**
- `char.lower()` — normalizes the current character to lowercase strictly for the hash-map lookup, matching the lowercase keys stored in `counts`.
- `counts[...] == 1` — checks whether this letter appeared only once across all casing variants in `s`.
- `if ...:` — enters the return statement on the first case-insensitively unique character.

**`return char`**
- `return char` — returns the original-case character from `s` (for example, `"L"` rather than `"l"` for `"LeetCode"`).

**`return None`**
- `return None` — explicit fallback returned when every character repeats (regardless of case) or when `s` is empty.

#### 3. DataFrame Application & Result Assembly

**`df["first_unique"] = df["string"].apply(first_unique_stage_3)`**
- `df["first_unique"] =` — assigns the per-row results to the `"first_unique"` column of `df`.
- `df["string"].apply(first_unique_stage_3)` — runs `first_unique_stage_3` on each mixed-case string in `df["string"]`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
For `"LeetCode"`, `Counter("leetcode")` records `counts['l'] == 1`; Pass 2 checks `'L'` first, looks up `counts['l'] == 1`, and returns the original `"L"`. For `"Aabb"`, `Counter("aabb")` yields `{'a': 2, 'b': 2}`, so `'A'` and `'a'` cancel each other out and the function returns `None`. For `"Swiss"`, `'S'` and `'s'` combine to count `3`, so Pass 2 skips `'S'` and returns `"w"`. For `"Racecar"`, `'r'`, `'a'`, and `'c'` each have count `2`, leaving `"e"`. `df["first_unique"]` holds `["L", None, "w", "e", None]` in `result`."""
            },
            {
                "stage_number": 4,
                "title": "Filter Non-Alphabetic Characters",
                "scenario": "The input strings might contain spaces, numbers, or punctuation. We only care about finding the first unique *alphabetic* letter. Ignore all non-alphabetic characters entirely.",
                "hint": "Check if a character is a letter (e.g., using `.isalpha()`) both when counting and when searching for the first unique character.",
                "data": pd.DataFrame({"string": ["12345", "a 1 b 1 a", "S.w.i.s.s", "L33tCode!!", "aabb"]}),
                "evaluation_criteria": [
                    "Uses a conditional check like `.isalpha()` to filter characters",
                    "Only evaluates and counts alphabetic characters",
                    "Gracefully returns None if no alphabetic character is unique"
                ],
                "solution_code": """\\
from collections import Counter

def first_unique_stage_4(s):
    counts = Counter()
    
    # Count only alphabetic chars (case-insensitive)
    for char in s:
        if char.isalpha():
            counts[char.lower()] += 1
    
    for char in s:
        if char.isalpha() and counts[char.lower()] == 1:
            return char
            
    return None

df["first_unique"] = df["string"].apply(first_unique_stage_4)
result = df
""",
                "expected_output": pd.DataFrame({
                    "string": ["12345", "a 1 b 1 a", "S.w.i.s.s", "L33tCode!!", "aabb"],
                    "first_unique": [None, "b", "w", "L", None]
                }),
                "follow_up_probes": [
                    "Why is it better to populate our own dictionary manually here rather than building a new filtered string and calling `Counter` on it?",
                    "In a real data engineering pipeline, what library or tool might you use to clean a huge dataset of strings before processing?"
                ],
                "big_o_explanation": "By manually evaluating `.isalpha()` and `.lower()` on the fly within our `O(N)` linear loop instead of transforming the entire string upfront, we avoid allocating a massive new block of memory. Thus, we have reclaimed our **O(1) Space Complexity**, while keeping iteration linearly optimal at **O(N) Time**.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — targets Python's standard-library `collections` module.
- `import Counter` — imports `Counter`, whose missing-key default of `0` lets us increment letter counts directly without initialization checks.

#### 2. Alphabetic-Only, Case-Insensitive Search: `first_unique_stage_4`

**`def first_unique_stage_4(s):`**
- `def` — declares a reusable Python function.
- `first_unique_stage_4` — function name for Stage 4's filtered, case-insensitive unique-letter search.
- `(s)` — parameter accepting a string that may contain letters, digits, spaces, and punctuation; `:` opens the function body.

**`counts = Counter()`**
- `Counter()` — constructs an empty frequency map that will hold only lowercased alphabetic letters, avoiding an `O(N)` full-string `.lower()` copy.
- `counts =` — binds the empty `Counter` for Pass 1 accumulation.

**`for char in s:`** *(Pass 1 — Frequency Accumulation)*
- `for char in s:` — scans every character in `s` once to tally alphabetic frequencies.

**`if char.isalpha():`**
- `char.isalpha()` — returns `True` only for alphabetic letters and `False` for digits (`'1'`, `'3'`), spaces (`' '`), and punctuation (`'.'`, `'!'`), ensuring non-letters never enter `counts`.
- `if ...:` — guards the counter increment so only letters are tallied.

**`counts[char.lower()] += 1`**
- `char.lower()` — folds the letter to lowercase so `'S'` and `'s'` share one key.
- `counts[...] += 1` — increments the count for that lowercase letter (starting from `0` automatically on a `Counter` without raising `KeyError`).

**`for char in s:`** *(Pass 2 — Original-Order Lookup)*
- `for char in s:` — scans the original string `s` left-to-right so the first qualifying letter can be returned in its original casing.

**`if char.isalpha() and counts[char.lower()] == 1:`**
- `char.isalpha()` — evaluated first on the left of `and` so digits, spaces, and punctuation short-circuit immediately and are never considered as return candidates.
- `and` — logical conjunction requiring the character to be both a letter and globally unique.
- `counts[char.lower()] == 1` — verifies that this letter's case-insensitive total count across `s` equals `1`.

**`return char`**
- `return char` — returns the first unique alphabetic character in its original case from `s`.

**`return None`**
- `return None` — explicit fallback returned when `s` contains no alphabetic characters at all or when every letter repeats.

#### 3. DataFrame Application & Result Assembly

**`df["first_unique"] = df["string"].apply(first_unique_stage_4)`**
- `df["first_unique"] =` — assigns the per-row unique letter (or `None`) to `df["first_unique"]`.
- `df["string"].apply(first_unique_stage_4)` — runs `first_unique_stage_4` on each string in `df["string"]`.

**`result = df`**
- `result = df` — assigns the completed DataFrame to `result`.

#### Putting It Together
For `"12345"`, every character fails `.isalpha()`, leaving `counts` empty and returning `None`. For `"a 1 b 1 a"`, spaces and `'1'` are ignored while `counts` becomes `{'a': 2, 'b': 1}`, so Pass 2 skips `'a'`, `' '`, and `'1'` and returns `"b"`. For `"S.w.i.s.s"`, periods are skipped and `'S'`/`'s'` tally to `3`, returning `"w"`. For `"L33tCode!!"`, digits and `'!'` are skipped and `'L'` has count `1`, returning original-case `"L"`. Finally, `"aabb"` returns `None`, giving `[None, "b", "w", "L", None]` in `result`."""
            }
        ]
    }
