import pytest
import pandas as pd
import duckdb
from tests.conftest import get_exercise_modules, extract_test_cases


def _all_de_engineering_modules():
    return get_exercise_modules("de_python_engineering")


def _all_de_architecture_modules():
    return get_exercise_modules("de_architecture")


def _all_mcq_modules():
    modules = []
    for folder in ("de_architecture", "de_python_engineering", "sql_and_pandas", "real_world_scenarios"):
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
    """Validate that every MCQ across DE Core, SQL & Pandas, and Real-World Scenarios is well-formed."""
    modules = _all_mcq_modules()
    assert len(modules) > 0

    for exercise_key, module in modules:
        ex = module.get_exercise()
        mcqs = ex.get("mcq_questions", [])
        if ex.get("render_mode") == "mcq":
            assert len(mcqs) > 0, f"MCQ-primary exercise {exercise_key} has no mcq_questions"
        for idx, mcq in enumerate(mcqs):
            assert mcq.get("question"), f"{exercise_key} MCQ #{idx} missing question"
            assert mcq.get("explanation"), f"{exercise_key} MCQ #{idx} missing explanation"
            options = mcq.get("options", [])
            assert len(options) == 4, f"{exercise_key} MCQ #{idx} must have 4 options"
            correct = [o for o in options if o.get("is_correct")]
            assert len(correct) == 1, f"{exercise_key} MCQ #{idx} must have exactly 1 correct option"
            labels = [o.get("label") for o in options]
            assert labels == ["A", "B", "C", "D"], f"{exercise_key} MCQ #{idx} invalid labels: {labels}"


def test_split_de_categories_are_mode_pure():
    """Ensure DE Architecture is 100% MCQ-only and DE Python Engineering is 100% runnable coding."""
    arch_modules = _all_de_architecture_modules()
    eng_modules = _all_de_engineering_modules()
    assert len(arch_modules) == 3
    assert len(eng_modules) == 4

    for key, mod in arch_modules:
        ex = mod.get_exercise()
        assert ex.get("render_mode") == "mcq", f"{key} in de_architecture must have render_mode='mcq'"

    for key, mod in eng_modules:
        ex = mod.get_exercise()
        assert ex.get("render_mode") != "mcq", f"{key} in de_python_engineering must be a runnable coding exercise"
