import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['strings', 'aggregation', 'cte', 'sql', 'pandas'],
        "title": "Word Frequency",
        "subtitle": "GROUP BY, Common Table Expressions (CTEs), Pandas Aggregation",
        "description": "Write a query or script to calculate the frequency of each word in a given text body. Assume the text is a single string where words are separated by spaces. Return the result sorted by frequency descending.",
        "data": pd.DataFrame({
            "text": ["the sunny day is sunny and the day is good"]
        }),
        "table_name": "documents",
        "allowed_modes": ["SQL", "Python"],
        "hint_python": "Extract the single string, split it into a list of words, use `collections.Counter` to get the frequencies, and convert the result back to a DataFrame.",
        "hint_sql": "SQL isn't designed for splitting strings natively into rows. You would typically need a string-splitting function (like `STRING_SPLIT` in T-SQL or `unnest(string_to_array())` in Postgres) to turn the space-separated string into rows before grouping.",
        "solution_python": """
from collections import Counter

# Extract the single string from the dataframe
text = df["text"].iloc[0]

# Split into words and count
word_counts = Counter(text.split())

# Convert to DataFrame
result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])

# Sort by frequency descending
result = result.sort_values(by="frequency", ascending=False).reset_index(drop=True)
""",
        "solution_sql": """
-- Assuming PostgreSQL syntax for string splitting into rows
WITH SplitWords AS (
    SELECT unnest(string_split(text, ' ')) AS word
    FROM documents
)
SELECT 
    word,
    COUNT(*) as frequency
FROM SplitWords
GROUP BY word
ORDER BY frequency DESC;
""",
        "deep_dive": "Python is exceptionally well-suited for taking unstructured text and structuring it (splitting and counting). The `Counter` object makes this an O(N) operation where N is the number of characters/words. Relational databases require pivoting columns into rows (un-nesting) before they can perform their highly optimized `GROUP BY` aggregations.",
        "big_o_explanation": "Time Complexity: O(N) where N is the total number of characters across all words. Python's `string.split()` plus `collections.Counter` iterates over the string linearly to tokenize and hash. Sorting the final unique vocabulary takes O(V log V) where V is the number of unique words. Space Complexity: O(V) to store the vocabulary frequencies in the dictionary. Hashing string chunks continuously is the primary optimization rather than nested loop searching for word occurrences.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Word Frequency",
                "scenario": "Calculate the frequency of each word in a single string, returning the result sorted by frequency descending, then alphabetically.",
                "hint": "Python: split the string and use `collections.Counter`. SQL: Use `unnest(string_split(text, ' '))`.",
                "data": pd.DataFrame({
                    "text": ["apple banana apple"]
                }),
                "evaluation_criteria": [
                    "Ability to split strings into words",
                    "Familiarity with counting occurrences (e.g., Counter in Python, GROUP BY in SQL)",
                    "Basic sorting implementation"
                ],
                "solution_code": """\
from collections import Counter
import pandas as pd

text = df["text"].iloc[0]
word_counts = Counter(text.split())

result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])
result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)
""",
                "solution_sql": """\
WITH SplitWords AS (
    SELECT unnest(string_split(text, ' ')) AS word
    FROM documents
)
SELECT 
    word,
    COUNT(*) AS frequency
FROM SplitWords
GROUP BY word
ORDER BY frequency DESC, word ASC;
""",
                "full_explanation": r"""
#### 1. Imports

**`from collections import Counter`**
- `from collections import Counter` — imports Python's specialized hash-map subclass `Counter`, which tallies iterable element occurrences in `O(N)` time without manual dictionary initialization.

**`import pandas as pd`**
- `import pandas as pd` — imports Pandas under its standard `pd` alias so we can construct the final tabular `DataFrame`.

#### 2. Text Extraction & Word Counting

**`text = df["text"].iloc[0]`**
- `text =` — binds the single raw document string extracted from the DataFrame.
- `df["text"]` — selects the `"text"` `Series` from `df`.
- `.iloc[0]` — positional index lookup grabbing the first (and only) row's string (`"apple banana apple"`).

**`word_counts = Counter(text.split())`**
- `word_counts =` — stores the resulting `{word: count}` mapping (`Counter({'apple': 2, 'banana': 1})`).
- `text.split()` — splits the string on whitespace into the token list `["apple", "banana", "apple"]`.
- `Counter(...)` — iterates over the token list once, incrementing each word's integer count in a hash table.

#### 3. DataFrame Construction & Deterministic Sorting

**`result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])`**
- `result =` — initializes the output DataFrame expected by the grading harness.
- `word_counts.items()` — returns `(word, count)` key-value pairs (e.g., `[("apple", 2), ("banana", 1)]`) to serve as DataFrame rows.
- `columns=["word", "frequency"]` — assigns the exact required column names to those two tuple positions.

**`result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)`**
- `result =` — binds the sorted, cleanly indexed DataFrame.
- `.sort_values(...)` — orders rows using a primary and secondary sort key.
- `by=["frequency", "word"]` — sorts by `"frequency"` first, and breaks frequency ties alphabetically by `"word"`.
- `ascending=[False, True]` — orders `"frequency"` descending (`False`, most frequent words first) and `"word"` ascending (`True`, `A` to `Z` on ties).
- `.reset_index(drop=True)` — replaces the post-sort index with a clean `0, 1, ...` `RangeIndex` and discards the old index values.

#### Putting It Together
`df["text"].iloc[0]` extracts `"apple banana apple"`, `.split()` tokenizes it into `["apple", "banana", "apple"]`, and `Counter` tallies `{"apple": 2, "banana": 1}`. `pd.DataFrame(...)` turns those pairs into a 2-row table, and `.sort_values(...).reset_index(drop=True)` orders `"apple"` (`2`) ahead of `"banana"` (`1`) in `result`.
""",
                "full_explanation_sql": r"""
#### 1. Tokenization CTE: `SplitWords`

**`WITH SplitWords AS (`**
- `WITH SplitWords AS (` — opens a CTE that transforms the single space-delimited document string into one row per word token so SQL's set-based `GROUP BY` can count occurrences.

**`SELECT unnest(string_split(text, ' ')) AS word`**
- `SELECT` — projects the exploded word rows.
- `string_split(text, ' ')` — splits the `text` string on single spaces `' '` into an array/list of tokens (`['apple', 'banana', 'apple']`).
- `unnest(...)` — expands that array vertically into separate table rows (1 row per token).
- `AS word` — names the resulting single column `word`.

**`FROM documents`**
- `FROM documents` — reads the 1-row input table containing `text = 'apple banana apple'`.

**`)`**
- `)` — closes the `SplitWords` CTE.

#### 2. Frequency Aggregation & Deterministic Ordering

**`SELECT`**
- `SELECT` — starts the outer aggregation projection.

**`word,`**
- `word,` — outputs each unique token from `GROUP BY`.

**`COUNT(*) AS frequency`**
- `COUNT(*)` — counts how many exploded rows belong to each `word` bucket.
- `AS frequency` — aliases the count column to the required name `frequency`.

**`FROM SplitWords`**
- `FROM SplitWords` — queries the exploded 3-row token set (`'apple'`, `'banana'`, `'apple'`).

**`GROUP BY word`**
- `GROUP BY word` — collapses identical token rows into one bucket per unique word (`'apple'` and `'banana'`).

**`ORDER BY frequency DESC, word ASC;`**
- `ORDER BY` — sorts the aggregated result rows.
- `frequency DESC` — primary sort placing the highest-frequency words first.
- `, word ASC` — secondary alphabetical tie-breaker ordering equally frequent words `A` to `Z`; `;` terminates the statement.

#### Putting It Together
The grain begins at 1 document row (`'apple banana apple'`) in `documents`, explodes inside `SplitWords` to 3 token rows (`'apple'`, `'banana'`, `'apple'`), and collapses via `GROUP BY word` to 2 unique-word rows (`('apple', 2)` and `('banana', 1)`). `ORDER BY frequency DESC, word ASC` outputs `'apple'` first and `'banana'` second.
""",
                "expected_output": pd.DataFrame({
                    "word": ["apple", "banana"],
                    "frequency": [2, 1]
                }),
                "big_o_explanation": "Time Complexity: O(N + V log V). Splitting and traversing the string is O(N) for string length N. Counting is O(N). Sorting the resulting V unique words is O(V log V). Space Complexity: O(V) for the frequency dictionary structure. Using built-in hash maps like Python's `Counter` directly optimizes the frequency aggregation over manual list counting.",
                "follow_up_probes": [
                    "What is the time complexity of your solution?",
                    "How does `Counter` work under the hood in Python?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Multiple Documents",
                "scenario": "The input now contains multiple texts across different rows. Count the word frequency across the entire dataset.",
                "hint": "Python: Join all text strings together before splitting. SQL: unnest across all rows.",
                "data": pd.DataFrame({
                    "text": ["the sunny day", "is sunny and the", "day is good"]
                }),
                "evaluation_criteria": [
                    "Ability to iterate or join strings across multiple DataFrame rows",
                    "Understanding of how SQL CTEs natively process multiple rows"
                ],
                "solution_code": """\
from collections import Counter
import pandas as pd

# Concatenate all rows
all_text = " ".join(df["text"].dropna().tolist())
word_counts = Counter(all_text.split())

result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])
result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)
""",
                "solution_sql": """\
WITH SplitWords AS (
    SELECT unnest(string_split(text, ' ')) AS word
    FROM documents
    WHERE text IS NOT NULL
)
SELECT 
    word,
    COUNT(*) AS frequency
FROM SplitWords
GROUP BY word
ORDER BY frequency DESC, word ASC;
""",
                "full_explanation": r"""
#### 1. Imports

**`from collections import Counter`**
- `from collections import Counter` — imports Python's linear-time frequency counter so all tokens across every document are tallied in a single hash-map pass.

**`import pandas as pd`**
- `import pandas as pd` — imports Pandas under `pd` for DataFrame assembly and sorting.

#### 2. Multi-Row Concatenation & Word Counting

**`all_text = " ".join(df["text"].dropna().tolist())`**
- `all_text =` — stores one combined corpus string joining all document rows together.
- `df["text"]` — selects the `"text"` column containing multiple document rows (`"the sunny day"`, `"is sunny and the"`, `"day is good"`).
- `.dropna()` — drops any missing (`NaN`/`None`) rows before joining so `" ".join(...)` never raises `TypeError` on non-string values.
- `.tolist()` — converts the non-null Pandas `Series` into a plain Python list of strings.
- `" ".join(...)` — concatenates all document strings separated by a single space `" "` so the last word of one row never merges into the first word of the next row (e.g., `"day"` + `" "` + `"is"`, not `"dayis"`).

**`word_counts = Counter(all_text.split())`**
- `word_counts =` — stores the corpus-wide `{word: count}` dictionary.
- `all_text.split()` — splits the combined string on any whitespace into one flat list of all 10 words across the 3 documents.
- `Counter(...)` — counts every word occurrence across all rows in `O(N)` time.

#### 3. DataFrame Construction & Deterministic Sorting

**`result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])`**
- `result =` — constructs the output DataFrame from the counted vocabulary.
- `word_counts.items()` — produces `(word, count)` tuples for each unique word.
- `columns=["word", "frequency"]` — assigns the required output schema headers.

**`result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)`**
- `result =` — stores the sorted, cleanly indexed final DataFrame.
- `.sort_values(by=["frequency", "word"], ascending=[False, True])` — orders words by `"frequency"` descending (`False`) and breaks ties alphabetically by `"word"` ascending (`True`).
- `.reset_index(drop=True)` — resets the row index to `0..5` and drops the pre-sort index labels.

#### Putting It Together
The 3 document rows in `df["text"]` join into `"the sunny day is sunny and the day is good"`. Splitting produces 10 tokens, and `Counter` tallies `day: 2, is: 2, sunny: 2, the: 2, and: 1, good: 1`. Sorting by `frequency` descending then `word` ascending puts the four count-`2` words alphabetically (`"day"`, `"is"`, `"sunny"`, `"the"`) ahead of the two count-`1` words (`"and"`, `"good"`) in `result`.
""",
                "full_explanation_sql": r"""
#### 1. Multi-Document Tokenization CTE: `SplitWords`

**`WITH SplitWords AS (`**
- `WITH SplitWords AS (` — defines a CTE that explodes every non-null document row in `documents` into individual word rows.

**`SELECT unnest(string_split(text, ' ')) AS word`**
- `SELECT` — outputs one row per extracted word across all input documents.
- `string_split(text, ' ')` — splits each row's `text` value on `' '` into an array of words (evaluated independently for every row in `documents`).
- `unnest(...)` — flattens every document's word array into a single vertical stream of word rows.
- `AS word` — names the exploded token column `word`.

**`FROM documents`**
- `FROM documents` — scans all 3 document rows (`'the sunny day'`, `'is sunny and the'`, `'day is good'`).

**`WHERE text IS NOT NULL`**
- `WHERE text IS NOT NULL` — filters out any `NULL` document rows before splitting so `NULL` values do not enter the token stream or create a `NULL` word group.

**`)`**
- `)` — closes the `SplitWords` CTE.

#### 2. Corpus-Wide Aggregation & Ordering

**`SELECT`**
- `SELECT` — opens the final word-frequency projection.

**`word,`**
- `word,` — outputs each unique word across the entire dataset.

**`COUNT(*) AS frequency`**
- `COUNT(*)` — counts total appearances of `word` across all documents combined.
- `AS frequency` — aliases the count to `frequency`.

**`FROM SplitWords`**
- `FROM SplitWords` — reads the 10 exploded word rows produced across all 3 documents.

**`GROUP BY word`**
- `GROUP BY word` — groups identical words regardless of which document row they originated from, collapsing 10 tokens into 6 unique word buckets.

**`ORDER BY frequency DESC, word ASC;`**
- `ORDER BY frequency DESC, word ASC` — orders highest counts first (`2` before `1`) and sorts ties alphabetically (`'day'`, `'is'`, `'sunny'`, `'the'`, then `'and'`, `'good'`); `;` terminates the query.

#### Putting It Together
The grain moves from 3 document rows in `documents` -> 10 word-token rows inside `SplitWords` (3 + 4 + 3 words) -> 6 unique-word summary rows after `GROUP BY word`. `ORDER BY frequency DESC, word ASC` yields the exact 6-row output table.
""",
                "expected_output": pd.DataFrame({
                    "word": ["day", "is", "sunny", "the", "and", "good"],
                    "frequency": [2, 2, 2, 2, 1, 1]
                }),
                "big_o_explanation": "Time Complexity: O(N + V log V). Concatenating all text first takes O(N). Hashing is O(N). SQL handles this similarly by scanning each un-nested row and aggregating them via a hash/sort group by. Space Complexity: O(N) for creating the concatenated string in Python, plus O(V) for unique word counts. Concatenation allows a single continuous chunking action instead of looping repeatedly per document.",
                "follow_up_probes": [
                    "If we had a billion rows, would concatenating everything in memory be a good idea?",
                    "How would you optimize the Python solution for a very large dataset?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Case-Insensitivity & Missing Data",
                "scenario": "Real-world data is messy. Treat capital and lowercase words as the same word, and handle rows that contain missing text (NULL/None).",
                "hint": "Python: Drop missing rows using `.dropna()`, convert to lowercase `.str.lower()`. SQL: Use `LOWER()` and filter with `WHERE text IS NOT NULL`.",
                "data": pd.DataFrame({
                    "text": ["The sunny day", "is Sunny and the", None, "day Is good"]
                }),
                "evaluation_criteria": [
                    "String normalization (lowercasing)",
                    "Robustness against null values in aggregation inputs"
                ],
                "solution_code": """\
from collections import Counter
import pandas as pd

# Handle nulls and uppercase
all_text = " ".join(df["text"].dropna().str.lower().tolist())
word_counts = Counter(all_text.split())

result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])
result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)
""",
                "solution_sql": """\
WITH SplitWords AS (
    SELECT unnest(string_split(LOWER(text), ' ')) AS word
    FROM documents
    WHERE text IS NOT NULL
)
SELECT 
    word,
    COUNT(*) AS frequency
FROM SplitWords
GROUP BY word
ORDER BY frequency DESC, word ASC;
""",
                "full_explanation": r"""
#### 1. Imports

**`from collections import Counter`**
- `from collections import Counter` — imports Python's hash-map counter to tally normalized word occurrences in linear time.

**`import pandas as pd`**
- `import pandas as pd` — imports Pandas as `pd` to build and sort the output DataFrame.

#### 2. Null Filtering, Case Normalization & Word Counting

**`all_text = " ".join(df["text"].dropna().str.lower().tolist())`**
- `all_text =` — binds the single lowercased, null-free corpus string.
- `df["text"]` — selects the `"text"` column containing mixed-case strings and a `None` row (`["The sunny day", "is Sunny and the", None, "day Is good"]`).
- `.dropna()` — removes the `None` row first so downstream string operations and `" ".join(...)` do not fail or inject `"nan"`/`"None"` tokens.
- `.str.lower()` — vectorized Pandas string accessor converting every remaining string to lowercase so `"The"` and `"the"`, `"Sunny"` and `"sunny"`, and `"Is"` and `"is"` collapse to identical keys.
- `.tolist()` — extracts the cleaned `Series` into a Python list of strings.
- `" ".join(...)` — joins all document rows with a space `" "` delimiter so adjacent rows' boundary words stay separated.

**`word_counts = Counter(all_text.split())`**
- `word_counts =` — stores the normalized frequency table.
- `all_text.split()` — splits the lowercased corpus on whitespace into 10 normalized tokens.
- `Counter(...)` — counts occurrences of each lowercase word in one `O(N)` pass.

#### 3. DataFrame Construction & Deterministic Sorting

**`result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])`**
- `result =` — wraps the `(word, count)` pairs into a two-column DataFrame.
- `word_counts.items()` — yields each unique lowercase word paired with its integer frequency.
- `columns=["word", "frequency"]` — sets the exact column names required by the grader.

**`result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)`**
- `result =` — stores the final sorted DataFrame.
- `.sort_values(by=["frequency", "word"], ascending=[False, True])` — orders most frequent words first (`frequency` descending) and breaks ties alphabetically (`word` ascending).
- `.reset_index(drop=True)` — assigns a clean `0..5` sequential index and drops the pre-sort index labels.

#### Putting It Together
From the 4 input rows, `.dropna()` drops `None`, leaving 3 strings. `.str.lower()` turns `"The sunny day"`, `"is Sunny and the"`, and `"day Is good"` into lowercase, and `" ".join(...)` merges them into `"the sunny day is sunny and the day is good"`. `Counter` tallies `day: 2, is: 2, sunny: 2, the: 2, and: 1, good: 1`, and sorting produces the 6-row `result` DataFrame.
""",
                "full_explanation_sql": r"""
#### 1. Case-Normalized Tokenization CTE: `SplitWords`

**`WITH SplitWords AS (`**
- `WITH SplitWords AS (` — defines a CTE that filters out missing documents, normalizes casing, and explodes each string into individual word rows.

**`SELECT unnest(string_split(LOWER(text), ' ')) AS word`**
- `SELECT` — projects one lowercase token per row.
- `LOWER(text)` — folds uppercase letters to lowercase before splitting so `'The'`/`'the'`, `'Sunny'`/`'sunny'`, and `'Is'`/`'is'` become identical strings.
- `string_split(..., ' ')` — splits the lowercased document string on space `' '` into an array of words.
- `unnest(...)` — expands every document's word array into separate rows.
- `AS word` — aliases the resulting token column to `word`.

**`FROM documents`**
- `FROM documents` — scans all 4 input rows (3 mixed-case strings plus 1 `NULL` row).

**`WHERE text IS NOT NULL`**
- `WHERE text IS NOT NULL` — excludes the `NULL` row prior to `LOWER()` and `string_split()`, preventing `NULL` tokens from appearing in the output.

**`)`**
- `)` — closes the `SplitWords` CTE.

#### 2. Aggregation & Deterministic Ordering

**`SELECT`**
- `SELECT` — opens the final output projection.

**`word,`**
- `word,` — outputs each unique lowercase word.

**`COUNT(*) AS frequency`**
- `COUNT(*)` — counts how many times each normalized word occurred across all non-null documents.
- `AS frequency` — aliases the aggregate count to `frequency`.

**`FROM SplitWords`**
- `FROM SplitWords` — reads the 10 lowercase token rows produced by the CTE.

**`GROUP BY word`**
- `GROUP BY word` — collapses identical lowercase words into 6 unique word buckets (`'day'`, `'is'`, `'sunny'`, `'the'`, `'and'`, `'good'`).

**`ORDER BY frequency DESC, word ASC;`**
- `ORDER BY frequency DESC, word ASC` — ranks higher counts first (`2` before `1`) and orders tied counts alphabetically (`A` to `Z`); `;` ends the query.

#### Putting It Together
The table grain starts at 4 rows in `documents`. `WHERE text IS NOT NULL` filters out the `NULL` row (leaving 3 rows), `LOWER()` + `unnest(string_split(...))` expands those 3 rows into 10 lowercase word rows in `SplitWords`, and `GROUP BY word` collapses them into 6 final rows ordered by `frequency DESC, word ASC`.
""",
                "expected_output": pd.DataFrame({
                    "word": ["day", "is", "sunny", "the", "and", "good"],
                    "frequency": [2, 2, 2, 2, 1, 1]
                }),
                "big_o_explanation": "Time Complexity: O(N + V log V). Applying `.dropna()` and `.str.lower()` adds O(N) linear passes over the characters to standardize them before counting. Space Complexity: O(N) for the cleaned string copies in memory. While we do an extra pass over the data, linear passes scale excellently, and cleaning standardizes the dictionary hash space, likely reducing V (unique words).",
                "follow_up_probes": [
                    "What happens if there are Leading or Trailing spaces before/after missing data handling?",
                    "How would this change if we needed to preserve case for display but count them together?"
                ]
            },
            {
                "stage_number": 4,
                "title": "Punctuation & Irregular Spacing",
                "scenario": "Text frequently contains punctuation marks and multiple spaces. Strip out all punctuation before counting and ensure extra spaces don't produce empty words.",
                "hint": "Python: Use `re.sub(r'[^\\w\\s]', '', text)` to remove punctuation. SQL: Use `regexp_replace(text, '[^a-zA-Z0-9\\s]', '', 'g')`.",
                "data": pd.DataFrame({
                    "text": ["The sunny day!", "is Sunny, and the...", None, "day Is good.", "  extra   spaces  "]
                }),
                "evaluation_criteria": [
                    "Familiarity with Regex for basic text cleaning",
                    "Properly filtering out empty strings caused by extra spaces"
                ],
                "solution_code": """\
import re
from collections import Counter
import pandas as pd

all_text = " ".join(df["text"].dropna().str.lower().tolist())

# Remove punctuation
clean_text = re.sub(r'[^\\w\\s]', '', all_text)

word_counts = Counter(clean_text.split())

result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])
result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)
""",
                "solution_sql": """\
WITH CleanedText AS (
    SELECT text
    FROM documents
    WHERE text IS NOT NULL
),
ReplacedText AS (
    SELECT regexp_replace(LOWER(text), '[^a-z0-9\\s]', '', 'g') AS clean_text
    FROM CleanedText
),
SplitWords AS (
    SELECT unnest(string_split(clean_text, ' ')) AS word
    FROM ReplacedText
)
SELECT 
    word,
    COUNT(*) AS frequency
FROM SplitWords
WHERE word != ''
GROUP BY word
ORDER BY frequency DESC, word ASC;
""",
                "full_explanation": r"""
#### 1. Imports

**`import re`**
- `import re` — imports Python's regular expression engine so punctuation characters can be stripped with a single pattern substitution.

**`from collections import Counter`**
- `from collections import Counter` — imports Python's hash-map counter to tally cleaned word tokens in linear time.

**`import pandas as pd`**
- `import pandas as pd` — imports Pandas under `pd` for DataFrame creation and sorting.

#### 2. Null Removal, Lowercasing & Punctuation Stripping

**`all_text = " ".join(df["text"].dropna().str.lower().tolist())`**
- `all_text =` — stores one lowercased corpus string combining all non-null document rows.
- `df["text"]` — selects the `"text"` column containing punctuation, mixed casing, irregular spaces, and a `None` entry.
- `.dropna()` — removes the `None` row before string processing so `.join()` never raises `TypeError`.
- `.str.lower()` — folds all characters to lowercase so `"The"`/`"the"`, `"Sunny"`/`"sunny"`, and `"Is"`/`"is"` merge under one token.
- `.tolist()` — materializes the cleaned `Series` into a Python list of strings.
- `" ".join(...)` — joins rows with a space delimiter so boundary words across separate documents never concatenate.

**`clean_text = re.sub(r'[^\w\s]', '', all_text)`**
- `clean_text =` — binds the punctuation-free corpus string.
- `re.sub(pattern, repl, string)` — replaces every non-overlapping regex match across `all_text`.
- `r'[^\w\s]'` — raw regex character class: `^` negates the class, `\w` matches word characters (letters, digits, underscore), and `\s` matches whitespace; together it matches **any character that is neither a word character nor whitespace** (stripping `!`, `,`, `.`, `...`).
- `''` — empty replacement string that deletes every matched punctuation mark cleanly.
- `all_text` — the lowercased input string being sanitized.

#### 3. Whitespace-Resilient Tokenization & Counting

**`word_counts = Counter(clean_text.split())`**
- `word_counts =` — stores the `{word: count}` frequency dictionary.
- `clean_text.split()` — calling `.split()` with **no delimiter argument** automatically collapses consecutive spaces (`"  extra   spaces  "`) and strips leading/trailing whitespace, guaranteeing zero empty-string `""` tokens enter the counts.
- `Counter(...)` — counts all surviving tokens in a single `O(N)` pass.

#### 4. DataFrame Construction & Deterministic Sorting

**`result = pd.DataFrame(word_counts.items(), columns=["word", "frequency"])`**
- `result =` — converts the frequency dictionary into a two-column DataFrame.
- `word_counts.items()` — supplies `(word, count)` tuples as rows.
- `columns=["word", "frequency"]` — assigns the required output headers.

**`result = result.sort_values(by=["frequency", "word"], ascending=[False, True]).reset_index(drop=True)`**
- `result =` — stores the final sorted DataFrame expected by the evaluator.
- `.sort_values(by=["frequency", "word"], ascending=[False, True])` — orders most frequent words first (`frequency` descending) and breaks ties alphabetically (`word` ascending).
- `.reset_index(drop=True)` — resets the index to `0..7` and drops the pre-sort index labels.

#### Putting It Together
From 5 input rows, `.dropna()` drops `None`, `.str.lower()` normalizes casing, and `" ".join(...)` combines the 4 text rows. `re.sub(r'[^\w\s]', '', all_text)` removes `!`, `,`, `...`, and `.`, turning `"the sunny day! is sunny, and the... day is good.   extra   spaces  "` into `"the sunny day is sunny and the day is good   extra   spaces  "`. Calling `.split()` with no arguments drops all extra whitespace, yielding 12 clean words (`day`, `is`, `sunny`, `the` at count `2`; `and`, `extra`, `good`, `spaces` at count `1`), which sort into the 8-row `result`.
""",
                "full_explanation_sql": r"""
#### 1. Null-Filtering CTE: `CleanedText`

**`WITH CleanedText AS (`**
- `WITH CleanedText AS (` — opens the first stage of a 3-CTE cleaning pipeline, isolating null removal before regex and splitting logic.

**`SELECT text`**
- `SELECT text` — passes through the raw document text column.

**`FROM documents`**
- `FROM documents` — scans all 5 raw input rows (4 messy text rows plus 1 `NULL` row).

**`WHERE text IS NOT NULL`**
- `WHERE text IS NOT NULL` — removes the `NULL` row upfront so downstream regex and splitting functions operate exclusively on non-null strings.

**`),`**
- `),` — closes `CleanedText` and chains into `ReplacedText`.

#### 2. Case & Punctuation Normalization CTE: `ReplacedText`

**`ReplacedText AS (`**
- `ReplacedText AS (` — defines the second CTE responsible for lowercasing and stripping punctuation.

**`SELECT regexp_replace(LOWER(text), '[^a-z0-9\s]', '', 'g') AS clean_text`**
- `LOWER(text)` — normalizes all letters to lowercase first so the regex pattern only needs lowercase `a-z`.
- `regexp_replace(..., '[^a-z0-9\s]', '', 'g')` — substitutes every character outside lowercase letters (`a-z`), digits (`0-9`), and whitespace (`\s`) with `''` (empty string); the `'g'` (global) flag ensures **all** punctuation occurrences in each row (`!`, `,`, `...`, `.`) are stripped rather than only the first match.
- `AS clean_text` — aliases the sanitized text column for the splitting step.

**`FROM CleanedText`**
- `FROM CleanedText` — reads the 4 non-null rows from stage 1.

**`),`**
- `),` — closes `ReplacedText` and chains into `SplitWords`.

#### 3. Tokenization CTE: `SplitWords`

**`SplitWords AS (`**
- `SplitWords AS (` — defines the third CTE that explodes cleaned strings into individual candidate word rows.

**`SELECT unnest(string_split(clean_text, ' ')) AS word`**
- `string_split(clean_text, ' ')` — splits each row strictly on a single literal space `' '`; note that leading, trailing, or consecutive spaces (like `'  extra   spaces  '`) produce empty string `''` elements in the array.
- `unnest(...)` — expands each array into vertical rows (1 row per element, including any `''` artifacts from consecutive spaces).
- `AS word` — names the token column `word`.

**`FROM ReplacedText`**
- `FROM ReplacedText` — reads the 4 punctuation-free rows from stage 2.

**`)`**
- `)` — closes the `SplitWords` CTE.

#### 4. Empty-Token Filtering, Aggregation & Ordering

**`SELECT`**
- `SELECT` — opens the final frequency table projection.

**`word,`**
- `word,` — outputs each unique non-empty word.

**`COUNT(*) AS frequency`**
- `COUNT(*)` — counts total occurrences of each word across all documents.
- `AS frequency` — aliases the count column to `frequency`.

**`FROM SplitWords`**
- `FROM SplitWords` — scans all exploded tokens (including empty-string tokens caused by multiple spaces).

**`WHERE word != ''`**
- `WHERE word != ''` — crucial guard discarding every empty string `''` generated when `string_split(..., ' ')` splits consecutive or leading/trailing spaces in `'  extra   spaces  '`.

**`GROUP BY word`**
- `GROUP BY word` — collapses the 12 valid word tokens into 8 unique word buckets.

**`ORDER BY frequency DESC, word ASC;`**
- `ORDER BY frequency DESC, word ASC` — orders the 8 unique words by count descending (`2` before `1`) and alphabetically ascending on ties (`'day'`, `'is'`, `'sunny'`, `'the'`, then `'and'`, `'extra'`, `'good'`, `'spaces'`); `;` terminates the query.

#### Putting It Together
The grain begins at 5 raw rows in `documents` -> shrinks to 4 non-null rows in `CleanedText` -> stays 4 sanitized rows in `ReplacedText` (punctuation stripped, lowercased) -> expands in `SplitWords` to 18 token rows (12 real words plus 6 empty `''` tokens from `'  extra   spaces  '`) -> shrinks via `WHERE word != ''` to 12 real word rows -> collapses via `GROUP BY word` to 8 unique-word rows ordered by `frequency DESC, word ASC`.
""",
                "expected_output": pd.DataFrame({
                    "word": ["day", "is", "sunny", "the", "and", "extra", "good", "spaces"],
                    "frequency": [2, 2, 2, 2, 1, 1, 1, 1]
                }),
                "big_o_explanation": "Time Complexity: O(N + V log V). Regular Expression substitutions add a heavy constant factor to the O(N) traversal for string cleanup, scanning each character for punctuation matches. Overall complexity remains linear with respect to text length. Space Complexity: O(N) to hold string copies during text mutation. Batching transformations (lower-casing, regex replacement) iteratively keeps memory bounds linear instead of blowing up memory with Cartesian character matches.",
                "follow_up_probes": [
                    "What kind of performance impact does the regex replacement introduce?",
                    "How would you handle word variations like 'run', 'running', 'ran' (stemming/lemmatization) if requested later?"
                ]
            }
        ]
    }
