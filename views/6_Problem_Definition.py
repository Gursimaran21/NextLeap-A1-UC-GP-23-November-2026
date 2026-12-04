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
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem;">'
        "Problem Definition</h1>"
        "</div>"
    )


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("Customer-side continuity problem. Not a bad-experience problem. Not an offer/pricing problem.")

    st.subheader("Evolution chain")
    steps = [
        ("Business Metric", "Track 90-day repeat completion rate for eligible core-category customers (exclude InstaHelp/redos/warranty/refunds)."),
        ("Product Outcomes", "Improve D2-D5: need recognition, mental availability, category consideration, and choice confidence."),
        ("AI Discovery", "Use public corpus signals to identify continuity/decision gaps (directional, not causal)."),
        ("Primary Research", "Validate/challenge signals with anonymized interviews and real workarounds/barriers."),
        ("Problem Definition", "Frame the customer-side continuity gap: missed genuine next needs within 90 days (not price/quality-only)."),
        ("MVP/Test", "Test Insta Talk's four-step customer-side flow for clarity, confidence, and next-step action."),
    ]
    title_cols = st.columns(len(steps))
    for i, (col, (title, _)) in enumerate(zip(title_cols, steps)):
        col.markdown(f"**{i+1}. {title}**")

    detail_cols = st.columns(len(steps))
    for col, (_, detail) in zip(detail_cols, steps):
        col.markdown(
            f"<div style='min-height:84px; color:#6B7280; font-size:0.85rem; line-height:1.4;'>{detail}</div>",
            unsafe_allow_html=True,
        )

    arrow_cols = st.columns(len(steps))
    for col in arrow_cols:
        col.markdown(
            "<div style='color:#500C6B; font-size:1.1rem; font-weight:700; margin-top:0px;'>→</div>",
            unsafe_allow_html=True,
        )
    st.info(
        "Business Metric -> Product Outcomes -> AI Discovery -> Primary Research -> Problem Definition -> MVP/Test. "
        "Each step narrows from metric movement to a testable customer-side problem."
    )

    st.error("Explicit callout: This is **not** a bad-experience/quality-only problem, and **not** an offer/discount/pricing problem (C1).")

    st.subheader("Structured problem statement")
    st.markdown(
        f"""
        **Segment:** {config.SEGMENT_NAME}

        **Scenario:** After completing one core-category service, the customer manages home needs over the next 90 days without a clear planning/decision aid. When another need arises, they may not recognize it, may not think of Urban Company, or may default to local/DIY options.

        **Product outcome:** Increase the share of eligible customers who complete another core-category booking within 90 days of the anchor booking, excluding InstaHelp, redos, warranty, and refunds.

        **Root cause (hypothesis):** Post-service closure and home-care planning gaps reduce need recognition, mental availability, and decision confidence.

        **Current workarounds:** Remembering ad hoc, asking neighbours/family, WhatsApp/local vendors, DIY, or ignoring until urgent.

        **User value:** A calm, trustworthy way to anticipate, understand, and route home needs - without pressure, spam, or transactions.

        **Business sense:** Repeat bookings drive a large share of NTV (~{config.REPEAT_NTV_PCT}% from repeat customers, as given). Improving continuity for genuine needs can increase repeat completion while respecting trust.
        """
    )

    st.info(
        "Evidence status: segment and product outcome come from the metric and discovery stages. The MVP is now "
        "implemented, but journey scenario, root cause, workarounds and user value still await interview validation "
        "(see views/5_User_Research.py)."
    )

    st.subheader("Who is affected and when")
    st.markdown(
        """
        - **Who:** Eligible Urban Company customers who completed one core-category anchor service and may have another genuine home need within 90 days.
        - **When:** In the 90-day window after service completion (post-service closure -> next need recognition -> decision -> booking/no booking).
        - **Where in journey:** After the first service is done, when the home still needs upkeep but there is no clear next-step plan.
        - **Exclusions:** InstaHelp, redos/refunds/warranty cases, and bad-experience-only cases (C1).
        """
    )

    st.subheader("Why this is a continuity problem (not quality/price)")
    st.markdown(
        """
        - **Continuity gap:** The customer may not recognize the next need early, may not remember UC at the right moment, or may not feel confident choosing a category.
        - **Not quality-only:** A bad experience can block repeat, but this problem focuses on customers whose next need is real and the main blocker is planning/decision friction.
        - **Not price/offer-led:** The solution must not rely on discounts, coupons, pricing, or spammy nudges (C1/C2).
        - **Customer-side only:** The MVP supports customer decisions; it does not change partner ops, pricing, or booking systems.
        """
    )

    st.subheader("Decision questions this problem should answer")
    st.markdown(
        """
        1. What causes eligible customers to miss a genuine next home need within 90 days?
        2. Which D2-D5 blockers are strongest: recognition, mental availability, category consideration, or choice confidence?
        3. What customer-side help is useful without creating false needs or pressure?
        4. Which signals should we track to know if continuity is improving before repeat moves?
        5. What evidence would prove/disprove this hypothesis in interviews and MVP tests?
        """
    )

    st.subheader("Evidence so far (observed / inferred / TBD)")
    st.markdown(
        """
        | Evidence | Status | What it tells us | What is still TBD |
        |---|---|---|---|
        | Metric definition (90-day repeat, core categories) | Observed (project context) | Clear outcome and guardrails | Actual internal baseline/movement |
        | Discovery Engine themes (public corpus) | Observed (directional) | Public signals around planning, trust, category confusion | Representativeness vs all UC users |
        | User research synthesis (anonymized) | Observed (small sample) | Continuity/decision barriers appear in interviews | Larger validation across segments/cities |
        | MVP four-step flow | Implemented | A customer-side response exists to test | Whether it improves repeat intent/behavior |
        """
    )

    st.subheader("Assumptions to validate")
    st.markdown(
        """
        - Users have genuine follow-up home needs within 90 days but do not always plan them.
        - Light planning cues and category guidance are helpful when user-controlled.
        - Better choice confidence (DIY/local/wait/UC) can reduce drop-off without pushing bookings.
        - Public-grounded explanations improve trust more than generic advice.
        - The problem is meaningful enough to affect 90-day repeat for eligible customers.
        """
    )

    st.subheader("What would change our mind")
    st.markdown(
        """
        - Interviews show most non-repeat is driven mainly by price, availability, or bad experience (not continuity).
        - Users perceive planning cues/reminders as intrusive or low value.
        - Users do not need category/decision support; they already know what to do next.
        - MVP tests show no improvement in clarity/confidence/next-step intent for D2-D5.
        """
    )

    st.subheader("One-line problem / HMW statement")
    st.markdown(
        """
        **Problem (one line):** Eligible Urban Company customers complete one core-category service but often miss a genuine next home need within 90 days because post-service continuity, need recognition, and decision confidence are weak.

        **HMW:** How might we help eligible post-service customers recognize and plan genuine next home needs within 90 days, with calm, trustworthy guidance, without discounts, spam, or booking pressure (C1/C2)?
        """
    )

    st.subheader("User context / JTBD")
    st.markdown(
        """
        - **When** I finish a home service and return to normal routine, **I want to** know what might need attention next and when, **so I can** avoid last-minute stress and keep my home running smoothly.
        - **When** a new home issue appears, **I want to** understand whether it is DIY, needs a local fix, can wait, or fits Urban Company, **so I can** act with confidence.
        - **When** I am not ready to book, **I want to** save/plan the next step without pressure, **so I can** come back when the need is real.
        """
    )

    st.subheader("Current journey (as-is) vs desired journey (to-be)")
    st.markdown(
        """
        | Stage | As-is (today) | To-be (desired) |
        |---|---|---|
        | After service | Service ends; no clear next-step plan | User gets a calm recap and optional next-care cues |
        | Need recognition | Need is noticed late or only when urgent | User gets help noticing likely next needs (user-controlled) |
        | Decision | Unclear category/scope; DIY/local/UC confusion | User gets guided route + why-not + confidence/sources |
        | Follow-up | Reminder is ad hoc (memory/WhatsApp/local) | User can save a review cue/plan and return when relevant |
        | Outcome | Missed or delayed repeat despite genuine need | Timely, confident next action; repeat happens when appropriate |
        """
    )

    st.subheader("Impact if unsolved")
    st.markdown(
        """
        | Impact area | If unsolved | Evidence label |
        |---|---|---|
        | Customer pain | Missed maintenance, last-minute stress, low decision confidence, avoidable delay | Observed (interviews) / TBD scale |
        | Business impact | Lower 90-day repeat completion among eligible customers; missed genuine repeat demand | Observed (metric framing) / TBD magnitude |
        | Trust/brand | Users may rely on local/DIY defaults; UC becomes less top-of-mind for next need | Inferred / TBD |
        | Product learning | Team cannot tell if non-repeat is continuity vs quality/price/availability | Inferred |
        """
    )

    st.subheader("Problem-to-solution mapping")
    st.markdown(
        """
        | Problem | Hypothesis | MVP feature (Insta Talk) | Signal / metric |
        |---|---|---|---|
        | Post-service closure, no next plan | Light continuity cues help | Step 1 snapshot + Step 2 planning cues | Plan saved, cue reviewed, return visits (TBD) |
        | Need not recognized in time | Planning prompts improve recognition | Step 2 next 90 days + review cue | Need-recognition/self-report clarity |
        | Category/scope confusion | Guided routing improves confidence | Step 3 Need Decider + why-not + sources | Route confidence, decision clarity |
        | No continuity after service | Aftercare loop supports next step | Step 4 aftercare/reflection + review cue to Step 2 | Continuity-loop completion, next-step intent |
        | Weak 90-day repeat (eligible) | Better D2-D5 support improves repeat | Full four-step flow (customer-side) | 90-day repeat completion rate (guardrailed) |
        """
    )

    st.subheader("Success criteria for this problem")
    st.markdown(
        """
        **Leading indicators (D2-D5):**
        - Users can identify a likely next need and timing window.
        - Users understand the recommended route (DIY/local/wait/UC) and why.
        - Users save a plan/review cue without feeling pressured.
        - Users report higher confidence/clarity in next-step decisions.

        **Outcome guardrail (lagging):**
        - Improvement in 90-day repeat completion rate for eligible customers (core categories only; exclude InstaHelp/redos/warranty/refunds).

        **Quality guardrails:**
        - No increase in false-need perception, spam complaints, or trust-negative feedback.
        - No discount/pricing/ops changes required (C1/C2).
        """
    )

    st.subheader("Constraints & dependencies")
    st.markdown(
        """
        **Constraints**
        - **C1:** No discounts/coupons/pricing/partner-pay changes; no booking/payment/message/account actions.
        - **C2:** Customer-side only; no ops/partner allocation changes.
        - **C3:** Public data only; no PII/scraping behind login.

        **Dependencies**
        - Public corpus and evidence quality (Discovery Engine / Evidence Log).
        - User research availability for validation (anonymized interviews).
        - Clear metric instrumentation definition (even if actual internal data is TBD).
        - Product/UX iteration based on MVP test feedback.
        """
    )

    st.subheader("Open questions / research backlog")
    st.markdown(
        """
        - Which blocker is most common: recognition, mental availability, category confusion, or confidence?
        - Which categories show the strongest continuity gap in the 90-day window?
        - What reminder/cue frequency feels helpful vs intrusive?
        - Do users trust public-grounded guidance enough to act?
        - How do returners and non-returners differ in planning behavior?
        - What minimum evidence is needed to move from hypothesis to product bet?
        """
    )

    st.subheader("Alternatives considered")
    st.markdown(
        """
        | Alternative | Why not (for this problem) |
        |---|---|
        | Discounts/coupons/pricing offers | Violates C1; drives incentive-led repeat, not continuity/clarity |
        | Push reminders / spammy notifications | Risks trust loss and false urgency; must be user-controlled |
        | Ops/partner allocation changes | Violates C2 (not customer-side) |
        | Bad-experience-only fixes | Important but different problem; does not solve planning/decision gap |
        | Booking-first flow in MVP | Violates C1; MVP must support decisions, not transactions |
        """
    )

    st.subheader("Scope (in / out)")
    st.markdown(
        """
        **In scope**
        - Customer-side planning, need recognition, category/decision guidance, aftercare continuity.
        - 90-day post-anchor window for eligible core-category customers.
        - Public-data evidence + anonymized research + MVP test signals.

        **Out of scope**
        - Discounts, pricing, membership, partner payouts.
        - Booking/payment/messaging/account automation.
        - Partner operations, SLA, or fulfillment changes.
        - Internal UC private data or logged-in scraping.
        """
    )

    st.subheader("Stakeholders & owners")
    st.markdown(
        """
        | Stakeholder | Role / interest | Owner (TBD) |
        |---|---|---|
        | Target customers | Need clear, low-pressure next-step help | Research/Product |
        | Product | Define problem, MVP, and validation plan | Product (TBD) |
        | Design/UX | Make guidance calm, clear, trustworthy | Design (TBD) |
        | Data/Analytics | Define signals and metric tracking | Analytics (TBD) |
        | Engineering | Implement MVP and instrumentation | Engineering (TBD) |
        | Research | Validate hypotheses and capture evidence | Research (TBD) |
        """
    )

    st.subheader("Failure modes / unintended consequences")
    st.markdown(
        """
        - **False needs:** cues make users think they need service when they don't.
        - **Reminder fatigue:** too many prompts reduce trust.
        - **Overconfidence:** guidance feels certain without enough evidence.
        - **Misclassification:** wrong route/category creates confusion.
        - **Metric gaming:** optimizing clicks instead of genuine repeat outcomes.
        - **Scope creep:** slipping into booking/ops/discount solutions.
        """
    )

    st.subheader("Validation plan")
    st.markdown(
        """
        | Method | What to validate | Evidence source | Status |
        |---|---|---|---|
        | Discovery Engine | Public continuity/decision signals | `outputs/discovery_results.json`, Evidence Log | Available (directional) |
        | User interviews | Real reasons for repeat/non-repeat and workarounds | `data/interviews.csv`, User Research page | In progress / small sample |
        | MVP usability tests | Clarity, usefulness, trust, non-pushy feel | MVP Testing page/tasks | Planned/ongoing |
        | Metric review | Leading indicators + 90-day repeat movement | Metric Breakdown + instrumentation (TBD) | TBD |
        """
    )

    st.subheader("Kill/pivot criteria")
    st.markdown(
        """
        - Pivot if evidence shows the dominant blocker is quality/price/availability, not continuity.
        - Pivot if users consistently reject planning cues as intrusive or unhelpful.
        - Kill/pivot feature if it increases confusion or false-need perception.
        - Reframe problem if D2-D5 signals do not move after MVP tests/iterations.
        """
    )

    st.subheader("Decision log")
    st.markdown(
        """
        | Date | Decision | Rationale | Evidence |
        |---|---|---|---|
        | TBD | Focus on customer-side continuity (not price/ops) | Aligns with C1/C2 and 90-day repeat metric | Problem statement + constraints |
        | TBD | Use four-step Insta Talk MVP | Tests D2-D5 hypotheses with low-risk customer-side flow | MVP page / implementation |
        | TBD | Keep evidence public/anonymized | Aligns with C3 and project rules | Evidence Log / User Research |
        """
    )

    st.subheader("Links to evidence")
    st.markdown(
        """
        - **Discovery Engine:** `views/2_Discovery_Engine.py` / `outputs/discovery_results.json`
        - **Evidence Log:** `views/3_Evidence_Log.py`
        - **User Research:** `views/5_User_Research.py` / `data/interviews.csv`
        - **Metric Breakdown:** `views/4_Metric_Decomposition.py` / `src/config.py`
        - **MVP:** `views/1_MVP.py`
        - **MVP Testing:** `views/7_MVP_Testing.py`
        """
    )

    st.subheader("Implemented response to this hypothesis")
    st.markdown(
        """
        Insta Talk now turns the root-cause hypothesis into a four-step, customer-side experience:

        1. **Step 1 - Tell me about your home:** anonymous profile and optional service history, saved as a
           local S. No. snapshot with XLSX/CSV downloads.
        2. **Step 2 - Your next 90 days:** guided intake and own-care plans, planning cues with why/basis/source/
           confidence, an instant grounded summary, and a Quick check snapshot. "No need right now" returns
           NO_ACTION with no reminder.
        3. **Step 3 - Insta Talk (Need Decider):** typed or spoken needs routed by local deterministic rules across
           seven modes and Quick prompts, with safety first, no-action respect, clarifying questions that keep
           context, why-not explanations, public sources and an optional private reminder back to Step 2.
        4. **Step 4 - After a service:** aftercare and reflection, a continuity loop that can add a review cue to
           Step 2, a four-question Quick feedback snapshot, a Completed state and Back to Step 1.

        This is an implementation of the hypothesis, not validation. Every artifact stays local and no booking,
        payment, message or account action is taken. See About Insta Talk & Steps for the full walkthrough.
        """
    )

    st.subheader("What we are not solving")
    st.markdown(
        """
        - **No discounts/offers/pricing levers:** No discounts, coupons, membership, pricing, or professional-pay changes (C1).
        - **No transaction/booking actions in MVP:** No booking, payment, messaging, calling, or account actions; the MVP is decision support only.
        - **No bad-experience-only framing:** Service-quality failures matter, but they are guardrail/control signals - not the core continuity wedge.
        - **No ops/partner-side changes:** No partner allocation, SLA, staffing, routing, or fulfillment workflow changes (C2).
        - **No spammy engagement tactics:** No forced reminders, dark patterns, or pressure to book; user controls cues and next steps.
        - **No internal/private-data use:** No logged-in scraping, PII collection, or internal UC data assumptions (C3).
        - **No InstaHelp/irrelevant-scope expansion:** InstaHelp, redos/refunds/warranty cases stay out of the 90-day repeat metric scope.
        - **No diagnosis or unsafe advice:** The product does not provide medical/legal/professional diagnosis; safety-first guidance only.
        """
    )


render()
