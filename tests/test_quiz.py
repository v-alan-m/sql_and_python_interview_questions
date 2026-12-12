import json
import os
import re
import sys
import pytest

# Add parent dir to sys.path to import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core import ExerciseManager
from quiz import QuizApp, build_quiz_sections, pack_sections_into_columns

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def _make_manager():
    return ExerciseManager(base_folder=os.path.join(PROJECT_ROOT, 'exercises'))


def test_exercise_manager_initialization():
    manager = _make_manager()
    assert isinstance(manager.category_options, dict)
    assert len(manager.category_options) > 0
    assert "Python (Core)" in manager.category_options


def test_quiz_app_initialization():
    manager = _make_manager()
    app = QuizApp(manager)
    assert app.ex_manager == manager


def test_manager_get_filtered_exercises():
    manager = _make_manager()
    # Assuming there's at least one python_core exercise, test the filtering logic
    filtered = manager.get_filtered_exercises("python_core")
    assert isinstance(filtered, dict)
    for key in filtered.keys():
        assert key.startswith("python_core")


def test_de_categories_and_levels():
    manager = _make_manager()
    for display_name, folder in [
        ("DE Architecture & Formats (MCQ)", "de_architecture"),
        ("DE Python Engineering", "de_python_engineering"),
    ]:
        assert display_name in manager.category_options
        assert manager.category_options[display_name] == folder
        for level_label, level_folder in manager.de_level_options.items():
            filtered = manager.get_filtered_exercises(f"{folder} > {level_folder} > ")
            assert len(filtered) >= 1, f"Expected >=1 exercise for {display_name} > {level_label}"


def test_all_exercises_have_valid_tags_and_levels():
    manager = _make_manager()
    valid_levels = {"entry", "mid", "senior"}
    tag_pattern = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    for key, ex in manager.exercises.items():
        tags = ex.get("tags")
        levels = ex.get("levels")
        assert isinstance(tags, list) and len(tags) > 0, f"{key} missing non-empty 'tags'"
        assert isinstance(levels, list) and len(levels) > 0, f"{key} missing non-empty 'levels'"
        assert set(levels).issubset(valid_levels), f"{key} has invalid levels: {levels}"
        for tag in tags:
            assert tag_pattern.match(tag), f"{key} has non-normalized tag: {tag!r}"


def test_search_exercises_filters_and_fallback():
    manager = _make_manager()

    # Comma-separated OR keyword query
    multi_topic = manager.search_exercises(query="left join, parquet, tdd")
    assert "sql_and_pandas > left_join_filters" in multi_topic
    assert "de_architecture > entry_de > format_tradeoffs_basics" in multi_topic
    assert "de_python_engineering > entry_de > tdd_refactor_pure_functions" in multi_topic

    # Full-text fallback inside stage scenario text (not just explicit tags)
    bloom_matches = manager.search_exercises(query="bloom filter")
    assert "de_architecture > senior_de > format_tradeoffs_lakehouse_architecture" in bloom_matches

    # Tag OR vs AND
    any_tag = manager.search_exercises(tags=["tdd", "safe-reruns"], match_all_tags=False)
    assert "de_python_engineering > entry_de > tdd_refactor_pure_functions" in any_tag
    assert "real_world_scenarios > safe_reruns_and_backfills" in any_tag

    all_tags = manager.search_exercises(tags=["left-join", "anti-join"], match_all_tags=True)
    assert list(all_tags.keys()) == ["sql_and_pandas > left_join_filters"]

    # Level + Mode filters
    senior_mcqs = manager.search_exercises(levels=["senior"], modes=["MCQ"])
    assert "de_architecture > senior_de > format_tradeoffs_lakehouse_architecture" in senior_mcqs
    assert all(manager.get_exercise_modes(k) == ["MCQ"] for k in senior_mcqs)

    sql_only = manager.search_exercises(modes=["SQL"])
    assert "sql_and_pandas > left_join_filters" in sql_only
    assert "de_architecture > entry_de > format_tradeoffs_basics" not in sql_only


def test_exercise_catalog_in_sync():
    manager = _make_manager()
    catalog_path = os.path.join(PROJECT_ROOT, "exercise_catalog.json")
    assert os.path.exists(catalog_path), "exercise_catalog.json is missing"
    with open(catalog_path, "r", encoding="utf-8") as f:
        disk_catalog = json.load(f)
    assert disk_catalog == manager.build_catalog()


def test_quiz_presets_reference_valid_exercises():
    manager = _make_manager()
    presets_path = os.path.join(PROJECT_ROOT, "quiz_presets.json")
    with open(presets_path, "r", encoding="utf-8") as f:
        presets = json.load(f)

    expected_presets = {
        "DE Interview - Entry Level",
        "DE Interview - Mid Level",
        "DE Interview - Senior Level",
        "DE Interview - All 4 Topics",
    }
    assert expected_presets.issubset(set(presets.keys()))

    for preset_name, cfg in presets.items():
        assert cfg.get("duration", 0) > 0, f"Preset '{preset_name}' has invalid duration"
        assert len(cfg.get("exercises", [])) > 0, f"Preset '{preset_name}' has no exercises"
        for key in cfg["exercises"]:
            assert key in manager.exercises, f"Preset '{preset_name}' references missing exercise: {key}"


def test_build_quiz_sections_preserves_category_order_and_keeps_python_core_single():
    manager = _make_manager()
    sections = build_quiz_sections(manager, manager.exercises)

    expected_titles = list(manager.category_options.keys())
    assert [s["title"] for s in sections] == expected_titles

    python_core = sections[0]
    assert python_core["topic"] == "python_core"
    assert [sub["sub_title"] for sub in python_core["sub_sections"]] == ["System", "Coding"]

    sorting = next(s for s in sections if s["topic"] == "sorting_algorithms")
    assert [sub["sub_title"] for sub in sorting["sub_sections"]] == [
        "Entry Level",
        "Mid Level",
        "Senior Level",
        "Data Engineering (DE) Level",
    ]


def test_pack_sections_into_columns_five_cols_and_filtered_count():
    manager = _make_manager()
    sections = build_quiz_sections(manager, manager.exercises)
    packed = pack_sections_into_columns(sections, max_columns=5)

    assert len(packed) == 5
    # First section in each of the 5 columns matches the first 5 categories in core.py order
    assert [col[0]["topic"] for col in packed] == [
        "python_core",
        "python",
        "sql_and_pandas",
        "sorting_algorithms",
        "real_world_scenarios",
    ]
    # Remaining shorter sections pack into the shortest columns
    assert [s["topic"] for s in packed[4]] == ["real_world_scenarios", "de_architecture"]
    assert [s["topic"] for s in packed[2]] == ["sql_and_pandas", "de_python_engineering"]

    # Filtered subset < 5 sections expands cleanly to min(5, len(sections)) columns
    filtered = manager.search_exercises(modes=["SQL"])
    filtered_sections = build_quiz_sections(manager, filtered)
    filtered_packed = pack_sections_into_columns(filtered_sections, max_columns=5)
    assert len(filtered_packed) == min(5, len(filtered_sections))
    assert len(filtered_packed) < 5

    # Empty filter result returns no columns
    assert pack_sections_into_columns([], max_columns=5) == []


def test_preset_selection_syncs_checkboxes_and_duration_without_warnings():
    from streamlit.testing.v1 import AppTest

    app_code = (
        f"import os\n"
        f"os.chdir({PROJECT_ROOT!r})\n"
        f"from core import ExerciseManager\n"
        f"from quiz import QuizApp\n"
        f"from styles import inject_custom_css\n"
        f"inject_custom_css()\n"
        f"QuizApp(ExerciseManager()).render()\n"
    )
    at = AppTest.from_string(app_code, default_timeout=15).run()
    assert list(at.warning) == []

    at.sidebar.radio(key="preset_radio").set_value("DE Interview - Mid/Senior 45-Min Sprint").run()
    assert list(at.warning) == []
    assert at.number_input(key="quiz_duration_input").value == 45
    assert at.checkbox(key="chk_sql_and_pandas > left_join_filters").value is True
    assert at.checkbox(key="chk_python > anagram_checker").value is False

    at.sidebar.radio(key="preset_radio").set_value("DE Interview - Entry Level").run()
    assert list(at.warning) == []
    assert at.number_input(key="quiz_duration_input").value == 40
    assert at.checkbox(key="chk_sql_and_pandas > deduplication_latest_record").value is True

    # Bulk Clear All should also produce no Session State warnings
    at.button(key="clear_all_selected_btn").click().run()
    assert list(at.warning) == []
    assert at.checkbox(key="chk_sql_and_pandas > left_join_filters").value is False
    assert at.button(key="start_quiz_btn").disabled is True


def test_start_quiz_button_disabled_state_and_launch():
    from streamlit.testing.v1 import AppTest

    app_code = (
        f"import os\n"
        f"os.chdir({PROJECT_ROOT!r})\n"
        f"from core import ExerciseManager\n"
        f"from quiz import QuizApp\n"
        f"from styles import inject_custom_css\n"
        f"inject_custom_css()\n"
        f"QuizApp(ExerciseManager()).render()\n"
    )
    at = AppTest.from_string(app_code, default_timeout=15).run()
    assert at.button(key="start_quiz_btn").disabled is True
    assert at.button(key="clear_all_selected_btn").disabled is True

    # Selecting a single checkbox immediately enables Start Quiz and Clear All
    at.checkbox(key="chk_sql_and_pandas > left_join_filters").set_value(True).run()
    assert at.button(key="start_quiz_btn").disabled is False
    assert at.button(key="clear_all_selected_btn").disabled is False

    # Clicking Start Quiz transitions to execution mode
    at.button(key="start_quiz_btn").click().run()
    assert at.session_state["quiz_state"] == "execution"
    assert at.session_state["selected_quiz_exercises"] == ["sql_and_pandas > left_join_filters"]


def test_sidebar_radio_css_supports_multiline_labels_with_padding():
    styles_path = os.path.join(PROJECT_ROOT, "styles.py")
    with open(styles_path, "r", encoding="utf-8") as f:
        css = f.read()

    assert "min-height: 45px !important;" in css
    assert "height: auto !important;" in css
    assert "padding: 10px 14px !important;" in css
    assert "align-items: center !important;" in css
    assert "overflow-wrap: break-word !important;" in css


def test_centralized_button_variants_and_tactile_spring_css():
    from styles import BUTTON_KEY_VARIANTS, BUTTON_VARIANTS, get_custom_css

    css = get_custom_css()

    # Global tactile spring press + reduced-motion accessibility guard
    assert 'div[data-testid="stButton"] button:active:not(:disabled)' in css
    assert "transform: scale(var(--btn-active-scale)) !important;" in css
    assert "cubic-bezier(0.34, 1.56, 0.64, 1)" in css
    assert "@media (prefers-reduced-motion: reduce)" in css

    # Start Quiz and Save Preset share the centralized amber variant
    assert BUTTON_KEY_VARIANTS["start_quiz_btn"] == "amber"
    assert BUTTON_KEY_VARIANTS["save_preset_btn"] == "amber"
    assert ".st-key-start_quiz_btn button:not(:disabled)" in css
    assert ".st-key-start_quiz_btn button:hover:not(:disabled)" in css
    assert ".st-key-save_preset_btn button:not(:disabled)" in css
    assert ".st-key-delete_preset_btn button:not(:disabled)" in css
    assert BUTTON_VARIANTS["amber"].bg in css
    assert BUTTON_VARIANTS["amber"].hover_bg in css
    assert '[class*="st-key-btn_amber_"] button:not(:disabled)' in css

