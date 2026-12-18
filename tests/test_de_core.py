import pytest
import pandas as pd
import duckdb
from tests.conftest import get_exercise_modules, extract_test_cases


def _all_de_engineering_modules():
    return get_exercise_modules("de_python_and_sql_engineering")


def _all_de_architecture_modules():
    return get_exercise_modules("de_architecture")


def _all_mcq_modules():
    modules = []
    for folder in ("python_core", "de_architecture", "de_python_and_sql_engineering", "sql_and_pandas", "real_world_scenarios"):
        modules.extend(get_exercise_modules(folder))
    return modules


@pytest.mark.parametrize(
    "exercise_key,test_name,test_data",
    extract_test_cases(_all_de_engineering_modules(), mode="Python"),
)
def test_de_python_engineering_exercises(exercise_key, test_name, test_data):
    raw_data = test_data["data"]
    code = test_data["solution_code"]
    is_stage = test_data["is_stage"]
    table_name = test_data.get("table_name", "df")
    extra_tables = test_data.get("extra_tables", {})

    ldict = {"pd": pd}
    if isinstance(raw_data, pd.DataFrame):
        ldict["df"] = raw_data.copy()
        if table_name and table_name != "df":
            ldict[table_name] = raw_data.copy()
    elif isinstance(raw_data, str):
        ldict["data_snippet"] = raw_data

    for extra_name, extra_df in extra_tables.items():
        ldict[extra_name] = extra_df.copy() if isinstance(extra_df, pd.DataFrame) else extra_df

    try:
        exec(code, ldict, ldict)
    except Exception as e:
        pytest.fail(f"Execution failed for {exercise_key} ({test_name}): {e}")

    result = ldict.get("result", None)
    if result is None:
        pytest.fail(f"Python solution failed for {exercise_key} ({test_name}): 'result' not assigned.")

    if is_stage and "expected_output" in test_data and test_data["expected_output"] is not None:
        expected = test_data["expected_output"]
        if isinstance(result, pd.DataFrame) and isinstance(expected, pd.DataFrame):
            pd.testing.assert_frame_equal(
                result.reset_index(drop=True),
                expected.reset_index(drop=True),
                check_dtype=False,
            )
        else:
            assert result == expected


_sql_cases = extract_test_cases(_all_de_engineering_modules(), mode="SQL")

if _sql_cases:
    @pytest.mark.parametrize("exercise_key,test_name,test_data", _sql_cases)
    def test_de_python_engineering_sql_exercises(exercise_key, test_name, test_data):
        df_sql = test_data["data"].copy()
        code = test_data["solution_code"]
        table_name = test_data.get("table_name", "df")
        extra_tables = test_data.get("extra_tables", {})
        is_stage = test_data.get("is_stage", False)
        registered = []

        try:
            duckdb.register(table_name, df_sql)
            registered.append(table_name)
            for extra_name, extra_df in extra_tables.items():
                if isinstance(extra_df, pd.DataFrame):
                    duckdb.register(extra_name, extra_df.copy())
                    registered.append(extra_name)
            result = duckdb.query(code).to_df()

            if not isinstance(result, pd.DataFrame):
                pytest.fail(f"SQL did not return a DataFrame. Got {type(result)}")

            if is_stage and "expected_output" in test_data and test_data["expected_output"] is not None:
                expected = test_data["expected_output"]
                for col in expected.columns:
                    if col in result.columns and str(expected[col].dtype).startswith("datetime64"):
                        result[col] = pd.to_datetime(result[col]).astype(expected[col].dtype)
                pd.testing.assert_frame_equal(
                    result.reset_index(drop=True),
                    expected.reset_index(drop=True),
                    check_dtype=False,
                )
        except Exception as e:
            pytest.fail(f"SQL Execution failed for {exercise_key} ({test_name}): {e}")
        finally:
            for t_name in registered:
                try:
                    duckdb.unregister(t_name)
                except Exception:
                    pass


def test_mcq_schema_integrity():
    """Validate that every MCQ across Python Core, DE Core, SQL & Pandas, and Real-World Scenarios is well-formed."""
    modules = _all_mcq_modules()
    assert len(modules) > 0

    for exercise_key, module in modules:
        ex = module.get_exercise()
        mcqs = ex.get("mcq_questions", [])
        if ex.get("render_mode") == "mcq" or exercise_key.startswith("python_core > "):
            assert len(mcqs) > 0, f"MCQ-primary exercise {exercise_key} has no mcq_questions"
        for idx, mcq in enumerate(mcqs):
            question = (mcq.get("question") or "").strip()
            assert question, f"{exercise_key} MCQ #{idx} missing question"
            assert question.lower() != "select correct answers:", f"{exercise_key} MCQ #{idx} uses placeholder question"
            assert mcq.get("explanation"), f"{exercise_key} MCQ #{idx} missing explanation"
            options = mcq.get("options", [])
            assert len(options) == 4, f"{exercise_key} MCQ #{idx} must have 4 options"
            correct = [o for o in options if o.get("is_correct")]
            if exercise_key.startswith("python_core > "):
                assert len(correct) >= 1, f"{exercise_key} MCQ #{idx} must have at least 1 correct option"
            else:
                assert len(correct) == 1, f"{exercise_key} MCQ #{idx} must have exactly 1 correct option"
            labels = [o.get("label") for o in options]
            assert labels == ["A", "B", "C", "D"], f"{exercise_key} MCQ #{idx} invalid labels: {labels}"


def test_mcq_ui_renders_prefixed_questions_for_single_and_multi_mcqs():
    """Ensure both Python (Core) and DE Architecture MCQs render Q1:/Q2: prompts above options."""
    import os
    from streamlit.testing.v1 import AppTest

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    def _run_render(key, category, stage=1):
        app_code = (
            f"import os, streamlit as st\n"
            f"os.chdir({project_root!r})\n"
            f"from core import ExerciseManager\n"
            f"from ui_components import render_exercise\n"
            f"em = ExerciseManager()\n"
            f"st.session_state['stage_{key}'] = {stage}\n"
            f"render_exercise(em.exercises[{key!r}], {key!r}, {category!r})\n"
        )
        return AppTest.from_string(app_code, default_timeout=15).run()

    # Single-question Python (Core) exercise must show Q1: prefix + question
    at_py = _run_render("python_core > python_system > aliasing", "Python (Core)", stage=1)
    py_markdowns = [m.value for m in at_py.markdown]
    assert any("#### Q1: What will be the output of `print(sample1.get_data())`?" in m for m in py_markdowns)

    # Multi-question DE Architecture stage must show Q1: and Q2:
    at_de_s1 = _run_render(
        "de_architecture > entry_de > format_tradeoffs_basics",
        "DE Architecture & Formats (MCQ)",
        stage=1,
    )
    de_s1_markdowns = [m.value for m in at_de_s1.markdown]
    assert any(m.startswith("#### Q1: Why does Parquet") for m in de_s1_markdowns)
    assert any(m.startswith("#### Q2: When is JSONL") for m in de_s1_markdowns)

    # Single-question DE Architecture stage (Stage 3) must also include Q1: prefix
    at_de_s3 = _run_render(
        "de_architecture > entry_de > format_tradeoffs_basics",
        "DE Architecture & Formats (MCQ)",
        stage=3,
    )
    de_s3_markdowns = [m.value for m in at_de_s3.markdown]
    assert any(m.startswith("#### Q1: For a modern cloud data lake") for m in de_s3_markdowns)


def test_split_de_categories_are_mode_pure():
    """Ensure DE Architecture is 100% MCQ-only and DE Python and SQL Engineering is 100% runnable coding."""
    arch_modules = _all_de_architecture_modules()
    eng_modules = _all_de_engineering_modules()
    assert len(arch_modules) == 3
    assert len(eng_modules) == 8

    for key, mod in arch_modules:
        ex = mod.get_exercise()
        assert ex.get("render_mode") == "mcq", f"{key} in de_architecture must have render_mode='mcq'"

    for key, mod in eng_modules:
        ex = mod.get_exercise()
        assert ex.get("render_mode") != "mcq", f"{key} in de_python_and_sql_engineering must be a runnable coding exercise"


def test_fx_fallback_and_single_table_caption_render_cleanly():
    """Regression check: zero JSON warnings on fx_rates DataFrame & table caption on single-table SQL stages."""
    import os
    from streamlit.testing.v1 import AppTest

    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    def _run_stage(key, category, stage):
        app_code = (
            f"import os, streamlit as st\n"
            f"os.chdir({project_root!r})\n"
            f"from core import ExerciseManager\n"
            f"from ui_components import render_exercise\n"
            f"em = ExerciseManager()\n"
            f"st.session_state['stage_{key}'] = {stage}\n"
            f"render_exercise(em.exercises[{key!r}], {key!r}, {category!r})\n"
        )
        return AppTest.from_string(app_code, default_timeout=15).run()

    fx_key = "de_python_and_sql_engineering > mid_de > tdd_protocol_fakes_fx_fallback"
    for stage_num in (1, 2, 3):
        at_fx = _run_stage(fx_key, "DE Python and SQL Engineering", stage_num)
        assert list(at_fx.exception) == []
        assert list(at_fx.warning) == []

    inc_key = "de_python_and_sql_engineering > mid_de > dbt_incremental_lookback_merge"
    at_inc = _run_stage(inc_key, "DE Python and SQL Engineering", 2)
    assert list(at_inc.exception) == []
    assert list(at_inc.warning) == []
    captions = [c.value for c in at_inc.caption]
    assert any("Table: `stg_orders` (also available as `df`)" in c for c in captions)


def test_full_explanation_resolution_and_expander_placement():
    """Verify _resolve_full_explanation across modes/archetypes and UI expander ordering on pilot exercise."""
    import os
    from streamlit.testing.v1 import AppTest
    from ui_components import _resolve_full_explanation

    # 1. Pure resolution logic across Python, SQL, flat, and unmigrated dicts
    staged_dual = {
        "solution_code": "result = df",
        "solution_sql": "SELECT * FROM df",
        "full_explanation": "PY_WALKTHROUGH",
        "full_explanation_sql": "SQL_WALKTHROUGH",
    }
    assert _resolve_full_explanation({}, staged_dual, "Python") == "PY_WALKTHROUGH"
    assert _resolve_full_explanation({}, staged_dual, "SQL") == "SQL_WALKTHROUGH"

    flat_py = {"full_explanation": "FLAT_PY"}
    assert _resolve_full_explanation(flat_py, None, "Python") == "FLAT_PY"
    assert _resolve_full_explanation({}, {"solution_code": "result = 1"}, "Python") is None

    # 2. Live Streamlit AppTest verification on pilot exercise (all 4 stages)
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    def _run_stage(key, category, stage):
        app_code = (
            f"import os, streamlit as st\n"
            f"os.chdir({project_root!r})\n"
            f"from core import ExerciseManager\n"
            f"from ui_components import render_exercise\n"
            f"em = ExerciseManager()\n"
            f"st.session_state['stage_{key}'] = {stage}\n"
            f"render_exercise(em.exercises[{key!r}], {key!r}, {category!r})\n"
        )
        return AppTest.from_string(app_code, default_timeout=15).run()

    pilot_key = "de_python_and_sql_engineering > entry_de > tdd_refactor_pure_functions"
    for stage_num in (1, 2, 3, 4):
        at = _run_stage(pilot_key, "DE Python and SQL Engineering", stage_num)
        assert list(at.exception) == []
        assert list(at.warning) == []

        labels = [exp.label for exp in at.expander]
        ref_idx = labels.index("View Reference Solution")
        assert labels[ref_idx + 1] == "View Full Explanation"

        full_exp = at.expander[ref_idx + 1]
        exp_markdown = "\n".join(m.value for m in full_exp.markdown)
        assert "#### Putting It Together" in exp_markdown

        # Companion MCQ popover should contain Track E explanation with A-D distractor bullets
        info_texts = "\n".join(i.value for i in at.info)
        assert "**Why B is correct:**" in info_texts
        assert "— Wrong:**" in info_texts

    # 3. Migrated flat exercise renders View Full Explanation right after View Reference Solution
    at_flat = _run_stage("sorting_algorithms > entry_algos > bubble_sort", "Sorting Algorithms", 0)
    assert list(at_flat.exception) == []
    assert list(at_flat.warning) == []
    flat_labels = [exp.label for exp in at_flat.expander]
    flat_ref_idx = flat_labels.index("View Reference Solution")
    assert flat_labels[flat_ref_idx + 1] == "View Full Explanation"
    flat_exp_md = "\n".join(m.value for m in at_flat.expander[flat_ref_idx + 1].markdown)
    assert "#### Putting It Together" in flat_exp_md

    # 4. Unmigrated flat exercise cleanly omits View Full Explanation without errors
    unmigrated_app = (
        f"import os, streamlit as st\n"
        f"os.chdir({project_root!r})\n"
        f"from core import ExerciseManager\n"
        f"from ui_components import render_exercise\n"
        f"em = ExerciseManager()\n"
        f"ex = dict(em.exercises['sorting_algorithms > entry_algos > bubble_sort'])\n"
        f"ex.pop('full_explanation', None)\n"
        f"render_exercise(ex, 'sorting_algorithms > entry_algos > bubble_sort', 'Sorting Algorithms')\n"
    )
    at_unmigrated = AppTest.from_string(unmigrated_app, default_timeout=15).run()
    assert list(at_unmigrated.exception) == []
    assert list(at_unmigrated.warning) == []
    assert "View Full Explanation" not in [exp.label for exp in at_unmigrated.expander]
