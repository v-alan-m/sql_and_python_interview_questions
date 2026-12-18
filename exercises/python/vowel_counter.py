import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'sets', 'arrays'],
        "title": "Vowel Counter",
        "subtitle": "Loops, Arrays / Lists, Sets",
        "description": "Count the number of vowels (a, e, i, o, u) in a given string. Ignore casing (e.g., both 'a' and 'A' count).",
        "data": pd.DataFrame({
            "string": ["Hello World", "Queueing problem", "Rhythm", "AI is cool"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Iterate through the string and check if the lowercase version of the character is `in` a set of vowels.",
        "hint_sql": "Not applicable",
        "solution_python": """
def count_vowels(s):
    vowels = set("aeiou")
    # Generator expression to count matching characters
    return sum(1 for char in str(s).lower() if char in vowels)

df["vowel_count"] = df["string"].apply(count_vowels)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "Checking membership `in` a Python `set` is an O(1) operation on average. Traversing the string takes O(N) time. The overall time complexity is therefore O(N). Space complexity is O(1) beyond the input itself, or O(N) depending on whether the `.lower()` function is executed on the entire string at once or if character-by-character conversion is leveraged.",
        "big_o_explanation": "### ⏱️ Optimal Big O Notation\n**Time Complexity:** `O(N)` where `N` is the length of the string. We iterate over the string once, and looking up a character inside a Python `set` has an average `O(1)` time complexity.\n**Space Complexity:** `O(1)` auxiliary space because the size of the set containing vowels is constant (`5` characters) and does not scale with the input string. (Note: explicitly calling `s.lower()` on the entire string first allocates a new `O(N)` string buffer).",

        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Lowercase Counting",
                "scenario": "You receive a DataFrame with a column 'string' containing simple, lowercase, single-word strings. Count the number of vowels (a, e, i, o, u) in each string and add a 'vowel_count' column.",
                "hint": "Write a helper function that iterates through each character and checks membership in a set of vowels. Apply it to the column with .apply().",
                "data": pd.DataFrame({
                    "string": ["hello", "python", "aeiou"]
                }),
                "evaluation_criteria": [
                    "Can the candidate write a basic character-iteration function?",
                    "Correct use of df.apply() to produce a new column.",
                    "Using a set for O(1) vowel membership checks."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["hello", "python", "aeiou"]})

def count_vowels(s):
    vowels = set("aeiou")
    return sum(1 for char in s if char in vowels)

df["vowel_count"] = df["string"].apply(count_vowels)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["hello", "python", "aeiou"],
                    "vowel_count": [2, 1, 5]
                }),
                "follow_up_probes": [
                    "Why use a set instead of a string for the vowel lookup? → O(1) average-case membership test vs O(N) for a string/list.",
                    "What is the time complexity? → O(N × M) where N = rows, M = average string length.",
                    "Could you solve this without a loop using sum() and a generator expression? → Yes, which is exactly what this solution does."
                ],
                "big_o_explanation": "#### Stage 1: Basic Lowercase Counting\n**Time Complexity:** `O(N)` where `N` is the length of the string. Checking membership in a hash set is an `O(1)` operation. Across all rows, it becomes `O(R * N)` where `R` is the number of rows.\n**Space Complexity:** `O(1)` auxiliary space (excluding the output Pandas column) because the size of the vowel set is fixed at 5 characters.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — imports the `pandas` library so we can build and transform tabular data.
- `as pd` — binds `pandas` to the conventional `pd` alias.

**`df = pd.DataFrame({"string": ["hello", "python", "aeiou"]})`**
- `pd.DataFrame(...)` — creates a one-column DataFrame from a dictionary.
- `{"string": ["hello", "python", "aeiou"]}` — populates `"string"` with three lowercase single-word inputs testing mixed consonants/vowels (`"hello"`), a single vowel (`"python"`), and all five vowels (`"aeiou"`).
- `df = ...` — stores the DataFrame for processing.

#### 2. Helper Function: `count_vowels`

**`def count_vowels(s):`**
- `def` — declares a reusable counting helper function.
- `count_vowels(s)` — accepts a lowercase string `s` and returns an integer vowel count; `:` begins the function body.

**`vowels = set("aeiou")`**
- `set("aeiou")` — iterates over the 5-character string `"aeiou"` and builds a hash set `{'a', 'e', 'i', 'o', 'u'}`.
- Using a `set` instead of a list or string guarantees `O(1)` average-time membership lookups for every character checked.
- `vowels = ...` — binds the lookup set to a local variable.

**`return sum(1 for char in s if char in vowels)`**
- `1 for char in s if char in vowels` — lazy generator expression that scans each character `char` in `s`, filters by `char in vowels` (`O(1)` set membership), and yields `1` for every match without allocating an intermediate list.
- `sum(...)` — consumes the generator and totals all yielded `1`s into an integer count (returning `0` if nothing matches).
- `return` — hands the integer count back to the caller.

#### 3. Execution & Result Assembly

**`df["vowel_count"] = df["string"].apply(count_vowels)`**
- `df["string"]` — selects the `"string"` Series from `df`.
- `.apply(count_vowels)` — invokes `count_vowels` on each row value and produces an aligned integer Series.
- `df["vowel_count"] = ...` — attaches the counts to `df` as a new column named `"vowel_count"`.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result` for verification.

#### Putting It Together
`df["string"].apply(count_vowels)` evaluates each word against `{'a', 'e', 'i', 'o', 'u'}`: `"hello"` yields `1` for `'e'` and `'o'` (`2`), `"python"` matches only `'o'` (`1`), and `"aeiou"` matches all five characters (`5`). The counts `[2, 1, 5]` populate `df["vowel_count"]`, and `df` is assigned to `result`."""
            },
            {
                "stage_number": 2,
                "title": "Mixed Case & Multi-Word Strings",
                "scenario": "The data now includes uppercase letters and multi-word strings (e.g., 'Hello World'). Your count should be case-insensitive — both 'A' and 'a' count as vowels. Spaces are not vowels.",
                "hint": "Convert the string to lowercase with .lower() before iterating, so your vowel set only needs lowercase letters.",
                "data": pd.DataFrame({
                    "string": ["Hello World", "UPPERCASE TEST", "python", "AI is cool"]
                }),
                "evaluation_criteria": [
                    "Case-insensitive handling — does the candidate normalise with .lower()?",
                    "Multi-word strings — spaces are correctly ignored.",
                    "Mix of data from Stage 1 (simple lowercase) and new inputs (uppercase, multi-word)."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["Hello World", "UPPERCASE TEST", "python", "AI is cool"]})

def count_vowels(s):
    vowels = set("aeiou")
    return sum(1 for char in s.lower() if char in vowels)

df["vowel_count"] = df["string"].apply(count_vowels)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["Hello World", "UPPERCASE TEST", "python", "AI is cool"],
                    "vowel_count": [3, 5, 1, 5]
                }),
                "follow_up_probes": [
                    "How much code changed from Stage 1? → Only one addition: .lower() on the input string. Everything else is identical.",
                    "What's the alternative to .lower() — could you use a larger vowel set instead? → Yes, set('aeiouAEIOU'), which avoids creating a new lowercase copy of the string.",
                    "Which approach is more memory-efficient for very long strings? → The larger vowel set avoids the .lower() copy, but the difference is negligible for typical inputs."
                ],
                "big_o_explanation": "#### Stage 2: Mixed Case & Multi-Word Strings\n**Time Complexity:** `O(N)`. We still check every character. The `s.lower()` method sweeps the string once taking `O(N)` time, and the generator expression sweeps it again taking `O(N)` time. `2N` simplifies to `O(N)`.\n**Space Complexity:** `O(N)` because `s.lower()` allocates and returns an entirely new lowercase string of length `N` in memory before the generator iteration begins. (Using `set('aeiouAEIOU')` instead without `.lower()` would keep it at `O(1)` space).",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — loads the `pandas` library for DataFrame creation and row-wise apply operations.
- `as pd` — aliases `pandas` to `pd`.

**`df = pd.DataFrame({"string": ["Hello World", "UPPERCASE TEST", "python", "AI is cool"]})`**
- `pd.DataFrame(...)` — builds a DataFrame containing one `"string"` column.
- `["Hello World", "UPPERCASE TEST", "python", "AI is cool"]` — tests mixed casing, all-uppercase text, lowercase single words, and multi-word phrases containing spaces.
- `df = ...` — binds the DataFrame to `df`.

#### 2. Helper Function: `count_vowels`

**`def count_vowels(s):`**
- `def` — declares the case-insensitive vowel-counting helper.
- `count_vowels(s)` — takes a single string `s` and returns its integer vowel count; `:` opens the indented block.

**`vowels = set("aeiou")`**
- `set("aeiou")` — creates a 5-element hash set `{'a', 'e', 'i', 'o', 'u'}` for `O(1)` average-time character lookup.
- Keeping only lowercase letters here stays concise because the input string is normalized to lowercase before iteration.

**`return sum(1 for char in s.lower() if char in vowels)`**
- `s.lower()` — returns a lowercased copy of `s` so uppercase vowels (`'A'`, `'E'`, `'I'`, `'O'`, `'U'`) match the lowercase `vowels` set uniformly.
- `1 for char in ... if char in vowels` — generator expression that inspects each normalized character (ignoring spaces and consonants automatically because they are absent from `vowels`) and yields `1` for each vowel.
- `sum(...)` — accumulates the yielded `1`s into the total vowel count without building an intermediate list.
- `return` — returns the resulting integer count.

#### 3. Execution & Result Assembly

**`df["vowel_count"] = df["string"].apply(count_vowels)`**
- `df["string"]` — selects the `"string"` column Series.
- `.apply(count_vowels)` — runs `count_vowels` on every string cell and returns an aligned Series of integer counts.
- `df["vowel_count"] = ...` — stores those counts in a new `"vowel_count"` column on `df`.

**`result = df`**
- `result = df` — exposes the enriched DataFrame as `result`.

#### Putting It Together
`"Hello World"` lowercases to `"hello world"`, matching `'e'`, `'o'`, `'o'` (`3`) while spaces fail `char in vowels`. `"UPPERCASE TEST"` lowercases to `"uppercase test"`, matching `'u'`, `'e'`, `'a'`, `'e'`, `'e'` (`5`). `"python"` yields `1`, and `"AI is cool"` lowercases to `"ai is cool"` matching `'a'`, `'i'`, `'i'`, `'o'`, `'o'` (`5`). The column `[3, 5, 1, 5]` is written to `df["vowel_count"]` and assigned to `result`."""
            },
            {
                "stage_number": 3,
                "title": "Non-Alpha Characters & Numeric Strings",
                "scenario": "The input strings now contain digits, punctuation, and special characters (e.g., 'h3llo!', '12345'). Only alphabetic vowels should be counted — digits and symbols are never vowels.",
                "hint": "Your existing solution should already handle this if you're checking membership in a vowel set — digits and punctuation simply won't match. Verify, don't over-engineer.",
                "data": pd.DataFrame({
                    "string": ["h3llo w0rld!", "12345", "Hello World", "@e_m@il.com", "Queueing problem"]
                }),
                "evaluation_criteria": [
                    "Robustness against digits and special characters without adding explicit guards.",
                    "Recognising that the existing .lower() + vowel-set check naturally filters non-alpha characters.",
                    "Consecutive vowels in a single word (e.g., 'Queueing') — testing counting accuracy with dense vowel clusters."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["h3llo w0rld!", "12345", "Hello World", "@e_m@il.com", "Queueing problem"]})

def count_vowels(s):
    vowels = set("aeiou")
    return sum(1 for char in s.lower() if char in vowels)

df["vowel_count"] = df["string"].apply(count_vowels)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["h3llo w0rld!", "12345", "Hello World", "@e_m@il.com", "Queueing problem"],
                    "vowel_count": [1, 0, 3, 3, 7]
                }),
                "follow_up_probes": [
                    "Did you need to change any code from Stage 2? → Ideally zero changes. A well-written vowel set check handles non-alpha characters automatically.",
                    "Walk through '@e_m@il.com' character by character. Which characters match? → 'e', 'i', and 'o' — the @, _, . are ignored by the set lookup.",
                    "What if the interviewer asked you to also count 'y' as a vowel in certain contexts? How would you modify the code? → Add 'y' to the vowel set, or implement conditional logic based on position."
                ],
                "big_o_explanation": "#### Stage 3: Non-Alpha Characters & Numeric Strings\n**Time Complexity:** `O(N)`. The presence of non-alpha characters does not alter how many characters we iterate through.\n**Space Complexity:** `O(N)` due to the `s.lower()` call, or `O(1)` if a case-insensitive set was used. Special characters do not affect the space scaling.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — brings `pandas` into scope for constructing and transforming the dataset.
- `as pd` — binds `pandas` to `pd`.

**`df = pd.DataFrame({"string": ["h3llo w0rld!", "12345", "Hello World", "@e_m@il.com", "Queueing problem"]})`**
- `pd.DataFrame(...)` — creates a DataFrame with column `"string"`.
- Includes leetspeak digits (`"h3llo w0rld!"`), pure digits (`"12345"`), mixed-case words (`"Hello World"`), email-like symbols (`"@e_m@il.com"`), and dense consecutive vowels (`"Queueing problem"`).
- `df = ...` — stores the DataFrame for evaluation.

#### 2. Helper Function: `count_vowels`

**`def count_vowels(s):`**
- `def` — defines the vowel-counting function.
- `count_vowels(s)` — accepts a string `s` that may contain digits, punctuation, spaces, and mixed-case letters; `:` starts the function body.

**`vowels = set("aeiou")`**
- `set("aeiou")` — constructs a hash set containing strictly the five lowercase alphabetic vowels `{'a', 'e', 'i', 'o', 'u'}`.
- Because digits (`'0'`–`'9'`) and symbols (`'@'`, `'_'`, `'.'`, `'!'`) are excluded from this whitelist, no extra `.isalpha()` check is needed.

**`return sum(1 for char in s.lower() if char in vowels)`**
- `s.lower()` — converts uppercase letters to lowercase while leaving digits, punctuation, and whitespace untouched without raising errors.
- `1 for char in ... if char in vowels` — lazy generator scanning every character; performs an `O(1)` set check so only alphabetic vowels yield `1`, naturally skipping digits and punctuation.
- `sum(...)` — totals every yielded `1` into an integer count (producing `0` when all characters are non-vowels like `"12345"`).
- `return` — returns the integer count for the row.

#### 3. Execution & Result Assembly

**`df["vowel_count"] = df["string"].apply(count_vowels)`**
- `df["string"]` — selects the `"string"` Series from `df`.
- `.apply(count_vowels)` — executes `count_vowels` on each row and returns the aligned Series of counts.
- `df["vowel_count"] = ...` — saves those counts into the new `"vowel_count"` column.

**`result = df`**
- `result = df` — assigns the final DataFrame to `result` for verification.

#### Putting It Together
For `"h3llo w0rld!"`, `'3'`, `'0'`, `' '`, and `'!'` are skipped by `char in vowels`, leaving only `'o'` (`1`). `"12345"` matches nothing (`0`). `"Hello World"` matches `'e'`, `'o'`, `'o'` (`3`). `"@e_m@il.com"` ignores `'@'`, `'_'`, `'.'` and counts `'e'`, `'i'`, `'o'` (`3`). `"Queueing problem"` counts `'u'`, `'e'`, `'u'`, `'e'`, `'i'`, `'o'`, `'e'` (`7`). `df["vowel_count"]` becomes `[1, 0, 3, 3, 7]` in `result`."""
            },
            {
                "stage_number": 4,
                "title": "Empty Strings, No Vowels & Stress Cases",
                "scenario": "Final round. The data now includes edge cases: empty strings, strings with zero vowels, single-character strings, and a dense vowel string. Ensure your solution handles all of these without crashing.",
                "hint": "If your generator expression encounters an empty string, sum() returns 0 naturally — there's nothing to iterate. Verify that str(s).lower() guards against non-string inputs if needed.",
                "data": pd.DataFrame({
                    "string": ["", "rhythm", "b", "a", "Bcdfg Hjklm Npqrs", "aaaeeeiiiooo"]
                }),
                "evaluation_criteria": [
                    "Empty string handling — does the function return 0 without errors?",
                    "All-consonant strings — correct 0 count.",
                    "Single-character boundaries — a vowel vs a consonant.",
                    "Dense vowel string — accurate counting without off-by-one.",
                    "Code stability — ideally zero changes from Stage 3."
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"string": ["", "rhythm", "b", "a", "Bcdfg Hjklm Npqrs", "aaaeeeiiiooo"]})

def count_vowels(s):
    vowels = set("aeiou")
    return sum(1 for char in str(s).lower() if char in vowels)

df["vowel_count"] = df["string"].apply(count_vowels)
result = df""",
                "expected_output": pd.DataFrame({
                    "string": ["", "rhythm", "b", "a", "Bcdfg Hjklm Npqrs", "aaaeeeiiiooo"],
                    "vowel_count": [0, 0, 0, 1, 0, 12]
                }),
                "follow_up_probes": [
                    "How much code changed from Stage 3? → Only the addition of str(s) to guard against potential non-string types. Core logic is unchanged.",
                    "What's the worst-case time complexity for a single string? → O(M) where M is the string length. Every character is checked exactly once.",
                    "At 10 million rows of data, how would you optimise beyond .apply()? → Vectorised approach: df['string'].str.lower().str.count(r'[aeiou]') avoids the Python-level loop entirely."
                ],
                "big_o_explanation": "#### Stage 4: Empty Strings, No Vowels & Stress Cases\n**Time Complexity:** `O(N)`.\n**Space Complexity:** `O(N)`. There are no major architectural shifts; handling stress cases properly with Python generators is inherently safe and stable on memory.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — loads `pandas` to construct and transform the tabular input.
- `as pd` — binds `pandas` to its conventional alias `pd`.

**`df = pd.DataFrame({"string": ["", "rhythm", "b", "a", "Bcdfg Hjklm Npqrs", "aaaeeeiiiooo"]})`**
- `pd.DataFrame(...)` — constructs a DataFrame with column `"string"`.
- Covers boundary and stress cases: empty string `""`, consonant-only word `"rhythm"`, single consonant `"b"`, single vowel `"a"`, multi-word mixed-case consonants `"Bcdfg Hjklm Npqrs"`, and dense repeated vowels `"aaaeeeiiiooo"`.
- `df = ...` — stores the DataFrame for row-wise processing.

#### 2. Helper Function: `count_vowels`

**`def count_vowels(s):`**
- `def` — declares the defensive vowel-counting helper.
- `count_vowels(s)` — accepts a cell value `s` from the DataFrame and returns its integer vowel count; `:` opens the function body.

**`vowels = set("aeiou")`**
- `set("aeiou")` — initializes the 5-element hash set `{'a', 'e', 'i', 'o', 'u'}` for `O(1)` average-time character lookup.
- `vowels = ...` — stores the whitelist set locally.

**`return sum(1 for char in str(s).lower() if char in vowels)`**
- `str(s)` — defensive type coercion ensuring that even if a cell ever holds a non-string value (such as a numeric type), `.lower()` will not raise an `AttributeError`.
- `.lower()` — normalizes uppercase letters to lowercase before membership testing (returns `""` safely when given an empty string).
- `1 for char in ... if char in vowels` — lazy generator expression yielding `1` for every vowel character; produces an empty iterator for `""` or consonant-only strings without crashing.
- `sum(...)` — sums all yielded `1`s and naturally returns `0` when the generator yields zero items.
- `return` — returns the integer vowel count.

#### 3. Execution & Result Assembly

**`df["vowel_count"] = df["string"].apply(count_vowels)`**
- `df["string"]` — accesses the `"string"` Series.
- `.apply(count_vowels)` — invokes `count_vowels` on every cell in the column and collects the integer results into an aligned Series.
- `df["vowel_count"] = ...` — writes the counts into a new `"vowel_count"` column on `df`.

**`result = df`**
- `result = df` — exposes the completed DataFrame as `result`.

#### Putting It Together
For `""`, `str("").lower()` yields zero characters so `sum(...)` returns `0`. For `"rhythm"`, `"b"`, and `"Bcdfg Hjklm Npqrs"`, no character is in `{'a', 'e', 'i', 'o', 'u'}`, so each returns `0`. For `"a"`, the single character matches (`1`). For `"aaaeeeiiiooo"`, all 12 characters match (`12`). The resulting `df["vowel_count"]` Series `[0, 0, 0, 1, 0, 12]` is attached to `df` and assigned to `result`."""
            }
        ]
    }
