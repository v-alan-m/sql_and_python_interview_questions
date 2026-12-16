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
                    "Patching internal helpers couples your test suite to exact function names, call counts, and argument shapes. "
                    "When you rename or reorganize helpers during refactoring, mock-heavy tests break even when business behavior is untouched. "
                    "A `Protocol` + in-memory fake validates the public contract cleanly and runs in microseconds with zero network I/O."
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
                    "In financial data engineering, silently substituting a default rate like `1.0` turns a JPY or EUR transaction into a massive "
                    "accounting misstatement that may go unnoticed until quarter-end close. Raising an explicit `LookupError` enforces the data "
                    "contract and lets orchestration retry, alert, or quarantine the affected records safely."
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
                    "Standard dbt data tests (`unique`, `not_null`, `accepted_values`) validate data *after* a model materializes against warehouse tables. "
                    "dbt Unit Tests (1.8+) evaluate your SQL logic directly against small, deterministic mock fixtures defined in YAML—making true "
                    "Red-Green-Refactor TDD possible for intricate SQL rules like refund proration or multi-timezone cutoffs."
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
