import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'sets', 'arrays'],
        "title": "Pig Latin Mutation",
        "subtitle": "Loops, Arrays / Lists, Sets",
        "description": "Given a Pandas DataFrame containing a column 'word', write a Python script to mutate each word into its Pig Latin equivalent. For words that begin with consonants, all letters before the initial vowel are placed at the end of the word sequence, followed by 'ay'. For words that begin with vowels, simply add 'yay' to the end.",
        "data": pd.DataFrame({
            "word": ["hello", "apple", "strong", "idea", "rhythm"]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Define a helper logic function to process a single string. Find the index of the first vowel, slice the string accordingly, and append the appropriate suffix. Apply this function to the DataFrame column.",
        "hint_sql": "Not applicable",
        "solution_python": """
def to_pig_latin(word):
    vowels = "aeiouAEIOU"
    if word[0] in vowels:
        return word + "yay"
        
    for i, char in enumerate(word):
        if char in vowels:
            return word[i:] + word[:i] + "ay"
            
    # Fallback for words without standard vowels like 'rhythm'
    return word + "ay"

df["pig_latin"] = df["word"].apply(to_pig_latin)
result = df
""",
        "solution_sql": "Not applicable",
        "deep_dive": "Pandas' `.apply()` method is highly versatile but fundamentally acts as a Python-level loop over the data. The time complexity for the string mutation is O(N * M) where N is the number of rows and M is the average word length. For very large datasets, using vectorized string methods (e.g., regex via `df['word'].str.extract()`) could be slightly faster, but custom string manipulation often relies on `.apply() ` for readability.",
        "big_o_explanation": "Time Complexity: O(N * M) where N is the number of rows (words) in the dataset and M is the average length of a word. `.apply()` runs the function sequentially on each row. Searching for vowels takes O(M) time per word in the worst case. Space Complexity: O(N * M) to allocate the new 'pig_latin' column in the Pandas DataFrame.",

        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Vowel-Start Words Only",
                "scenario": "You receive a DataFrame with a column 'word'. Every word starts with a vowel. Convert each to Pig Latin by appending 'yay'.",
                "hint": "Define a simple helper function that takes a single word and returns word + 'yay'. Apply it to the DataFrame column using .apply().",
                "data": pd.DataFrame({
                    "word": ["apple", "idea", "orange"]
                }),
                "evaluation_criteria": [
                    "Can the candidate write a basic helper function?",
                    "Can they use df.apply() correctly?",
                    "Do they handle case sensitivity (vowel set includes upper/lowercase)?"
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({"word": ["apple", "idea", "orange"]})

def to_pig_latin(word):
    return word + "yay"

df["pig_latin"] = df["word"].apply(to_pig_latin)
result = df
print(result)""",
                "expected_output": pd.DataFrame({
                    "word": ["apple", "idea", "orange"],
                    "pig_latin": ["appleyay", "ideayay", "orangeyay"]
                }),
                "big_o_explanation": "Time Complexity: O(N * M) where N is the number of words and M is the word length. Pandas `.apply()` executes the Python logic row-by-row. Space Complexity: O(N * M) to create and store the new strings in the DataFrame column. String concatenation `+` for small strings is heavily optimized in Python.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import` — Python statement loading the third-party `pandas` library.
- `as pd` — binds `pandas` to the standard alias `pd` so `pd.DataFrame` can be referenced concisely.

**`df = pd.DataFrame({"word": ["apple", "idea", "orange"]})`**
- `df` — variable holding the tabular input dataset for this stage.
- `=` — binds `df` to the newly constructed `DataFrame`.
- `pd.DataFrame(...)` — builds a 3-row, 1-column DataFrame from a column-oriented Python dictionary.
- `{"word": ["apple", "idea", "orange"]}` — dictionary mapping the column label `"word"` to a list of three vowel-initial strings (`"apple"`, `"idea"`, `"orange"`).

#### 2. Helper Function: `to_pig_latin`

**`def to_pig_latin(word):`**
- `def` — keyword declaring a reusable single-word transformation function.
- `to_pig_latin` — descriptive snake_case function name representing the Stage 1 Pig Latin rule.
- `(word)` — single string parameter receiving one vowel-starting word per row; `:` starts the function body.

**`return word + "yay"`**
- `return` — immediately sends the transformed string back to the caller.
- `word + "yay"` — string concatenation operator `+` appends the literal suffix `"yay"` directly to the end of `word`, because every Stage 1 word is guaranteed to start with a vowel and therefore requires no consonant-cluster rotation.

#### 3. DataFrame Application, Result Assembly & Output

**`df["pig_latin"] = df["word"].apply(to_pig_latin)`**
- `df["pig_latin"]` — creates a new column on `df` to hold the mutated Pig Latin strings.
- `=` — assigns the transformed `Series` into `df["pig_latin"]`.
- `df["word"]` — selects the source `"word"` `Series`.
- `.apply(to_pig_latin)` — invokes `to_pig_latin(word)` once per row in `df["word"]`, collecting each returned string into a new `Series` aligned with `df`'s index.

**`result = df`**
- `result` — output variable expected by the grading harness.
- `=` — binds `result` to the mutated DataFrame `df` containing both `"word"` and `"pig_latin"`.

**`print(result)`**
- `print(...)` — built-in function writing the formatted table representation of `result` to standard output for quick visual verification.

#### Putting It Together
The script initializes `df` with `"apple"`, `"idea"`, and `"orange"` in `df["word"]`. Calling `df["word"].apply(to_pig_latin)` passes each string into `to_pig_latin()`, appending `"yay"` to produce `"appleyay"`, `"ideayay"`, and `"orangeyay"`. Those values are stored in `df["pig_latin"]`, assigned to `result`, and printed.""",
                "follow_up_probes": [
                    "Why did you choose .apply() over a list comprehension here?",
                    "What's the time complexity of this approach? → O(N), one pass over rows."
                ]
            },
            {
                "stage_number": 2,
                "title": "Multi-Word Phrases with Capitalisation",
                "scenario": "Now the data contains phrases of two words, and some words are capitalised (e.g., 'Hello World'). Each word should be converted independently. The result must preserve the original capitalisation pattern — if the original word was capitalised, the Pig Latin result should also start with a capital letter and the rest lowercase.",
                "hint": "Split the phrase on spaces, process each word individually, then rejoin with ' '.join(). To handle capitalisation: check if the original word starts uppercase with .isupper(), convert to lowercase for processing, then re-capitalise the result with .capitalize() if needed.",
                "data": pd.DataFrame({
                    "phrase": ["Hello World", "apple Pie", "Strong Coffee", "Open idea"]
                }),
                "evaluation_criteria": [
                    "Can the candidate split a phrase, process each word, and rejoin?",
                    "Capitalisation transfer: 'Hello' → 'Ellohay' (capital moves to new first letter)",
                    "String method awareness: .capitalize(), .lower(), .isupper()"
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({
    "phrase": ["Hello World", "apple Pie", "Strong Coffee", "Open idea"]
})

def to_pig_latin_word(word):
    vowels = "aeiouAEIOU"
    is_cap = word[0].isupper()

    lower_word = word.lower()

    if lower_word[0] in "aeiou":
        result = lower_word + "yay"
    else:
        for i, char in enumerate(lower_word):
            if char in "aeiou":
                result = lower_word[i:] + lower_word[:i] + "ay"
                break
        else:
            result = lower_word + "ay"

    return result.capitalize() if is_cap else result

def to_pig_latin_phrase(phrase):
    return " ".join(to_pig_latin_word(w) for w in phrase.split())

df["pig_latin"] = df["phrase"].apply(to_pig_latin_phrase)
result = df
print(result)""",
                "expected_output": pd.DataFrame({
                    "phrase": ["Hello World", "apple Pie", "Strong Coffee", "Open idea"],
                    "pig_latin": ["Ellohay Orldway", "appleyay Iepay", "Ongstray Offeecay", "Openyay ideayay"]
                }),
                "big_o_explanation": "Time Complexity: O(N * M) overall, because splitting the phrase, iterating characters to find a vowel, and slicing strings all operate proportionally to the phrase length M. Space Complexity: O(N * M) for the newly constructed strings and intermediate lists created by `.split()`. Converting to lowercase first prevents repeated `.lower()` calls and simplifies the condition checks.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import pandas as pd` — loads the `pandas` library under its conventional `pd` alias to construct and transform the tabular phrase dataset.

**`df = pd.DataFrame({"phrase": ["Hello World", "apple Pie", "Strong Coffee", "Open idea"]})`**
- `df = pd.DataFrame(...)` — creates a 4-row DataFrame with one `"phrase"` column.
- `"phrase": ["Hello World", "apple Pie", "Strong Coffee", "Open idea"]` — multi-word test phrases mixing lowercase words, capitalized consonant-start words (`"Hello"`, `"World"`, `"Pie"`, `"Strong"`, `"Coffee"`), and capitalized vowel-start words (`"Open"`).

#### 2. Single-Word Transformation: `to_pig_latin_word`

**`def to_pig_latin_word(word):`**
- `def` — declares a focused helper responsible for converting one whitespace-delimited word while preserving whether it started with an uppercase letter.
- `to_pig_latin_word` — clear function name separating word-level Pig Latin rules from phrase-level splitting.
- `(word)` — receives a single word token (such as `"Hello"` or `"apple"`); `:` opens the function body.

**`vowels = "aeiouAEIOU"`**
- `vowels` — local string constant enumerating lowercase and uppercase English vowels; defined as reference documentation before the code normalizes the word to lowercase and checks `"aeiou"` directly.
- `=` — binds the 10-character vowel string to `vowels`.

**`is_cap = word[0].isupper()`**
- `is_cap` — boolean flag remembering whether the original word began with an uppercase character, because lowercasing the word before rotating letters would otherwise lose its capitalization state.
- `word[0]` — accesses the first character of `word` (index `0`).
- `.isupper()` — string method returning `True` if `word[0]` is uppercase (`"H"`, `"P"`, `"O"`) and `False` otherwise (`"a"`, `"i"`).

**`lower_word = word.lower()`**
- `lower_word` — normalized lowercase copy of `word` (for example, `"Hello"` becomes `"hello"`).
- `word.lower()` — converts every character to lowercase once so vowel membership checks only need `"aeiou"` and moved leading consonants (like `'H'` in `"Hello"`) do not stay capitalized inside the middle of the rotated word (`"ellohay"` instead of `"elloHay"`).

**`if lower_word[0] in "aeiou":`**
- `if` — branches onto the vowel-initial Pig Latin rule.
- `lower_word[0] in "aeiou"` — substring membership check testing whether the first normalized character is a standard lowercase vowel.

**`result = lower_word + "yay"`**
- `result` — local string variable holding the lowercase Pig Latin form before optional re-capitalization.
- `lower_word + "yay"` — appends `"yay"` directly to vowel-start words (for example, `"open"` becomes `"openyay"`).

**`else:`**
- `else:` — handles words beginning with one or more consonants, which must rotate their leading consonant cluster to the end before appending `"ay"`.

**`for i, char in enumerate(lower_word):`**
- `for i, char in` — unpacks both the index `i` and character `char` on every step from left to right.
- `enumerate(lower_word)` — built-in iterator pairing each character with its zero-based position so we know the exact slice boundary once the first vowel is found.

**`if char in "aeiou":`**
- `if char in "aeiou":` — checks whether the current character `char` is the first vowel encountered in `lower_word`.

**`result = lower_word[i:] + lower_word[:i] + "ay"`**
- `lower_word[i:]` — slice from the first vowel at index `i` through the end of the word (the new word stem, such as `"ong"` in `"strong"`).
- `lower_word[:i]` — slice containing all leading consonants strictly before index `i` (such as `"str"` in `"strong"`).
- `+ ... + "ay"` — concatenates stem + leading consonant cluster + `"ay"` (producing `"ongstray"`).

**`break`**
- `break` — exits the `for` loop immediately after locating the first vowel so later vowels in the same word (like the `'e'`s in `"coffee"`) do not overwrite `result` and so the `for ... else:` fallback is skipped.

**`else:`**
- `else:` — Python's loop-`else` clause attached to the `for` loop; executes ONLY if the `for` loop finishes all characters without ever hitting `break` (meaning `lower_word` contained no standard vowel).

**`result = lower_word + "ay"`**
- `result = lower_word + "ay"` — fallback Pig Latin output for vowelless consonant words, appending `"ay"` without slicing.

**`return result.capitalize() if is_cap else result`**
- `return` — sends the finalized word back to the phrase assembler.
- `result.capitalize() if is_cap else result` — inline ternary expression: if the original word started uppercase (`is_cap` is `True`), `.capitalize()` uppercases the new first character and keeps the rest lowercase (`"ellohay"` becomes `"Ellohay"`); otherwise `result` is returned untouched (`"appleyay"`).

#### 3. Phrase Coordinator: `to_pig_latin_phrase`

**`def to_pig_latin_phrase(phrase):`**
- `def to_pig_latin_phrase(phrase):` — defines the DataFrame-level wrapper that applies `to_pig_latin_word` across every word in a multi-word string.

**`return " ".join(to_pig_latin_word(w) for w in phrase.split())`**
- `phrase.split()` — splits `phrase` on whitespace into a list of individual word strings (for example, `"Hello World"` becomes `["Hello", "World"]`).
- `to_pig_latin_word(w) for w in ...` — generator expression transforming each word `w` lazily without allocating an unnecessary intermediate list.
- `" ".join(...)` — stitches the transformed words back into a single space-separated phrase string.
- `return` — returns the reconstructed Pig Latin phrase.

#### 4. DataFrame Application, Result Assembly & Output

**`df["pig_latin"] = df["phrase"].apply(to_pig_latin_phrase)`**
- `df["pig_latin"]` — adds the `"pig_latin"` output column to `df`.
- `df["phrase"].apply(to_pig_latin_phrase)` — invokes `to_pig_latin_phrase` on each phrase row and assigns the resulting `Series` to `df["pig_latin"]`.

**`result = df`**
- `result = df` — exposes the completed DataFrame to the grading harness.

**`print(result)`**
- `print(result)` — prints the resulting DataFrame table to standard output.

#### Putting It Together
For `"Hello World"`, `phrase.split()` yields `"Hello"` and `"World"`. `"Hello"` sets `is_cap = True`, lowercases to `"hello"`, finds `'e'` at `i=1`, builds `"ello" + "h" + "ay" = "ellohay"`, and `.capitalize()` turns it into `"Ellohay"`; `"World"` similarly becomes `"Orldway"`, joining to `"Ellohay Orldway"`. For `"apple Pie"`, `"apple"` hits the vowel branch (`"appleyay"`) while `"Pie"` rotates to `"Iepay"`. `"Strong Coffee"` moves multi-letter cluster `"str"` to produce `"Ongstray Offeecay"`, and `"Open idea"` yields `"Openyay ideayay"`. All four phrases populate `df["pig_latin"]` and are assigned to `result`.""",
                "follow_up_probes": [
                    "Walk through 'apple Pie' step by step. → 'apple' starts lowercase + vowel → 'appleyay'. 'Pie' is capitalised + consonant → 'ie' + 'p' + 'ay' = 'iepay' → capitalise → 'Iepay'.",
                    "What if a word is ALL CAPS like 'NASA'? → Tests whether the candidate would extend to a full-caps branch.",
                    "Why convert to lowercase first before processing? → Simplifies vowel-checking logic; capitalisation is re-applied at the end."
                ]
            },
            {
                "stage_number": 3,
                "title": "Edge Cases, Punctuation & Robustness",
                "scenario": "Final round. The data now includes punctuation (e.g., 'Hello, World!'), no-vowel words (e.g., 'Rhythm'), and potentially empty strings. Handle all edge cases cleanly.",
                "hint": "Before processing a word, strip any trailing non-alpha characters (e.g., !, ,, .) into a suffix variable using a while loop. Process the clean word normally, then reattach the suffix at the end. Add an early return for empty or whitespace-only strings.",
                "data": pd.DataFrame({
                    "phrase": ["Hello, World!", "Strong Rhythm", "Open idea", "", "apple Pie."]
                }),
                "evaluation_criteria": [
                    "Punctuation stripping and reattachment",
                    "No-vowel fallback ('rhythm' → 'rhythmay')",
                    "Empty/whitespace-only input guard",
                    "Code extensibility — how much of Stage 2 survives intact?"
                ],
                "solution_code": """\
import pandas as pd

df = pd.DataFrame({
    "phrase": ["Hello, World!", "Strong Rhythm", "Open idea", "", "apple Pie."]
})

def to_pig_latin_word(word):
    if not word:
        return word

    # Strip trailing punctuation
    suffix = ""
    while word and not word[-1].isalpha():
        suffix = word[-1] + suffix
        word = word[:-1]

    if not word:
        return suffix

    is_cap = word[0].isupper()
    lower_word = word.lower()

    if lower_word[0] in "aeiouy":
        result = lower_word + "yay"
    else:
        for i, char in enumerate(lower_word):
            if char in "aeiouy":
                result = lower_word[i:] + lower_word[:i] + "ay"
                break
        else:
            # No vowels (edge case, not physically possible if 'y' is a vowel)
            result = lower_word + "ay"

    result = result.capitalize() if is_cap else result
    return result + suffix

def to_pig_latin_phrase(phrase):
    if not phrase or not phrase.strip():
        return phrase
    return " ".join(to_pig_latin_word(w) for w in phrase.split())

df["pig_latin"] = df["phrase"].apply(to_pig_latin_phrase)
result = df
print(result)""",
                "expected_output": pd.DataFrame({
                    "phrase": ["Hello, World!", "Strong Rhythm", "Open idea", "", "apple Pie."],
                    "pig_latin": ["Ellohay, Orldway!", "Ongstray Ythmrhay", "Openyay ideayay", "", "appleyay Iepay."]
                }),
                "big_o_explanation": "Time Complexity: O(N * M). The additional while-loop to strip punctuation also runs in O(M) time, keeping the asymptotic time bound the same. Space Complexity: O(N * M). The heavy memory allocation is mostly from the DataFrame. While cleanly factored, `.apply()` on millions of rows is slow because it cannot vectorize these custom Python operations; for massive data, Regex replacement or parallelization tools like Dask would be required.",
                "full_explanation": r"""#### 1. Imports & Input DataFrame Setup

**`import pandas as pd`**
- `import pandas as pd` — imports `pandas` under the standard `pd` alias for creating and updating the DataFrame.

**`df = pd.DataFrame({"phrase": ["Hello, World!", "Strong Rhythm", "Open idea", "", "apple Pie."]})`**
- `df = pd.DataFrame(...)` — builds the 5-row edge-case DataFrame with a `"phrase"` column containing trailing punctuation (`","`, `"!"`, `"."`), a `y`-vowel word (`"Rhythm"`), an empty string (`""`), and mixed capitalization.

#### 2. Robust Single-Word Transformation: `to_pig_latin_word`

**`def to_pig_latin_word(word):`**
- `def to_pig_latin_word(word):` — defines the word-level converter that separates trailing punctuation, converts the core letters to Pig Latin, preserves capitalization, and reattaches punctuation.

**`if not word:`**
- `if not word:` — defensive emptiness guard; prevents `word[-1]` or `word[0]` from raising `IndexError` if an empty string `""` is passed directly.

**`return word`**
- `return word` — returns the empty input unchanged when the guard triggers.

**`suffix = ""`**
- `suffix = ""` — initializes an empty accumulator string that will store any trailing non-alphabetic characters stripped off the right end of `word` (such as `","`, `"!"`, or `"."`).

**`while word and not word[-1].isalpha():`**
- `while` — repeats as long as characters remain to peel off the right edge of `word`.
- `word` — truthiness check ensuring the loop stops safely if the token consisted solely of punctuation (for example, `"!!!"`), preventing `IndexError` on `word[-1]`.
- `and not word[-1].isalpha()` — short-circuiting check verifying that the last character `word[-1]` is NOT an alphabetic letter (so commas, periods, and exclamation marks are peeled off while letters terminate the loop).

**`suffix = word[-1] + suffix`**
- `word[-1] + suffix` — prepends each popped trailing character onto the front of `suffix` so multi-character punctuation (like `"!?"`) retains its exact original left-to-right order rather than getting reversed.

**`word = word[:-1]`**
- `word[:-1]` — slices off the final character that was just moved into `suffix`, shrinking `word` by one character per iteration.

**`if not word:`**
- `if not word:` — second emptiness guard catching tokens that contained only punctuation (where the `while` loop stripped every character into `suffix`).

**`return suffix`**
- `return suffix` — returns the preserved punctuation untouched instead of attempting Pig Latin indexing on an empty `word`.

**`is_cap = word[0].isupper()`**
- `is_cap` — boolean flag recording whether the first alphabetic character of the cleaned `word` is uppercase (`word[0].isupper()`), so capitalization can be restored after letter rotation.

**`lower_word = word.lower()`**
- `lower_word = word.lower()` — converts the cleaned word to lowercase so vowel matching is case-insensitive and rotated initial capitals (like `'H'` in `"Hello"`) become lowercase inside the Pig Latin body.

**`if lower_word[0] in "aeiouy":`**
- `if` — selects the vowel-start rule when the first letter is in `"aeiouy"`.
- `"aeiouy"` — extends the vowel set to include `'y'` so words like `"rhythm"` split at `'y'` when scanning for vowels rather than treating `'y'` as a consonant.

**`result = lower_word + "yay"`**
- `result = lower_word + "yay"` — appends `"yay"` to vowel-initial words (for example, `"open"` becomes `"openyay"`).

**`else:`**
- `else:` — handles words starting with consonants that require consonant-cluster rotation.

**`for i, char in enumerate(lower_word):`**
- `for i, char in enumerate(lower_word):` — scans characters with their index `i` from left to right to locate the first vowel position.

**`if char in "aeiouy":`**
- `if char in "aeiouy":` — checks whether `char` is the first vowel (including `'y'`).

**`result = lower_word[i:] + lower_word[:i] + "ay"`**
- `lower_word[i:]` — substring starting at the first vowel through the end of the word (for `"rhythm"`, index `2` gives `"ythm"`).
- `lower_word[:i]` — leading consonant prefix before index `i` (for `"rhythm"`, `"rh"`).
- `+ ... + "ay"` — joins rotated stem, prefix, and `"ay"` (producing `"ythmrhay"`).

**`break`**
- `break` — stops scanning on the first vowel so later vowels do not overwrite `result` and the `for ... else:` fallback is bypassed.

**`else:`**
- `else:` — loop-`else` branch executed only if the `for` loop completes without encountering any character in `"aeiouy"`.

**`result = lower_word + "ay"`**
- `result = lower_word + "ay"` — safe fallback for completely vowelless tokens (such as `"nth"` or `"brr"`), appending `"ay"` without slicing.

**`result = result.capitalize() if is_cap else result`**
- `result.capitalize() if is_cap else result` — ternary expression re-applying leading capitalization when `is_cap` is `True` (`"ythmrhay"` becomes `"Ythmrhay"`), or leaving lowercase words untouched (`"appleyay"`).

**`return result + suffix`**
- `return result + suffix` — reattaches the stripped trailing punctuation after the Pig Latin suffix (`"Ellohay" + ","` becomes `"Ellohay,"`, `"Orldway" + "!"` becomes `"Orldway!"`) and returns the finished token.

#### 3. Phrase Coordinator: `to_pig_latin_phrase`

**`def to_pig_latin_phrase(phrase):`**
- `def to_pig_latin_phrase(phrase):` — defines the phrase-level wrapper passed to pandas `.apply()`.

**`if not phrase or not phrase.strip():`**
- `if not phrase` — short-circuit guard handling empty strings `""` immediately.
- `or not phrase.strip()` — catches whitespace-only strings (such as `"   "`), where `.strip()` reduces the string to `""` (falsy).

**`return phrase`**
- `return phrase` — preserves empty or whitespace-only inputs as-is without calling `.split()`.

**`return " ".join(to_pig_latin_word(w) for w in phrase.split())`**
- `phrase.split()` — breaks the non-empty phrase on whitespace into word tokens (keeping attached punctuation like `"Hello,"` and `"World!"`).
- `to_pig_latin_word(w) for w in ...` — converts each word token lazily via `to_pig_latin_word`.
- `" ".join(...)` — reassembles the converted tokens with single spaces and returns the phrase.

#### 4. DataFrame Application, Result Assembly & Output

**`df["pig_latin"] = df["phrase"].apply(to_pig_latin_phrase)`**
- `df["pig_latin"] = df["phrase"].apply(to_pig_latin_phrase)` — applies `to_pig_latin_phrase` across every row of `df["phrase"]` and writes the output `Series` to `df["pig_latin"]`.

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result` for evaluation.

**`print(result)`**
- `print(result)` — displays the final DataFrame in standard output.

#### Putting It Together
For `"Hello, World!"`, `"Hello,"` strips `","` into `suffix`, converts `"Hello"` to `"Ellohay"`, and reattaches `","` to produce `"Ellohay,"`, while `"World!"` becomes `"Orldway!"` (`"Ellohay, Orldway!"`). For `"Strong Rhythm"`, `"Strong"` rotates `"str"` to `"Ongstray"` and `"Rhythm"` splits at `'y'` (`i=2`) to produce `"Ythmrhay"`. `"Open idea"` yields `"Openyay ideayay"`. The empty string `""` returns immediately from `if not phrase or not phrase.strip():`. Finally, `"apple Pie."` strips `"."` from `"Pie."` and produces `"appleyay Iepay."`, populating `df["pig_latin"]` and `result`.""",
                "follow_up_probes": [
                    "How much code changed from Stage 2? → Only the punctuation handling wrapper and the empty-string guard. Core logic stayed intact.",
                    "Time complexity? → O(N × M) where N = rows, M = avg word length.",
                    "At 10 million rows, how would you optimise? → Vectorised regex via df['phrase'].str.replace(), or chunked .apply() with Dask for parallelism."
                ]
            }
        ]
    }
