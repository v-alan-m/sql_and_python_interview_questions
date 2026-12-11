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
                    "Characterization tests document what the legacy system *actually* does (including subtle boundary quirks downstream consumers rely on), "
                    "turning a risky rewrite into a series of safe, verified refactor steps."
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
                    "Patching internal SDK calls couples tests to implementation details. Defining thin reader/writer boundaries lets you test "
                    "orchestration and transforms with simple in-memory fakes and swap storage engines (local, S3, DuckDB, Snowflake) cleanly."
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
                    "Using the legacy implementation as a differential test oracle catches subtle regressions—like unmatched `P3` products turning into `NaN` vs. `0.0` "
                    "or `INNER` vs. `LEFT` join semantics—before code ever reaches production."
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
