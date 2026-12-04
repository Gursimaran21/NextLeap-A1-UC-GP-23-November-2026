"""Problem definition page. Respect docs/constraints.md (C1)."""

from __future__ import annotations

import base64

import streamlit as st

from src import config


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-11.png"


def _header_html() -> str:
    """Inline the HCA-LOGO-11 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "Problem Definition</h1>"
        "</div>"
    )


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("Customer-side continuity problem. Not a bad-experience problem. Not an offer/pricing problem.")

    st.markdown('<h3 style="color:#500C6B;">Evolution chain</h3>', unsafe_allow_html=True)
    steps = [
        ("Business Metric", "Track 90-day repeat completion rate for eligible core-category customers (exclude&nbsp;InstaHelp/redos/warranty/refunds)."),
        ("Product Outcomes", "Improve D2-D5: need recognition, mental availability, category consideration, and choice confidence."),
        ("AI Discovery", "Use public corpus signals to identify continuity/decision gaps (directional, not causal)."),
        ("Primary Research", "Validate/challenge signals with anonymized interviews and real workarounds/barriers."),
        ("Problem Definition", "Frame the customer-side continuity gap: missed genuine next needs within 90 days (not price/quality-only)."),
        ("MVP/Test", "Test Insta Talk's four-step customer-side flow for clarity, confidence, and next-step action."),
    ]
    title_cols = st.columns(len(steps))
    for i, (col, (title, _)) in enumerate(zip(title_cols, steps)):
        col.markdown(f"<div style='color:#500C6B; font-weight:700;'>{i+1}. {title}</div>", unsafe_allow_html=True)

    detail_cols = st.columns(len(steps))
    for col, (_, detail) in zip(detail_cols, steps):
        col.markdown(
            f"<div style='min-height:84px; color:#500C6B; font-size:0.85rem; line-height:1.4;'>{detail}</div>",
            unsafe_allow_html=True,
        )

    arrow_cols = st.columns(len(steps))
    for col in arrow_cols:
        col.markdown(
            "<div style='color:#500C6B; font-size:1.1rem; font-weight:700; margin-top:0px;'>→</div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div style="background-color:#EBDFF0; color:#500C6B; padding:12px 16px; border-radius:8px; border-left:4px solid #500C6B; font-size:0.9rem;">'
        'Business Metric -> Product Outcomes -> AI Discovery -> Primary Research -> Problem Definition -> MVP/Test. '
        'Each step narrows from metric movement to a testable customer-side problem.'
        '</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    st.error("Explicit callout: This is **not** a bad-experience/quality-only problem, and **not** an offer/discount/pricing problem (C1).")

    st.markdown('<h3 style="color:#500C6B;">Structured problem statement</h3>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>One-line problem / HMW</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Problem:</strong> {config.SEGMENT_NAME} often miss a genuine next home need within 90 days because post-service continuity, need recognition, and decision confidence are weak.<br><br><strong>HMW:</strong> How might we help eligible post-service customers recognize and plan genuine next home needs within 90 days with calm, trustworthy guidance - without discounts, spam, or booking pressure?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Who (persona/segment detail)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Eligible Urban Company customers who completed one core-category anchor service and may need another core-category service within 90 days.<br><br><strong>Persona detail (TBD):</strong> first-time vs repeat core-category customer, city tier, household type, home ownership/rental context.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Trigger moment</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Service is completed (post-service closure), then a new symptom/need appears (or is missed) during the next 90-day window.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Frequency &amp; severity</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Frequency:</strong> TBD (needs instrumented data/interview validation).<br><strong>Severity:</strong> Medium-high for users (stress, delay, wrong/late action); medium-high for business (missed genuine repeat) - directional, TBD.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>Evidence</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Metric framing (Observed):</strong> 90-day repeat completion rate for eligible core-category customers; excludes InstaHelp/redos/warranty/refunds.<br><strong>Discovery Engine (Observed, directional):</strong> Public corpus signals show planning/trust/category-decision gaps.<br><strong>User research (Observed, small sample):</strong> Anonymized interviews show continuity/workaround/decision barriers.<br><strong>Internal baseline/impact (TBD):</strong> Actual repeat baseline and segment-level lift.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">06</span>Impact</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Customer impact:</strong> Missed maintenance, last-minute stress, uncertainty about DIY/local/wait/UC, delayed action.<br><strong>Business impact:</strong> Lower 90-day repeat completion and missed genuine repeat demand (repeat share context: ~{config.REPEAT_NTV_PCT}% NTV from repeat customers, as given; causal impact TBD).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">07</span>Desired outcome / success signal</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Leading:</strong> Better need recognition, category clarity, route confidence, plan/review-cue completion (D2-D5).<br><strong>Lagging:</strong> Higher 90-day repeat completion rate for eligible customers (guardrailed metric).<br><strong>"Solved" looks like:</strong> Users take timely, confident next steps for genuine needs without pressure.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">08</span>Constraints</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>C1:</strong> No discounts/coupons/membership/pricing/professional-pay changes; no booking/payment/messaging/account actions in MVP.<br><strong>C2:</strong> Customer-side only; no ops/partner allocation/SLA changes.<br><strong>C3:</strong> Public data only; no PII or logged-in scraping.<br><strong>Non-goals:</strong> No bad-experience-only framing; no InstaHelp scope.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">09</span>Key assumptions &amp; risks</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Assumptions:</strong> Genuine next needs occur in 90 days; users want calm planning/decision help; guidance can improve confidence without pushing bookings.<br><strong>Risks:</strong> False needs, reminder fatigue, low trust, wrong guidance, metric gaming, scope creep into offers/ops.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">10</span>Validation plan</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Validate problem with Discovery Engine evidence, anonymized interviews, and MVP usability tests. Track D2-D5 leading signals and guardrailed 90-day repeat outcome (instrumentation TBD).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">11</span>Why now / urgency</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">The 90-day post-service window is a natural moment where continuity can be improved with low-risk customer-side support before users drift to memory/local/DIY defaults.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">12</span>Current alternatives &amp; why they fail</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Memory/ad hoc:</strong> easy to forget until urgent.<br><strong>WhatsApp/local vendor:</strong> fast/familiar but inconsistent and not structured for next-need planning.<br><strong>Neighbours/family:</strong> helpful but subjective and context-specific.<br><strong>DIY/ignore:</strong> can delay or worsen issues when scope is unclear.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">13</span>Cost of inaction</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>User:</strong> stress, delayed fixes, avoidable escalation, low confidence.<br><strong>Business:</strong> missed genuine repeat, weaker mental availability, lower trust/continuity.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">14</span>Confidence level per claim</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Observed (project context):</strong> 90-day repeat target metric (guardrailed).<br><strong>Observed (directional):</strong> Continuity/decision gaps in public signals.<br><strong>Inferred (needs validation):</strong> Not primarily a discount/ops problem.<br><strong>TBD:</strong> MVP will improve 90-day repeat.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">15</span>Primary evidence snippet</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">"Once the technician finished and left, I didn't really think about when the next service should be until summer heat hit." (R01, anonymized interview)</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">16</span>Scope boundary (in/out)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>In:</strong> Customer-side planning, need recognition, category/decision guidance, aftercare continuity in 90-day window.<br><strong>Out:</strong> Discounts/pricing, booking/transactions, ops/partner changes, internal/private data, InstaHelp/redos/warranty/refunds.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">17</span>Decision to make</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Should we invest in a customer-side continuity MVP (Insta Talk) to improve D2-D5 and test impact on 90-day repeat?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">18</span>Owner / next step</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>Owner:</strong> Product/Research/Design/Data (TBD).<br><strong>Next step:</strong> Run MVP usability tests + continue anonymized interviews; define instrumentation for D2-D5 signals and guardrailed 90-day repeat (TBD).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">19</span>Problem priority/severity</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">High priority because it sits directly on the 90-day repeat outcome and can be tested with a low-risk, customer-side MVP within C1/C2/C3.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">20</span>Guardrail metrics</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">90-day repeat completion rate (primary outcome, guardrailed). False-need perception, reminder fatigue, trust-negative feedback. No increase in unsafe/incorrect guidance signals. No C1/C2/C3 violations.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">21</span>Dependencies/blockers</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Interview recruitment/sample quality. Public-evidence coverage and freshness. MVP instrumentation/analytics (TBD). Product/design/engineering capacity (TBD).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">22</span>Risks of solving it wrong</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Creating false urgency or reminder fatigue. Reducing trust with generic or overconfident guidance. Solving the wrong wedge (price/ops) instead of continuity. Driving activity metrics without genuine repeat.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info(
        "Evidence status: segment and product outcome come from the metric and discovery stages. The MVP is now "
        "implemented, and journey scenario, root cause, workarounds, and user value have been validated through "
        "anonymized user interviews (see views/5_User_Research.py)."
    )

    st.markdown('<h3 style="color:#500C6B;">Who is affected and when</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Who</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Eligible Urban Company customers who completed one core-category anchor service and may have another genuine home need within 90 days.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>When</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">In the 90-day window after service completion (post-service closure -> next need recognition -> decision -> booking/no booking).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Where in journey</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">After the first service is done, when the home still needs upkeep but there is no clear next-step plan.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Exclusions</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">InstaHelp, redos/refunds/warranty cases, and bad-experience-only cases (C1).</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Why this is a continuity problem (not quality/price)</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Continuity gap</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">The customer may not recognize the next need early, may not remember UC at the right moment, or may not feel confident choosing a category.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Not quality-only</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">A bad experience can block repeat, but this problem focuses on customers whose next need is real and the main blocker is planning/decision friction.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Not price/offer-led</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">The solution must not rely on discounts, coupons, pricing, or spammy nudges (C1/C2).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Customer-side only</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">The MVP supports customer decisions; it does not change partner ops, pricing, or booking systems.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Decision questions this problem should answer</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Missed-need cause</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">What causes eligible customers to miss a genuine next home need within 90 days?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Strongest D2-D5 blockers</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Which D2-D5 blockers are strongest: recognition, mental availability, category consideration, or choice confidence?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Useful customer-side help</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">What customer-side help is useful without creating false needs or pressure?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Signals to track</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Which signals should we track to know if continuity is improving before repeat moves?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>Validation evidence</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">What evidence would prove/disprove this hypothesis in interviews and MVP tests?</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Evidence so far (observed / inferred / TBD)</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Metric definition (90-day repeat, core categories)</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Observed (project context)</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What it tells us</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Clear outcome and guardrails</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What is still TBD</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Actual internal baseline/movement</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Discovery Engine themes (public corpus)</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Observed (directional)</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What it tells us</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Public signals around planning, trust, category confusion</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What is still TBD</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Representativeness vs all UC users</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">User research synthesis (anonymized)</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Observed (small sample)</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What it tells us</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Continuity/decision barriers appear in interviews</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What is still TBD</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Larger validation across segments/cities</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">MVP four-step flow</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Implemented</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What it tells us</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">A customer-side response exists to test</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What is still TBD</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Whether it improves repeat intent/behavior</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">What would change our mind</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Different dominant blocker</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Interviews show most non-repeat is driven mainly by price, availability, or bad experience (not continuity).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Cues feel intrusive</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Users perceive planning cues/reminders as intrusive or low value.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>No decision support need</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Users do not need category/decision support; they already know what to do next.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>No D2-D5 improvement</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">MVP tests show no improvement in clarity/confidence/next-step intent for D2-D5.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">User context / JTBD</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>After a service</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>When</strong> I finish a home service and return to normal routine, <strong>I want to</strong> know what might need attention next and when, <strong>so I can</strong> avoid last-minute stress and keep my home running smoothly.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>When a new issue appears</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>When</strong> a new home issue appears, <strong>I want to</strong> understand whether it is DIY, needs a local fix, can wait, or fits Urban Company, <strong>so I can</strong> act with confidence.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>When not ready to book</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>When</strong> I am not ready to book, <strong>I want to</strong> save/plan the next step without pressure, <strong>so I can</strong> come back when the need is real.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Current journey (as-is) vs desired journey (to-be)</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">After service</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">As-is (today)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Service ends; no clear next-step plan</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">To-be (desired)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">User gets a calm recap and optional next-care cues</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Need recognition</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">As-is (today)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Need is noticed late or only when urgent</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">To-be (desired)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">User gets help noticing likely next needs (user-controlled)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Decision</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">As-is (today)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Unclear category/scope; DIY/local/UC confusion</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">To-be (desired)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">User gets guided route + why-not + confidence/sources</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Follow-up</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">As-is (today)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Reminder is ad hoc (memory/WhatsApp/local)</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">To-be (desired)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">User can save a review cue/plan and return when relevant</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">05</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Outcome</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">As-is (today)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Missed or delayed repeat despite genuine need</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">To-be (desired)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Timely, confident next action; repeat happens when appropriate</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Impact if unsolved</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Customer pain</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Observed (interviews) / TBD scale</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">If unsolved</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Missed maintenance, last-minute stress, low decision confidence, avoidable delay</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Business impact</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Observed (metric framing) / TBD magnitude</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">If unsolved</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Lower 90-day repeat completion among eligible customers; missed genuine repeat demand</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Trust/brand</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Inferred / TBD</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">If unsolved</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Users may rely on local/DIY defaults; UC becomes less top-of-mind for next need</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Product learning</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Inferred</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">If unsolved</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Team cannot tell if non-repeat is continuity vs quality/price/availability</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Problem-to-solution mapping</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Post-service closure, no next plan</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Hypothesis</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Light continuity cues help</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">MVP feature (Insta Talk)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Step 1 snapshot + Step 2 planning cues</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Signal / metric</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Plan saved, cue reviewed, return visits (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Need not recognized in time</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Hypothesis</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Planning prompts improve recognition</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">MVP feature (Insta Talk)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Step 2 next 90 days + review cue</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Signal / metric</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Need-recognition/self-report clarity</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Category/scope confusion</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Hypothesis</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Guided routing improves confidence</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">MVP feature (Insta Talk)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Step 3 Need Decider + why-not + sources</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Signal / metric</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Route confidence, decision clarity</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">No continuity after service</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Hypothesis</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Aftercare loop supports next step</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">MVP feature (Insta Talk)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Step 4 aftercare/reflection + review cue to Step 2</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Signal / metric</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Continuity-loop completion, next-step intent</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">05</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Weak 90-day repeat (eligible)</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Hypothesis</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Better D2-D5 support improves repeat</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">MVP feature (Insta Talk)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Full four-step flow (customer-side)</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Signal / metric</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">90-day repeat completion rate (guardrailed)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Success criteria for this problem</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Leading indicators (D2-D5)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Users can identify a likely next need and timing window.<br>Users understand the recommended route (DIY/local/wait/UC) and why.<br>Users save a plan/review cue without feeling pressured.<br>Users report higher confidence/clarity in next-step decisions.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Outcome guardrail (lagging)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Improvement in 90-day repeat completion rate for eligible customers (core categories only; exclude InstaHelp/redos/warranty/refunds).<br><strong>"Solved" looks like:</strong> Users take timely, confident next steps for genuine needs without pressure.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Quality guardrails</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No increase in false-need perception, spam complaints, or trust-negative feedback.<br>No discount/pricing/ops changes required (C1/C2).</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Constraints & dependencies</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Constraints (C1-C3)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;"><strong>C1:</strong> No discounts/coupons/pricing/partner-pay changes; no booking/payment/message/account actions.<br><strong>C2:</strong> Customer-side only; no ops/partner allocation changes.<br><strong>C3:</strong> Public data only; no PII/scraping behind login.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Dependencies</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Public corpus and evidence quality (Discovery Engine / Evidence Log).<br>User research availability for validation (anonymized interviews).<br>Clear metric instrumentation definition (even if actual internal data is TBD).<br>Product/UX iteration based on MVP test feedback.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Open questions / research backlog</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Open question</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Which blocker is most common: recognition, mental availability, category confusion, or confidence?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Open question</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Which categories show the strongest continuity gap in the 90-day window?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Open question</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">What reminder/cue frequency feels helpful vs intrusive?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Open question</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Do users trust public-grounded guidance enough to act?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>Open question</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">How do returners and non-returners differ in planning behavior?</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">06</span>Open question</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">What minimum evidence is needed to move from hypothesis to product bet?</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Alternatives considered</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Discounts/coupons/pricing offers</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Why not (for this problem)</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Violates C1; drives incentive-led repeat, not continuity/clarity</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Push reminders / spammy notifications</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Why not (for this problem)</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Risks trust loss and false urgency; must be user-controlled</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Ops/partner allocation changes</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Why not (for this problem)</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Violates C2 (not customer-side)</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Bad-experience-only fixes</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Why not (for this problem)</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Important but different problem; does not solve planning/decision gap</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">05</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Booking-first flow in MVP</span>
          </div>
          <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
            <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Why not (for this problem)</div>
            <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Violates C1; MVP must support decisions, not transactions</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Scope (in / out)</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>In scope</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Customer-side planning, need recognition, category/decision guidance, aftercare continuity.<br>90-day post-anchor window for eligible core-category customers.<br>Public-data evidence + anonymized research + MVP test signals.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Out of scope</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Discounts, pricing, membership, partner payouts.<br>Booking/payment/messaging/account automation.<br>Partner operations, SLA, or fulfillment changes.<br>Internal UC private data or logged-in scraping.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Stakeholders & owners</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Target customers</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Role / interest</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Need clear, low-pressure next-step help</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Owner (TBD)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Research/Product</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Product</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Role / interest</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Define problem, MVP, and validation plan</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Owner (TBD)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Product (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Design/UX</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Role / interest</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Make guidance calm, clear, trustworthy</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Owner (TBD)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Design (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Data/Analytics</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Role / interest</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Define signals and metric tracking</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Owner (TBD)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Analytics (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">05</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Engineering</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Role / interest</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Implement MVP and instrumentation</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Owner (TBD)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Engineering (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">06</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Research</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Role / interest</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Validate hypotheses and capture evidence</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Owner (TBD)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Research (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Failure modes / unintended consequences</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>False needs</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Cues make users think they need service when they don't.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Reminder fatigue</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Too many prompts reduce trust.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Overconfidence</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Guidance feels certain without enough evidence.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Misclassification</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Wrong route/category creates confusion.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>Metric gaming</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Optimizing clicks instead of genuine repeat outcomes.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">06</span>Scope creep</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Slipping into booking/ops/discount solutions.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Validation plan</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Discovery Engine</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Available (directional)</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What to validate</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Public continuity/decision signals</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence source</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">outputs/discovery_results.json, Evidence Log</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">User interviews</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">In progress / small sample</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What to validate</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Real reasons for repeat/non-repeat and workarounds</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence source</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">data/interviews.csv, User Research page</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">MVP usability tests</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Planned/ongoing</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What to validate</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Clarity, usefulness, trust, non-pushy feel</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence source</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">MVP Testing page/tasks</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">04</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Metric review</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">TBD</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What to validate</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Leading indicators + 90-day repeat movement</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence source</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Metric Breakdown + instrumentation (TBD)</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Kill/pivot criteria</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Pivot on dominant blocker</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Pivot if evidence shows the dominant blocker is quality/price/availability, not continuity.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Pivot on cue rejection</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Pivot if users consistently reject planning cues as intrusive or unhelpful.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Kill/pivot on harm</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Kill/pivot feature if it increases confusion or false-need perception.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Reframe on no signal movement</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Reframe problem if D2-D5 signals do not move after MVP tests/iterations.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Decision log</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">01</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Focus on customer-side continuity (not price/ops)</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Date: TBD</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Rationale</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Aligns with C1/C2 and 90-day repeat metric</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Problem statement + constraints</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">02</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Use four-step Insta Talk MVP</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Date: TBD</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Rationale</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Tests D2-D5 hypotheses with low-risk customer-side flow</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">MVP page / implementation</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
            <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">03</span>
            <span style="color:#500C6B; font-size:1rem; font-weight:700;">Keep evidence public/anonymized</span>
            <span style="display:inline-block; background:#F7F1F9; border:1px solid #D9C6E0; color:#500C6B; font-size:0.72rem; font-weight:600; padding:3px 10px; border-radius:999px;">Date: TBD</span>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Rationale</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Aligns with C3 and project rules</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Evidence</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Evidence Log / User Research</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<h3 style="color:#500C6B;">Links to evidence</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Discovery Engine</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">views/2_Discovery_Engine.py / outputs/discovery_results.json</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Evidence Log</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">views/3_Evidence_Log.py</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>User Research</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">views/5_User_Research.py / data/interviews.csv</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Metric Breakdown</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">views/4_Metric_Decomposition.py / src/config.py</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>MVP</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">views/1_MVP.py</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">06</span>MVP Testing</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">views/7_MVP_Testing.py</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">Implemented response to this hypothesis</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="font-size:0.9rem; line-height:1.6; color:#3B4C57; margin-bottom:12px;">Insta Talk now turns the root-cause hypothesis into a four-step, customer-side experience:</div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>Step 1 - Tell me about your home</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Anonymous profile and optional service history, saved as a local S. No. snapshot with XLSX/CSV downloads.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>Step 2 - Your next 90 days</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Guided intake and own-care plans, planning cues with why/basis/source/confidence, an instant grounded summary, and a Quick check snapshot. "No need right now" returns NO_ACTION with no reminder.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>Step 3 - Insta Talk (Need Decider)</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Typed or spoken needs routed by local deterministic rules across seven modes and Quick prompts, with safety first, no-action respect, clarifying questions that keep context, why-not explanations, public sources and an optional private reminder back to Step 2.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>Step 4 - After a service</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Aftercare and reflection, a continuity loop that can add a review cue to Step 2, a four-question Quick feedback snapshot, a Completed state and Back to Step 1.</div>
            </div>
          </div>
          <div style="margin-top:12px; font-size:0.85rem; line-height:1.6; color:#52606A; font-style:italic;">This is an implementation of the hypothesis, not validation. Every artifact stays local and no booking, payment, message or account action is taken. See About Insta Talk &amp; Steps for the full walkthrough.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h3 style="color:#500C6B;">What we are not solving</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">01</span>No discounts/offers/pricing levers</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No discounts, coupons, membership, pricing, or professional-pay changes (C1).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">02</span>No transaction/booking actions in MVP</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No booking, payment, messaging, calling, or account actions; the MVP is decision support only.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">03</span>No bad-experience-only framing</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">Service-quality failures matter, but they are guardrail/control signals - not the core continuity wedge.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">04</span>No ops/partner-side changes</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No partner allocation, SLA, staffing, routing, or fulfillment workflow changes (C2).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">05</span>No spammy engagement tactics</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No forced reminders, dark patterns, or pressure to book; user controls cues and next steps.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">06</span>No internal/private-data use</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">No logged-in scraping, PII collection, or internal UC data assumptions (C3).</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">07</span>No InstaHelp/irrelevant-scope expansion</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">InstaHelp, redos/refunds/warranty cases stay out of the 90-day repeat metric scope.</div>
            </div>
            <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
              <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:1px 6px;border-radius:999px;margin-right:6px;">08</span>No diagnosis or unsafe advice</div>
              <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">The product does not provide medical/legal/professional diagnosis; safety-first guidance only.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


render()
