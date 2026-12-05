"""Urban Company Graduation Project - Streamlit router.

Respect docs/constraints.md. Urban Company is the default/root page.
"""

from __future__ import annotations

import os

import streamlit as st

# Mirror Streamlit Cloud secrets into environment for src.llm.
try:
    for _k in ("GEMINI_API_KEY", "GEMINI_MODEL"):
        if _k not in os.environ and _k in st.secrets:
            os.environ[_k] = str(st.secrets[_k])
except Exception:
    pass

from src import config

st.set_page_config(
    page_title="Insta Talk",
    page_icon="🏠",
    layout="wide",
)
config.ensure_dirs()

st.markdown(
    """
    <style>
      html, body, [class*="css"] { font-size: 16px; color: #12212B; background: #FFFFFF; }
      .block-container { padding-top: 2rem; padding-bottom: 2rem; }
      a, button, input, textarea, [role="tab"] { outline-color: #500C6B !important; }
      a:focus-visible, button:focus-visible, input:focus-visible, textarea:focus-visible, [role="tab"]:focus-visible {
        outline: 3px solid #500C6B !important;
        outline-offset: 2px;
      }
      .stAlert { border-radius: 8px; }
      [data-testid="stExpander"] {
        max-width: 840px !important;
      }
      [data-testid="stExpander"] > details > summary {
        background-color: #500C6B !important;
        border-radius: 6px !important;
        min-height: 30px !important;
        padding: 2px 12px !important;
      }
      [data-testid="stExpander"] > details > summary,
      [data-testid="stExpander"] > details > summary * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Edit guided answers"]) > button {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Edit guided answers"]) > button,
      [data-testid="stButton"]:has([title="Edit guided answers"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Reset guided notes"]) > button {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Reset guided notes"]) > button,
      [data-testid="stButton"]:has([title="Reset guided notes"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Reset guided care plan"]) > button {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Reset guided care plan"]) > button,
      [data-testid="stButton"]:has([title="Reset guided care plan"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Reset intake check"]) {
        margin-left: -10px !important;
      }
      [data-testid="stButton"]:has([title="Reset intake check"]) > button {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stButton"]:has([title="Reset intake check"]) [data-testid="stMarkdownContainer"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stButton"]:has([title="Reset intake check"]) > button,
      [data-testid="stButton"]:has([title="Reset intake check"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Reset intake check"]) > button,
      [data-testid="stButton"]:has([title="Reset intake check"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-leading_continuity_loop [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-leading_continuity_loop [data-testid="stButton"] > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-leading_continuity_loop [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-leading_continuity_loop [data-testid="stButton"] > button * {
        color: #FFFFFF !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-leading_continuity_loop_reset [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-leading_continuity_loop_reset [data-testid="stButton"] > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-leading_continuity_loop_reset [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-leading_continuity_loop_reset [data-testid="stButton"] > button * {
        color: #500C6B !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-intake_check_xlsx [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-intake_check_xlsx [data-testid="stButton"] > button:hover,
      [data-testid="stElementContainer"].st-key-intake_check_csv [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-intake_check_csv [data-testid="stButton"] > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-intake_check_xlsx [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-intake_check_xlsx [data-testid="stButton"] > button *,
      [data-testid="stElementContainer"].st-key-intake_check_csv [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-intake_check_csv [data-testid="stButton"] > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Add as personal note"]) > button {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Add as personal note"]) > button,
      [data-testid="stButton"]:has([title="Add as personal note"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Clear personal note"]) > button,
      [data-testid="stButton"]:has([title="Clear personal note"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Clear personal note"]) > button,
      [data-testid="stButton"]:has([title="Clear personal note"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Clear personal note"]) {
        margin-left: -3px !important;
      }
      [data-testid="stButton"]:has([title="Clear personal note"]) > button {
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stButton"]:has([title="Clear personal note"]) [data-testid="stMarkdownContainer"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stButton"]:has([title="Clear answer to Insta Talk"]) > button,
      [data-testid="stButton"]:has([title="Clear answer to Insta Talk"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Clear answer to Insta Talk"]) > button,
      [data-testid="stButton"]:has([title="Clear answer to Insta Talk"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Clear answer to Insta Talk"]) > button {
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stButton"]:has([title="Clear answer to Insta Talk"]) [data-testid="stMarkdownContainer"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stButton"]:has([title="Save Insta Talk service details"]) > button,
      [data-testid="stButton"]:has([title="Save Insta Talk service details"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Save Insta Talk service details"]) > button,
      [data-testid="stButton"]:has([title="Save Insta Talk service details"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Reset"]) > button,
      [data-testid="stButton"]:has([title="Reset"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Reset"]) > button,
      [data-testid="stButton"]:has([title="Reset"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Save Insta Talk service details"]) > button {
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stButton"]:has([title="Reset"]) > button {
        width: 190.67px !important;
        min-width: 190.67px !important;
        max-width: 190.67px !important;
      }
      [data-testid="stButton"]:has([title="Save Insta Talk service details"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Reset"]) [data-testid="stMarkdownContainer"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stButton"]:has([title="Reset"]) {
        margin-left: -3px !important;
      }
      [data-testid="stButton"]:has([title="Generate reflection checklist"]) > button,
      [data-testid="stButton"]:has([title="Generate reflection checklist"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Generate reflection checklist"]) > button,
      [data-testid="stButton"]:has([title="Generate reflection checklist"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Clear Aftercare check"]) > button,
      [data-testid="stButton"]:has([title="Clear Aftercare check"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="Clear Aftercare check"]) > button,
      [data-testid="stButton"]:has([title="Clear Aftercare check"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Clear Generate reflection checklist"]) > button,
      [data-testid="stButton"]:has([title="Clear Generate reflection checklist"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="Clear Generate reflection checklist"]) > button,
      [data-testid="stButton"]:has([title="Clear Generate reflection checklist"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Generate reflection checklist"]) > button,
      [data-testid="stButton"]:has([title="Build continuity loop"]) > button {
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="Generate reflection checklist"]) > button *,
      [data-testid="stButton"]:has([title="Build continuity loop"]) > button * {
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="Build continuity loop"]) > button,
      [data-testid="stButton"]:has([title="Build continuity loop"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Build continuity loop"]) > button,
      [data-testid="stButton"]:has([title="Build continuity loop"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stElementContainer"].st-key-continuity_build [data-testid="stButton"] > button {
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-continuity_build [data-testid="stButton"] > button * {
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-clear_continuity_loop [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-clear_continuity_loop [data-testid="stButton"] > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-clear_continuity_loop [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-clear_continuity_loop [data-testid="stButton"] > button * {
        color: #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-continuity_add_plan [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-continuity_open_step2 [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-continuity_summary_pdf [data-testid="stDownloadButton"] > button {
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-continuity_add_plan [data-testid="stButton"] > button *,
      [data-testid="stElementContainer"].st-key-continuity_open_step2 [data-testid="stButton"] > button *,
      [data-testid="stElementContainer"].st-key-continuity_summary_pdf [data-testid="stDownloadButton"] > button * {
        font-size: 12px !important;
      }
      [data-testid="stElementContainer"].st-key-continuity_add_plan [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-continuity_add_plan [data-testid="stButton"] > button:hover,
      [data-testid="stElementContainer"].st-key-continuity_open_step2 [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-continuity_open_step2 [data-testid="stButton"] > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-continuity_add_plan [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-continuity_add_plan [data-testid="stButton"] > button *,
      [data-testid="stElementContainer"].st-key-continuity_open_step2 [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-continuity_open_step2 [data-testid="stButton"] > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stFormSubmitButton"]:has([kind="secondaryFormSubmit"]) > button,
      [data-testid="stFormSubmitButton"]:has([kind="secondaryFormSubmit"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stFormSubmitButton"]:has([kind="secondaryFormSubmit"]) > button,
      [data-testid="stFormSubmitButton"]:has([kind="secondaryFormSubmit"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Refresh own care plan"]) {
        margin-left: -16px !important;
      }
      [data-testid="stButton"]:has([title="Refresh own care plan"]) > button {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stButton"]:has([title="Refresh own care plan"]) > button,
      [data-testid="stButton"]:has([title="Refresh own care plan"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stDownloadButton"]:has(button[kind="primary"]) > button {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stDownloadButton"]:has(button[kind="primary"]) > button,
      [data-testid="stDownloadButton"]:has(button[kind="primary"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="No need right now"]) {
        margin-left: -3px !important;
      }
      [data-testid="stButton"]:has([title="Build guided care plan"]) > button,
      [data-testid="stButton"]:has([title="Reset guided care plan"]) > button,
      [data-testid="stButton"]:has([title="No need right now"]) > button,
      [data-testid="stButton"]:has([title="Add as personal note"]) > button,
      [data-testid="stButton"]:has([title="Refresh own care plan"]) > button,
      [data-testid="stDownloadButton"]:has(button[kind="primary"]) > button {
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stButton"]:has([title="Build guided care plan"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Reset guided care plan"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="No need right now"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Add as personal note"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Refresh own care plan"]) [data-testid="stMarkdownContainer"],
      [data-testid="stDownloadButton"]:has(button[kind="primary"]) [data-testid="stMarkdownContainer"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stVerticalBlock"].st-key-continuity_pdf_left {
        width: 170px !important;
        min-width: 170px !important;
        max-width: 170px !important;
        overflow: visible !important;
      }
      [data-testid="stVerticalBlock"].st-key-continuity_csv_left {
        width: 226px !important;
        min-width: 226px !important;
        max-width: 226px !important;
        overflow: visible !important;
      }
      [data-testid="stVerticalBlock"].st-key-continuity_pdf_left [data-testid="stAlert"],
      [data-testid="stVerticalBlock"].st-key-continuity_csv_left [data-testid="stAlert"] {
        width: max-content !important;
        min-width: max-content !important;
        max-width: none !important;
        white-space: nowrap !important;
        margin-top: 4px !important;
      }
      .small-muted { color: #6B7A83; font-size: 0.9rem; }
      [data-testid="stFormSubmitButton"] [data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: #F1E4F5 !important;
        color: #500C6B !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stFormSubmitButton"] [data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        background-color: #EBDFF0 !important;
      }
      [data-testid="stBaseButton-tertiary"]:not([disabled]) {
        background-color: #F1E4F5 !important;
        color: #500C6B !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stBaseButton-tertiary"]:not([disabled]):hover {
        background-color: #EBDFF0 !important;
      }

      /* Compact Insta Talk mode buttons. */
      [data-testid="stButton"]:has([title="Explain a service area"]) > button,
      [data-testid="stButton"]:has([title="Decide my next step"]) > button,
      [data-testid="stButton"]:has([title="Prepare for a service"]) > button,
      [data-testid="stButton"]:has([title="Aftercare check"]) > button,
      [data-testid="stButton"]:has([title="No service needed right now"]) > button,
      [data-testid="stButton"]:has([title="What should I plan next?"]) > button,
      [data-testid="stButton"]:has([title="Next-cycle care plan"]) > button {
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="Explain a service area"]) > button *,
      [data-testid="stButton"]:has([title="Decide my next step"]) > button *,
      [data-testid="stButton"]:has([title="Prepare for a service"]) > button *,
      [data-testid="stButton"]:has([title="Aftercare check"]) > button *,
      [data-testid="stButton"]:has([title="No service needed right now"]) > button *,
      [data-testid="stButton"]:has([title="What should I plan next?"]) > button *,
      [data-testid="stButton"]:has([title="Next-cycle care plan"]) > button * {
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="Explain a service area"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Decide my next step"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Prepare for a service"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Aftercare check"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="No service needed right now"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="What should I plan next?"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Next-cycle care plan"]) [data-testid="stMarkdownContainer"] {
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stButton"]:has([title="Explain a service area"]) > button,
      [data-testid="stButton"]:has([title="Explain a service area"]) > button:hover,
      [data-testid="stButton"]:has([title="Decide my next step"]) > button,
      [data-testid="stButton"]:has([title="Decide my next step"]) > button:hover,
      [data-testid="stButton"]:has([title="Prepare for a service"]) > button,
      [data-testid="stButton"]:has([title="Prepare for a service"]) > button:hover,
      [data-testid="stButton"]:has([title="Aftercare check"]) > button,
      [data-testid="stButton"]:has([title="Aftercare check"]) > button:hover,
      [data-testid="stButton"]:has([title="No service needed right now"]) > button,
      [data-testid="stButton"]:has([title="No service needed right now"]) > button:hover,
      [data-testid="stButton"]:has([title="What should I plan next?"]) > button,
      [data-testid="stButton"]:has([title="What should I plan next?"]) > button:hover,
      [data-testid="stButton"]:has([title="Next-cycle care plan"]) > button,
      [data-testid="stButton"]:has([title="Next-cycle care plan"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Explain a service area"]) > button *,
      [data-testid="stButton"]:has([title="Decide my next step"]) > button *,
      [data-testid="stButton"]:has([title="Prepare for a service"]) > button *,
      [data-testid="stButton"]:has([title="Aftercare check"]) > button *,
      [data-testid="stButton"]:has([title="No service needed right now"]) > button *,
      [data-testid="stButton"]:has([title="What should I plan next?"]) > button *,
      [data-testid="stButton"]:has([title="Next-cycle care plan"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Clear Insta Talk modes"]) > button,
      [data-testid="stButton"]:has([title="Clear Insta Talk modes"]) > button:hover,
      [data-testid="stButton"]:has([title="Clear Context mode"]) > button,
      [data-testid="stButton"]:has([title="Clear Context mode"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Clear Insta Talk modes"]) > button,
      [data-testid="stButton"]:has([title="Clear Insta Talk modes"]) > button *,
      [data-testid="stButton"]:has([title="Clear Context mode"]) > button,
      [data-testid="stButton"]:has([title="Clear Context mode"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Send to Insta Talk"]) > button,
      [data-testid="stButton"]:has([title="Send to Insta Talk"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Send to Insta Talk"]) > button,
      [data-testid="stButton"]:has([title="Send to Insta Talk"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Add private reminder to Step 2"]) > button,
      [data-testid="stButton"]:has([title="Add private reminder to Step 2"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="Add private reminder to Step 2"]) > button,
      [data-testid="stButton"]:has([title="Add private reminder to Step 2"]) > button * {
        color: #FFFFFF !important;
      }
      /* Compact purple Quick prompts. */
      [data-testid="stButton"]:has([title="AC not cooling"]) > button,
      [data-testid="stButton"]:has([title="Tap dripping"]) > button,
      [data-testid="stButton"]:has([title="Deep cleaning"]) > button,
      [data-testid="stButton"]:has([title="Pest control"]) > button,
      [data-testid="stButton"]:has([title="Explain AC service"]) > button,
      [data-testid="stButton"]:has([title="After AC service"]) > button,
      [data-testid="stButton"]:has([title="Planning cue"]) > button,
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) > button {
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
      }
      [data-testid="stButton"]:has([title="AC not cooling"]) > button *,
      [data-testid="stButton"]:has([title="Tap dripping"]) > button *,
      [data-testid="stButton"]:has([title="Deep cleaning"]) > button *,
      [data-testid="stButton"]:has([title="Pest control"]) > button *,
      [data-testid="stButton"]:has([title="Explain AC service"]) > button *,
      [data-testid="stButton"]:has([title="After AC service"]) > button *,
      [data-testid="stButton"]:has([title="AC not cooling"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Tap dripping"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Deep cleaning"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Pest control"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Explain AC service"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="After AC service"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Planning cue"]) > button *,
      [data-testid="stButton"]:has([title="Planning cue"]) [data-testid="stMarkdownContainer"],
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) > button *,
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) [data-testid="stMarkdownContainer"] {
        font-size: 12px !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stButton"]:has([title="AC not cooling"]) > button,
      [data-testid="stButton"]:has([title="AC not cooling"]) > button:hover,
      [data-testid="stButton"]:has([title="Tap dripping"]) > button,
      [data-testid="stButton"]:has([title="Tap dripping"]) > button:hover,
      [data-testid="stButton"]:has([title="Deep cleaning"]) > button,
      [data-testid="stButton"]:has([title="Deep cleaning"]) > button:hover,
      [data-testid="stButton"]:has([title="Pest control"]) > button,
      [data-testid="stButton"]:has([title="Pest control"]) > button:hover,
      [data-testid="stButton"]:has([title="Explain AC service"]) > button,
      [data-testid="stButton"]:has([title="Explain AC service"]) > button:hover,
      [data-testid="stButton"]:has([title="After AC service"]) > button,
      [data-testid="stButton"]:has([title="After AC service"]) > button:hover,
      [data-testid="stButton"]:has([title="Planning cue"]) > button,
      [data-testid="stButton"]:has([title="Planning cue"]) > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stButton"]:has([title="AC not cooling"]) > button,
      [data-testid="stButton"]:has([title="AC not cooling"]) > button *,
      [data-testid="stButton"]:has([title="Tap dripping"]) > button,
      [data-testid="stButton"]:has([title="Tap dripping"]) > button *,
      [data-testid="stButton"]:has([title="Deep cleaning"]) > button,
      [data-testid="stButton"]:has([title="Deep cleaning"]) > button *,
      [data-testid="stButton"]:has([title="Pest control"]) > button,
      [data-testid="stButton"]:has([title="Pest control"]) > button *,
      [data-testid="stButton"]:has([title="Explain AC service"]) > button,
      [data-testid="stButton"]:has([title="Explain AC service"]) > button *,
      [data-testid="stButton"]:has([title="After AC service"]) > button,
      [data-testid="stButton"]:has([title="After AC service"]) > button *,
      [data-testid="stButton"]:has([title="Planning cue"]) > button,
      [data-testid="stButton"]:has([title="Planning cue"]) > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) > button,
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) > button,
      [data-testid="stButton"]:has([title="Clear Quick prompts"]) > button * {
        color: #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-quick_prompt_1 { margin-left: -48px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_2 { margin-left: -105px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_3 { margin-left: -154px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_4 { margin-left: -214px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_5 { margin-left: -244px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_6 { margin-left: -288px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_7 { margin-left: -316px !important; }
      [data-testid="stElementContainer"].st-key-clear_quick_prompts { margin-left: -371px !important; }
      [data-testid="stElementContainer"].st-key-quick_prompt_6 [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-quick_prompt_6 [data-testid="stButton"] > button:hover {
        width: auto !important;
        min-width: max-content !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 2px 10px !important;
        font-size: 12px !important;
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-quick_prompt_6 [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-quick_prompt_6 [data-testid="stButton"] > button *,
      [data-testid="stElementContainer"].st-key-quick_prompt_6 [data-testid="stMarkdownContainer"] {
        color: #FFFFFF !important;
        font-size: 12px !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
        width: auto !important;
      }
      [data-testid="stElementContainer"].st-key-care_no_need [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-care_no_need [data-testid="stButton"] > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
      }
      [data-testid="stElementContainer"].st-key-care_no_need [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-care_no_need [data-testid="stButton"] > button * {
        color: #500C6B !important;
      }
      [data-testid="stProgress"] [data-testid="stProgressBarTrack"] > div {
        background-color: #500C6B !important;
      }
      [data-testid="stTopNavLink"],
      [data-testid="stTopNavDropdownLink"],
      [data-testid="stTopNavSection"] {
        background-color: #EBDFF0 !important;
      }
      [data-testid="stTopNavLink"],
      [data-testid="stTopNavDropdownLink"],
      [data-testid="stTopNavSection"],
      [data-testid="stTopNavLink"] *,
      [data-testid="stTopNavDropdownLink"] *,
      [data-testid="stTopNavSection"] * {
        color: #500C6B !important;
      }
      [data-testid="stTopNavLink"]:hover,
      [data-testid="stTopNavDropdownLink"]:hover,
      [data-testid="stTopNavSection"]:hover {
        background-color: #F7F1F9 !important;
      }
      [data-testid="stHeader"] [data-testid="stToolbarActions"],
      [data-testid="stHeader"] [data-testid="stAppDeployButton"] {
        display: none !important;
      }
      [data-testid="stHeader"] [data-testid="stToolbar"] > div > div:last-child:not(.rc-overflow) {
        display: none !important;
      }
      [data-testid="stHeader"] [data-testid="stToolbar"] {
        justify-content: center !important;
      }
      [data-testid="stHeader"] [data-testid="stToolbar"] > div {
        justify-content: center !important;
      }
      [data-testid="stHeader"] .rc-overflow {
        flex: 1 1 auto !important;
        width: 100% !important;
        justify-content: center !important;
        padding-left: 8px !important;
        padding-right: 8px !important;
      }

      /* Quick feedback save/reset buttons and their messages. */
      [data-testid="stElementContainer"].st-key-save_feedback [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-save_feedback [data-testid="stButton"] > button:hover {
        background-color: #500C6B !important;
        border: 1px solid #500C6B !important;
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stElementContainer"].st-key-save_feedback [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-save_feedback [data-testid="stButton"] > button * {
        color: #FFFFFF !important;
      }
      [data-testid="stElementContainer"].st-key-reset_feedback [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-reset_feedback [data-testid="stButton"] > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stElementContainer"].st-key-reset_feedback [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-reset_feedback [data-testid="stButton"] > button * {
        color: #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-care_clear_plan [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-care_clear_plan [data-testid="stButton"] > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stElementContainer"].st-key-care_clear_plan [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-care_clear_plan [data-testid="stButton"] > button * {
        color: #500C6B !important;
      }
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_plan_summary [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_plan_summary [data-testid="stButton"] > button:hover,
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_review_summary [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_review_summary [data-testid="stButton"] > button:hover {
        background-color: #EBDFF0 !important;
        border: 1px solid #D9C6E0 !important;
        width: auto !important;
        min-width: max-content !important;
      }
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_plan_summary [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_plan_summary [data-testid="stButton"] > button *,
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_review_summary [data-testid="stButton"] > button,
      [data-testid="stElementContainer"].st-key-clear_summary_mvp_review_summary [data-testid="stButton"] > button * {
        color: #500C6B !important;
      }
      [data-testid="stVerticalBlock"].st-key-feedback_save_col,
      [data-testid="stVerticalBlock"].st-key-feedback_xlsx_left,
      [data-testid="stVerticalBlock"].st-key-feedback_csv_left,
      [data-testid="stVerticalBlock"].st-key-feedback_save_message,
      [data-testid="stVerticalBlock"].st-key-feedback_download_message,
      [data-testid="stVerticalBlock"].st-key-intake_xlsx_left,
      [data-testid="stVerticalBlock"].st-key-intake_csv_left,
      [data-testid="stVerticalBlock"].st-key-intake_download_message,
      [data-testid="stVerticalBlock"].st-key-leading_guided_intake_save_col,
      [data-testid="stVerticalBlock"].st-key-leading_guided_intake_reset_col,
      [data-testid="stVerticalBlock"].st-key-leading_guided_intake_message,
      [data-testid="stVerticalBlock"].st-key-leading_continuity_loop_save_col,
      [data-testid="stVerticalBlock"].st-key-leading_continuity_loop_reset_col,
      [data-testid="stVerticalBlock"].st-key-leading_continuity_loop_message {
        width: max-content !important;
        min-width: max-content !important;
        overflow: visible !important;
      }
      [data-testid="stVerticalBlock"].st-key-feedback_save_message [data-testid="stAlert"],
      [data-testid="stVerticalBlock"].st-key-feedback_download_message [data-testid="stAlert"],
      [data-testid="stVerticalBlock"].st-key-intake_download_message [data-testid="stAlert"],
      [data-testid="stVerticalBlock"].st-key-leading_guided_intake_message [data-testid="stAlert"],
      [data-testid="stVerticalBlock"].st-key-leading_continuity_loop_message [data-testid="stAlert"],
      [data-testid="stVerticalBlock"].st-key-home_download_message [data-testid="stAlert"] {
        width: max-content !important;
        min-width: max-content !important;
        max-width: none !important;
        white-space: nowrap !important;
        text-align: left !important;
        margin-top: 4px !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

SHOW_DECK_PAGE = False

pages = [
    st.Page("views/0_Urban_Company.py", title="Urban Company", default=True),
    st.Page("views/11_Competitors.py", title="Competitors"),
    st.Page("views/12_About_Insta_Talk.py", title="About Insta Talk & Steps"),
    st.Page("views/1_MVP.py", title="Insta Talk"),
    st.Page("views/2_Discovery_Engine.py", title="Discovery Engine"),
    st.Page("views/3_Evidence_Log.py", title="Evidence Log"),
    st.Page("views/4_Metric_Decomposition.py", title="Metric Breakdown"),
    st.Page("views/5_User_Research.py", title="User Research"),
    st.Page("views/6_Problem_Definition.py", title="Problem Definition"),
    st.Page("views/7_MVP_Testing.py", title="MVP Testing"),
    st.Page("views/8_Success_Metrics.py", title="Success Metrics"),
    st.Page("views/9_Risks.py", title="Risks & Limitations"),
]
if SHOW_DECK_PAGE:
    pages.append(st.Page("views/10_Deck.py", title="Deck"))

pg = st.navigation(pages, position="top")
pg.run()

st.markdown(
    """
    <style>
      .block-container { padding-bottom: 5.8rem !important; }
      .app-footer-fixed {
        position: fixed;
        left: 4.95rem;
        right: 5.5rem;
        bottom: 0.75rem;
        z-index: 999;
        margin: 0;
        padding: 14px 18px;
        background: #F7F1F9;
        border: 1px solid #E6D9EA;
        border-radius: 12px;
        text-align: center;
        color: #52606A;
        font-size: 0.82rem;
        line-height: 1.5;
        box-shadow: 0 8px 24px rgba(15,27,38,0.06);
      }
    </style>
    <div class="app-footer-fixed">
      <strong style="color:#500C6B;">&copy; 2026 Urban Company</strong> &bull; NextLeap Graduation Project &bull; November 2026 &bull; PMF Cohort 52 &bull; Public prototype &bull; No bookings &bull; No account access &bull; Public information only &bull; No personal details
    </div>
    """,
    unsafe_allow_html=True,
)