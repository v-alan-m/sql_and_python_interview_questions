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
                    "If a job retries after partial failure, `uuid.uuid4()` generates fresh IDs so an upsert cannot match previously written rows. "
                    "Deterministic hashing of natural business keys makes keys reproducible across retries and backfills."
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
                    "If you commit the watermark before writing and crash in between, those records are skipped forever (data loss). "
                    "Writing first and committing last gives at-least-once delivery; combining that with an idempotent sink achieves effectively-once behavior."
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
                    "Explicit logical-date parameters decouple *when* the job runs from *which* data slice it computes, "
                    "allowing safe parallel backfills and reproducible re-runs."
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
