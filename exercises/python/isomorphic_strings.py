import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'hash-maps', 'sets'],
        "title": "Isomorphic Strings",
        "subtitle": "Loops, Hash Maps / Dictionaries, Sets",
        "description": "Given two strings `s` and `t`, determine if they are isomorphic. Two strings are isomorphic if the characters in `s` can be replaced to get `t`. All occurrences of a character must be replaced with another character while preserving the order of characters. No two characters may map to the same character.",
        "data": pd.DataFrame({
            "s": ["egg", "foo", "paper", "ab"],
            "t": ["add", "bar", "title", "aa"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Maintain two dictionaries (or one dictionary and one set): one to map chars from `s` to `t`, and another to keep track of chars in `t` that have already been mapped to prevent two different characters in `s` from mapping to the same character in `t`.",
        "hint_sql": "Not applicable",
        "solution_python": """
def is_isomorphic(s, t):
    if len(s) != len(t):
        return False
        
    s_to_t_mapping = {}
    mapped_t_values = set()
    
    for char_s, char_t in zip(s, t):
        if char_s in s_to_t_mapping:
            # Check if existing mapping matches the current t char
            if s_to_t_mapping[char_s] != char_t:
                return False
        else:
            # Check if the t char has already been mapped to by a different s char
            if char_t in mapped_t_values:
                return False
            
            # Create a new mapping
            s_to_t_mapping[char_s] = char_t
            mapped_t_values.add(char_t)
            
    return True

df["isomorphic"] = df.apply(lambda row: is_isomorphic(row["s"], row["t"]), axis=1)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "This algorithm uses dual-tracking to ensure a true bi-directional (1-to-1) mapping. Iterating characters simultaneously via `zip()` is O(N) where N is string length. Dictionary checks and insertions are amortized O(1). Thus, the time complexity is linear O(N). Space complexity is O(C) where C is the size of the character set (e.g., 26 for lowercase alphabet), making it effectively O(1).",
        "big_o_explanation": "This algorithm simultaneously tracks characters using a dictionary and a set. Iterating simultaneously via `zip()` is exactly `O(N)` Time. The dictionary inserts and set validations are amortized `O(1)`. Overall Time Complexity is **O(N)**. Space Complexity is bounded by the size of the alphabet `O(C)` which is constant, meaning it is effectively **O(1)** memory footprint.",
        
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Unidirectional Mapping",
                "scenario": "Given two strings `s` and `t`, check if the characters in `s` can be replaced to get `t`. In this basic version, multiple characters in `s` *can* map to the same character in `t` (we only care that `s` characters consistently map to the *same* `t` character).",
                "hint": "You can iterate through both strings simultaneously and use a single dictionary map corresponding characters from `s` to `t`. If you see an `s` character again, check if it maps to the same `t` character as before.",
                "data": pd.DataFrame({"s": ["egg", "foo", "paper", "ab", "python script"], "t": ["add", "bar", "title", "aa", "python script"]}),
                "evaluation_criteria": [
                    "Uses `zip` or index iteration correctly to process characters in parallel",
                    "Uses a dictionary to store the mapping from `s` to `t`",
                    "Correctly returns `False` when an existing `s` character maps to a new, different `t` character"
                ],
                "solution_code": """\\
def is_isomorphic_stage_1(s, t):
    if len(s) != len(t):
        return False
        
    s_to_t = {}
    
    for char_s, char_t in zip(s, t):
        if char_s in s_to_t:
            if s_to_t[char_s] != char_t:
                return False
        else:
            s_to_t[char_s] = char_t
            
    return True

df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_1(row["s"], row["t"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s": ["egg", "foo", "paper", "ab", "python script"],
                    "t": ["add", "bar", "title", "aa", "python script"],
                    "isomorphic": [True, False, True, True, True]
                }),
                "follow_up_probes": [
                    "Why does `ab` -> `aa` return `True` here?",
                    "If the strings can be different lengths, what should the function return immediately?"
                ],
                "big_o_explanation": "In Python, `zip(s, t)` streams characters linearly without building huge arrays. Evaluating each pair takes `O(1)` Time via the dictionary. Thus, the loop finishes in **O(N) Time**. The dictionary tracks at most 256 unique ASCII characters, keeping Space strictly bounded inside **O(1)** Space.",
                "full_explanation": r"""#### 1. Unidirectional Mapping Function: `is_isomorphic_stage_1`

**`def is_isomorphic_stage_1(s, t):`**
- `def` — declares a reusable Python function.
- `is_isomorphic_stage_1` — function name for Stage 1's one-way (`s -> t`) character-mapping check.
- `(s, t)` — parameters accepting the source string `s` and target string `t`; `:` opens the function body.

**`if len(s) != len(t):`**
- `len(s)` and `len(t)` — compute the character lengths of both strings in `O(1)` time.
- `!=` — tests whether the strings have unequal lengths; this guard is essential before `zip(s, t)` because `zip()` silently stops at the shorter string and would miss trailing unmatched characters.

**`return False`**
- `return False` — fails fast whenever lengths differ, since mismatched lengths can never be isomorphic.

**`s_to_t = {}`**
- `s_to_t = {}` — initializes an empty dictionary mapping each previously seen character from `s` (key) to the single character in `t` it must consistently produce (value).

**`for char_s, char_t in zip(s, t):`**
- `zip(s, t)` — lazily pairs characters at matching positions `(s[0], t[0]), (s[1], t[1]), ...` without allocating an intermediate list of tuples.
- `for char_s, char_t in ...:` — unpacks each aligned pair into `char_s` and `char_t` on every iteration.

**`if char_s in s_to_t:`**
- `char_s in s_to_t` — `O(1)` hash-table membership check testing whether `char_s` already has an established mapping.
- `if ...:` — branches into consistency validation when `char_s` was seen earlier.

**`if s_to_t[char_s] != char_t:`**
- `s_to_t[char_s]` — retrieves the target character previously bound to `char_s`.
- `!= char_t` — detects a contradiction where the same `s` character tries to map to two different `t` characters.

**`return False`**
- `return False` — aborts immediately upon detecting an inconsistent `s -> t` mapping.

**`else:`**
- `else:` — executes when `char_s` is encountered for the first time.

**`s_to_t[char_s] = char_t`**
- `s_to_t[char_s] = char_t` — records the new unidirectional mapping from `char_s` to `char_t` (without checking whether another `s` character already mapped to `char_t`, matching Stage 1's relaxed rule).

**`return True`**
- `return True` — reached only if every position in `s` mapped consistently to `t`.

#### 2. DataFrame Application & Result Assembly

**`df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_1(row["s"], row["t"]), axis=1)`**
- `df["isomorphic"] =` — stores the per-row boolean results in the `"isomorphic"` column on `df`.
- `df.apply(..., axis=1)` — invokes the lambda row-by-row (`axis=1`).
- `lambda row:` — inline adapter receiving each row `Series`.
- `is_isomorphic_stage_1(row["s"], row["t"])` — passes the row's `"s"` and `"t"` strings into the check.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result`.

#### Putting It Together
For `("egg", "add")`, `s_to_t` records `'e' -> 'a'` and `'g' -> 'd'`; the second `'g'` matches `'d'`, returning `True`. For `("foo", "bar")`, `'o'` first maps to `'a'`, then index 2 sees `('o', 'r')` where `s_to_t['o'] != 'r'`, returning `False`. For `("ab", "aa")`, `'a' -> 'a'` and `'b' -> 'a'` are distinct keys in `s_to_t`, so Stage 1's unidirectional check returns `True`. Together with `("paper", "title")` (`True`) and `("python script", "python script")` (`True`), `df["isomorphic"]` holds `[True, False, True, True, True]` in `result`."""
            },
            {
                "stage_number": 2,
                "title": "True Bi-Directional Mapping",
                "scenario": "Now let's apply the strict definition of isomorphic strings: **No two characters may map to the same character.** This means the mapping must be 1-to-1 (bi-directional).",
                "hint": "You need to ensure that the `t` character hasn't already been mapped to by a *different* `s` character. A second dictionary or a set can help track already mapped `t` values.",
                "data": pd.DataFrame({"s": ["egg", "foo", "paper", "ab", "badc", "hot dog"], "t": ["add", "bar", "title", "aa", "baba", "bat man"]}),
                "evaluation_criteria": [
                    "Prevents multiple different `s` characters from mapping to the same `t` character",
                    "Uses a set or second dictionary to track `t` characters",
                    "Successfully handles cases where length matches but character uniqueness fails (like `ab` -> `aa`)"
                ],
                "solution_code": """\\
def is_isomorphic_stage_2(s, t):
    if len(s) != len(t):
        return False
        
    s_to_t = {}
    mapped_t = set()
    
    for char_s, char_t in zip(s, t):
        if char_s in s_to_t:
            if s_to_t[char_s] != char_t:
                return False
        else:
            if char_t in mapped_t:
                return False
            s_to_t[char_s] = char_t
            mapped_t.add(char_t)
            
    return True

df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_2(row["s"], row["t"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s": ["egg", "foo", "paper", "ab", "badc", "hot dog"],
                    "t": ["add", "bar", "title", "aa", "baba", "bat man"],
                    "isomorphic": [True, False, True, False, False, True]
                }),
                "follow_up_probes": [
                    "What is the time and space complexity of adding the set?",
                    "If we know the alphabet is limited to ASCII (256 characters), how does that impact the theoretical space complexity?"
                ],
                "big_o_explanation": "Checking inclusion dynamically in a Python `set()` is incredibly fast natively, executing in `O(1)` amortized time via hashing formulas. Thus, securing a strict bi-directional restriction preserves our highly optimal **O(N) Time Complexity** and constant **O(1) Space Complexity** bounds.",
                "full_explanation": r"""#### 1. Bi-Directional Isomorphism Function: `is_isomorphic_stage_2`

**`def is_isomorphic_stage_2(s, t):`**
- `def` — declares a reusable Python function.
- `is_isomorphic_stage_2` — function name enforcing strict 1-to-1 (bijective) character mapping between `s` and `t`.
- `(s, t)` — parameters accepting the two strings to compare; `:` opens the indented block.

**`if len(s) != len(t):`**
- `len(s) != len(t)` — checks in `O(1)` time whether the strings differ in length before `zip()` can silently truncate the longer string.

**`return False`**
- `return False` — rejects unequal-length strings immediately.

**`s_to_t = {}`**
- `s_to_t = {}` — empty dictionary storing forward mappings (`char_s -> char_t`) so each `s` character maps to at most one `t` character.

**`mapped_t = set()`**
- `set()` — constructs an empty Python `set` (using `set()`, because `{}` creates a dictionary) to record every `t` character already claimed by some `s` character.
- `mapped_t =` — enables `O(1)` reverse-collision checks so two different `s` characters can never map to the same `t` character.

**`for char_s, char_t in zip(s, t):`**
- `zip(s, t)` — yields aligned `(char_s, char_t)` character pairs from both strings simultaneously in `O(N)` total time.
- `for char_s, char_t in ...:` — unpacks each pair for validation.

**`if char_s in s_to_t:`**
- `char_s in s_to_t` — `O(1)` lookup checking whether `char_s` already has an assigned mapping.

**`if s_to_t[char_s] != char_t:`**
- `s_to_t[char_s] != char_t` — checks if an already-mapped `char_s` is now paired with a conflicting `char_t`.

**`return False`**
- `return False` — terminates immediately when a forward mapping conflict occurs.

**`else:`**
- `else:` — handles a brand-new `char_s` not yet present in `s_to_t`.

**`if char_t in mapped_t:`**
- `char_t in mapped_t` — `O(1)` set lookup verifying whether `char_t` was already mapped to by a *different* character in `s`; this is the exact guard enforcing 1-to-1 bi-directional uniqueness.

**`return False`**
- `return False` — rejects the pair immediately when two distinct `s` characters attempt to collide onto the same `t` character.

**`s_to_t[char_s] = char_t`**
- `s_to_t[char_s] = char_t` — records the validated forward link `char_s -> char_t`.

**`mapped_t.add(char_t)`**
- `mapped_t.add(char_t)` — marks `char_t` as claimed in the reverse set so no future `s` character can reuse it.

**`return True`**
- `return True` — reached only when every pair satisfies both forward and reverse uniqueness.

#### 2. DataFrame Application & Result Assembly

**`df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_2(row["s"], row["t"]), axis=1)`**
- `df["isomorphic"] =` — assigns the boolean results to `df["isomorphic"]`.
- `df.apply(..., axis=1)` — evaluates the inline row callback across all rows (`axis=1`).
- `lambda row:` — extracts `row["s"]` and `row["t"]` from each row `Series` and calls `is_isomorphic_stage_2()`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
For `("ab", "aa")`, index 0 maps `'a' -> 'a'` and inserts `'a'` into `mapped_t`; at index 1, `'b'` is new, but `'a' in mapped_t` is `True`, returning `False`. Similarly, `("badc", "baba")` maps `'b' -> 'b'` and `'a' -> 'a'`, then rejects `'d' -> 'b'` because `'b'` is already in `mapped_t`. Meanwhile, `("egg", "add")`, `("paper", "title")`, and `("hot dog", "bat man")` maintain strict 1-to-1 mappings and return `True`, while `("foo", "bar")` fails on `'o'` mapping to both `'a'` and `'r'`, giving `[True, False, True, False, False, True]` in `result`."""
            },
            {
                "stage_number": 3,
                "title": "Case Sensitivity and Whitespace Ignorance",
                "scenario": "The input data is now messy. Strings contain spaces which should NOT be considered as meaningful characters for the isomorphism check (i.e. we only care about the structural mapping of the visible characters). Also, mapping should be **case-insensitive** (so 'A' mapping to 'b' means 'a' also maps to 'b').",
                "hint": "You need to clean or normalize both strings by removing spaces and converting to lowercase before doing the mapping comparison.",
                "data": pd.DataFrame({"s": ["E g g", "f o o", "a b", "Data base", "Py thon"], "t": ["a d d", "B a r", "A A", "Code base", "Cy thon"]}),
                "evaluation_criteria": [
                    "Uses string methods (`.replace()`, `.lower()`) reliably to clean the input entirely before evaluating",
                    "Understands how to separate the data cleaning phase from the core algorithmic logic"
                ],
                "solution_code": """\\
def is_isomorphic_stage_3(s, t):
    # Data cleaning: remove spaces and normalize case
    clean_s = s.replace(" ", "").lower()
    clean_t = t.replace(" ", "").lower()
    
    if len(clean_s) != len(clean_t):
        return False
        
    s_to_t = {}
    mapped_t = set()
    
    for char_s, char_t in zip(clean_s, clean_t):
        if char_s in s_to_t:
            if s_to_t[char_s] != char_t:
                return False
        else:
            if char_t in mapped_t:
                return False
            s_to_t[char_s] = char_t
            mapped_t.add(char_t)
            
    return True

df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_3(row["s"], row["t"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s": ["E g g", "f o o", "a b", "Data base", "Py thon"],
                    "t": ["a d d", "B a r", "A A", "Code base", "Cy thon"],
                    "isomorphic": [True, False, False, False, True]
                }),
                "follow_up_probes": [
                    "`s.replace(\" \", \"\")` creates a new string in memory. If the strings were 10GB text files, why would this data cleaning approach be problematic?",
                    "How could you achieve the space-ignoring behavior using pointers/indexes without creating a new string?"
                ],
                "big_o_explanation": "String methods like `.replace()` and `.lower()` return brand new copies of the entire string in memory. This bumps the memory utilization overhead entirely linearly to correspond with the size of N, generating an **O(N) Space Complexity**. Iterating over the new strings takes **O(N) Time**.",
                "full_explanation": r"""#### 1. Cleaning & Bi-Directional Check Function: `is_isomorphic_stage_3`

**`def is_isomorphic_stage_3(s, t):`**
- `def` — declares a reusable Python function.
- `is_isomorphic_stage_3` — function name for Stage 3's whitespace-ignoring, case-insensitive bi-directional isomorphism check.
- `(s, t)` — parameters accepting raw strings that may contain arbitrary spaces and mixed casing; `:` starts the function body.

**`clean_s = s.replace(" ", "").lower()`**
- `s.replace(" ", "")` — strips every space character from anywhere inside `s` so whitespace does not participate in length or character-mapping checks.
- `.lower()` — executes next in the method chain, folding uppercase letters to lowercase so `'E'` and `'e'` share one mapping key.
- `clean_s =` — binds the normalized copy of `s`.

**`clean_t = t.replace(" ", "").lower()`**
- `t.replace(" ", "").lower()` — applies the exact same space-removal and lowercasing normalization to `t`.
- `clean_t =` — binds the normalized copy of `t`.

**`if len(clean_s) != len(clean_t):`**
- `len(clean_s) != len(clean_t)` — compares lengths *after* removing spaces (so inputs differing only in space count are not falsely rejected, while unequal non-space lengths fail fast before `zip()`).

**`return False`**
- `return False` — exits immediately when the cleaned strings have different lengths.

**`s_to_t = {}`**
- `s_to_t = {}` — empty dictionary recording each lowercased `clean_s` character's assigned target in `clean_t`.

**`mapped_t = set()`**
- `mapped_t = set()` — empty set tracking all lowercased `clean_t` characters already claimed, preventing many-to-one collisions.

**`for char_s, char_t in zip(clean_s, clean_t):`**
- `zip(clean_s, clean_t)` — pairs corresponding characters from the two cleaned strings in parallel.
- `for char_s, char_t in ...:` — unpacks each aligned pair into `char_s` and `char_t`.

**`if char_s in s_to_t:`**
- `char_s in s_to_t` — checks in `O(1)` time whether `char_s` already has a forward mapping.

**`if s_to_t[char_s] != char_t:`**
- `s_to_t[char_s] != char_t` — detects if a previously mapped character now attempts to map to a different target character.

**`return False`**
- `return False` — aborts immediately upon a forward mapping contradiction.

**`else:`**
- `else:` — branch for a previously unseen `char_s`.

**`if char_t in mapped_t:`**
- `char_t in mapped_t` — checks in `O(1)` time whether `char_t` was already mapped from a different `clean_s` character.

**`return False`**
- `return False` — rejects the pair when a reverse-mapping collision occurs.

**`s_to_t[char_s] = char_t`**
- `s_to_t[char_s] = char_t` — records the new 1-to-1 forward mapping.

**`mapped_t.add(char_t)`**
- `mapped_t.add(char_t)` — records `char_t` as used in the reverse set.

**`return True`**
- `return True` — returns `True` only after every cleaned character pair satisfies strict bi-directional consistency.

#### 2. DataFrame Application & Result Assembly

**`df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_3(row["s"], row["t"]), axis=1)`**
- `df["isomorphic"] =` — stores the computed boolean Series in `df["isomorphic"]`.
- `df.apply(..., axis=1)` — invokes the lambda row-by-row (`axis=1`).
- `lambda row:` — feeds `row["s"]` and `row["t"]` into `is_isomorphic_stage_3()`.

**`result = df`**
- `result = df` — assigns the enriched DataFrame to `result`.

#### Putting It Together
`("E g g", "a d d")` cleans to `("egg", "add")`, mapping `'e' -> 'a'` and `'g' -> 'd'` for `True`. `("a b", "A A")` cleans to `("ab", "aa")`, where `'a' -> 'a'` claims `'a'` in `mapped_t` and `'b'` then collides on `'a' in mapped_t`, returning `False`. `("Data base", "Code base")` cleans to `("database", "codebase")`; `'a'` maps to `'o'` at index 1, then conflicts with `'e'` at index 3, returning `False`. `("f o o", "B a r")` cleans to `("foo", "bar")` (`False`), while `("Py thon", "Cy thon")` cleans to `("python", "cython")` (all 6 letters unique and 1-to-1 -> `True`), populating `df["isomorphic"]` with `[True, False, False, False, True]` in `result`."""
            },
            {
                "stage_number": 4,
                "title": "Multi-Word Preservation (Advanced Isomorphism)",
                "scenario": "Instead of removing spaces, spaces are now treated as strict word boundaries. For two strings to be isomorphic, they must have the **exact same pattern of spaces**. Furthermore, characters are mapped exactly as before, but a space character (` `) can **only** map to another space character (` `).",
                "hint": "Instead of pre-cleaning the string, iterate through the raw uncleaned strings (lowercased). Add an explicit check ensuring spaces only map to spaces.",
                "data": pd.DataFrame({"s": ["a b c", "ab c", "a b c", "foo bar", "egg foo"], "t": ["x y z", "x yz", "x yz", "baz quz", "add baz"]}),
                "evaluation_criteria": [
                    "Modifies core matching logic to treat space as a strictly reserved character",
                    "Handles structural mismatches (spaces in different positions)",
                    "Maintains bi-directional mapping logic for the rest of the alphabet"
                ],
                "solution_code": """\\
def is_isomorphic_stage_4(s, t):
    clean_s = s.lower()
    clean_t = t.lower()
    
    if len(clean_s) != len(clean_t):
        return False
        
    s_to_t = {}
    mapped_t = set()
    
    for char_s, char_t in zip(clean_s, clean_t):
        # Strict whitespace rule: space must map to space
        if (char_s == " " and char_t != " ") or (char_t == " " and char_s != " "):
            return False
            
        if char_s in s_to_t:
            if s_to_t[char_s] != char_t:
                return False
        else:
            if char_t in mapped_t:
                return False
            s_to_t[char_s] = char_t
            mapped_t.add(char_t)
            
    return True

df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_4(row["s"], row["t"]), axis=1)
result = df
""",
                "expected_output": pd.DataFrame({
                    "s": ["a b c", "ab c", "a b c", "foo bar", "egg foo"],
                    "t": ["x y z", "x yz", "x yz", "baz quz", "add baz"],
                    "isomorphic": [True, False, False, False, False]
                }),
                "follow_up_probes": [
                    "How does your algorithm handle two strings identical in length but with different space counts? Ex: `ab c` and `x yz`.",
                    "Where might this 'structural isomorphism' check be used in real-world data engineering? (e.g. validating masking/tokenisation rules on PII data)"
                ],
                "big_o_explanation": "Rather than eagerly mutating large datasets entirely, doing targeted conditional bypassing is a highly effective optimization technique. By handling exact matching rules on space literals mathematically natively, we protect our **O(N) Time Complexity** boundary with surgical accuracy, although `.lower()` itself does require **O(N) Aux Space** here unless managed with pointer offsets on exact ASCII values.",
                "full_explanation": r"""#### 1. Space-Preserving Isomorphism Function: `is_isomorphic_stage_4`

**`def is_isomorphic_stage_4(s, t):`**
- `def` — declares a reusable Python function.
- `is_isomorphic_stage_4` — function name for Stage 4's case-insensitive bi-directional check that treats spaces as strict structural word boundaries.
- `(s, t)` — parameters accepting the two multi-word strings; `:` begins the function body.

**`clean_s = s.lower()`**
- `s.lower()` — folds case to lowercase while intentionally *keeping* all spaces in place so word-boundary positions stay intact.
- `clean_s =` — binds the lowercased copy of `s`.

**`clean_t = t.lower()`**
- `t.lower()` — folds `t` to lowercase while preserving its exact space positions.
- `clean_t =` — binds the lowercased copy of `t`.

**`if len(clean_s) != len(clean_t):`**
- `len(clean_s) != len(clean_t)` — fails fast when raw lengths (including spaces) differ, preventing `zip()` from truncating the longer string.

**`return False`**
- `return False` — immediately rejects mismatched lengths.

**`s_to_t = {}`**
- `s_to_t = {}` — empty dictionary storing forward character mappings (`char_s -> char_t`).

**`mapped_t = set()`**
- `mapped_t = set()` — empty set recording every `clean_t` character already mapped, enforcing 1-to-1 reverse uniqueness.

**`for char_s, char_t in zip(clean_s, clean_t):`**
- `zip(clean_s, clean_t)` — streams aligned character pairs `(clean_s[i], clean_t[i])` across both strings simultaneously.
- `for char_s, char_t in ...:` — unpacks each aligned pair.

**`if (char_s == " " and char_t != " ") or (char_t == " " and char_s != " "):`**
- `(char_s == " " and char_t != " ")` — catches a space in `s` aligned with a non-space character in `t`.
- `or` — triggers the guard if either side violates space alignment (acting as a logical XOR on being `" "`).
- `(char_t == " " and char_s != " ")` — catches a non-space character in `s` aligned with a space in `t`.
- Together, this guarantees spaces can map *only* to spaces at identical indices; if both are `" "`, the guard evaluates to `False` and execution proceeds normally.

**`return False`**
- `return False` — rejects the strings immediately on any space-position mismatch.

**`if char_s in s_to_t:`**
- `char_s in s_to_t` — `O(1)` dictionary membership test checking whether `char_s` already has an assigned mapping.

**`if s_to_t[char_s] != char_t:`**
- `s_to_t[char_s] != char_t` — checks for a forward mapping contradiction against the previously recorded target character.

**`return False`**
- `return False` — aborts immediately if `char_s` maps inconsistently.

**`else:`**
- `else:` — branch executed the first time `char_s` is encountered.

**`if char_t in mapped_t:`**
- `char_t in mapped_t` — `O(1)` set membership test ensuring `char_t` was not already claimed by a different `clean_s` character.

**`return False`**
- `return False` — aborts immediately on a reverse-mapping collision.

**`s_to_t[char_s] = char_t`**
- `s_to_t[char_s] = char_t` — records the validated forward mapping (including `" " -> " "` when aligned spaces appear).

**`mapped_t.add(char_t)`**
- `mapped_t.add(char_t)` — marks `char_t` as claimed in `mapped_t`.

**`return True`**
- `return True` — returned only when word boundaries align identically and all character mappings are strictly 1-to-1.

#### 2. DataFrame Application & Result Assembly

**`df["isomorphic"] = df.apply(lambda row: is_isomorphic_stage_4(row["s"], row["t"]), axis=1)`**
- `df["isomorphic"] =` — assigns the per-row boolean results to `df["isomorphic"]`.
- `df.apply(..., axis=1)` — executes the lambda row-by-row (`axis=1`).
- `lambda row:` — passes `row["s"]` and `row["t"]` from each row `Series` into `is_isomorphic_stage_4()`.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result`.

#### Putting It Together
For `("a b c", "x y z")`, lengths match (`5 == 5`), spaces align at indices 1 and 3, and `'a'->'x'`, `'b'->'y'`, `'c'->'z'` are 1-to-1, returning `True`. For `("ab c", "x yz")`, both have length `4`, but index 1 pairs `'b'` with `' '`, triggering the space guard to return `False`. For `("a b c", "x yz")`, lengths `5 != 4` fail immediately. For `("foo bar", "baz quz")`, spaces align, but `'o'` maps to `'a'` at index 1 and conflicts with `'z'` at index 2 (`False`). For `("egg foo", "add baz")`, `'e'->'a'`, `'g'->'d'`, `' '->' '`, `'f'->'b'`, then `'o'` attempts to map to `'a'`, which is already in `mapped_t` (`False`). `df["isomorphic"]` stores `[True, False, False, False, False]` in `result`."""
            }
        ]
    }
