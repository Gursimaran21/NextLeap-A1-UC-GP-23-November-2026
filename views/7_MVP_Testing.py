"""MVP testing page. Respect docs/constraints.md."""

from __future__ import annotations

import base64
import html
import io

import pandas as pd
import streamlit as st

from src import config


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-12.png"
MVP_TESTS_PATH = config.DATA_DIR / "mvp_user_tests.csv"
TO_FILL = {"", "to_fill", "todo", "nan", "none"}
COMPLETION_COLS = [
    "participant_id", "test_date", "segment", "observed", "time_on_task_min",
    "task_success", "feedback_useful", "feedback_relevance", "tool_evidence",
    "pii_check", "no_account_action", "change_next_iteration",
]


def _filled(value: object) -> bool:
    return str(value or "").strip().lower() not in TO_FILL


def _load_mvp_tests() -> pd.DataFrame:
    """Load the real test log. TO_FILL rows are templates, not evidence."""
    if not MVP_TESTS_PATH.exists():
        return pd.DataFrame()
    df = pd.read_csv(MVP_TESTS_PATH, dtype=str).fillna("")
    return df


def _completed_tests(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    cols = [c for c in COMPLETION_COLS if c in df.columns]
    return df[df[cols].apply(lambda col: col.map(_filled)).all(axis=1)]


def _header_html() -> str:
    """Inline the HCA-LOGO-12 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "MVP Testing</h1>"
        "</div>"
    )


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("At least three real tasks with users from the target segment. No PII, no account actions.")

    st.markdown('<h3 style="color:#500C6B;">Testing methodology</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Study design</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Moderated usability testing (task-based) with think-aloud; mix of guided tasks and one open-ended scenario.<br>3-5 target-segment participants (returners + non-returners) across at least 2-3 relevant home-service contexts.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Procedure</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Brief (consent/privacy, no PII, no booking actions) -> pre-test context questions -> 3 core tasks -> optional edge-case task -> post-test debrief.<br>Moderator stays neutral; note-taker captures time, success, confusion, quotes, and severity.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>What we measure</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Task completion (pass/partial/fail), time-on-task, errors/confusion points, help needed.<br>Self-reported clarity, confidence, usefulness, trust, and non-pushy perception (1-5 + short reason).<br>Behavioral evidence: route chosen, whether no-action respected, whether plan/reminder/cue was saved.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Evidence sources</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Task outcomes and notes (anonymized), tool trace (<code style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;'>outputs/tool_trace.jsonl</code>), MVP feedback/events (<code style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;'>outputs/mvp_feedback.jsonl</code> / <code style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;'>outputs/mvp_events.jsonl</code> when present).<br>Local artifacts: saved home/intake/continuity/feedback snapshots, XLSX/CSV/PDF exports, and Step 3 voice transcript path (voice optional; typed input must always work).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>Analysis</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Synthesize by iteration: what worked / failed / insights / changes.<br>Tag issues by severity (Critical/Major/Minor) and map findings to D2-D5 and 90-day repeat hypothesis.<br>Do not count walkthroughs as participant evidence.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">06</span>Safety &amp; ethics</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No PII, no screenshots/invoices/personal documents, no account access.<br>No booking/payment/messaging/account actions (C1). Participant can stop anytime.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    completed = _completed_tests(_load_mvp_tests())

    st.markdown('<h3 style="color:#500C6B;">Test objectives &amp; hypotheses (mapped to D2-D5)</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Validate need recognition support</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:8px;"><b>Hypothesis:</b> If users see saved context + planning cues, they can identify a likely next need earlier.</div>
              <div style="display:flex; flex-wrap:wrap; gap:6px;">
                <span style="background:#EBDFF0;color:#500C6B;padding:2px 8px;border-radius:999px;font-size:0.68rem;font-weight:700;">D2 Need recognition</span>
                <span style="background:#FFFFFF;color:#500C6B;border:1px solid #D9C7E2;padding:2px 8px;border-radius:999px;font-size:0.68rem;">90-day: earlier recognition prevents missed genuine needs</span>
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Validate mental availability/continuity</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:8px;"><b>Hypothesis:</b> If users get a calm review cue/plan, UC stays relevant without pressure.</div>
              <div style="display:flex; flex-wrap:wrap; gap:6px;">
                <span style="background:#EBDFF0;color:#500C6B;padding:2px 8px;border-radius:999px;font-size:0.68rem;font-weight:700;">D3 Mental availability</span>
                <span style="background:#FFFFFF;color:#500C6B;border:1px solid #D9C7E2;padding:2px 8px;border-radius:999px;font-size:0.68rem;">90-day: improves return timing when need is real</span>
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Validate category/route clarity</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:8px;"><b>Hypothesis:</b> If Need Decider shows route + why-not + sources, users understand what to do next.</div>
              <div style="display:flex; flex-wrap:wrap; gap:6px;">
                <span style="background:#EBDFF0;color:#500C6B;padding:2px 8px;border-radius:999px;font-size:0.68rem;font-weight:700;">D4 Category consideration / D5 Choice confidence</span>
                <span style="background:#FFFFFF;color:#500C6B;border:1px solid #D9C7E2;padding:2px 8px;border-radius:999px;font-size:0.68rem;">90-day: clearer decisions reduce drop-off</span>
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Validate non-pushy continuity</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:8px;"><b>Hypothesis:</b> If no-action/reminder controls are user-controlled, users trust the flow.</div>
              <div style="display:flex; flex-wrap:wrap; gap:6px;">
                <span style="background:#EBDFF0;color:#500C6B;padding:2px 8px;border-radius:999px;font-size:0.68rem;font-weight:700;">D3 / D5</span>
                <span style="background:#FFFFFF;color:#500C6B;border:1px solid #D9C7E2;padding:2px 8px;border-radius:999px;font-size:0.68rem;">90-day: trust supports repeat without spam/discounts (C1/C2)</span>
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Participant criteria/screener</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Include (target)
              </div>
              <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">3?5 participants who used Urban Company (or similar home services) recently; mix of returners and non-returners within 90 days; varied categories/city contexts.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Screener questions (example)
              </div>
              <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">Last UC/home-service use, category used, whether they booked again within 90 days, how they handle next home needs (plan/WhatsApp/local/DIY), comfort with phone/web.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Exclude
              </div>
              <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">UC employees/internal stakeholders, participants unable to give consent, anyone asked to share PII/screenshots/invoices/personal documents.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Success metrics / pass criteria per task</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Task success</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Pass criteria:</b> Completed without moderator solving it (Pass/Partial/Fail)</div>
              <div style="font-size:0.75rem; color:#500C6B;"><b>Capture:</b> Observation log</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Time on task</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Pass criteria:</b> Within expected range (as per task); note long delays</div>
              <div style="font-size:0.75rem; color:#500C6B;"><b>Capture:</b> Timer/notes</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Confusion points</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Pass criteria:</b> No critical confusion; minor confusion documented</div>
              <div style="font-size:0.75rem; color:#500C6B;"><b>Capture:</b> Notes + quote</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Confidence rating</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Pass criteria:</b> User self-rates confidence/clarity &gt;= 4/5 (or explains why not)</div>
              <div style="font-size:0.75rem; color:#500C6B;"><b>Capture:</b> Pre/post questions</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px; grid-column:1 / -1;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Trust/non-pushy</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Pass criteria:</b> No "spammy/pressuring" feedback for cues/reminders</div>
              <div style="font-size:0.75rem; color:#500C6B;"><b>Capture:</b> Debrief question</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Moderator script + guardrails</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Moderator script</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">
                "Please think aloud as you go. There are no right or wrong answers."<br>
                "This is a test of the prototype, not of you."<br>
                "Use it as you naturally would. I may stay quiet unless you get stuck."
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Neutral probes</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">
                "What did you expect?"<br>
                "What made you hesitate?"<br>
                "What would you do next?"
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px; grid-column:1 / -1;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Guardrails</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">No leading, no pitching, no suggesting the 'correct' answer, no asking for PII.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Consent/privacy note</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Voluntary participation</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Participation is voluntary; participant can skip any question or stop at any time.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Anonymized data only</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Record only anonymized notes (R01-style ID). No names, phone numbers, addresses, screenshots, invoices, recordings, or personal documents.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No account actions</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">No booking/payment/messaging/account actions during the test (C1).</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Pre/post-test questions</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Pre-test</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">How do you usually handle the next home-service need after a booking? (plan/reminder/WhatsApp/local/DIY)</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Post-test (1-5 / short answer)</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">How clear was the next step? How confident did you feel? Did this feel useful? Did it feel pushy? Would you use it again? What was confusing?</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Edge-case test scenarios</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">No-action case</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">User selects "No need right now" / no issue - no reminder created.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Unclear input</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Vague issue triggers clarifying questions, not a confident recommendation.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Safety case</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Urgent/risky symptom routes to SEEK_IMMEDIATE_HELP.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Missing data</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">User skips optional fields; flow still works.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Accessibility/usability checks</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Readability &amp; language</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Readable labels, contrast, and plain language.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Keyboard &amp; navigation</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Keyboard/tab navigation works for key actions.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Voice &amp; typed fallback</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Voice is optional; typed input always works.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Errors &amp; empty states</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Errors/empty states are clear and non-blaming.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">3-user test plan (task design)</h3>', unsafe_allow_html=True)
    st.caption(
        "The R_T1, R_T2, and R_T3 results below are system walkthroughs; they are not "
        "participant observations and are not counted in the synthesis."
    )
    tests = [
        {
            "user": "R_T1",
            "task": "Build a 90-day home-care plan from profile and identify one upcoming need.",
            "expected_tool_trace": "build_calendar -> public_reference_lookup/show_public_info",
            "observed": (
                "Saved Step 1 details: Metro / Apartment / Family, "
                "last AC service 4-6 months, last deep cleaning 7-12 months, plumbing issue None, "
                "and upcoming requirement Bathroom cleaning. Step 2 generated six private planning "
                "cues from saved details and public guidance, including Deep home cleaning due now, "
                "AC servicing in about 30 days, and Bathroom cleaning as a clearly labelled personal "
                "note. A Plumbing check cue was marked Not needed with no action suggested. "
                "build_calendar ran, but no tool_trace record was emitted for the plan-building step; "
                "public_reference_lookup appeared in Step 3, not in Step 2. No booking, message, "
                "upload, or account action occurred."
            ),
            "change_next_iteration": (
                "Emit a tool_trace record from the plan builder so the expected T1 trace is "
                "observable, and surface the saved \"upcoming requirement\" as a clearly labelled "
                "personal cue in the plan summary."
            ),
        },
        {
            "user": "R_T2",
            "task": "Use Need Decider for a vague issue and a clear AC issue.",
            "expected_tool_trace": "ask_clarifying_question for vague; route_need/public_reference_lookup for clear AC issue",
            "observed": (
                "Sent the vague input something feels off in my kitchen but not "
                "sure what. Need Decider returned route WAIT_AND_WATCH with confidence 0.2, used "
                "ask_clarifying_question, and showed two clarifying questions: What exactly is not "
                "working or concerning you? and When did you first notice it, and has it changed "
                "recently?. No service recommendation or private reminder was added. The assistant "
                "then sent the clear input AC not cooling since two days. Need Decider returned route "
                "UC_CATEGORY with confidence 0.95, used public_reference_lookup, matched AC Service, "
                "and showed a public Energy.gov AC-maintenance source with a why-not note. No booking, "
                "message, upload, or account action occurred."
            ),
            "change_next_iteration": (
                "Add a clearer \u201cwaiting for detail \u2014 no service cue added\u201d state for "
                "WAIT_AND_WATCH, and keep the two clarifying questions visible above the route "
                "summary so low-confidence answers are not read as recommendations."
            ),
        },
        {
            "user": "R_T3",
            "task": "Complete post-service reflection and download the private checklist.",
            "expected_tool_trace": "capture_reflection -> local checklist download; no upload",
            "observed": (
                "Entered \"AC service is done. The filter still looks dusty and I "
                "want a reminder in 60 days.\" and saved the service details. The app confirmed "
                "\"Insta Talk service details saved.\" and generated a reflection checklist with open "
                "topics \"AC maintenance timing\", \"Cleaning cadence\", and \"Pest prevention\", plus "
                "the follow-up question \"What home need might come up next in the next 30-90 days, "
                "based on what you noticed today?\". The capture_reflection trace was emitted with "
                "confidence 0.7. A local \"Download personal checklist (PDF)\" button appeared; the "
                "checklist downloaded a file. No booking, message, or account action occurred."
            ),
            "change_next_iteration": (
                "Add a short \"private \u2014 stays on this device, nothing uploaded\" label beside "
                "the checklist download, and show the saved reflection text under the generated "
                "topics so the output can be checked against what was captured."
            ),
        },
    ]
    plan_df = pd.DataFrame(tests).copy()
    plan_df.insert(0, "S.No.", range(1, len(plan_df) + 1))

    def _esc(v):
        return html.escape(str(v))

    header_cells = "".join(
        f'<th style="background:#EBDFF0;color:#500C6B;text-align:left;padding:10px 10px;border:1px solid #D9C7E2;font-weight:700;">{_esc(c)}</th>'
        for c in plan_df.columns
    )
    body_rows = []
    for _, row in plan_df.iterrows():
        tds = []
        for i, c in enumerate(plan_df.columns):
            weight = "700" if i == 0 else "400"
            tds.append(
                f'<td style="padding:9px 10px;border:1px solid #E6D9EA;color:#500C6B;font-weight:{weight};vertical-align:top;line-height:1.5;">{_esc(row[c])}</td>'
            )
        body_rows.append(f"<tr>{''.join(tds)}</tr>")
    table_html = f'''
    <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:12px 12px; background:#FFFFFF; margin-bottom:10px; overflow-x:auto;">
      <table style="width:100%; border-collapse:collapse; font-size:0.83rem; min-width:900px;">
        <thead><tr>{header_cells}</tr></thead>
        <tbody>{''.join(body_rows)}</tbody>
      </table>
    </div>
    '''
    st.markdown(table_html, unsafe_allow_html=True)

    xlsx_buf = io.BytesIO()
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter

        wb = Workbook()
        ws = wb.active
        ws.title = "Test plan"
        thin = Side(style="thin", color="500C6B")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        fill = PatternFill(start_color="EBDFF0", end_color="EBDFF0", fill_type="solid")
        header_font = Font(bold=True, color="500C6B")
        data_font = Font(color="500C6B")
        for col_idx, col_name in enumerate(plan_df.columns, start=1):
            cell = ws.cell(row=1, column=col_idx, value=str(col_name))
            cell.fill = fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        for row_idx, row in enumerate(plan_df.itertuples(index=False), start=2):
            for col_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=str(value))
                cell.fill = fill
                cell.font = Font(bold=(col_idx == 1), color="500C6B")
                cell.border = border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        for col_idx, col_name in enumerate(plan_df.columns, start=1):
            max_len = len(str(col_name))
            for v in plan_df[col_name].astype(str).head(20):
                max_len = max(max_len, min(len(v), 60))
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max(12, max_len + 2), 45)
        ws.freeze_panes = "A2"
        wb.save(xlsx_buf)
    except Exception:
        with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
            plan_df.to_excel(writer, index=False, sheet_name="Test plan")
    xlsx_bytes = xlsx_buf.getvalue()
    csv_bytes = plan_df.to_csv(index=False).encode("utf-8-sig")

    st.markdown(
        """
        <style>
        div.st-key-download_mvp_test_plan_xlsx button,
        div.st-key-download_mvp_test_plan_csv button {
            background-color: #500C6B !important;
            color: #FFFFFF !important;
            border: 1px solid #500C6B !important;
        }
        div.st-key-download_mvp_test_plan_xlsx button:hover,
        div.st-key-download_mvp_test_plan_csv button:hover {
            background-color: #6A2A84 !important;
            color: #FFFFFF !important;
            border: 1px solid #6A2A84 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    @st.fragment
    def _test_plan_downloads():
        d1, d2, _ = st.columns([2, 2, 4], gap="small")
        with d1:
            xlsx_clicked = st.download_button(
                "Download Test plan (XLSX)",
                data=xlsx_bytes,
                file_name="mvp_test_plan.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="download_mvp_test_plan_xlsx",
                use_container_width=True,
            )
        with d2:
            csv_clicked = st.download_button(
                "Download Test plan (CSV)",
                data=csv_bytes,
                file_name="mvp_test_plan.csv",
                mime="text/csv",
                key="download_mvp_test_plan_csv",
                use_container_width=True,
            )
        msg_col, _ = st.columns([2, 6])
        with msg_col:
            if xlsx_clicked:
                st.success("Test plan (XLSX) is downloaded.")
            if csv_clicked:
                st.success("Test plan (CSV) is downloaded.")

    _test_plan_downloads()

    st.markdown('<h3 style="color:#500C6B;">Test cards</h3>', unsafe_allow_html=True)
    for i, t in enumerate(tests, start=1):
        st.markdown(
            f"""
            <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
              <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px; flex-wrap:wrap;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.68rem;padding:2px 8px;border-radius:999px;font-weight:700;">{html.escape(str(t['user']))}</span>
                <span style="font-size:0.92rem; font-weight:700; color:#500C6B;">Test card {i}</span>
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Task</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['task']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Expected tool trace</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['expected_tool_trace']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Observed</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['observed']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Change for next iteration</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['change_next_iteration']))}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<h3 style="color:#500C6B;">Iteration 2 task cards</h3>', unsafe_allow_html=True)
    st.caption(
        "R_T4 through R_T13 below are local implementation checks, not participant "
        "observations; they are useful for verifying the new implementation, but they "
        "are not counted in the synthesis as user evidence."
    )
    iteration_2 = [
        {
            "user": "R_T4",
            "task": "Use guided intake with a routine answer, then with Possible urgency.",
            "expected_evidence": "guided_intake_plan route CARE_PLAN for routine; SEEK_IMMEDIATE_HELP for urgency",
            "observed": (
                "Selected AC Service, entered “airflow feels weaker”, and built the plan "
                "with Routine. guided_intake_plan returned a private care plan with "
                "confidence 0.77, source class public_guidance, freshness "
                "search_indexed_2026-11, match strength partial, and intake_paused=False. "
                "It produced review cues for AC filter cleaning in 30 days and AC servicing "
                "in 180 days, plus watch/note/decision-check steps. CARE_PLAN appeared as "
                "plan_item.route_hint and in the “Why not other routes” text, not as a "
                "top-level route field. Rebuilding with Possible urgency returned "
                "route=SEEK_IMMEDIATE_HELP, confidence 0.42, source class customer_input, "
                "freshness not_recorded, match strength none, and intake_paused=True. "
                "Category suggestions were paused and the steps said to pause category "
                "suggestions, use immediate help if there is a hazard, and return for a "
                "care plan once stable. No booking, message, or account action occurred."
            ),
        },
        {
            "user": "R_T5",
            "task": "Explain why one care-plan item has higher confidence than another using source class, freshness and match.",
            "expected_evidence": "confidence_v2 breakdown shown in the guidance tab; no overclaim",
            "observed": (
                "Compared two public-guidance review items with confidence_v2. Deep home "
                "cleaning scored 0.84 (higher): source class public_guidance weight 0.86, "
                "freshness updated_2025-01 weight 0.95, match partial weight 0.72. Pest "
                "control inspection scored 0.73 (moderate): source class public_guidance "
                "weight 0.86, freshness blocked_2026-11 weight 0.52, match partial weight "
                "0.72. Source class and match were the same, so the difference came from "
                "freshness: a source page dated 2025-01-31 outranked a source whose direct "
                "check was blocked in 2026-11. A further contrast with the Salon plan "
                "scored 0.47 (low) because it used customer_input (0.40), not_recorded "
                "freshness (0.55), and a template match (0.50), with no public basis. The "
                "“Why this guidance?” tab showed the confidence breakdown and "
                "public-source link where available; labels stayed higher, moderate, and "
                "low, and the copy described planning cues and review windows, not "
                "measured outcomes or service requirements."
            ),
        },
        {
            "user": "R_T6",
            "task": "Generate a reflection, build the continuity loop, add its review cue to Step 2 and download the summary.",
            "expected_evidence": "capture_reflection -> continuity_loop -> local JSON; no upload",
            "observed": (
                "Entered \"AC service is done. The filter still looks dusty and I want a "
                "reminder in 60 days.\" and generated the reflection checklist. It showed "
                "open topics AC maintenance timing, Cleaning cadence and Pest prevention, "
                "plus the follow-up question \"What home need might come up next in the "
                "next 30-90 days, based on what you noticed today?\". The capture_reflection "
                "trace was emitted with confidence 0.7. Building the continuity loop from "
                "that reflection and the routine AC care plan (confidence 0.77) returned "
                "completed_service AC Service, four monitor items led by \"Your note: "
                "airflow feels weaker\", private notes, and review window \"About 30 "
                "day(s): AC filter cleaning\". The plan_item carried route_hint CONTINUITY, "
                "status Review window, due_in_days 30, confidence 0.77, a \"Partial public "
                "basis\" coverage badge, evidence \"customer reflection plus public "
                "guidance\", and the Energy.gov source link. continuity_loop ran but "
                "emitted no tool_trace record (the audit lists it as \"called function "
                "(no tool_trace)\"). The add-review-cue action appended that plan_item "
                "to the Step 2 plan as a private CONTINUITY cue due in 30 days, with the "
                "confirmation \"Private review cue added to Step 2.\" The only summary "
                "download offered was \"Download continuity summary (PDF)\" "
                "(continuity_summary.pdf); no local JSON download for the continuity "
                "summary was present, so that part of the expected evidence was not "
                "observed. No upload, booking, message, or account action occurred."
            ),
        },
        {
            "user": "R_T7",
            "task": "Save the guided-intake and continuity leading checks, then explain what they can and cannot show.",
            "expected_evidence": "insta_talk_leading_indicator for guided_intake_check and continuity_loop_check; leading indicators only",
            "observed": (
                "Saved the guided-intake three-question check after the routine AC care "
                "plan: \"Could you name a plausible next need?\" = Yes, \"Is the review "
                "window clear?\" = Yes, and \"How confident do you feel now?\" = 3/5. The "
                "trace record used chosen_tool insta_talk_leading_indicator with "
                "reason guided_intake_check, flow guided_intake, "
                "user_input_length 0, and fields next_need_recall Yes, "
                "review_window_clarity Yes, confidence_rating 3. An \"Intake check "
                "snapshot for the session\" table appeared with Next Need, Review Window "
                "and Confident Now columns, local XLSX and CSV download buttons, and the "
                "confirmation \"Intake check details saved.\" Saved the continuity check "
                "after the continuity loop: \"Could you name what to monitor?\" = Yes, "
                "\"Is the review window clear?\" = Yes, and \"How useful is this private "
                "summary?\" = 3/5. Its trace record also used "
                "insta_talk_leading_indicator, with reason continuity_loop_check, "
                "flow continuity_loop, user_input_length 0, and fields "
                "monitor_clarity Yes, review_window_clarity Yes, "
                "usefulness_rating 3. A \"Saved continuity check snapshot for the "
                "session\" table appeared with Monitor, Review Window and Private Summary "
                "columns, local XLSX and CSV downloads, and the confirmation "
                "\"Continuity check details saved.\" Both records sat in the same "
                "anonymous session as the earlier guided_intake_built and "
                "continuity_loop_built indicators (AC Service, confidence 0.77, public "
                "basis, Partial public basis coverage). Reset controls were available for "
                "both checks and clear the saved local record. These indicators can show "
                "self-reported recall, clarity, confidence and usefulness, that a plan or "
                "loop was built, and that snapshots were exported locally, with no "
                "personal text stored (user_input_length 0) and no account linkage. "
                "They cannot show whether a need actually arose later, whether the user "
                "returned and booked within 90 days, or any measured outcome; no booking, "
                "message, upload, or account action occurred."
            ),
        },
        {
            "user": "R_T8",
            "task": "Use a quick prompt in Step 3, then open the session summary, edit the answers and reset guided notes.",
            "expected_evidence": "quick_prompt_0 -> chat turn; session summary shows service, change, timing and review window",
            "observed": (
                "Tapped quick_prompt_0 (\"AC not cooling\") in Step 3. It replaced the "
                "chat with a two-message turn: the user text and the assistant reply "
                "appeared in the inline quick-prompt preview, with the caption \"Tool "
                "used this turn: public_reference_lookup · Route: UC_CATEGORY · "
                "Confidence: 0.95\" and a public-reference note linking to the "
                "Energy.gov AC-maintenance page. The tool trace was emitted with "
                "chosen_tool public_reference_lookup, reason \"Matched core category "
                "AC Service\", user_input_length 14, route UC_CATEGORY and "
                "confidence 0.95. \"Clear Quick prompts\" was available to reset the "
                "chat. Step 3 offered only \"Session export\" with \"Download Insta Talk "
                "session (PDF)\" (insta_talk_session.pdf), which contains the "
                "conversation turns and tool/route/confidence lines; no dedicated "
                "session-summary panel showing service, change, timing and review window "
                "was present. Those four fields were visible only in the Step 2 "
                "care-plan display (\"Care plan for AC Service\", the \"Built from your "
                "answers\" caption, and the \"Review around this time\" column). No "
                "\"Edit guided answers\" or \"Reset guided notes\" button was rendered "
                "in any step; the _edit_guided_answers() helper exists in code but is "
                "not wired to a control, and app.py carries CSS selectors for those "
                "button titles without a matching rendered button. The available reset "
                "paths were \"Reset guided care plan\" in Step 2 (clears the built plan "
                "and returns the three inputs to defaults), \"Clear Quick prompts\" in "
                "Step 3, and \"Reset\" for the service note in Step 4. No upload, "
                "booking, message, or account action occurred."
            ),
        },
    ]
    for i, t in enumerate(iteration_2, start=1):
        st.markdown(
            f"""
            <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
              <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px; flex-wrap:wrap;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.68rem;padding:2px 8px;border-radius:999px;font-weight:700;">{html.escape(str(t['user']))}</span>
                <span style="font-size:0.92rem; font-weight:700; color:#500C6B;">Iteration 2 test card {i}</span>
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Task</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['task']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Expected evidence</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['expected_evidence']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; grid-column:1 / -1;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Observed</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['observed']))}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<h3 style="color:#500C6B;">Iteration 3 task cards</h3>', unsafe_allow_html=True)
    iteration_3 = [
        {
            "user": "R_T9",
            "task": "Save an anonymous home profile, open the saved home snapshot and download XLSX and CSV.",
            "expected_evidence": "S. No. home snapshot; side-by-side XLSX/CSV; no name, phone, address or invoice",
            "observed": (
                "Saved an anonymous home profile in Step 1 with \"Save home details\"; the "
                "confirmation \"Home details saved. Step 2 is ready.\" appeared. The "
                "\"Saved home snapshot for the session\" expander then showed a table "
                "with columns S. No., Section, Field and Value and 14 numbered rows: 7 "
                "Profile questions and 7 Household history fields. The values in this "
                "check were Metro, Apartment, Family, AC Service, AC Service, 2-3, "
                "Reactive, 4-6 months, 7-12 months, Not sure, Not sure, None, Bathroom "
                "cleaning, and a blank for the optional no-need field. No name, phone, "
                "address, flat number or invoice field or value appeared; the only "
                "free-text field was the optional upcoming-need note, filled here with "
                "\"Bathroom cleaning\". Below the table, \"Download home snapshot (XLSX)\" "
                "and \"Download home snapshot (CSV)\" sat side by side in one horizontal "
                "row, producing home_snapshot_2026-11-30.xlsx and "
                "home_snapshot_2026-11-30.csv. Clicking each produced the confirmation "
                "\"Home snapshot (XLSX) is downloaded.\" or \"Home snapshot (CSV) is "
                "downloaded.\" The save wrote only to session state and the exports were "
                "local file downloads; no upload, booking, message, or account action occurred."
            ),
        },
        {
            "user": "R_T10",
            "task": "Run guided intake, build a next-cycle care plan, then open the Intake check snapshot and explain one confidence badge.",
            "expected_evidence": "guided_intake_plan -> CARE_PLAN; intake check snapshot; why/basis/source/confidence visible",
            "observed": (
                "Ran guided intake in Step 2 with recently completed service AC Service, "
                "change \"filter still looks dusty\", and timing Routine, then clicked "
                "\"Build guided care plan\". The build returned \"Care plan for AC Service\" "
                "with the caption \"Built from your answers: Routine · filter still looks "
                "dusty\", a route hint of CARE_PLAN, and the reason \"A single route today is "
                "less useful than a private care plan built from public guidance.\" The build "
                "emitted a leading-indicator trace with reason guided_intake_built, flow "
                "guided_intake, category AC Service, timing Routine, paused false, confidence "
                "0.77, source_class public_guidance, freshness search_indexed_2026-11, "
                "match_strength partial and user_input_length 0; no separate chosen_tool "
                "guided_intake_plan trace record was emitted. The plan showed the 90-day plan, "
                "Need cues, Category awareness, Decision confidence, Route choice and \"Why "
                "this guidance?\" tabs, review windows of about 30 days for AC filter cleaning "
                "and 180 days for AC servicing, and a \"Download Next-cycle care plan (PDF)\" "
                "button. The \"Why this guidance?\" tab showed source class public_guidance, "
                "freshness search_indexed_2026-11, partial match, confidence moderate 0.77 from "
                "source class weight 0.86, freshness weight 0.68 and match weight 0.72, plus "
                "the public source https://www.energy.gov/energysaver/maintaining-your-air-conditioner "
                "and the note that the service name stays in session only. One badge, \"Partial "
                "public basis\", appeared next to the 30-day AC filter cleaning cue and the "
                "\"Dusty airflow or reduced cooling\" need cue; its note read \"Source found "
                "in a public search index; direct fetch was not confirmed.\" That badge explains "
                "the public-basis strength of the item, not a verified live fetch, measured "
                "outcome or provider quality. In the Quick check, \"Could you name a plausible "
                "next need?\" = Yes, \"Is the review window clear?\" = Yes and \"How confident "
                "do you feel now?\" = 4/5, then \"Save intake check\" produced \"Intake check "
                "details saved.\" The \"Intake check snapshot for the session\" expander showed "
                "a table with columns S. No., Next Need, Review Window and Confident Now and the "
                "row 1 / Yes / Yes / 4/5, with side-by-side \"Download Intake check (XLSX)\" and "
                "\"Download Intake check (CSV)\" buttons producing intake_check_2026-11-30.xlsx "
                "and intake_check_2026-11-30.csv; a \"Reset intake check\" control was available. "
                "The save added a second trace record with reason guided_intake_check, "
                "next_need_recall Yes, review_window_clarity Yes, confidence_rating 4 and "
                "user_input_length 0 in the same anonymous session. These are self-reported "
                "leading indicators and local exports only; no booking, message, upload, or "
                "account action occurred."
            ),
        },
        {
            "user": "R_T11",
            "task": "Use a Quick prompt and browser voice for one need, then read the reply aloud and download the session PDF.",
            "expected_evidence": "quick_prompt_N -> chat turn; voice transcript visible; typed input still works; local PDF only",
            "observed": (
                "Tapped quick_prompt_1 (\"Tap dripping\") in Step 3. It replaced the chat with a "
                "two-message user/assistant turn in the inline quick-prompt preview, with the "
                "caption \"Tool used this turn: public_reference_lookup · Route: UC_CATEGORY · "
                "Confidence: 0.7\". The trace recorded chosen_tool public_reference_lookup, "
                "reason \"Matched core category Plumbing\", user_input_length 12, route "
                "UC_CATEGORY and confidence 0.7. The browser voice strip was mounted with the "
                "buttons \"🎙 Speak your need\" and \"🔊 Read reply\", the status \"Browser "
                "voice is optional. Typing always works.\", and the caption \"Voice is "
                "processed by your browser. You can switch to typing anytime.\" Its JavaScript "
                "uses browser SpeechRecognition with language en-IN, shows \"Listening…\", stores "
                "the finished transcript and triggers a rerun, and uses browser speechSynthesis "
                "to read the latest plain-text reply up to 900 characters. In this local check "
                "no microphone transcript or audible playback was captured, so no voice "
                "transcript was visible; the status explicitly falls back to typed input when "
                "browser voice is unavailable. Typed input still worked: entering \"Tap dripping "
                "in the kitchen\" in \"Add context for this mode (optional)\" and clicking "
                "\"Send to Insta Talk\" replaced the chat with a new user/assistant turn, and the "
                "trace added a second public_reference_lookup / UC_CATEGORY / 0.7 entry with "
                "user_input_length 27. \"Clear Quick prompts\" and \"Clear Insta Talk modes\" "
                "remained available. With chat present, \"Session export\" offered only "
                "\"Download Insta Talk session (PDF)\" (insta_talk_session.pdf), built locally "
                "from the conversation turns with Tool/Route/Confidence lines; clicking it "
                "produced \"Insta Talk session (PDF) is downloaded.\" No upload, booking, "
                "message, or account action occurred."
            ),
        },
        {
            "user": "R_T12",
            "task": "Choose 'No service needed right now', then separately ask for a care-plan reminder to Step 2.",
            "expected_evidence": "NO_ACTION with no reminder for no-need; care-plan answer offers Add private reminder to Step 2",
            "observed": (
                "Tapped quick_prompt_6 (\"No need right now\") in Step 3. The reply showed "
                "\"Insta Talk mode: No action\", \"Route: NO_ACTION\", \"Confidence: 0.95\", "
                "and \"No action added. No reminder created. You can return if the situation "
                "changes. Why not other routes: A reminder or suggestion would add noise when "
                "you have said no service is needed.\" The caption read \"Tool used this turn: "
                "route_need · Route: NO_ACTION · Confidence: 0.95\", and the trace recorded "
                "chosen_tool route_need, reason \"User explicitly reported no need\", "
                "user_input_length 28, route NO_ACTION and confidence 0.95. No \"Add private "
                "reminder to Step 2\" button appeared in that turn. Separately, switched to "
                "the Care plan mode and sent the typed request \"AC Service\" through "
                "\"Send to Insta Talk\". That reply used route CARE_PLAN with confidence 0.77 "
                "and chosen_tool insta_talk_care_plan, with the reason \"Here is a private "
                "next-cycle care plan for AC Service\" and the why-not note \"A single route "
                "today is less useful than a private care plan built from public guidance.\" "
                "Its turn offered the button \"Add private reminder to Step 2\". Clicking it "
                "produced \"Private cue added to the Step 2 plan.\" and added one session-only "
                "cue: \"AC filter cleaning\", status \"Review window\", due in 30 days, "
                "confidence 0.77, route_hint CARE_PLAN, basis \"Clean or replace filters "
                "regularly to maintain airflow and efficiency.\", public source "
                "https://www.energy.gov/energysaver/maintaining-your-air-conditioner, and a "
                "\"Partial public basis\" coverage badge with the note \"Source found in a "
                "public search index; direct fetch was not confirmed.\" The no-need turn "
                "created no reminder, and the care-plan reminder was only a local planning "
                "cue in session state; no upload, booking, message, or account action occurred."
            ),
        },
        {
            "user": "R_T13",
            "task": "Complete aftercare, build the continuity loop, add its review cue to Step 2, save Quick feedback and use Back to Step 1.",
            "expected_evidence": "continuity_loop -> Step 2 review cue; feedback snapshot; Completed state; no automatic redirect",
            "observed": (
                "In Step 4, entered \"AC service is done. The filter still looks dusty and I "
                "want a reminder in 60 days.\" and clicked \"Aftercare check\". The result was "
                "route AFTERCARE with confidence 0.7 and the reason \"After a service, a short "
                "private check helps you notice what changed. Use this to build continuity "
                "without taking any external action. Why not other routes: A new route is not "
                "needed yet; observation and a private checklist come first.\" It gave the "
                "private aftercare checklist \"Write down what looks better and what still "
                "feels unresolved.\", \"Note anything you want to remember for the next 90 "
                "days.\", \"Keep the checklist private; no message is sent from this app.\", a "
                "public reference for AC Service (basis \"Cooling performance, servicing and "
                "filter care\", source https://www.energy.gov/energysaver/maintaining-your-air-conditioner), "
                "and the clarifying question \"What should I remember for next time?\" Clicking "
                "\"Generate reflection checklist\" produced open topics \"AC maintenance "
                "timing\", \"Cleaning cadence\", and \"Pest prevention\", the follow-up "
                "question \"What home need might come up next in the next 30-90 days, based on "
                "what you noticed today?\", and a \"Download personal checklist (PDF)\" button. "
                "Clicking \"Build continuity loop\" produced a continuity loop with completed "
                "service AC Service, monitor and private-note sections, review window \"About "
                "30 day(s): AC filter cleaning\", coverage badge \"Partial public basis\" with "
                "the note \"Source found in a public search index; direct fetch was not "
                "confirmed.\", route_hint CONTINUITY, confidence 0.77, and a quiet "
                "leading-indicator trace with reason continuity_loop_built, completed_service "
                "AC Service, review_source public, confidence 0.77 and coverage \"Partial "
                "public basis\". Clicking \"Add review cue to Step 2 plan\" produced \"Private "
                "review cue added to Step 2.\" and added one session-only cue: \"AC filter "
                "cleaning\", status \"Review window\", due in 30 days, confidence 0.77, "
                "route_hint CONTINUITY, basis \"Clean or replace filters regularly to "
                "maintain airflow and efficiency.\", public source "
                "https://www.energy.gov/energysaver/maintaining-your-air-conditioner, and the "
                "same \"Partial public basis\" coverage badge; the continuity review notice "
                "became \"AC filter cleaning\". For Quick feedback, set \"Was this useful?\" = "
                "Yes, \"Did this match a real need?\" = Yes, \"Was the route clear?\" = Partly, "
                "and \"Will you revisit this assistant later?\" = Maybe, then clicked \"Save "
                "feedback\". That produced \"Feedback check details saved.\" and \"Step 4 "
                "completed.\", the session remained on Step 4 with no automatic redirect, the "
                "stepper showed Step 4 as completed, and the \"Saved feedback snapshot for the "
                "session\" expander showed a table with columns S. No., Useful, Real Need, "
                "Route Clear, Assistant Later and the row 1 / Yes / Yes / Partly / Maybe, "
                "with side-by-side \"Download feedback continuity (XLSX)\" and \"Download "
                "feedback continuity (CSV)\" buttons producing feedback_continuity_2026-11-30.xlsx "
                "and feedback_continuity_2026-11-30.csv. Clicking \"Back to Step 1\" then "
                "moved the session to Step 1 and cleared the saved profile, history, plan, and "
                "feedback; no automatic redirect occurred and no exception was raised. All of "
                "this stayed local to the session; no upload, booking, message, or account "
                "action occurred."
            ),
        },
    ]
    for i, t in enumerate(iteration_3, start=1):
        st.markdown(
            f"""
            <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
              <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px; flex-wrap:wrap;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.68rem;padding:2px 8px;border-radius:999px;font-weight:700;">{html.escape(str(t['user']))}</span>
                <span style="font-size:0.92rem; font-weight:700; color:#500C6B;">Iteration 3 test card {i}</span>
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Task</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['task']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Expected evidence</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['expected_evidence']))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px; grid-column:1 / -1;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Observed</div>
                  <div style="font-size:0.84rem; line-height:1.55; color:#3B4C57;">{html.escape(str(t['observed']))}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<h3 style="color:#500C6B;">Synthesis</h3>', unsafe_allow_html=True)

    def _profile_card(source_label: str, title: str, items: list[tuple[str, str]]) -> str:
        rows = "".join(
            (
                '<div style="margin-bottom:12px;">'
                f'<div style="font-size:12px; font-weight:700; color:#500C6B;">{html.escape(label)}</div>'
                f'<div style="margin-top:3px; font-size:12px; line-height:1.7; color:#52606A;">{body}</div>'
                '</div>'
            )
            for label, body in items
        )
        return (
            '<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px; padding:22px; height:100%;">'
            f'<div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:10px;">{html.escape(source_label)}</div>'
            f'<h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">{html.escape(title)}</h2>'
            f'{rows}'
            '</div>'
        )

    def _bullets(items: list[str]) -> str:
        return "".join(f"<div style='margin:0 0 6px 0;'>• {html.escape(x)}</div>" for x in items)

    if len(completed) >= 3:
        successful = int((completed["task_success"].str.lower().isin({"yes", "pass", "success", "true"})).sum())
        useful = int((completed["feedback_useful"].str.lower().isin({"yes", "mostly", "true"})).sum())
        relevance = int((completed["feedback_relevance"].str.lower().isin({"yes", "mostly", "true"})).sum())
        changes = [x for x in completed["change_next_iteration"].tolist() if _filled(x)]
        left_card = _profile_card(
            "Synthesis 01",
            "Recorded outcomes",
            [
                ("Task completion", f"{successful}/{len(completed)} recorded as successful."),
                ("Usefulness", f"{useful}/{len(completed)} positive responses."),
                ("Relevance", f"{relevance}/{len(completed)} positive responses."),
                ("Evidence rule", "Counts come only from completed rows in the local test log; no placeholder is counted."),
            ],
        )
        right_card = _profile_card(
            "Synthesis 02",
            "Changes proposed for next iteration",
            [
                ("Next-iteration changes", _bullets(changes[:5]) if changes else "<div style='margin:0;'>• No changes recorded in the completed rows.</div>"),
            ],
        )
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown(left_card, unsafe_allow_html=True)
        with c2:
            st.markdown(right_card, unsafe_allow_html=True)
    else:
        worked = [
            "Guided intake returned confidence-scored care plans (0.77 moderate) with source class, freshness, match and public-source links; urgency paused categories and routed to SEEK_IMMEDIATE_HELP.",
            "Confidence v2 made provenance differences explicit (freshness 0.95 vs blocked 0.52) while keeping labels higher, moderate and low.",
            "Continuity loop converted a reflection into a Step 2 review cue (AC filter cleaning, 30 days) with a coverage badge and local PDF.",
            "Leading indicators captured self-reported recall, clarity, confidence and usefulness with user_input_length 0 and local XLSX/CSV snapshots.",
            "Quick prompts produced chat turns with tool, route and confidence captions; typed input continued to work beside browser voice.",
            "Anonymous home and feedback snapshots captured only broad categories and relative timings, with side-by-side XLSX/CSV downloads and no PII fields.",
            "No-action correctly created no reminder, while a separate care-plan request could add a private Step 2 cue.",
            "No booking, message, upload or account action was attempted in any checked path.",
        ]
        feedback = [
            "No completed participant rows exist yet; the synthesis does not count system walkthroughs or local implementation checks as user evidence.",
            "The only feedback-like data so far are self-reported leading checks (intake confidence 3-4/5, continuity usefulness 3/5) and one simulated Quick feedback form (Yes / Yes / Partly / Maybe), not target-segment users.",
            "The app captures usefulness, real-need match, route clarity and revisit intent, but these need real participants before product decisions.",
        ]
        issues = [
            "build_calendar and continuity_loop did not emit tool_trace records; audit evidence lists continuity_loop as a called function without a trace.",
            "No dedicated session-summary panel showed service, change, timing and review window; those fields appeared only in the Step 2 care-plan display.",
            "Edit guided answers and reset guided notes controls were absent even though the helper and CSS selectors exist.",
            "Browser voice could not be exercised in this local check; only the mounted controls and typed fallback were verified.",
            "The continuity summary had only a PDF export, not the local JSON download expected by one test card.",
            "Some expected evidence was only partly observed: guided_intake_plan appeared as a CARE_PLAN route hint rather than a chosen_tool trace, and voice transcript visibility was not demonstrated.",
        ]
        changes = [
            "Emit tool_trace records from the plan builder and continuity loop.",
            "Add or relabel a session summary with service, change, timing and review window, and wire or remove the unused edit/reset controls.",
            "Add a local JSON or CSV export for the continuity summary.",
            "Exercise browser voice with real users and devices while keeping typed input.",
            "Populate completed test rows with target-segment participants before claiming product-level findings.",
            "Keep confidence labels as planning-cue provenance, not measured outcomes.",
            "Retain the no-action path and separate care-plan reminder flow.",
        ]
        left_card = _profile_card(
            "Synthesis 01",
            "What worked well",
            [
                ("What worked well (local implementation checks)", _bullets(worked)),
                ("User feedback on usefulness / relevance", _bullets(feedback)),
            ],
        )
        right_card = _profile_card(
            "Synthesis 02",
            "Issues and next iteration",
            [
                ("What did not work / issues identified", _bullets(issues)),
                ("Changes proposed for next iteration", _bullets(changes)),
            ],
        )
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown(left_card, unsafe_allow_html=True)
        with c2:
            st.markdown(right_card, unsafe_allow_html=True)

    st.markdown('<h3 style="color:#500C6B;">Finding confidence level</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">High</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Repeated across multiple participants/tasks with consistent evidence.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Medium</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Seen more than once or supported by trace + observation, but limited sample.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Low</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Single occurrence, walkthrough-only, or conflicting evidence.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Debrief template</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; gap:10px;">
            <div style="display:flex; gap:12px; align-items:flex-start; background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="min-width:28px; height:28px; border-radius:999px; background:#500C6B; color:#FFFFFF; display:flex; align-items:center; justify-content:center; font-size:0.72rem; font-weight:700;">1</div>
              <div><div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:2px;">Top 3 issues observed</div><div style="font-size:0.82rem; color:#3B4C57; line-height:1.55;">Capture the highest-impact issues users faced during the session.</div></div>
            </div>
            <div style="display:flex; gap:12px; align-items:flex-start; background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="min-width:28px; height:28px; border-radius:999px; background:#500C6B; color:#FFFFFF; display:flex; align-items:center; justify-content:center; font-size:0.72rem; font-weight:700;">2</div>
              <div><div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:2px;">What surprised us</div><div style="font-size:0.82rem; color:#3B4C57; line-height:1.55;">Note unexpected behaviors, assumptions, or user reactions.</div></div>
            </div>
            <div style="display:flex; gap:12px; align-items:flex-start; background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="min-width:28px; height:28px; border-radius:999px; background:#500C6B; color:#FFFFFF; display:flex; align-items:center; justify-content:center; font-size:0.72rem; font-weight:700;">3</div>
              <div><div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:2px;">What worked well</div><div style="font-size:0.82rem; color:#3B4C57; line-height:1.55;">Highlight flows, cues, or copy that helped users complete tasks.</div></div>
            </div>
            <div style="display:flex; gap:12px; align-items:flex-start; background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="min-width:28px; height:28px; border-radius:999px; background:#500C6B; color:#FFFFFF; display:flex; align-items:center; justify-content:center; font-size:0.72rem; font-weight:700;">4</div>
              <div><div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:2px;">Decisions</div><div style="font-size:0.82rem; color:#3B4C57; line-height:1.55;">Decide what to fix now, move to next iteration, or backlog.</div></div>
            </div>
            <div style="display:flex; gap:12px; align-items:flex-start; background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="min-width:28px; height:28px; border-radius:999px; background:#500C6B; color:#FFFFFF; display:flex; align-items:center; justify-content:center; font-size:0.72rem; font-weight:700;">5</div>
              <div><div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:2px;">Changes to next test script/tasks</div><div style="font-size:0.82rem; color:#3B4C57; line-height:1.55;">List script/task updates to improve the next test round.</div></div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Test-data/export section</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">MVP test log</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Location:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>data/mvp_test_results.csv</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Format:</b> CSV &nbsp;|&nbsp; <b>Status:</b> When populated</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Task outcomes, observations, feedback, next-iteration notes.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Tool trace</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Location:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/tool_trace.jsonl</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Format:</b> JSONL &nbsp;|&nbsp; <b>Status:</b> When captured</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Tool calls/routes/confidence evidence for test sessions.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">MVP feedback/events</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Location:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/mvp_feedback.jsonl</span> / <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/mvp_events.jsonl</span></div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Format:</b> JSONL &nbsp;|&nbsp; <b>Status:</b> If present</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">In-app feedback and event logs.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">04</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Session snapshots/exports</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Location:</b> Local app downloads (XLSX/CSV/PDF)</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Format:</b> XLSX/CSV/PDF &nbsp;|&nbsp; <b>Status:</b> Local only</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Participant-visible artifacts for planning/continuity/feedback.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">05</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Synthesis/report notes</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Location:</b> <span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>views/7_MVP_Testing.py</span> / team notes</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57; margin-bottom:6px;"><b>Format:</b> UI/MD &nbsp;|&nbsp; <b>Status:</b> Ongoing</div>
              <div style="font-size:0.82rem; line-height:1.55; color:#3B4C57;">Consolidated findings and decisions.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">06</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Export rules</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">
                • Anonymized only (R01-style IDs); no PII/screenshots/invoices/personal documents.<br>
                • Keep raw notes and exported artifacts consistent (same participant/task IDs).<br>
                • Do not overwrite evidence; append dated notes/files when iterating.
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Evidence capture checklist</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">01</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">Before session</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">
                • Confirm consent/privacy note and anonymized participant ID (R01-style).<br>
                • Confirm device/browser and typed-input fallback; note if voice is available.<br>
                • Prepare task cards, timer, observation sheet, and export locations.
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">02</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">During session</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">
                • Record task success/partial/fail and time-on-task.<br>
                • Capture confusion points, errors, help needed, and recovery behavior.<br>
                • Note trust concerns, false positives/negatives, and "felt pushy?" moments.<br>
                • Save key anonymized quotes and map them to task IDs.
              </div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:12px 12px;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 7px;border-radius:999px;font-weight:700;">03</span>
                <span style="font-size:0.84rem;font-weight:700;color:#500C6B;">After session</span>
              </div>
              <div style="font-size:0.82rem; line-height:1.7; color:#3B4C57;">
                • Capture tool trace (<span style='background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;'>outputs/tool_trace.jsonl</span>) and relevant app exports/snapshots.<br>
                • Record post-test ratings (clarity, confidence, usefulness, trust, revisit intent).<br>
                • Tag severity (Critical/Major/Minor) and D2-D5/metric traceability.<br>
                • Confirm no PII was collected; no booking/payment/messaging/account actions were attempted.<br>
                • Do not fill placeholders with invented observations.
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


render()
