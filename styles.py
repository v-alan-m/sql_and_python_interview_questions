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
    "orange": ButtonVariant(
        bg="rgba(255, 120, 40, 0.1)",
        border="rgba(255, 120, 40, 0.3)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(255, 120, 40, 0.25)",
        hover_border="rgba(255, 120, 40, 0.5)",
    ),
    "orange_subtle": ButtonVariant(
        bg="rgba(255, 120, 40, 0.02)",
        border="rgba(255, 120, 40, 0.2)",
        color="rgba(255, 255, 255, 0.8)",
        hover_bg="rgba(255, 145, 70, 0.25)",
        hover_border="rgba(255, 145, 70, 0.5)",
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


@dataclass(frozen=True)
class UiScaleSpec:
    key: str
    label: str
    help: str
    root_font_px: int | None  # None = Auto (dppx media query)


UI_SCALE_AUTO_HIDPI_PX = 18
UI_SCALE_AUTO_STANDARD_PX = 16

UI_SCALE_OPTIONS: tuple[UiScaleSpec, ...] = (
    UiScaleSpec("auto", "Auto", "Auto DPI scale (16px on 100% / 18px on HiDPI)", None),
    UiScaleSpec("s", "S", "Compact (14px root)", 14),
    UiScaleSpec("m", "M", "Standard (16px root)", 16),
    UiScaleSpec("l", "L", "Large (18px root)", 18),
)

UI_SCALE_MAP: dict[str, UiScaleSpec] = {spec.key: spec for spec in UI_SCALE_OPTIONS}


def build_ui_scale_css(ui_scale: str = "auto") -> str:
    """Generate root html font-size CSS for Auto (dppx) or manual proportional rem scaling."""
    spec = UI_SCALE_MAP.get(ui_scale, UI_SCALE_MAP["auto"])
    if spec.root_font_px is None:
        return (
            "/* UI Scale: Auto (HiDPI >= 1.25dppx -> 18px, standard 1dppx -> 16px) */\n"
            f"html {{ font-size: {UI_SCALE_AUTO_HIDPI_PX}px !important; }}\n"
            "@media (max-resolution: 1.1dppx) {\n"
            f"    html {{ font-size: {UI_SCALE_AUTO_STANDARD_PX}px !important; }}\n"
            "}"
        )
    return (
        f"/* UI Scale: {spec.label} ({spec.root_font_px}px root) */\n"
        f"html {{ font-size: {spec.root_font_px}px !important; }}"
    )


def build_button_variant_css(extra_key_variants: dict[str, str] | None = None) -> str:
    """Generate centralized CSS for all registered button color variants."""
    key_variants = dict(BUTTON_KEY_VARIANTS)
    if extra_key_variants:
        key_variants.update(extra_key_variants)

    blocks: list[str] = []
    for variant_name, spec in BUTTON_VARIANTS.items():
        base_selectors = [f'[class*="st-key-btn_{variant_name}_"]']
        for key, assigned_variant in key_variants.items():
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


def get_custom_css(ui_scale: str = "auto") -> str:
    active_scale = ui_scale if ui_scale in UI_SCALE_MAP else "auto"
    scale_css = build_ui_scale_css(active_scale)
    scale_key_variants = {
        f"ui_scale_{spec.key}": ("orange" if spec.key == active_scale else "orange_subtle")
        for spec in UI_SCALE_OPTIONS
    }
    variant_css = build_button_variant_css(extra_key_variants=scale_key_variants)
    return """
<style>
/* Proportional Root UI Scale (Auto dppx or manual S/M/L override) */
__UI_SCALE_CSS__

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

/* Expander header typography (1.2rem across all UI scales: 21.6px @ 18px, 19.2px @ 16px, 16.8px @ 14px) */
div[data-testid="stExpander"] details > summary,
div[data-testid="stExpander"] details > summary p {
    font-size: 1.2rem !important;
    font-weight: 500 !important;
}
 
 /* Ensures Scenario/Objective descriptions are not bold and match classic ~20px size at baseFontSize=18 */
 .scenario-text, .scenario-text p {
    font-weight: 400 !important;
    font-size: 1.1rem !important;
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

/* Premium Typography for Concepts & Stages (~20.7px at baseFontSize=18) */
.concepts-subtitle {
    color: rgba(255, 255, 255, 0.6) !important;
    font-size: 1.15rem !important;
    letter-spacing: 0.03rem !important;
    font-weight: 400 !important;
    text-align: center !important;
}

.stage-indicator {
    color: rgba(255, 255, 255, 0.6) !important;
    font-size: 1.15rem !important;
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

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] > div {
    width: 100% !important;
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label {
    padding: 14px 20px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 10px !important;
    background-color: rgba(255, 255, 255, 0.02) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    cursor: pointer !important;
    width: 100%;
    box-sizing: border-box !important;
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label:hover {
    border-color: rgba(30, 144, 255, 0.5) !important;
    background-color: rgba(30, 144, 255, 0.08) !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"],
.st-key-mcq_panel div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
    border-color: #1E90FF !important;
    background-color: rgba(30, 144, 255, 0.1) !important;
}

/* Proportional sidebar width (17.5rem = 315px @ 18px, 280px @ 16px, 245px @ 14px) */
[data-testid="stSidebar"][aria-expanded="true"],
[data-testid="stSidebar"][aria-expanded="true"] > div:first-child,
[data-testid="stSidebar"][data-collapsed="false"],
[data-testid="stSidebar"][data-collapsed="false"] > div:first-child {
    width: 17.5rem !important;
}

/* Compact single-row UI Scale selector bar at top of sidebar (inherits native 0.875rem widget text size) */
.st-key-ui_scale_bar [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 0.35rem !important;
    align-items: stretch !important;
}

.st-key-ui_scale_bar [data-testid="stColumn"] {
    min-width: 0 !important;
}

.st-key-ui_scale_bar div[data-testid="stButton"] button {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    min-height: 2.25rem !important;
    height: auto !important;
    padding: 0.45rem 0.25rem !important;
    white-space: nowrap !important;
}

.st-key-ui_scale_bar div[data-testid="stButton"] button [data-testid="stMarkdownContainer"],
.st-key-ui_scale_bar div[data-testid="stButton"] button p {
    margin: 0 !important;
    padding: 0 !important;
    line-height: 1.35 !important;
    white-space: nowrap !important;
}

/* Shared tight sidebar pair gap (UI Scale -> Quiz Mode, Session Timer -> Reset Timer) */
.st-key-ui_scale_bar,
[data-testid="stSidebar"] [data-testid="stMetric"] {
    margin-bottom: 0.4rem !important;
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
}

[data-testid="stSidebar"] [data-testid="stMetricLabel"],
[data-testid="stSidebar"] [data-testid="stMetricValue"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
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

/* =========================================================================
   Unified Selectable Tick-Row Component (Sidebar Radios & Quiz Checkboxes)
   ========================================================================= */

/* Shared card surface (rem-proportional: 2.5rem = 45px @ 18px, 40px @ 16px, 35px @ 14px) */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label,
div[data-testid="stCheckbox"] {
    display: flex !important;
    align-items: center !important;
    padding: 0.556rem 0.778rem !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 0.444rem !important;
    background-color: #0E1117 !important; /* Match dropdown background */
    cursor: pointer !important;
    width: 100% !important;
    min-height: 2.5rem !important; /* Match native 2.5rem inputs at every scale */
    height: auto !important; /* Expand dynamically for multi-line options */
    box-sizing: border-box !important;
    transition: all 0.2s ease !important;
}

/* Shared hover state */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label:hover,
div[data-testid="stCheckbox"]:hover {
    background-color: rgba(31, 244, 151, 0.15) !important;
    border-color: rgba(31, 244, 151, 0.4) !important;
}

/* Shared label flex row (text on left, custom tick box on right) */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label,
div[data-testid="stCheckbox"] label {
    display: flex !important;
    flex-direction: row-reverse !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
    cursor: pointer !important;
    gap: 0 !important;
}

/* Shared multi-line typography & wrapping */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label p,
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] label span {
    margin: 0 !important;
    line-height: 1.35 !important;
    overflow-wrap: break-word !important;
    word-break: break-word !important;
}

/* Shared custom right-side tick box */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label::before,
div[data-testid="stCheckbox"] label::before {
    content: "";
    display: inline-block;
    width: 1rem;
    height: 1rem;
    border: 1px solid rgba(255, 255, 255, 0.3);
    border-radius: 0.222rem;
    background-color: transparent;
    transition: all 0.2s ease;
    flex-shrink: 0;
    margin-left: 0.667rem !important;
}

/* Shared selected/checked tick box fill */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked)::before,
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"]::before,
div[data-testid="stCheckbox"]:has(input:checked) label::before,
div[data-testid="stCheckbox"] label:has(input:checked)::before,
div[data-testid="stCheckbox"] label[data-selected="true"]::before {
    background-color: rgba(255, 255, 255, 0.8) !important;
    border-color: rgba(255, 255, 255, 0.8) !important;
}

/* --- Sidebar Radio DOM Adapter --- */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] {
    width: 100% !important;
    gap: 0.444rem !important;
    padding-top: 0.444rem !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] > div {
    width: 100% !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label > div {
    flex: 1 1 auto !important;
    min-width: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    gap: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label [data-testid="stMarkdownContainer"] {
    padding: 0 !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label[data-selected="true"] {
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
    background-color: #0E1117 !important;
}

/* Hide default radio circle (Streamlit 1.68+ React Aria & legacy BaseWeb) */
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label > div:not(:has([data-testid="stMarkdownContainer"])):first-child,
[data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] label > div > div:not([data-testid="stMarkdownContainer"]):first-child {
    display: none !important;
}

/* --- Checkbox DOM Adapter --- */
div[data-testid="stCheckbox"] {
    margin-bottom: 0.444rem !important;
}

div[data-testid="stCheckbox"] label {
    min-height: 1.5rem !important;
}

div[data-testid="stCheckbox"] label > [data-testid="stWidgetLabel"] {
    flex: 1 1 auto !important;
    min-width: 0 !important;
}

div[data-testid="stCheckbox"] label > * {
    min-width: 0 !important;
}

/* Narrow 5-column quiz cards allow wrapping long snake_case identifiers cleanly */
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] label span {
    overflow-wrap: anywhere !important;
}

/* Hide default checkbox visual (red tick box) while keeping visually-hidden <input> accessible */
div[data-testid="stCheckbox"] label > div:not([data-testid="stWidgetLabel"]) {
    display: none !important;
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
    margin-bottom: 1.389rem !important;
}

.st-key-delete_preset_btn button {
    margin-top: 0.556rem !important;
}

/* Number Input Plus/Minus Buttons - Green Hover & Focus */
div[data-testid="stNumberInput"] button:hover,
div[data-testid="stNumberInput"] button:focus,
div[data-testid="stNumberInput"] button:active,
button[data-testid="stNumberInputStepUp"]:hover,
button[data-testid="stNumberInputStepUp"]:focus,
button[data-testid="stNumberInputStepUp"]:active,
button[data-testid="stNumberInputStepDown"]:hover,
button[data-testid="stNumberInputStepDown"]:focus,
button[data-testid="stNumberInputStepDown"]:active,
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
""".replace("__UI_SCALE_CSS__", scale_css).replace("__BUTTON_VARIANT_CSS__", variant_css)


def inject_custom_css(ui_scale: str = "auto"):
    st.markdown(get_custom_css(ui_scale=ui_scale), unsafe_allow_html=True)
