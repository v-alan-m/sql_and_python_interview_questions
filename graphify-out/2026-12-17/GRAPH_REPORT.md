# Graph Report - sql_and_python_interview_questions  (2026-12-17)

## Corpus Check
- 132 files · ~230,025 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 498 nodes · 458 edges · 120 communities (119 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `16bc6b21`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_quiz.py
- Real-World Data Engineering Scenario Designs
- test_de_core.py
- ExerciseManager
- System Prompt — Multi-Stage Interview Exercise Generator
- System Prompt — Real-World DE Scenario Generator
- What You Do
- Stages
- Stages
- Stages
- Stages
- Sql and Python Interview Questions
- Scenario 3: Platform Engagement — Gaps & Islands
- Core Tasks
- Unique Elemments Created
- Content Tracks (Pick the Matching Track per Exercise/Stage)
- Content Tracks (Pick the Matching Track per Exercise/Stage)

## God Nodes (most connected - your core abstractions)
1. `ExerciseManager` - 20 edges
2. `_make_manager()` - 13 edges
3. `QuizApp` - 12 edges
4. `get_custom_css()` - 11 edges
5. `get_exercise_modules()` - 10 edges
6. `System Prompt — Real-World DE Scenario Generator` - 10 edges
7. `build_quiz_sections()` - 9 edges
8. `System Prompt — Multi-Stage Interview Exercise Generator` - 8 edges
9. `Real-World Data Engineering Scenario Designs` - 8 edges
10. `View Full Explanation — Rollout Tracker (Temporary)` - 8 edges

## Surprising Connections (you probably didn't know these)
- `QuizApp` --uses--> `ExerciseManager`  [INFERRED]
  quiz.py → core.py
- `build_quiz_sections()` --references--> `ExerciseManager`  [EXTRACTED]
  quiz.py → core.py
- `_build_sub_topic_metadata()` --references--> `ExerciseManager`  [EXTRACTED]
  quiz.py → core.py
- `_make_manager()` --calls--> `ExerciseManager`  [EXTRACTED]
  tests/test_quiz.py → core.py
- `test_centralized_button_variants_and_tactile_spring_css()` --calls--> `get_custom_css()`  [EXTRACTED]
  tests/test_quiz.py → styles.py

## Import Cycles
- None detected.

## Communities (120 total, 1 thin omitted)

### Community 0 - "test_quiz.py"
Cohesion: 0.22
Nodes (3): ExerciseManager, Return a deterministic metadata catalog of all loaded exercises., Filter exercises using structured metadata (tags, levels, modes) plus full-text

### Community 1 - "Real-World Data Engineering Scenario Designs"
Cohesion: 0.06
Nodes (34): 1. Find Inspiration, 2. Map to a Business Context, 3. Design 3–5 Progressive Stages, 4. Create 3–4 MCQ Questions, 5. Check for Reuse, 6. Follow the Exercise File Convention, Business Context, Business Context (+26 more)

### Community 2 - "test_de_core.py"
Cohesion: 0.10
Nodes (17): extract_test_cases(), get_exercise_modules(), Flattens the modules into a list of specific test cases to be parameterized., Dynamically discovers and yields all exercise modules in a given category folder, _all_de_architecture_modules(), _all_de_engineering_modules(), _all_mcq_modules(), Validate that every MCQ across Python Core, DE Core, SQL & Pandas, and Real-Worl (+9 more)

### Community 3 - "ExerciseManager"
Cohesion: 0.06
Nodes (41): build_quiz_sections(), _build_sub_topic_metadata(), estimate_section_height(), pack_sections_into_columns(), QuizApp, Return display names and canonical ordering for sub-topics from ExerciseManager., Estimate relative vertical height of a category section in checkbox-row units., Group filtered exercises into ordered, self-contained category sections. (+33 more)

### Community 4 - "System Prompt — Multi-Stage Interview Exercise Generator"
Cohesion: 0.15
Nodes (12): Exercise Tracking, `exercises/python/`, `exercises/sql_and_pandas/`, Processing Workflow Per Exercise, `.py` File Update Rules, Reference Document Format (`*_interview_stages.md`), Reference Example (Structure Only — Do NOT Copy Stage Content), Stage Design Principles (+4 more)

### Community 5 - "System Prompt — Real-World DE Scenario Generator"
Cohesion: 0.15
Nodes (12): Exercise Structure, Exercise Tracking, `exercises/real_world_scenarios/`, Initial Setup (Completed), MCQ Design Principles, Processing Workflow Per Exercise, `.py` File Creation Rules, Reference Examples (+4 more)

### Community 6 - "What You Do"
Cohesion: 0.17
Nodes (11): Critical Data & UI Constraints:, Example: Lead Engineer "Why" Content, Exercise Payload Structure Blueprint, System Prompt — Anki to Python Exercise Generator, Target Codebase, Task 1: Future Expansion Reference (UI Routing), Task 2: Parse and Map Anki Cards, Task 3: Create the Exercise `.py` File (+3 more)

### Community 7 - "Stages"
Cohesion: 0.22
Nodes (8): Data Schema (`pipeline_runs`), MCQ Bank, Scenario 4: Data Quality & Pipeline Monitoring, Stage 1: Null & Duplicate Detection, Stage 2: Flag Data Quality Violations, Stage 3: Anomaly Detection (Z-Score), Stage 4: SLA Monitoring Summary, Stages

### Community 8 - "Stages"
Cohesion: 0.22
Nodes (8): Data Schema (`raw_order_events`), MCQ Bank, Scenario 2: E-Commerce Order Pipeline — Batch vs Stream, Stage 1: Deduplicate Order Events, Stage 2: Latest Status Per Order, Stage 3: Build Fact Table, Stage 4: Handle Late-Arriving Data, Stages

### Community 9 - "Stages"
Cohesion: 0.22
Nodes (8): Data Schema (`raw_sales`), MCQ Bank, Scenario 5: Revenue Data Warehouse — Star Schema Design, Stage 1: Build Dimension Tables, Stage 2: Build Fact Table, Stage 3: Calculate Revenue KPIs, Stage 4: SCD Type 2 for Price Changes, Stages

### Community 10 - "Stages"
Cohesion: 0.22
Nodes (8): Data Schema (`raw_signups`), MCQ Bank, Scenario 1: User Growth Analytics Dashboard, Stage 1: Daily Signup Counts, Stage 2: Cumulative User Growth, Stage 3: Growth Rate Calculation, Stage 4: Channel-Segmented Growth, Stages

### Community 11 - "Sql and Python Interview Questions"
Cohesion: 0.22
Nodes (8): Additional Algos, Automated Tests, Available Scenarios:, Real World Scenarios, Run appplication, Running a Scenario, Sql and Python Interview Questions, Type into app's text area:

### Community 12 - "Scenario 3: Platform Engagement — Gaps & Islands"
Cohesion: 0.25
Nodes (7): Data Schema (`user_logins`), MCQ Bank, Scenario 3: Platform Engagement — Gaps & Islands, Stage 1: Consecutive Login Streaks, Stage 2: User Status Classification, Stage 3: Monthly Retention Cohort Table, Stages

### Community 13 - "Core Tasks"
Cohesion: 0.25
Nodes (7): Context, Core Tasks, Exercise Tracking List, System Prompt: Incrementally Adding Big O Notation & Explanations, Task 1: Streamlit UI Update (Run Once), Task 2: Update 5 Exercises per Session, Task 3: Test and Update Tracking

### Community 118 - "Content Tracks (Pick the Matching Track per Exercise/Stage)"
Cohesion: 0.06
Nodes (31): Batch 01 — `de_architecture/` (3 files | Track: `D+E`), Batch 02 — `de_python_and_sql_engineering/mid_de` Python-Only (3 files | Track: `A+E`), Batch 03 — `de_python_and_sql_engineering/` Dual-Language SQL+Python (2 files | Track: `A+B+E`), Batch 04 — `de_python_and_sql_engineering/senior_de` Python-Only (2 files | Track: `A+E`), Batch 05 — `real_world_scenarios/` Part 1 (2 files | Track: `A+B+E`), Batch 06 — `real_world_scenarios/` Part 2 (2 files | Track: `A+B+E`), Batch 07 — `real_world_scenarios/` Part 3 (2 files | Track: `A+B+E`), Batch 08 — `sql_and_pandas/` Part 1 (3 files | Track: `A+B`) (+23 more)

### Community 119 - "Content Tracks (Pick the Matching Track per Exercise/Stage)"
Cohesion: 0.09
Nodes (20): 5-Phase Execution Lifecycle, Core Architecture: Manual Two-Gear `invoke_subagent` (`Model="inherit"`), Mandatory User Handoff Directives (Session & Model Gear-Shift Rules), Phase 0 — Pilot Gate (Prerequisite Before Bulk Rollout), Phase 1 — Programmatic Discovery & Balanced Root Tracker Generation, Phase 2 — Parallel Disjoint Subagent Rollout (`Neon (High)` via `Model="inherit"`), Phase 3 — Final Holistic QA Audit & Cleanup (Fresh Session on `Neon (XHigh)`), System Prompt — Universal Batch Exercise Updates & Subagent QA Orchestrator (+12 more)

## Knowledge Gaps
- **135 isolated node(s):** `ButtonVariant`, `UiScaleSpec`, `Run appplication`, `Type into app's text area:`, `Automated Tests` (+130 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_resolve_full_explanation()` connect `ExerciseManager` to `test_de_core.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Why does `ExerciseManager` connect `test_quiz.py` to `ExerciseManager`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **What connects `ButtonVariant`, `UiScaleSpec`, `Run appplication` to the rest of the system?**
  _135 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Real-World Data Engineering Scenario Designs` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Should `test_de_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10344827586206896 - nodes in this community are weakly interconnected._
- **Should `ExerciseManager` be split into smaller, more focused modules?**
  _Cohesion score 0.06390977443609022 - nodes in this community are weakly interconnected._
- **Should `Content Tracks (Pick the Matching Track per Exercise/Stage)` be split into smaller, more focused modules?**
  _Cohesion score 0.0625 - nodes in this community are weakly interconnected._