import pandas as pd

def get_exercise():
    return {
        "levels": ['entry', 'mid'],
        "tags": ['python', 'pandas', 'strings', 'arrays'],
        "title": "Reverse Words",
        "subtitle": "Loops, Arrays / Lists",
        "description": "Given a column of sentences, reverse the order of the words in each sentence while keeping the words themselves intact. Multiple spaces should be reduced to a single space.",
        "data": pd.DataFrame({
            "sentence": [
                "Hello world", 
                "  Python   is awesome  ", 
                "Data Engineering prep"
            ]
        }),
        "allowed_modes": ["Python"],
        "hint_python": "Use the `.split()` method (with no arguments, it handles multiple spaces automatically) to break the sentence into a list of words. Reverse that list, and then join it back together with spaces.",
        "hint_sql": "Not applicable",
        "solution_python": """
def reverse_sentence(sentence):
    # split() without arguments handles multiple whitespaces automatically
    words = str(sentence).split()
    # Reverse the list of words and join with a single space
    return " ".join(words[::-1])

df["reversed"] = df["sentence"].apply(reverse_sentence)
result = df
""",
        "solution_sql": "Not applicable",
        "big_o_explanation": "Time Complexity: O(N) where N is the length of the string, as `split()` and `join()` both iterate through the entire string once. Space Complexity: O(N) primarily because we must allocate memory for the intermediate list of words and the newly constructed string.",
        "deep_dive": "String splitting and joining in Python happens in O(N) time complexity, where N is the length of the string. The list reversal `words[::-1]` also operates in O(K) where K is the number of words. The space complexity is O(N) to store the intermediate list of words and the new string.",
        # --- MULTI-STAGE INTERVIEW DATA ---
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Basic Reversal",
                "scenario": "Let's start simple. We have a column of strings where each string contains words separated by exactly one space. I'd like you to reverse the order of the words in each string.",
                "hint": "You can use the `.split(\" \")` method to turn the sentence into a list of words, reverse that list, and then join it back together.",
                "data": pd.DataFrame({
                    "sentence": [
                        "Hello world",
                        "Data Engineering prep",
                        "cats and dogs"
                    ]
                }),
                "evaluation_criteria": [
                    "Basic familiarity with string manipulation methods (`split`, `join`).",
                    "Knowledge of list reversal in Python (`[::-1]` or `reversed()`).",
                    "Using pandas `.apply()` or a lambda function to apply row-wise transformations."
                ],
                "solution_code": """\
def reverse_sentence(sentence):
    # Split by exact space since we assume clean data for now
    words = sentence.split(" ")
    return " ".join(words[::-1])

df["reversed"] = df["sentence"].apply(reverse_sentence)
result = df
""",
                "expected_output": pd.DataFrame({
                    "sentence": [
                        "Hello world",
                        "Data Engineering prep",
                        "cats and dogs"
                    ],
                    "reversed": [
                        "world Hello",
                        "prep Engineering Data",
                        "dogs and cats"
                    ]
                }),
                "big_o_explanation": "Time Complexity: O(N) where N is the number of characters. `.split(\" \")` takes O(N) time, reversing takes O(N/M) time (where M is average word length), and `.join()` takes O(N) time. Overall it's O(N). Space Complexity: O(N) to maintain the list of substrings and the rebuilt string.",
                "full_explanation": r"""#### 1. Sentence Reversal Function: `reverse_sentence`

**`def reverse_sentence(sentence):`**
- `def` — Python keyword declaring a reusable function applied to each sentence row.
- `reverse_sentence` — snake_case function name describing its transformation: reverse word order while keeping each word's internal characters unchanged.
- `(sentence)` — parameter accepting a cleanly formatted string whose words are separated by single spaces; `:` opens the function body.

**`words = sentence.split(" ")`**
- `words` — local variable storing the ordered list of extracted word tokens.
- `=` — binds the list returned by `.split(" ")` to `words`.
- `sentence.split(" ")` — splits `sentence` strictly on every literal single space `" "`; works cleanly here because Stage 1 guarantees no leading, trailing, or consecutive duplicate spaces (otherwise empty strings `""` would appear in `words`).

**`return " ".join(words[::-1])`**
- `return` — sends the reversed sentence string back to `.apply()`.
- `words[::-1]` — slice notation with omitted start/stop and step `-1`, creating a new list containing all elements of `words` in reverse order (from the last word back to index `0`).
- `" ".join(...)` — concatenates the reversed list of words with a single space `" "` between adjacent words, ensuring no extra leading or trailing space is added.

#### 2. DataFrame Application & Result Assembly

**`df["reversed"] = df["sentence"].apply(reverse_sentence)`**
- `df["reversed"]` — creates the new `"reversed"` column on `df` to store the word-reversed sentences.
- `=` — assigns the computed `Series` to that column.
- `df["sentence"]` — selects the source `Series` holding `"Hello world"`, `"Data Engineering prep"`, and `"cats and dogs"`.
- `.apply(reverse_sentence)` — calls `reverse_sentence(sentence)` once per row in `df["sentence"]`.

**`result = df`**
- `result` — output variable expected by the grading harness.
- `=` — binds `result` to the updated DataFrame `df` containing both `"sentence"` and `"reversed"`.

#### Putting It Together
Each string in `df["sentence"]` enters `reverse_sentence()`. `"Hello world"` splits into `["Hello", "world"]`, reverses via `[::-1]` to `["world", "Hello"]`, and joins into `"world Hello"`. `"Data Engineering prep"` becomes `["Data", "Engineering", "prep"]`, reverses to `["prep", "Engineering", "Data"]`, and joins into `"prep Engineering Data"`. `"cats and dogs"` yields `"dogs and cats"`. Pandas stores these three strings in `df["reversed"]` and assigns `df` to `result`.""",
                "follow_up_probes": [
                    "Time Complexity: What's the Big-O time complexity of your approach?",
                    "Space Complexity: How much extra memory does creating the list of words take?"
                ]
            },
            {
                "stage_number": 2,
                "title": "Irregular Spacing",
                "scenario": "Good. Now, real-world data is rarely perfectly formatted. Some sentences have leading or trailing spaces, or multiple consecutive spaces between words. We want to reduce all those down to a single space separating the reversed words.",
                "hint": "Instead of passing `\" \"` to `.split()`, what happens if you call `.split()` without any arguments?",
                "data": pd.DataFrame({
                    "sentence": [
                        "Hello world",
                        "  Python   is awesome  ",
                        "one  two   three",
                        "Data Engineering prep"
                    ]
                }),
                "evaluation_criteria": [
                    "Awareness of default behaviors of Python built-ins.",
                    "Understanding how to handle irregular whitespace clean-up automatically instead of writing complex regex checks."
                ],
                "solution_code": """\
def reverse_sentence(sentence):
    # split() without arguments handles arbitrary amounts of whitespace
    # and strips leading/trailing spaces automatically
    words = sentence.split()
    return " ".join(words[::-1])

df["reversed"] = df["sentence"].apply(reverse_sentence)
result = df
""",
                "expected_output": pd.DataFrame({
                    "sentence": [
                        "Hello world",
                        "  Python   is awesome  ",
                        "one  two   three",
                        "Data Engineering prep"
                    ],
                    "reversed": [
                        "world Hello",
                        "awesome is Python",
                        "three two one",
                        "prep Engineering Data"
                    ]
                }),
                "big_o_explanation": "Time Complexity: O(N). The `.split()` method internally trims trailing/leading spaces and handles multiple spaces, but it still parses the string in a single O(N) pass, effectively matching our prior solution's time complexity. Space Complexity: O(N) because the size of the intermediate array is still proportional to the number of words generated.",
                "full_explanation": r"""#### 1. Whitespace-Normalizing Reversal Function: `reverse_sentence`

**`def reverse_sentence(sentence):`**
- `def` — Python keyword declaring the row-wise sentence transformation function.
- `reverse_sentence` — function identifier applied to every sentence in `df["sentence"]`.
- `(sentence)` — input string parameter that may contain leading spaces, trailing spaces, or runs of multiple consecutive spaces; `:` opens the function body.

**`words = sentence.split()`**
- `words` — local list holding only the non-empty word tokens extracted from `sentence`.
- `=` — binds the list of clean words to `words`.
- `sentence.split()` — calling `.split()` with NO delimiter argument invokes Python's whitespace-splitting algorithm: it automatically strips leading and trailing whitespace and treats any run of consecutive whitespace characters as a single separator, preventing empty `""` tokens that `.split(" ")` would leave behind.

**`return " ".join(words[::-1])`**
- `return` — returns the normalized, word-reversed sentence to the caller.
- `words[::-1]` — reverse slice (`step = -1`) creating a new list ordered from the last word to the first word without mutating `words` in place.
- `" ".join(...)` — joins the reversed word tokens with exactly one space `" "` between each pair, guaranteeing normalized single-space separation and zero leading/trailing whitespace.

#### 2. DataFrame Application & Result Assembly

**`df["reversed"] = df["sentence"].apply(reverse_sentence)`**
- `df["reversed"]` — creates the `"reversed"` output column on `df`.
- `=` — writes the transformed `Series` into `df["reversed"]`.
- `df["sentence"].apply(reverse_sentence)` — applies `reverse_sentence` to every row of `df["sentence"]` (`"Hello world"`, `"  Python   is awesome  "`, `"one  two   three"`, `"Data Engineering prep"`).

**`result = df`**
- `result = df` — assigns the updated DataFrame to `result` for verification against `expected_output`.

#### Putting It Together
For `"  Python   is awesome  "`, `sentence.split()` trims the outer spaces and collapses the three interior spaces to produce `["Python", "is", "awesome"]`; `words[::-1]` reverses it to `["awesome", "is", "Python"]`, and `" ".join(...)` outputs `"awesome is Python"`. `"one  two   three"` collapses irregular gaps into `["one", "two", "three"]` and reverses to `"three two one"`. Clean sentences `"Hello world"` and `"Data Engineering prep"` reverse identically to `"world Hello"` and `"prep Engineering Data"`. All four outputs populate `df["reversed"]` and `result` receives `df`.""",
                "follow_up_probes": [
                    "Regex Alternative: If `.split()` didn't have this behavior built-in, how would you approach this using the `re` module?",
                    "Trailing Spaces: Does your current logic leave trailing spaces at the start or end of the reversed string?"
                ]
            },
            {
                "stage_number": 3,
                "title": "Type Safety & Edge Cases",
                "scenario": "Excellent. Finally, our data engineers noticed our pipeline occasionally crashes because some rows contain pure whitespace, empty strings, or even non-string numerical data. Let's make your function robust against these edge cases without failing.",
                "hint": "Ensure you explicitly convert the input to a string before treating it like one. Think about how `split()` handles empty or pure whitespace strings.",
                "data": pd.DataFrame({
                    "sentence": [
                        "Hello world",
                        "  Python   is awesome  ",
                        "Word",
                        "",
                        "   ",
                        12345
                    ]
                }),
                "evaluation_criteria": [
                    "Defensive programming.",
                    "Type coercion (`str()`).",
                    "Understanding that `.split()` on empty or whitespace strings evaluates safely to an empty list `[]`, and `' '.join([])` yields `\"\"`."
                ],
                "solution_code": """\
def reverse_sentence(sentence):
    # Cast to string to handle numeric types or None objects gracefully
    # split() handles the empty string/whitespace scenarios cleanly
    words = str(sentence).split()
    return " ".join(words[::-1])

df["reversed"] = df["sentence"].apply(reverse_sentence)
result = df
""",
                "expected_output": pd.DataFrame({
                    "sentence": [
                        "Hello world",
                        "  Python   is awesome  ",
                        "Word",
                        "",
                        "   ",
                        12345
                    ],
                    "reversed": [
                        "world Hello",
                        "awesome is Python",
                        "Word",
                        "",
                        "",
                        "12345"
                    ]
                }),
                "big_o_explanation": "Time Complexity: O(N). Converting primitive values using `str()` takes linear time proportional to the value's length. The remainder of the string parsing `split` and `join` maintains O(N) time complexity. Space Complexity: O(N) to handle the new typed intermediate string representations alongside the arrays.",
                "full_explanation": r"""#### 1. Type-Safe Reversal Function: `reverse_sentence`

**`def reverse_sentence(sentence):`**
- `def` — Python keyword declaring the defensive row-level sentence reversal function.
- `reverse_sentence` — function identifier invoked by pandas `.apply()` across a mixed-type column.
- `(sentence)` — untrusted row value that may be a normal string, a single word, an empty string `""`, pure whitespace `"   "`, or a non-string primitive such as `int` (`12345`); `:` starts the function body.

**`words = str(sentence).split()`**
- `words` — local list holding the extracted non-empty word tokens.
- `=` — binds the resulting word list to `words`.
- `str(sentence)` — built-in type coercion converting non-string values (like `12345`) into `"12345"` before calling `.split()`, preventing an `AttributeError: 'int' object has no attribute 'split'` on mixed-type Pandas `object` columns.
- `.split()` — argument-free whitespace split chained onto the coerced string: strips leading/trailing spaces, collapses multi-space runs, and safely returns an empty list `[]` for both `""` and whitespace-only strings like `"   "` without needing a separate `if` branch.

**`return " ".join(words[::-1])`**
- `return` — returns the reversed string result for the current row.
- `words[::-1]` — slice with step `-1` reversing the word list; safely returns `[]` when `words` is empty and `[words[0]]` when `words` has a single token.
- `" ".join(...)` — joins the reversed tokens with a single space `" "`; for an empty list `[]`, `" ".join([])` cleanly evaluates to `""`, and for a single-element list like `["12345"]`, it returns `"12345"` with no stray spaces.

#### 2. DataFrame Application & Result Assembly

**`df["reversed"] = df["sentence"].apply(reverse_sentence)`**
- `df["reversed"]` — creates the `"reversed"` column on `df` storing each row's safely transformed output.
- `=` — assigns the resulting `Series` into `df["reversed"]`.
- `df["sentence"].apply(reverse_sentence)` — passes each mixed-type entry in `df["sentence"]` through `reverse_sentence`.

**`result = df`**
- `result = df` — binds `result` to the updated DataFrame expected by the grading harness.

#### Putting It Together
Each row of `df["sentence"]` flows safely through `reverse_sentence()`. `"Hello world"` yields `"world Hello"`, `"  Python   is awesome  "` collapses whitespace and reverses to `"awesome is Python"`, and `"Word"` stays `"Word"`. Both `""` and `"   "` produce `words = []` from `.split()`, which slices to `[]` and joins to `""`. Finally, the integer `12345` is coerced by `str(12345)` into `"12345"`, splits into `["12345"]`, and returns `"12345"` without raising an `AttributeError`. All six outputs populate `df["reversed"]` and are assigned to `result`.""",
                "follow_up_probes": [
                    "Null Handling: Your solution casts to string, making `None` become `\"None\"`. Is there a scenario where you'd prefer to return `None` or an empty string instead? How would you implement that check?",
                    "In-place Reversal Challenge: In a lower-level language like C or C++, how would you perform this reversal in-place without allocating O(N) memory? (Hint: Reverse the entire string, then reverse each individual word)."
                ]
            }
        ]
    }
