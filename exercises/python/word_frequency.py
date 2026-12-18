import pandas as pd
from collections import Counter

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'hash-maps', 'sets', 'arrays'],
        "title": "Word Frequency",
        "subtitle": "Loops, Arrays / Lists, Hash Maps / Dictionaries, Sets",
        "description": "Given a column containing sentences, determine the frequency of each unique word across the entire column. A word is defined as a sequence of non-space characters. Return a dictionary mapping words to their integer counts, ignoring case.",
        "data": pd.DataFrame({
            "sentence": [
                "The day is sunny the the",
                "the sunny is is"
            ]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Standardize the string case first (e.g. `.lower()`). Join all the sentences into one massive string, then split it into a list of words. Feed this list into `collections.Counter()`.",
        "hint_sql": "",
        "solution_python": '''\nfrom collections import Counter\n\ndef get_total_word_frequencies(df_series):\n    # 1. Join all strings with a space\n    all_text = " ".join(df_series)\n    \n    # 2. Lowercase and split into words\n    words = all_text.lower().split()\n    \n    # 3. Use Counter to get frequencies\n    return dict(Counter(words))\n\nword_freqs = get_total_word_frequencies(df["sentence"])\nresult = word_freqs\n''',
        "solution_sql": "",
        "deep_dive": "Joining the entire column into a single string heavily allocates memory, but allows Python's `.split()` to parse all tokens in one pass via C. The `collections.Counter()` is a specialized dictionary designed precisely for multiset counting, hashing each word in O(1) time. Overall time complexity is linear O(N) relative to the total number of characters across all rows.",
        "big_o_explanation": "### ⏱️ Optimal Big O Notation\n**Time Complexity:** `O(N)` where N is the total number of characters across all text. Splitting, lowercasing, and counting all take linear time.\n**Space Complexity:** `O(N + U)` where `N` is the string size (to store the string copies and the split list of words) and `U` is the number of unique words returned in the Counter hash map.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Single Sentence",
                "scenario": "Let's start simple. Given a DataFrame with a single row containing a sentence, can you return a dictionary mapping each word to its frequency? A word is separated by spaces.",
                "hint": "You can access the first row's string, use `.split()` to break it into words, and feed it into `collections.Counter()`.",
                "data": pd.DataFrame({"sentence": ["apple orange apple banana"]}),
                "evaluation_criteria": [
                    "Basic string manipulation (`.split()`)",
                    "Counting frequencies using either a loop with a standard dictionary or `collections.Counter`"
                ],
                "solution_code": """\
from collections import Counter
text = df["sentence"].iloc[0]
result = dict(Counter(text.split()))""",
                "expected_output": {'apple': 2, 'orange': 1, 'banana': 1},
                "follow_up_probes": [
                    "What is the time complexity of your solution?",
                    "If we couldn't use `collections.Counter`, how would you implement the frequency counting manually using a standard dictionary?"
                ],
                "big_o_explanation": "#### Stage 1: Single Sentence\n**Time Complexity:** `O(N)` where `N` is the characters in the string. Iterating via `.split()` takes `O(N)`, and hashing into `Counter` takes `O(N)`.\n**Space Complexity:** `O(W)` where `W` is the number of words. The `.split()` method creates a new list containing all `W` words, and `Counter` creates a dictionary mapping the unique words to integers.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — accesses Python's standard-library `collections` module containing specialized container types.
- `import Counter` — imports `Counter`, a `dict` subclass optimized in C for tallying hashable tokens in a single `O(W)` pass without writing manual key-existence checks.

#### 2. Extracting the Single Sentence

**`text = df["sentence"].iloc[0]`**
- `df["sentence"]` — selects the `"sentence"` column Series from the preloaded DataFrame `df`.
- `.iloc[0]` — uses zero-based positional indexing to extract the scalar string stored in the first (and only) row, rather than keeping a 1-element Series object.
- `text = ...` — binds that scalar sentence string to `text`.

#### 3. Tokenizing, Counting & Result Assembly

**`result = dict(Counter(text.split()))`**
- `text.split()` — splits `text` on arbitrary whitespace runs (and strips leading/trailing spaces automatically), returning a list of individual word strings.
- `Counter(...)` — iterates over the word list and increments each unique word's integer count in `O(1)` average hash-table time.
- `dict(...)` — converts the `Counter` instance into a plain Python `dict` matching the exact type expected by the grading check.
- `result = ...` — assigns the final word-frequency dictionary to `result`.

#### Putting It Together
From the single-row DataFrame, `df["sentence"].iloc[0]` extracts `"apple orange apple banana"`. Calling `.split()` produces `["apple", "orange", "apple", "banana"]`. `Counter(...)` tallies two occurrences of `"apple"` and one each of `"orange"` and `"banana"`, and `dict(...)` unwraps it into `{'apple': 2, 'orange': 1, 'banana': 1}`, assigned to `result`."""
            },
            {
                "stage_number": 2,
                "title": "Multiple Sentences",
                "scenario": "Good. Now the DataFrame column `sentence` contains multiple rows. We need the total word frequency across all the rows combined.",
                "hint": "You need to combine all the strings in the column into one large string before splitting, or split each row and aggregate the results. Joining using `\" \".join()` is usually the cleanest approach.",
                "data": pd.DataFrame({
                    "sentence": [
                        "apple orange",
                        "apple banana",
                        "orange"
                    ]
                }),
                "evaluation_criteria": [
                    "Aggregating strings across a pandas Series (e.g. `' '.join(df_series)`)",
                    "Handling multi-row context"
                ],
                "solution_code": """\
from collections import Counter
all_text = " ".join(df["sentence"])
result = dict(Counter(all_text.split()))""",
                "expected_output": {'apple': 2, 'orange': 2, 'banana': 1},
                "follow_up_probes": [
                    "Are there alternative ways to solve this besides joining all strings first? (e.g., iterating over rows and updating a counter).",
                    "What are the memory implications of joining all sentences into one massive string versus processing row-by-row?"
                ],
                "big_o_explanation": "#### Stage 2: Multiple Sentences\n**Time Complexity:** `O(N)`. Joining the strings is `O(N)`, and then splitting and counting remains `O(N)` relative to total character count.\n**Space Complexity:** `O(N)`. `\" \".join()` creates a brand-new string in memory containing all the text, which doubles the immediate memory footprint before the word list is even built.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — targets Python's standard-library `collections` module.
- `import Counter` — imports `Counter` to aggregate word frequencies across all rows in linear time using a hash map.

#### 2. Combining All Sentences

**`all_text = " ".join(df["sentence"])`**
- `df["sentence"]` — selects the `"sentence"` Series, which is iterable over every row's sentence string.
- `" ".join(...)` — concatenates all sentence strings into one unified string separated by a single space `" "`; using a space separator prevents the last word of one row from fusing with the first word of the next row (e.g., preventing `"orangeapple"`).
- `all_text = ...` — stores the combined corpus string in `all_text`.

#### 3. Tokenizing, Counting & Result Assembly

**`result = dict(Counter(all_text.split()))`**
- `all_text.split()` — splits the combined corpus on whitespace runs in a single C-speed pass, producing one flat list of all words across every row.
- `Counter(...)` — counts occurrences of every unique word in `O(1)` average time per token.
- `dict(...)` — casts the `Counter` object to a standard Python `dict` for clean output parity.
- `result = ...` — binds the resulting word-frequency map to `result`.

#### Putting It Together
The three rows `["apple orange", "apple banana", "orange"]` are joined by `" ".join(...)` into `"apple orange apple banana orange"`. Calling `.split()` yields `["apple", "orange", "apple", "banana", "orange"]`. `Counter(...)` tallies each word and `dict(...)` produces `{'apple': 2, 'orange': 2, 'banana': 1}`, which is assigned to `result`."""
            },
            {
                "stage_number": 3,
                "title": "Case Insensitivity",
                "scenario": "Words are now appearing with different capitalisations, but we want the counts to be case-insensitive (so 'Apple' and 'apple' count as the same word).",
                "hint": "Standardize the casing of the combined text using `.lower()` before you split it into words.",
                "data": pd.DataFrame({
                    "sentence": [
                        "Apple orange",
                        "apple Banana",
                        "ORANGE"
                    ]
                }),
                "evaluation_criteria": [
                    "String casing normalization before tokenization"
                ],
                "solution_code": """\
from collections import Counter
all_text = " ".join(df["sentence"])
words = all_text.lower().split()
result = dict(Counter(words))""",
                "expected_output": {'apple': 2, 'orange': 2, 'banana': 1},
                "follow_up_probes": [
                    "Why is it better to call `.lower()` on the combined string rather than on each word individually after splitting?"
                ],
                "big_o_explanation": "#### Stage 3: Case Insensitivity\n**Time Complexity:** `O(N)`. `.lower()` adds another full string traversal but overall it remains `O(N)`.\n**Space Complexity:** `O(N)`. Because strings in Python are immutable, calling `.lower()` instantiates another completely new, full-length string in memory.",
                "full_explanation": r"""#### 1. Imports

**`from collections import Counter`**
- `from collections` — imports from Python's built-in `collections` library.
- `import Counter` — provides the high-performance hash-map counter for tallying normalized word tokens.

#### 2. Combining & Case-Normalizing Sentences

**`all_text = " ".join(df["sentence"])`**
- `df["sentence"]` — retrieves the multi-row `"sentence"` Series from `df`.
- `" ".join(...)` — merges all row strings into one string with a space boundary between adjacent rows so words on row edges stay distinct.
- `all_text = ...` — stores the raw combined string before normalization.

**`words = all_text.lower().split()`**
- `.lower()` — converts every uppercase character in the entire combined string to lowercase in a single C-level pass (faster than calling `.lower()` per word in a Python loop), ensuring `"Apple"`, `"apple"`, `"ORANGE"`, and `"orange"` share identical keys.
- `.split()` — chains directly onto the lowercased string to split on whitespace into a flat list of lowercase word tokens.
- `words = ...` — stores the normalized token list.

#### 3. Counting & Result Assembly

**`result = dict(Counter(words))`**
- `Counter(words)` — tallies how many times each normalized lowercase word appears in `words`.
- `dict(...)` — converts the `Counter` into a plain Python dictionary.
- `result = ...` — assigns the final case-insensitive frequency map to `result`.

#### Putting It Together
The rows `["Apple orange", "apple Banana", "ORANGE"]` join into `"Apple orange apple Banana ORANGE"`. `.lower().split()` normalizes and tokenizes this into `["apple", "orange", "apple", "banana", "orange"]`. `Counter(words)` merges previously distinct capitalizations into the same keys, and `dict(...)` produces `{'apple': 2, 'orange': 2, 'banana': 1}` in `result`."""
            },
            {
                "stage_number": 4,
                "title": "Stop Words Filter",
                "scenario": "Finally, we want to ignore common 'stop words'. Modify your solution to exclude the words `'is'`, `'the'`, and `'a'` from the final frequency count.",
                "hint": "You'll need a conditional check while processing your words. A list comprehension or a loop that checks if each word is `not in` a predefined set of stop words works well.",
                "data": pd.DataFrame({
                    "sentence": [
                        "The apple is orange",
                        "A banana",
                        "apple"
                    ]
                }),
                "evaluation_criteria": [
                    "Conditional iteration (filtering specific items during processing)",
                    "Using sets for O(1) membership lookups"
                ],
                "solution_code": """\
from collections import Counter
stop_words = {"is", "the", "a"}
all_text = " ".join(df["sentence"]).lower()
valid_words = [w for w in all_text.split() if w not in stop_words]
result = dict(Counter(valid_words))""",
                "expected_output": {'apple': 2, 'orange': 1, 'banana': 1},
                "follow_up_probes": [
                    "Why should `stop_words` be defined as a set rather than a list? How does this affect time complexity?",
                    "How would your code handle punctuation attached to a stop word, e.g., `\"the,\"`? (Note: It's fine if it doesn't currently, just explain what would happen)."
                ],
                "big_o_explanation": "#### Stage 4: Stop Words Filter\n**Time Complexity:** `O(N)`. Checking membership in the `stop_words` set is `O(1)`, so applying it as a filter across the list of words adds no significant algorithmic overhead.\n**Space Complexity:** `O(N + K)` where `K` is the small constant size of the stop words set.",
                "full_explanation": r"""#### 1. Imports & Stop-Word Configuration

**`from collections import Counter`**
- `from collections` — accesses Python's standard `collections` module.
- `import Counter` — imports the frequency-counting `dict` subclass used after filtering.

**`stop_words = {"is", "the", "a"}`**
- `{"is", "the", "a"}` — set literal defining the lowercase words to exclude from the final frequency counts.
- Using a `set` rather than a `list` guarantees `O(1)` average-time membership tests for every word token scanned.
- All entries are lowercase so they match tokens consistently after `.lower()` normalization.

#### 2. Text Normalization & Filtering

**`all_text = " ".join(df["sentence"]).lower()`**
- `df["sentence"]` — selects all rows from the `"sentence"` Series.
- `" ".join(...)` — concatenates all sentences into one space-separated string so row boundaries remain word boundaries.
- `.lower()` — chains immediately to lowercase the entire corpus so capitalized stop words like `"The"` and `"A"` become `"the"` and `"a"` and are caught by `stop_words`.
- `all_text = ...` — stores the normalized combined text.

**`valid_words = [w for w in all_text.split() if w not in stop_words]`**
- `all_text.split()` — splits the normalized text on whitespace into individual lowercase words.
- `[w for w in ... if w not in stop_words]` — list comprehension iterating over each token `w` and retaining it only when `w not in stop_words` evaluates to `True` (`O(1)` hash-set lookup).
- `valid_words = ...` — stores the filtered list of non-stop words.

#### 3. Counting & Result Assembly

**`result = dict(Counter(valid_words))`**
- `Counter(valid_words)` — counts occurrences of each surviving word token in linear time.
- `dict(...)` — unwraps the `Counter` into a plain Python dictionary.
- `result = ...` — assigns the filtered frequency dictionary to `result`.

#### Putting It Together
The rows `["The apple is orange", "A banana", "apple"]` join and lowercase into `"the apple is orange a banana apple"`. Splitting produces `["the", "apple", "is", "orange", "a", "banana", "apple"]`. The comprehension drops `"the"`, `"is"`, and `"a"`, leaving `valid_words = ["apple", "orange", "banana", "apple"]`. `dict(Counter(valid_words))` returns `{'apple': 2, 'orange': 1, 'banana': 1}` in `result`."""
            }
        ]
    }
