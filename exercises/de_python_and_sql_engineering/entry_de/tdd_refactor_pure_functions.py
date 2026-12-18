import pandas as pd


def get_exercise():
    raw_records_s1 = [
        {"order_id": "  O-1 ", "amount": "$49.50"},
        {"order_id": "O-2", "amount": " -10.00 "},
        {"order_id": "O-3", "amount": None},
        {"order_id": "O-4", "amount": "120.25"},
    ]

    raw_records_s2 = [
        {"order_id": "O-1", "amount": "$10.00", "region": "us-east"},
        {"order_id": "O-2", "amount": "25.00"},
        {"order_id": "O-1", "amount": "$15.00", "region": "us-west"},
        {"order_id": "O-3", "amount": "0.00", "region": None},
    ]

    raw_records_s3 = [
        {"order_id": "O-1", "order_date": "2024-03-01", "amount": 50.0},
        {"order_id": "O-2", "order_date": "2024-03-03", "amount": 75.0},
        {"order_id": "O-3", "order_date": "2024-03-10", "amount": 100.0},
        {"order_id": "O-4", "order_date": "2024-03-11", "amount": 20.0},
    ]

    raw_records_s4 = [
        {"invoice_id": "INV-1", "raw_amount": "$1,250.50"},
        {"invoice_id": "INV-2", "raw_amount": " 42.00 "},
        {"invoice_id": "INV-3", "raw_amount": "N/A"},
        {"invoice_id": "INV-4", "raw_amount": None},
        {"invoice_id": "INV-5", "raw_amount": ""},
    ]

    return {
        "levels": ['entry'],
        "tags": ['tdd', 'refactoring', 'testing', 'pure-functions', 'dependency-injection', 'python'],
        "title": "TDD Refactoring: Pure & Deterministic Functions",
        "subtitle": "Red-Green-Refactor, Pure Functions, Edge-Case Assertions, Dependency Injection",
        "description": (
            "Practice Test-Driven Development (TDD) refactoring on messy data-cleaning logic. "
            "You will extract pure, side-effect-free transformation functions, lock down bug fixes with "
            "regression assertions first, and inject time dependencies so tests never flake."
        ),
        "difficulty_level": "entry",
        "source_inspiration": "Python Data Engineering Pair-Programming & TDD Refactoring Screen",
        "data": pd.DataFrame(raw_records_s1),
        "table_name": "raw_orders",
        "extra_tables": {"raw_records": raw_records_s1},
        "allowed_modes": ["Python"],
        "hint_python": (
            "Write a pure function `normalize_orders(records)` that parses cleaned amount strings into floats, "
            "skips `None` or negative amounts, strips whitespace on `order_id`, and returns a clean list of dicts (or DataFrame). "
            "Verify it with `assert` checks before assigning `result`."
        ),
        "solution_python": """\
def parse_amount(raw):
    if raw is None:
        return None
    cleaned = str(raw).strip().replace("$", "").replace(",", "")
    if not cleaned:
        return None
    value = float(cleaned)
    return value if value >= 0 else None


def normalize_orders(records):
    cleaned = []
    for rec in records:
        amount = parse_amount(rec.get("amount"))
        if amount is None:
            continue
        cleaned.append({
            "order_id": str(rec["order_id"]).strip(),
            "amount": amount,
        })
    return cleaned


# TDD assertions (Red -> Green -> Refactor)
assert parse_amount("$49.50") == 49.5
assert parse_amount(" -10.00 ") is None
assert parse_amount(None) is None

result = pd.DataFrame(normalize_orders(raw_records))
""",
        "deep_dive": (
            "**Why TDD matters in Data Engineering:**\n"
            "Legacy ETL scripts often mix file/database I/O, wall-clock calls (`date.today()`), and business rules in one giant loop. "
            "The TDD refactor workflow is:\n"
            "1. **Red:** Write fast unit assertions describing the exact contract (including edge cases like `None`, negative amounts, missing keys).\n"
            "2. **Green:** Extract pure functions that take plain inputs and return new outputs without mutating globals or reading external state.\n"
            "3. **Refactor:** Simplify helpers (like `parse_amount`) and inject non-deterministic dependencies (`as_of_date`) while keeping all assertions green.\n"
            "4. **Financial Precision (`Decimal` vs. `float`):** For currency parsing, prefer `decimal.Decimal` over binary `float` (`0.1 + 0.2 != 0.3`), treat `'N/A'`/`''`/`None` as missing, and explicitly raise `ValueError` on malformed or non-finite (`'NaN'`, `'Infinity'`) strings."
        ),
        "big_o_explanation": (
            "**Time:** O(N) single pass over input records.\n"
            "**Space:** O(N) to build the new immutable output list without mutating caller inputs."
        ),
        "mcq_questions": [
            {
                "question": "In the Red-Green-Refactor TDD cycle, what should you do FIRST when refactoring a buggy ETL calculation?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Rewrite the entire pipeline from scratch and run it against production", "is_correct": False},
                    {"label": "B", "text": "Write a failing automated test reproducing the bug or locking down expected edge-case behavior", "is_correct": True},
                    {"label": "C", "text": "Optimize the algorithm's Big-O complexity before checking correctness", "is_correct": False},
                    {"label": "D", "text": "Delete existing unit tests that might fail during refactoring", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Writing a failing test first ('Red') proves your test actually detects the defect and locks down the expected contract as a safety net before refactoring.\n"
                    "- **A — Wrong:** Rewriting from scratch against production risks silent data corruption and regressions with zero automated verification.\n"
                    "- **C — Wrong:** Optimizing Big-O before proving correctness can optimize buggy behavior and skips the Red-Green contract.\n"
                    "- **D — Wrong:** Deleting failing unit tests removes the exact regression guardrails that TDD depends on."
                ),
            },
            {
                "question": "Why does extracting pure functions make data pipelines dramatically easier to test?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Pure functions automatically run in parallel across Spark clusters", "is_correct": False},
                    {"label": "B", "text": "Given the same input they always return the same output with no side effects, so tests need no live database, network, or disk", "is_correct": True},
                    {"label": "C", "text": "Pure functions never raise exceptions on malformed inputs", "is_correct": False},
                    {"label": "D", "text": "Pure functions skip Python type checking at runtime", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Pure functions have deterministic input-to-output behavior with zero external side effects, letting unit tests run in milliseconds against tiny in-memory fixtures without databases or fragile mocks.\n"
                    "- **A — Wrong:** Purity makes code safer to parallelize, but Python functions do not automatically distribute across Spark clusters.\n"
                    "- **C — Wrong:** Pure functions can still raise deterministic exceptions (like `ValueError`) on malformed inputs.\n"
                    "- **D — Wrong:** Python does not enforce type hints at runtime regardless of whether a function is pure."
                ),
            },
            {
                "question": "An ETL function calls `datetime.date.today()` directly inside its filter logic. How should you refactor it for TDD?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Hardcode today's date in the unit test and update the test every morning", "is_correct": False},
                    {"label": "B", "text": "Pass `as_of_date` as an explicit parameter (dependency injection) so tests pass a fixed date and backfills work identically", "is_correct": True},
                    {"label": "C", "text": "Remove date filtering from unit tests completely", "is_correct": False},
                    {"label": "D", "text": "Use `time.sleep()` to align test runs with midnight UTC", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Injecting `as_of_date` makes unit tests 100% deterministic forever while enabling the exact same function to run historical backfills for any logical date.\n"
                    "- **A — Wrong:** Hardcoding today's date breaks tests every midnight and requires constant manual edits.\n"
                    "- **C — Wrong:** Dropping date-filter tests leaves off-by-one boundary bugs and future-date leaks completely untested.\n"
                    "- **D — Wrong:** Calling `time.sleep()` creates slow, flaky tests and still fails across timezones and backfills."
                ),
            },
            {
                "question": "Why should a currency-parsing pure function return `decimal.Decimal` (and guard `val.is_finite()`) instead of `float` for financial pipelines?",
                "stage_number": 4,
                "options": [
                    {"label": "A", "text": "Python `float` cannot parse strings containing commas even after `.replace(',', '')`", "is_correct": False},
                    {"label": "B", "text": "`Decimal` avoids binary floating-point rounding drift (`0.1 + 0.2 != 0.3`), and checking `.is_finite()` rejects `'NaN'`/`'Infinity'` strings that `Decimal()` otherwise accepts without raising `InvalidOperation`", "is_correct": True},
                    {"label": "C", "text": "`Decimal` is faster than C floats for matrix multiplication", "is_correct": False},
                    {"label": "D", "text": "`Decimal` automatically converts currencies using live FX rates", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Base-10 `Decimal` eliminates IEEE-754 binary rounding drift (`0.1 + 0.2 != 0.3`), and checking `.is_finite()` blocks `'NaN'`/`'Infinity'` strings that `Decimal()` otherwise accepts without raising `InvalidOperation`.\n"
                    "- **A — Wrong:** Python `float('1250.50')` parses cleanly once commas are stripped; the issue is binary precision drift, not parsing.\n"
                    "- **C — Wrong:** `Decimal` is slower than hardware-accelerated C floats and is not designed for matrix multiplication.\n"
                    "- **D — Wrong:** `Decimal` is a numeric precision type only and has no built-in FX rate conversion."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Extract Pure Normalization Function",
                "scenario": (
                    "A legacy script parses `raw_records` inline and crashes on `None` amounts while letting negative amounts slip through. "
                    "Refactor this into a pure function `normalize_orders(records)` (plus a helper `parse_amount(raw)`) that:\n"
                    "1. Strips whitespace from `order_id`.\n"
                    "2. Strips whitespace and `$`/`,` from `amount` and converts to `float`.\n"
                    "3. Drops records where `amount` is `None` or `< 0`.\n"
                    "4. Passes unit assertions for `parse_amount` and assigns `result = pd.DataFrame(normalize_orders(raw_records))`."
                ),
                "hint": "Write `parse_amount(raw)` returning `float | None`, write assertions on edge cases, then map over `raw_records`.",
                "data": pd.DataFrame(raw_records_s1),
                "table_name": "raw_orders",
                "extra_tables": {"raw_records": raw_records_s1},
                "evaluation_criteria": [
                    "Separates `parse_amount` helper from collection-level `normalize_orders`",
                    "Does not mutate input dictionaries in place",
                    "Handles `None`, whitespace, `$` prefix, and negative amounts cleanly",
                ],
                "solution_code": """\
def parse_amount(raw):
    if raw is None:
        return None
    cleaned = str(raw).strip().replace("$", "").replace(",", "")
    if not cleaned:
        return None
    value = float(cleaned)
    return value if value >= 0 else None


def normalize_orders(records):
    cleaned = []
    for rec in records:
        amount = parse_amount(rec.get("amount"))
        if amount is None:
            continue
        cleaned.append({
            "order_id": str(rec["order_id"]).strip(),
            "amount": amount,
        })
    return cleaned


assert parse_amount("$49.50") == 49.5
assert parse_amount(" -10.00 ") is None
assert parse_amount(None) is None

result = pd.DataFrame(normalize_orders(raw_records))
""",
                "full_explanation": r"""#### 1. Helper Function: `parse_amount`

**`def parse_amount(raw):`**
- `def` — Python keyword declaring a reusable function.
- `parse_amount` — descriptive snake_case identifier isolating single-value currency parsing from collection iteration.
- `(raw)` — single parameter accepting an untrusted amount value (`str`, `int`, `float`, or `None`); `:` opens the indented function body.

**`if raw is None:`**
- `if` — conditional guard clause executed before any string coercion.
- `raw` — parameter value being validated.
- `is None` — identity check against Python's `None` singleton (preferred over `== None`); stops `str(None)` from turning missing input into the literal string `"None"`.

**`return None`**
- `return` — exits `parse_amount` immediately.
- `None` — explicit sentinel signaling to the caller that this record has no valid amount and should be skipped.

**`cleaned = str(raw).strip().replace("$", "").replace(",", "")`**
- `cleaned =` — binds the normalized string to a local variable without mutating `raw`.
- `str(raw)` — converts numeric or string inputs into a `str` so string methods work uniformly.
- `.strip()` — removes leading and trailing whitespace (e.g., `" -10.00 "` becomes `"-10.00"`).
- `.replace("$", "")` — strips dollar currency prefixes (e.g., `"$49.50"` becomes `"49.50"`).
- `.replace(",", "")` — strips thousands separators (e.g., `"1,250.50"` becomes `"1250.50"`), chained left-to-right on each returned string.

**`if not cleaned:`**
- `if` — conditional branch checking for empty input after stripping.
- `not cleaned` — evaluates `True` when `cleaned` is `""` (empty string is falsy), catching blank or symbol-only inputs like `"   "` or `"$"`.

**`return None`**
- `return None` — exits early with `None` instead of letting `float("")` raise a `ValueError`.

**`value = float(cleaned)`**
- `value =` — stores the parsed numeric amount.
- `float(cleaned)` — built-in constructor converting the cleaned numeric string (e.g., `"49.50"`) into a floating-point number (`49.5`).

**`return value if value >= 0 else None`**
- `return` — returns the result of the conditional (ternary) expression.
- `value if value >= 0 else None` — inline conditional keeping zero and positive amounts (`>= 0`, so `0.0` is valid) while rejecting negative values like `-10.0` by returning `None`.

#### 2. Core Pure Function: `normalize_orders`

**`def normalize_orders(records):`**
- `def` — declares the collection-level transformation function.
- `normalize_orders` — function name communicating batch order normalization.
- `(records)` — accepts an iterable of raw order dictionaries without relying on global state; `:` begins the body.

**`cleaned = []`**
- `cleaned = []` — initializes a brand-new empty `list` accumulator so caller input dictionaries and lists are never mutated in place.

**`for rec in records:`**
- `for` / `in` — loop construct iterating sequentially over every element in `records`.
- `rec` — loop variable bound to the current raw order `dict`; `:` opens the loop block.

**`amount = parse_amount(rec.get("amount"))`**
- `amount =` — stores the parsed `float` or `None` for the current record.
- `rec.get("amount")` — safe dictionary lookup returning `None` (instead of raising `KeyError`) if the `"amount"` key is absent.
- `parse_amount(...)` — delegates single-field parsing to the pure helper defined above.

**`if amount is None:`**
- `if amount is None:` — explicit `None` identity guard (crucial: never use `if not amount:`, which would mistakenly drop a valid `0.0` amount!).

**`continue`**
- `continue` — skips the rest of the loop body and advances directly to the next `rec`, filtering invalid/negative/missing rows out.

**`cleaned.append({ "order_id": str(rec["order_id"]).strip(), "amount": amount })`**
- `cleaned.append(...)` — appends one newly allocated normalized dictionary to the output list.
- `{ ... }` — dictionary literal creating a fresh copy rather than mutating `rec`.
- `"order_id": str(rec["order_id"]).strip()` — indexes the required `"order_id"` key via `rec["order_id"]`, converts to `str`, and strips leading/trailing spaces (`"  O-1 "` becomes `"O-1"`).
- `"amount": amount` — stores the validated `float` under key `"amount"`; trailing `,` is idiomatic Python for clean multi-line diffs.

**`return cleaned`**
- `return cleaned` — returns the completed list of clean order dictionaries to the caller.

#### 3. TDD Assertions (Red -> Green -> Refactor)

**`assert parse_amount("$49.50") == 49.5`**
- `assert` — raises `AssertionError` if the condition evaluates `False`, locking down the happy path.
- `parse_amount("$49.50") == 49.5` — verifies currency symbol stripping and `float` conversion.

**`assert parse_amount(" -10.00 ") is None`**
- `assert` — verifies whitespace stripping plus negative-amount rejection.
- `is None` — checks exact `None` return sentinel.

**`assert parse_amount(None) is None`**
- `assert` — verifies `None` guard prevents `str(None)` bugs and returns `None`.

#### 4. Execution & Result Assembly

**`result = pd.DataFrame(normalize_orders(raw_records))`**
- `normalize_orders(raw_records)` — runs the pure transformation on the injected `raw_records` list.
- `pd.DataFrame(...)` — converts the list of uniform dicts into a two-column Pandas DataFrame (`order_id`, `amount`).
- `result =` — assigns the final DataFrame to the expected `result` variable checked by the grading harness.

#### Putting It Together
Each dict in `raw_records` flows through `normalize_orders()`, which calls `parse_amount()` on `"amount"`: `"  O-1 "` with `"$49.50"` becomes `{"order_id": "O-1", "amount": 49.5}`; `O-2` (`" -10.00 "`) and `O-3` (`None`) both return `None` from `parse_amount()` and are dropped by `continue`; `O-4` (`"120.25"`) becomes `{"order_id": "O-4", "amount": 120.25}`. After the three `assert` checks pass, `pd.DataFrame(...)` wraps the two surviving dicts into `result`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": ["O-1", "O-4"],
                    "amount": [49.5, 120.25],
                }),
                "big_o_explanation": "**Time:** O(N) linear scan. **Space:** O(N) new list of cleaned records.",
                "follow_up_probes": [
                    "What happens if an incoming `amount` is `'N/A'` or `'free'`? How would you write a failing test for malformed strings?",
                    "Why is returning a new dict per record better than mutating `rec['amount'] = ...` in place?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Regression Test First: Missing Keys & Duplicate IDs",
                "scenario": (
                    "Production reported two bugs in `raw_records`: (1) some records omit `'region'` or set it to `None`, "
                    "and (2) duplicate `order_id`s appear when upstream retries (`O-1` appears twice with `$10.00` then `$15.00`). "
                    "Refactor `normalize_orders(records)` so that:\n"
                    "- Missing or `None` `region` defaults to `'UNKNOWN'`.\n"
                    "- Duplicate `order_id`s keep the **last** valid record (preserving order by `order_id` ascending in the final DataFrame).\n"
                    "- Include regression assertions verifying both fixes, and assign `result` to the cleaned DataFrame (`order_id`, `amount`, `region`)."
                ),
                "hint": "Store normalized rows in a dict keyed by `order_id` (`deduped[oid] = ...`) so later valid records overwrite earlier ones, then sort by `order_id`.",
                "data": pd.DataFrame(raw_records_s2),
                "table_name": "raw_orders",
                "extra_tables": {"raw_records": raw_records_s2},
                "evaluation_criteria": [
                    "Defaults both missing key and explicit `None` region to `'UNKNOWN'` (`rec.get('region') or 'UNKNOWN'`)",
                    "Keeps `$0.00` as a valid non-negative amount (`>= 0`, not falsy `if amount:`!)",
                    "Deduplicates `O-1` keeping the latest `$15.00` / `'us-west'` record deterministically",
                ],
                "solution_code": """\
def parse_amount(raw):
    if raw is None:
        return None
    cleaned = str(raw).strip().replace("$", "").replace(",", "")
    if not cleaned:
        return None
    value = float(cleaned)
    return value if value >= 0 else None


def normalize_orders(records):
    deduped = {}
    for rec in records:
        amount = parse_amount(rec.get("amount"))
        if amount is None:
            continue
        order_id = str(rec["order_id"]).strip()
        region = rec.get("region") or "UNKNOWN"
        deduped[order_id] = {
            "order_id": order_id,
            "amount": amount,
            "region": region,
        }
    return [deduped[k] for k in sorted(deduped.keys())]


# Regression tests written before/with the fix
sample = normalize_orders([
    {"order_id": "X", "amount": "0.00"},
    {"order_id": "X", "amount": "$5.00", "region": None},
])
assert sample == [{"order_id": "X", "amount": 5.0, "region": "UNKNOWN"}]

result = pd.DataFrame(normalize_orders(raw_records))
""",
                "full_explanation": r"""#### 1. Helper Function: `parse_amount`

**`def parse_amount(raw):`**
- `def` — Python keyword declaring a reusable function.
- `parse_amount` — descriptive helper name isolating single-amount validation and parsing.
- `(raw)` — accepts any raw amount value (`str`, `int`, `float`, or `None`); `:` opens the function block.

**`if raw is None:`**
- `if` — conditional guard run before string conversion.
- `raw is None` — identity check (`is`, not `==`) against Python's `None` singleton so `None` is not coerced into `"None"`.

**`return None`**
- `return None` — exits immediately, signaling a missing/invalid amount.

**`cleaned = str(raw).strip().replace("$", "").replace(",", "")`**
- `cleaned =` — binds the sanitized string to a local variable.
- `str(raw)` — ensures uniform `str` behavior even if `raw` arrives as an `int` or `float`.
- `.strip()` — trims leading and trailing whitespace so padded amounts like `" 25.00 "` parse cleanly without spaces.
- `.replace("$", "")` — removes dollar signs (`"$10.00"` becomes `"10.00"`).
- `.replace(",", "")` — removes thousands-separator commas so `float()` can parse values like `"1,250.50"`.

**`if not cleaned:`**
- `if not cleaned:` — checks whether the cleaned string is empty (`""` is falsy) after stripping whitespace and symbols.

**`return None`**
- `return None` — avoids `float("")` raising `ValueError`.

**`value = float(cleaned)`**
- `value =` — stores the parsed numeric amount.
- `float(cleaned)` — converts the clean numeric string (`"0.00"`, `"15.00"`) to a `float` (`0.0`, `15.0`).

**`return value if value >= 0 else None`**
- `return ... if ... else ...` — conditional expression keeping `0.0` and positive amounts (`value >= 0`) while converting negatives to `None`.

#### 2. Deduplicating & Defaulting Function: `normalize_orders`

**`def normalize_orders(records):`**
- `def` — declares the pure collection transformation.
- `normalize_orders(records)` — takes an iterable of raw order dicts without mutating inputs or accessing globals; `:` opens the body.

**`deduped = {}`**
- `deduped = {}` — initializes an empty `dict` hash map keyed by `order_id`; assigning to an existing key overwrites earlier records, giving O(1) last-write-wins deduplication.

**`for rec in records:`**
- `for rec in records:` — iterates sequentially through raw input dicts in arrival order so later valid retries naturally supersede earlier ones.

**`amount = parse_amount(rec.get("amount"))`**
- `rec.get("amount")` — safe lookup returning `None` if `"amount"` is omitted.
- `parse_amount(...)` — returns a validated `float` (`>= 0`) or `None`.
- `amount =` — stores the parsed result.

**`if amount is None:`**
- `if amount is None:` — identity check specifically for `None`. Critically, `"0.00"` parses to `0.0` (falsy in Python), so `is None` preserves valid zero-dollar orders (`O-3`) whereas `if not amount:` would silently drop them!

**`continue`**
- `continue` — skips invalid records so a bad retry cannot overwrite a previously valid order in `deduped`.

**`order_id = str(rec["order_id"]).strip()`**
- `rec["order_id"]` — fetches the required order ID.
- `str(...).strip()` — normalizes whitespace before using `order_id` as the deduplication key so `" O-1 "` and `"O-1"` map to the same key.

**`region = rec.get("region") or "UNKNOWN"`**
- `rec.get("region")` — returns the region string if present, or `None` if the key is missing (like `O-2`) OR explicitly set to `None` (like `O-3`).
- `or "UNKNOWN"` — short-circuit logical `or`: when the left side is falsy (`None` or `""`), falls back to `"UNKNOWN"`. Note that `rec.get("region", "UNKNOWN")` alone would FAIL when `"region": None` exists in the dict!

**`deduped[order_id] = { "order_id": order_id, "amount": amount, "region": region }`**
- `deduped[order_id] =` — inserts a new entry or overwrites the existing entry for `order_id` (last valid record wins).
- `{ ... }` — allocates a fresh normalized dict containing the three canonical fields (`"order_id"`, `"amount"`, `"region"`).

**`return [deduped[k] for k in sorted(deduped.keys())]`**
- `[ ... for k in ... ]` — list comprehension materializing normalized dicts in deterministic order.
- `deduped.keys()` — returns all unique surviving `order_id` keys.
- `sorted(...)` — sorts unique IDs lexicographically ascending (`"O-1"`, `"O-2"`, `"O-3"`).
- `deduped[k]` — looks up each sorted key's winning record dict; `return` hands back the sorted list.

#### 3. Regression Test Before/With the Fix

**`sample = normalize_orders([ {"order_id": "X", "amount": "0.00"}, {"order_id": "X", "amount": "$5.00", "region": None} ])`**
- `sample =` — captures output from a minimal two-row synthetic fixture exercising three regressions at once: zero-amount handling (`"0.00"`), duplicate ID overwrite (`"X"` -> `"$5.00"`), and missing/`None` region defaulting (`"UNKNOWN"`).
- `[ {...}, {...} ]` — inline list of two raw dicts passed to `normalize_orders(...)`.

**`assert sample == [{"order_id": "X", "amount": 5.0, "region": "UNKNOWN"}]`**
- `assert` — fails fast with `AssertionError` if any regression breaks.
- `==` — performs deep value equality on the returned list and its single deduplicated dict.

#### 4. Execution & Result Assembly

**`result = pd.DataFrame(normalize_orders(raw_records))`**
- `normalize_orders(raw_records)` — runs deduplication and region defaulting across `raw_records`.
- `pd.DataFrame(...)` — builds the 3-column output DataFrame (`order_id`, `amount`, `region`).
- `result =` — stores the final DataFrame for test validation.

#### Putting It Together
As `normalize_orders()` scans `raw_records`, `O-1` (`"$10.00"`, `us-east`) enters `deduped["O-1"]`; `O-2` (`"25.00"`, missing `region`) enters `deduped["O-2"]` with `"UNKNOWN"`; the retry `O-1` (`"$15.00"`, `us-west`) overwrites `deduped["O-1"]`; and `O-3` (`"0.00"`, `region=None`) passes `amount is None` (since `0.0 is not None`) and gets `"UNKNOWN"`. Sorting `deduped.keys()` yields `[O-1, O-2, O-3]`, which `pd.DataFrame(...)` converts into `result`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": ["O-1", "O-2", "O-3"],
                    "amount": [15.0, 25.0, 0.0],
                    "region": ["us-west", "UNKNOWN", "UNKNOWN"],
                }),
                "big_o_explanation": "**Time:** O(N + U log U) where U is unique order IDs. **Space:** O(U) hash map.",
                "follow_up_probes": [
                    "Spot the classic Python bug: what would happen if someone wrote `if not amount:` instead of `if amount is None:` on `O-3` (`0.00`)?",
                    "How would you structure `pytest.mark.parametrize` to test 10 edge cases cleanly?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Inject Clock Dependency for Deterministic Tests",
                "scenario": (
                    "A junior engineer wrote a filter using `datetime.date.today()`, causing unit tests to break the day after they were written. "
                    "Refactor it into a pure function `filter_recent_orders(records, as_of_date, lookback_days=7)` that returns records "
                    "whose `order_date` is within `[as_of_date - lookback_days, as_of_date]` (inclusive on both ends, excluding future dates!). "
                    "Call it on `raw_records` with `as_of_date='2024-03-10'` and `lookback_days=7`, add boundary assertions, and assign `result` to a DataFrame."
                ),
                "hint": "Use `datetime.date.fromisoformat(...)` and `datetime.timedelta(days=lookback_days)` so the boundary check `start <= d <= end` is exact.",
                "data": pd.DataFrame(raw_records_s3),
                "table_name": "raw_orders",
                "extra_tables": {"raw_records": raw_records_s3},
                "evaluation_criteria": [
                    "Eliminates implicit `date.today()` / `datetime.now()` calls inside core logic",
                    "Tests inclusive lower bound (`2024-03-03`), inclusive upper bound (`2024-03-10`), and excludes future date (`2024-03-11`)",
                    "Preserves clean pure-function signature suitable for both unit tests and Airflow backfills",
                ],
                "solution_code": """\
from datetime import date, timedelta


def filter_recent_orders(records, as_of_date, lookback_days=7):
    end = date.fromisoformat(as_of_date) if isinstance(as_of_date, str) else as_of_date
    start = end - timedelta(days=lookback_days)
    filtered = []
    for rec in records:
        d = date.fromisoformat(rec["order_date"])
        if start <= d <= end:
            filtered.append(dict(rec))
    return filtered


# Deterministic boundary tests
assert len(filter_recent_orders([{"order_id": "A", "order_date": "2024-03-03", "amount": 1.0}], "2024-03-10", 7)) == 1
assert len(filter_recent_orders([{"order_id": "B", "order_date": "2024-03-02", "amount": 1.0}], "2024-03-10", 7)) == 0
assert len(filter_recent_orders([{"order_id": "C", "order_date": "2024-03-11", "amount": 1.0}], "2024-03-10", 7)) == 0

result = pd.DataFrame(filter_recent_orders(raw_records, as_of_date="2024-03-10", lookback_days=7))
""",
                "full_explanation": r"""#### 1. Imports

**`from datetime import date, timedelta`**
- `from datetime import` — imports specific classes from Python's standard-library `datetime` module instead of the entire module namespace.
- `date` — calendar date class supporting ISO-8601 parsing (`fromisoformat`) and exact chronological comparisons (`<=`).
- `timedelta` — represents a duration (here, a number of days) that can be subtracted directly from a `date`.

#### 2. Deterministic Filter Function: `filter_recent_orders`

**`def filter_recent_orders(records, as_of_date, lookback_days=7):`**
- `def` — declares a pure function with zero implicit wall-clock calls (no `date.today()`).
- `filter_recent_orders` — descriptive function name.
- `records` — input list of order dicts.
- `as_of_date` — explicitly injected logical run date (accepts an ISO string or `date` object), enabling deterministic tests and historical backfills.
- `lookback_days=7` — optional keyword parameter with default integer value `7`; `:` begins the function body.

**`end = date.fromisoformat(as_of_date) if isinstance(as_of_date, str) else as_of_date`**
- `end =` — binds the inclusive upper boundary as a `datetime.date` instance.
- `isinstance(as_of_date, str)` — checks whether the caller passed a string (e.g., `"2024-03-10"`) vs. an already-parsed `date` object.
- `date.fromisoformat(as_of_date)` — parses `"YYYY-MM-DD"` strings into a `date` object with strict ISO-8601 validation.
- `if ... else as_of_date` — inline conditional leaving `date` instances untouched so callers can pass either type cleanly.

**`start = end - timedelta(days=lookback_days)`**
- `start =` — binds the inclusive lower boundary `date`.
- `timedelta(days=lookback_days)` — constructs a duration of `lookback_days` days (keyword argument `days=` improves clarity).
- `end - ...` — subtracts the duration from `end` (`2024-03-10` minus `7` days equals `2024-03-03`).

**`filtered = []`**
- `filtered = []` — creates a fresh output list to collect matching records without modifying `records`.

**`for rec in records:`**
- `for rec in records:` — iterates sequentially over every order dictionary in `records`.

**`d = date.fromisoformat(rec["order_date"])`**
- `rec["order_date"]` — reads the record's ISO date string (e.g., `"2024-03-03"`).
- `date.fromisoformat(...)` — parses it into a `date` object so comparisons happen chronologically rather than via fragile string ordering.
- `d =` — stores the parsed record date.

**`if start <= d <= end:`**
- `if` — filters records to the exact closed interval `[start, end]`.
- `start <= d <= end` — Python chained comparison (equivalent to `(start <= d) and (d <= end)` while evaluating `d` only once): includes both boundary dates (`2024-03-03` and `2024-03-10`) and excludes both older dates (`<= 2024-03-02`) and future dates (`>= 2024-03-11`).

**`filtered.append(dict(rec))`**
- `dict(rec)` — creates a shallow copy of the matching dictionary so downstream callers mutating `filtered` cannot corrupt the caller's original `records`.
- `filtered.append(...)` — adds the copied dict to the output list.

**`return filtered`**
- `return filtered` — returns the list of matching record copies.

#### 3. Deterministic Boundary Assertions

**`assert len(filter_recent_orders([{"order_id": "A", "order_date": "2024-03-03", "amount": 1.0}], "2024-03-10", 7)) == 1`**
- `assert ... == 1` — verifies the **inclusive lower bound**: `2024-03-03` is exactly `7` days before `2024-03-10`, so `len(...)` must equal `1`.

**`assert len(filter_recent_orders([{"order_id": "B", "order_date": "2024-03-02", "amount": 1.0}], "2024-03-10", 7)) == 0`**
- `assert ... == 0` — verifies **just outside the lower bound** (off-by-one guard): `2024-03-02` is `8` days before `2024-03-10`, so `0` records match.

**`assert len(filter_recent_orders([{"order_id": "C", "order_date": "2024-03-11", "amount": 1.0}], "2024-03-10", 7)) == 0`**
- `assert ... == 0` — verifies **future-date exclusion**: `2024-03-11` exceeds `as_of_date`, ensuring upper-bound filtering works during historical backfills.

#### 4. Execution & Result Assembly

**`result = pd.DataFrame(filter_recent_orders(raw_records, as_of_date="2024-03-10", lookback_days=7))`**
- `filter_recent_orders(...)` — calls the pure function using explicit keyword arguments `as_of_date="2024-03-10"` and `lookback_days=7` for readability.
- `pd.DataFrame(...)` — converts the returned list of dicts into a DataFrame.
- `result =` — assigns the expected final DataFrame.

#### Putting It Together
Injecting `as_of_date="2024-03-10"` with `lookback_days=7` computes the fixed window `[2024-03-03, 2024-03-10]`. Scanning `raw_records` rejects `O-1` (`2024-03-01`, too old) and `O-4` (`2024-03-11`, future date), while keeping copies of `O-2` (`2024-03-03`, lower boundary) and `O-3` (`2024-03-10`, upper boundary) in `result`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": ["O-2", "O-3"],
                    "order_date": ["2024-03-03", "2024-03-10"],
                    "amount": [75.0, 100.0],
                }),
                "big_o_explanation": "**Time:** O(N) single pass. **Space:** O(K) for the K matching records.",
                "follow_up_probes": [
                    "When is dependency injection preferable to monkeypatching `datetime.date.today` with `freezegun`?",
                    "How do timezone-naive vs. UTC-aware timestamps affect date-window boundary tests?",
                ],
            },
            {
                "stage_number": 4,
                "title": "Financial Decimal Parsing & Malformed Input Rejection",
                "scenario": (
                    "Finance flags two gaps in `parse_amount`: binary `float` introduces rounding bugs (`0.1 + 0.2 != 0.3`), "
                    "and malformed strings (`'abc'`, `'NaN'`) must fail loudly instead of silently turning into nulls. "
                    "Write `parse_currency(raw: str | None) -> Decimal | None` that:\n"
                    "1. Returns `None` for `None`, empty/whitespace strings, or `'N/A'` (case-insensitive).\n"
                    "2. Strips whitespace, `$`, and `,`, parses as `Decimal`, and raises `ValueError` if invalid OR non-finite (`'NaN'`, `'Infinity'`).\n"
                    "Verify parameterized valid/null cases and `ValueError` on `'abc'` and `'NaN'`, then parse `raw_records` into `result` "
                    "(`invoice_id`, `parsed_amount` as string or `None`)."
                ),
                "hint": "Catch `InvalidOperation` from `Decimal(cleaned)` AND verify `value.is_finite()`, raising `ValueError(f'Invalid currency value: {raw!r}')` on either failure.",
                "data": pd.DataFrame(raw_records_s4),
                "table_name": "raw_invoices",
                "extra_tables": {"raw_records": raw_records_s4},
                "evaluation_criteria": [
                    "Uses `Decimal` instead of `float` for exact financial precision",
                    "Handles `None`, `''`, whitespace, and `'N/A'` cleanly as `None`",
                    "Raises explicit `ValueError` on malformed (`'abc'`) and non-finite (`'NaN'`, `'Infinity'`) strings",
                ],
                "solution_code": """\
from decimal import Decimal, InvalidOperation


def parse_currency(raw: str | None) -> Decimal | None:
    if raw is None:
        return None
    cleaned = raw.strip().replace("$", "").replace(",", "")
    if not cleaned or cleaned.upper() == "N/A":
        return None
    try:
        value = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid currency value: {raw!r}") from exc
    if not value.is_finite():
        raise ValueError(f"Non-finite currency value: {raw!r}")
    return value


# Parameterized TDD checks (equivalent to @pytest.mark.parametrize)
for raw_in, expected_val in [
    ("$1,250.50", Decimal("1250.50")),
    (" 42.00 ", Decimal("42.00")),
    ("N/A", None),
    (None, None),
    ("", None),
]:
    assert parse_currency(raw_in) == expected_val

for bad_raw in ["abc", "NaN", "Infinity"]:
    try:
        parse_currency(bad_raw)
        raise AssertionError(f"Expected ValueError for {bad_raw!r}")
    except ValueError:
        pass

rows = []
for rec in raw_records:
    parsed = parse_currency(rec["raw_amount"])
    rows.append({
        "invoice_id": rec["invoice_id"],
        "parsed_amount": str(parsed) if parsed is not None else None,
    })

result = pd.DataFrame(rows)
""",
                "full_explanation": r"""#### 1. Imports

**`from decimal import Decimal, InvalidOperation`**
- `from decimal import` — imports exact base-10 arithmetic tools from Python's standard library.
- `Decimal` — fixed-precision decimal number type avoiding IEEE-754 binary rounding errors (`0.1 + 0.2 != 0.3`).
- `InvalidOperation` — specific exception class raised by `Decimal(...)` when given an unparseable string like `"abc"`.

#### 2. Pure Financial Parser: `parse_currency`

**`def parse_currency(raw: str | None) -> Decimal | None:`**
- `def` — declares the pure parser function.
- `parse_currency` — function name signaling strict financial currency parsing.
- `raw: str | None` — parameter `raw` with PEP 604 union type hint (`|`) documenting that input may be a `str` or `None`.
- `-> Decimal | None` — return type annotation specifying the function returns an exact `Decimal` or `None` (never a `float`); `:` starts the body.

**`if raw is None:`**
- `if raw is None:` — identity guard catching `None` inputs before calling string methods (which would raise `AttributeError`).

**`return None`**
- `return None` — treats explicit `None` as a valid missing value.

**`cleaned = raw.strip().replace("$", "").replace(",", "")`**
- `cleaned =` — binds the sanitized string without mutating `raw`.
- `raw.strip()` — strips surrounding whitespace (`" 42.00 "` becomes `"42.00"`).
- `.replace("$", "")` — removes currency symbols (`"$1,250.50"` becomes `"1,250.50"`).
- `.replace(",", "")` — removes thousands commas (`"1,250.50"` becomes `"1250.50"`).

**`if not cleaned or cleaned.upper() == "N/A":`**
- `if` — treats known missing-value sentinels as `None`.
- `not cleaned` — `True` when `cleaned` is empty (`""`, e.g., blank or whitespace-only inputs).
- `or` — short-circuit logical OR: evaluates the right side only if `cleaned` is non-empty.
- `cleaned.upper() == "N/A"` — normalizes case (`"n/a"`, `"N/a"`, `"N/A"`) so any casing of `"N/A"` maps cleanly to `None`.

**`return None`**
- `return None` — returns the standardized missing sentinel for blank/`"N/A"` inputs.

**`try:`**
- `try:` — begins an exception-handling block around untrusted string-to-`Decimal` parsing.

**`value = Decimal(cleaned)`**
- `Decimal(cleaned)` — parses the cleaned base-10 string into an exact `Decimal` object (raises `InvalidOperation` on malformed strings like `"abc"`).
- `value =` — stores the parsed `Decimal`.

**`except InvalidOperation as exc:`**
- `except InvalidOperation` — catches only `Decimal` parsing failures (never a bare `except:`), letting unrelated bugs surface.
- `as exc` — binds the original exception instance to `exc` for explicit chaining.

**`raise ValueError(f"Invalid currency value: {raw!r}") from exc`**
- `raise ValueError(...)` — fails loudly with a standard Python `ValueError` so pipeline contracts catch bad data immediately.
- `f"Invalid currency value: {raw!r}"` — f-string using the `!r` (`repr`) conversion flag so whitespace/quotes in `raw` are unambiguous in logs (e.g., `'abc'`).
- `from exc` — chains the original `InvalidOperation` as `__cause__`, preserving the full debugging traceback.

**`if not value.is_finite():`**
- `value.is_finite()` — `Decimal` method returning `False` for special IEEE values (`NaN`, `sNaN`, `Infinity`, `-Infinity`), which `Decimal("NaN")` and `Decimal("Infinity")` otherwise accept WITHOUT raising `InvalidOperation`!
- `if not ...:` — catches those non-finite edge cases explicitly.

**`raise ValueError(f"Non-finite currency value: {raw!r}")`**
- `raise ValueError(...)` — rejects non-finite numeric strings loudly with the exact offending input rendered via `{raw!r}`.

**`return value`**
- `return value` — returns the validated, finite `Decimal` amount.

#### 3. Parameterized TDD Checks

**`for raw_in, expected_val in [ ("$1,250.50", Decimal("1250.50")), (" 42.00 ", Decimal("42.00")), ("N/A", None), (None, None), ("", None) ]:`**
- `for raw_in, expected_val in [...]` — tuple-unpacking loop mirroring `@pytest.mark.parametrize`, unpacking each `(input, expected)` 2-tuple on every iteration.
- `Decimal("1250.50")` / `Decimal("42.00")` — constructed from strings (never floats!) to assert exact decimal precision.
- `("N/A", None)`, `(None, None)`, `("", None)` — lock down all three missing-value contracts.

**`assert parse_currency(raw_in) == expected_val`**
- `assert` — checks every parameterized case against `parse_currency(raw_in)` using equality (`==`).

**`for bad_raw in ["abc", "NaN", "Infinity"]:`**
- `for bad_raw in [...]` — iterates over malformed (`"abc"`) and non-finite (`"NaN"`, `"Infinity"`) inputs that MUST raise `ValueError`.

**`try:`**
- `try:` — opens the negative-path assertion block wrapping the call expected to raise `ValueError`.

**`parse_currency(bad_raw)`**
- `parse_currency(bad_raw)` — invokes the parser on each malformed/non-finite string (`"abc"`, `"NaN"`, `"Infinity"`); expected to raise `ValueError` immediately and jump to `except`.

**`raise AssertionError(f"Expected ValueError for {bad_raw!r}")`**
- `raise AssertionError(...)` — safety net executed ONLY if `parse_currency` silently fails to raise, causing the TDD check to fail loudly with the offending input rendered via `{bad_raw!r}`.

**`except ValueError:`**
- `except ValueError:` — catches only the expected `ValueError` raised by `parse_currency` (letting unexpected exceptions propagate).

**`pass`**
- `pass` — intentional no-op marking that this negative test case raised as required and passed.

#### 4. Execution & Result Assembly

**`rows = []`**
- `rows = []` — initializes an empty accumulator list for output records.

**`for rec in raw_records:`**
- `for rec in raw_records:` — loops over each raw invoice dict in `raw_records`.

**`parsed = parse_currency(rec["raw_amount"])`**
- `rec["raw_amount"]` — extracts the raw currency field for the invoice.
- `parse_currency(...)` — returns a finite `Decimal` or `None`; bound to `parsed`.

**`rows.append({ "invoice_id": rec["invoice_id"], "parsed_amount": str(parsed) if parsed is not None else None })`**
- `rows.append({ ... })` — appends a new dict per invoice without mutating `rec`.
- `"invoice_id": rec["invoice_id"]` — preserves the invoice identifier unchanged.
- `str(parsed) if parsed is not None else None` — converts exact `Decimal` values to canonical decimal strings (`"1250.50"`, `"42.00"`) for clean DataFrame serialization while keeping `None` as SQL/Pandas null (`None`) rather than `"None"`.

**`result = pd.DataFrame(rows)`**
- `pd.DataFrame(rows)` — converts the accumulated `rows` list into the final two-column DataFrame (`invoice_id`, `parsed_amount`).
- `result =` — assigns the output DataFrame expected by the test runner.

#### Putting It Together
First, both TDD loops verify valid currency parsing, missing-value sentinels, and loud `ValueError` rejection for `"abc"`, `"NaN"`, and `"Infinity"`. Then `raw_records` flows row-by-row through `parse_currency()`: `INV-1` (`"$1,250.50"`) and `INV-2` (`" 42.00 "`) parse to exact `Decimal` objects and serialize to `"1250.50"` and `"42.00"`, while `INV-3` (`"N/A"`), `INV-4` (`None`), and `INV-5` (`""`) map cleanly to `None`, forming the 5-row `result` DataFrame.
""",
                "expected_output": pd.DataFrame({
                    "invoice_id": ["INV-1", "INV-2", "INV-3", "INV-4", "INV-5"],
                    "parsed_amount": ["1250.50", "42.00", None, None, None],
                }),
                "big_o_explanation": "**Time:** O(N · K) where K is string length per currency value. **Space:** O(N).",
                "follow_up_probes": [
                    "Why does `Decimal('NaN')` succeed without raising `InvalidOperation`, and why must you explicitly guard `value.is_finite()`?",
                    "In an interview, how do you articulate 'functional core, imperative shell' when extracting `parse_currency` from a CSV-to-Postgres script?",
                ],
            },
        ],
    }
