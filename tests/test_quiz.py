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
        ("DE Python and SQL Engineering", "de_python_and_sql_engineering"),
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
    assert "de_python_and_sql_engineering > entry_de > tdd_refactor_pure_functions" in multi_topic

    # Full-text fallback inside stage scenario text (not just explicit tags)
    bloom_matches = manager.search_exercises(query="bloom filter")
    assert "de_architecture > senior_de > format_tradeoffs_lakehouse_architecture" in bloom_matches

    # Tag OR vs AND
    any_tag = manager.search_exercises(tags=["tdd", "safe-reruns"], match_all_tags=False)
    assert "de_python_and_sql_engineering > entry_de > tdd_refactor_pure_functions" in any_tag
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

    assert isinstance(presets, dict) and len(presets) > 0, "quiz_presets.json must contain at least one preset"

    for preset_name, cfg in presets.items():
        assert isinstance(preset_name, str) and preset_name.strip() == preset_name and len(preset_name) > 0, (
            f"Invalid preset name: {preset_name!r}"
        )
        assert preset_name != "None", "Preset name 'None' conflicts with the unselected sentinel"

        duration = cfg.get("duration")
        assert isinstance(duration, int) and not isinstance(duration, bool) and duration >= 1, (
            f"Preset '{preset_name}' has invalid duration: {duration!r}"
        )

        exercises = cfg.get("exercises", [])
        assert isinstance(exercises, list) and len(exercises) > 0, f"Preset '{preset_name}' has no exercises"
        assert len(exercises) == len(set(exercises)), f"Preset '{preset_name}' contains duplicate exercises"

        for key in exercises:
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
    assert [s["topic"] for s in packed[2]] == ["sql_and_pandas", "de_python_and_sql_engineering"]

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

    manager = _make_manager()
    presets_path = os.path.join(PROJECT_ROOT, "quiz_presets.json")
    with open(presets_path, "r", encoding="utf-8") as f:
        presets = json.load(f)
    assert len(presets) > 0

    # Pick up to 2 presets directly from quiz_presets.json (preferring distinct durations & exercise sets)
    preset_items = list(presets.items())
    first_name, first_cfg = preset_items[0]
    selected_samples = [(first_name, first_cfg)]
    if len(preset_items) >= 2:
        distinct = next(
            (
                (name, cfg)
                for name, cfg in preset_items[1:]
                if cfg["duration"] != first_cfg["duration"]
                and set(cfg["exercises"]) != set(first_cfg["exercises"])
            ),
            preset_items[1],
        )
        selected_samples.append(distinct)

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
    assert list(at.sidebar.radio(key="preset_radio").options) == ["None"] + list(presets.keys())

    all_exercise_keys = set(manager.exercises.keys())
    for preset_name, cfg in selected_samples:
        at.sidebar.radio(key="preset_radio").set_value(preset_name).run()
        assert list(at.warning) == []
        assert at.number_input(key="quiz_duration_input").value == cfg["duration"]

        expected_keys = set(cfg["exercises"])
        for ex_key in expected_keys:
            assert at.checkbox(key=f"chk_{ex_key}").value is True

        unselected_keys = sorted(all_exercise_keys - expected_keys)
        if unselected_keys:
            assert at.checkbox(key=f"chk_{unselected_keys[0]}").value is False

    # Bulk Clear All should also produce no Session State warnings
    last_exercises = selected_samples[-1][1]["exercises"]
    at.button(key="clear_all_selected_btn").click().run()
    assert list(at.warning) == []
    for ex_key in last_exercises:
        assert at.checkbox(key=f"chk_{ex_key}").value is False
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

    assert "min-height: 2.5rem !important;" in css
    assert "height: auto !important;" in css
    assert "padding: 0.556rem 0.778rem !important;" in css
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

    # Two-tone orange variants follow the exact centralized ButtonVariant pattern
    assert "orange" in BUTTON_VARIANTS and "orange_subtle" in BUTTON_VARIANTS
    assert BUTTON_VARIANTS["orange"].bg in css
    assert BUTTON_VARIANTS["orange"].hover_bg in css
    assert BUTTON_VARIANTS["orange_subtle"].bg in css
    assert BUTTON_VARIANTS["orange_subtle"].hover_bg in css
    assert '[class*="st-key-btn_orange_"] button:not(:disabled)' in css
    assert '[class*="st-key-btn_orange_subtle_"] button:not(:disabled)' in css


def test_native_theme_config_scales_widgets_to_45px_without_css_override():
    from streamlit import config
    from styles import get_custom_css

    config.get_config_options(force_reparse=True)
    base_font_px = config.get_option("theme.baseFontSize")
    assert base_font_px == 18
    assert config.get_option("theme.headingFontSizes") == [
        "2.444rem", "2rem", "1.556rem", "1.333rem", "1.111rem", "0.889rem"
    ]
    assert config.get_option("theme.sidebar.headingFontSizes") == [
        "1.333rem", "1.111rem", "1rem", "0.889rem", "0.778rem", "0.667rem"
    ]
    assert config.get_option("theme.metricValueFontSize") == "2rem"

    # Native Streamlit 1.68+ proportions at baseFontSize=18: 2.5rem=45px box, 0.875rem=15.75px text, 0.5rem=9px pad
    assert 2.5 * base_font_px == 45.0
    inner_height_px = 2.5 * base_font_px - 2.0
    content_height_px = (0.875 * base_font_px) * 1.4 + 2 * (0.5 * base_font_px)
    assert content_height_px <= inner_height_px

    css = get_custom_css()
    assert "--st-widget-font-size" not in css


def test_selectable_tick_row_css_is_centralized_in_styles():
    from styles import get_custom_css

    css = get_custom_css()
    assert 'div[data-testid="stCheckbox"]' in css
    assert 'div[data-testid="stCheckbox"] label::before' in css
    assert 'div[data-testid="stCheckbox"] label > div:not([data-testid="stWidgetLabel"])' in css

    quiz_path = os.path.join(PROJECT_ROOT, "quiz.py")
    with open(quiz_path, "r", encoding="utf-8") as f:
        quiz_src = f.read()
    assert 'div[data-testid="stCheckbox"]' not in quiz_src


def test_ui_scale_bar_auto_and_manual_modes():
    from streamlit.testing.v1 import AppTest
    from styles import UI_SCALE_OPTIONS, get_custom_css

    # Verify Auto dppx CSS, two-tone coral-orange variant assignment, symmetric padding, and shared sidebar gap
    auto_css = get_custom_css("auto")
    assert "html { font-size: 18px !important; }" in auto_css
    assert "@media (max-resolution: 1.1dppx)" in auto_css
    assert "html { font-size: 16px !important; }" in auto_css
    orange_block = auto_css.split("/* Button Variant: orange */")[1].split("/* Button Variant: orange_subtle */")[0]
    orange_subtle_block = auto_css.split("/* Button Variant: orange_subtle */")[1].split("/* Button Variant: red */")[0]
    assert ".st-key-ui_scale_auto button:not(:disabled)" in orange_block
    assert ".st-key-ui_scale_s button:not(:disabled)" in orange_subtle_block
    assert ".st-key-ui_scale_m button:not(:disabled)" in orange_subtle_block
    assert ".st-key-ui_scale_l button:not(:disabled)" in orange_subtle_block
    assert "rgba(255, 120, 40, 0.1)" in orange_block
    assert "rgba(255, 120, 40, 0.02)" in orange_subtle_block
    assert "padding: 0.45rem 0.25rem !important;" in auto_css
    assert '.st-key-ui_scale_bar,\n[data-testid="stSidebar"] [data-testid="stMetric"] {\n    margin-bottom: 0.4rem !important;\n}' in auto_css
    assert "font-size: 0.8rem" not in auto_css

    s_css = get_custom_css("s")
    assert "html { font-size: 14px !important; }" in s_css
    assert "@media (max-resolution: 1.1dppx)" not in s_css
    s_orange_block = s_css.split("/* Button Variant: orange */")[1].split("/* Button Variant: orange_subtle */")[0]
    assert ".st-key-ui_scale_s button:not(:disabled)" in s_orange_block

    # Verify live sidebar Auto / S / M / L buttons switch session_state.ui_scale cleanly
    at = AppTest.from_file(os.path.join(PROJECT_ROOT, "sql_and_python_interview_questions.py"), default_timeout=15).run()
    assert at.session_state["ui_scale"] == "auto"
    for spec in UI_SCALE_OPTIONS:
        btn = at.sidebar.button(key=f"ui_scale_{spec.key}")
        assert btn.label == spec.label

    at.sidebar.button(key="ui_scale_s").click().run()
    assert at.session_state["ui_scale"] == "s"
    assert list(at.error) == []
    assert list(at.warning) == []

    at.sidebar.button(key="ui_scale_m").click().run()
    assert at.session_state["ui_scale"] == "m"

    at.sidebar.button(key="ui_scale_auto").click().run()
    assert at.session_state["ui_scale"] == "auto"


def test_expander_header_font_size_uses_proportional_rem_scale():
    from styles import get_custom_css

    css = get_custom_css()
    assert 'div[data-testid="stExpander"] details > summary,' in css
    assert 'div[data-testid="stExpander"] details > summary p {' in css
    assert "font-size: 1.2rem !important;" in css
    assert "font-weight: 500 !important;" in css


def test_sidebar_radios_use_stretch_width_to_match_dropdowns():
    from styles import get_custom_css

    css = get_custom_css()
    assert (
        '[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] {\n'
        "    width: 100% !important;"
    ) in css

    for filename, key in (
        ("sql_and_python_interview_questions.py", 'key="exercise_radio"'),
        ("quiz.py", 'key="preset_radio"'),
    ):
        with open(os.path.join(PROJECT_ROOT, filename), "r", encoding="utf-8") as f:
            src = f.read()
        key_idx = src.index(key)
        assert 'width="stretch"' in src[key_idx : key_idx + 80]





