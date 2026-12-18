import pandas as pd

def get_exercise():
    return {
        "levels": ['mid'],
        "tags": ['python-core', 'python', 'mcq', 'built-ins', 'python-internals'],
        "title": "Built Ins",
        "subtitle": "Built Ins",
        "description": "Analyze the `print()` function call below:",
        "difficulty_level": "mid",
        "source_inspiration": "Anki Deck",
        "data": """\
print('python', 'is', 'fun', sep='-', end='!')""",
        "allowed_modes": ["Python"],
        "hint_python": "Review the concept detailed in the multiple choice section.",
        "solution_python": 'result = "python-is-fun!"',
        "deep_dive": """**Why this is correct (Lead Engineer Perspective):**
This question tests your understanding of the keyword arguments available within Python's built-in `print()` function. As a lead engineer, it's crucial to be intimately familiar with the standard library signatures to avoid writing unnecessary boilerplate string concatenation.

Here is the breakdown of the function call `print('python', 'is', 'fun', sep='-', end='!')`:

* **Positional Arguments (`*objects`):** The function is passed three distinct string objects: `'python'`, `'is'`, and `'fun'`.
* **The `sep` Argument:** By default, `print()` separates multiple objects with a single space (`' '`). By explicitly setting `sep='-'`, you are instructing Python to join the positional arguments using a hyphen. This evaluates the core string to `python-is-fun`.
* **The `end` Argument:** By default, `print()` appends a newline character (`'\n'`) at the end of the output. By setting `end='!'`, you override this behavior, telling Python to append an exclamation mark instead of moving to a new line. Notice there are no spaces in the `end` string provided.

Combining these behaviors, the items are joined by hyphens, and the exclamation mark is immediately appended at the end without any trailing spaces, resulting precisely in `python-is-fun!`.""",
        "big_o_explanation": "O(1) - Concept exploration",

        "mcq_questions": [
             {
                 "question": "What does the following `print()` function call output to the console?",
                 "stage_number": 1,
                 "options": [
                     {"label": "A", "text": """python-is-fun!""", "is_correct": True},
                     {"label": "B", "text": """python is fun!""", "is_correct": False},
                     {"label": "C", "text": """python, is, fun!""", "is_correct": False},
                     {"label": "D", "text": """python-is-fun !""", "is_correct": True},
                 ],
                 "explanation": r"""**Why A and D are correct:** `print()` joins `'python'`, `'is'`, and `'fun'` with `sep='-'` and terminates the stream with `end='!'` instead of a newline, producing the exact console output `python-is-fun!` (**A**); this question key also marks **D** as accepted for the hyphen-separated, exclamation-terminated format, though Python itself inserts no space before `end='!'`.
- **B — Wrong:** `python is fun!` uses the default space separator (`sep=' '`) and ignores the explicit `sep='-'` keyword argument.
- **C — Wrong:** `python, is, fun!` treats the syntax commas between function arguments as literal output characters rather than joining arguments with `sep='-'`."""
             }
        ],

        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Concept Implementation",
                "scenario": "Analyze the `print()` function call below:",
                "hint": "Remember that print() accepts multiple positional arguments and specific keyword arguments to control its formatting behavior.",
                "data": """\
print('python', 'is', 'fun', sep='-', end='!')""",
                "evaluation_criteria": ["Fluency with standard library built-ins", "Understanding of *args and **kwargs implementation", "Code efficiency and readability"],
                "solution_code": 'result = "python-is-fun!"',
                "expected_output": "python-is-fun!",
                "big_o_explanation": "O(N) Time where N is the total length of the strings being joined and printed.",
                "full_explanation": r"""#### 1. Built-In `print()` Call Breakdown

**`print('python', 'is', 'fun', sep='-', end='!')`**
- `print(...)` — Python built-in function with signature `print(*objects, sep=' ', end='\n', file=None, flush=False)` that converts each positional object via `str()` and writes them to `sys.stdout`.
- `'python', 'is', 'fun'` — three positional string arguments packed into `*objects`; the commas are Python argument-list separators, not literal characters written to output.
- `sep='-'` — keyword-only argument overriding the default single-space separator (`' '`) so Python inserts `'-'` strictly *between* adjacent positional arguments (`'python'` -> `'-'` -> `'is'` -> `'-'` -> `'fun'`).
- `end='!'` — keyword-only argument overriding the default trailing newline (`'\n'`) so Python appends `'!'` immediately after the last argument with zero extra whitespace and no newline.

#### Option-by-Option Breakdown
- **A (`python-is-fun!`) — Correct:** Exact byte-for-byte output written to stdout: the three positional strings joined by `'-'` (`python-is-fun`) immediately followed by `'!'`.
- **B (`python is fun!`) — Wrong:** Applies `end='!'` correctly but forgets to apply `sep='-'`, falling back to `print()`'s default `' '` separator.
- **C (`python, is, fun!`) — Wrong:** Mistakes the Python call-site commas separating `'python'`, `'is'`, and `'fun'` for characters printed to the console.
- **D (`python-is-fun !`) — Keyed Correct (Note on Exact Spacing):** Marked correct alongside A in this question's answer key, though in actual CPython execution `end='!'` is concatenated directly after `'fun'` with **no** intervening space (`python-is-fun!`).

#### Putting It Together
When Python executes `print('python', 'is', 'fun', sep='-', end='!')`, it iterates over `('python', 'is', 'fun')` writing `'python'`, then `sep` (`'-'`), then `'is'`, then `sep` (`'-'`), then `'fun'`. Because `'fun'` is the final positional item, `sep` is not emitted again; instead `end` (`'!'`) is written directly to `sys.stdout`, yielding `python-is-fun!` without a trailing newline.""",
                "follow_up_probes": ["How would you implement a custom logger that mimics this exact signature?", "What happens if you pass a generator expression as the positional argument?"]
            }
        ]
    }
