import hashlib
import pandas as pd


def get_exercise():
    batch_s1 = [
        {"customer_id": 101, "order_date": "2024-03-05", "sku": "BOOK", "amount": 25.0},
        {"customer_id": 102, "order_date": "2024-03-05", "sku": "MUG", "amount": 15.0},
        {"customer_id": 101, "order_date": "2024-03-05", "sku": "BOOK", "amount": 25.0},
    ]

    events_s2 = [
        {"seq_id": 1, "order_id": "O1", "amount": 10.0},
        {"seq_id": 2, "order_id": "O2", "amount": 20.0},
        {"seq_id": 3, "order_id": "O3", "amount": 30.0},
        {"seq_id": 4, "order_id": "O4", "amount": 40.0},
    ]

    events_s3 = pd.DataFrame({
        "event_id": ["E1", "E2", "E3", "E4"],
        "event_date": ["2024-03-01", "2024-03-02", "2024-03-03", "2024-03-04"],
        "amount": [100.0, 200.0, 150.0, 50.0],
    })

    return {
        "levels": ['mid'],
        "tags": ['safe-reruns', 'idempotency', 'backfills', 'watermarks', 'hashing', 'python', 'pipelines'],
        "title": "Safe Re-runs in Python ETL: Hashing, Checkpoints & Backfills",
        "subtitle": "Deterministic Surrogate Keys, Idempotent Sinks, Watermark Recovery, Logical Windows",
        "description": (
            "Implement Python data-pipeline patterns that guarantee safe re-runs: "
            "replacing random UUIDs with deterministic content hashes, recovering safely from mid-batch "
            "failures via transactional watermarks, and parameterizing logical date windows for backfills."
        ),
        "difficulty_level": "mid",
        "source_inspiration": "Mid-Level Python DE Pipeline Reliability Interview",
        "data": pd.DataFrame(batch_s1),
        "table_name": "incoming_batch",
        "extra_tables": {"incoming_records": batch_s1},
        "allowed_modes": ["Python"],
        "hint_python": (
            "Generate a deterministic key using `hashlib.sha256(f'{customer_id}|{order_date}|{sku}'.encode()).hexdigest()[:12]`, "
            "upsert into a dict `sink[key] = ...`, and prove calling `run_batch(sink, incoming_records)` twice produces the exact same sink."
        ),
        "solution_python": """\
import hashlib


def make_surrogate_key(rec):
    raw = f"{rec['customer_id']}|{rec['order_date']}|{rec['sku']}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def run_batch(sink, records):
    for rec in records:
        key = make_surrogate_key(rec)
        sink[key] = {
            "record_key": key,
            "customer_id": rec["customer_id"],
            "order_date": rec["order_date"],
            "sku": rec["sku"],
            "amount": rec["amount"],
        }
    return sink


sink = {}
run_batch(sink, incoming_records)
first_snapshot = dict(sink)

# Re-run the exact same batch — must be 100% idempotent
run_batch(sink, incoming_records)
assert sink == first_snapshot
assert len(sink) == 2

result = (
    pd.DataFrame(sink.values())
    .sort_values(["customer_id", "sku"])
    .reset_index(drop=True)
)
""",
        "deep_dive": (
            "**Why Python ETL Scripts Break on Re-run:**\n"
            "1. **Random keys (`uuid.uuid4()`):** Every retry creates a brand-new ID, turning upserts into duplicate inserts.\n"
            "2. **Premature checkpointing:** Advancing a watermark *before* writing to the sink drops data permanently on crash; "
            "advancing *after* writing (at-least-once) paired with an idempotent sink yields end-to-end safe recovery.\n"
            "3. **Wall-clock coupling (`datetime.now()`):** Makes backfilling last Tuesday impossible without editing code."
        ),
        "big_o_explanation": (
            "**Time:** O(N) hash computation and dictionary upsert per batch.\n"
            "**Space:** O(U) where U is unique deterministic keys in the sink."
        ),
        "mcq_questions": [
            {
                "question": "Why should you prefer a deterministic hash (e.g., SHA-256 of natural keys) over `uuid.uuid4()` for surrogate keys in an ETL pipeline?",
                "stage_number": 1,
                "options": [
                    {"label": "A", "text": "`uuid.uuid4()` cannot be stored in Parquet", "is_correct": False},
                    {"label": "B", "text": "Deterministic hashes generate the exact same key on retries and backfills, enabling idempotent upserts without creating duplicate rows", "is_correct": True},
                    {"label": "C", "text": "SHA-256 hashes are always shorter than integers", "is_correct": False},
                    {"label": "D", "text": "Python's `uuid` module is not thread-safe", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Deterministic SHA-256 hashing of natural business keys produces the exact same surrogate key on retries and backfills, enabling idempotent upserts without duplicate rows.\n"
                    "- **A — Wrong:** UUID strings and 16-byte binaries store cleanly in Parquet; the real defect is non-determinism across retries.\n"
                    "- **C — Wrong:** A full SHA-256 hex digest is 64 characters (and even a 12-character prefix is wider than a 4- or 8-byte integer).\n"
                    "- **D — Wrong:** Python's `uuid.uuid4()` is thread-safe, so concurrency is not why it breaks ETL idempotency."
                ),
            },
            {
                "question": "In a checkpointed incremental loader, in what order must you perform: (1) write to idempotent sink and (2) commit new watermark?",
                "stage_number": 2,
                "options": [
                    {"label": "A", "text": "Commit the watermark first, then write to the sink", "is_correct": False},
                    {"label": "B", "text": "Write to the idempotent sink first, and commit the watermark ONLY after the write succeeds", "is_correct": True},
                    {"label": "C", "text": "Run both in separate uncoordinated threads", "is_correct": False},
                    {"label": "D", "text": "Never store a watermark; always scan the full source table", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Writing to an idempotent sink before committing the watermark guarantees at-least-once delivery without data loss, yielding effectively-once recovery after crashes.\n"
                    "- **A — Wrong:** Committing the watermark before writing permanently skips records if the process crashes mid-batch.\n"
                    "- **C — Wrong:** Running sink writes and watermark commits in uncoordinated threads creates race conditions that can advance the watermark past failed writes.\n"
                    "- **D — Wrong:** Scanning the entire source table on every run wastes compute and fails to scale on growing event tables."
                ),
            },
            {
                "question": "What makes a Python ETL job truly backfill-friendly in Airflow / Dagster / Prefect?",
                "stage_number": 3,
                "options": [
                    {"label": "A", "text": "Using `datetime.utcnow()` inside the query so it always fetches fresh data", "is_correct": False},
                    {"label": "B", "text": "Accepting explicit `[start_date, end_date]` logical window parameters and writing strictly to the corresponding target slice", "is_correct": True},
                    {"label": "C", "text": "Keeping mutable global counters across task runs", "is_correct": False},
                    {"label": "D", "text": "Disabling task retries in the orchestrator", "is_correct": False},
                ],
                "explanation": (
                    "**Why B is correct:** Explicit `[start_date, end_date]` logical window parameters decouple *when* a task runs from *which* data slice it processes, enabling safe parallel backfills and reproducible re-runs.\n"
                    "- **A — Wrong:** Calling `datetime.utcnow()` inside extraction logic couples queries to wall-clock time, making historical backfills impossible without editing code.\n"
                    "- **C — Wrong:** Mutable global counters leak state across retries and concurrent backfill tasks, causing non-deterministic outputs.\n"
                    "- **D — Wrong:** Disabling orchestrator retries turns transient infrastructure errors into manual failures instead of supporting safe backfills."
                ),
            },
        ],
        "interview_stages": [
            {
                "stage_number": 1,
                "title": "Deterministic Surrogate Keys & Idempotent Sink",
                "scenario": (
                    "`incoming_records` has no primary key and contains a duplicate retry (`customer_id=101`, `order_date='2024-03-05'`, `sku='BOOK'`). "
                    "Implement:\n"
                    "1. `make_surrogate_key(rec)` returning the first 12 hex characters of `SHA-256(f\"{customer_id}|{order_date}|{sku}\")`.\n"
                    "2. `run_batch(sink, records)` upserting records into `sink` keyed by `record_key`.\n"
                    "Run `run_batch` **twice** on the same `sink`, assert both runs produce identical state (`len(sink) == 2`), "
                    "and assign `result` to a DataFrame sorted by `['customer_id', 'sku']`."
                ),
                "hint": "Use `hashlib.sha256(raw.encode('utf-8')).hexdigest()[:12]` and overwrite `sink[key] = {...}`.",
                "data": pd.DataFrame(batch_s1),
                "table_name": "incoming_batch",
                "extra_tables": {"incoming_records": batch_s1},
                "evaluation_criteria": [
                    "Uses deterministic SHA-256 surrogate key instead of random UUIDs",
                    "Verifies idempotency by calling `run_batch` twice and asserting unchanged sink",
                ],
                "solution_code": """\
import hashlib


def make_surrogate_key(rec):
    raw = f"{rec['customer_id']}|{rec['order_date']}|{rec['sku']}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def run_batch(sink, records):
    for rec in records:
        key = make_surrogate_key(rec)
        sink[key] = {
            "record_key": key,
            "customer_id": rec["customer_id"],
            "order_date": rec["order_date"],
            "sku": rec["sku"],
            "amount": rec["amount"],
        }
    return sink


sink = {}
run_batch(sink, incoming_records)
first_snapshot = dict(sink)
run_batch(sink, incoming_records)
assert sink == first_snapshot
assert len(sink) == 2

result = (
    pd.DataFrame(sink.values())
    .sort_values(["customer_id", "sku"])
    .reset_index(drop=True)
)
""",
                "full_explanation": r"""
#### 1. Imports

**`import hashlib`**
- `import` — Python statement loading a standard-library module into the current namespace.
- `hashlib` — built-in cryptographic hashing library providing deterministic digest algorithms such as `sha256` (unlike Python's salted `hash()`, which changes across interpreter restarts).

#### 2. Deterministic Key Generator: `make_surrogate_key`

**`def make_surrogate_key(rec):`**
- `def` — declares a pure helper function isolating surrogate-key derivation.
- `make_surrogate_key` — descriptive snake_case name communicating that the function builds a repeatable primary key from business fields.
- `(rec)` — accepts a single raw order dictionary; `:` begins the indented function body.

**`raw = f"{rec['customer_id']}|{rec['order_date']}|{rec['sku']}"`**
- `raw =` — binds the canonical composite key string to a local variable.
- `f"..."` — formatted string literal interpolating the three natural business keys in fixed order.
- `rec['customer_id']`, `rec['order_date']`, `rec['sku']` — dictionary key lookups extracting the composite natural key fields.
- `|` — explicit field delimiter separating adjacent values so ambiguous concatenations (such as `"12" + "3"` vs. `"1" + "23"`) cannot collide into the same hash input.

**`return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]`**
- `raw.encode("utf-8")` — converts the Python `str` into deterministic UTF-8 `bytes`, which `hashlib` requires as input.
- `hashlib.sha256(...)` — computes a deterministic 256-bit SHA-256 hash object over those bytes.
- `.hexdigest()` — renders the binary digest as a 64-character lowercase hexadecimal string.
- `[:12]` — slice taking the first 12 hex characters (48 bits) as a compact, readable surrogate key; `return` hands it back to the caller.

#### 3. Idempotent Batch Loader: `run_batch`

**`def run_batch(sink, records):`**
- `def` — declares the batch upsert routine.
- `run_batch` — function name representing one batch load execution.
- `(sink, records)` — accepts the target dictionary `sink` (simulating a key-value or primary-key table) and an iterable of raw `records`; `:` opens the body.

**`for rec in records:`**
- `for` / `in` — iterates sequentially through every dictionary in `records`.
- `rec` — loop variable referencing the current incoming record.

**`key = make_surrogate_key(rec)`**
- `key =` — stores the deterministic 12-character hex surrogate key returned by `make_surrogate_key(rec)` for this record.

**`sink[key] = { "record_key": key, "customer_id": rec["customer_id"], "order_date": rec["order_date"], "sku": rec["sku"], "amount": rec["amount"], }`**
- `sink[key] =` — dictionary upsert by deterministic key: inserts a new row on first sighting and overwrites identically on duplicate retries instead of appending a duplicate row.
- `{ ... }` — allocates a fresh normalized dictionary containing `"record_key"` alongside the four business attributes (`"customer_id"`, `"order_date"`, `"sku"`, `"amount"`), avoiding in-place mutation of `rec`.

**`return sink`**
- `return sink` — returns the updated sink dictionary for caller inspection or chaining.

#### 4. Idempotency Verification & Result Assembly

**`sink = {}`**
- `sink = {}` — initializes an empty dictionary simulating a fresh target table before any batch runs.

**`run_batch(sink, incoming_records)`**
- `run_batch(sink, incoming_records)` — executes the first batch load, collapsing the duplicate retry inside `incoming_records` onto the same surrogate key.

**`first_snapshot = dict(sink)`**
- `dict(sink)` — creates a shallow copy capturing the exact key-value state after Run 1 so Run 2 can be compared against it.
- `first_snapshot =` — stores that baseline snapshot before re-running the batch.

**`run_batch(sink, incoming_records)`**
- `run_batch(sink, incoming_records)` — replays the exact same batch a second time against the populated `sink` to test re-run safety.

**`assert sink == first_snapshot`**
- `assert` — raises `AssertionError` if the condition is `False`, proving strict idempotency (`f(f(x)) == f(x)` in behavior).
- `sink == first_snapshot` — deep dictionary equality confirming Run 2 changed neither keys nor values.

**`assert len(sink) == 2`**
- `len(sink) == 2` — verifies that the 3 incoming rows (including 1 duplicate retry) collapsed into exactly 2 unique records.

**`result = (pd.DataFrame(sink.values()).sort_values(["customer_id", "sku"]).reset_index(drop=True))`**
- `(...)` — parenthesized multi-line expression enabling clean vertical method chaining without line-continuation backslashes.
- `sink.values()` — extracts the collection of deduplicated record dictionaries from the sink.
- `pd.DataFrame(...)` — builds a 5-column Pandas DataFrame (`record_key`, `customer_id`, `order_date`, `sku`, `amount`).
- `.sort_values(["customer_id", "sku"])` — enforces deterministic row ordering by `customer_id` then `sku` ascending.
- `.reset_index(drop=True)` — replaces the post-sort index with a clean `0..N-1` integer RangeIndex without keeping the old index as a column; `result =` assigns the final output.

#### Putting It Together
Scanning `incoming_records`, row 1 (`customer_id=101`, `"2024-03-05"`, `"BOOK"`, `25.0`) hashes `"101|2024-03-05|BOOK"` to a deterministic 12-character `record_key` and writes to `sink[key]`. Row 2 (`102`, `"2024-03-05"`, `"MUG"`, `15.0`) hashes `"102|2024-03-05|MUG"` to a second distinct key. Row 3 repeats row 1 (`101`, `"BOOK"`), reproduces the exact same key, and overwrites `sink[key]` in place. After `first_snapshot = dict(sink)`, the second `run_batch` overwrites those same 2 keys identically (`sink == first_snapshot`, `len(sink) == 2`), and sorting `sink.values()` by `["customer_id", "sku"]` produces the 2-row DataFrame `result`.
""",
                "expected_output": pd.DataFrame({
                    "record_key": [
                        hashlib.sha256(b"101|2024-03-05|BOOK").hexdigest()[:12],
                        hashlib.sha256(b"102|2024-03-05|MUG").hexdigest()[:12],
                    ],
                    "customer_id": [101, 102],
                    "order_date": ["2024-03-05", "2024-03-05"],
                    "sku": ["BOOK", "MUG"],
                    "amount": [25.0, 15.0],
                }),
                "big_o_explanation": "**Time:** O(N) hashing + dict upsert. **Space:** O(U) unique keys.",
                "follow_up_probes": [
                    "Why is inserting a delimiter like `|` important before hashing (e.g., `'12' + '3'` vs `'1' + '23'`)?",
                ],
            },
            {
                "stage_number": 2,
                "title": "Crash Recovery with Transactional Watermark",
                "scenario": (
                    "Simulate an incremental loader `process_batch(events, sink, state, fail_on_seq=None)` where `state = {'watermark': 0}`. "
                    "It reads only events with `seq_id > state['watermark']` (in ascending `seq_id` order), stages/upserts them into `sink` keyed by `order_id`, "
                    "and raises `RuntimeError` if `seq_id == fail_on_seq`. **Crucially**, `state['watermark']` must ONLY advance after the entire batch succeeds "
                    "(so if attempt 1 fails at `seq_id=3`, `watermark` stays `0`, and attempt 2 replays `seq_id 1..4` cleanly with zero duplicates and advances `watermark` to `4`). "
                    "Simulate attempt 1 failing on `seq_id=3`, assert `state['watermark'] == 0`, then run attempt 2 (`fail_on_seq=None`), assert `state['watermark'] == 4`, "
                    "and assign `result` to the sorted sink DataFrame (`seq_id`, `order_id`, `amount`)."
                ),
                "hint": "Stage writes or upsert into `sink` inside the loop, and put `state['watermark'] = max_seq` ONLY after the loop completes without raising.",
                "data": pd.DataFrame(events_s2),
                "table_name": "events",
                "extra_tables": {"events_list": events_s2},
                "evaluation_criteria": [
                    "Does NOT advance `state['watermark']` when `RuntimeError` occurs mid-batch",
                    "Retry replays cleanly into idempotent `sink` without duplicating `O1`/`O2`",
                    "Advances `state['watermark']` to `4` only after full batch completion",
                ],
                "solution_code": """\
def process_batch(events, sink, state, fail_on_seq=None):
    pending = sorted(
        [e for e in events if e["seq_id"] > state["watermark"]],
        key=lambda e: e["seq_id"],
    )
    if not pending:
        return
    for ev in pending:
        if fail_on_seq is not None and ev["seq_id"] == fail_on_seq:
            raise RuntimeError(f"Simulated crash on seq_id={ev['seq_id']}")
        sink[ev["order_id"]] = dict(ev)
    # Commit watermark ONLY after all writes succeed
    state["watermark"] = pending[-1]["seq_id"]


sink = {}
state = {"watermark": 0}

# Attempt 1: crashes halfway after writing O1 and O2
try:
    process_batch(events_list, sink, state, fail_on_seq=3)
    raise AssertionError("Expected simulated crash")
except RuntimeError:
    pass

assert state["watermark"] == 0  # Watermark did NOT advance on failure!

# Attempt 2: safe replay from watermark 0
process_batch(events_list, sink, state, fail_on_seq=None)
assert state["watermark"] == 4
assert len(sink) == 4

result = pd.DataFrame(sink.values()).sort_values("seq_id").reset_index(drop=True)
""",
                "full_explanation": r"""
#### 1. Incremental Loader with Deferred Watermark: `process_batch`

**`def process_batch(events, sink, state, fail_on_seq=None):`**
- `def` — declares the incremental batch processing function.
- `process_batch` — descriptive name modeling one checkpointed load attempt.
- `events` — list of raw event dictionaries containing monotonic `seq_id` values.
- `sink` — dictionary representing an idempotent destination table keyed by `order_id`.
- `state` — mutable state dictionary holding `"watermark"` (the highest `seq_id` durably processed so far).
- `fail_on_seq=None` — optional fault-injection parameter defaulting to `None` (no simulated crash) so tests can trigger a deterministic mid-batch failure; `:` opens the body.

**`pending = sorted([e for e in events if e["seq_id"] > state["watermark"]], key=lambda e: e["seq_id"],)`**
- `[e for e in events if e["seq_id"] > state["watermark"]]` — list comprehension filtering strictly to unprocessed events whose `seq_id` exceeds the committed watermark (`>` prevents reprocessing already-committed rows on normal runs).
- `sorted(..., key=lambda e: e["seq_id"])` — orders pending events in ascending `seq_id` sequence so the final element `pending[-1]` is guaranteed to hold the maximum `seq_id` in the batch.
- `pending =` — stores the ordered slice of events to process.

**`if not pending:`**
- `if not pending:` — early-exit guard checking whether `pending` is an empty list (falsy), which happens when no new events exist beyond the current watermark.

**`return`**
- `return` — exits early (`None`) without touching `sink` or attempting `pending[-1]` (which would raise `IndexError` on an empty list).

**`for ev in pending:`**
- `for ev in pending:` — iterates over each unprocessed event dictionary in ascending `seq_id` order.

**`if fail_on_seq is not None and ev["seq_id"] == fail_on_seq:`**
- `fail_on_seq is not None` — identity check confirming fault injection is enabled (safer than `if fail_on_seq:` if a test ever passed `0`).
- `and` — short-circuit logical AND ensuring the equality check runs only when fault injection is active.
- `ev["seq_id"] == fail_on_seq` — triggers the crash on the exact target sequence number.

**`raise RuntimeError(f"Simulated crash on seq_id={ev['seq_id']}")`**
- `raise` — aborts execution immediately and unwinds out of `process_batch`, skipping the watermark update at the bottom of the function.
- `RuntimeError(...)` — standard exception simulating an unexpected mid-batch infrastructure failure, formatted with the failing `ev['seq_id']`.

**`sink[ev["order_id"]] = dict(ev)`**
- `sink[ev["order_id"]] =` — idempotent upsert keyed by `"order_id"`, so replaying an already-written record after a crash overwrites the existing entry instead of creating a duplicate.
- `dict(ev)` — shallow-copies `ev` so the sink stores an independent dictionary rather than sharing a mutable reference with `events`.

**`state["watermark"] = pending[-1]["seq_id"]`**
- `pending[-1]["seq_id"]` — reads the highest `seq_id` from the last item of the ascending-sorted `pending` list.
- `state["watermark"] =` — commits the new checkpoint ONLY after the entire loop succeeds without raising, guaranteeing at-least-once delivery with zero data loss.

#### 2. Crash-and-Recovery Simulation & Assertions

**`sink = {}`**
- `sink = {}` — initializes an empty target sink dictionary.

**`state = {"watermark": 0}`**
- `state = {"watermark": 0}` — initializes the persistent checkpoint at `0` so all positive `seq_id` values (`1..4`) are initially pending.

**`try:`**
- `try:` — begins an exception-handling block used to assert that Attempt 1 fails as expected.

**`process_batch(events_list, sink, state, fail_on_seq=3)`**
- `process_batch(...)` — runs Attempt 1 with `fail_on_seq=3`, writing `O1` (`seq_id=1`) and `O2` (`seq_id=2`) before crashing on `seq_id=3`.

**`raise AssertionError("Expected simulated crash")`**
- `raise AssertionError(...)` — safety net that fails the test immediately if `process_batch` ever returns normally instead of raising `RuntimeError`.

**`except RuntimeError:`**
- `except RuntimeError:` — catches only the expected simulated crash exception (never a bare `except:`), letting unrelated bugs surface immediately.

**`pass`**
- `pass` — intentional no-op acknowledging that the expected `RuntimeError` occurred.

**`assert state["watermark"] == 0`**
- `assert state["watermark"] == 0` — verifies the core durability invariant: despite partial writes (`O1`, `O2`), the watermark stayed at `0` so no records can be skipped on retry.

**`process_batch(events_list, sink, state, fail_on_seq=None)`**
- `process_batch(...)` — runs Attempt 2 cleanly (`fail_on_seq=None`), replaying from `watermark=0` through all four events.

**`assert state["watermark"] == 4`**
- `assert state["watermark"] == 4` — confirms the watermark advanced to the highest `seq_id` (`4`) once all writes completed.

**`assert len(sink) == 4`**
- `assert len(sink) == 4` — confirms replaying `O1` and `O2` produced zero duplicate entries in the sink.

#### 3. Result Assembly

**`result = pd.DataFrame(sink.values()).sort_values("seq_id").reset_index(drop=True)`**
- `pd.DataFrame(sink.values())` — builds a DataFrame (`seq_id`, `order_id`, `amount`) from the four unique sink dictionaries.
- `.sort_values("seq_id")` — sorts rows in ascending `seq_id` order (`1, 2, 3, 4`).
- `.reset_index(drop=True)` — resets the DataFrame index cleanly to `0..3`; `result =` assigns the final DataFrame.

#### Putting It Together
Starting from `state = {"watermark": 0}` on `events_list` (`O1`..`O4` with `seq_id` `1`..`4`), Attempt 1 (`fail_on_seq=3`) writes `O1` (`10.0`) and `O2` (`20.0`) into `sink` and then raises `RuntimeError` on `seq_id=3`, bypassing the watermark commit so `state["watermark"]` remains `0`. Attempt 2 (`fail_on_seq=None`) re-reads all 4 events (`seq_id > 0`), overwrites `O1` and `O2` idempotently, inserts `O3` (`30.0`) and `O4` (`40.0`), and commits `state["watermark"] = 4`. Sorting `sink.values()` by `seq_id` yields the complete 4-row DataFrame `result`.
""",
                "expected_output": pd.DataFrame({
                    "seq_id": [1, 2, 3, 4],
                    "order_id": ["O1", "O2", "O3", "O4"],
                    "amount": [10.0, 20.0, 30.0, 40.0],
                }),
                "big_o_explanation": "**Time:** O(N log N) sorting pending batch. **Space:** O(N).",
                "follow_up_probes": [
                    "What happens if the sink is NOT idempotent (e.g., append-only file) when Attempt 1 wrote `O1` and `O2` before crashing at `seq_id=3`?",
                    "How do staging tables or write-ahead transactions make the entire batch all-or-nothing even before replay?",
                ],
            },
            {
                "stage_number": 3,
                "title": "Parameterized Logical-Date Backfill Window",
                "scenario": (
                    "Refactor an un-backfillable script into `extract_window(events_df, start_date, end_date)` that filters "
                    "`start_date <= event_date < end_date` (half-open interval `[start, end)` — the standard pattern in Airflow/SQL so adjacent windows never overlap or miss midnight!). "
                    "Verify with assertions that `[2024-03-01, 2024-03-03)` and `[2024-03-03, 2024-03-05)` partition all 4 rows with zero overlap, "
                    "and assign `result = extract_window(df, '2024-03-02', '2024-03-04')`."
                ),
                "hint": "Use `(events_df['event_date'] >= start_date) & (events_df['event_date'] < end_date)` so adjacent windows tile cleanly.",
                "data": events_s3,
                "table_name": "events",
                "evaluation_criteria": [
                    "Implements half-open `[start_date, end_date)` interval cleanly",
                    "Proves zero boundary overlap across adjacent windows via unit assertions",
                ],
                "solution_code": """\
def extract_window(events_df, start_date, end_date):
    mask = (events_df["event_date"] >= start_date) & (events_df["event_date"] < end_date)
    return events_df.loc[mask].copy().sort_values("event_id").reset_index(drop=True)


w1 = extract_window(df, "2024-03-01", "2024-03-03")
w2 = extract_window(df, "2024-03-03", "2024-03-05")
assert set(w1["event_id"]).isdisjoint(set(w2["event_id"]))
assert len(w1) + len(w2) == len(df)

result = extract_window(df, "2024-03-02", "2024-03-04")
""",
                "full_explanation": r"""
#### 1. Parameterized Window Extractor: `extract_window`

**`def extract_window(events_df, start_date, end_date):`**
- `def` — declares a pure, backfill-safe extraction function with zero wall-clock calls (`datetime.now()` / `date.today()`).
- `extract_window` — descriptive name indicating a logical-date slice extraction.
- `events_df` — source Pandas DataFrame containing an `"event_date"` column.
- `start_date`, `end_date` — explicit window bounds defining the half-open interval `[start_date, end_date)`; `:` starts the function body.

**`mask = (events_df["event_date"] >= start_date) & (events_df["event_date"] < end_date)`**
- `events_df["event_date"] >= start_date` — vectorized boolean `Series` implementing the **inclusive** lower bound (`>=`) so rows on `start_date` are kept (ISO `"YYYY-MM-DD"` strings compare lexicographically in exact chronological order).
- `events_df["event_date"] < end_date` — vectorized boolean `Series` implementing the **exclusive** upper bound (`<`) so the boundary date belongs strictly to the next adjacent window.
- `(...) & (...)` — bitwise AND combining both masks element-by-element; parentheses are mandatory in Python/Pandas because `&` binds tighter than `>=` and `<`.
- `mask =` — stores the combined boolean filter `Series`.

**`return events_df.loc[mask].copy().sort_values("event_id").reset_index(drop=True)`**
- `events_df.loc[mask]` — selects only the rows where `mask` is `True`.
- `.copy()` — materializes an independent DataFrame copy so downstream edits never trigger `SettingWithCopyWarning` or mutate the caller's `events_df`.
- `.sort_values("event_id")` — enforces deterministic row ordering by `event_id` ascending.
- `.reset_index(drop=True)` — replaces the filtered row indices with a clean `0..K-1` RangeIndex; `return` hands back the sliced DataFrame.

#### 2. Adjacent-Window Partition Assertions

**`w1 = extract_window(df, "2024-03-01", "2024-03-03")`**
- `w1 =` — extracts the first 2-day half-open window `["2024-03-01", "2024-03-03")` containing events on `2024-03-01` and `2024-03-02` only.

**`w2 = extract_window(df, "2024-03-03", "2024-03-05")`**
- `w2 =` — extracts the immediately adjacent window `["2024-03-03", "2024-03-05")` starting at `w1`'s exact `end_date`, capturing `2024-03-03` and `2024-03-04`.

**`assert set(w1["event_id"]).isdisjoint(set(w2["event_id"]))`**
- `set(w1["event_id"])` / `set(w2["event_id"])` — converts each window's `event_id` column into a `set` of IDs.
- `.isdisjoint(...)` — returns `True` only when the two sets share zero elements, proving boundary row `E3` (`2024-03-03`) was not double-counted.
- `assert` — fails fast if adjacent windows ever overlap.

**`assert len(w1) + len(w2) == len(df)`**
- `len(w1) + len(w2) == len(df)` — verifies completeness: together the two disjoint windows account for all 4 rows in `df`, proving no boundary row fell through a gap.

#### 3. Target Backfill Execution

**`result = extract_window(df, "2024-03-02", "2024-03-04")`**
- `extract_window(df, "2024-03-02", "2024-03-04")` — runs the parameterized slice for `["2024-03-02", "2024-03-04")`.
- `result =` — assigns the resulting 2-row DataFrame expected by the grading harness.

#### Putting It Together
Given `df` with `E1` (`2024-03-01`), `E2` (`2024-03-02`), `E3` (`2024-03-03`), and `E4` (`2024-03-04`), the tiling test puts `{E1, E2}` into `w1` and `{E3, E4}` into `w2`, satisfying both `.isdisjoint()` and `2 + 2 == 4`. Executing `extract_window(df, "2024-03-02", "2024-03-04")` then excludes `E1` (`< "2024-03-02"`) and `E4` (`>= "2024-03-04"`), returning the copied, sorted DataFrame containing `E2` (`200.0`) and `E3` (`150.0`) as `result`.
""",
                "expected_output": pd.DataFrame({
                    "event_id": ["E2", "E3"],
                    "event_date": ["2024-03-02", "2024-03-03"],
                    "amount": [200.0, 150.0],
                }),
                "big_o_explanation": "**Time:** O(N) boolean mask scan. **Space:** O(K) for matching window slice.",
                "follow_up_probes": [
                    "Why is a half-open `[start, end)` window strictly safer than `BETWEEN start AND end` for timestamp columns with fractional seconds?",
                ],
            },
        ],
    }
