import pandas as pd


def get_exercise():
    requests_s1 = [
        {"txn_id": "T1", "currency": "EUR", "as_of": "2026-03-13"},
        {"txn_id": "T2", "currency": "GBP", "as_of": "2026-03-13"},
    ]
    rates_s1 = pd.DataFrame([
        {"currency": "EUR", "as_of": "2026-03-13", "rate": "1.09"},
        {"currency": "GBP", "as_of": "2026-03-13", "rate": "1.27"},
    ])

    requests_s2 = [
        {"txn_id": "T1", "currency": "EUR", "as_of": "2026-03-13"},  # Friday (exact)
        {"txn_id": "T2", "currency": "EUR", "as_of": "2026-03-14"},  # Saturday -> 1-day fallback
        {"txn_id": "T3", "currency": "EUR", "as_of": "2026-03-15"},  # Sunday -> 2-day fallback
        {"txn_id": "T4", "currency": "GBP", "as_of": "2026-03-16"},  # Monday -> 3-day fallback
    ]
    rates_s2 = pd.DataFrame([
        {"currency": "EUR", "as_of": "2026-03-13", "rate": "1.09"},
        {"currency": "GBP", "as_of": "2026-03-13", "rate": "1.27"},
    ])

    txns_s3 = [
        {"txn_id": "T1", "currency": "USD", "amount": "100.00", "as_of": "2026-03-15"},
        {"txn_id": "T2", "currency": "EUR", "amount": "250.50", "as_of": "2026-03-15"},
        {"txn_id": "T3", "currency": "GBP", "amount": "80.00", "as_of": "2026-03-14"},
    ]
    rates_s3 = pd.DataFrame([
        {"currency": "EUR", "as_of": "2026-03-13", "rate": "1.09"},
        {"currency": "GBP", "as_of": "2026-03-13", "rate": "1.27"},
    ])

    return {
        "levels": ["mid"],
        "tags": [
            "tdd",
            "refactoring",
            "testing",
            "dependency-injection",
            "protocols",
            "fakes",
            "dbt-unit-tests",
            "python",
        ],
        "title": "TDD Refactoring: Protocols, Fakes & FX Lookback Fallback",
        "subtitle": "typing.Protocol, In-Memory Fakes vs. Mocks, Weekend Fallback & dbt Unit Tests",
        "description": (
            "A currency-conversion ETL job hardcodes an HTTP client inside `run()`, and existing tests "
            "brittlely `unittest.mock.patch` internal helpers so any refactor breaks CI. "
            "Refactor the job behind a `typing.Protocol` interface (`FxRateStore`), inject an in-memory "
            "`FakeFxStore`, and TDD a 3-day weekend/holiday FX rate lookback rule with exact `Decimal` math."
        ),
        "difficulty_level": "mid",
        "source_inspiration": "Mid-Level DE Refactoring Screen · FinTech FX Pipelines & dbt Unit Tests",
        "data": pd.DataFrame(requests_s1),
        "table_name": "fx_requests",
        "extra_tables": {"fx_requests_list": requests_s1, "fx_rates": rates_s1},
        "allowed_modes": ["Python"],
        "hint_python": (
            "Define `class FxRateStore(Protocol)` with `get_rate(self, currency: str, as_of: date) -> Decimal | None`, "
            "implement `FakeFxStore` backed by a dict keyed by `(currency, date)`, and resolve rates through the protocol."
        ),
        "solution_python": """\
from datetime import date
from decimal import Decimal
from typing import Protocol


class FxRateStore(Protocol):
    def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...


class FakeFxStore:
    def __init__(self, rates: dict[tuple[str, date], Decimal]):
        self._rates = rates

    def get_rate(self, currency: str, as_of: date) -> Decimal | None:
        return self._rates.get((currency, as_of))


def resolve_fx_rate(store: FxRateStore, currency: str, as_of: date) -> Decimal:
    rate = store.get_rate(currency, as_of)
    if rate is None:
        raise LookupError(f"No FX rate for {currency} on {as_of}")
    return rate


store = FakeFxStore({
    (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"])
    for _, row in fx_rates.iterrows()
})

assert resolve_fx_rate(store, "EUR", date(2026, 3, 13)) == Decimal("1.09")

rows = []
for req in fx_requests_list:
    rate = resolve_fx_rate(store, req["currency"], date.fromisoformat(req["as_of"]))
    rows.append({
        "txn_id": req["txn_id"],
        "currency": req["currency"],
        "as_of": req["as_of"],
        "rate": str(rate),
    })

result = pd.DataFrame(rows)
""",
        "deep_dive": (
            "**Why Fakes + `Protocol` Beat Brittle Mocking (Lead Engineer Perspective):**\n"
            "- **Behavior vs. Implementation Coupling:** Using `unittest.mock.patch` on private helpers tests *how* code calls internals, "
            "punishing safe refactoring. Injecting a `typing.Protocol` boundary (`FxRateStore`) and passing a lightweight `FakeFxStore` "
            "verifies *what* the contract produces—letting you rewrite internals freely while keeping tests green.\n"
            "- **Exact `Decimal` Arithmetic:** Financial FX conversions must use `Decimal` (not binary `float`) to prevent rounding drift.\n"
            "- **SQL / dbt Counterpart:** In dbt 1.8+, **dbt Unit Tests** follow the same philosophy—defining static mock input rows and "
            "expected output rows in YAML to verify SQL branching (such as refund proration or FX fallback) without hitting warehouse tables."
        ),
        "big_o_explanation": (
            "**Time:** O(L) per lookup where L = `max_lookback_days + 1` (bounded O(1) when L = 3), O(N · L) across N transactions.\n"
            "**Space:** O(R) for the in-memory fake rate store (R rate entries) plus O(N) output rows."
        ),
        "mcq_questions": [
            {
                "question": "Why does injecting a `typing.Protocol` + in-memory `FakeFxStore` beat `unittest.mock.patch` on an internal HTTP helper when refactoring?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "`unittest.mock.patch` cannot mock functions that return `Decimal` objects", "is_correct": False},
                    {"label": "B", "text": "Testing against a small injected contract verifies observable behavior rather than internal call structure, so internal refactors do not break tests", "is_correct": True},
                    {"label": "C", "text": "`typing.Protocol` enforces runtime SQL transactions automatically", "is_correct": False},
                    {"label": "D", "text": "Fakes eliminate the need to test error paths like missing rates", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Injecting a small `typing.Protocol` boundary and passing an in-memory `FakeFxStore` tests observable contract behavior instead of internal call structure, so refactors stay green and run with zero network I/O.\n"
                    "- **A — Wrong:** `unittest.mock.patch` can return any Python object including `Decimal`; its real flaw is brittle coupling to internal helper names and call counts.\n"
                    "- **C — Wrong:** `typing.Protocol` is a structural static-typing mechanism and does not manage or enforce SQL transactions.\n"
                    "- **D — Wrong:** Fakes do not eliminate error-path testing—they make testing missing-rate failures faster and more deterministic."
                ),
            },
            {
                "question": "If a currency has no FX rate within `max_lookback_days` (e.g., a 4-day holiday outage or unknown currency), why should `resolve_fx_rate` raise `LookupError` instead of silently returning `Decimal('1.0')`?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Python's `Decimal` class forbids returning `1.0` from functions", "is_correct": False},
                    {"label": "B", "text": "Silent fallback rates corrupt financial reporting undetected; failing loudly preserves data integrity and lets the pipeline alert or dead-letter the batch", "is_correct": True},
                    {"label": "C", "text": "Raising `LookupError` automatically retries the HTTP request 3 times", "is_correct": False},
                    {"label": "D", "text": "Returning `1.0` causes a syntax error in Pandas DataFrames", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Silently substituting `Decimal('1.0')` corrupts financial reporting undetected, whereas raising `LookupError` enforces the data contract so the pipeline can alert, retry, or quarantine the affected batch.\n"
                    "- **A — Wrong:** Python's `Decimal` class allows returning `Decimal('1.0')` freely; avoiding it is a financial-integrity requirement, not a language constraint.\n"
                    "- **C — Wrong:** Raising `LookupError` stops execution immediately and does not trigger automatic HTTP retries unless external retry logic catches it.\n"
                    "- **D — Wrong:** Pandas stores `1.0` or `Decimal('1.0')` without raising any syntax error, which is exactly why silent defaults cause hidden misstatements."
                ),
            },
            {
                "question": "In dbt 1.8+, what is the primary advantage of **dbt Unit Tests** compared to standard schema tests (`unique`, `not_null`) when refactoring complex SQL logic?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "dbt Unit Tests scan the entire production warehouse to detect schema drift", "is_correct": False},
                    {"label": "B", "text": "dbt Unit Tests feed static mock input rows in YAML and assert exact expected output rows, verifying complex SQL branching before touching production tables", "is_correct": True},
                    {"label": "C", "text": "dbt Unit Tests replace the need for production data-quality checks entirely", "is_correct": False},
                    {"label": "D", "text": "dbt Unit Tests only work on Python models, not SQL models", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** dbt 1.8+ Unit Tests evaluate your SQL model against small static mock inputs defined in YAML and assert exact expected outputs, enabling fast Red-Green-Refactor TDD before touching warehouse tables.\n"
                    "- **A — Wrong:** dbt Unit Tests execute against inline YAML mock fixtures rather than scanning production warehouse tables.\n"
                    "- **C — Wrong:** Unit tests verify SQL logic in isolation and complement—rather than replace—production schema and data-quality checks.\n"
                    "- **D — Wrong:** dbt Unit Tests are specifically designed to test SQL models and complex Jinja/SQL branching logic."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Define Protocol Interface & In-Memory Fake Store",
                "scenario": (
                    "A legacy job calls a live FX API inside its loop. Decouple it by defining:\n"
                    "1. `FxRateStore(Protocol)` with `get_rate(self, currency: str, as_of: date) -> Decimal | None`.\n"
                    "2. `FakeFxStore` initialized with `dict[tuple[str, date], Decimal]` implementing `get_rate`.\n"
                    "3. `resolve_fx_rate(store, currency, as_of)` returning the exact-date `Decimal` rate or raising `LookupError`.\n"
                    "Build `store` from `fx_rates`, verify exact lookup with an assertion, and resolve every row in `fx_requests_list` "
                    "into `result` (`txn_id`, `currency`, `as_of`, `rate` as string)."
                ),
                "hint": "Convert ISO date strings using `date.fromisoformat(...)` and rate strings using `Decimal(...)` so precision is never lost.",
                "data": pd.DataFrame(requests_s1),
                "table_name": "fx_requests",
                "extra_tables": {"fx_requests_list": requests_s1, "fx_rates": rates_s1},
                "evaluation_criteria": [
                    "Defines a structural `typing.Protocol` boundary without inheriting concrete HTTP/DB dependencies",
                    "Implements a clean, reusable in-memory `FakeFxStore` test double",
                    "Raises explicit `LookupError` on missing rates instead of silently returning `None` or `1.0`",
                ],
                "solution_code": """\
from datetime import date
from decimal import Decimal
from typing import Protocol


class FxRateStore(Protocol):
    def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...


class FakeFxStore:
    def __init__(self, rates: dict[tuple[str, date], Decimal]):
        self._rates = rates

    def get_rate(self, currency: str, as_of: date) -> Decimal | None:
        return self._rates.get((currency, as_of))


def resolve_fx_rate(store: FxRateStore, currency: str, as_of: date) -> Decimal:
    rate = store.get_rate(currency, as_of)
    if rate is None:
        raise LookupError(f"No FX rate for {currency} on {as_of}")
    return rate


store = FakeFxStore({
    (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"])
    for _, row in fx_rates.iterrows()
})

assert resolve_fx_rate(store, "EUR", date(2026, 3, 13)) == Decimal("1.09")

rows = []
for req in fx_requests_list:
    rate = resolve_fx_rate(store, req["currency"], date.fromisoformat(req["as_of"]))
    rows.append({
        "txn_id": req["txn_id"],
        "currency": req["currency"],
        "as_of": req["as_of"],
        "rate": str(rate),
    })

result = pd.DataFrame(rows)
""",
                "full_explanation": r"""
#### 1. Imports

**`from datetime import date`**
- `from datetime import date` — imports the calendar `date` class for strict ISO-8601 date parsing (`date.fromisoformat`) and exact tuple key equality without time-of-day ambiguity.

**`from decimal import Decimal`**
- `from decimal import Decimal` — imports exact base-10 arithmetic so FX rates like `"1.09"` and `"1.27"` avoid IEEE-754 binary floating-point rounding drift.

**`from typing import Protocol`**
- `from typing import Protocol` — imports Python's structural subtyping base class, allowing callers to depend on a narrow method contract without inheriting from a concrete HTTP or database client.

#### 2. Protocol Contract: `FxRateStore`

**`class FxRateStore(Protocol):`**
- `class` — declares a new class definition.
- `FxRateStore(Protocol)` — subclasses `Protocol` to define a structural interface: any object implementing a matching `get_rate` method satisfies `FxRateStore` automatically without explicit inheritance.

**`def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...`**
- `def get_rate(...)` — declares the single required lookup method on the interface.
- `self` — instance parameter standard to Python methods.
- `currency: str`, `as_of: date` — typed parameters specifying the 3-letter currency code and exact valuation `date`.
- `-> Decimal | None` — PEP 604 union return annotation stating a lookup returns an exact `Decimal` rate when found or `None` when absent.
- `...` — Python `Ellipsis` literal marking an abstract protocol stub with no concrete body.

#### 3. In-Memory Test Double: `FakeFxStore`

**`class FakeFxStore:`**
- `class FakeFxStore:` — defines a lightweight, zero-I/O test double implementing the `FxRateStore` contract structurally (no inheritance needed).

**`def __init__(self, rates: dict[tuple[str, date], Decimal]):`**
- `def __init__` — constructor invoked when instantiating `FakeFxStore(...)`.
- `rates: dict[tuple[str, date], Decimal]` — typed dictionary mapping `(currency, date)` composite keys to exact `Decimal` FX rates.

**`self._rates = rates`**
- `self._rates = rates` — stores the lookup table on a leading-underscore internal attribute so callers interact only through `get_rate`.

**`def get_rate(self, currency: str, as_of: date) -> Decimal | None:`**
- `def get_rate(...)` — concrete implementation matching the exact `FxRateStore` protocol signature and return type (`Decimal | None`).

**`return self._rates.get((currency, as_of))`**
- `(currency, as_of)` — builds a 2-tuple lookup key matching the keys stored in `self._rates`.
- `self._rates.get(...)` — O(1) dictionary lookup returning the stored `Decimal` rate if present or `None` if missing (never raising `KeyError`); `return` passes it back.

#### 4. Core Lookup Function: `resolve_fx_rate`

**`def resolve_fx_rate(store: FxRateStore, currency: str, as_of: date) -> Decimal:`**
- `def resolve_fx_rate(...)` — declares the pure business-logic resolver decoupled from any live HTTP client.
- `store: FxRateStore` — injected dependency typed against the `Protocol`, accepting either `FakeFxStore` in unit tests or a real production store at runtime.
- `currency: str`, `as_of: date` — lookup inputs; `-> Decimal` guarantees callers always receive a valid `Decimal` (never `None`).

**`rate = store.get_rate(currency, as_of)`**
- `store.get_rate(currency, as_of)` — delegates storage lookup through the injected protocol boundary.
- `rate =` — captures the returned `Decimal` or `None`.

**`if rate is None:`**
- `if rate is None:` — explicit identity check against `None` detecting missing FX rates (preferred over `if not rate:` so an anomalous `Decimal("0")` is not conflated with absence).

**`raise LookupError(f"No FX rate for {currency} on {as_of}")`**
- `raise LookupError(...)` — fails loudly with a clear exception instead of silently returning `None` or a bogus default like `Decimal("1.0")`.
- `f"No FX rate for {currency} on {as_of}"` — diagnostic message naming the exact currency and ISO date for fast alerting and debugging.

**`return rate`**
- `return rate` — returns the validated `Decimal` FX rate.

#### 5. Store Construction, TDD Assertion & Result Assembly

**`store = FakeFxStore({ (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"]) for _, row in fx_rates.iterrows() })`**
- `{ ... for _, row in fx_rates.iterrows() }` — dictionary comprehension iterating over rows of the `fx_rates` DataFrame (`_` discards the DataFrame row index).
- `(row["currency"], date.fromisoformat(row["as_of"]))` — parses each ISO date string into a `date` object to form the composite `(currency, date)` tuple key.
- `Decimal(row["rate"])` — converts the rate string directly into an exact `Decimal` without passing through binary `float`.
- `store = FakeFxStore(...)` — wraps the dictionary in the in-memory fake store.

**`assert resolve_fx_rate(store, "EUR", date(2026, 3, 13)) == Decimal("1.09")`**
- `assert ... == Decimal("1.09")` — unit assertion verifying exact-date lookup through the protocol returns exact `Decimal("1.09")`.

**`rows = []`**
- `rows = []` — initializes an empty list accumulator for resolved output records.

**`for req in fx_requests_list:`**
- `for req in fx_requests_list:` — loops through each incoming transaction request dictionary.

**`rate = resolve_fx_rate(store, req["currency"], date.fromisoformat(req["as_of"]))`**
- `date.fromisoformat(req["as_of"])` — converts the request's `"as_of"` string into a `date` matching `FakeFxStore`'s key type.
- `resolve_fx_rate(...)` — resolves the exact `Decimal` rate through the injected `store`.

**`rows.append({ "txn_id": req["txn_id"], "currency": req["currency"], "as_of": req["as_of"], "rate": str(rate), })`**
- `rows.append({ ... })` — appends a fresh output dict preserving `"txn_id"`, `"currency"`, and `"as_of"`.
- `"rate": str(rate)` — serializes the exact `Decimal` to a clean string (`"1.09"`, `"1.27"`) so DataFrame comparison preserves exact decimal formatting.

**`result = pd.DataFrame(rows)`**
- `pd.DataFrame(rows)` — converts the list of resolved dicts into the 4-column output DataFrame (`txn_id`, `currency`, `as_of`, `rate`).
- `result =` — assigns the final DataFrame checked by the test harness.

#### Putting It Together
`fx_rates` populates `FakeFxStore` with two entries: `("EUR", date(2026, 3, 13)) -> Decimal("1.09")` and `("GBP", date(2026, 3, 13)) -> Decimal("1.27")`. After the `assert` confirms `EUR` resolves to `Decimal("1.09")`, the loop resolves `T1` (`EUR`, `"2026-03-13"`) to `"1.09"` and `T2` (`GBP`, `"2026-03-13"`) to `"1.27"`, assembling both rows into `result`.
""",
                "expected_output": pd.DataFrame({
                    "txn_id": ["T1", "T2"],
                    "currency": ["EUR", "GBP"],
                    "as_of": ["2026-03-13", "2026-03-13"],
                    "rate": ["1.09", "1.27"],
                }),
                "big_o_explanation": "**Time:** O(N) for N O(1) dictionary lookups. **Space:** O(R + N).",
                "follow_up_probes": [
                    "Why does `typing.Protocol` (structural subtyping) avoid forcing `FakeFxStore` to inherit from a production base class?",
                    "When is a spy/mock still useful alongside fakes (e.g., asserting an external notification was triggered once)?",
                ],
            },
            {
                "stage_number": 2,
                "title": "TDD Weekend & Holiday Lookback Fallback (Up to 3 Days)",
                "scenario": (
                    "Markets close on weekends, so FX rates are missing on Saturday (`2026-03-14`) and Sunday (`2026-03-15`). "
                    "Extend `resolve_fx_rate(store, currency, as_of, max_lookback_days=3)` to check `as_of`, then `as_of - 1 day`, "
                    "up to `as_of - max_lookback_days`, returning the most recent available `Decimal` rate. "
                    "Raise `LookupError` if no rate exists within the window (e.g., 4 days after Friday). "
                    "Write assertions testing: (1) Sunday falling back 2 days to Friday's rate, and (2) Tuesday (`2026-03-17`) raising `LookupError`. "
                    "Assign `result` to a DataFrame (`txn_id`, `currency`, `as_of`, `rate`) for `fx_requests_list`."
                ),
                "hint": "Loop `for offset in range(max_lookback_days + 1):` querying `as_of - timedelta(days=offset)` so exact matches (`offset == 0`) always win first.",
                "data": pd.DataFrame(requests_s2),
                "table_name": "fx_requests",
                "extra_tables": {"fx_requests_list": requests_s2, "fx_rates": rates_s2},
                "evaluation_criteria": [
                    "Checks offsets `0..max_lookback_days` inclusive so exact-date rates win over older rates",
                    "Handles Saturday (1-day), Sunday (2-day), and Monday (3-day) fallbacks cleanly",
                    "Verifies 4-day gap raises `LookupError` via explicit unit assertion",
                ],
                "solution_code": """\
from datetime import date, timedelta
from decimal import Decimal
from typing import Protocol


class FxRateStore(Protocol):
    def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...


class FakeFxStore:
    def __init__(self, rates: dict[tuple[str, date], Decimal]):
        self._rates = rates

    def get_rate(self, currency: str, as_of: date) -> Decimal | None:
        return self._rates.get((currency, as_of))


def resolve_fx_rate(
    store: FxRateStore, currency: str, as_of: date, max_lookback_days: int = 3
) -> Decimal:
    if max_lookback_days < 0:
        raise ValueError("max_lookback_days must be non-negative")
    for offset in range(max_lookback_days + 1):
        rate = store.get_rate(currency, as_of - timedelta(days=offset))
        if rate is not None:
            return rate
    raise LookupError(
        f"No FX rate for {currency} within {max_lookback_days} days of {as_of}"
    )


store = FakeFxStore({
    (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"])
    for _, row in fx_rates.iterrows()
})

# TDD assertions: weekend fallback & out-of-window failure
assert resolve_fx_rate(store, "EUR", date(2026, 3, 15)) == Decimal("1.09")
try:
    resolve_fx_rate(store, "EUR", date(2026, 3, 17), max_lookback_days=3)
    raise AssertionError("Expected LookupError for 4-day gap")
except LookupError:
    pass

rows = []
for req in fx_requests_list:
    rate = resolve_fx_rate(store, req["currency"], date.fromisoformat(req["as_of"]))
    rows.append({
        "txn_id": req["txn_id"],
        "currency": req["currency"],
        "as_of": req["as_of"],
        "rate": str(rate),
    })

result = pd.DataFrame(rows)
""",
                "full_explanation": r"""
#### 1. Imports

**`from datetime import date, timedelta`**
- `from datetime import` — imports date arithmetic utilities from the standard library.
- `date` — calendar date class supporting strict ISO parsing (`fromisoformat`) and subtraction with `timedelta`.
- `timedelta` — duration object used here (`timedelta(days=offset)`) to step backward one calendar day at a time across weekends and holidays.

**`from decimal import Decimal`**
- `from decimal import Decimal` — imports exact base-10 numeric representation so FX rates avoid binary floating-point drift.

**`from typing import Protocol`**
- `from typing import Protocol` — imports structural subtyping support so `resolve_fx_rate` accepts any store implementing `get_rate` without rigid inheritance.

#### 2. Protocol Contract & In-Memory Fake: `FxRateStore` & `FakeFxStore`

**`class FxRateStore(Protocol):`**
- `class FxRateStore(Protocol):` — defines the structural storage boundary decoupling FX fallback logic from live HTTP/database clients.

**`def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...`**
- `def get_rate(...)` — protocol method contract taking `(currency: str, as_of: date)` and returning `Decimal | None` (`None` signals no published rate for that date).
- `...` — `Ellipsis` placeholder indicating a protocol signature with no concrete implementation.

**`class FakeFxStore:`**
- `class FakeFxStore:` — declares the deterministic, in-memory test double satisfying `FxRateStore`.

**`def __init__(self, rates: dict[tuple[str, date], Decimal]):`**
- `def __init__` — constructor accepting `rates`, a dictionary keyed by `(currency, date)` tuples mapping to exact `Decimal` rates.

**`self._rates = rates`**
- `self._rates = rates` — binds the fixture map onto an internal attribute used by `get_rate`.

**`def get_rate(self, currency: str, as_of: date) -> Decimal | None:`**
- `def get_rate(...)` — concrete lookup method fulfilling `FxRateStore`.

**`return self._rates.get((currency, as_of))`**
- `self._rates.get((currency, as_of))` — O(1) lookup returning the `Decimal` rate for that exact date or `None` on market-closed days (such as Saturday/Sunday) without raising `KeyError`.

#### 3. Bounded Lookback Resolver: `resolve_fx_rate`

**`def resolve_fx_rate(store: FxRateStore, currency: str, as_of: date, max_lookback_days: int = 3) -> Decimal:`**
- `def resolve_fx_rate(...)` — declares the fallback-aware FX rate resolver.
- `store: FxRateStore` — injected rate-store dependency typed to the `Protocol`.
- `currency: str`, `as_of: date` — target currency code and transaction valuation date.
- `max_lookback_days: int = 3` — optional bounded lookback window defaulting to `3` days (covering Saturday, Sunday, and a 3-day holiday Monday); `-> Decimal` promises an exact `Decimal` return.

**`if max_lookback_days < 0:`**
- `if max_lookback_days < 0:` — precondition guard rejecting invalid negative lookback windows before entering the loop (where `range(max_lookback_days + 1)` would silently become empty and raise a misleading `LookupError`).

**`raise ValueError("max_lookback_days must be non-negative")`**
- `raise ValueError(...)` — fails fast with an explicit input-validation error on negative lookback arguments.

**`for offset in range(max_lookback_days + 1):`**
- `range(max_lookback_days + 1)` — generates offsets `0, 1, 2, ..., max_lookback_days` inclusive (`+ 1` is critical because `range` is upper-bound exclusive).
- `for offset in ...:` — checks in strictly ascending offset order so `offset == 0` (exact date) always wins over older fallback rates, and the most recent available prior day wins next.

**`rate = store.get_rate(currency, as_of - timedelta(days=offset))`**
- `timedelta(days=offset)` — constructs a duration of `offset` days (`0` on first iteration, then `1`, `2`, `3`).
- `as_of - timedelta(days=offset)` — computes the candidate valuation date stepping backward from `as_of`.
- `store.get_rate(currency, ...)` — queries the injected store for that candidate date; `rate =` stores the returned `Decimal` or `None`.

**`if rate is not None:`**
- `if rate is not None:` — identity check confirming a valid rate was found for the current offset.

**`return rate`**
- `return rate` — exits immediately with the most recent available `Decimal` rate instead of continuing to older dates.

**`raise LookupError(f"No FX rate for {currency} within {max_lookback_days} days of {as_of}")`**
- `raise LookupError(...)` — executes only if every offset `0..max_lookback_days` returned `None`, preventing silent data corruption from stale or fabricated fallback rates.
- `f"No FX rate for {currency} within {max_lookback_days} days of {as_of}"` — informative error context capturing currency, window size, and date.

#### 4. Store Setup & TDD Assertions

**`store = FakeFxStore({ (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"]) for _, row in fx_rates.iterrows() })`**
- `{ ... for _, row in fx_rates.iterrows() }` — builds the `(currency, date) -> Decimal` lookup table from `fx_rates`, parsing `"as_of"` via `date.fromisoformat` and `"rate"` via `Decimal(...)`.
- `store = FakeFxStore(...)` — wraps the dictionary in the in-memory fake store.

**`assert resolve_fx_rate(store, "EUR", date(2026, 3, 15)) == Decimal("1.09")`**
- `assert ... == Decimal("1.09")` — verifies the weekend fallback path: Sunday `2026-03-15` misses `offset=0` and `offset=1`, then hits Friday `2026-03-13` at `offset=2` (`Decimal("1.09")`).

**`try:`**
- `try:` — starts the negative-path assertion block testing the out-of-window boundary.

**`resolve_fx_rate(store, "EUR", date(2026, 3, 17), max_lookback_days=3)`**
- `resolve_fx_rate(...)` — queries Tuesday `2026-03-17` (4 days after Friday `2026-03-13`) with `max_lookback_days=3`, checking `03-17`, `03-16`, `03-15`, and `03-14`—all missing.

**`raise AssertionError("Expected LookupError for 4-day gap")`**
- `raise AssertionError(...)` — fails the test immediately if `resolve_fx_rate` fails to raise `LookupError` on a 4-day gap.

**`except LookupError:`**
- `except LookupError:` — catches only the expected `LookupError`, proving the out-of-window guard fired cleanly.

**`pass`**
- `pass` — intentional no-op completing the expected-exception assertion.

#### 5. Batch Resolution & Result Assembly

**`rows = []`**
- `rows = []` — initializes the output record accumulator list.

**`for req in fx_requests_list:`**
- `for req in fx_requests_list:` — iterates through every request dictionary in `fx_requests_list`.

**`rate = resolve_fx_rate(store, req["currency"], date.fromisoformat(req["as_of"]))`**
- `date.fromisoformat(req["as_of"])` — parses each request's ISO date string into a `date`.
- `resolve_fx_rate(...)` — resolves the rate using the default `max_lookback_days=3`.

**`rows.append({ "txn_id": req["txn_id"], "currency": req["currency"], "as_of": req["as_of"], "rate": str(rate), })`**
- `rows.append({ ... })` — appends a fresh dict carrying `txn_id`, `currency`, `as_of`, and `str(rate)` for exact decimal string representation.

**`result = pd.DataFrame(rows)`**
- `result = pd.DataFrame(rows)` — wraps the 4 resolved rows into the final Pandas DataFrame.

#### Putting It Together
`FakeFxStore` holds Friday `2026-03-13` rates (`EUR="1.09"`, `GBP="1.27"`). After assertions confirm Sunday `2026-03-15` falls back 2 days to `Decimal("1.09")` and Tuesday `2026-03-17` raises `LookupError`, the batch loop resolves `T1` (Friday, 0-day hit -> `"1.09"`), `T2` (Saturday, 1-day fallback -> `"1.09"`), `T3` (Sunday, 2-day fallback -> `"1.09"`), and `T4` (`GBP` Monday, 3-day fallback -> `"1.27"`), assembling all 4 rows into `result`.
""",
                "expected_output": pd.DataFrame({
                    "txn_id": ["T1", "T2", "T3", "T4"],
                    "currency": ["EUR", "EUR", "EUR", "GBP"],
                    "as_of": ["2026-03-13", "2026-03-14", "2026-03-15", "2026-03-16"],
                    "rate": ["1.09", "1.09", "1.09", "1.27"],
                }),
                "big_o_explanation": "**Time:** O(N · (max_lookback_days + 1)) — bounded O(N) when `max_lookback_days` is small. **Space:** O(R + N).",
                "follow_up_probes": [
                    "If you also need to emit `rate_date` (the actual date the fallback rate came from) for auditability, how cleanly does your Protocol design accommodate it?",
                    "How would you handle a 4-day bank holiday weekend (e.g., Easter) without blindly setting `max_lookback_days=30`?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Batch USD Conversion Pipeline with Base-Currency Short-Circuit",
                "scenario": (
                    "Integrate `resolve_fx_rate` into a pure batch converter `convert_to_usd(txns, store, max_lookback_days=3)`:\n"
                    "- If `currency == 'USD'`, short-circuit with rate `Decimal('1.00')` without querying `store`.\n"
                    "- Otherwise resolve the FX rate using `max_lookback_days`.\n"
                    "- Compute `usd_amount = (Decimal(amount) * rate).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)`.\n"
                    "Assert that `USD` short-circuits even when `USD` is absent from `FakeFxStore`, and assign `result` to a DataFrame "
                    "(`txn_id`, `currency`, `usd_amount` as string) sorted by `txn_id`."
                ),
                "hint": "Use `from decimal import Decimal, ROUND_HALF_UP` and quantize to `Decimal('0.01')` so financial cents are exact and deterministic.",
                "data": pd.DataFrame(txns_s3),
                "table_name": "transactions",
                "extra_tables": {"txns_list": txns_s3, "fx_rates": rates_s3},
                "evaluation_criteria": [
                    "Short-circuits `'USD'` cleanly without unnecessary store lookups",
                    "Uses `Decimal` + explicit `ROUND_HALF_UP` quantization instead of `float` rounding",
                    "Proves base-currency and weekend-fallback branches simultaneously using mixed-path test data",
                ],
                "solution_code": """\
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Protocol


class FxRateStore(Protocol):
    def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...


class FakeFxStore:
    def __init__(self, rates: dict[tuple[str, date], Decimal]):
        self._rates = rates

    def get_rate(self, currency: str, as_of: date) -> Decimal | None:
        return self._rates.get((currency, as_of))


def resolve_fx_rate(
    store: FxRateStore, currency: str, as_of: date, max_lookback_days: int = 3
) -> Decimal:
    if currency == "USD":
        return Decimal("1.00")
    for offset in range(max_lookback_days + 1):
        rate = store.get_rate(currency, as_of - timedelta(days=offset))
        if rate is not None:
            return rate
    raise LookupError(
        f"No FX rate for {currency} within {max_lookback_days} days of {as_of}"
    )


def convert_to_usd(txns, store: FxRateStore, max_lookback_days: int = 3):
    out = []
    for txn in txns:
        rate = resolve_fx_rate(
            store, txn["currency"], date.fromisoformat(txn["as_of"]), max_lookback_days
        )
        usd_val = (Decimal(txn["amount"]) * rate).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        out.append({
            "txn_id": txn["txn_id"],
            "currency": txn["currency"],
            "usd_amount": str(usd_val),
        })
    return sorted(out, key=lambda r: r["txn_id"])


store = FakeFxStore({
    (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"])
    for _, row in fx_rates.iterrows()
})

assert resolve_fx_rate(store, "USD", date(2026, 3, 15)) == Decimal("1.00")
result = pd.DataFrame(convert_to_usd(txns_list, store))
""",
                "full_explanation": r"""
#### 1. Imports

**`from datetime import date, timedelta`**
- `from datetime import date, timedelta` — imports `date` for ISO date parsing (`fromisoformat`) and `timedelta` for stepping backward day-by-day during weekend FX lookbacks.

**`from decimal import Decimal, ROUND_HALF_UP`**
- `Decimal` — exact base-10 numeric type preventing binary floating-point drift during currency multiplication.
- `ROUND_HALF_UP` — explicit commercial rounding mode (rounds `.005` upward to `.01`) rather than Python's default banker's rounding (`ROUND_HALF_EVEN`).

**`from typing import Protocol`**
- `from typing import Protocol` — enables structural subtyping for the `FxRateStore` boundary without forcing concrete stores or test fakes into an inheritance hierarchy.

#### 2. Protocol Contract & In-Memory Fake: `FxRateStore` & `FakeFxStore`

**`class FxRateStore(Protocol):`**
- `class FxRateStore(Protocol):` — defines the minimal structural interface required by the FX lookup and conversion pipeline.

**`def get_rate(self, currency: str, as_of: date) -> Decimal | None: ...`**
- `def get_rate(...)` — specifies the lookup signature taking `(currency: str, as_of: date)` and returning `Decimal | None`.
- `...` — `Ellipsis` stub denoting a protocol method declaration with no implementation body.

**`class FakeFxStore:`**
- `class FakeFxStore:` — in-memory dictionary-backed fake implementing `FxRateStore` structurally for fast, deterministic tests.

**`def __init__(self, rates: dict[tuple[str, date], Decimal]):`**
- `def __init__` — constructor receiving a `(currency, date) -> Decimal` mapping of known FX rates.

**`self._rates = rates`**
- `self._rates = rates` — stores the rate mapping on an internal attribute.

**`def get_rate(self, currency: str, as_of: date) -> Decimal | None:`**
- `def get_rate(...)` — concrete lookup method satisfying `FxRateStore`.

**`return self._rates.get((currency, as_of))`**
- `self._rates.get((currency, as_of))` — O(1) dictionary lookup returning the exact `Decimal` rate for that `(currency, date)` pair or `None` when missing.

#### 3. Base-Currency Short-Circuit & Lookback Resolver: `resolve_fx_rate`

**`def resolve_fx_rate(store: FxRateStore, currency: str, as_of: date, max_lookback_days: int = 3) -> Decimal:`**
- `def resolve_fx_rate(...)` — resolves an exact `Decimal` conversion rate into USD using `store`, `currency`, `as_of`, and an optional `max_lookback_days=3` lookback bound.

**`if currency == "USD":`**
- `if currency == "USD":` — base-currency short-circuit guard checked before touching `store`, avoiding unnecessary I/O and preventing false `LookupError` failures when USD-to-USD is absent from the rate table.

**`return Decimal("1.00")`**
- `return Decimal("1.00")` — immediately returns an exact unity `Decimal` rate (`1.00`) for USD transactions.

**`for offset in range(max_lookback_days + 1):`**
- `range(max_lookback_days + 1)` — iterates `offset` from `0` through `max_lookback_days` inclusive so exact-date rates always take precedence over older fallback days.

**`rate = store.get_rate(currency, as_of - timedelta(days=offset))`**
- `as_of - timedelta(days=offset)` — computes the candidate date `offset` days prior to `as_of`.
- `store.get_rate(...)` — queries the injected store for that candidate date and binds the result to `rate`.

**`if rate is not None:`**
- `if rate is not None:` — checks whether a rate exists for the current offset.

**`return rate`**
- `return rate` — returns the most recent valid `Decimal` rate found within the lookback window.

**`raise LookupError(f"No FX rate for {currency} within {max_lookback_days} days of {as_of}")`**
- `raise LookupError(...)` — fails loudly if no rate is found across offsets `0..max_lookback_days`, preventing silent currency distortion.

#### 4. Batch USD Converter: `convert_to_usd`

**`def convert_to_usd(txns, store: FxRateStore, max_lookback_days: int = 3):`**
- `def convert_to_usd(...)` — pure batch transformation converting raw transaction dicts into normalized USD records without mutating input rows.
- `txns` — iterable of raw transaction dicts (`txn_id`, `currency`, `amount`, `as_of`).
- `store: FxRateStore`, `max_lookback_days: int = 3` — injected rate store and fallback window forwarded to `resolve_fx_rate`.

**`out = []`**
- `out = []` — initializes a fresh output list accumulator.

**`for txn in txns:`**
- `for txn in txns:` — iterates through each raw transaction dictionary.

**`rate = resolve_fx_rate(store, txn["currency"], date.fromisoformat(txn["as_of"]), max_lookback_days)`**
- `date.fromisoformat(txn["as_of"])` — converts the transaction's ISO date string into a `date` object.
- `resolve_fx_rate(...)` — returns `Decimal("1.00")` for `"USD"` or the most recent lookback `Decimal` rate for foreign currencies.

**`usd_val = (Decimal(txn["amount"]) * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`**
- `Decimal(txn["amount"]) * rate` — multiplies the exact transaction amount by the exact FX rate (e.g., `Decimal("250.50") * Decimal("1.09") == Decimal("273.045")`).
- `.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` — rounds the product to exact 2-decimal-place cents using commercial half-up rounding (`273.045` -> `273.05`, whereas `ROUND_HALF_EVEN` would produce `273.04`).
- `usd_val =` — stores the quantized `Decimal` dollar amount.

**`out.append({ "txn_id": txn["txn_id"], "currency": txn["currency"], "usd_amount": str(usd_val), })`**
- `out.append({ ... })` — appends a fresh output dict with `"txn_id"`, `"currency"`, and `"usd_amount"` serialized via `str(usd_val)` so trailing cents (like `"100.00"` and `"101.60"`) remain intact.

**`return sorted(out, key=lambda r: r["txn_id"])`**
- `sorted(out, key=lambda r: r["txn_id"])` — returns a deterministically ordered list sorted ascending by `"txn_id"`, independent of input arrival order.

#### 5. Store Setup, Assertion & Execution

**`store = FakeFxStore({ (row["currency"], date.fromisoformat(row["as_of"])): Decimal(row["rate"]) for _, row in fx_rates.iterrows() })`**
- `{ ... for _, row in fx_rates.iterrows() }` — builds the in-memory `(currency, date) -> Decimal` rate map from `fx_rates` (containing only `EUR` and `GBP`, intentionally omitting `USD`).
- `store = FakeFxStore(...)` — instantiates the injected test double.

**`assert resolve_fx_rate(store, "USD", date(2026, 3, 15)) == Decimal("1.00")`**
- `assert ... == Decimal("1.00")` — verifies that `"USD"` short-circuits cleanly to `Decimal("1.00")` even though `"USD"` is absent from `store`.

**`result = pd.DataFrame(convert_to_usd(txns_list, store))`**
- `convert_to_usd(txns_list, store)` — converts all transactions in `txns_list` using the fake store.
- `pd.DataFrame(...)` — wraps the sorted list of dicts into the 3-column output DataFrame (`txn_id`, `currency`, `usd_amount`); `result =` assigns the final output.

#### Putting It Together
`store` contains Friday `2026-03-13` rates for `EUR` (`"1.09"`) and `GBP` (`"1.27"`) with no `USD` entry. Inside `convert_to_usd(txns_list, store)`, `T1` (`USD`, `"100.00"`, `2026-03-15`) short-circuits to `Decimal("1.00")` yielding `"100.00"`; `T2` (`EUR`, `"250.50"`, Sunday `2026-03-15`) falls back 2 days to `"1.09"`, multiplying to `273.045` and rounding via `ROUND_HALF_UP` to `"273.05"`; and `T3` (`GBP`, `"80.00"`, Saturday `2026-03-14`) falls back 1 day to `"1.27"`, multiplying to `"101.60"`. Sorting by `txn_id` produces the 3-row DataFrame `result`.
""",
                "expected_output": pd.DataFrame({
                    "txn_id": ["T1", "T2", "T3"],
                    "currency": ["USD", "EUR", "GBP"],
                    "usd_amount": ["100.00", "273.05", "101.60"],
                }),
                "big_o_explanation": "**Time:** O(N log N) due to deterministic sort (O(N · L) conversion). **Space:** O(N + R).",
                "follow_up_probes": [
                    "Why can `ROUND_HALF_EVEN` (banker's rounding, Python's default `round()`) differ from `ROUND_HALF_UP` on `.005` cents (like `250.50 * 1.09 = 273.045`)?",
                    "How would you test the equivalent FX-conversion SQL model using dbt 1.8+ Unit Tests?",
                ],
            },
        ],
    }
