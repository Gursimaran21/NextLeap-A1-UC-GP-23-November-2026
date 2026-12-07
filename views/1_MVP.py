"""Home Care Companion MVP page. Respect docs/constraints.md (C1, C2, C3)."""

from __future__ import annotations

import base64
import hashlib
import html
import json
import textwrap
from io import BytesIO
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
import os
# Force bytecode cache to check file modification time
os.environ['STREAMLIT_SERVER_FILE_WATCHER_TYPE'] = 'search'

from src import config, export, insta_talk, mvp


LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "HCA-LOGO-6.png"

_VOICE_HTML = """
<div class="hca-voice">
  <div class="hca-voice-row">
    <button id="hca-mic" type="button">🎙 Speak your need</button>
    <button id="hca-speak" type="button">🔊 Read reply</button>
  </div>
  <div id="hca-voice-status" class="hca-voice-status">Browser voice is optional. Typing always works.</div>
</div>
"""

_VOICE_CSS = """
.hca-voice {
  font-family: var(--st-font);
  color: var(--st-text-color);
  border: 1px solid #E6D9EA;
  background: #FBFAFC;
  border-radius: 14px;
  padding: 12px;
}
.hca-voice-row { display: flex; gap: 8px; flex-wrap: wrap; }
.hca-voice button {
  border: 1px solid #500C6B;
  background: #FFFFFF;
  color: #500C6B;
  border-radius: 999px;
  padding: 6px 12px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}
.hca-voice button:hover { background: #EBDFF0; }
.hca-voice-status { margin-top: 8px; font-size: 11px; line-height: 1.5; opacity: 0.85; }
"""

_VOICE_JS = r"""
export default function({ parentElement, data, setStateValue, setTriggerValue }) {
  const mic = parentElement.querySelector("#hca-mic");
  const speak = parentElement.querySelector("#hca-speak");
  const status = parentElement.querySelector("#hca-voice-status");
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  const lang = (data && data.lang) || "en-IN";

  mic.onclick = () => {
    if (!Speech) {
      status.textContent = "Browser speech input is unavailable here. Please type instead.";
      return;
    }
    const rec = new Speech();
    rec.lang = lang;
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    status.textContent = "Listening…";
    rec.onresult = (event) => {
      const text = event.results[0][0].transcript || "";
      status.textContent = `Voice note received: ${text} Speak again anytime.`;
      setStateValue("transcript", text);
      setTriggerValue("transcript_ready", true);
    };
    rec.onerror = () => {
      status.textContent = "Voice input was not available. Please type instead.";
    };
    rec.onend = () => {
      if (status.textContent === "Listening…") status.textContent = "Ready. Type anytime.";
    };
    rec.start();
  };

  speak.onclick = () => {
    const text = (data && data.speech) || "";
    if (!text) {
      status.textContent = "There is no reply to read yet.";
      return;
    }
    if (!("speechSynthesis" in window)) {
      status.textContent = "Browser speech output is unavailable here.";
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text.slice(0, 900));
    utterance.lang = lang;
    utterance.rate = 0.95;
    window.speechSynthesis.speak(utterance);
    status.textContent = "Reading the latest reply.";
  };
}
"""

voice_component = st.components.v2.component(
    "hca_insta_talk_voice",
    html=_VOICE_HTML,
    css=_VOICE_CSS,
    js=_VOICE_JS,
)


def _header_html() -> str:
    """Inline the logo and title in one vertically centred row."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Insta Talk logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "Insta Talk</h1>"
        "</div>"
    )


STEPS = [
    "Tell me about your home",
    "Your next 90 days",
    "Insta Talk",
    "After a service",
]

QUICK_PROMPTS = [
    ("AC not cooling", "Decide", "AC not cooling"),
    ("Tap dripping", "Decide", "Tap dripping"),
    ("Deep cleaning", "Decide", "Deep cleaning"),
    ("Pest control", "Decide", "Pest control"),
    ("Explain AC service", "Explain", "AC Service"),
    ("After AC service", "Aftercare", "AC Service"),
    ("No need right now", "No action", "No service needed right now"),
    ("Planning cue", "Next 90 days", "Deep cleaning was 9 months ago"),
]

HISTORY_FIELDS = [
    ("last_ac_service", "Last AC servicing"),
    ("last_pest_control", "Last pest control"),
    ("last_deep_clean", "Last deep cleaning"),
    ("last_plumbing_check", "Last plumbing check"),
    ("plumbing_issue", "Plumbing issue"),
    ("upcoming_need", "Upcoming requirement you already know"),
    ("no_need_now", "Services I do not need right now"),
]


def _numbered_history_labels(start: int) -> dict[str, str]:
    """Number history fields continuously after the profile fields."""
    return {key: f"{start + idx}. {label}" for idx, (key, label) in enumerate(HISTORY_FIELDS)}


def _clean_html(value: str) -> str:
    """Strip indentation from small inline-HTML fragments."""
    return "\n".join(line.strip() for line in textwrap.dedent(value).strip().splitlines())


DEMO_TASKS = [
    (
        "Complete combined intake",
        "In Step 1, choose home profile answers, set last AC service to '4-6 months', last deep cleaning "
        "to '7-12 months', plumbing issue to 'None', and add 'Bathroom cleaning' as an upcoming requirement. "
        "Save once, then open 'Saved home snapshot for the session' and try both XLSX and CSV downloads.",
    ),
    (
        "Build a 90-day plan",
        "In Step 2, walk through the 90-day plan: review the planning cues, generate the grounded "
        "summary, clear it to show the reset, and download the personal care plan PDF.",
    ),
    (
        "Test no-action",
        "In Step 2 mark AC servicing as not needed, or in Step 3 choose 'No service needed right now'. "
        "Confirm that no reminder, recommendation or private cue is added.",
    ),
    (
        "Route with Insta Talk",
        "In Step 3, tap Quick prompts or type <span style=\"background:#EBDFF0; color:#500C6B; "
        "padding:2px 6px; border-radius:6px;\">AC not cooling, tap dripping, and something feels off in my "
        "kitchen but not sure what.</span> Try Explain, Decide and Prepare. Show the route, confidence, "
        "why-not note and public basis. Use '🎙 Speak your need' and '🔊 Read reply', then download the session PDF.",
    ),
    (
        "Clarify a vague need",
        "In Step 3, send 'Something is wrong' through the context box. Answer the clarifying question with "
        "'Kitchen tap is dripping since morning'. Show that the earlier text is kept and the route is recalculated.",
    ),
    (
        "Run guided intake check",
        "In Step 2, answer the three Quick check questions and save. Show 'Intake check details saved.', then "
        "open 'Intake check snapshot for the session' with S. No., Next Need, Review Window and Confident Now, "
        "and try both XLSX and CSV downloads.",
    ),
    (
        "Add a private Step 2 cue",
        "In Step 3, choose 'Care plan', send 'AC Service' in the context box, and tap 'Add private reminder to "
        "Step 2'. Then show the new cue in the Step 2 Planning cues expander.",
    ),
    (
        "Test continuity loop",
        "In Step 4, generate a reflection, add its first review cue to Step 2, and show the divider placed above "
        "'Download Next-cycle care plan (PDF)' and 'No need right now'.",
    ),
    (
        "Record quick feedback",
        "In Step 4, save Quick feedback. Show 'Feedback check details saved.', the renamed 'Saved feedback "
        "snapshot for the session' expander with its table and XLSX/CSV downloads, then 'Step 4 completed.' "
        "and 'Back to Step 1'.",
    ),
    (
        "Refresh the journey",
        "From Step 4, tap 'Back to Step 1'. Show that saved home details and outputs are cleared, Step 4 returns "
        "to Upcoming, and the stepper starts a fresh four-step run.",
    ),
]


def _demo_tasks_html() -> str:
    """Render the Insta Talk Demo as an About Us-style card grid."""
    cards = []
    for i, (title, detail) in enumerate(DEMO_TASKS, start=1):
        cards.append(
            "\n".join(
                line.strip()
                for line in textwrap.dedent(
                    f"""
                    <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;
                                padding:18px; display:flex; gap:14px; align-items:flex-start;">
                      <span style="flex:0 0 34px; height:34px; border-radius:50%; background:#500C6B;
                                   color:#ffffff; font-size:12px; font-weight:700; display:flex;
                                   align-items:center; justify-content:center;">{i}</span>
                      <div style="min-width:0;">
                        <div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">
                          {title}
                        </div>
                        <div style="margin-top:6px; font-size:12px; line-height:1.55; color:#52606A;">
                          {detail}
                        </div>
                      </div>
                    </div>
                    """
                ).strip().splitlines()
            )
        )
    return "\n".join(
        line.strip()
        for line in textwrap.dedent(
            f"""
            <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                        padding:26px; margin-top:24px; margin-bottom:18px;
                        box-shadow:0 16px 36px rgba(15,27,38,0.08);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; color:#500C6B; margin-bottom:12px;">Insta Talk Demo</div>
              <h2 style="margin:0 0 18px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
                Insta Talk Demo
              </h2>
              <div style="display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px;">
                {''.join(cards)}
              </div>
            </div>
            """
        ).strip().splitlines()
    )


def _init_state() -> None:
    defaults = {
        "mvp_step": 1,
        "mvp_profile": {},
        "mvp_history": {},
        "mvp_profile_version": 0,
        "mvp_history_version": 0,
        "mvp_plan": [],
        "mvp_plan_summary": "",
        "mvp_continuity_review_notice": "",
        "mvp_own_refresh_notice": False,
        "mvp_review_cues": [],
        "mvp_review_summary": "",
        "mvp_care_category": "AC Service",
        "mvp_care_plan": None,
        "mvp_continuity": None,
        "mvp_intake_edit": False,
        "mvp_step2_ack": False,
        "mvp_edit_guided_notice": False,
        "intake_service": insta_talk.CARE_PLAN_CATEGORIES[0],
        "mvp_leading": {},
        "mvp_leading_versions": {},
        "mvp_reflection_text": "",
        "mvp_reflection_seq": 0,
        "mvp_saved_service_details": None,
        "mvp_save_notice": None,
        "mvp_custom_need": "",
        "mvp_chat": [],
        "mvp_pending_clarification": None,
        "mvp_reflection": None,
        "mvp_feedback": {},
        "mvp_feedback_notice": False,
        "mvp_feedback_seq": 0,
        "mvp_talk_mode": "Decide",
        "mvp_decision_started": None,
        "mvp_aftercare_result": None,
        "mvp_session_hash": hashlib.sha256(str(datetime.now(timezone.utc).timestamp()).encode()).hexdigest()[:12],
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)


def _step4_complete() -> bool:
    """Step 4 is done once the quick feedback form has been saved."""
    return bool(st.session_state.get("mvp_feedback"))


def _clear_first_review_cue() -> None:
    """Remove the first review cue added below the Step 2 care plan."""
    st.session_state.mvp_review_cues = []
    st.session_state.mvp_review_summary = ""


def _clear_grounded_summary(summary_key: str) -> None:
    """Remove the stored grounded summary for the given key."""
    st.session_state[summary_key] = ""


def _stepper() -> None:
    step = int(st.session_state.mvp_step)
    step4_done = _step4_complete()
    cards = []
    for i, label in enumerate(STEPS, start=1):
        if step4_done and i == len(STEPS):
            status, badge, bg, border = "Completed", "✅", "#EAF6EE", "#BFE3C8"
            circle_bg, circle_fg, text_fg, badge_bg = "#2E7D46", "#FFFFFF", "#1F5130", "#D6F0DC"
        elif i < step:
            status, badge, bg, border = "Completed", "✅", "#EAF6EE", "#BFE3C8"
            circle_bg, circle_fg, text_fg, badge_bg = "#2E7D46", "#FFFFFF", "#1F5130", "#D6F0DC"
        elif i == step:
            status, badge, bg, border = "In progress", "👉", "#EBDFF0", "#D9C6E0"
            circle_bg, circle_fg, text_fg, badge_bg = "#500C6B", "#FFFFFF", "#500C6B", "#F1E4F5"
        else:
            status, badge, bg, border = "Upcoming", "▫️", "#F8F9FA", "#E3E6E8"
            circle_bg, circle_fg, text_fg, badge_bg = "#E3E6E8", "#7A858D", "#7A858D", "#EEF0F2"
        cards.append(
            _clean_html(
                f"""
                <div style="position:relative; z-index:1; flex:1 1 0; min-width:0;
                            background:{bg}; border:1px solid {border}; border-radius:14px; padding:12px;
                            box-shadow:0 8px 20px rgba(15,27,38,0.05);">
                  <div style="display:flex; align-items:center; justify-content:space-between; gap:6px;">
                    <span style="flex:0 0 26px; height:26px; border-radius:50%; background:{circle_bg};
                                 color:{circle_fg}; font-size:12px; font-weight:700; display:flex;
                                 align-items:center; justify-content:center;">{i}</span>
                    <span style="background:{badge_bg}; color:{text_fg}; border-radius:999px;
                                 padding:3px 8px; font-size:11px; font-weight:700;
                                 white-space:nowrap;">{badge}</span>
                  </div>
                  <div style="margin-top:8px; font-size:10px; letter-spacing:0.08em;
                              text-transform:uppercase; font-weight:700; color:{text_fg};
                              opacity:0.75;">{status}</div>
                  <div style="margin-top:4px; font-size:12px; font-weight:700; line-height:1.35;
                              color:{text_fg};">Step {i}: {label}</div>
                </div>
                """
            )
        )
    line_pct = (
        75.0
        if step4_done
        else (0.0 if len(STEPS) <= 1 else (step - 1) / (len(STEPS) - 1) * 75)
    )
    st.markdown(
        _clean_html(
            f"""
            <div style="margin-top:4px; padding:2px 0 12px 0;">
              <div style="position:relative;">
                <div style="position:absolute; top:25px; left:12.5%; right:12.5%; height:2px;
                            background:#E3E6E8; z-index:0;"></div>
                <div style="position:absolute; top:25px; left:12.5%; height:2px;
                            width:{line_pct:.1f}%; background:#500C6B; z-index:0;"></div>
                <div style="display:flex; gap:10px; align-items:stretch;">
                  {''.join(cards)}
                </div>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def _step2_complete() -> bool:
    """Step 2 is done once a plan is built or the user explicitly skips care cues."""
    return (
        bool(st.session_state.get("mvp_care_plan"))
        or bool(st.session_state.get("mvp_plan"))
        or bool(st.session_state.get("mvp_step2_ack"))
    )


def _step3_complete() -> bool:
    """Step 3 is done once Insta Talk has produced an assistant response."""
    return any(
        str(msg.get("role")) == "assistant"
        for msg in st.session_state.get("mvp_chat", [])
        if isinstance(msg, dict)
    )


def _nav_buttons() -> None:
    step = int(st.session_state.mvp_step)
    c1, c2, c3 = st.columns([1, 1, 6])
    with c1:
        if st.button("Back", disabled=step <= 1, width="stretch", type="tertiary"):
            st.session_state.mvp_step = max(1, step - 1)
            st.rerun()
    with c2:
        next_clicked = st.button("Next", disabled=step >= len(STEPS), width="stretch", type="primary")
    if next_clicked:
        if step == 1 and not st.session_state.get("mvp_profile"):
            with c3:
                st.warning("Save home details in Step 1 before continuing.")
        elif step == 2 and not _step2_complete():
            with c3:
                st.warning("Build a guided or own care plan in Step 2 before continuing.")
        elif step == 3 and not _step3_complete():
            with c3:
                st.warning("Complete an Insta Talk turn in Step 3 before continuing.")
        else:
            st.session_state.mvp_step = min(len(STEPS), step + 1)
            st.rerun()


def _clear_home_intake_outputs() -> None:
    """Clear Step 1 details and all downstream session outputs."""
    st.session_state.mvp_profile = {}
    st.session_state.mvp_history = {}
    st.session_state.mvp_profile_version = int(st.session_state.mvp_profile_version) + 1
    st.session_state.mvp_history_version = int(st.session_state.mvp_history_version) + 1
    st.session_state.mvp_plan = []
    st.session_state.mvp_plan_summary = ""
    st.session_state.mvp_continuity_review_notice = ""
    st.session_state.mvp_care_plan = None
    st.session_state.mvp_review_cues = []
    st.session_state.mvp_review_summary = ""
    st.session_state.mvp_continuity = None
    st.session_state.mvp_reflection = None
    st.session_state.mvp_reflection_text = ""
    st.session_state.mvp_feedback = {}
    st.session_state.mvp_feedback_notice = False
    st.session_state.mvp_intake_edit = False


def _reset_home_intake_state() -> None:
    """Clear the combined Step 1 form and its downstream session outputs."""
    _clear_home_intake_outputs()
    st.rerun()


def _back_to_step1() -> None:
    """Start a fresh Step 1 session from the completed Step 4 page."""
    st.session_state.mvp_step = 1
    _clear_home_intake_outputs()


def _render_profile() -> dict:
    """Collect profile and household history in one combined Step 1 form."""
    st.markdown('<h3 style="color:#500C6B;">Step 1: Tell me about your home</h3>', unsafe_allow_html=True)
    st.markdown(
        '<div style="background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; '
        'border-radius:10px; padding:12px 14px; font-size:14px; line-height:1.5; margin-bottom:12px;">'
        "We don't ask for personal details. No name, phone, address, flat number, or booking screenshots. "
        "Complete both sections once, then use Save."
        "</div>",
        unsafe_allow_html=True,
    )

    @st.fragment
    def _home_intake_form():
        saved_profile = dict(st.session_state.get("mvp_profile", {}))
        saved_history = dict(st.session_state.get("mvp_history", {}))
        profile_version = int(st.session_state.mvp_profile_version)
        history_version = int(st.session_state.mvp_history_version)
        history_labels = _numbered_history_labels(len(mvp.PROFILE_QUESTIONS) + 1)

        def _timing_index(key: str) -> int:
            value = str(saved_history.get(key, "Not sure") or "Not sure")
            return mvp.HISTORY_TIMING_OPTIONS.index(value) if value in mvp.HISTORY_TIMING_OPTIONS else 0

        profile: dict[str, Any] = {}
        history: dict[str, Any] = {}

        with st.form("home_intake_form", clear_on_submit=False):
            st.markdown('<h3 style="color:#500C6B;">01 - About your home</h3>', unsafe_allow_html=True)
            st.caption("Broad context only. This helps the plan avoid guesses about your space and habits.")
            profile_cols = st.columns(2)
            # Apply #500C6B text color to form element labels (no <span> tags in main page)
            st.markdown(
                """
                <style>
                /* Try to color profile question labels */
                .stSelectbox label,
                .stMultiSelect label,
                .stForm label {
                    color: #500C6B !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            for idx, q in enumerate(mvp.PROFILE_QUESTIONS, start=1):
                qid = q["id"]
                opts = q["options"]
                default = saved_profile.get(qid)
                widget_key = f"prof_{qid}_{profile_version}"
                label = f"{idx}. {q['question']}"
                with profile_cols[(idx - 1) % 2]:
                    if q["type"] == "single":
                        selected = opts.index(default) if default in opts else 0
                        profile[qid] = st.selectbox(label, opts, index=selected, key=widget_key)
                    else:
                        default_list = default if isinstance(default, list) else []
                        profile[qid] = st.multiselect(
                            label,
                            opts,
                            default=[d for d in default_list if d in opts],
                            key=widget_key,
                        )
            st.markdown("---")  # Line after 7th question
            st.markdown('<h3 style="color:#500C6B;">02 - Household service history</h3>', unsafe_allow_html=True)
            st.caption("Relative timing only. Leave as 'Not sure' if you do not remember.")

            history_cols = st.columns(2)
            with history_cols[0]:
                history["last_ac_service"] = st.selectbox(
                    history_labels["last_ac_service"],
                    mvp.HISTORY_TIMING_OPTIONS,
                    index=_timing_index("last_ac_service"),
                    key=f"hist_ac_{history_version}",
                )
                history["last_deep_clean"] = st.selectbox(
                    history_labels["last_deep_clean"],
                    mvp.HISTORY_TIMING_OPTIONS,
                    index=_timing_index("last_deep_clean"),
                    key=f"hist_deep_{history_version}",
                )
            with history_cols[1]:
                history["last_pest_control"] = st.selectbox(
                    history_labels["last_pest_control"],
                    mvp.HISTORY_TIMING_OPTIONS,
                    index=_timing_index("last_pest_control"),
                    key=f"hist_pest_{history_version}",
                )
                history["last_plumbing_check"] = st.selectbox(
                    history_labels["last_plumbing_check"],
                    mvp.HISTORY_TIMING_OPTIONS,
                    index=_timing_index("last_plumbing_check"),
                    key=f"hist_plumb_{history_version}",
                )

            issue_col, upcoming_col = st.columns(2)
            with issue_col:
                issue_default = str(saved_history.get("plumbing_issue", "None") or "None")
                history["plumbing_issue"] = st.selectbox(
                    history_labels["plumbing_issue"],
                    mvp.PLUMBING_ISSUE_OPTIONS,
                    index=mvp.PLUMBING_ISSUE_OPTIONS.index(issue_default)
                    if issue_default in mvp.PLUMBING_ISSUE_OPTIONS else 0,
                    key=f"hist_issue_{history_version}",
                )
            with upcoming_col:
                history["upcoming_need"] = st.text_input(
                    history_labels["upcoming_need"],
                    value=str(saved_history.get("upcoming_need", "") or ""),
                    placeholder="e.g., Bathroom cleaning",
                    key=f"hist_upcoming_{history_version}",
                )

            saved_no_need = [str(x) for x in saved_history.get("no_need_now", []) if str(x) in mvp.NO_NEED_OPTIONS]
            history["no_need_now"] = st.multiselect(
                history_labels["no_need_now"],
                mvp.NO_NEED_OPTIONS,
                default=saved_no_need,
                key=f"hist_no_need_{history_version}",
            )

            # Gap after 14th question
            st.markdown("---")
            save_col, reset_col, _ = st.columns([1, 1, 4])
            with save_col:
                save_all = st.form_submit_button("Save home details", type="primary", width="stretch", wrap=True)
            with reset_col:
                reset_all = st.form_submit_button("Reset", width="stretch", wrap=True)

        if save_all:
            history["upcoming_need"] = str(history.get("upcoming_need", "") or "").strip()
            st.session_state.mvp_profile = profile
            st.session_state.mvp_history = history
            st.session_state.mvp_plan = []
            st.session_state.mvp_plan_summary = ""
            st.session_state.mvp_continuity_review_notice = ""
            st.session_state.mvp_care_plan = None
            st.session_state.mvp_review_cues = []
            st.session_state.mvp_review_summary = ""
            st.session_state.mvp_continuity = None
            st.success("Home details saved. Step 2 is ready.")
        if reset_all:
            _reset_home_intake_state()

        current_profile = st.session_state.get("mvp_profile", {})
        current_history = st.session_state.get("mvp_history", {})
        if current_profile or current_history:
            snapshot_rows: list[dict[str, str]] = []
            for idx, q in enumerate(mvp.PROFILE_QUESTIONS, start=1):
                value = current_profile.get(q["id"], "")
                snapshot_rows.append({
                    "Section": "Profile",
                    "Field": f"{idx}. {q['question']}",
                    "Value": ", ".join(map(str, value)) if isinstance(value, list) else str(value or "Not provided"),
                })
            for key, _ in HISTORY_FIELDS:
                value = current_history.get(key, "")
                snapshot_rows.append({
                    "Section": "Household",
                    "Field": history_labels[key],
                    "Value": ", ".join(map(str, value)) if isinstance(value, list) else str(value or "Not provided"),
                })
            display_rows = [
                {"S. No.": serial, **row} for serial, row in enumerate(snapshot_rows, start=1)
            ]
            columns = ("S. No.", "Section", "Field", "Value")
            snapshot_df = pd.DataFrame(display_rows, columns=columns)
            with st.expander("Saved home snapshot for the session", expanded=True):
                header_html = "".join(
                    f'<th style="background:#EBDFF0; color:#500C6B; font-weight:700; '
                    f'text-align:left; padding:8px 10px; font-size:13px;">{col}</th>'
                    for col in columns
                )
                body_html = "".join(
                    "<tr>"
                    + "".join(
                        f'<td style="padding:8px 10px; border-bottom:1px solid #E6D9EA; '
                        f'color:#500C6B; font-size:13px; text-align:{"center" if col == "S. No." else "left"};">'
                        f'{html.escape(str(row[col]))}</td>'
                        for col in columns
                    )
                    + "</tr>"
                    for row in display_rows
                )
                st.markdown(
                    f'<table style="width:100%; border-collapse:collapse;">'
                    f"<thead><tr>{header_html}</tr></thead><tbody>{body_html}</tbody></table>",
                    unsafe_allow_html=True,
                )
                with st.container(horizontal=True, gap="small"):
                    with st.container(width="content", key="home_xlsx_left"):
                        snapshot_xlsx_downloaded = st.download_button(
                            "Download home snapshot (XLSX)",
                            data=_styled_home_snapshot_xlsx_bytes(snapshot_df),
                            file_name=f"home_snapshot_{date.today().isoformat()}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            type="primary",
                            key="home_snapshot_xlsx",
                        )
                    with st.container(width="content", key="home_csv_left"):
                        snapshot_downloaded = st.download_button(
                            "Download home snapshot (CSV)",
                            data=snapshot_df.to_csv(index=False).encode("utf-8"),
                            file_name=f"home_snapshot_{date.today().isoformat()}.csv",
                            mime="text/csv",
                            type="primary",
                            key="home_snapshot_csv",
                        )
                with st.container(key="home_download_message"):
                    home_download_message = st.empty()
                if snapshot_xlsx_downloaded:
                    home_download_message.success("Home snapshot (XLSX) is downloaded.")
                if snapshot_downloaded:
                    home_download_message.success("Home snapshot (CSV) is downloaded.")


    _home_intake_form()
    return st.session_state.get("mvp_profile", {})


def _tinted_note(text: str) -> str:
    """Render a light-purple, dark-purple note used for guidance text."""
    return (
        '<div style="background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; '
        'border-radius:10px; padding:12px 14px; font-size:14px; line-height:1.5;">'
        f'{html.escape(str(text))}</div>'
    )


def _vertical_space(px: int = 16) -> None:
    """Add a small vertical gap between adjacent content blocks."""
    st.markdown(f'<div style="height:{px}px;"></div>', unsafe_allow_html=True)


def _care_pdf_markdown(care: dict) -> str:
    """Render the full on-screen care plan as a structured PDF document."""
    lines = [
        f"Date and Time: {datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime('%d %B %Y, %H:%M')}",
        "",
        f"# Your Next-Cycle Care Plan: {care.get('category', 'your home')}",
        "",
        "## 1. 90-day Plan",
        "",
        "### Watch for",
    ]
    watch = list(care.get("watch_for", [])) or ["Use your own notes for this service."]
    lines.extend(f"{i}.) {item}" for i, item in enumerate(watch, 1))
    lines.extend(["", "### Note down"])
    note = list(care.get("note_down", [])) or ["Use your own notes for this service."]
    lines.extend(f"{i}.) {item}" for i, item in enumerate(note, 1))
    lines.extend(["", "### Review around this time"])
    review = list(care.get("review", []))
    if review:
        lines.extend(
            f"{i}.) {row.get('need', '')}: about {row.get('days', 0)} day(s) - "
            f"{row.get('basis', '') or 'public timing guidance'}"
            for i, row in enumerate(review, 1)
        )
    else:
        lines.append("Use your own notes; no public timing cue is available.")
    lines.extend(["", "## 2. Need Cues"])
    cues = list(care.get("need_cues", []))
    if cues:
        lines.extend(
            f"{i}.) {cue.get('signal', '')} - check {cue.get('category', '')} "
            f"(confidence {float(cue.get('confidence', 0)):.2f}) - {cue.get('basis', 'Public guidance')}"
            for i, cue in enumerate(cues, 1)
        )
    else:
        lines.append("No public cue is available for this service. Use your own notes.")
    lines.extend(["", "## 3. Category Awareness"])
    guide = {row["category"]: row for row in mvp.category_guide()}
    for category in care.get("adjacent_categories", []):
        row = guide.get(category, {})
        lines.extend([
            "",
            f"### {category}",
            f"Covers: {row.get('covers', 'Public guidance')}",
            f"Consider when: {row.get('consider_when', 'Your own observation')}",
        ])
    lines.extend(["", "Category information only. No provider names or availability are shown."])
    lines.extend(["", "## 4. Decision Confidence"])
    questions = list(care.get("decision_questions", [])) or ["What would help you decide calmly?"]
    lines.extend(f"{i}.) {question}" for i, question in enumerate(questions, 1))
    lines.extend(["", "## 5. Route Choice"])
    for item in care.get("route_guide", []):
        lines.extend([
            "",
            f"### {item['route']}",
            f"Fits: {item.get('fits', '')}",
            f"Caution: {item.get('caution', '')}",
        ])
    lines.extend(["", "Decide what fits you. Nothing here contacts anyone."])
    lines.extend(["", "## 6. Why This Guidance?", "", "### Why this guidance:"])
    why_text = str(care.get("why", ""))
    if why_text.lower().startswith("why this guidance:"):
        why_text = why_text.split(":", 1)[1].strip()
    sentences = why_text.split(". ")
    lines.extend(f"{part}." for part in sentences[:-1] if part)
    if sentences[-1]:
        lines.append(sentences[-1])
    lines.extend(["", "", "", "", "", "", "From Urban Company,", "Insta Talk (Next-Cycle Care Plan)"])
    return "\n".join(lines)


def _own_plan_pdf_markdown(plan: list[dict]) -> str:
    """Render the displayed planning cues as a standalone PDF document."""
    lines = [
        f"Date and Time: {datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime('%d %B %Y, %H:%M')}",
        "",
        "# Your Own Care Plan: Planning Cues",
        "",
        "## 1. Planning cues",
        "",
    ]
    if not plan:
        lines.append("No planning cues yet.")
    for i, item in enumerate(plan, 1):
        lines.extend([
            f"**{i}.) {item.get('need', 'Cue')}**",
            f"Status: {item.get('status', 'Unclear')}",
        ])
        if item.get("due_in_days") is not None:
            lines.append(f"When: about {int(item['due_in_days'])} day(s) from today")
        lines.append(f"Why: {item.get('why', '')}")
        lines.append(f"Basis: {item.get('basis', '')}")
        if item.get("source_url"):
            lines.append(f"Public source: {item['source_url']}")
        lines.append("")
    lines.extend([
        "Planning cues only. No service is required by this plan.",
        "",
        "",
        "",
        "",
        "",
        "From Urban Company,",
        "Insta Talk (Own Care Plan)",
    ])
    return "\n".join(lines)


def _html_table(
    df: pd.DataFrame,
    height: int | None = None,
    border_color: str = "#E6D9EA",
    bold_first: bool = False,
    body_color: str | None = None,
) -> None:
    """Render a DataFrame as an HTML table with a guaranteed #EBDFF0 header row."""
    if df is None or (hasattr(df, "empty") and df.empty):
        st.info("No rows to display.")
        return
    cols = [str(c) for c in df.columns]
    wrap_style = (
        f"max-height: {height}px; overflow: auto; border: 1px solid #E6D9EA; border-radius: 8px;"
        if height
        else "border: 1px solid #E6D9EA; border-radius: 8px;"
    )
    html_table = f'<div style="{wrap_style}"><table style="width:100%; border-collapse:collapse; font-size:0.85rem; border:1px solid {border_color};">'
    html_table += "<thead><tr>"
    for c in cols:
        esc = html.escape(c)
        html_table += (
            f'<th style="background-color:#EBDFF0; color:#500C6B; padding:8px 10px; '
            f'text-align:left; border-bottom:1px solid {border_color}; position:sticky; top:0; '
            f'white-space:nowrap; font-weight:600;">{esc}</th>'
        )
    html_table += "</tr></thead><tbody>"
    for _, row in df.iterrows():
        html_table += "<tr>"
        for idx, c in enumerate(cols):
            val = row[c]
            if isinstance(val, float) and pd.isna(val):
                val = ""
            elif val is None:
                val = ""
            else:
                val = str(val)
            val = html.escape(val)
            bold = "font-weight:700;" if (bold_first and idx == 0) else ""
            color = f"color:{body_color};" if body_color else ""
            html_table += f'<td style="padding:6px 10px; border-bottom:1px solid #F1E4F5; {bold}{color}">{val}</td>'
        html_table += "</tr>"
    html_table += "</tbody></table></div>"
    st.markdown(html_table, unsafe_allow_html=True)


def _build_xlsx(df: pd.DataFrame, sheet_title: str = "Data") -> bytes:
    """Build a simple XLSX file from a DataFrame."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title[:31]
    header_fill = PatternFill("solid", fgColor="EBDFF0")
    data_fill = PatternFill("solid", fgColor="EBDFF0")
    header_font = Font(color="500C6B", bold=True)
    border = Border(
        left=Side(style="thin", color="500C6B"),
        right=Side(style="thin", color="500C6B"),
        top=Side(style="thin", color="500C6B"),
        bottom=Side(style="thin", color="500C6B"),
    )
    for col_idx, col in enumerate(df.columns, start=1):
        cell = ws.cell(row=1, column=col_idx, value=str(col))
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        cell.border = border
    for row_idx, row in enumerate(df.itertuples(index=False), start=2):
        for col_idx, val in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value="" if pd.isna(val) else val)
            cell.fill = data_fill
            cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            cell.border = border
            col_name = str(df.columns[col_idx - 1])
            cell.font = Font(color="500C6B", bold=(col_name == "S.No."))
    for col in ws.columns:
        max_len = max((len(str(c.value)) for c in col if c.value), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 2, 12), 40)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _render_plan_details(
    plan: list[dict],
    profile: dict,
    history: dict,
    summary_key: str = "mvp_plan_summary",
) -> None:
    """Render planning cues and the grounded summary for one cue list."""
    plan = list(plan or [])
    # Color confidence metric with #500C6B
    st.markdown(
        """
        <style>
        [data-testid="stMetricLabel"] { color: #500C6B !important; }
        [data-testid="stMetricValue"] { color: #500C6B !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<span style="color:#500C6B;"><b>Planning cues</b></span>', unsafe_allow_html=True)
    for item in plan:
        conf = float(item.get("confidence", 0))
        conf_label = "High" if conf >= 0.75 else ("Medium" if conf >= 0.5 else "Low")
        status = str(item.get("status", "Unclear"))
        with st.container(border=True):
            head_left, head_right = st.columns([4, 1])
            with head_left:
                st.markdown(f'<span style="color:#500C6B;"><b>{item.get("need", "Cue")}</b></span>', unsafe_allow_html=True)
                st.markdown(f'<span style="color:#500C6B; font-size:12px;">Status: {status} · Evidence: {item.get("evidence", "not stated")}</span>', unsafe_allow_html=True)
            with head_right:
                st.metric("Confidence", f"{conf:.2f}")
            if item.get("due_in_days") is not None:
                st.markdown(f'<span style="color:#500C6B;"><b>When:</b> about {int(item["due_in_days"])} day(s) from today</span>', unsafe_allow_html=True)
            st.markdown(f'<span style="color:#500C6B;"><b>Why:</b> {item.get("why", "")}</span>', unsafe_allow_html=True)
            st.markdown(f'<span style="color:#500C6B;"><b>Basis:</b> {item.get("basis", "")}</span>', unsafe_allow_html=True)
            src = item.get("source_url", "")
            if src:
                st.markdown(f'<span style="color:#500C6B;"><b>Public source:</b> <a href="{src}" style="color:#500C6B;">{src}</a></span>', unsafe_allow_html=True)
            if status == "Not needed":
                st.success("You marked this as not needed. No action is suggested.")
            elif status == "Needs more detail":
                st.warning("Add more detail if you want a specific timing cue.")
            else:
                st.markdown('<span style="color:#500C6B; font-size:12px;">Planning cue only · not a service requirement.</span>', unsafe_allow_html=True)

    st.divider()
    st.markdown('<span style="color:#500C6B;"><b>Plain-language summary</b></span>', unsafe_allow_html=True)
    with st.container(horizontal=True, gap="small"):
        generate_clicked = st.button(
            "Generate grounded summary",
            type="primary",
            key=f"generate_summary_{summary_key}",
            width="content",
        )
        st.button(
            "Clear generate grounded summary",
            key=f"clear_summary_{summary_key}",
            on_click=_clear_grounded_summary,
            args=(summary_key,),
            width="content",
        )
    if generate_clicked:
        summary = mvp.summarise_plan(
            profile,
            history,
            plan,
            llm=None,
        )
        st.session_state[summary_key] = summary
        mvp.log_tool_trace({
            "ts": datetime.now(timezone.utc).isoformat(),
            "session_hash": st.session_state.mvp_session_hash,
            "turn": 0,
            "chosen_tool": "summarise_plan",
            "reason": "User requested grounded summary of household plan",
            "user_input_length": len(summary),
            "route": "PLAN",
            "confidence": 1.0,
        })
    st.markdown(
        """
        <style>
        [class*="st-key-grounded_summary_"] div[data-testid="stExpander"] details summary p,
        [class*="st-key-grounded_summary_"] div[data-testid="stExpander"] details summary span,
        [class*="st-key-understand_categories_"] div[data-testid="stExpander"] details summary p,
        [class*="st-key-understand_categories_"] div[data-testid="stExpander"] details summary span {
            color: white !important;
        }
        [class*="st-key-grounded_summary_"] div[data-testid="stExpander"] details summary,
        [class*="st-key-understand_categories_"] div[data-testid="stExpander"] details summary {
            background-color: #500C6B !important;
            border-radius: 4px;
        }
        [class*="st-key-grounded_summary_"] div[data-testid="stExpander"] details summary svg,
        [class*="st-key-understand_categories_"] div[data-testid="stExpander"] details summary svg {
            fill: white !important;
            color: white !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.get(summary_key):
        with st.expander(
            "Grounded summary",
            expanded=True,
            key=f"grounded_summary_{summary_key}",
        ):
            st.markdown(
                f'<div style="color:#500C6B;">{st.session_state[summary_key]}</div>',
                unsafe_allow_html=True,
            )
    else:
        hint_key = f"plain_summary_hint_{summary_key}"
        st.markdown(
            f"""
            <style>
            .stTabs [class*="st-key-{hint_key}"] [data-testid="stMarkdownContainer"] p,
            .stTabs [class*="st-key-{hint_key}"] [data-testid="stMarkdownContainer"] span,
            [class*="st-key-{hint_key}"] [data-testid="stMarkdownContainer"] p,
            [class*="st-key-{hint_key}"] [data-testid="stMarkdownContainer"] span {{
                color:#52606A !important;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
        with st.container(key=hint_key):
            st.markdown(
                '<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:14px;line-height:1.5;margin:0 0 0.25rem 0;">Generate a short summary grounded only in the items above.</p>',
                unsafe_allow_html=True,
            )
    _vertical_space()

    with st.expander("Understand service categories", key=f"understand_categories_{summary_key}"):
        guide_df = pd.DataFrame(mvp.category_guide())
        guide_df.insert(0, "S.No.", range(1, len(guide_df) + 1))
        _html_table(guide_df, bold_first=True, body_color="#500C6B")
        st.write("")
        xlsx_bytes = _build_xlsx(guide_df, sheet_title="Service categories")
        csv_bytes = guide_df.to_csv(index=False).encode("utf-8-sig")
        xlsx_key = f"svc_xlsx_{summary_key}"
        csv_key = f"svc_csv_{summary_key}"
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download service categories (XLSX)",
                data=xlsx_bytes,
                file_name="service_categories.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key=f"dl_svc_xlsx_{summary_key}",
                width="content",
            ):
                st.session_state[xlsx_key] = True
                st.session_state[csv_key] = False
            if st.download_button(
                "Download service categories (CSV)",
                data=csv_bytes,
                file_name="service_categories.csv",
                mime="text/csv",
                type="primary",
                key=f"dl_svc_csv_{summary_key}",
                width="content",
            ):
                st.session_state[csv_key] = True
                st.session_state[xlsx_key] = False
        st.markdown(
            f"""
            <style>
            [class*="st-key-svc_dl_msg_{summary_key}"] [data-testid="stAlert"] p {{
                color: #2E7D32 !important;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
        with st.container(key=f"svc_dl_msg_{summary_key}"):
            svc_download_message = st.empty()
            if st.session_state.get(xlsx_key):
                svc_download_message.success("Service categories (XLSX) is downloaded.")
            elif st.session_state.get(csv_key):
                svc_download_message.success("Service categories (CSV) is downloaded.")


def _render_care_plan(care: dict, profile: dict, history: dict) -> None:
    """Render the care plan display inside the guided intake expander."""
    if care:
        # Discovery Engine Q-card style
        st.markdown(
            """
            <style>
            .dq-card { border:1px solid #E6D9EA; border-radius:12px; padding:14px 16px; background:#FFFFFF; margin:8px 0; }
            .dq-top { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; margin-bottom:12px; }
            .dq-pill { display:inline-flex; align-items:center; gap:6px; border-radius:999px; padding:4px 10px; font-size:0.74rem; font-weight:700; }
            .dq-dot { width:7px; height:7px; border-radius:50%; display:inline-block; }
            .dq-meta { font-size:0.78rem; color:#6B7A83; }
            .dq-meta strong { color:#500C6B; }
            .dq-kicker { font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; font-weight:700; margin-bottom:4px; color:#500C6B; }
            .dq-copy { font-size:0.85rem; line-height:1.5; color:#500C6B; }
            .dq-panel { border-radius:8px; padding:10px 12px; background:#FAF6FC; border:1px solid #EFE3F3; margin-top:8px; }
            /* Care plan tabs & content - #500C6B */
            .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p { color:#500C6B !important; }
            .stTabs [data-baseweb="tab"] { color:#500C6B !important; }
            .stTabs [data-testid="stMarkdownContainer"] p, 
            .stTabs [data-testid="stMarkdownContainer"] li,
            .stTabs [data-testid="stMarkdownContainer"] span,
            .stTabs [data-testid="stMarkdownContainer"] strong { color:#500C6B; }
            .stTabs .stCaption, .stTabs [data-testid="stCaptionContainer"] { color:#500C6B; }
            .stTabs [data-testid="stMarkdownContainer"] p[style*="52606A"],
            .stTabs [data-testid="stMarkdownContainer"] span[style*="52606A"],
            .stTabs [data-testid="stMarkdownContainer"] li[style*="52606A"] {
                color:#52606A !important;
                -webkit-text-fill-color:#52606A !important;
            }
            /* Primary buttons white text */
            button[kind="primary"] { color: white !important; }
            button[kind="primary"] p, button[kind="primary"] span, button[kind="primary"] div { color: white !important; }
            .stTabs button[kind="primary"] [data-testid="stMarkdownContainer"] p,
            .stTabs button[kind="primary"] [data-testid="stMarkdownContainer"] span,
            .stTabs button[kind="primary"] [data-testid="stMarkdownContainer"] strong { color: white !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )
        category = care.get("category", "Care plan")
        intake = care.get("intake", {}) or {}
        timing = intake.get("timing", "Routine")
        change = intake.get("change") or "no extra detail"
        confidence = float(care.get("confidence", 0))
        st.markdown(
            f"""
            <div class="dq-card">
              <div class="dq-top">
                <span class="dq-pill" style="background:#F3E8F7; color:#500C6B;">
                  <span class="dq-dot" style="background:#500C6B;"></span>
                  Guided care plan
                </span>
                <span class="dq-meta"><strong>Confidence:</strong> {confidence:.2f} &nbsp;&nbsp; <strong>Timing:</strong> {timing}</span>
              </div>
              <div class="dq-panel">
                <div class="dq-kicker">What the plan shows</div>
                <div class="dq-copy"><strong>Care plan for {category}</strong><br>
                Built from your answers: {timing} \u00b7 {change}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if care.get("intake_paused"):
            st.warning(insta_talk.guard(str(care.get("reason", ""))))
        care_tabs = st.tabs([
            "90-day plan",
            "Need cues",
            "Category awareness",
            "Decision confidence",
            "Route choice",
            "Why this guidance?",
        ])
        with care_tabs[0]:
            watch_col, note_col, review_col = st.columns(3)
            with watch_col:
                st.markdown("**Watch for**")
                for item in care.get("watch_for", []):
                    st.markdown(f"- {item}")
            with note_col:
                st.markdown("**Note down**")
                for item in care.get("note_down", []):
                    st.markdown(f"- {item}")
            with review_col:
                st.markdown("**Review around this time**")
                if care.get("review"):
                    for idx, item in enumerate(care["review"]):
                        badge = insta_talk.coverage_badge(
                            item.get("match_strength", ""), item.get("freshness", ""), item.get("source_url", "")
                        )
                        st.markdown(
                            f"- **{item['need']}**: about {item['days']} day(s) "
                            f"{_coverage_html(badge)}",
                            unsafe_allow_html=True,
                        )
                        _bn_key = f"badge_note_{idx}"
                        st.markdown(
                            f"""
                            <style>
                            .stTabs [class*="st-key-{_bn_key}"] [data-testid="stMarkdownContainer"] p,
                            .stTabs [class*="st-key-{_bn_key}"] [data-testid="stMarkdownContainer"] span,
                            .stTabs [class*="st-key-{_bn_key}"] [data-testid="stCaptionContainer"] *,
                            .stTabs [class*="st-key-{_bn_key}"] * {{
                                color:#52606A !important;
                                -webkit-text-fill-color:#52606A !important;
                            }}
                            </style>
                            """,
                            unsafe_allow_html=True,
                        )
                        with st.container(key=_bn_key):
                            st.markdown(
                                f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.25rem 0;">{badge["note"]} &middot; {item.get("basis", "Public timing guidance")}</p>',
                                unsafe_allow_html=True,
                            )
                else:
                    st.markdown('<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.25rem 0;">Use your own notes; no public timing cue is available.</p>', unsafe_allow_html=True)
            note_key = "review_windows_note_care_plan"
            st.markdown(
                f"""
                <style>
                .stTabs [class*="st-key-{note_key}"] [data-testid="stMarkdownContainer"] p,
                [class*="st-key-{note_key}"] [data-testid="stMarkdownContainer"] p {{
                    color:#52606A !important;
                    -webkit-text-fill-color:#52606A !important;
                }}
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key=note_key):
                st.markdown(
                    '<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:14px;line-height:1.5;margin:0 0 0.25rem 0;">'
                    'Review windows are prompts to check your own situation, not service requirements.</p>',
                    unsafe_allow_html=True,
                )
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            add_cue_clicked = False
            if care.get("plan_item"):
                with st.container(horizontal=True, gap="small"):
                    add_cue_clicked = st.button(
                        "Add first review cue below",
                        key="care_add_plan",
                        type="primary",
                        width="content",
                    )
                    st.button(
                        "Clear first review cue below",
                        key="care_clear_plan",
                        on_click=_clear_first_review_cue,
                        width="content",
                    )
            if add_cue_clicked:
                cues = list(st.session_state.get("mvp_review_cues", []))
                cues.append(dict(care["plan_item"]))
                st.session_state.mvp_review_cues = cues
                st.session_state.mvp_review_summary = ""
            if st.session_state.get("mvp_review_cues"):
                st.markdown(
                    """
                    <style>
                    /* Expander headers in white for specific sections */
                    .st-key-first_review_cue_container div[data-testid="stExpander"] details summary p,
                    .st-key-first_review_cue_container div[data-testid="stExpander"] summary span {
                        color: white !important;
                    }
                    .st-key-first_review_cue_container div[data-testid="stExpander"] details summary {
                        background-color: #500C6B !important;
                        border-radius: 4px;
                    }
                    .st-key-first_review_cue_container div[data-testid="stExpander"] details summary svg {
                        fill: white !important;
                        color: white !important;
                    }
                    </style>
                    """,
                    unsafe_allow_html=True,
                )
                with st.container(key="first_review_cue_container"):
                    with st.expander("First review cue", expanded=True):
                        if add_cue_clicked:
                            st.markdown(
                                '<div style="background:#D4EDDA; color:#155724; border:1px solid #C3E6CB; '
                                'border-radius:4px; padding:8px 12px; font-size:14px;">Private cue added below.</div>',
                                unsafe_allow_html=True,
                            )
                        _render_plan_details(
                            st.session_state.mvp_review_cues,
                            profile,
                            history,
                            summary_key="mvp_review_summary",
                        )
                st.divider()
            pdf_col, _gap, none_col, note_col, _pdf_spacer = st.columns([0.313, 0.01, 0.18, 0.42, 0.077])
            with pdf_col:
                care_pdf_downloaded = st.download_button(
                    "Download Next-cycle care plan (PDF)",
                    data=export.md_to_pdf_bytes(_care_pdf_markdown(care)),
                    file_name="next_cycle_care_plan.pdf",
                    mime="application/pdf",
                    type="primary",
                    width="content",
                )
            no_need_clicked = False
            with none_col:
                if st.button("No need right now", key="care_no_need", width="content"):
                    st.session_state.mvp_care_plan = None
                    st.session_state.mvp_review_cues = []
                    st.session_state.mvp_review_summary = ""
                    st.session_state.mvp_step2_ack = True
                    no_need_clicked = True
            with note_col:
                if no_need_clicked:
                    st.markdown(
                        '<div style="background:#E8F5E9; color:#1B5E20; border:1px solid #C8E6C9; '
                        'border-radius:8px; padding:6px 12px; font-size:14px; line-height:1.2; '
                        'white-space:nowrap; width:max-content; max-width:100%;">Nothing added. You can return if that changes.</div>',
                        unsafe_allow_html=True,
                    )
            st.markdown(
                """
                <style>
                [class*="st-key-care_pdf_dl_msg"] [data-testid="stAlert"] p {
                    color: #2E7D32 !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key="care_pdf_dl_msg"):
                if care_pdf_downloaded:
                    st.success("Next-cycle care plan (PDF) is downloaded.")
        with care_tabs[1]:
            if care.get("need_cues"):
                for _ci, cue in enumerate(care["need_cues"]):
                    badge = insta_talk.coverage_badge(
                        cue.get("match_strength", care.get("match_strength", "")),
                        cue.get("freshness", care.get("freshness", "")),
                        cue.get("source_url", ""),
                    )
                    st.markdown(
                        f"- **{cue['signal']}** - check {cue['category']} "
                        f"(confidence {float(cue['confidence']):.2f}) {_coverage_html(badge)}",
                        unsafe_allow_html=True,
                    )
                    _cue_note_key = f"need_cue_note_{_ci}"
                    st.markdown(
                        f"""
                        <style>
                        .stTabs [class*="st-key-{_cue_note_key}"] [data-testid="stMarkdownContainer"] p,
                        .stTabs [class*="st-key-{_cue_note_key}"] * {{
                            color:#52606A !important;
                            -webkit-text-fill-color:#52606A !important;
                        }}
                        </style>
                        """,
                        unsafe_allow_html=True,
                    )
                    with st.container(key=_cue_note_key):
                        st.markdown(
                            f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.25rem 0;">{badge["note"]} &middot; {cue.get("basis", "Public guidance")}</p>',
                            unsafe_allow_html=True,
                        )
            else:
                st.markdown(
                    '<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.25rem 0;">No public cue is available for this service. Use your own notes.</p>',
                    unsafe_allow_html=True,
                )
        with care_tabs[2]:
            for category in care.get("adjacent_categories", []):
                row = next((x for x in mvp.category_guide() if x["category"] == category), {})
                _ck = f"care_cat_{category}".replace(" ", "_").replace("/", "_")
                st.markdown(
                    f"""
                    <style>
                    .stTabs [class*="st-key-{_ck}"] [data-testid="stMarkdownContainer"] p,
                    [class*="st-key-{_ck}"] [data-testid="stMarkdownContainer"] p {{ color:#52606A !important; }}
                    </style>
                    """,
                    unsafe_allow_html=True,
                )
                with st.container(key=_ck):
                    st.markdown(f"**{category}**")
                    st.markdown(f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.15rem 0;">Covers: {row.get("covers", "Public guidance")}</p>', unsafe_allow_html=True)
                    st.markdown(f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.25rem 0;">Consider when: {row.get("consider_when", "Your own observation")}</p>', unsafe_allow_html=True)
            _ck2 = "care_cat_note"
            st.markdown(
                f"""
                <style>
                .stTabs [class*="st-key-{_ck2}"] [data-testid="stMarkdownContainer"] p,
                [class*="st-key-{_ck2}"] [data-testid="stMarkdownContainer"] p {{ color:#52606A !important; }}
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key=_ck2):
                st.markdown('<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0.25rem 0 0 0;">Category information only. No provider names or availability are shown.</p>', unsafe_allow_html=True)
        with care_tabs[3]:
            for question in care.get("decision_questions", []):
                st.markdown(f"- {question}")
        with care_tabs[4]:
            for item in care.get("route_guide", []):
                _rk = f"care_route_{item['route']}".replace(" ", "_").replace("/", "_")
                st.markdown(
                    f"""
                    <style>
                    .stTabs [class*="st-key-{_rk}"] [data-testid="stMarkdownContainer"] p,
                    [class*="st-key-{_rk}"] [data-testid="stMarkdownContainer"] p {{ color:#52606A !important; }}
                    </style>
                    """,
                    unsafe_allow_html=True,
                )
                with st.container(key=_rk):
                    st.markdown(f"**{item['route']}**")
                    st.markdown(f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.15rem 0;">Fits: {item["fits"]}</p>', unsafe_allow_html=True)
                    st.markdown(f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0 0 0.25rem 0;">Caution: {item["caution"]}</p>', unsafe_allow_html=True)
            _rk2 = "care_route_note"
            st.markdown(
                f"""
                <style>
                .stTabs [class*="st-key-{_rk2}"] [data-testid="stMarkdownContainer"] p,
                [class*="st-key-{_rk2}"] [data-testid="stMarkdownContainer"] p {{ color:#52606A !important; }}
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key=_rk2):
                st.markdown('<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:13px;line-height:1.5;margin:0.25rem 0 0 0;">Decide what fits you. Nothing here contacts anyone.</p>', unsafe_allow_html=True)
        with care_tabs[5]:
            st.markdown(_tinted_note(care.get("why", "")), unsafe_allow_html=True)
            _vertical_space()
            parts = care.get("confidence_parts", {}) or {}
            st.write(
                f"**Confidence:** {float(care.get('confidence', 0)):.2f} "
                f"({parts.get('label', 'not scored')})"
            )
            st.markdown(
                """
                <style>
                .stTabs [class*="st-key-care_source_meta"] [data-testid="stMarkdownContainer"] p,
                [class*="st-key-care_source_meta"] [data-testid="stMarkdownContainer"] p {
                    color:#52606A !important;
                    -webkit-text-fill-color:#52606A !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key="care_source_meta"):
                st.markdown(
                    f'<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:14px;line-height:1.5;margin:0 0 0.25rem 0;">'
                    f"Source class: {parts.get('source_class', care.get('source_class', 'not recorded'))} · "
                    f"Freshness: {parts.get('freshness', 'not recorded')} · "
                    f"Match: {parts.get('match_strength', 'not recorded')}"
                    f'</p>',
                    unsafe_allow_html=True,
                )
            if care.get("source_url"):
                st.markdown(f"[Public source]({care['source_url']})")
            st.markdown(
                """
                <style>
                .stTabs [class*="st-key-care_service_note"] [data-testid="stMarkdownContainer"] p,
                [class*="st-key-care_service_note"] [data-testid="stMarkdownContainer"] p {
                    color:#52606A !important;
                    -webkit-text-fill-color:#52606A !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key="care_service_note"):
                st.markdown(
                    '<p style="color:#52606A !important;-webkit-text-fill-color:#52606A !important;font-size:14px;line-height:1.5;margin:0 0 0.25rem 0;">Your service name stays in this session only.</p>',
                    unsafe_allow_html=True,
                )


def _reset_guided_care_plan() -> None:
    """Clear the built guided plan and return its three inputs to defaults."""
    st.session_state.mvp_care_plan = None
    st.session_state.mvp_review_cues = []
    st.session_state.mvp_review_summary = ""
    st.session_state.mvp_care_category = ""
    st.session_state.mvp_intake_edit = True
    st.session_state.intake_service = insta_talk.CARE_PLAN_CATEGORIES[0]
    st.session_state.intake_note = ""
    st.session_state.intake_mode = "Routine"


def _edit_guided_answers(service: str, change: str, timing: str) -> None:
    """Return to guided intake with the current summary answers prefilled."""
    options = list(insta_talk.CARE_PLAN_CATEGORIES)
    st.session_state.intake_service = service if service in options else options[0]
    st.session_state.intake_note = "" if change == "not added" else change
    st.session_state.intake_mode = timing if timing in ("Routine", "Planned", "Possible urgency") else "Routine"
    st.session_state.mvp_care_category = st.session_state.intake_service
    st.session_state.mvp_intake_edit = True
    st.session_state.mvp_step = 2
    st.session_state.mvp_edit_guided_notice = True


def _build_own_plan(profile: dict, history: dict) -> None:
    """Rebuild the private own-care plan from saved home details."""
    ref = mvp.load_public_reference()
    st.session_state.mvp_plan = mvp.build_plan_from_history(
        profile,
        history,
        reference=ref,
        llm=None,
    )
    st.session_state.mvp_plan_summary = ""
    st.session_state.mvp_continuity_review_notice = ""
    mvp.log_tool_trace({
        "ts": datetime.now(timezone.utc).isoformat(),
        "session_hash": st.session_state.mvp_session_hash,
        "turn": 0,
        "chosen_tool": "build_calendar",
        "reason": "User requested plan refresh from household history",
        "user_input_length": len(json.dumps(history, ensure_ascii=False)),
        "route": "PLAN",
        "confidence": 1.0,
    })


def _render_calendar(profile: dict) -> None:
    st.markdown('<h3 style="color:#500C6B;">Step 2: Your next 90 days</h3>', unsafe_allow_html=True)
    st.caption("A private plan built from your household history and public guidance. Planning cues only; no service is required by this plan.")

    care = st.session_state.get("mvp_care_plan")
    history = st.session_state.get("mvp_history", {})

    st.markdown('<h3 style="color:#500C6B;">Choose any home care plan</h3>', unsafe_allow_html=True)
    st.caption(
        "Choose a guided next-cycle plan or build your own private plan from home details. "
        "Planning cues only; no bookings, messages, or account access."
    )

    with st.expander("1. Guided intake - 3 quick questions", expanded=bool(st.session_state.get("mvp_intake_edit"))):
        # Apply #500C6B text color to intake question labels
        st.markdown(
            """
    <style>
    /* Color intake question labels */
    .stSelectbox label,
    .stTextInput label,
    .stRadio label {
        color: #500C6B !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
        st.markdown('<h3 style="color:#500C6B;">Next-cycle care plan (guidance only)</h3>', unsafe_allow_html=True)
        st.caption(
            "Based only on the service you say you completed and public guidance. "
            "No prices, availability, messages, or account access."
        )

        intake_cat, intake_change, intake_timing = st.columns([1, 2, 1])
        care_options = list(insta_talk.CARE_PLAN_CATEGORIES)
        with intake_cat:
            intake_service = st.selectbox(
                "1. Recently completed service",
                care_options,
                key="intake_service",
            )
        with intake_change:
            intake_note = st.text_input(
                "2. What changed after it? (optional, no personal details)",
                key="intake_note",
                placeholder="e.g., airflow feels weaker",
            )
        with intake_timing:
            intake_mode = st.radio(
                "3. How should we treat it?",
                ["Routine", "Planned", "Possible urgency"],
                key="intake_mode",
            )
        build_col, reset_col, _build_spacer = st.columns([0.205, 0.205, 0.59])
        with build_col:
            if st.button("Build guided care plan", type="primary", width="content"):
                built = insta_talk.guided_intake_plan(
                    {
                        "category": intake_service,
                        "change": intake_note,
                        "timing": intake_mode,
                    },
                    session_hash=st.session_state.mvp_session_hash,
                )
                st.session_state.mvp_care_category = intake_service
                st.session_state.mvp_care_plan = built
                st.session_state.mvp_review_cues = []
                st.session_state.mvp_review_summary = ""
                st.session_state.mvp_intake_edit = True
                _log_leading_indicator("guided_intake_built", "guided_intake", {
                    "category": intake_service,
                    "timing": intake_mode,
                    "paused": bool(built.get("intake_paused")),
                    "confidence": built.get("confidence", 0),
                    "source_class": built.get("source_class", ""),
                    "freshness": built.get("freshness", ""),
                    "match_strength": built.get("match_strength", ""),
                }, quiet=True)
                st.rerun()
        with reset_col:
            st.button(
                "Reset guided care plan",
                key="care_plan_reset",
                width="content",
                type="tertiary",
                on_click=_reset_guided_care_plan,
            )

        if care:
            category = care.get("category", "Care plan")
            with st.expander(f"{category} - Guided care plan", expanded=True):
                _render_care_plan(care, profile, history)
        else:
            _render_care_plan(care, profile, history)

        if care and care.get("intake") and not care.get("intake_paused"):
            _leading_check(
                "guided_intake",
                "guided_intake_check",
                ("li_intake_name", "li_intake_clear", "li_intake_conf"),
                (
                    "Could you name a plausible next need?",
                    "Is the review window clear?",
                    "How confident do you feel now?",
                ),
                ("next_need_recall", "review_window_clarity", "confidence_rating"),
                "Save intake check",
            )


    with st.expander("2. Build your own care plan", expanded=bool(st.session_state.get("mvp_continuity_review_notice"))):
        st.markdown('<h3 style="color:#500C6B;">Build your own care plan</h3>', unsafe_allow_html=True)
        st.caption(
            "Use your saved home details and public timing guidance to build private planning cues. "
            "No prices, availability, messages, or account access."
        )
        history = st.session_state.get("mvp_history", {})
        st.markdown(
            """
            <style>
            button[kind="tertiary"], [data-testid="stBaseButton-tertiary"] {
                padding-left: 16px !important;
                padding-right: 16px !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        build_col, refresh_col, _build_spacer = st.columns([0.205, 0.205, 0.59])
        with build_col:
            if st.button("Build own care plan", type="primary", width="content"):
                _build_own_plan(profile, history)
                st.rerun()
        with refresh_col:
            if st.button("Refresh own care plan", key="own_plan_refresh", width="content", type="tertiary"):
                st.session_state.mvp_plan = []
                st.session_state.mvp_plan_summary = ""
                st.session_state.mvp_continuity_review_notice = ""
                st.rerun()
        with st.container():
            st.text_input(
                "Add an upcoming need you already know (optional)",
                value=st.session_state.get("mvp_custom_need", ""),
                placeholder="e.g., Bathroom cleaning",
                key="mvp_custom_need",
            )
            with st.container(horizontal=True, gap="small"):
                if st.button("Add as personal note", type="primary", width="content") and st.session_state.get("mvp_custom_need", "").strip():
                    custom = st.session_state.mvp_custom_need
                    plan = list(st.session_state.get("mvp_plan", []))
                    plan.append({
                        "need": custom.strip(),
                        "status": "Your note",
                        "due_in_days": 30,
                        "why": "You added this as an upcoming requirement.",
                        "basis": "Your own note; no external claim is made.",
                        "source_url": "",
                        "confidence": 0.4,
                        "route_hint": "USER_NOTE",
                        "evidence": "customer input only",
                    })
                    st.session_state.mvp_plan = plan
                    st.session_state.mvp_plan_summary = ""
                    st.rerun()
                st.button(
                    "Clear personal note",
                    key="clear_personal_note",
                    type="tertiary",
                    width="content",
                    on_click=_clear_text_box,
                    args=("mvp_custom_need",),
                )

        plan = list(st.session_state.get("mvp_plan", []))
        continuity_notice = str(st.session_state.get("mvp_continuity_review_notice", "") or "").strip()
        if plan:
            # Planning cues display with #500C6B text color
            st.markdown(
                """
                <style>
                /* Planning cues expander styling */
                .planning-cues-expander .streamlit-expanderContent {
                    color:#500C6B !important;
                }
                .planning-cues-expander .streamlit-expanderHeader {
                    color:#500C6B !important;
                    font-weight:600;
                }
                .planning-cues-expander .stMetric label {
                    color:#500C6B !important;
                }
                .planning-cues-expander .stMetric value {
                    color:#500C6B !important;
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.expander("Planning cues", expanded=True):
                if continuity_notice:
                    st.success(f"Added review cue to Step 2 plan: {continuity_notice}")
                _render_plan_details(plan, profile, history)
            st.divider()
            # Cache the own-care-plan PDF bytes, but refresh when the plan content changes.
            own_plan_md = _own_plan_pdf_markdown(plan)
            own_plan_hash = hashlib.md5(own_plan_md.encode("utf-8")).hexdigest()
            if (
                "own_care_plan_pdf_bytes_v3" not in st.session_state
                or st.session_state.get("own_care_plan_pdf_hash_v3") != own_plan_hash
            ):
                st.session_state.own_care_plan_pdf_bytes_v2 = export.md_to_pdf_bytes(own_plan_md)
                st.session_state.own_care_plan_pdf_hash = own_plan_hash
            own_pdf_downloaded = st.download_button(
                "Download own care plan (PDF)",
                data=st.session_state.own_care_plan_pdf_bytes_v2,
                file_name="own_care_plan.pdf",
                mime="application/pdf",
                type="primary",
                width="content",
            )
            if own_pdf_downloaded:
                st.success("Own care plan (PDF) is downloaded.")

    st.markdown(
        '<div style="background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; '
        'border-radius:10px; padding:12px 14px; font-size:14px; line-height:1.5; '
        'margin-top:16px; margin-bottom:-24px;">'
        "Save home details in Step 1, then build your plan to see upcoming home-care cues."
        "</div>",
        unsafe_allow_html=True,
    )

    if not plan:
        return



def _plain_speech(text: str) -> str:
    """Make a chat answer readable when spoken aloud."""
    clean = str(text or "").replace("**", "").replace("`", "")
    return " ".join(clean.split())[:900]


def _voice_bridge(speech_text: str, key: str) -> str:
    """Mount browser-native voice controls and return a finished transcript."""
    if not hasattr(st, "components") or not hasattr(st.components, "v2"):
        st.caption("Voice assistance needs a newer Streamlit build. Typed input still works.")
        return ""
    result = voice_component(
        data={"speech": _plain_speech(speech_text), "lang": "en-IN"},
        default={"transcript": ""},
        on_transcript_change=lambda: None,
        on_transcript_ready_change=lambda: None,
        key=key,
        width="stretch",
    )
    st.caption("Voice is processed by your browser. You can switch to typing anytime.")
    if getattr(result, "transcript_ready", None):
        return str(getattr(result, "transcript", "") or "")
    return ""


def _log_decision_event(event: str, msg: dict) -> None:
    """Record leading indicators for Insta Talk evaluation."""
    meta = msg.get("meta", {})
    started = st.session_state.get("mvp_decision_started")
    seconds = round(time.time() - float(started), 1) if started else None
    mvp.log_tool_trace({
        "ts": datetime.now(timezone.utc).isoformat(),
        "session_hash": st.session_state.mvp_session_hash,
        "turn": 0,
        "chosen_tool": "insta_talk_decision_event",
        "reason": event,
        "user_input_length": 0,
        "route": meta.get("route", ""),
        "confidence": meta.get("confidence", 0),
        "accepted_route": event == "route_clear",
        "revisit_intent": event == "revisit_later",
        "seconds_to_decision": seconds,
    })


def _log_leading_indicator(event: str, flow: str, fields: dict, quiet: bool = False) -> None:
    """Record a session-only leading indicator without any personal text."""
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "session_hash": st.session_state.mvp_session_hash,
        "turn": 0,
        "chosen_tool": "insta_talk_leading_indicator",
        "reason": event,
        "flow": flow,
        "user_input_length": 0,
    }
    record.update({k: v for k, v in fields.items() if v not in (None, "", "Select")})
    mvp.log_tool_trace(record)
    st.session_state.mvp_leading[event] = dict(fields)


def _reset_leading_check(keys: tuple[str, str, str], event: str) -> None:
    """Reset one quick check's answers and its saved local record."""
    versions = st.session_state.setdefault("mvp_leading_versions", {})
    versions[event] = versions.get(event, 0) + 1
    for key in keys:
        st.session_state.pop(key, None)
        # also pop any versioned keys
        for i in range(versions[event]):
            st.session_state.pop(f"{key}_v{i}", None)
    st.session_state.get("mvp_leading", {}).pop(event, None)
    st.session_state.pop(f"{event}_answers", None)
    st.session_state.pop("mvp_continuity_check_answers", None)


def _leading_check(
    flow: str,
    event: str,
    keys: tuple[str, str, str],
    labels: tuple[str, str, str],
    fields: tuple[str, str, str],
    button_label: str,
) -> None:
    """Render and save a short leading-indicator check for one flow."""
    check_key = f"leading_check_{flow}_{event}"
    check_ctx = st.container(key=check_key) if button_label == "Save intake check" else st.container(border=True, key=check_key)
    with check_ctx:
        st.markdown(
            f"""
            <style>
            .st-key-{check_key} .stRadio label, .st-key-{check_key} .stSlider label {{ color: #500C6B !important; }}
            .st-key-{check_key} div[data-testid="stHorizontalBlock"] button[kind="secondary"] {{
                background-color: #EBDFF0 !important;
                color: #500C6B !important;
                border: 1px solid #500C6B !important;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<span style="color:#500C6B;"><b>Quick check</b></span>', unsafe_allow_html=True)
        ver = st.session_state.setdefault("mvp_leading_versions", {}).get(event, 0)
        vkeys = tuple(f"{k}_v{ver}" for k in keys)
        numbered_labels = tuple(f"{i}. {label}" for i, label in enumerate(labels, 1))
        first = st.radio(numbered_labels[0], ["Select", "Yes", "Partly", "No"], horizontal=True, key=vkeys[0])
        second = st.radio(numbered_labels[1], ["Select", "Yes", "Partly", "No"], horizontal=True, key=vkeys[1])
        third = st.slider(numbered_labels[2], 1, 5, 3, key=vkeys[2])
        answers_key = (
            "mvp_continuity_check_answers"
            if button_label != "Save intake check"
            else f"{event}_answers"
        )
        reset_label = (
            "Reset intake check"
            if button_label == "Save intake check"
            else button_label.replace("Save", "Reset", 1)
        )
        with st.container(horizontal=True, gap="small"):
            with st.container(width="content", key=f"leading_{flow}_save_col"):
                save_clicked = st.button(
                    button_label,
                    key=f"leading_{flow}",
                    width="content",
                    type="primary",
                )
            with st.container(width="stretch", key=f"leading_{flow}_reset_col"):
                st.button(
                    reset_label,
                    key=f"leading_{flow}_reset",
                    width="stretch",
                    type="tertiary",
                    on_click=_reset_leading_check,
                    args=(keys, event),
                )
        with st.container(key=f"leading_{flow}_message"):
            check_message = st.empty()
        if save_clicked:
            if first == "Select" or second == "Select":
                check_message.warning("Choose an answer for both questions before saving.")
            else:
                _log_leading_indicator(event, flow, {
                    fields[0]: first,
                    fields[1]: second,
                    fields[2]: int(third),
                }, quiet=button_label == "Save intake check")
                st.session_state[answers_key] = {
                    "first": first,
                    "second": second,
                    "third": int(third),
                }
                if button_label == "Save intake check":
                    check_message.success("Intake check details saved.")
                else:
                    check_message.success("Continuity check details saved.")
        saved_answers = st.session_state.get(answers_key)
        if saved_answers and button_label == "Save intake check":
            intake_rows = [
                {
                    "S. No.": 1,
                    "Next Need": saved_answers.get("first", ""),
                    "Review Window": saved_answers.get("second", ""),
                    "Confident Now": f"{saved_answers.get('third', '')}/5",
                }
            ]
            intake_columns = ("S. No.", "Next Need", "Review Window", "Confident Now")
            intake_header_html = "".join(
                f'<th style="background:#EBDFF0; color:#500C6B; text-align:left; '
                f'padding:8px 10px; font-size:13px; font-weight:700;">{col}</th>'
                for col in intake_columns
            )
            intake_body_html = "".join(
                "<tr>"
                + "".join(
                    f'<td style="padding:8px 10px; border-bottom:1px solid #EBDFF0; '
                    f'color:#500C6B; font-size:13px; '
                    f'text-align:{"center" if col == "S. No." else "left"};">'
                    f"{html.escape(str(row[col]))}</td>"
                    for col in intake_columns
                )
                + "</tr>"
                for row in intake_rows
            )
            with st.expander("Intake check snapshot for the session", expanded=True):
                st.markdown(
                    f'<table style="width:100%; border-collapse:collapse;">'
                    f"<thead><tr>{intake_header_html}</tr></thead><tbody>{intake_body_html}</tbody></table>",
                    unsafe_allow_html=True,
                )
                intake_df = pd.DataFrame(intake_rows, columns=intake_columns)
                with st.container(horizontal=True, gap="small"):
                    with st.container(width="content", key="intake_xlsx_left"):
                        intake_xlsx_downloaded = st.download_button(
                            "Download Intake check (XLSX)",
                            data=_styled_intake_check_xlsx_bytes(intake_df),
                            file_name=f"intake_check_{date.today().isoformat()}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            type="primary",
                            key="intake_check_xlsx",
                        )
                    with st.container(width="content", key="intake_csv_left"):
                        intake_csv_downloaded = st.download_button(
                            "Download Intake check (CSV)",
                            data=intake_df.to_csv(index=False).encode("utf-8"),
                            file_name=f"intake_check_{date.today().isoformat()}.csv",
                            mime="text/csv",
                            type="primary",
                            key="intake_check_csv",
                        )
                with st.container(key="intake_download_message"):
                    intake_download_message = st.empty()
                if intake_xlsx_downloaded:
                    intake_download_message.success("Intake check (XLSX) is downloaded.")
                if intake_csv_downloaded:
                    intake_download_message.success("Intake check (CSV) is downloaded.")
        if saved_answers and button_label != "Save intake check":
            snapshot_rows = [
                {
                    "S. No.": 1,
                    "Monitor": saved_answers.get("first", ""),
                    "Review Window": saved_answers.get("second", ""),
                    "Private Summary": f"{saved_answers.get('third', '')}/5",
                }
            ]
            columns = ("S. No.", "Monitor", "Review Window", "Private Summary")
            header_html = "".join(
                f'<th style="background:#EBDFF0; color:#500C6B; text-align:left; '
                f'padding:8px 10px; font-size:13px;">{col}</th>'
                for col in columns
            )
            body_html = "".join(
                "<tr>"
                + "".join(
                    f'<td style="padding:8px 10px; border-bottom:1px solid #EBDFF0; '
                    f'color:#500C6B; font-size:13px; '
                    f'text-align:{"center" if col == "S. No." else "left"};">'
                    f"{html.escape(str(row[col]))}</td>"
                    for col in columns
                )
                + "</tr>"
                for row in snapshot_rows
            )
            with st.expander("Saved continuity check snapshot for the session", expanded=True):
                st.markdown(
                    f'<table style="width:100%; border-collapse:collapse;">'
                    f"<thead><tr>{header_html}</tr></thead><tbody>{body_html}</tbody></table>",
                    unsafe_allow_html=True,
                )
                snapshot_df = pd.DataFrame(snapshot_rows, columns=columns)
                with st.container(horizontal=True, gap="small"):
                    with st.container(width="content", key="continuity_csv_left"):
                        xlsx_downloaded = st.download_button(
                            "Download continuity check (XLSX)",
                            data=_styled_continuity_check_xlsx_bytes(snapshot_df),
                            file_name=f"continuity_check_{date.today().isoformat()}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            type="primary",
                            key="continuity_check_xlsx",
                        )
                        if xlsx_downloaded:
                            st.success("Continuity check (XLSX) is downloaded.")
                        csv_message = st.empty()
                    with st.container(width="content"):
                        csv_downloaded = st.download_button(
                            "Download continuity check (CSV)",
                            data=snapshot_df.to_csv(index=False).encode("utf-8"),
                            file_name=f"continuity_check_{date.today().isoformat()}.csv",
                            mime="text/csv",
                            type="primary",
                            key="continuity_check_csv",
                        )
                if csv_downloaded:
                    csv_message.success("Continuity check (CSV) is downloaded.")


def _coverage_html(badge: dict) -> str:
    """Inline a small public-basis badge next to one cue."""
    label = str(badge.get("label", ""))
    bg = badge.get("bg", "#F8F9FA")
    fg = badge.get("fg", "#500C6B")
    border = badge.get("border", "#E3E6E8")
    if label == "No public basis":
        bg, fg, border = "#EBDFF0", "#500C6B", "#D9C6E0"
    return (
        f'<span style="display:inline-block; background:{bg} !important; color:{fg} !important; '
        f'-webkit-text-fill-color:{fg} !important; '
        f'border:1px solid {border} !important; border-radius:999px; padding:2px 8px; '
        f'font-size:10px; font-weight:700; white-space:nowrap;">{html.escape(label)}</span>'
    )


def _append_decider_result(result: dict, mode: str = "", followup_answer: str = "") -> None:
    trace = result.get("tool_trace", {})
    parts = []
    if followup_answer:
        parts.append(f"<div><strong>Thanks &mdash; you clarified:</strong> {html.escape(str(followup_answer))}</div>")
    if mode:
        parts.append(f"<div><strong>Insta Talk mode:</strong> {html.escape(str(mode))}</div>")
    parts.append(f"<div><strong>Route:</strong> {html.escape(str(result.get('route', '')))}</div>")
    parts.append(f"<div><strong>Confidence:</strong> {html.escape(str(result.get('confidence', '')))}</div>")
    parts.append(f"<div><strong>Reason:</strong> {html.escape(insta_talk.guard(str(result.get('reason', ''))))}</div>")
    if result.get("category_info"):
        parts.append(f"<div><strong>Category info:</strong> {html.escape(str(result['category_info']))}</div>")
    if result.get("steps"):
        steps = "".join(f"<li>{html.escape(str(s))}</li>" for s in result["steps"])
        parts.append(f"<div><strong>Steps to keep in mind:</strong><ul style='margin:4px 0 0 18px; padding:0;color:#500C6B;'>{steps}</ul></div>")
    answer = f"<div style='color:#500C6B; line-height:1.6;'>{''.join(f"<div style='margin-bottom:8px;'>{p}</div>" for p in parts)}</div>"
    st.session_state.mvp_chat.append({
        "role": "assistant",
        "content": answer,
        "meta": {
            "chosen_tool": trace.get("chosen_tool", "route_need"),
            "route": result.get("route"),
            "confidence": result.get("confidence"),
            "clarifying_questions": result.get("clarifying_questions", []),
            "used_public_reference": result.get("used_public_reference", False),
            "public_reference": result.get("public_reference"),
            "mode": mode,
            "plan_item": result.get("plan_item"),
            "clarification_answer": followup_answer,
        },
    })


def _handle_talk(
    mode: str,
    text: str,
    profile: dict,
    replace: bool = False,
    *,
    backend_text: str = "",
    followup_answer: str = "",
    source: str = "",
) -> None:
    if replace:
        st.session_state.mvp_chat = []
        st.session_state.mvp_pending_clarification = None
    text = str(text or "").strip()
    if not text:
        text = _mode_default_text(mode)
    user_text = text or "No service needed right now."
    user_message = {"role": "user", "content": user_text}
    if source:
        user_message["source"] = source
    st.session_state.mvp_chat.append(user_message)
    if st.session_state.get("mvp_decision_started") is None:
        st.session_state.mvp_decision_started = time.time()
    result = insta_talk.mode_response(
        mode,
        backend_text or text,
        profile=profile,
        plan=st.session_state.get("mvp_plan", []),
        session_hash=st.session_state.mvp_session_hash,
    )
    trace = result.get("tool_trace", {})
    if str(trace.get("chosen_tool", "")).startswith("insta_talk"):
        mvp.log_tool_trace(trace)
    _append_decider_result(result, mode, followup_answer=followup_answer)
    questions = list(result.get("clarifying_questions") or [])
    if questions:
        st.session_state.mvp_pending_clarification = {
            "mode": mode,
            "text": backend_text or user_text,
            "questions": questions,
        }
    else:
        st.session_state.mvp_pending_clarification = None
    st.rerun()


def _handle_clarification_answer(pending: dict, answer: str, profile: dict) -> None:
    """Treat a typed answer as a follow-up to the last clarifying question."""
    answer = str(answer or "").strip()
    if not answer:
        return
    original = str(pending.get("text") or "").strip()
    merged = f"{original} {answer}".strip() if original else answer
    mode = str(pending.get("mode") or "Decide")
    _handle_talk(
        mode,
        answer,
        profile,
        replace=False,
        backend_text=merged,
        followup_answer=answer,
    )


def _mode_default_text(mode: str) -> str:
    """Give each mode button a useful sample turn when no text is typed."""
    category = str(st.session_state.get("mvp_care_category") or insta_talk.CARE_PLAN_CATEGORIES[0])
    if mode == "No action":
        return "No service needed right now."
    if mode == "Next 90 days":
        return "What should I plan next?"
    if mode == "Care plan":
        return "Next-cycle care plan"
    return category


def _clear_text_box(key: str) -> None:
    """Reset a text-input widget before it is instantiated on the next run."""
    st.session_state[key] = ""


def _reset_service_details() -> None:
    """Clear the Step 4 note, its saved snapshot, and remount the note widget."""
    st.session_state.mvp_reflection_text = ""
    st.session_state.mvp_saved_service_details = None
    st.session_state.mvp_save_notice = None
    st.session_state.mvp_reflection_seq = int(st.session_state.get("mvp_reflection_seq", 0)) + 1


def _reset_feedback() -> None:
    """Clear saved feedback and remount the quick-feedback radio widgets."""
    seq = int(st.session_state.get("mvp_feedback_seq", 0))
    for field in ("useful", "match", "clear", "revisit"):
        st.session_state[f"fb_{field}_{seq}"] = "Select"
    st.session_state.mvp_feedback = {}
    st.session_state.mvp_feedback_notice = False
    st.session_state.mvp_feedback_seq = seq + 1


def _styled_snapshot_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Export a snapshot with the same light-purple column headers as the on-screen table."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    export_df = df.copy()
    export_df.insert(0, "S. No.", range(1, len(export_df) + 1))

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Service snapshot"
    sheet.append(list(export_df.columns))
    for row in export_df.itertuples(index=False, name=None):
        sheet.append(list(row))

    table_border = Border(
        left=Side(style="thin", color="500C6B"),
        right=Side(style="thin", color="500C6B"),
        top=Side(style="thin", color="500C6B"),
        bottom=Side(style="thin", color="500C6B"),
    )
    for row in sheet.iter_rows():
        for cell in row:
            cell.border = table_border

    header_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    header_font = Font(color="500C6B", bold=True)
    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(vertical="center")

    data_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    data_font = Font(color="500C6B")
    for row in sheet.iter_rows(min_row=2, min_col=2, max_col=4):
        for cell in row:
            cell.fill = data_fill
            cell.font = data_font

    for (cell,) in sheet.iter_rows(min_row=2, min_col=1, max_col=1):
        cell.fill = data_fill
        cell.font = Font(color="500C6B", bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="top")
    for (cell,) in sheet.iter_rows(min_row=2, min_col=4, max_col=4):
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    sheet.row_dimensions[1].height = 22
    for column, width in zip(("A", "B", "C", "D"), (10, 22, 24, 90)):
        sheet.column_dimensions[column].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def _styled_home_snapshot_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Export the home snapshot with light-purple cells and bold serial numbers."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    export_df = df.copy()
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Home snapshot"
    sheet.append(list(export_df.columns))
    for row in export_df.itertuples(index=False, name=None):
        sheet.append(list(row))

    thin = Side(style="thin", color="500C6B")
    table_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    data_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    regular_font = Font(color="500C6B")
    bold_font = Font(color="500C6B", bold=True)

    for row in sheet.iter_rows():
        for cell in row:
            cell.border = table_border
            cell.fill = header_fill if cell.row == 1 else data_fill
            cell.font = bold_font if cell.row == 1 else regular_font
            cell.alignment = Alignment(
                horizontal="center" if cell.column == 1 else "left", vertical="top"
            )
    for (cell,) in sheet.iter_rows(min_row=2, min_col=1, max_col=1):
        cell.font = bold_font
    sheet.row_dimensions[1].height = 22
    for column, width in zip(("A", "B", "C", "D"), (10, 18, 42, 70)):
        sheet.column_dimensions[column].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def _styled_continuity_check_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Export the continuity check snapshot with light-purple styled cells."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    export_df = df.copy()
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Continuity check"
    sheet.append(list(export_df.columns))
    for row in export_df.itertuples(index=False, name=None):
        sheet.append(list(row))

    thin_border = Side(style="thin", color="500C6B")
    table_border = Border(
        left=thin_border,
        right=thin_border,
        top=thin_border,
        bottom=thin_border,
    )
    for row in sheet.iter_rows():
        for cell in row:
            cell.border = table_border

    header_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    header_font = Font(color="500C6B", bold=True)
    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(vertical="center")

    data_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    data_font = Font(color="500C6B")
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.fill = data_fill
            cell.font = data_font
    for (cell,) in sheet.iter_rows(min_row=2, min_col=1, max_col=1):
        cell.font = Font(color="500C6B", bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="top")
    for (cell,) in sheet.iter_rows(min_row=2, min_col=4, max_col=4):
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    sheet.row_dimensions[1].height = 22
    for column, width in zip(("A", "B", "C", "D"), (10, 20, 20, 22)):
        sheet.column_dimensions[column].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def _styled_intake_check_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Export the intake check snapshot with purple borders, text, and light-purple cells."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    export_df = df.copy()
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Intake check"
    sheet.append(list(export_df.columns))
    for row in export_df.itertuples(index=False, name=None):
        sheet.append(list(row))

    thin_border = Side(style="thin", color="500C6B")
    table_border = Border(
        left=thin_border,
        right=thin_border,
        top=thin_border,
        bottom=thin_border,
    )
    cell_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    header_font = Font(color="500C6B", bold=True)
    data_font = Font(color="500C6B")
    serial_font = Font(color="500C6B", bold=True)

    for row in sheet.iter_rows():
        for cell in row:
            cell.border = table_border
            cell.fill = cell_fill
            cell.font = header_font if cell.row == 1 else data_font
            cell.alignment = Alignment(vertical="center", wrap_text=True)
    for (cell,) in sheet.iter_rows(min_row=2, min_col=1, max_col=1):
        cell.font = serial_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    sheet.row_dimensions[1].height = 22
    for column, width in zip(("A", "B", "C", "D"), (10, 24, 20, 20)):
        sheet.column_dimensions[column].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def _styled_feedback_xlsx_bytes(df: pd.DataFrame) -> bytes:
    """Export the feedback snapshot with light-purple cells and thin light-purple borders."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Feedback continuity"
    sheet.append(list(df.columns))
    for row in df.itertuples(index=False, name=None):
        sheet.append(list(row))

    thin_border = Side(style="thin", color="500C6B")
    table_border = Border(left=thin_border, right=thin_border, top=thin_border, bottom=thin_border)
    cell_fill = PatternFill(fill_type="solid", fgColor="EBDFF0")
    data_font = Font(color="500C6B")
    header_font = Font(color="500C6B", bold=True)
    for row in sheet.iter_rows():
        for cell in row:
            cell.fill = cell_fill
            cell.border = table_border
            cell.font = header_font if cell.row == 1 else data_font
            cell.alignment = Alignment(vertical="center", wrap_text=True)
    for (cell,) in sheet.iter_rows(min_row=2, min_col=1, max_col=1):
        cell.alignment = Alignment(horizontal="center", vertical="center")

    sheet.row_dimensions[1].height = 22
    for column, width in zip(("A", "B", "C", "D", "E"), (10, 18, 18, 18, 20)):
        sheet.column_dimensions[column].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def _personal_checklist_pdf_bytes(checklist: dict) -> bytes:
    """Build a private PDF version of the generated reflection checklist."""
    generated = str(checklist.get("generated_at") or "").strip()
    ist = timezone(timedelta(hours=5, minutes=30))
    if generated:
        try:
            dt = datetime.fromisoformat(generated.replace("Z", "+00:00"))
            if dt.tzinfo is not None:
                dt = dt.astimezone(ist)
            generated = dt.strftime("%d %B %Y, %H:%M")
        except ValueError:
            pass
    else:
        generated = datetime.now(ist).strftime("%d %B %Y, %H:%M")
    lines = [
        f"Date and Time: {generated}",
        "",
        "# Personal reflection checklist",
        "",
        "Public prototype · No bookings · No account access · Public information only",
        "",
    ]
    open_topics = list(checklist.get("open_topics") or [])
    lines.extend(["## 1. Open topics to keep in mind"])
    if open_topics:
        lines.extend([f"- {topic}" for topic in open_topics])
    lines.append("")
    followup = str(checklist.get("followup_question") or "").strip()
    lines.extend(["## 2. Follow-up question"])
    if followup:
        lines.append(followup)
    lines.extend(
        [
            str(checklist.get("note") or ""),
            "",
            "",
            "",
            "",
            "",
            "**From Urban Company,**",
            "**Insta Talk**",
        ]
    )
    return export.md_to_pdf_bytes("\n".join(lines).strip() + "\n")


def _continuity_summary_pdf_bytes(summary: dict) -> bytes:
    """Build a private PDF version of the continuity loop summary."""
    generated = str(summary.get("generated_at") or "").strip()
    ist = timezone(timedelta(hours=5, minutes=30))
    if generated:
        try:
            dt = datetime.fromisoformat(generated.replace("Z", "+00:00"))
            if dt.tzinfo is not None:
                dt = dt.astimezone(ist)
            generated = dt.strftime("%d %B %Y, %H:%M")
        except ValueError:
            pass
    else:
        generated = datetime.now(ist).strftime("%d %B %Y, %H:%M")
    lines = [
        f"Date and Time: {generated}",
        "",
        "# Continuity loop summary",
        "",
        "Public prototype · No bookings · No account access · Public information only",
        "",
        "## 1. Completed service",
        str(summary.get("completed_service", "") or ""),
        "",
        "## 2. What to monitor",
    ]
    monitor = list(summary.get("monitor") or [])
    if monitor:
        lines.extend([f"- {item}" for item in monitor])
    lines.append("")
    lines.extend(["## 3. Private notes"])
    private_notes = list(summary.get("private_notes") or [])
    if private_notes:
        lines.extend([f"- {item}" for item in private_notes])
    lines.append("")
    review_window = str(summary.get("review_window") or "").strip()
    lines.extend(["## 4. Review window"])
    if review_window:
        lines.append(review_window)
    lines.append("")
    followup = str(summary.get("followup_question") or "").strip()
    lines.extend(["## 5. Follow-up question"])
    if followup:
        lines.append(followup)
    lines.extend(
        [
            f"Confidence: {summary.get('confidence', 0)}",
            str(summary.get("note") or ""),
            "",
            "",
            "",
            "",
            "",
            "**From Urban Company,**",
            "**Insta Talk**",
        ]
    )
    return export.md_to_pdf_bytes("\n".join(lines).strip() + "\n")


def _insta_talk_session_markdown() -> str:
    """Build a compact, private markdown export of the current Step 3 conversation."""
    import re as _re

    def _html_to_text(value: str) -> str:
        text = str(value or "")
        text = _re.sub(r"<br\s*/?>", "\n", text, flags=_re.I)
        text = _re.sub(r"</(div|p|li|h[1-6]|tr)>", "\n", text, flags=_re.I)
        text = _re.sub(r"<li[^>]*>", "- ", text, flags=_re.I)
        text = _re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
        text = text.replace("\xa0", " ")
        text = _re.sub(r"[ \t]+", " ", text)
        text = _re.sub(r" *\n *", "\n", text)
        text = _re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    lines = [
        f"Date and Time: {datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime('%d %B %Y, %H:%M')}",
        "",
        "# Insta Talk session",
        "",
        "Public prototype · No bookings · No account access · Public information only",
        "",
    ]
    turns = 0
    for msg in list(st.session_state.get("mvp_chat", [])):
        role = "You" if msg.get("role") == "user" else "Insta Talk"
        content = _html_to_text(msg.get("content") or "")
        if not content:
            continue
        if role == "You":
            turns += 1
            lines.extend([f"## Turn {turns}", "", "**You**", "", content, ""])
        else:
            lines.extend(["**Insta Talk**", "", content, ""])
            meta = msg.get("meta") or {}
            if meta:
                lines.append(
                    "Tool: "
                    + str(meta.get("chosen_tool", ""))
                    + " · Route: "
                    + str(meta.get("route", ""))
                    + " · Confidence: "
                    + str(meta.get("confidence", ""))
                )
            questions = list(meta.get("clarifying_questions") or [])
            if questions:
                lines.extend(["", "Clarifying questions:"])
                lines.extend([f"- {_html_to_text(q)}" for q in questions])
            reference = meta.get("public_reference") or {}
            if meta.get("used_public_reference") and reference:
                lines.extend(
                    [
                        "",
                        "Public reference: "
                        + _html_to_text(reference.get("basis", ""))
                        + (f" — {reference.get('source_url')}" if reference.get("source_url") else ""),
                    ]
                )
            lines.append("")
    # 5-line gap before signature
    lines.extend(["", "", "", "", "", "**From Urban Company,**", "**Insta Talk**"])
    return "\n".join(lines).strip() + "\n"


def _talk_mode_selector(profile: dict) -> str:
    st.markdown('<span style="color:#500C6B;"><b>Insta Talk modes</b></span>', unsafe_allow_html=True)
    pending = st.session_state.get("mvp_pending_clarification")
    st.caption(
        "Tap a mode to run a sample turn. Use the context box below to send your own details."
        + (
            " A clarifying question is open — answer it in the box under the question, or use this context box."
            if pending
            else ""
        )
    )
    active = str(st.session_state.get("mvp_talk_mode", "Decide"))
    cols = st.columns([129, 122, 124, 98, 164, 143, 122, 376])
    for idx, (mode, label) in enumerate(insta_talk.TALK_MODES):
        with cols[idx]:
            if st.button(label, key=f"talk_mode_{idx}", width="content", type="primary"):
                st.session_state.mvp_talk_mode = mode
                _handle_talk(mode, _mode_default_text(mode), profile, replace=True, source="mode")
    st.caption(f"Active mode: {active}")
    st.markdown(
        '<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">Add context for this mode (optional)</div>',
        unsafe_allow_html=True,
    )
    context = st.text_input(
        "Add context for this mode (optional)",
        key=f"talk_context_{active}",
        placeholder="e.g., What's going on at home? (no personal details), Deep cleaning was 9 months ago",
        label_visibility="collapsed",
    )
    st.markdown(
        """
        <style>
        [class*="st-key-talk_mode_clear"] button,
        [class*="st-key-talk_mode_clear"] button:hover,
        [class*="st-key-talk_mode_clear"] button:focus,
        [class*="st-key-clear_context_mode"] button,
        [class*="st-key-clear_context_mode"] button:hover,
        [class*="st-key-clear_context_mode"] button:focus,
        [class*="st-key-clarify_clear"] button,
        [class*="st-key-clarify_clear"] button:hover,
        [class*="st-key-clarify_clear"] button:focus {
            background-color: #EBDFF0 !important;
            border: 1px solid #D9C6E0 !important;
        }
        [class*="st-key-talk_mode_clear"] button,
        [class*="st-key-talk_mode_clear"] button *,
        [class*="st-key-clear_context_mode"] button,
        [class*="st-key-clear_context_mode"] button *,
        [class*="st-key-clarify_clear"] button,
        [class*="st-key-clarify_clear"] button * {
            color: #500C6B !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(horizontal=True, gap="small"):
        if st.button(
            "Send to Insta Talk",
            key="talk_send_mode",
            type="primary",
            width="content",
        ):
            pending = st.session_state.get("mvp_pending_clarification")
            if pending and str(context or "").strip():
                _handle_clarification_answer(pending, context, profile)
            else:
                _handle_talk(active, context, profile, replace=True)
        with st.container(horizontal=True, gap="small"):
            if st.button(
                "Clear Insta Talk modes",
                key="talk_mode_clear",
                type="secondary",
                width="content",
            ):
                st.session_state.mvp_chat = []
                st.session_state.mvp_pending_clarification = None
                st.session_state.mvp_talk_mode = "Decide"
                st.rerun()
            st.button(
                "Clear Context mode",
                key="clear_context_mode",
                type="secondary",
                width="content",
                on_click=_clear_text_box,
                args=(f"talk_context_{active}",),
            )
    return active


def _quick_prompt_preview():
    """Return a Quick-prompt turn for inline display below the prompt buttons."""
    chat = list(st.session_state.get("mvp_chat", []))
    if len(chat) < 2:
        return None
    user_msg, assistant_msg = chat[-2], chat[-1]
    if user_msg.get("role") != "user" or assistant_msg.get("role") != "assistant":
        return None
    if user_msg.get("source") == "mode":
        return None
    text = str(user_msg.get("content", ""))
    allowed_modes = {
        prompt_mode for _, prompt_mode, prompt_text in QUICK_PROMPTS if prompt_text == text
    }
    if not allowed_modes:
        return None
    meta = assistant_msg.get("meta") or {}
    if meta.get("mode") not in allowed_modes:
        return None
    return user_msg, assistant_msg, meta


def _render_decider(profile: dict) -> None:
    st.markdown('<h3 style="color:#500C6B;">Step 3: Insta Talk - Need Decider</h3>', unsafe_allow_html=True)
    st.caption(
        "Type or speak a home issue. Insta Talk gives public-information guidance, a clear "
        "route, confidence, and why other routes were not preferred. No booking or account action."
    )

    active_mode = str(st.session_state.get("mvp_talk_mode", "Decide"))

    st.markdown('<span style="color:#500C6B;"><b>Quick prompts</b></span>', unsafe_allow_html=True)
    st.caption("Tap an example to send it, or type your own below. Examples are not instructions.")
    st.markdown(
        """
        <style>
        [data-testid="stHorizontalBlock"]:has([class*="st-key-qp_"]) {
            gap: 0.2rem !important;
        }
        [class*="st-key-qp_"] button,
        [class*="st-key-clear_quick_prompts"] button {
            min-height: 1.35rem !important;
            height: 1.35rem !important;
            padding: 0rem 0.35rem !important;
            line-height: 1.1 !important;
            font-size: 0.7rem !important;
            white-space: nowrap !important;
        }
        [class*="st-key-qp_"] button p,
        [class*="st-key-qp_"] button span,
        [class*="st-key-qp_"] button div,
        [class*="st-key-clear_quick_prompts"] button p,
        [class*="st-key-clear_quick_prompts"] button span,
        [class*="st-key-clear_quick_prompts"] button div {
            font-size: 0.7rem !important;
            line-height: 1.1 !important;
        }
        [class*="st-key-clear_quick_prompts"] button,
        [class*="st-key-clear_quick_prompts"] button:hover,
        [class*="st-key-clear_quick_prompts"] button:focus {
            background-color: #EBDFF0 !important;
            border: 1px solid #D9C6E0 !important;
        }
        [class*="st-key-clear_quick_prompts"] button,
        [class*="st-key-clear_quick_prompts"] button * {
            color: #500C6B !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    qp_cols = st.columns([1, 1, 0.95, 0.95, 1.05, 1.05, 1.2, 2.2], gap="small")
    for idx, (label, mode, text) in enumerate(QUICK_PROMPTS[:7]):
        with qp_cols[idx]:
            if st.button(
                label,
                key=f"qp_{idx}",
                width="stretch",
                type="primary",
            ):
                st.session_state.mvp_talk_mode = mode
                _handle_talk(mode, text, profile, replace=True)
    with qp_cols[7]:
        pair = st.columns([1, 1.3], gap="small")
        label, mode, text = QUICK_PROMPTS[7]
        with pair[0]:
            if st.button(
                label,
                key="qp_7",
                width="stretch",
                type="primary",
            ):
                st.session_state.mvp_talk_mode = mode
                _handle_talk(mode, text, profile, replace=True)
        with pair[1]:
            if st.button(
                "Clear Quick prompts",
                key="clear_quick_prompts",
                width="stretch",
                type="secondary",
            ):
                st.session_state.mvp_chat = []
                st.session_state.mvp_pending_clarification = None
                st.rerun()

    preview = _quick_prompt_preview()
    if preview:
        user_msg, assistant_msg, meta = preview
        with st.container(border=True):
            st.markdown(f"<div style='color:#500C6B; white-space:pre-wrap; margin-bottom:10px;'>{html.escape(str(user_msg.get('content', '')))}</div>", unsafe_allow_html=True)
            st.markdown(str(assistant_msg.get("content", "")), unsafe_allow_html=True)
            st.markdown(
                (
                    "<div style='font-size:0.8rem;color:#6B7280;margin-top:2px;margin-bottom:10px;'>"
                    "Tool used this turn: "
                    f"<span style='color:#500C6B;background:#EBDFF0;padding:1px 6px;border-radius:6px;font-weight:600;'>"
                    f"{html.escape(str(meta.get('chosen_tool','')))}</span>"
                    f" &middot; Route: {html.escape(str(meta.get('route','')))}"
                    f" &middot; Confidence: {html.escape(str(meta.get('confidence','')))}</div>"
                ),
                unsafe_allow_html=True,
            )
            pr = meta.get("public_reference")
            if meta.get("used_public_reference") and pr:
                st.info(f"Public reference: {pr.get('basis','')} ")
                if pr.get("source_url"):
                    st.markdown(f"[Source]({pr['source_url']})")

    st.divider()
    _talk_mode_selector(profile)

    if not preview:
        for idx, msg in enumerate(list(st.session_state.mvp_chat)):
            with st.chat_message(msg["role"]):
                content = msg.get("content", "")
                if msg.get("role") == "user":
                    st.markdown(f"<div style='color:#500C6B; white-space:pre-wrap; margin-bottom:10px;'>{html.escape(str(content))}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(content, unsafe_allow_html=True)
                if msg.get("meta"):
                    m = msg["meta"]
                    st.markdown(
                        (
                            "<div style='font-size:0.8rem;color:#6B7280;margin-top:2px;margin-bottom:10px;'>"
                            "Tool used this turn: "
                            f"<span style='color:#500C6B;background:#EBDFF0;padding:1px 6px;border-radius:6px;font-weight:600;'>"
                            f"{html.escape(str(m.get('chosen_tool','')))}</span>"
                            f" &middot; Route: {html.escape(str(m.get('route','')))}"
                            f" &middot; Confidence: {html.escape(str(m.get('confidence','')))}</div>"
                        ),
                        unsafe_allow_html=True,
                    )
                    if m.get("clarifying_questions"):
                        st.markdown('<span style="color:#500C6B;"><strong>Clarifying questions:</strong></span>', unsafe_allow_html=True)
                        for q in m["clarifying_questions"]:
                            st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(q))}</span>", unsafe_allow_html=True)
                        pending = st.session_state.get("mvp_pending_clarification")
                        if pending and idx == len(st.session_state.mvp_chat) - 1:
                            st.markdown(
                                '<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">Your answer (in your own words)</div>',
                                unsafe_allow_html=True,
                            )
                            answer = st.text_input(
                                "Your answer (in your own words)",
                                key="clarify_answer",
                                placeholder="e.g., Kitchen socket needs fixing",
                                label_visibility="collapsed",
                            )
                            with st.container(horizontal=True, gap="small"):
                                if st.button(
                                    "Send answer to Insta Talk",
                                    key="clarify_send",
                                    type="primary",
                                    width="content",
                                ):
                                    _handle_clarification_answer(pending, answer, profile)
                                st.button(
                                    "Clear answer to Insta Talk",
                                    key="clarify_clear",
                                    type="secondary",
                                    width="content",
                                    on_click=_clear_text_box,
                                    args=("clarify_answer",),
                                )
                    if m.get("used_public_reference") and m.get("public_reference"):
                        pr = m["public_reference"]
                        st.info(f"Public reference: {pr.get('basis','')} ")
                        if pr.get("source_url"):
                            st.markdown(f"[Source]({pr['source_url']})")
                    if m.get("plan_item") and st.button(
                        "Add private reminder to Step 2",
                        key=f"add_plan_cue_{idx}",
                        type="primary",
                    ):
                        plan = list(st.session_state.get("mvp_plan", []))
                        plan.append(dict(m["plan_item"]))
                        st.session_state.mvp_plan = plan
                        st.session_state.mvp_plan_summary = ""
                        st.success("Private cue added to the Step 2 plan.")

    last_assistant = next(
        (m for m in reversed(list(st.session_state.mvp_chat)) if m["role"] == "assistant"),
        None,
    )
    st.divider()
    voice_text = _voice_bridge(
        _plain_speech(last_assistant["content"] if last_assistant else "Describe a home issue."),
        "hca_voice_step3",
    )
    if voice_text:
        pending = st.session_state.get("mvp_pending_clarification")
        if pending:
            _handle_clarification_answer(pending, voice_text, profile)
        else:
            _handle_talk(active_mode, voice_text, profile, replace=True)

    if st.session_state.get("mvp_chat"):
        st.divider()
        st.markdown('<span style="color:#500C6B;"><b>Session export</b></span>', unsafe_allow_html=True)
        st.caption("Download this Insta Talk conversation as a private PDF file.")
        # Cache the Insta Talk session PDF bytes, but refresh when session content changes.
        session_md = _insta_talk_session_markdown()
        session_hash = hashlib.md5(session_md.encode("utf-8")).hexdigest()
        if (
            "insta_talk_session_pdf_bytes_v3" not in st.session_state
            or st.session_state.get("insta_talk_session_pdf_hash_v3") != session_hash
        ):
            st.session_state.insta_talk_session_pdf_bytes_v2 = export.md_to_pdf_bytes(session_md)
            st.session_state.insta_talk_session_pdf_hash = session_hash
        session_downloaded = st.download_button(
            "Download Insta Talk session (PDF)",
            data=st.session_state.insta_talk_session_pdf_bytes_v2,
            file_name="insta_talk_session.pdf",
            mime="application/pdf",
            type="primary",
            width="content",
        )
        if session_downloaded:
            st.success("Insta Talk session (PDF) is downloaded.")


def _render_reflection() -> None:
    st.markdown('<h3 style="color:#500C6B;">Step 4: Insta Talk after a service</h3>', unsafe_allow_html=True)
    st.caption(
        "What should I remember for next time? Capture a private continuity note. "
        "Speak or type; nothing is uploaded."
    )

    reflection_seq = int(st.session_state.get("mvp_reflection_seq", 0))
    reflection_key = f"mvp_reflection_text_{reflection_seq}"

    voice_text = _voice_bridge(
        str(st.session_state.get(reflection_key, "") or ""),
        "hca_voice_step4",
    )
    if voice_text:
        updated_text = (
            str(st.session_state.get("mvp_reflection_text", "") or "") + " " + voice_text
        ).strip()
        st.session_state.mvp_reflection_text = updated_text
        st.session_state.mvp_reflection_seq = reflection_seq + 1
        st.rerun()

    st.markdown(
        '<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">What should I remember for next time? (optional, no personal details)</div>',
        unsafe_allow_html=True,
    )
    text = st.text_area(
        "What should I remember for next time? (optional, no personal details)",
        value=str(st.session_state.get("mvp_reflection_text", "") or ""),
        key=reflection_key,
        height=120,
        label_visibility="collapsed",
    )
    st.session_state.mvp_reflection_text = text

    with st.container(horizontal=True, gap="small"):
        if st.button(
            "Save Insta Talk service details",
            key="save_service_details",
            type="primary",
            width="content",
        ):
            note = str(text or "").strip()
            if note:
                st.session_state.mvp_saved_service_details = {
                    "note": note,
                    "saved_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                }
                st.session_state.mvp_save_notice = "success"
            else:
                st.session_state.mvp_save_notice = "warning"
        st.button(
            "Reset",
            key="reset_service_details",
            on_click=_reset_service_details,
            width="content",
            type="tertiary",
        )

    notice = st.session_state.get("mvp_save_notice")
    if notice == "success":
        with st.container(width="content"):
            st.success("Insta Talk service details saved.")
    elif notice == "warning":
        with st.container(width="content"):
            st.warning("Write a note before saving service details.")

    saved = st.session_state.get("mvp_saved_service_details")
    if saved:
        with st.expander("Saved service snapshot for the session"):
            snapshot_rows = [
                {"Section": "Insta Talk service", "Field": "Note for next time", "Value": saved.get("note", "")},
                {"Section": "Insta Talk service", "Field": "Saved at", "Value": saved.get("saved_at", "")},
            ]
            display_rows = [
                {"S. No.": serial, **row} for serial, row in enumerate(snapshot_rows, start=1)
            ]
            header_html = "".join(
                f'<th style="background:#EBDFF0; color:#500C6B; text-align:left; '
                f'padding:8px 10px; font-size:13px;">{col}</th>'
                for col in ("S. No.", "Section", "Field", "Value")
            )
            body_html = "".join(
                "<tr>"
                + "".join(
                    f'<td style="padding:8px 10px; border-bottom:1px solid #E6D9EA; '
                    f'color:#500C6B; font-size:13px; '
                    f'text-align:{"center" if col == "S. No." else "left"};">'
                    f"{html.escape(str(row[col]))}</td>"
                    for col in ("S. No.", "Section", "Field", "Value")
                )
                + "</tr>"
                for row in display_rows
            )
            st.markdown(
                f'<table style="width:100%; border-collapse:collapse;">'
                f"<thead><tr>{header_html}</tr></thead><tbody>{body_html}</tbody></table>",
                unsafe_allow_html=True,
            )
            snapshot_df = pd.DataFrame(snapshot_rows, columns=["Section", "Field", "Value"])
            csv_df = snapshot_df.copy()
            csv_df.insert(0, "S. No.", range(1, len(csv_df) + 1))
            with st.container(horizontal=True, gap="small"):
                xlsx_downloaded = st.download_button(
                    "Download service snapshot (XLSX)",
                    data=_styled_snapshot_xlsx_bytes(snapshot_df),
                    file_name=f"service_snapshot_{date.today().isoformat()}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                )
                service_snapshot_downloaded = st.download_button(
                    "Download service snapshot (CSV)",
                    data=csv_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"service_snapshot_{date.today().isoformat()}.csv",
                    mime="text/csv",
                    type="primary",
                )
            if service_snapshot_downloaded:
                st.success("Service snapshot (CSV) is downloaded.")
            if xlsx_downloaded:
                st.success("Service snapshot (XLSX) is downloaded.")

    st.markdown(
        """
        <style>
        [class*="st-key-aftercare_check"] button,
        [class*="st-key-aftercare_check"] button:hover,
        [class*="st-key-aftercare_check"] button:focus {
            background-color: #500C6B !important;
            border: 1px solid #500C6B !important;
        }
        [class*="st-key-aftercare_check"] button,
        [class*="st-key-aftercare_check"] button * {
            color: #FFFFFF !important;
        }
        [class*="st-key-aftercare_check"] button,
        [class*="st-key-clear_aftercare_check"] button,
        [class*="st-key-generate_reflection_checklist"] button,
        [class*="st-key-clear_reflection_checklist"] button {
            min-height: 2rem !important;
            height: 2rem !important;
            padding-top: 0.2rem !important;
            padding-bottom: 0.2rem !important;
        }
        [class*="st-key-reset_service_details"] button {
            padding-left: 3rem !important;
            padding-right: 3rem !important;
            min-height: 2.5rem !important;
            min-width: 12rem !important;
        }
        [class*="st-key-reset_feedback"] button {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
        }
        [class*="st-key-clear_aftercare_check"] button,
        [class*="st-key-clear_reflection_checklist"] button {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.container(horizontal=True, gap="small"):
        if st.button("Aftercare check", key="aftercare_check"):
            result = insta_talk.mode_response(
                "Aftercare",
                text,
                plan=st.session_state.get("mvp_plan", []),
                session_hash=st.session_state.mvp_session_hash,
            )
            trace = result.get("tool_trace", {})
            if str(trace.get("chosen_tool", "")).startswith("insta_talk"):
                mvp.log_tool_trace(trace)
            st.session_state.mvp_reflection = None
            st.session_state.mvp_continuity = None
            st.session_state.mvp_aftercare_result = result
            st.rerun()
        if st.button("Clear Aftercare check", key="clear_aftercare_check", type="tertiary"):
            st.session_state.mvp_aftercare_result = None
            st.rerun()
        if st.button("Generate reflection checklist", key="generate_reflection_checklist", type="primary"):
            ref = mvp.reflect(text, session_hash=st.session_state.mvp_session_hash)
            st.session_state.mvp_aftercare_result = None
            st.session_state.mvp_reflection = ref
            st.rerun()
        if st.button("Clear Generate reflection checklist", key="clear_reflection_checklist", type="tertiary"):
            st.session_state.mvp_reflection = None
            st.session_state.mvp_continuity = None
            st.rerun()

    aftercare = st.session_state.get("mvp_aftercare_result")
    if aftercare:
        st.markdown(
            '<style>div[data-testid="stElementContainer"]:has(.aftercare-marker) + div[data-testid="stExpander"] summary p { color:#500C6B !important; }</style><span class="aftercare-marker"></span>',
            unsafe_allow_html=True,
        )
        with st.expander("Aftercare check result", expanded=True):
            st.info(insta_talk.guard(str(aftercare.get("reason", ""))))
            if aftercare.get("steps"):
                st.markdown('<span style="color:#500C6B;"><strong>Private aftercare checklist:</strong></span>', unsafe_allow_html=True)
                for step in aftercare["steps"]:
                    st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(step))}</span>", unsafe_allow_html=True)

    ref = st.session_state.get("mvp_reflection")
    cont = st.session_state.get("mvp_continuity")
    if ref:
        checklist = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "open_topics": ref.get("open_topics", []),
            "followup_question": ref.get("followup_question", ""),
            "note": "Private checklist generated locally in your session. No upload. No booking action.",
        }
        with st.expander("Generated reflection checklist", expanded=True):
            st.markdown('<span style="color:#500C6B;"><strong>Open topics to keep in mind</strong></span>', unsafe_allow_html=True)
            for t in ref.get("open_topics", []):
                st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(t))}</span>", unsafe_allow_html=True)
            followup_q = html.escape(str(ref.get("followup_question", "")))
            st.markdown(f"<span style='color:#500C6B;'><strong>Follow-up question:</strong> {followup_q}</span>", unsafe_allow_html=True)
            personal_pdf_downloaded = st.download_button(
                "Download personal checklist (PDF)",
                data=_personal_checklist_pdf_bytes(checklist),
                file_name="personal_reflection_checklist.pdf",
                mime="application/pdf",
                type="primary",
            )
            if personal_pdf_downloaded:
                st.success("Personal checklist (PDF) is downloaded.")

        st.markdown('<span style="color:#500C6B;"><b>Post-service continuity loop</b></span>', unsafe_allow_html=True)
        with st.container(horizontal=True, gap="small"):
            if st.button("Build continuity loop", key="continuity_build", type="primary", width="content"):
                built_cont = insta_talk.continuity_loop(
                    ref,
                    st.session_state.get("mvp_care_plan"),
                    text,
                    session_hash=st.session_state.mvp_session_hash,
                )
                st.session_state.mvp_continuity = built_cont
                _log_leading_indicator("continuity_loop_built", "continuity_loop", {
                    "completed_service": built_cont.get("completed_service", ""),
                    "review_source": "public" if built_cont.get("source_url") else "own notes",
                    "confidence": built_cont.get("confidence", 0),
                    "coverage": (built_cont.get("plan_item", {}).get("coverage", {}) or {}).get("label", ""),
                }, quiet=True)
                st.rerun()
            if st.button("Clear continuity loop", key="clear_continuity_loop"):
                st.session_state.mvp_continuity = None
                st.session_state.mvp_continuity_review_notice = ""
                st.rerun()

        cont = st.session_state.get("mvp_continuity")
        if cont:
            with st.expander("Continuity loop", expanded=True):
                st.info(insta_talk.guard(str(cont.get("reason", ""))))
                done_col, watch_col, note_col, review_col = st.columns(4)
                with done_col:
                    st.markdown('<span style="color:#500C6B;"><strong>Completed service</strong></span>', unsafe_allow_html=True)
                    st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(cont.get('completed_service', '')))}</span>", unsafe_allow_html=True)
                with watch_col:
                    st.markdown('<span style="color:#500C6B;"><strong>What to monitor</strong></span>', unsafe_allow_html=True)
                    for item in cont.get("monitor", []):
                        st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(item))}</span>", unsafe_allow_html=True)
                with note_col:
                    st.markdown('<span style="color:#500C6B;"><strong>Private notes</strong></span>', unsafe_allow_html=True)
                    for item in cont.get("private_notes", []):
                        st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(item))}</span>", unsafe_allow_html=True)
                with review_col:
                    st.markdown('<span style="color:#500C6B;"><strong>Review window</strong></span>', unsafe_allow_html=True)
                    st.markdown(f"<span style='color:#500C6B;'>- {html.escape(str(cont.get('review_window', '')))}</span>", unsafe_allow_html=True)
                    coverage = (cont.get("plan_item", {}) or {}).get("coverage") or {}
                    label = str((coverage or {}).get("label", "") or "No public basis")
                    st.markdown(
                        """
                        <style>
                        span.no-public-basis-label { color:#500C6B !important; -webkit-text-fill-color:#500C6B !important; }
                        </style>
                        """
                        + f"<span class='no-public-basis-label' style='color:#500C6B !important;-webkit-text-fill-color:#500C6B !important;font-weight:700;font-size:12px;'>{html.escape(label)}</span>",
                        unsafe_allow_html=True,
                    )
                st.markdown(f"<span style='color:#500C6B;font-size:0.85rem;'>{html.escape(str(cont.get('why', '')))}</span>", unsafe_allow_html=True)
                cont_json = {
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                    "completed_service": cont.get("completed_service", ""),
                    "monitor": cont.get("monitor", []),
                    "private_notes": cont.get("private_notes", []),
                    "review_window": cont.get("review_window", ""),
                    "followup_question": cont.get("followup_question", ""),
                    "confidence": cont.get("confidence", 0),
                    "note": "Private summary generated locally. No upload and no external action.",
                }
                add_clicked = False
                with st.container(horizontal=True, gap="small"):
                    with st.container(width="content", key="continuity_pdf_left"):
                        if st.button("Add review cue to Step 2 plan", key="continuity_add_plan", type="primary", width="content"):
                            plan = list(st.session_state.get("mvp_plan", []))
                            plan.append(dict(cont["plan_item"]))
                            st.session_state.mvp_plan = plan
                            st.session_state.mvp_plan_summary = ""
                            cue_need = str((cont.get("plan_item") or {}).get("need", "") or "").strip()
                            st.session_state.mvp_continuity_review_notice = cue_need or "Review cue"
                            add_clicked = True
                        pdf_message = st.empty()
                    with st.container(width="content"):
                        if st.button("Open review window in Step 2", key="continuity_open_step2", type="primary", width="content"):
                            cue_need = str((cont.get("plan_item") or {}).get("need", "") or "").strip()
                            st.session_state.mvp_continuity_review_notice = (
                                str(st.session_state.get("mvp_continuity_review_notice", "") or "").strip()
                                or cue_need
                                or "Review cue"
                            )
                            st.session_state.mvp_step = 2
                            st.rerun()
                    with st.container(width="content"):
                        continuity_pdf_downloaded = st.download_button(
                            "Download continuity summary (PDF)",
                            data=_continuity_summary_pdf_bytes(cont_json),
                            file_name="continuity_summary.pdf",
                            mime="application/pdf",
                            type="primary",
                            key="continuity_summary_pdf",
                            width="content",
                        )
                if continuity_pdf_downloaded:
                    pdf_message.success("Continuity summary (PDF) is downloaded.")
                if add_clicked:
                    st.success("Private review cue added to Step 2.")

    if cont:
        _leading_check(
            "continuity_loop",
            "continuity_loop_check",
            ("li_cont_monitor", "li_cont_clear", "li_cont_useful"),
            (
                "Could you name what to monitor?",
                "Is the review window clear?",
                "How useful is this private summary?",
            ),
            ("monitor_clarity", "review_window_clarity", "usefulness_rating"),
            "Save continuity check",
        )


    st.divider()
    st.markdown('<span style="color:#500C6B;"><b>Quick feedback</b></span>', unsafe_allow_html=True)
    feedback_seq = int(st.session_state.get("mvp_feedback_seq", 0))
    radio_keys = {
        "useful": f"fb_useful_{feedback_seq}",
        "match": f"fb_match_{feedback_seq}",
        "clear": f"fb_clear_{feedback_seq}",
        "revisit": f"fb_revisit_{feedback_seq}",
    }
    st.markdown('<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">1. Was this useful?</div>', unsafe_allow_html=True)
    useful = st.radio(
        "1. Was this useful?", ["Select", "Yes", "Partly", "No"], horizontal=True, key=radio_keys["useful"], label_visibility="collapsed"
    )
    st.markdown('<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">2. Did this match a real need?</div>', unsafe_allow_html=True)
    matched = st.radio(
        "2. Did this match a real need?", ["Select", "Yes", "Partly", "No"], horizontal=True, key=radio_keys["match"], label_visibility="collapsed"
    )
    st.markdown('<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">3. Was the route clear?</div>', unsafe_allow_html=True)
    clear = st.radio(
        "3. Was the route clear?", ["Select", "Yes", "Partly", "No"], horizontal=True, key=radio_keys["clear"], label_visibility="collapsed"
    )
    st.markdown('<div style="color:#500C6B; font-size:0.875rem; line-height:1.6; margin-bottom:0.25rem;">4. Will you revisit this assistant later?</div>', unsafe_allow_html=True)
    revisit = st.radio(
        "4. Will you revisit this assistant later?",
        ["Select", "Yes", "Maybe", "No"],
        horizontal=True,
        key=radio_keys["revisit"],
        label_visibility="collapsed",
    )

    with st.container(horizontal=True, gap="small"):
        with st.container(width="content", key="feedback_save_col"):
            save_feedback_clicked = st.button(
                "Save feedback", key="save_feedback", type="primary", width="content"
            )
        with st.container(width="content", key="feedback_reset_col"):
            st.button(
                "Reset feedback", key="reset_feedback", on_click=_reset_feedback, width="content"
            )
    with st.container(key="feedback_save_message"):
        feedback_message = st.empty()

    if save_feedback_clicked:
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "session_hash": st.session_state.mvp_session_hash,
            "useful": useful,
            "matched_real_need": matched,
            "route_clear": clear,
            "revisit_intent": revisit,
        }
        mvp.log_feedback(record)
        st.session_state.mvp_feedback = record
        st.session_state.mvp_feedback_notice = True
        st.rerun()

    if st.session_state.get("mvp_feedback_notice"):
        st.session_state.mvp_feedback_notice = False
        feedback_message.success("Feedback check details saved.")

    saved_feedback = st.session_state.get("mvp_feedback") or {}
    if saved_feedback:
        feedback_columns = ("S. No.", "Useful", "Real Need", "Route Clear", "Assistant Later")
        feedback_rows = [
            {
                "S. No.": 1,
                "Useful": saved_feedback.get("useful", ""),
                "Real Need": saved_feedback.get("matched_real_need", ""),
                "Route Clear": saved_feedback.get("route_clear", ""),
                "Assistant Later": saved_feedback.get("revisit_intent", ""),
            }
        ]
        header_html = "".join(
            f'<th style="background:#EBDFF0; color:#500C6B; font-weight:700; '
            f'text-align:{"center" if col == "S. No." else "left"}; '
            f'padding:8px 10px; font-size:13px;">{col}</th>'
            for col in feedback_columns
        )
        body_html = "".join(
            "<tr>"
            + "".join(
                f'<td style="color:#500C6B; '
                f'text-align:{"center" if col == "S. No." else "left"}; '
                f'padding:8px 10px; font-size:13px;">{html.escape(str(row[col]))}</td>'
                for col in feedback_columns
            )
            + "</tr>"
            for row in feedback_rows
        )
        feedback_df = pd.DataFrame(feedback_rows, columns=feedback_columns)
        with st.expander("Saved feedback snapshot for the session", expanded=True):
            st.markdown(
                f'<table style="width:100%; border-collapse:collapse;">'
                f"<thead><tr>{header_html}</tr></thead><tbody>{body_html}</tbody></table>",
                unsafe_allow_html=True,
            )
            with st.container(horizontal=True, gap="small"):
                with st.container(width="content", key="feedback_xlsx_left"):
                    feedback_xlsx_downloaded = st.download_button(
                        "Download feedback continuity (XLSX)",
                        data=_styled_feedback_xlsx_bytes(feedback_df),
                        file_name=f"feedback_continuity_{date.today().isoformat()}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        type="primary",
                        key="feedback_continuity_xlsx",
                    )
                with st.container(width="content", key="feedback_csv_left"):
                    feedback_csv_downloaded = st.download_button(
                        "Download feedback continuity (CSV)",
                        data=feedback_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"feedback_continuity_{date.today().isoformat()}.csv",
                        mime="text/csv",
                        type="primary",
                        key="feedback_continuity_csv",
                    )
            with st.container(key="feedback_download_message"):
                feedback_download_message = st.empty()
            if feedback_xlsx_downloaded:
                feedback_download_message.success("Feedback continuity (XLSX) is downloaded.")
            if feedback_csv_downloaded:
                feedback_download_message.success("Feedback continuity (CSV) is downloaded.")
        st.success("Step 4 completed.")
        st.button(
            "Back to Step 1",
            key="step4_back_to_step1",
            on_click=_back_to_step1,
            type="primary",
        )

    st.divider()
    st.success("Nothing here books anything. These are public facts and your own notes.")


def render() -> None:
    _init_state()
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("A calm planning assistant for urban home care. No bookings, no account access, no personal details.")

    st.markdown(_demo_tasks_html(), unsafe_allow_html=True)

    _stepper()
    profile = st.session_state.get("mvp_profile", {})
    step = int(st.session_state.mvp_step)
    if step == 1:
        profile = _render_profile()
    elif step == 2:
        _render_calendar(profile)
    elif step == 3:
        _render_decider(profile)
    elif step == 4:
        _render_reflection()

    st.divider()
    _nav_buttons()


render()
