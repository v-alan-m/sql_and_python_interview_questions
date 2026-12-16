import streamlit as st
import pandas as pd
import duckdb
import os
import importlib.util
import time

# --- APP CONFIG ---
st.set_page_config(page_title="DE Interview Lab Pro", layout="wide")

from styles import UI_SCALE_OPTIONS, inject_custom_css
from core import ExerciseManager
from ui_components import render_exercise
from quiz import QuizApp

# --- UI SCALE & GLOBAL CSS ---
if 'ui_scale' not in st.session_state:
    st.session_state.ui_scale = 'auto'

inject_custom_css(st.session_state.ui_scale)

# --- EXERCISE MANAGER ---
if 'ex_manager' not in st.session_state:
    st.session_state.ex_manager = ExerciseManager()
ex_manager = st.session_state.ex_manager
exercises = ex_manager.exercises

# --- STATE ---
if 'app_mode' not in st.session_state:
    st.session_state.app_mode = 'normal'

# --- SIDEBAR ---
with st.sidebar:
    with st.container(key="ui_scale_bar"):
        scale_cols = st.columns([1.35, 0.88, 0.88, 0.88], gap="small")
        for col, spec in zip(scale_cols, UI_SCALE_OPTIONS):
            with col:
                if st.button(
                    spec.label,
                    key=f"ui_scale_{spec.key}",
                    help=spec.help,
                    width="stretch",
                ):
                    if st.session_state.ui_scale != spec.key:
                        st.session_state.ui_scale = spec.key
                        st.rerun()

    if st.session_state.app_mode == 'normal':
        if st.button("Quiz Mode", width="stretch", key="quiz_mode_btn"):
            st.session_state.app_mode = 'quiz'
            st.rerun()
    elif st.session_state.app_mode == 'quiz':
        if st.button("Return Home", width="stretch", key="return_home_btn"):
            st.session_state.app_mode = 'normal'
            st.rerun()
# Timer
if 'start_time' not in st.session_state:
    st.session_state.start_time = time.time()

@st.fragment(run_every="1s")
def display_timer():
    elapsed = int(time.time() - st.session_state.start_time)
    remaining = max(0, 300 - elapsed)
    st.metric("Session Timer", f"{remaining // 60}:{remaining % 60:02d}")

with st.sidebar:
    display_timer()
    if st.button("Reset Timer", width="stretch"):
        st.session_state.start_time = time.time()
        st.rerun()

if st.session_state.app_mode == 'normal':
    st.sidebar.header("Training Menu")

    selected_category = st.sidebar.selectbox("Select Category:", list(ex_manager.category_options.keys()))
    folder_prefix = f"{ex_manager.category_options[selected_category]} > "

    if selected_category == "Sorting Algorithms":
        selected_level = st.sidebar.selectbox("Select Level:", list(ex_manager.level_options.keys()))
        folder_prefix = f"sorting_algorithms > {ex_manager.level_options[selected_level]} > "

    if selected_category == "Python (Core)":
        selected_sub = st.sidebar.selectbox("Select Topic:", list(ex_manager.sub_options.keys()))
        folder_prefix = f"python_core > {ex_manager.sub_options[selected_sub]} > "

    if selected_category in ("DE Architecture & Formats (MCQ)", "DE Python and SQL Engineering"):
        selected_de_level = st.sidebar.selectbox("Select Level:", list(ex_manager.de_level_options.keys()))
        cat_folder = ex_manager.category_options[selected_category]
        folder_prefix = f"{cat_folder} > {ex_manager.de_level_options[selected_de_level]} > "

    if not exercises:
        st.sidebar.warning("No exercises found in /exercises folder!")
        selected_key = None
    else:
        filtered_exercises = ex_manager.get_filtered_exercises(folder_prefix)
        if not filtered_exercises:
            st.sidebar.warning(f"No exercises found for {selected_category}!")
            selected_key = None
        else:
            exercise_list = sorted(list(filtered_exercises.keys()))
            if 'selected_exercise' not in st.session_state or st.session_state.selected_exercise not in exercise_list:
                st.session_state.selected_exercise = exercise_list[0] if exercise_list else None
                
            current_index = exercise_list.index(st.session_state.selected_exercise) if st.session_state.selected_exercise in exercise_list else 0

            selected_key = st.sidebar.radio(
                "Select Exercise:", 
                exercise_list,
                index=current_index,
                format_func=lambda x: x.split(" > ")[-1],
                key="exercise_radio",
                width="stretch",
            )
            st.session_state.selected_exercise = selected_key
            ex = filtered_exercises[selected_key]

    # --- MAIN UI ---
    if selected_key:
        render_exercise(ex, selected_key, selected_category)

elif st.session_state.app_mode == 'quiz':
    QuizApp(ex_manager).render()

