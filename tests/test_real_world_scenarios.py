import pytest
import pandas as pd
import duckdb
from tests.conftest import get_exercise_modules, extract_test_cases

modules = get_exercise_modules("real_world_scenarios")

# Generate test parameters for Python solutions in this folder
python_test_cases = extract_test_cases(modules, mode="Python")

@pytest.mark.parametrize("exercise_key,test_name,test_data", python_test_cases)
def test_real_world_python_exercises(exercise_key, test_name, test_data):
    df = test_data["data"].copy() if isinstance(test_data["data"], pd.DataFrame) else test_data["data"]
    code = test_data["solution_code"]
    is_stage = test_data["is_stage"]
    table_name = test_data.get("table_name", "df")
    extra_tables = test_data.get("extra_tables", {})

    ldict = {'df': df, 'pd': pd}
    if isinstance(df, pd.DataFrame) and table_name and table_name != "df":
        ldict[table_name] = df.copy()
    for extra_name, extra_df in extra_tables.items():
        ldict[extra_name] = extra_df.copy() if isinstance(extra_df, pd.DataFrame) else extra_df

    try:
        exec(code, ldict, ldict)
    except Exception as e:
        pytest.fail(f"Execution failed with Exception: {e}")

    result = ldict.get('result', None)

    if result is None:
        pytest.fail("Python solution failed: 'result' variable not assigned.")

    if is_stage and "expected_output" in test_data:
        expected = test_data["expected_output"]
        if isinstance(result, pd.DataFrame):
            pd.testing.assert_frame_equal(
                result.reset_index(drop=True),
                expected.reset_index(drop=True),
                check_dtype=False
            )
        else:
            assert result == expected


# Generate test parameters for SQL solutions in this folder
sql_test_cases = extract_test_cases(modules, mode="SQL")

@pytest.mark.parametrize("exercise_key,test_name,test_data", sql_test_cases)
def test_real_world_sql_exercises(exercise_key, test_name, test_data):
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

        if is_stage and "expected_output" in test_data:
            expected = test_data["expected_output"]
            for col in expected.columns:
                if col in result.columns and str(expected[col].dtype).startswith('datetime64'):
                    result[col] = pd.to_datetime(result[col]).astype(expected[col].dtype)
            pd.testing.assert_frame_equal(
                result.reset_index(drop=True),
                expected.reset_index(drop=True),
                check_dtype=False
            )

    except Exception as e:
        pytest.fail(f"SQL Execution failed with Exception: {e}")
    finally:
        # Cleanup registered tables from duckdb
        for t_name in registered:
            try:
                duckdb.unregister(t_name)
            except Exception:
                pass
