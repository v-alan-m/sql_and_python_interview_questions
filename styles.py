from dataclasses import dataclass
import streamlit as st


@dataclass(frozen=True)
class ButtonVariant:
    bg: str
    border: str
    color: str
    hover_bg: str
    hover_border: str
    hover_color: str = "#FFFFFF"


BUTTON_VARIANTS: dict[str, ButtonVariant] = {
    "amber": ButtonVariant(
        bg="rgba(255, 215, 0, 0.1)",
        border="rgba(255, 215, 0, 0.3)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(255, 215, 0, 0.25)",
        hover_border="rgba(255, 215, 0, 0.5)",
    ),
    "amber_subtle": ButtonVariant(
        bg="rgba(255, 215, 0, 0.02)",
        border="rgba(255, 215, 0, 0.2)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(255, 234, 0, 0.25)",
        hover_border="rgba(255, 234, 0, 0.5)",
    ),
    "green": ButtonVariant(
        bg="rgba(31, 244, 151, 0.1)",
        border="rgba(31, 244, 151, 0.3)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(31, 244, 151, 0.25)",
        hover_border="rgba(31, 244, 151, 0.5)",
    ),
    "green_subtle": ButtonVariant(
        bg="rgba(31, 244, 151, 0.02)",
        border="rgba(31, 244, 151, 0.2)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(31, 244, 151, 0.25)",
        hover_border="rgba(31, 244, 151, 0.5)",
    ),
    "red": ButtonVariant(
        bg="rgba(255, 0, 0, 0.1)",
        border="rgba(255, 0, 0, 0.3)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(255, 0, 0, 0.25)",
        hover_border="rgba(255, 0, 0, 0.5)",
    ),
}

# Maps existing Streamlit widget keys to their button variant.
# New buttons can either be registered here or use a `btn_<variant>_*` key prefix.
BUTTON_KEY_VARIANTS: dict[str, str] = {
    "start_quiz_btn": "amber",
    "save_preset_btn": "amber",
    "quiz_mode_btn": "amber_subtle",
    "return_home_btn": "green_subtle",
    "delete_preset_btn": "red",
}


def build_button_variant_css() -> str:
    """Generate centralized CSS for all registered button color variants."""
    blocks: list[str] = []
    for variant_name, spec in BUTTON_VARIANTS.items():
        base_selectors = [f'[class*="st-key-btn_{variant_name}_"]']
        for key, assigned_variant in BUTTON_KEY_VARIANTS.items():
            if assigned_variant == variant_name:
                base_selectors.append(f".st-key-{key}")

        rest_selectors: list[str] = []
        hover_selectors: list[str] = []
        for sel in base_selectors:
            rest_selectors.extend([
                f"{sel} button:not(:disabled)",
                f'{sel} div[data-testid="stButton"] button:not(:disabled)',
                f'div[data-testid="stButton"]{sel} button:not(:disabled)',
            ])
            hover_selectors.extend([
                f"{sel} button:hover:not(:disabled)",
                f'{sel} div[data-testid="stButton"] button:hover:not(:disabled)',
                f'div[data-testid="stButton"]{sel} button:hover:not(:disabled)',
            ])

        blocks.append(
            f"/* Button Variant: {variant_name} */\n"
            f"{',\n'.join(rest_selectors)} {{\n"
            f"    background-color: {spec.bg} !important;\n"
            f"    border: 1px solid {spec.border} !important;\n"
            f"    color: {spec.color} !important;\n"
            f"}}\n"
            f"{',\n'.join(hover_selectors)} {{\n"
            f"    background-color: {spec.hover_bg} !important;\n"
            f"    border-color: {spec.hover_border} !important;\n"
            f"    color: {spec.hover_color} !important;\n"
            f"}}"
        )
    return "\n\n".join(blocks)


def get_custom_css() -> str:
    variant_css = build_button_variant_css()
    return """
<style>
/* Global soft white text for a premium look */
.stApp {
    opacity: 0.75;
}

/* Reduce top padding of the main container */
.block-container {
    padding-top: 2.6rem !important;
    padding-bottom: 4rem !important;
}

/* Default state (closed): Perfectly transparent border */
div[data-testid="stExpander"] details {
    border: 1px solid transparent !important;
    border-radius: 8px !important;
    transition: border 0.3s ease, background-color 0.3s ease;
}

/* Visible state (open): The border reveals itself when the user clicks/expands */
div[data-testid="stExpander"] details[open] {
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    background-color: rgba(255, 255, 255, 0.02);
}

/* Reduced padding for the divider line and matched it to the MCQ highlight blue */
hr {
    margin-top: 1.7rem !important;
    margin-bottom: 1.7rem !important;
    border: none !important;
    border-top: 1px solid rgba(255, 255, 255, 0.08) !important;
}

/* Strips the default Streamlit container border/shadow to clear the visual clutter */
div[data-testid="stExpander"] {
    border: none !important;
    box-shadow: none !important;
}
 
 /* Ensures Scenario/Objective descriptions are not bold but keep H4 size */
 .scenario-text, .scenario-text p {
    font-weight: 400 !important;
    font-size: 1.25rem !important;
    line-height: 1.6;
    color: rgba(255, 255, 255, 0.9);
}

/* Premium Code Highlighting (One Dark inspired) */
code, pre {
    font-family: 'Fira Code', 'JetBrains Mono', 'Roboto Mono', monospace !important;
}

.token.keyword, .token.selector, .token.changed { color: #c678dd !important; } /* Purple */
.token.function, .token.attr-name { color: #61afef !important; } /* Blue */
.token.string, .token.char, .token.attr-value { color: #98c379 !important; } /* Green */
.token.number, .token.constant, .token.boolean { color: #d19a66 !important; } /* Orange */
.token.operator, .token.punctuation, .token.property { color: #56b6c2 !important; } /* Cyan */
.token.comment { color: #5c6370 !important; font-style: italic !important; } /* Grey */
.token.class-name, .token.type, .token.builtin { color: #e5c07b !important; } /* Yellow */
.token.regex, .token.important, .token.variable { color: #e06c75 !important; } /* Red */

/* Premium Typography for Concepts & Stages */
.concepts-subtitle {
    color: rgba(255, 255, 255, 0.6) !important;
    font-size: 1.3rem !important;
    letter-spacing: 0.03rem !important;
    font-weight: 400 !important;
    text-align: center !important;
}

.stage-indicator {
    color: rgba(255, 255, 255, 0.6) !important;
    font-size: 1.3rem !important;
    font-weight: 400 !important;
    margin-top: 4px !important;
    margin-bottom: 12px !important;
    text-align: center !important;
}

h1 {
    text-align: center !important;
}

.header-spacing {
    margin-top: 2.2rem !important;
}

/* Bottom-alignment for MCQ navigation buttons and code blocks */
.exercise-layout [data-testid="stHorizontalBlock"] {
    align-items: stretch !important;
}

.exercise-layout [data-testid="stHorizontalBlock"] > div [data-testid="stVerticalBlock"] {
    display: flex !important;
    flex-direction: column !important;
    height: 100% !important;
}

/* Ensure the scenario text area grows to fill space, pushing content down */
.scenario-text {
    display: flex !important;
    flex-direction: column !important;
    flex-grow: 1 !important;
}

/* Push the internal code block (pre) to the bottom of the scenario area */
.scenario-text pre {
    margin-top: auto !important;
}

/* Push the last element of each column (MCQ group, Buttons, or Data) to the bottom */
.exercise-layout [data-testid="stHorizontalBlock"] > div [data-testid="stVerticalBlock"] > div:last-child {
    margin-top: auto !important;
}

/* Fixed gap between MCQ questions and navigation buttons within their group */
.mcq-nav-gap {
    margin-top: 2.2rem !important;
}

/* MCQ panel alignment & card styling (scoped to avoid affecting other radios) */
.st-key-mcq_panel {
    margin-top: 2.2rem !important;
}

/* Match first MCQ heading top padding to the left-column Scenario h2 (1rem) */
.st-key-mcq_item_0 h4 {
    padding-top: 1rem !important;
}

/* Align explanation popover button with the first line of the MCQ heading */
.st-key-mcq_item_0 div[data-testid="stPopover"] {
    padding-top: 0.75rem !important;
}

.st-key-mcq_panel div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 12px !important;
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] {
    gap: 10px;
    padding-top: 10px;
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label {
    padding: 14px 20px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 10px !important;
    background-color: rgba(255, 255, 255, 0.02) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    cursor: pointer !important;
    width: 100%;
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label:hover {
    border-color: rgba(30, 144, 255, 0.5) !important;
    background-color: rgba(30, 144, 255, 0.08) !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"] {
    border-color: #1E90FF !important;
    background-color: rgba(30, 144, 255, 0.1) !important;
}

/* Increase starting width of the sidebar */
[data-testid="stSidebar"][aria-expanded="true"],
[data-testid="stSidebar"][aria-expanded="true"] > div:first-child {
    width: 315px !important;
}

/* Premium Center Metric in Sidebar */
[data-testid="stSidebar"] [data-testid="stMetric"] {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    background-color: rgba(255, 255, 255, 0.03);
    padding: 0.4rem !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    margin-bottom: 0.4rem !important;
}

[data-testid="stSidebar"] [data-testid="stMetricLabel"] > div {
    justify-content: center !important;
    color: rgba(255, 255, 255, 0.6) !important;
}

[data-testid="stSidebar"] [data-testid="stMetricValue"] > div {
    justify-content: center !important;
    font-weight: 700 !important;
}

/* Sidebar Header spacing - adds more breathing room below 'Training Menu' */
[data-testid="stSidebar"] h2 {
    margin-bottom: 0.8rem !important;
    margin-top: 0.4rem !important;
}

/* Style the sidebar radio as a list of premium boxes */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] {
    gap: 8px !important;
    padding-top: 8px !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label {
    display: flex !important;
    flex-direction: row-reverse !important;
    justify-content: space-between !important;
    align-items: center !important;
    padding: 10px 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 8px !important;
    background-color: #0E1117 !important; /* Match dropdown background */
    cursor: pointer !important;
    width: 100% !important;
    min-height: 45px !important; /* Match dropdown height for single-line options */
    height: auto !important; /* Expand dynamically for multi-line options */
    box-sizing: border-box !important;
    transition: all 0.2s ease !important;
}

/* Preserve symmetric top/bottom padding and clean wrapping for multi-line sidebar radio labels */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label > div {
    flex: 1 1 auto !important;
    min-width: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label [data-testid="stMarkdownContainer"] {
    padding: 0 !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label p {
    margin: 0 !important;
    line-height: 1.35 !important;
    overflow-wrap: break-word !important;
    word-break: break-word !important;
}

/* Hover state */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label:hover {
    background-color: rgba(31, 244, 151, 0.15) !important;
    border-color: rgba(31, 244, 151, 0.4) !important;
}

/* Selected state */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"] {
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    background-color: #0E1117 !important;
}

/* Hide the default radio circle */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* Create the custom tick box on the right */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label::before {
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

/* Show tick in the custom box when selected */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked)::before,
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"]::before {
    background-color: rgba(255, 255, 255, 0.8) !important;
    border-color: rgba(255, 255, 255, 0.8) !important;
    content: "";
    color: #0E1117;
    font-size: 13px;
    line-height: 18px;
    text-align: center;
}

/* Global Tactile Spring Press for All App Buttons */
div[data-testid="stButton"] button,
div[data-testid="stPopover"] button,
div[data-testid="stNumberInput"] button {
    --btn-active-scale: 0.97;
    transform-origin: center;
    transition:
        transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1),
        background-color 0.2s ease,
        border-color 0.2s ease,
        color 0.2s ease !important;
}

div[data-testid="stNumberInput"] button {
    --btn-active-scale: 0.94;
}

div[data-testid="stButton"] button:active:not(:disabled),
div[data-testid="stPopover"] button:active:not(:disabled),
div[data-testid="stNumberInput"] button:active:not(:disabled) {
    transform: scale(var(--btn-active-scale)) !important;
    transition-duration: 0.08s, 0.1s, 0.1s, 0.1s !important;
    transition-timing-function: ease-out, ease, ease, ease !important;
}

@media (prefers-reduced-motion: reduce) {
    div[data-testid="stButton"] button,
    div[data-testid="stPopover"] button,
    div[data-testid="stNumberInput"] button,
    div[data-testid="stButton"] button:active:not(:disabled),
    div[data-testid="stPopover"] button:active:not(:disabled),
    div[data-testid="stNumberInput"] button:active:not(:disabled) {
        transform: none !important;
        transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease !important;
    }
}

/* Premium Green Hover for default action buttons */
div[data-testid="stButton"] button:hover:not(:disabled) {
    background-color: rgba(31, 244, 151, 0.15) !important;
    border-color: rgba(31, 244, 151, 0.4) !important;
}

/* Centralized Button Color Variants */
__BUTTON_VARIANT_CSS__

/* Button-specific layout spacing */
.st-key-quiz_mode_btn button,
.st-key-return_home_btn button {
    margin-bottom: 2.2rem !important;
}

.st-key-save_preset_btn button {
    margin-bottom: 25px !important;
}

.st-key-delete_preset_btn button {
    margin-top: 10px !important;
}

/* Number Input Plus/Minus Buttons - Green Hover & Focus */
div[data-testid="stNumberInput"] button:hover,
div[data-testid="stNumberInput"] button:focus,
div[data-testid="stNumberInput"] button:active,
div[data-testid="stNumberInputStepUp"] button:hover,
div[data-testid="stNumberInputStepUp"] button:focus,
div[data-testid="stNumberInputStepUp"] button:active,
div[data-testid="stNumberInputStepDown"] button:hover,
div[data-testid="stNumberInputStepDown"] button:focus,
div[data-testid="stNumberInputStepDown"] button:active {
    background-color: rgba(31, 244, 151, 0.25) !important;
    border-color: rgba(31, 244, 151, 0.5) !important;
    color: #1FF497 !important;
    box-shadow: none !important;
}
</style>
""".replace("__BUTTON_VARIANT_CSS__", variant_css)


def inject_custom_css():
    st.markdown(get_custom_css(), unsafe_allow_html=True)
