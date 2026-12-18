import pandas as pd


def get_exercise():
    orders_s1 = pd.DataFrame({
        "order_id": [1, 2, 3, 4],
        "tier": ["vip", "vip", "standard", "new"],
        "amount": [100.0, 250.0, 100.0, 50.0],
    })

    orders_s2 = pd.DataFrame({
        "order_id": [101, 102, 103],
        "region": ["us", "eu", "us"],
        "amount": [40.0, -5.0, 60.0],
    })

    orders_s3 = pd.DataFrame({
        "order_id": [1, 2, 3, 4],
        "product_id": ["P1", "P2", "P1", "P3"],
        "qty": [2, 1, 3, 4],
    })
    catalog_s3 = pd.DataFrame({
        "product_id": ["P1", "P2"],
        "unit_price": [10.0, 25.0],
    })

    return {
        "levels": ['senior'],
        "tags": ['tdd', 'refactoring', 'testing', 'characterization-tests', 'dependency-injection', 'vectorization', 'pandas', 'python'],
        "title": "TDD Refactoring: Legacy ETL, Adapters & Vectorization",
        "subtitle": "Characterization Tests, Dependency Inversion (I/O Adapters), Parity-Verified Vectorization",
        "description": (
            "Senior-level TDD refactoring workflow for brittle legacy data pipelines: "
            "first lock down opaque business rules with characterization tests, then decouple storage I/O "
            "via injectable adapters, and finally replace O(N×M) row-wise Python loops with vectorized joins "
            "while proving bit-for-bit parity."
        ),
        "difficulty_level": "senior",
        "source_inspiration": "Senior Python Data Engineer Architecture & Refactoring Round",
        "data": orders_s1,
        "table_name": "orders",
        "allowed_modes": ["Python"],
        "hint_python": (
            "Keep the legacy function intact as an oracle, write characterization assertions covering every tier and the `amount >= 100` boundary, "
            "then refactor into a clean dictionary/strategy lookup and assert parity across the entire DataFrame."
        ),
        "solution_python": """\
def legacy_price(tier, amount):
    if tier == "vip":
        if amount >= 100.0:
            return round(amount * 0.80, 2)
        return round(amount * 0.90, 2)
    elif tier == "standard":
        if amount >= 100.0:
            return round(amount * 0.95, 2)
        return round(amount, 2)
    else:
        return round(amount, 2)


# Refactored table-driven pricing rules: (base_rate, bulk_rate_at_100)
PRICING_RULES = {
    "vip": (0.90, 0.80),
    "standard": (1.00, 0.95),
}


def compute_final_price(tier, amount):
    base_rate, bulk_rate = PRICING_RULES.get(tier, (1.00, 1.00))
    rate = bulk_rate if amount >= 100.0 else base_rate
    return round(amount * rate, 2)


# Characterization tests pinning boundary behavior
for t, amt in [("vip", 99.99), ("vip", 100.0), ("standard", 100.0), ("new", 50.0)]:
    assert compute_final_price(t, amt) == legacy_price(t, amt)

result = df.assign(
    final_price=[compute_final_price(t, a) for t, a in zip(df["tier"], df["amount"])]
)
""",
        "deep_dive": (
            "**Senior Refactoring Playbook (Working Effectively with Legacy Data Pipelines):**\n"
            "1. **Characterization Tests (Golden Master):** Never refactor undocumented ETL logic blind. First write tests that capture existing outputs (especially boundary conditions like `>= 100.0` and unknown tiers).\n"
            "2. **Hexagonal / Ports & Adapters:** Pass `reader` and `writer` callables (or `Protocol` objects) into `run_pipeline(...)`. Production passes S3/Snowflake adapters; unit tests pass 3-line in-memory lambdas.\n"
            "3. **Parity-Verified Optimization:** Keep the slow legacy function in your test suite as a reference oracle to prove your vectorized O(N + M) replacement matches every row, null, and sort order."
        ),
        "big_o_explanation": (
            "**Stage 3 Optimization:** Replacing nested O(N × M) DataFrame row scans with a hash-based `pd.merge` "
            "reduces time complexity to **O(N + M)** while keeping space O(N + M)."
        ),
        "mcq_questions": [
            {
                "question": "You inherit a 600-line undocumented billing ETL script with zero tests and must refactor it safely. What is the best first step?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "Immediately rewrite it in Spark/Polars from your understanding of the Jira ticket", "is_correct": False},
                    {"label": "B", "text": "Write characterization tests (golden-master assertions) capturing current behavior across normal and boundary inputs before changing any logic", "is_correct": True},
                    {"label": "C", "text": "Rename all variables and split files first, then add tests next sprint", "is_correct": False},
                    {"label": "D", "text": "Delete edge-case branches that look unusual", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Characterization tests capture what the legacy script actually outputs across normal and boundary inputs (including subtle quirks downstream consumers depend on), creating an automated safety net before you touch any logic.\n"
                    "- **A — Wrong:** Rewriting from scratch from a Jira ticket ignores undocumented edge cases in the live code and risks silent billing regressions.\n"
                    "- **C — Wrong:** Renaming variables and splitting files without tests first can silently break behavior with no way to detect regressions.\n"
                    "- **D — Wrong:** Deleting unusual edge-case branches without verifying whether downstream consumers rely on them causes silent production breakage."
                ),
            },
            {
                "question": "Why is dependency injection (`run_pipeline(reader, transformer, writer)`) preferred over mocking `boto3.client` deep inside a pipeline function?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "`unittest.mock` does not work with `boto3`", "is_correct": False},
                    {"label": "B", "text": "Injecting clean reader/writer interfaces decouples business logic from SDK internals, preventing brittle tests that break whenever library calls change", "is_correct": True},
                    {"label": "C", "text": "Dependency injection automatically encrypts S3 buckets", "is_correct": False},
                    {"label": "D", "text": "Injected callables bypass Python's GIL", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Passing thin `reader`/`writer` interfaces decouples orchestration and business logic from SDK internals, enabling fast in-memory fakes in unit tests and clean storage-engine swaps without brittle patch paths.\n"
                    "- **A — Wrong:** `unittest.mock` can patch `boto3`, but doing so tightly couples tests to internal SDK call signatures.\n"
                    "- **C — Wrong:** Dependency injection is a code-architecture pattern and does not configure cloud bucket encryption.\n"
                    "- **D — Wrong:** Injected Python callables still execute inside the standard Python interpreter under the GIL."
                ),
            },
            {
                "question": "When refactoring a slow O(N×M) Python loop into a vectorized Pandas/SQL join, how do you guarantee you didn't subtly change NULL or unmatched-key handling?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Spot-check the first 5 rows in a Jupyter notebook", "is_correct": False},
                    {"label": "B", "text": "Run both the legacy oracle and the new vectorized implementation across edge-case fixtures (including unmatched keys & NULLs) and assert `pd.testing.assert_frame_equal`", "is_correct": True},
                    {"label": "C", "text": "Compare only `len(df)` between old and new outputs", "is_correct": False},
                    {"label": "D", "text": "Deploy straight to production behind a 1% retry loop", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Treating the legacy function as a differential test oracle and asserting `pd.testing.assert_frame_equal` across edge-case fixtures catches subtle mismatches in unmatched keys, `NaN` vs. `0.0` fills, and row ordering before deployment.\n"
                    "- **A — Wrong:** Spot-checking 5 rows in a notebook easily misses unmatched keys, `NULL` edge cases, and subtle numeric or ordering drift.\n"
                    "- **C — Wrong:** Matching `len(df)` only confirms row count and misses corrupted values, `NaN`s, or misjoined columns.\n"
                    "- **D — Wrong:** Deploying unverified refactorings to production exposes live consumers to silent data corruption."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Characterization Tests & Table-Driven Refactor",
                "scenario": (
                    "Legacy pricing rules:\n"
                    "- `tier == 'vip'`: 20% off (`* 0.80`) if `amount >= 100.0`, else 10% off (`* 0.90`).\n"
                    "- `tier == 'standard'`: 5% off (`* 0.95`) if `amount >= 100.0`, else full price.\n"
                    "- Any other tier (e.g. `'new'`): full price.\n"
                    "Refactor nested `if/elif` chains into a clean table-driven `PRICING_RULES` lookup (`compute_final_price(tier, amount)` rounded to 2 decimals), "
                    "pin boundary cases (`99.99` vs `100.0`) with characterization assertions against `legacy_price`, and assign `result` to `df` with a `final_price` column."
                ),
                "hint": "Map each tier to `(base_rate, bulk_rate)` in `PRICING_RULES`, default unknown tiers to `(1.0, 1.0)`, and assert parity against `legacy_price`.",
                "data": orders_s1,
                "table_name": "orders",
                "evaluation_criteria": [
                    "Writes characterization assertions covering boundary (`99.99` vs `100.0`) and fallback (`'new'`) cases",
                    "Eliminates deeply nested conditionals via declarative `PRICING_RULES` mapping",
                    "Produces exact parity with legacy rules",
                ],
                "solution_code": """\
def legacy_price(tier, amount):
    if tier == "vip":
        if amount >= 100.0:
            return round(amount * 0.80, 2)
        return round(amount * 0.90, 2)
    elif tier == "standard":
        if amount >= 100.0:
            return round(amount * 0.95, 2)
        return round(amount, 2)
    else:
        return round(amount, 2)


PRICING_RULES = {
    "vip": (0.90, 0.80),
    "standard": (1.00, 0.95),
}


def compute_final_price(tier, amount):
    base_rate, bulk_rate = PRICING_RULES.get(tier, (1.00, 1.00))
    rate = bulk_rate if amount >= 100.0 else base_rate
    return round(amount * rate, 2)


for t, amt in [("vip", 99.99), ("vip", 100.0), ("standard", 100.0), ("new", 50.0)]:
    assert compute_final_price(t, amt) == legacy_price(t, amt)

result = df.assign(
    final_price=[compute_final_price(t, a) for t, a in zip(df["tier"], df["amount"])]
)
""",
                "full_explanation": r"""
#### 1. Legacy Oracle Function: `legacy_price`

**`def legacy_price(tier, amount):`**
- `def` — Python keyword declaring the reference oracle function that preserves the original undocumented branching rules verbatim.
- `legacy_price` — function name signaling that this is the untouched baseline implementation used by characterization tests.
- `(tier, amount)` — two positional parameters accepting a customer tier string and a numeric order amount; `:` opens the function body.

**`if tier == "vip":`**
- `if` — top-level conditional branch checking the first customer tier.
- `tier == "vip"` — value equality check matching VIP orders.

**`if amount >= 100.0:`**
- `if` — nested conditional testing the VIP bulk-discount threshold.
- `amount >= 100.0` — inclusive lower-bound comparison (`>=`, not `>`) so an order of exactly `100.0` qualifies for the 20% discount.

**`return round(amount * 0.80, 2)`**
- `return` — exits immediately with the VIP bulk discounted price.
- `amount * 0.80` — applies a 20% discount (retaining 80% of `amount`).
- `round(..., 2)` — rounds the product to 2 decimal places for currency formatting.

**`return round(amount * 0.90, 2)`**
- `return` — fallback path inside the `"vip"` branch when `amount < 100.0`.
- `round(amount * 0.90, 2)` — applies the 10% base VIP discount and rounds to 2 decimal places.

**`elif tier == "standard":`**
- `elif` — mutually exclusive branch evaluated only when `tier` is not `"vip"`.
- `tier == "standard"` — matches standard-tier customers.

**`if amount >= 100.0:`**
- `if amount >= 100.0:` — nested inclusive threshold check determining whether a standard order earns the 5% bulk discount.

**`return round(amount * 0.95, 2)`**
- `return round(amount * 0.95, 2)` — applies a 5% discount (`* 0.95`), rounds to 2 decimals, and returns immediately.

**`return round(amount, 2)`**
- `return round(amount, 2)` — returns full price rounded to 2 decimals for `"standard"` orders below `100.0`.

**`else:`**
- `else:` — catch-all branch handling any unknown or new tier (such as `"new"`).

**`return round(amount, 2)`**
- `return round(amount, 2)` — charges full price rounded to 2 decimals for all unrecognized tiers.

#### 2. Table-Driven Rules & Refactored Function: `compute_final_price`

**`PRICING_RULES = { "vip": (0.90, 0.80), "standard": (1.00, 0.95) }`**
- `PRICING_RULES =` — binds a module-level constant dictionary (UPPER_SNAKE_CASE convention) replacing nested `if`/`elif` chains with declarative data.
- `{ ... }` — dictionary literal mapping each tier name to a 2-tuple `(base_rate, bulk_rate_at_100)`.
- `"vip": (0.90, 0.80)` — stores 10% off (`0.90`) below `100.0` and 20% off (`0.80`) at or above `100.0`.
- `"standard": (1.00, 0.95)` — stores full price (`1.00`) below `100.0` and 5% off (`0.95`) at or above `100.0`.

**`def compute_final_price(tier, amount):`**
- `def` — declares the refactored pure pricing function.
- `compute_final_price(tier, amount)` — mirrors `legacy_price`'s exact parameter signature so callers and characterization tests can swap it in seamlessly.

**`base_rate, bulk_rate = PRICING_RULES.get(tier, (1.00, 1.00))`**
- `base_rate, bulk_rate =` — tuple unpacking that binds the two rate floats in one concise statement.
- `PRICING_RULES.get(tier, (1.00, 1.00))` — O(1) dictionary lookup returning the tier's `(base_rate, bulk_rate)` tuple, or defaulting to `(1.00, 1.00)` (full price regardless of amount) when `tier` is absent (e.g., `"new"`).

**`rate = bulk_rate if amount >= 100.0 else base_rate`**
- `rate =` — selects the single multiplier to apply.
- `bulk_rate if amount >= 100.0 else base_rate` — conditional (ternary) expression preserving the exact `>= 100.0` inclusive boundary from `legacy_price`.

**`return round(amount * rate, 2)`**
- `return round(amount * rate, 2)` — computes the discounted price with one unified formula, rounds to 2 decimal places, and returns the result.

#### 3. Characterization Tests (Golden-Master Boundary Assertions)

**`for t, amt in [("vip", 99.99), ("vip", 100.0), ("standard", 100.0), ("new", 50.0)]:`**
- `for t, amt in [...]` — iterates over a list of `(tier, amount)` test tuples, unpacking each pair into `t` and `amt`.
- `("vip", 99.99)` and `("vip", 100.0)` — pin both sides of the critical `>= 100.0` boundary (`99.99 * 0.90` vs. `100.0 * 0.80`).
- `("standard", 100.0)` and `("new", 50.0)` — pin the standard bulk discount and the unknown-tier fallback path.

**`assert compute_final_price(t, amt) == legacy_price(t, amt)`**
- `assert` — fails immediately with `AssertionError` if the refactored function diverges from the legacy oracle on any test case.
- `compute_final_price(t, amt) == legacy_price(t, amt)` — verifies exact numeric parity between the new table-driven implementation and the untouched legacy baseline.

#### 4. Execution & Result Assembly

**`result = df.assign(final_price=[compute_final_price(t, a) for t, a in zip(df["tier"], df["amount"])])`**
- `df["tier"]`, `df["amount"]` — extract the two input columns from `df` as Pandas Series.
- `zip(...)` — pairs corresponding `(tier, amount)` values row-by-row without slow DataFrame `iterrows()` overhead.
- `[compute_final_price(t, a) for t, a in ...]` — list comprehension applying the verified pure pricing function to every paired row.
- `df.assign(final_price=...)` — returns a new DataFrame with the `final_price` column appended without mutating `df` in place.
- `result =` — binds the resulting DataFrame to the output variable expected by the grading harness.

#### Putting It Together
First, the characterization loop confirms `compute_final_price` matches `legacy_price` at `("vip", 99.99) -> 89.99`, `("vip", 100.0) -> 80.0`, `("standard", 100.0) -> 95.0`, and `("new", 50.0) -> 50.0`. Next, `df.assign(...)` evaluates `orders` row by row: order `1` (`vip`, `100.0`) gets `80.0`, order `2` (`vip`, `250.0`) gets `200.0`, order `3` (`standard`, `100.0`) gets `95.0`, and order `4` (`new`, `50.0`) falls back to `(1.00, 1.00)` and gets `50.0`, producing the 4-row `result` DataFrame.
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 3, 4],
                    "tier": ["vip", "vip", "standard", "new"],
                    "amount": [100.0, 250.0, 100.0, 50.0],
                    "final_price": [80.0, 200.0, 95.0, 50.0],
                }),
                "big_o_explanation": "**Time:** O(N) with O(1) dictionary rule lookup. **Space:** O(N).",
                "follow_up_probes": [
                    "How do you handle a case where characterization tests uncover an actual bug in legacy pricing—fix immediately or coordinate a versioned cutover?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Decouple I/O with Injectable Reader/Writer Adapters",
                "scenario": (
                    "A legacy job reads directly from S3, transforms in place, and writes directly to Postgres—making it untestable locally. "
                    "Refactor it into `run_pipeline(reader, transformer, writer)`:\n"
                    "- `reader()` returns a DataFrame.\n"
                    "- `transformer(df)` keeps only rows with `amount > 0` and aggregates total `amount` per `region` (`total_amount`), sorted by `region`.\n"
                    "- `writer(out_df)` persists the result.\n"
                    "Test `run_pipeline` using an in-memory `reader` returning `df` and an in-memory `written = []` fake `writer`, "
                    "assert `len(written) == 1`, and assign `result = written[0]`."
                ),
                "hint": "Keep `run_pipeline` tiny (`out = transformer(reader()); writer(out); return out`), then inject `lambda: df.copy()` and `written.append` in your test.",
                "data": orders_s2,
                "table_name": "orders",
                "evaluation_criteria": [
                    "Cleanly separates orchestration (`run_pipeline`) from storage I/O (`reader`, `writer`) and pure transform (`transformer`)",
                    "Tests end-to-end orchestration with zero external I/O using in-memory fakes",
                ],
                "solution_code": """\
def aggregate_positive_by_region(raw_df):
    valid = raw_df[raw_df["amount"] > 0].copy()
    return (
        valid.groupby("region", as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "total_amount"})
        .sort_values("region")
        .reset_index(drop=True)
    )


def run_pipeline(reader, transformer, writer):
    source_df = reader()
    transformed_df = transformer(source_df)
    writer(transformed_df)
    return transformed_df


# In-memory test doubles (zero S3 / Postgres dependencies)
written_batches = []
run_pipeline(
    reader=lambda: df.copy(),
    transformer=aggregate_positive_by_region,
    writer=lambda out: written_batches.append(out),
)

assert len(written_batches) == 1
result = written_batches[0]
""",
                "full_explanation": r"""
#### 1. Pure Transformation Function: `aggregate_positive_by_region`

**`def aggregate_positive_by_region(raw_df):`**
- `def` — declares a pure, storage-agnostic DataFrame transformation function with zero I/O dependencies.
- `aggregate_positive_by_region` — descriptive name communicating both the positive-amount filter and the regional sum.
- `(raw_df)` — single DataFrame parameter representing raw input orders; `:` opens the function body.

**`valid = raw_df[raw_df["amount"] > 0].copy()`**
- `raw_df["amount"] > 0` — produces a boolean mask Series that is `True` only for strictly positive amounts (filtering out negative refunds like `-5.0` and zero amounts).
- `raw_df[...]` — boolean-indexes `raw_df` to retain only rows where the mask is `True`.
- `.copy()` — creates an independent DataFrame copy so downstream operations never trigger Pandas `SettingWithCopyWarning` or mutate the caller's `raw_df`.
- `valid =` — binds the filtered DataFrame to a local variable.

**`return (`**
- `return (` — begins a parenthesized multi-line method chain so Python joins the chained transformation lines cleanly without backslashes and returns the final DataFrame.

**`valid.groupby("region", as_index=False)["amount"]`**
- `valid.groupby("region", as_index=False)` — partitions rows by `"region"` while keeping `"region"` as a regular column (instead of moving it into the DataFrame index).
- `["amount"]` — restricts the subsequent aggregation exclusively to the `"amount"` column.

**`.sum()`**
- `.sum()` — computes the total `"amount"` within each `"region"` group.

**`.rename(columns={"amount": "total_amount"})`**
- `.rename(...)` — returns a DataFrame with renamed columns.
- `columns={"amount": "total_amount"}` — maps the aggregated `"amount"` column to the required output column name `"total_amount"`.

**`.sort_values("region")`**
- `.sort_values("region")` — sorts output rows deterministically in ascending alphabetical order of `"region"`.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — replaces any shuffled post-sort index labels with a clean `0..N-1` `RangeIndex` (`drop=True` prevents the old index from being inserted as an extra column); the closing `)` finishes the `return` statement.

#### 2. Orchestration Function (Ports & Adapters): `run_pipeline`

**`def run_pipeline(reader, transformer, writer):`**
- `def` — declares the thin pipeline orchestrator using Dependency Inversion.
- `run_pipeline` — coordinates the Extract-Transform-Load lifecycle without knowing anything about S3, Postgres, or local memory.
- `(reader, transformer, writer)` — three injected callable dependencies: zero-arg `reader()`, single-arg `transformer(df)`, and single-arg `writer(df)`.

**`source_df = reader()`**
- `reader()` — invokes the injected extract adapter to load the source DataFrame (in production: S3/Snowflake; in tests: an in-memory lambda).
- `source_df =` — stores the extracted DataFrame.

**`transformed_df = transformer(source_df)`**
- `transformer(source_df)` — passes the extracted DataFrame into the pure business-logic function.
- `transformed_df =` — captures the aggregated output DataFrame.

**`writer(transformed_df)`**
- `writer(transformed_df)` — delegates persistence to the injected load adapter (in production: database write; in tests: appending to a local list).

**`return transformed_df`**
- `return transformed_df` — returns the transformed DataFrame to the caller for logging, chaining, or direct inspection.

#### 3. In-Memory Test Doubles & Pipeline Execution

**`written_batches = []`**
- `written_batches = []` — initializes an empty in-memory list acting as a fake storage sink to capture every DataFrame handed to `writer`.

**`run_pipeline(`**
- `run_pipeline(` — invokes the orchestrator with explicit keyword arguments binding each port to an in-memory test double.

**`reader=lambda: df.copy(),`**
- `reader=` — binds the extract port.
- `lambda: df.copy()` — zero-argument anonymous function returning a defensive copy of the fixture `df` with zero external I/O.

**`transformer=aggregate_positive_by_region,`**
- `transformer=aggregate_positive_by_region` — passes the real pure transformation function object (no parentheses, so `run_pipeline` invokes it at runtime).

**`writer=lambda out: written_batches.append(out),`**
- `writer=` — binds the load port.
- `lambda out: written_batches.append(out)` — single-argument anonymous fake that records each published DataFrame inside `written_batches` instead of writing to Postgres; the closing `)` executes `run_pipeline`.

#### 4. Verification & Result Assembly

**`assert len(written_batches) == 1`**
- `assert` — verifies the orchestration contract that `writer` was invoked exactly once.
- `len(written_batches) == 1` — confirms one batch was captured by the fake writer.

**`result = written_batches[0]`**
- `written_batches[0]` — retrieves the single persisted DataFrame from index `0` of the fake sink.
- `result =` — assigns it to the expected output variable.

#### Putting It Together
Calling `run_pipeline` triggers `reader()` to return a copy of `orders` containing rows `(101, "us", 40.0)`, `(102, "eu", -5.0)`, and `(103, "us", 60.0)`. `aggregate_positive_by_region` filters out order `102` (`-5.0 <= 0`), sums the two `"us"` rows (`40.0 + 60.0 = 100.0`), renames `"amount"` to `"total_amount"`, sorts by `"region"`, and resets the index. The fake `writer` appends that 1-row DataFrame (`region="us"`, `total_amount=100.0`) into `written_batches`, the `assert` confirms exactly 1 write occurred, and `result` receives `written_batches[0]`.
""",
                "expected_output": pd.DataFrame({
                    "region": ["us"],
                    "total_amount": [100.0],
                }),
                "big_o_explanation": "**Time:** O(N + R log R). **Space:** O(N).",
                "follow_up_probes": [
                    "How would you type `reader` and `writer` using Python `typing.Protocol` or `Callable` so static type checkers (`mypy`) validate adapters?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Performance-Safe Vectorized Refactor Under Parity Test",
                "scenario": (
                    "The legacy enrichment function loops over every row in `orders` and scans `catalog` inside a nested loop (O(N×M)) "
                    "to compute `line_total = qty * unit_price`, defaulting unmatched products (like `P3`) to `0.0`. "
                    "Refactor this into a vectorized `enrich_orders_fast(orders_df, catalog_df)` using `pd.merge(..., how='left')`, "
                    "prove bit-for-bit parity against `enrich_orders_legacy` using `pd.testing.assert_frame_equal`, "
                    "and assign `result = enrich_orders_fast(orders, catalog)` (columns: `order_id`, `product_id`, `qty`, `line_total`, sorted by `order_id`)."
                ),
                "hint": "Use `orders_df.merge(catalog_df, on='product_id', how='left')`, fill missing `unit_price` with `0.0`, multiply `qty * unit_price`, and drop `unit_price`.",
                "data": orders_s3,
                "table_name": "orders",
                "extra_tables": {"catalog": catalog_s3},
                "evaluation_criteria": [
                    "Replaces O(N×M) nested iteration with O(N + M) vectorized left merge",
                    "Preserves unmatched product `P3` with `line_total = 0.0` (instead of dropping it via inner join or leaving `NaN`)",
                    "Uses differential parity assertion (`assert_frame_equal`) against legacy implementation",
                ],
                "solution_code": """\
def enrich_orders_legacy(orders_df, catalog_df):
    rows = []
    for _, order in orders_df.iterrows():
        price = 0.0
        for _, item in catalog_df.iterrows():
            if item["product_id"] == order["product_id"]:
                price = float(item["unit_price"])
                break
        rows.append({
            "order_id": order["order_id"],
            "product_id": order["product_id"],
            "qty": order["qty"],
            "line_total": float(order["qty"]) * price,
        })
    return pd.DataFrame(rows).sort_values("order_id").reset_index(drop=True)


def enrich_orders_fast(orders_df, catalog_df):
    merged = orders_df.merge(catalog_df, on="product_id", how="left")
    merged["line_total"] = merged["qty"].astype(float) * merged["unit_price"].fillna(0.0)
    return (
        merged[["order_id", "product_id", "qty", "line_total"]]
        .sort_values("order_id")
        .reset_index(drop=True)
    )


expected_legacy = enrich_orders_legacy(orders, catalog)
fast_output = enrich_orders_fast(orders, catalog)
pd.testing.assert_frame_equal(fast_output, expected_legacy, check_dtype=False)

result = fast_output
""",
                "full_explanation": r"""
#### 1. Legacy O(N x M) Oracle Function: `enrich_orders_legacy`

**`def enrich_orders_legacy(orders_df, catalog_df):`**
- `def` — declares the slow reference oracle kept intact solely to verify behavioral parity during refactoring.
- `enrich_orders_legacy(orders_df, catalog_df)` — takes the orders and product catalog DataFrames as explicit arguments.

**`rows = []`**
- `rows = []` — initializes a list accumulator for enriched order dictionaries.

**`for _, order in orders_df.iterrows():`**
- `orders_df.iterrows()` — yields `(index, Series)` pairs one row at a time (slow Python-level iteration).
- `_, order` — unpacks and discards the DataFrame index into `_` while binding the current order row Series to `order`.

**`price = 0.0`**
- `price = 0.0` — initializes the default unit price to `0.0` so orders referencing a product absent from `catalog_df` (such as `"P3"`) yield a `0.0` line total rather than crashing or producing `NaN`.

**`for _, item in catalog_df.iterrows():`**
- `for _, item in catalog_df.iterrows():` — inner nested loop scanning `catalog_df` for every single order, creating O(N x M) time complexity.

**`if item["product_id"] == order["product_id"]:`**
- `if ... == ...:` — compares the catalog item's `"product_id"` against the current order's `"product_id"` to simulate a manual join.

**`price = float(item["unit_price"])`**
- `float(item["unit_price"])` — converts the matched catalog price to a Python `float`.
- `price =` — overwrites the `0.0` default with the matched unit price.

**`break`**
- `break` — exits the inner `catalog_df` scan immediately upon finding the first matching product.

**`rows.append({ "order_id": order["order_id"], "product_id": order["product_id"], "qty": order["qty"], "line_total": float(order["qty"]) * price })`**
- `rows.append({ ... })` — appends one freshly built dictionary per order to `rows`.
- `"order_id"`, `"product_id"`, `"qty"` — copies the three identifying/quantity fields verbatim from `order`.
- `"line_total": float(order["qty"]) * price` — casts `"qty"` to `float` and multiplies by `price` (evaluating to `0.0` for unmatched products).

**`return pd.DataFrame(rows).sort_values("order_id").reset_index(drop=True)`**
- `pd.DataFrame(rows)` — materializes the accumulated list of dicts into a DataFrame.
- `.sort_values("order_id")` — guarantees deterministic ascending row order by `"order_id"`.
- `.reset_index(drop=True)` — resets the index to a clean `0..N-1` sequence and drops the old index; `return` hands back the oracle DataFrame.

#### 2. Vectorized O(N + M) Replacement: `enrich_orders_fast`

**`def enrich_orders_fast(orders_df, catalog_df):`**
- `def` — declares the high-performance vectorized replacement matching the exact signature of `enrich_orders_legacy`.

**`merged = orders_df.merge(catalog_df, on="product_id", how="left")`**
- `orders_df.merge(catalog_df, ...)` — executes a C-level hash join in O(N + M) time instead of nested Python loops.
- `on="product_id"` — specifies the shared join key present in both DataFrames.
- `how="left"` — preserves every row from `orders_df` even when `"product_id"` has no match in `catalog_df` (leaving `"unit_price"` as `NaN` for unmatched products like `"P3"`, whereas an inner join would silently drop `"P3"`).
- `merged =` — binds the joined DataFrame.

**`merged["line_total"] = merged["qty"].astype(float) * merged["unit_price"].fillna(0.0)`**
- `merged["qty"].astype(float)` — converts the integer `"qty"` Series to `float` in one vectorized operation to guarantee exact float dtype parity with the legacy oracle.
- `merged["unit_price"].fillna(0.0)` — replaces `NaN` unit prices from unmatched left-join rows with `0.0`, replicating the legacy `price = 0.0` default.
- `*` — element-wise vectorized multiplication across all rows in C/NumPy.
- `merged["line_total"] =` — assigns the computed totals to a new `"line_total"` column.

**`return (`**
- `return (` — starts a parenthesized multi-line return expression that projects, sorts, and cleans the final DataFrame.

**`merged[["order_id", "product_id", "qty", "line_total"]]`**
- `merged[[...]]` — selects only the four required output columns in exact schema order, dropping the intermediate `"unit_price"` column introduced by `merge`.

**`.sort_values("order_id")`**
- `.sort_values("order_id")` — enforces deterministic ascending `"order_id"` order matching the legacy oracle.

**`.reset_index(drop=True)`**
- `.reset_index(drop=True)` — normalizes the row index to `0..N-1` so `assert_frame_equal` sees identical indices; closing `)` completes the `return`.

#### 3. Differential Parity Verification & Result Assembly

**`expected_legacy = enrich_orders_legacy(orders, catalog)`**
- `expected_legacy =` — runs the legacy oracle on `orders` and `catalog` to generate the golden-master DataFrame.

**`fast_output = enrich_orders_fast(orders, catalog)`**
- `fast_output =` — runs the vectorized implementation on the exact same inputs.

**`pd.testing.assert_frame_equal(fast_output, expected_legacy, check_dtype=False)`**
- `pd.testing.assert_frame_equal(...)` — Pandas testing utility verifying bit-for-bit equality of column names, row counts, indices, and every cell value (including `NaN` vs. `0.0` checks).
- `check_dtype=False` — tolerates benign integer width differences (e.g., `int64` vs. `int32` across platforms) while strictly enforcing equal values, column order, and index alignment.

**`result = fast_output`**
- `result = fast_output` — assigns the parity-verified vectorized DataFrame to the expected `result` output variable.

#### Putting It Together
With `orders` (`(1, P1, 2)`, `(2, P2, 1)`, `(3, P1, 3)`, `(4, P3, 4)`) and `catalog` (`P1 -> 10.0`, `P2 -> 25.0`), `enrich_orders_fast` left-joins `orders` to `catalog` so `P1` gets `10.0`, `P2` gets `25.0`, and unmatched `P3` gets `NaN`. `.fillna(0.0)` turns `P3`'s price into `0.0`, and vectorized multiplication computes `line_total` values `[20.0, 25.0, 30.0, 0.0]`. After dropping `unit_price`, sorting by `order_id`, and confirming exact equality with `enrich_orders_legacy` via `assert_frame_equal`, `fast_output` is assigned to `result`.
""",
                "expected_output": pd.DataFrame({
                    "order_id": [1, 2, 3, 4],
                    "product_id": ["P1", "P2", "P1", "P3"],
                    "qty": [2, 1, 3, 4],
                    "line_total": [20.0, 25.0, 30.0, 0.0],
                }),
                "big_o_explanation": (
                    "**Time:** Reduced from **O(N × M)** nested Python loops to **O(N + M)** C-level hash join + vectorized multiplication.\n"
                    "**Space:** O(N + M)."
                ),
                "follow_up_probes": [
                    "What happens to `enrich_orders_fast` if `catalog` accidentally contains duplicate `product_id`s? How does `validate='many_to_one'` catch that immediately?",
                ],
            },
        ],
    }
