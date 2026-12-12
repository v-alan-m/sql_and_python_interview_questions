import html
import streamlit as st
import time
from ui_components import render_exercise
from core import ExerciseManager


DEFAULT_QUIZ_COLUMNS = 5


def _build_sub_topic_metadata(ex_manager: ExerciseManager):
    """Return display names and canonical ordering for sub-topics from ExerciseManager."""
    sub_topic_map = {}
    sub_topic_order = {}
    order_idx = 0
    for mapping in (ex_manager.sub_options, ex_manager.level_options, ex_manager.de_level_options):
        for label, folder in mapping.items():
            sub_topic_map[folder] = label
            if folder not in sub_topic_order:
                sub_topic_order[folder] = order_idx
                order_idx += 1
    return sub_topic_map, sub_topic_order


def estimate_section_height(sub_sections) -> float:
    """Estimate relative vertical height of a category section in checkbox-row units."""
    height = 1.6  # Top-level h3 heading
    for sub in sub_sections:
        if sub["sub_title"] is not None:
            height += 0.9  # Sub-topic h4 heading
        height += len(sub["exercises"])
    return height


def build_quiz_sections(ex_manager: ExerciseManager, filtered_exercises: dict) -> list:
    """Group filtered exercises into ordered, self-contained category sections."""
    categories = list(ex_manager.category_options.values())
    display_category_map = {v: k for k, v in ex_manager.category_options.items()}
    sub_topic_map, sub_topic_order = _build_sub_topic_metadata(ex_manager)

    topics = {cat: {} for cat in categories}
    for key in filtered_exercises:
        parts = key.split(" > ")
        top_level = parts[0]
        name = parts[-1]
        if top_level in topics:
            sub_topic = parts[1] if len(parts) > 2 else "General"
            topics[top_level].setdefault(sub_topic, []).append((key, name))
        else:
            topics.setdefault("General", {}).setdefault("General", []).append((key, name))

    sections = []
    for topic, sub_topics in topics.items():
        if not any(sub_topics.values()):
            continue

        ordered_sub_keys = sorted(
            sub_topics.keys(),
            key=lambda s: (sub_topic_order.get(s, len(sub_topic_order)), s),
        )
        sub_sections = []
        for sub_topic in ordered_sub_keys:
            exercises = sub_topics[sub_topic]
            if not exercises:
                continue
            show_sub_title = sub_topic != "General" or len(sub_topics) > 1
            sub_title = (
                sub_topic_map.get(sub_topic, sub_topic.replace("_", " ").title())
                if show_sub_title
                else None
            )
            sub_sections.append({
                "sub_topic": sub_topic,
                "sub_title": sub_title,
                "exercises": sorted(exercises, key=lambda x: x[1]),
            })

        sections.append({
            "topic": topic,
            "title": display_category_map.get(topic, topic.replace("_", " ").title()),
            "sub_sections": sub_sections,
            "estimated_height": estimate_section_height(sub_sections),
        })

    return sections


def pack_sections_into_columns(sections: list, max_columns: int = DEFAULT_QUIZ_COLUMNS, section_gap: float = 1.0) -> list:
    """
    Distribute sections across up to `max_columns` columns using shortest-column-first
    while iterating in `sections` order (preserving core.py category order).
    """
    if not sections:
        return []

    num_cols = min(max_columns, len(sections))
    columns = [[] for _ in range(num_cols)]
    col_heights = [0.0] * num_cols

    for section in sections:
        target_col = min(range(num_cols), key=lambda idx: col_heights[idx])
        if columns[target_col]:
            col_heights[target_col] += section_gap
        columns[target_col].append(section)
        col_heights[target_col] += section["estimated_height"]

    return columns

class QuizApp:
    def __init__(self, ex_manager: ExerciseManager):
        self.ex_manager = ex_manager

    def render(self):
        if 'quiz_state' not in st.session_state:
            st.session_state.quiz_state = 'selection'  # 'selection', 'execution', 'summary'
        
        if st.session_state.quiz_state == 'selection':
            self.render_selection_screen()
        elif st.session_state.quiz_state == 'execution':
            self.render_execution_screen()
        elif st.session_state.quiz_state == 'summary':
            self.render_summary_screen()

    def render_selection_screen(self):
        st.title("Quiz Setup")
        
        # Load presets for sidebar
        import json
        import os
        preset_file = "quiz_presets.json"
        presets = {}
        if os.path.exists(preset_file):
            try:
                with open(preset_file, "r") as f:
                    presets = json.load(f)
            except:
                presets = {}
        
        with st.sidebar:
            st.header("Quiz Presets")
            
            # Save As Preset UI
            preset_name = st.text_input("Save As Preset:", placeholder="Enter name...", key="preset_name_input")
            
            st.markdown("""
            <style>
            .st-key-save_preset_btn button {
                background-color: rgba(255, 215, 0, 0.1) !important;
                border: 1px solid rgba(255, 215, 0, 0.3) !important;
                color: rgba(255, 255, 255, 0.8) !important;
                margin-bottom: 25px !important;
            }
            .st-key-save_preset_btn button:hover:not(:disabled),
            .st-key-save_preset_btn div[data-testid="stButton"] button:hover:not(:disabled),
            div[data-testid="stButton"].st-key-save_preset_btn button:hover:not(:disabled) {
                background-color: rgba(255, 215, 0, 0.25) !important;
                border-color: rgba(255, 215, 0, 0.5) !important;
                color: #FFFFFF !important;
            }
            </style>
            """, unsafe_allow_html=True)
            
            st.markdown('<div class="save-btn">', unsafe_allow_html=True)
            if st.button("Save Preset", use_container_width=True, key="save_preset_btn"):
                selected_to_save = st.session_state.get('selected_quiz_exercises', [])
                if not preset_name:
                    st.error("Please enter a preset name.")
                elif not selected_to_save:
                    st.error("Please select at least one exercise to save.")
                else:
                    duration_to_save = st.session_state.get("quiz_duration_input", 10)
                    presets[preset_name] = {
                        "exercises": selected_to_save,
                        "duration": duration_to_save
                    }
                    try:
                        with open(preset_file, "w") as f:
                            json.dump(presets, f, indent=4)
                        st.success(f"Preset '{preset_name}' saved!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to save preset: {e}")
            st.markdown('</div>', unsafe_allow_html=True)
            preset_names = ["None"] + list(presets.keys())
            
            current_preset = st.session_state.get('last_preset', "None")
            if current_preset not in preset_names:
                current_preset = "None"
            preset_index = preset_names.index(current_preset)
            
            selected_preset = st.radio(
                "Select Preset:",
                preset_names,
                index=preset_index,
                key="preset_radio"
            )
            
            if selected_preset != "None" and st.session_state.get('last_preset') != selected_preset:
                st.session_state.last_preset = selected_preset
                exercises = presets[selected_preset].get("exercises", [])
                st.session_state.selected_quiz_exercises = exercises
                preset_duration = presets[selected_preset].get("duration", 10)
                if not isinstance(preset_duration, int) or preset_duration < 1:
                    preset_duration = 10
                st.session_state.quiz_duration = preset_duration
                st.session_state["quiz_duration_input"] = preset_duration
                
                # Explicitly sync checkbox states
                for key in self.ex_manager.exercises.keys():
                    st.session_state[f"chk_{key}"] = key in exercises
                    
                st.rerun()
            elif selected_preset == "None" and 'last_preset' in st.session_state:
                del st.session_state.last_preset
            if selected_preset != "None":
                st.markdown("""
                <style>
                .st-key-delete_preset_btn button {
                    background-color: rgba(255, 0, 0, 0.1) !important;
                    border: 1px solid rgba(255, 0, 0, 0.3) !important;
                    color: rgba(255, 255, 255, 0.8) !important;
                    margin-top: 10px !important;
                }
                .st-key-delete_preset_btn button:hover:not(:disabled),
                .st-key-delete_preset_btn div[data-testid="stButton"] button:hover:not(:disabled),
                div[data-testid="stButton"].st-key-delete_preset_btn button:hover:not(:disabled) {
                    background-color: rgba(255, 0, 0, 0.25) !important;
                    border-color: rgba(255, 0, 0, 0.5) !important;
                    color: #FFFFFF !important;
                }
                </style>
                """, unsafe_allow_html=True)
                
                st.markdown('<div class="delete-btn">', unsafe_allow_html=True)
                if st.button("Delete Preset", use_container_width=True, key="delete_preset_btn"):
                    if selected_preset in presets:
                        del presets[selected_preset]
                        try:
                            with open(preset_file, "w") as f:
                                json.dump(presets, f, indent=4)
                            st.session_state.last_preset = "None"
                            for key in self.ex_manager.exercises.keys():
                                st.session_state[f"chk_{key}"] = False
                            st.session_state.selected_quiz_exercises = []
                            st.success(f"Preset '{selected_preset}' deleted!")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to delete preset: {e}")
                st.markdown('</div>', unsafe_allow_html=True)
        # Inject custom CSS for checkboxes and start button
        st.markdown("""
        <style>
        /* Style checkboxes to look like premium rows */
        div[data-testid="stCheckbox"] {
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 8px !important;
            background-color: #0E1117 !important;
            padding: 8px 14px !important;
            transition: all 0.2s ease !important;
            margin-bottom: 8px !important;
            cursor: pointer !important;
            min-height: 45px !important;
            height: auto !important;
            display: flex !important;
            align-items: center !important;
        }
        div[data-testid="stCheckbox"]:hover {
            background-color: rgba(31, 244, 151, 0.15) !important;
            border-color: rgba(31, 244, 151, 0.4) !important;
        }
        div[data-testid="stCheckbox"] label {
            display: flex !important;
            flex-direction: row-reverse !important;
            justify-content: space-between !important;
            align-items: center !important;
            width: 100% !important;
            min-height: 27px !important;
            cursor: pointer !important;
        }
        div[data-testid="stCheckbox"] label > * {
            min-width: 0 !important;
        }
        div[data-testid="stCheckbox"] label p,
        div[data-testid="stCheckbox"] label span {
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
            line-height: 1.3 !important;
            margin: 0 !important;
        }
        /* Modular quiz section and sub-topic headings with uniform inter-section spacing */
        .quiz-section-title {
            color: rgba(255, 255, 255, 0.9) !important;
            font-size: 1.3rem !important;
            font-weight: 600 !important;
            line-height: 1.3 !important;
            padding: 0 !important;
            margin: 0 0 8px 0 !important;
        }
        .quiz-section-title--first {
            margin-top: 48px !important;
        }
        .quiz-section-title--stacked {
            margin-top: 28px !important;
        }
        .quiz-filter-divider {
            border: none !important;
            border-top: 1px solid rgba(255, 255, 255, 0.08) !important;
            margin: 24px 0 8px 0 !important;
        }
        .quiz-subtopic-title {
            color: rgba(255, 255, 255, 0.6) !important;
            font-size: 0.95rem !important;
            font-weight: 400 !important;
            line-height: 1.3 !important;
            padding: 0 !important;
            margin: 12px 0 4px 0 !important;
        }
        /* Hide default checkbox visual */
        div[data-testid="stCheckbox"] label > span:first-child,
        div[data-testid="stCheckbox"] label > div:first-child {
            display: none !important;
        }
        /* Create custom tick box on the right */
        div[data-testid="stCheckbox"] label::before {
            content: "";
            display: inline-block;
            width: 18px;
            height: 18px;
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 4px;
            background-color: transparent;
            transition: all 0.2s ease;
            flex-shrink: 0;
            margin-left: 12px !important;
        }
        /* Show tick when selected */
        div[data-testid="stCheckbox"]:has(input:checked) label::before,
        div[data-testid="stCheckbox"] label:has(input:checked)::before {
            background-color: rgba(255, 255, 255, 0.8) !important;
            border-color: rgba(255, 255, 255, 0.8) !important;
        }
        /* Top filter bar + full-height Start Quiz CTA alignment */
        .st-key-quiz_top_controls div[data-testid="stHorizontalBlock"] {
            align-items: stretch !important;
        }
        /* Keep Row 1 widget labels single-line so all inputs share an exact top baseline (1.75rem below top) */
        .st-key-quiz_top_controls label[data-testid="stWidgetLabel"] {
            min-height: 1.5rem !important;
            height: 1.5rem !important;
            margin-bottom: 0.25rem !important;
            overflow: hidden !important;
        }
        .st-key-quiz_top_controls label[data-testid="stWidgetLabel"] > div {
            min-width: 0 !important;
            max-width: 100% !important;
            overflow: hidden !important;
        }
        .st-key-quiz_top_controls label[data-testid="stWidgetLabel"] p {
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
            line-height: 1.5rem !important;
        }
        /* Stretch Row 2 action buttons to uniform height so Clear All reaches the bottom of the row */
        .st-key-quiz_top_controls div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"]:last-of-type > div[data-testid="stColumn"] {
            display: flex !important;
            flex-direction: column !important;
            align-self: stretch !important;
        }
        .st-key-quiz_top_controls div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"]:last-of-type > div[data-testid="stColumn"] > div[data-testid="stVerticalBlock"],
        .st-key-quiz_top_controls div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"]:last-of-type > div[data-testid="stColumn"] div[data-testid="stElementContainer"],
        .st-key-quiz_top_controls div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"]:last-of-type > div[data-testid="stColumn"] div[data-testid="stButton"] {
            display: flex !important;
            flex-direction: column !important;
            flex: 1 1 auto !important;
        }
        .st-key-quiz_top_controls div[data-testid="stHorizontalBlock"] div[data-testid="stHorizontalBlock"]:last-of-type > div[data-testid="stColumn"] div[data-testid="stButton"] button {
            flex: 1 1 auto !important;
            height: 100% !important;
        }
        /* Stretch the far-right Start Quiz column to match the full 2-row height of the left column */
        .st-key-quiz_top_controls > div[data-testid="stLayoutWrapper"] > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child {
            display: flex !important;
            flex-direction: column !important;
            align-self: stretch !important;
            height: auto !important;
        }
        .st-key-quiz_top_controls > div[data-testid="stLayoutWrapper"] > div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:last-child > div[data-testid="stVerticalBlock"] {
            display: flex !important;
            flex-direction: column !important;
            flex: 1 1 auto !important;
            height: auto !important;
        }
        .st-key-start_quiz_btn {
            display: flex !important;
            flex-direction: column !important;
            flex: 1 1 auto !important;
            height: auto !important;
            padding-top: 1.75rem !important; /* Exact match for 1.5rem label + 0.25rem margin-bottom */
            box-sizing: border-box !important;
        }
        .st-key-start_quiz_btn div[data-testid="stButton"] {
            display: flex !important;
            flex-direction: column !important;
            flex: 1 1 auto !important;
            height: auto !important;
        }
        /* Custom start button with yellow hover */
        .st-key-start_quiz_btn button {
            background-color: rgba(255, 255, 255, 0.05) !important;
            flex: 1 1 auto !important;
            height: 100% !important;
            font-weight: 600 !important;
        }
        .st-key-start_quiz_btn button:hover:not(:disabled),
        .st-key-start_quiz_btn div[data-testid="stButton"] button:hover:not(:disabled),
        div[data-testid="stButton"].st-key-start_quiz_btn button:hover:not(:disabled) {
            background-color: rgba(255, 215, 0, 0.15) !important; /* Yellow hover */
            border-color: rgba(255, 215, 0, 0.4) !important;
        }
        </style>
        """, unsafe_allow_html=True)
        
        if 'selected_quiz_exercises' not in st.session_state:
            st.session_state.selected_quiz_exercises = []
        else:
            synced_selected = set(st.session_state.selected_quiz_exercises)
            for key in self.ex_manager.exercises.keys():
                chk_key = f"chk_{key}"
                if chk_key in st.session_state:
                    if st.session_state[chk_key]:
                        synced_selected.add(key)
                    else:
                        synced_selected.discard(key)
            st.session_state.selected_quiz_exercises = sorted(synced_selected)

        # Two-row Search, Filters & Actions bar + full-height Start Quiz CTA on the right
        default_duration = st.session_state.get('quiz_duration', 10)
        if not isinstance(default_duration, int) or default_duration < 1:
            default_duration = 10
        if (
            "quiz_duration_input" not in st.session_state
            or not isinstance(st.session_state["quiz_duration_input"], int)
            or st.session_state["quiz_duration_input"] < 1
        ):
            st.session_state["quiz_duration_input"] = default_duration

        filter_col_widths = [1.9, 1.7, 1.1, 1.1, 1.45]
        with st.container(key="quiz_top_controls"):
            outer_left, outer_right = st.columns([sum(filter_col_widths), 1.15])
            with outer_left:
                c_search, c_tags, c_level, c_format, c_duration = st.columns(filter_col_widths)
                with c_search:
                    search_query = st.text_input(
                        "Search Topics / Keywords (comma-separated for OR):",
                        placeholder="e.g. left join, parquet, tdd, safe reruns",
                        key="quiz_search_query"
                    )
                with c_tags:
                    selected_tags = st.multiselect(
                        "Filter by Tags (matches any):",
                        options=self.ex_manager.get_all_tags(),
                        key="quiz_filter_tags"
                    )
                with c_level:
                    selected_levels = st.multiselect(
                        "Filter by Level:",
                        options=["Entry", "Mid", "Senior"],
                        key="quiz_filter_levels"
                    )
                with c_format:
                    selected_modes = st.multiselect(
                        "Filter by Format:",
                        options=["SQL", "Python", "MCQ"],
                        key="quiz_filter_modes"
                    )
                with c_duration:
                    quiz_duration = st.number_input(
                        "Quiz Duration (minutes)",
                        min_value=1,
                        step=1,
                        key="quiz_duration_input"
                    )

                filtered_exercises = self.ex_manager.search_exercises(
                    query=search_query,
                    tags=selected_tags,
                    levels=[lvl.lower() for lvl in selected_levels],
                    modes=selected_modes,
                )

                # Bulk selection controls + status indicator (aligned to the exact column widths above)
                act_col1, _act_spacer, act_col2, act_col3, act_col4 = st.columns(filter_col_widths)
                with act_col1:
                    st.caption(
                        f"Showing **{len(filtered_exercises)}** of **{len(self.ex_manager.exercises)}** exercises "
                        f"· **{len(st.session_state.selected_quiz_exercises)}** selected"
                    )
                with act_col2:
                    if st.button("Select All Filtered", use_container_width=True, key="select_filtered_btn", disabled=not filtered_exercises):
                        updated = set(st.session_state.selected_quiz_exercises)
                        for key in filtered_exercises.keys():
                            updated.add(key)
                            st.session_state[f"chk_{key}"] = True
                        st.session_state.selected_quiz_exercises = sorted(updated)
                        st.rerun()
                with act_col3:
                    if st.button("Deselect Filtered", use_container_width=True, key="deselect_filtered_btn", disabled=not filtered_exercises):
                        updated = set(st.session_state.selected_quiz_exercises)
                        for key in filtered_exercises.keys():
                            updated.discard(key)
                            st.session_state[f"chk_{key}"] = False
                        st.session_state.selected_quiz_exercises = sorted(updated)
                        st.rerun()
                with act_col4:
                    if st.button("Clear All", use_container_width=True, key="clear_all_selected_btn", disabled=not st.session_state.selected_quiz_exercises):
                        for key in self.ex_manager.exercises.keys():
                            st.session_state[f"chk_{key}"] = False
                        st.session_state.selected_quiz_exercises = []
                        st.rerun()

            with outer_right:
                if st.button(
                    "Start Quiz",
                    use_container_width=True,
                    key="start_quiz_btn",
                    disabled=not st.session_state.selected_quiz_exercises,
                ):
                    st.session_state.quiz_duration = quiz_duration
                    st.session_state.quiz_state = 'execution'
                    st.session_state.quiz_start_time = time.time()
                    st.session_state.quiz_current_index = 0
                    st.rerun()

        st.markdown('<hr class="quiz-filter-divider" />', unsafe_allow_html=True)

        # Group filtered exercises into modular sections and pack into up to 5 balanced columns
        sections = build_quiz_sections(self.ex_manager, filtered_exercises)
        selected_set = set(st.session_state.selected_quiz_exercises)

        if not sections:
            st.info("No exercises match the current filters. Try clearing a filter or broadening your search.")
        else:
            packed_columns = pack_sections_into_columns(sections, max_columns=DEFAULT_QUIZ_COLUMNS)
            cols = st.columns(len(packed_columns))
            for col, col_sections in zip(cols, packed_columns):
                with col:
                    for section_idx, section in enumerate(col_sections):
                        self._render_topic_section(
                            section,
                            selected_set,
                            is_first_in_column=(section_idx == 0),
                        )

        st.session_state.selected_quiz_exercises = sorted(selected_set)

    def _render_topic_section(self, section: dict, selected_set: set, is_first_in_column: bool):
        """Render a single category section (heading, sub-topics, and exercise checkboxes)."""
        spacing_cls = "quiz-section-title--first" if is_first_in_column else "quiz-section-title--stacked"
        title_html = html.escape(section["title"])
        st.markdown(
            f"<h3 class='quiz-section-title {spacing_cls}'>{title_html}</h3>",
            unsafe_allow_html=True,
        )

        for sub in section["sub_sections"]:
            if sub["sub_title"] is not None:
                sub_title_html = html.escape(sub["sub_title"])
                st.markdown(
                    f"<h4 class='quiz-subtopic-title'>{sub_title_html}</h4>",
                    unsafe_allow_html=True,
                )

            for key, name in sub["exercises"]:
                chk_key = f"chk_{key}"
                if chk_key not in st.session_state:
                    st.session_state[chk_key] = key in selected_set
                if st.checkbox(name, key=chk_key):
                    selected_set.add(key)
                else:
                    selected_set.discard(key)

    def render_execution_screen(self):
        exercises = st.session_state.selected_quiz_exercises
        current_idx = st.session_state.quiz_current_index
        total_q = len(exercises)
        
        # We use a fragment to update the timer smoothly without rerunning the whole page
        self.render_progress_bars(current_idx, total_q)

        current_key = exercises[current_idx]
        ex = self.ex_manager.exercises[current_key]
        
        # Render the exercise
        category = current_key.split(" > ")[0] if " > " in current_key else "General"
        render_exercise(ex, current_key, category)
        
        st.divider()
        col1, col2 = st.columns([1, 1])
        with col1:
             if st.button("End Quiz Early", use_container_width=True):
                 st.session_state.quiz_state = 'summary'
                 st.rerun()
        with col2:
            if current_idx < total_q - 1:
                if st.button("Next Question", use_container_width=True, type="primary"):
                    st.session_state.quiz_current_index += 1
                    st.rerun()
            else:
                if st.button("Finish Quiz", use_container_width=True, type="primary"):
                    st.session_state.quiz_state = 'summary'
                    st.rerun()

    @st.fragment(run_every="1s")
    def render_progress_bars(self, current_idx, total_q):
        elapsed = time.time() - st.session_state.quiz_start_time
        total_time_sec = st.session_state.quiz_duration * 60
        time_progress = min(elapsed / total_time_sec, 1.0)
        
        q_progress = current_idx / total_q

        st.markdown(f"""
        <div style="margin-bottom: 10px;">
            <div style="font-size: 14px; color: rgba(255,255,255,0.8); margin-bottom: 4px;">Question Progress ({current_idx}/{total_q})</div>
            <div style="width: 100%; height: 12px; background-color: rgba(255,255,255,0.1); border-radius: 6px; overflow: hidden;">
                <div style="width: {q_progress * 100}%; height: 100%; background-color: #1FF497; transition: width 0.3s;"></div>
            </div>
        </div>
        <div style="margin-bottom: 25px;">
            <div style="font-size: 14px; color: rgba(255,255,255,0.8); margin-bottom: 4px;">Time Used ({int(elapsed//60)}m {int(elapsed%60):02d}s / {st.session_state.quiz_duration}m)</div>
            <div style="width: 100%; height: 12px; background-color: rgba(255,255,255,0.1); border-radius: 6px; overflow: hidden;">
                <div style="width: {time_progress * 100}%; height: 100%; background-color: #FFD700; transition: width 1s linear;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if time_progress >= 1.0:
            st.error("Time is up!")

    def render_summary_screen(self):
        st.title("Quiz Completed!")
        st.success("Great job on finishing the quiz.")
        
        elapsed = time.time() - st.session_state.quiz_start_time
        st.write(f"**Total Time:** {int(elapsed//60)}m {int(elapsed%60)}s")
        st.write(f"**Questions Viewed:** {st.session_state.quiz_current_index + 1} / {len(st.session_state.selected_quiz_exercises)}")
        
        if st.button("Return to Setup", use_container_width=True):
            st.session_state.quiz_state = 'selection'
            st.rerun()
        if st.button("Return to Normal Mode", use_container_width=True):
            st.session_state.app_mode = 'normal'
            st.rerun()
