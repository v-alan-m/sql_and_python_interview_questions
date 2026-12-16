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
                    "Writing a failing test first ('Red') proves your test actually detects the defect and gives you a safety net "
                    "so later refactoring ('Refactor') cannot silently break behavior."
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
                    "Separating pure transformation logic from I/O lets unit tests run in milliseconds with small in-memory fixtures "
                    "instead of fragile mocks or live warehouse connections."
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
                    "Injecting `as_of_date` simultaneously solves two problems: unit tests become 100% deterministic forever, "
                    "and the exact same function supports historical backfills for any logical run date."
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
                    "Binary IEEE-754 floats cannot represent base-10 fractions like `0.10` or `0.20` exactly, causing penny drift across "
                    "thousands of invoices. `Decimal` preserves exact base-10 arithmetic, and explicitly checking `value.is_finite()` closes the subtle edge case "
                    "where `Decimal('NaN')` or `Decimal('Infinity')` succeeds without raising `InvalidOperation`."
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
