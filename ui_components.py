import streamlit as st
import pandas as pd
import duckdb

def render_exercise(ex, selected_key, selected_category):
    has_stages = "interview_stages" in ex
    stages = ex.get("interview_stages", [])
    total_stages = len(stages)

    # --- Mode & Stage session state ---
    mode_key = f"mode_{selected_key}"
    default_mode = ex.get('allowed_modes', ["SQL", "Python"])[0]
    current_mode = st.session_state.get(mode_key, default_mode)

    stage_key = f"stage_{selected_key}"
    if stage_key not in st.session_state:
        if has_stages:
            st.session_state[stage_key] = 1
        else:
            st.session_state[stage_key] = 0  # 0 = original exercise, 1..N = interview stages

    # If no stages exist, always show base exercise
    if not has_stages and st.session_state.get(stage_key, 0) > 0:
        st.session_state[stage_key] = 0
    elif has_stages and st.session_state.get(stage_key, 0) == 0:
        st.session_state[stage_key] = 1

    current_stage_idx = st.session_state[stage_key]

    # Determine active content based on stage
    if has_stages and current_stage_idx > 0:
        active_stage = stages[current_stage_idx - 1]
        active_title = f"Stage {active_stage['stage_number']} - {active_stage['title']}"
        active_scenario = active_stage["scenario"]
        active_data = active_stage["data"]
        active_hint = active_stage.get("hint", "No hint available.")
        if current_mode == "SQL" and "solution_sql" in active_stage:
            active_solution = active_stage.get("solution_sql", "No SQL solution available.")
        else:
            active_solution = active_stage.get("solution_code", "No solution available.")
        active_expected_output = active_stage.get("expected_output", None)
        active_evaluation = active_stage.get("evaluation_criteria", [])
        active_followups = active_stage.get("follow_up_probes", [])
        active_extra_tables = active_stage.get("extra_tables", ex.get("extra_tables", {}))
        active_table_name = active_stage.get("table_name", ex.get("table_name", "df"))
    else:
        active_title = None
        active_scenario = ex["description"]
        active_data = ex["data"]
        active_hint = ex.get('hint_sql' if 'SQL' in ex.get('allowed_modes', ["SQL", "Python"]) else 'hint_python', "No hint available.")
        active_solution = ex.get("solution_python", "No solution available.")
        active_expected_output = None
        active_evaluation = []
        active_followups = []
        active_extra_tables = ex.get("extra_tables", {})
        active_table_name = ex.get("table_name", "df")

    # --- Title ---
    if active_title:
        st.title(f"Problem: {ex['title']}")
        if "subtitle" in ex:
            st.markdown(f"<div class='concepts-subtitle'>Concepts: {ex['subtitle']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='stage-indicator'>{active_title}</div>", unsafe_allow_html=True)
    else:
        st.title(f"Problem: {ex['title']}")
        if "subtitle" in ex:
            st.markdown(f"<div class='concepts-subtitle'>Concepts: {ex['subtitle']}</div>", unsafe_allow_html=True)

    st.markdown('<div class="exercise-layout">', unsafe_allow_html=True)
    col1, col2 = st.columns([0.80, 0.99], gap="large")

    with col1:
        # Objective / Scenario
        if active_title:
            st.markdown(f"<div class='header-spacing'>\n\n## Scenario\n<div class='scenario-text'>\n\n{active_scenario}\n\n</div>\n</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='header-spacing'>\n\n## Objective\n<div class='scenario-text'>\n\n{active_scenario}\n\n</div>\n</div>", unsafe_allow_html=True)

        # Data
        show_data = not ex.get("hide_data", False)
        if has_stages and current_stage_idx > 0:
            active_stage = stages[current_stage_idx - 1]
            if active_stage.get("hide_data", False):
                show_data = False

        with st.container():
            st.write("## Sample Data" if active_title else "### Input Data")
            df = active_data
            if show_data and active_data is not None:
                if active_extra_tables and isinstance(df, pd.DataFrame):
                    st.caption(f"Table: `{active_table_name}` (also available as `df`)")
                if isinstance(df, pd.DataFrame):
                    st.dataframe(df, use_container_width=True)
                elif isinstance(df, str):
                    st.code(df, language="python")
                else:
                    st.write(df)
                if active_extra_tables:
                    for extra_name, extra_df in active_extra_tables.items():
                        if isinstance(extra_df, pd.DataFrame):
                            st.caption(f"Table: `{extra_name}`")
                            st.dataframe(extra_df, use_container_width=True)
                        else:
                            st.caption(f"Input Variable: `{extra_name}`")
                            st.write(extra_df)
            else:
                st.code("No specific code required.", language="python")

        # --- Conceptual Questions (MCQ) Section ---
        pass

    with col2:
        is_python_mcq = (
            selected_category in ["Python (Core)", "python_core"]
            or ex.get("render_mode") == "mcq"
        ) and bool(ex.get("mcq_questions"))
        run_clicked = False

        if is_python_mcq:
            # Modern CSS for MCQ Premium cards
            st.markdown("""
            <style>
            /* Container styling (matching the expander aesthetic) */
            div[data-testid="stVerticalBlockBorderWrapper"] {
                border-radius: 12px !important;
            }

            /* Targeting radio buttons to look like cards */
            div[data-testid="stRadio"] [role="radiogroup"] {
                gap: 10px;
                padding-top: 10px;
            }

            div[data-testid="stRadio"] [role="radiogroup"] label {
                padding: 14px 20px !important;
                border: 1px solid rgba(255, 255, 255, 0.1) !important;
                border-radius: 10px !important;
                background-color: rgba(255, 255, 255, 0.02) !important;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
                cursor: pointer !important;
                width: 100%;
            }

            div[data-testid="stRadio"] [role="radiogroup"] label:hover {
                border-color: rgba(30, 144, 255, 0.5) !important;
                background-color: rgba(30, 144, 255, 0.08) !important;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
            }
            
            /* Highlighting selected option (Simplified approach for Streamlit) */
            div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"] {
                border-color: #1E90FF !important;
                background-color: rgba(30, 144, 255, 0.1) !important;
            }
            </style>
            """, unsafe_allow_html=True)
            
            mcq_questions = ex.get("mcq_questions", [])
            if has_stages and ex.get("render_mode") == "mcq":
                relevant_mcqs = [q for q in mcq_questions if q["stage_number"] == current_stage_idx]
                if not relevant_mcqs:
                    relevant_mcqs = [q for q in mcq_questions if q["stage_number"] <= current_stage_idx]
            else:
                relevant_mcqs = [q for q in mcq_questions if q["stage_number"] <= current_stage_idx] if has_stages else mcq_questions
            
            # Group MCQ and Navigation into a single container for bottom alignment
            with st.container():
                for i, mcq in enumerate(relevant_mcqs):
                    with st.container():
                        mcq_col1, mcq_col2 = st.columns([20, 1])
                        with mcq_col1:
                            if ex.get("render_mode") == "mcq":
                                prefix = f"Q{i+1}: " if len(relevant_mcqs) > 1 else ""
                                st.markdown(f"#### {prefix}{mcq['question']}")
                            elif len(relevant_mcqs) > 1:
                                st.markdown(f"#### Q{i+1}")
                        with mcq_col2:
                            with st.popover("?", help="Click for explanation"):
                                st.markdown("### Explanation")
                                st.info(mcq["explanation"])

                        # Radio buttons for options
                        options = [f"{opt['label']}) {opt['text']}" for opt in mcq["options"]]
                        answer_key = f"mcq_{selected_key}_{current_stage_idx}_{i}"
                        
                        selected = st.radio(
                            "Select your answer:",
                            options,
                            key=answer_key,
                            index=None,
                            label_visibility="collapsed"
                        )

                        # Check answer on selection
                        if selected:
                            selected_label = selected[0]  # Get "A", "B", "C", or "D"
                            correct_opt = next(o for o in mcq["options"] if o["is_correct"])
                            if selected_label == correct_opt["label"]:
                                st.success(f"**Correct!** {correct_opt['label']}) {correct_opt['text']}")
                            else:
                                st.error(f"**Incorrect.** The correct answer is {correct_opt['label']}) {correct_opt['text']}")

                # --- Stage Navigation Buttons (within the same group) ---
                if has_stages:
                    st.markdown("<div class='mcq-nav-gap'></div>", unsafe_allow_html=True)
                    with st.container():
                        btn_cols = st.columns([1, 1.2, 1, 1, 1])
                        with btn_cols[1]:
                            stage_label = f"Stage {current_stage_idx}/{total_stages}" if current_stage_idx > 0 else "Original"
                            st.markdown(f"<div style='text-align:center; padding-top:6px; font-weight:600; color:#6c757d;'>{stage_label}</div>", unsafe_allow_html=True)
                        with btn_cols[2]:
                            prev_disabled = current_stage_idx <= 1
                            if st.button("Prev", disabled=prev_disabled, use_container_width=True):
                                st.session_state[stage_key] = current_stage_idx - 1
                                st.rerun()
                        with btn_cols[3]:
                            next_disabled = current_stage_idx >= total_stages
                            if st.button("Next", disabled=next_disabled, use_container_width=True):
                                st.session_state[stage_key] = current_stage_idx + 1
                                st.rerun()
        else:
            st.markdown("<div class='header-spacing'>\n\n## Workspace\n\n</div>", unsafe_allow_html=True)
            mode = st.radio("Language:", ex.get('allowed_modes', ["SQL", "Python"]), horizontal=True, key=mode_key)
            user_code = st.text_area(f"Write your {mode} code here:", height=300, placeholder="Assign your final result to a variable named 'result'...")

            # --- Run Code + Stage Navigation Buttons ---
            if has_stages:
                with st.container():
                    btn_cols = st.columns([2, 0.5, 1.2, 1, 1, 0.5])
                    with btn_cols[0]:
                        run_clicked = st.button("Run Code", use_container_width=True)
                    with btn_cols[2]:
                        stage_label = f"Stage {current_stage_idx}/{total_stages}" if current_stage_idx > 0 else "Original"
                        st.markdown(f"<div style='text-align:center; padding-top:6px; font-weight:600; color:#6c757d;'>{stage_label}</div>", unsafe_allow_html=True)
                    with btn_cols[3]:
                        prev_disabled = current_stage_idx <= 1
                        if st.button("Prev", disabled=prev_disabled, use_container_width=True):
                            st.session_state[stage_key] = current_stage_idx - 1
                            st.rerun()
                    with btn_cols[4]:
                        next_disabled = current_stage_idx >= total_stages
                        if st.button("Next", disabled=next_disabled, use_container_width=True):
                            st.session_state[stage_key] = current_stage_idx + 1
                            st.rerun()
            else:
                with st.container():
                    run_clicked = st.button("Run Code")

        if run_clicked:
            registered_tables = []
            try:
                # 1. Run user code
                if mode == "SQL":
                    table_name = active_table_name
                    base_table_name = ex.get("table_name", "df")
                    if isinstance(df, pd.DataFrame):
                        duckdb.register(table_name, df)
                        registered_tables.append(table_name)
                        if base_table_name and base_table_name != table_name and base_table_name not in active_extra_tables:
                            duckdb.register(base_table_name, df)
                            registered_tables.append(base_table_name)
                    for extra_name, extra_df in active_extra_tables.items():
                        if isinstance(extra_df, pd.DataFrame):
                            duckdb.register(extra_name, extra_df)
                            registered_tables.append(extra_name)
                    result = duckdb.query(user_code).to_df()
                else:
                    ldict = {'pd': pd}
                    if isinstance(df, pd.DataFrame):
                        ldict['df'] = df.copy()
                        if active_table_name and active_table_name != 'df':
                            ldict[active_table_name] = df.copy()
                    elif isinstance(df, str):
                        ldict['data_snippet'] = df
                    for extra_name, extra_df in active_extra_tables.items():
                        ldict[extra_name] = extra_df.copy() if isinstance(extra_df, pd.DataFrame) else extra_df
                    exec(user_code, ldict, ldict)
                    result = ldict.get('result', "Error: Please assign output to 'result' variable.")

                # 2. Determine expected solution
                if active_title:
                    # Stage mode: use the stage expected output
                    expected_result = active_expected_output
                else:
                    # Original mode: run the exercise solution
                    sol_key = f"solution_{mode.lower()}"
                    expected_result = None
                    if sol_key in ex and ex[sol_key]:
                        if mode == "SQL":
                            if isinstance(df, pd.DataFrame) and active_table_name not in registered_tables:
                                duckdb.register(active_table_name, df)
                                registered_tables.append(active_table_name)
                            for extra_name, extra_df in active_extra_tables.items():
                                if isinstance(extra_df, pd.DataFrame) and extra_name not in registered_tables:
                                    duckdb.register(extra_name, extra_df)
                                    registered_tables.append(extra_name)
                            expected_result = duckdb.query(ex[sol_key]).to_df()
                        else:
                            sol_dict = {'pd': pd}
                            if isinstance(df, pd.DataFrame):
                                sol_dict['df'] = df.copy()
                                if active_table_name and active_table_name != 'df':
                                    sol_dict[active_table_name] = df.copy()
                            elif isinstance(df, str):
                                sol_dict['data_snippet'] = df
                            for extra_name, extra_df in active_extra_tables.items():
                                sol_dict[extra_name] = extra_df.copy() if isinstance(extra_df, pd.DataFrame) else extra_df
                            exec(ex[sol_key], sol_dict, sol_dict)
                            expected_result = sol_dict.get('result')

                # 3. Compare
                is_correct = False
                if isinstance(result, pd.DataFrame) and isinstance(expected_result, pd.DataFrame):
                    try:
                        # Normalize datetime columns so DuckDB date types
                        # match expected_output datetime64 types
                        result_cmp = result.reset_index(drop=True).copy()
                        expected_cmp = expected_result.reset_index(drop=True).copy()
                        for col in expected_cmp.columns:
                            if col in result_cmp.columns:
                                if str(expected_cmp[col].dtype).startswith('datetime64'):
                                    result_cmp[col] = pd.to_datetime(result_cmp[col])
                                elif str(result_cmp[col].dtype).startswith('datetime64'):
                                    expected_cmp[col] = pd.to_datetime(expected_cmp[col])
                        pd.testing.assert_frame_equal(result_cmp, expected_cmp, check_dtype=False)
                        is_correct = True
                    except Exception:
                        is_correct = False
                elif result == expected_result:
                    is_correct = True

                # 4. Display results
                if is_correct:
                    st.success("Correct! Your code produced the expected output.")
                    st.write("### Your Output")
                    if isinstance(result, pd.DataFrame):
                        st.dataframe(result, use_container_width=True)
                    else:
                        st.write(result)
                else:
                    st.error("Incorrect. Your output did not match the expected result.")
                    st.write("### Your Output")
                    if isinstance(result, pd.DataFrame):
                        st.dataframe(result, use_container_width=True)
                    else:
                        st.write(result)

                    st.write("### Reference Solution")
                    if active_title:
                        st.code(active_solution, language="python")
                    else:
                        st.code(ex.get(sol_key, "No reference solution available."), language='python' if mode == "Python" else "sql")

                    if expected_result is not None:
                        st.write("### Expected Output")
                        if isinstance(expected_result, pd.DataFrame):
                            st.dataframe(expected_result, use_container_width=True)
                        else:
                            st.write(expected_result)

            except Exception as e:
                st.error(f"Execution Error: {e}")
            finally:
                for t_name in registered_tables:
                    try:
                        duckdb.unregister(t_name)
                    except Exception:
                        pass

    # --- Reference Area (Below the fold) ---
    st.divider()
    
    ref_col1, ref_col2 = st.columns([1, 1])
    with ref_col1:
        # Hint
        with st.expander("View Hint"):
            st.info(active_hint)

        # Reference Solution / Deep Dive
        is_conceptual_mcq = ex.get("render_mode") == "mcq" and active_solution == "No solution available."
        expander_label = "Key Takeaways & Deep Dive" if is_conceptual_mcq else "View Reference Solution"
        with st.expander(expander_label):
            if not is_conceptual_mcq:
                if active_title:
                    lang = "sql" if current_mode == "SQL" else "python"
                    st.code(active_solution, language=lang)
                else:
                    mode_choice = st.selectbox("Solution for:", ex.get('allowed_modes', ["SQL", "Python"]))
                    sol_key = f"solution_{mode_choice.lower()}"
                    st.code(ex.get(sol_key, "Solution not yet added."), language='python' if mode_choice == "Python" else "sql")

            if 'deep_dive' in ex:
                st.markdown("#### The 'Why' behind this logic")
                st.success(ex['deep_dive'])

        # Evaluation Criteria (stage only)
        if active_evaluation:
            with st.expander("What the Interviewer Evaluates"):
                for criterion in active_evaluation:
                    st.markdown(f"- {criterion}")

        # Expected Output (stage only)
        if active_expected_output is not None:
            with st.expander("Expected Output"):
                if isinstance(active_expected_output, pd.DataFrame):
                    st.dataframe(active_expected_output, use_container_width=True)
                else:
                    st.write(active_expected_output)

        # Follow-Up Probes (stage only)
        if active_followups:
            with st.expander("Follow-Up Probes"):
                for j, probe in enumerate(active_followups, 1):
                    st.markdown(f"{j}. *{probe}*")

        # Big O Notation & Optimization (Cumulative)
        if current_stage_idx > 0 or "big_o_explanation" in ex:
            explanations = []
            if "big_o_explanation" in ex:
                explanations.append(("Base Approach", ex["big_o_explanation"]))
            
            if has_stages and current_stage_idx > 0:
                for i in range(current_stage_idx):
                    stage_dict = stages[i]
                    if "big_o_explanation" in stage_dict:
                        title = stage_dict.get('title', f"Stage {i+1}")
                        explanations.append((f"Stage {i+1} : {title}", stage_dict["big_o_explanation"]))
                        
            if explanations:
                with st.expander("Big O Notation & Optimization"):
                    for title, exp in explanations:
                        st.markdown(f"#### {title}")
                        st.markdown(exp)
                        st.markdown("---")

    # --- Companion Conceptual MCQs for Hybrid Coding Exercises ---
    if not is_python_mcq and ex.get("mcq_questions"):
        with ref_col2:
            mcq_questions = ex.get("mcq_questions", [])
            if has_stages:
                stage_mcqs = [q for q in mcq_questions if q.get("stage_number") == current_stage_idx]
                companion_mcqs = stage_mcqs if stage_mcqs else mcq_questions
            else:
                companion_mcqs = mcq_questions

            with st.expander(f"Conceptual Check (MCQ) — {len(companion_mcqs)} Question(s)", expanded=True):
                for i, mcq in enumerate(companion_mcqs):
                    q_col1, q_col2 = st.columns([20, 1])
                    with q_col1:
                        st.markdown(f"**Q{i+1}. {mcq['question']}**")
                    with q_col2:
                        with st.popover("?", help="Click for explanation"):
                            st.markdown("### Explanation")
                            st.info(mcq["explanation"])

                    options = [f"{opt['label']}) {opt['text']}" for opt in mcq["options"]]
                    answer_key = f"companion_mcq_{selected_key}_{current_stage_idx}_{i}"
                    selected = st.radio(
                        "Select your answer:",
                        options,
                        key=answer_key,
                        index=None,
                        label_visibility="collapsed"
                    )
                    if selected:
                        selected_label = selected[0]
                        correct_opt = next(o for o in mcq["options"] if o["is_correct"])
                        if selected_label == correct_opt["label"]:
                            st.success(f"**Correct!** {correct_opt['label']}) {correct_opt['text']}")
                        else:
                            st.error(f"**Incorrect.** The correct answer is {correct_opt['label']}) {correct_opt['text']}")
                    if i < len(companion_mcqs) - 1:
                        st.markdown("---")
    st.markdown('</div>', unsafe_allow_html=True)
