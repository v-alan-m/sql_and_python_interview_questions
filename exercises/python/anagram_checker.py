import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings'],
        "title": "Anagram Checker",
        "subtitle": "Loops",
        "description": "Check if two strings are anagrams of each other. Return True if they are, False otherwise. Ignore spaces and case.",
        "data": pd.DataFrame({
            "word1": ["listen", "triangle", "hello", "Dormitory"],
            "word2": ["silent", "integral", "world", "dirty room"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Remove spaces and make both strings lowercase. Then, you can either compare their sorted versions or use the `collections.Counter` class to count character frequencies.",
        "hint_sql": "Not applicable",
        "solution_python": """\
from collections import Counter

def is_anagram(w1, w2):
    # Clean strings: remove spaces and convert to lowercase
    w1_clean = str(w1).replace(" ", "").lower()
    w2_clean = str(w2).replace(" ", "").lower()
    
    # Compare character counts
    return Counter(w1_clean) == Counter(w2_clean)

df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)
result = df
""",
        "solution_sql": "Not applicable",
        "big_o_explanation": "For an anagram check, the time complexity `Counter(w1) == Counter(w2)` is **O(N)** where N is the length of the string, as it simply iterates through the characters to build a frequency map. Space complexity is **O(C)** where C is the number of distinct characters (up to 26 for English letters). This is significantly more optimal than sorting both strings first, which would take **O(N log N)** time.",
        "deep_dive": "Using `Counter` to tally frequencies runs in O(N) time complexity, where N is the length of the string. Sorting both strings would take O(N log N) time, making the frequency counting approach slightly more optimal for larger strings. Space complexity for counting is O(C) where C is the number of distinct characters (e.g., 26 for English letters).",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Lowercase Words",
                "scenario": "Let's start with a warm-up. Can you write a function to check if two single, lowercase words are anagrams of each other? Return True if they are, False otherwise.",
                "hint": "You can compare the sorted versions of the strings, or count the frequencies of each character using `collections.Counter` to see if they match exactly.",
                "data": pd.DataFrame({
                    "word1": ["listen", "triangle", "hello", "rat"],
                    "word2": ["silent", "integral", "world", "car"]
                }),
                "evaluation_criteria": [
                    "Basic understanding of what an anagram is.",
                    "Capability to execute frequency counting or character sorting.",
                    "Applying a function across two dataframe columns."
                ],
                "solution_code": """\
from collections import Counter

def is_anagram(w1, w2):
    return Counter(w1) == Counter(w2)

df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "word1": ["listen", "triangle", "hello", "rat"],
                    "word2": ["silent", "integral", "world", "car"],
                    "is_anagram": [True, True, False, False]
                }),
                "follow_up_probes": [
                    "What is the time complexity of your solution? (Sorting is O(N log N), while counting is O(N)).",
                    "Is there a difference in space complexity between sorting inplace vs keeping a frequency map?"
                ],
                "big_o_explanation": "Evaluating two lowercase words for anagram status using a frequency counter gives us a pristine **O(N) Time Complexity** (where N is the length of the string). We iterate over each character exactly once to populate the hash map. **Space Complexity is O(1)** (technically O(C) where C is the alphabet size), since the hash map size is bounded by the alphabet, not the length of the string. Sorting the strings instead would have incurred an **O(N log N)** time penalty.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — targets Python's built-in `collections` standard-library module for specialized container types.
- `import Counter` — brings in the `Counter` dict subclass, which counts hashable items in a single linear pass so character frequencies can be tallied without writing a manual counting loop.

#### 2. Anagram Check Function: `is_anagram`

**`def is_anagram(w1, w2):`**
- `def` — declares a reusable Python function.
- `is_anagram` — descriptive predicate name indicating the function returns a boolean (`True` or `False`).
- `(w1, w2)` — positional parameters receiving the two lowercase words to compare from each DataFrame row; `:` opens the indented function body.

**`return Counter(w1) == Counter(w2)`**
- `Counter(w1)` — iterates over every character in `w1` and builds a frequency map (for example, `"listen"` becomes `Counter({'l': 1, 'i': 1, 's': 1, 't': 1, 'e': 1, 'n': 1})`).
- `Counter(w2)` — builds the matching character-frequency map for the second word `w2`.
- `==` — compares both `Counter` dictionaries for exact key-value equality regardless of character order; two strings are anagrams if and only if they contain the exact same characters with identical counts.
- `return` — sends the resulting boolean (`True` or `False`) back to the caller.

#### 3. DataFrame Application & Result Assembly

**`df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)`**
- `df["is_anagram"] =` — creates (or overwrites) the `"is_anagram"` boolean column on `df` using the Series returned by `.apply()`.
- `df.apply(..., axis=1)` — invokes the supplied callable once per row (`axis=1` iterates row-wise instead of column-wise), passing each row as a Pandas `Series`.
- `lambda row:` — inline anonymous function receiving a single row `Series` named `row`.
- `is_anagram(row["word1"], row["word2"])` — extracts the two word columns from the current row and delegates the frequency comparison to `is_anagram()`.

**`result = df`**
- `result = df` — assigns the mutated DataFrame (now containing `"word1"`, `"word2"`, and `"is_anagram"`) to `result`, the variable inspected by the grading harness.

#### Putting It Together
`df.apply(..., axis=1)` feeds each `(word1, word2)` pair into `is_anagram()`. For `("listen", "silent")`, both `Counter` calls produce `{'l': 1, 'i': 1, 's': 1, 't': 1, 'e': 1, 'n': 1}`, so `==` returns `True`; the same happens for `("triangle", "integral")`. For `("hello", "world")` and `("rat", "car")`, their character frequency maps differ (`'t'` vs `'c'`), returning `False`. The resulting `[True, True, False, False]` Series is stored in `df["is_anagram"]` and assigned to `result`."""
            },
            {
                "stage_number": 2,
                "title": "Mixed Case Words",
                "scenario": "Great, that works. In reality, data entries usually have inconsistent casing. Can you update your logic to ignore case, so that 'Listen' and 'Silent' are correctly identified as anagrams?",
                "hint": "You will need to normalise both strings down to a common case, like lowercase, before you compare them.",
                "data": pd.DataFrame({
                    "word1": ["listen", "Listen", "Triangle", "hello", "Rat"],
                    "word2": ["silent", "Silent", "integral", "World", "cAr"]
                }),
                "evaluation_criteria": [
                    "String manipulation and text normalisation.",
                    "Safely handling method chains on string objects.",
                    "Handles both already-lowercase and mixed-case inputs."
                ],
                "solution_code": """\
from collections import Counter

def is_anagram(w1, w2):
    w1_clean = str(w1).lower()
    w2_clean = str(w2).lower()
    return Counter(w1_clean) == Counter(w2_clean)

df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "word1": ["listen", "Listen", "Triangle", "hello", "Rat"],
                    "word2": ["silent", "Silent", "integral", "World", "cAr"],
                    "is_anagram": [True, True, True, False, False]
                }),
                "follow_up_probes": [
                    "What happens if w1 or w2 are NaN or None in Pandas? How does str() behave?"
                ],
                "big_o_explanation": "Adding `.lower()` requires creating entirely new string objects in memory before the counting begins. Because strings are immutable in Python, this drops our **Space Complexity from O(1) to O(N)** since we have to allocate memory proportional to the input sizes. However, our **Time Complexity remains O(N)** because making a string lowercase is just another linear pass over the characters.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — targets Python's standard-library `collections` module.
- `import Counter` — imports `Counter`, a dictionary subclass that tallies character frequencies in a single `O(N)` pass over a string.

#### 2. Case-Normalized Anagram Function: `is_anagram`

**`def is_anagram(w1, w2):`**
- `def` — declares a reusable Python function.
- `is_anagram` — boolean predicate function name expressing the domain check.
- `(w1, w2)` — parameters accepting the two potentially mixed-case inputs from a DataFrame row; `:` begins the function body.

**`w1_clean = str(w1).lower()`**
- `w1_clean =` — binds the normalized copy of the first input to a local variable without mutating `w1`.
- `str(w1)` — defensively coerces `w1` to a `str` object before calling string methods, preventing an `AttributeError` if a cell ever holds a non-string value.
- `.lower()` — converts all uppercase characters to lowercase so `'L'` and `'l'` are counted as the same character.

**`w2_clean = str(w2).lower()`**
- `w2_clean =` — binds the normalized copy of the second input to a local variable.
- `str(w2).lower()` — applies the exact same string coercion and lowercase normalization to `w2` so both frequency maps share a unified lowercase key space.

**`return Counter(w1_clean) == Counter(w2_clean)`**
- `Counter(w1_clean)` — counts every character in the lowercased first word.
- `Counter(w2_clean)` — counts every character in the lowercased second word.
- `==` — checks whether both frequency maps have the exact same character keys and counts, ignoring character ordering.
- `return` — outputs the boolean match result to the caller.

#### 3. DataFrame Application & Result Assembly

**`df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)`**
- `df["is_anagram"] =` — attaches the computed boolean Series as the `"is_anagram"` column on `df`.
- `df.apply(..., axis=1)` — runs the callback once for each row (`axis=1` selects row-by-row traversal).
- `lambda row:` — inline function taking the current row `Series` as `row`.
- `is_anagram(row["word1"], row["word2"])` — reads both word values from `row` and passes them to `is_anagram()`.

**`result = df`**
- `result = df` — exposes the enriched DataFrame as `result` for verification against `expected_output`.

#### Putting It Together
Each row enters `is_anagram()`, where `str(...).lower()` folds casing before counting. `("Listen", "Silent")` normalizes to `("listen", "silent")` and `("Triangle", "integral")` normalizes to `("triangle", "integral")`, yielding identical `Counter` maps and `True`. Meanwhile, `("hello", "World")` becomes `("hello", "world")` and `("Rat", "cAr")` becomes `("rat", "car")`, whose character counts diverge (`'t'` vs `'c'`), returning `False`. `df["is_anagram"]` collects `[True, True, True, False, False]` and `result` receives the updated DataFrame."""
            },
            {
                "stage_number": 3,
                "title": "Multi-word Phrases with Spaces",
                "scenario": "Perfect. Now for the final curveball. Sometimes anagrams are entire phrases rather than single words, such as 'Dormitory' turning into 'dirty room'. We want to completely ignore whitespace when determining if two phrases are anagrams. Update your function to handle this.",
                "hint": "You need to strip out or replace the spaces completely before performing the lowercase conversion and counting. String `.replace()` might be helpful.",
                "data": pd.DataFrame({
                    "word1": ["listen", "Listen", "Dormitory", "hello", "The Morse Code"],
                    "word2": ["silent", "Silent", "dirty room", "world", "Here come dots"]
                }),
                "evaluation_criteria": [
                    "Handling substrings and non-alphabetic character removal.",
                    "Bringing it all together into a robust text comparison function.",
                    "Still handles plain lowercase and mixed-case single words correctly."
                ],
                "solution_code": """\
from collections import Counter

def is_anagram(w1, w2):
    # Clean strings: remove spaces and convert to lowercase
    w1_clean = str(w1).replace(" ", "").lower()
    w2_clean = str(w2).replace(" ", "").lower()
    
    # Compare character counts
    return Counter(w1_clean) == Counter(w2_clean)

df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "word1": ["listen", "Listen", "Dormitory", "hello", "The Morse Code"],
                    "word2": ["silent", "Silent", "dirty room", "world", "Here come dots"],
                    "is_anagram": [True, True, True, False, True]
                }),
                "follow_up_probes": [
                    "What if we had punctuation too? How would you replace all non-alphanumeric characters instead of just spaces?",
                    "Could we do a length check up front to fail-fast before doing counts and replacements?"
                ],
                "big_o_explanation": "Chaining `.replace()` introduces yet another linear O(N) pass across the string that generates a new object in memory. While we are doing more work (Replace -> Lower -> Counter), constants are dropped in Big O notation, meaning it is still `O(3N)` -> **O(N) Time Complexity**. A clever optimization would be to do a length check first `if len(w1) != len(w2): return False` to prevent O(N) computations on strings that obviously cannot be anagrams (though this requires them to be pre-cleaned).",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — accesses Python's built-in `collections` module.
- `import Counter` — imports the `Counter` frequency-map class so character counts can be computed and compared directly.

#### 2. Phrase-Cleaning Anagram Function: `is_anagram`

**`def is_anagram(w1, w2):`**
- `def` — declares a reusable Python function.
- `is_anagram` — boolean predicate name signaling a `True`/`False` anagram check.
- `(w1, w2)` — parameters accepting two words or multi-word phrases from a DataFrame row; `:` opens the indented block.

**`w1_clean = str(w1).replace(" ", "").lower()`**
- `w1_clean =` — stores the cleaned version of the first phrase for frequency counting.
- `str(w1)` — coerces `w1` to `str` so chained string methods never fail on non-string values.
- `.replace(" ", "")` — deletes every ASCII space character throughout the entire phrase (unlike `.strip()`, which only trims leading/trailing spaces and would leave internal word breaks behind).
- `.lower()` — executes next in the left-to-right method chain, converting all remaining letters to lowercase so case differences do not break equality.

**`w2_clean = str(w2).replace(" ", "").lower()`**
- `w2_clean =` — stores the cleaned version of the second phrase.
- `str(w2).replace(" ", "").lower()` — applies the identical space-removal and lowercasing pipeline to `w2` so both inputs live in the same normalized character space.

**`return Counter(w1_clean) == Counter(w2_clean)`**
- `Counter(w1_clean)` — builds a character-frequency dictionary from the cleaned first phrase.
- `Counter(w2_clean)` — builds a character-frequency dictionary from the cleaned second phrase.
- `==` — verifies that both cleaned phrases have the exact same letters with identical frequencies, independent of letter order or original spacing.
- `return` — returns the resulting boolean to the row callback.

#### 3. DataFrame Application & Result Assembly

**`df["is_anagram"] = df.apply(lambda row: is_anagram(row["word1"], row["word2"]), axis=1)`**
- `df["is_anagram"] =` — assigns the per-row boolean results to the new `"is_anagram"` column on `df`.
- `df.apply(..., axis=1)` — evaluates the lambda across every row (`axis=1` passes each row as a Pandas `Series`).
- `lambda row:` — anonymous single-row adapter taking `row`.
- `is_anagram(row["word1"], row["word2"])` — passes both phrase columns from `row` into `is_anagram()`.

**`result = df`**
- `result = df` — binds the final DataFrame with `"is_anagram"` populated to `result`.

#### Putting It Together
For `("Dormitory", "dirty room")`, `.replace(" ", "").lower()` transforms the pair into `("dormitory", "dirtyroom")`; both produce identical 9-character `Counter` maps and return `True`. For `("The Morse Code", "Here come dots")`, cleaning yields `("themorsecode", "herecomedots")`, which also match and return `True`. Single-word pairs `("listen", "silent")` and `("Listen", "Silent")` both return `True`, while `("hello", "world")` has mismatched character counts and returns `False`, populating `df["is_anagram"]` with `[True, True, True, False, True]` in `result`."""
            }
        ]
    }
