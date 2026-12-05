"""Public competitor briefing for Urban Company. Respect docs/constraints.md."""

from __future__ import annotations

import base64

import streamlit as st

from src import config


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-17.png"


def _clean(value: str) -> str:
    """Strip indentation from inline-HTML fragments."""
    return "\n".join(line.strip() for line in value.strip().splitlines())


def _header_html() -> str:
    """Inline HCA-LOGO-17 beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return _clean(
        f"""
        <div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">
          <img src="data:image/png;base64,{encoded}" alt="Project logo"
               style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />
          <h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">Urban Company Competitors</h1>
        </div>
        """
    )


def _card(title: str, body: str, *, tag: str = "") -> str:
    """Render one evidence card in the project's visual style."""
    pill = (
        _clean(
            f"""
            <div style="display:inline-block; background:#EBDFF0; color:#500C6B;
                        border:1px solid #D9C6E0; padding:4px 10px; border-radius:999px;
                        font-size:10px; letter-spacing:0.08em; text-transform:uppercase;
                        font-weight:700; margin-bottom:8px;">{tag}</div>
            """
        )
        if tag
        else ""
    )
    return _clean(
        f"""
        <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:16px;
                    padding:18px; margin-top:14px; height:100%; box-shadow:0 12px 28px rgba(15,27,38,0.06);">
          {pill}
          <div style="font-size:14px; font-weight:700; color:#500C6B; line-height:1.35;">{title}</div>
          <div style="margin-top:7px; font-size:12px; line-height:1.6; color:#52606A;">{body}</div>
        </div>
        """
    )


SNAPSHOT = [
    {
        "name": "Snabbit",
        "founded": "2024",
        "base": "Bengaluru, India",
        "promise": "Everyday household help dispatched from dense micro-markets in about 10 minutes.",
        "categories": "Cleaning, dishwashing, laundry, kitchen prep; instant salon-at-home pilot.",
        "scale": "Over 40,000 jobs a day and more than 15,000 workers by Apr 2026; crossed 1 million monthly jobs in Mar 2026.",
        "funding": "$56M Series D in Apr 2026; about $112M raised in total; reported valuation around $350M.",
    },
    {
        "name": "Pronto",
        "founded": "2025",
        "base": "Bengaluru, India",
        "promise": "Background-verified Pros for quick home help, with instant, scheduled or recurring options.",
        "categories": "Laundry, kitchen prep, home cleaning; expanding into car washing, gardening and a home-cooks pilot.",
        "scale": "Over 26,000 daily bookings by May 2026, up from about 3,000 in early Dec 2025.",
        "funding": "$25M Series B in Mar 2026 at a $100M valuation; an additional $20M in May 2026 at a $200M valuation.",
    },
]

SNABBIT_FACTS = [
    (
        "Operating model",
        "A managed, hyperlocal fleet is stationed around dense residential clusters. Public reporting "
        "describes a 100% women-led expert fleet in 2025 and more than 15,000 workers by Apr 2026.",
    ),
    (
        "Demand thesis",
        "The bet is that short, frequent chores behave more like an everyday utility than a scheduled "
        "appointment. Reported fulfilment is around 10 minutes.",
    ),
    (
        "Traction signals",
        "More than 300,000 customers by Oct 2025, a reported 30–35% retention rate, over 40 micro-markets "
        "in five cities, then over 40,000 jobs a day in 2026.",
    ),
    (
        "Expansion",
        "Core categories are cleaning, dishwashing, laundry and kitchen prep. A sub-15-minute "
        "salon-at-home pilot was reported in Bengaluru in 2026.",
    ),
    (
        "Strategic read",
        "Competes on speed, frequency and supply density. The hard part is holding service quality and "
        "unit economics while entering higher-expectation categories.",
    ),
]

PRONTO_FACTS = [
    (
        "Operating model",
        "Calls its workers Pros, uses in-person training and background verification, and assigns "
        "structured shifts to make income more predictable.",
    ),
    (
        "Demand thesis",
        "Quick help for recurring household chores, available through instant, scheduled or recurring "
        "options. Reported dispatch is about 10–15 minutes.",
    ),
    (
        "Traction signals",
        "Daily bookings rose from about 3,000 in early Dec 2025 to more than 26,000 by May 2026. "
        "Public reporting also noted roughly 101,000 daily active users in late Feb 2026.",
    ),
    (
        "Expansion",
        "Laundry, kitchen prep and home cleaning are core. The company is adding car washing and "
        "gardening, and piloting home cooks.",
    ),
    (
        "Strategic read",
        "Describes itself as supply-constrained, so scaling trained workers is the central task. "
        "Management said contribution margins had turned positive in its oldest Gurugram micro-markets.",
    ),
]

COMPARISON = [
    (
        "Primary demand unit",
        "Snabbit and Pronto focus on urgent, repeatable, short-duration chores. Urban Company spans a wider "
        "set of scheduled, higher-consideration services and is also investing in instant help.",
    ),
    (
        "Fulfilment design",
        "Both challengers build density block by block so a worker is already nearby. Urban Company "
        "uses a broader professional network across many categories and cities.",
    ),
    (
        "Worker relationship",
        "Snabbit reports a women-led managed fleet; Pronto uses trained, verified Pros with structured "
        "shifts. Urban Company works with trained professionals across its service categories.",
    ),
    (
        "Customer moment",
        "The challengers own the 'I need help now' moment. Urban Company owns a wider planned-care moment. "
        "Insta Talk adds the decision moment before either: Quick prompts, context and clarifying questions lead "
        "to a safe route, a private planning cue or a clear no-action answer.",
    ),
    (
        "Category economics",
        "Public reporting describes the instant-help category as capital intensive and burn-heavy. Scale, "
        "utilisation and repeat behaviour are the shared operating questions.",
    ),
]

IMPLICATIONS = [
    (
        "Speed is not the same as clarity",
        "Fast dispatch answers 'who can come quickly?'. It does not answer 'is this safe to handle myself?', "
        "'what should I prepare?' or 'what should I remember next time?'.",
    ),
    (
        "Insta Talk sits before and after the service",
        "The built experience now makes that layer visible: four steps, seven guidance modes, Quick prompts, "
        "clarifying answers, one-tap private reminders, browser voice, aftercare continuity and feedback snapshots.",
    ),
    (
        "No need is a valid outcome",
        "A useful assistant should be able to say DIY, wait, local help or no action. That is different from "
        "a marketplace that only succeeds when a job is created.",
    ),
    (
        "Local evidence travels with the user",
        "Home, intake, continuity and feedback snapshots use S. No. tables with XLSX and CSV exports, while plans and "
        "Insta Talk sessions export as PDF. This keeps the proof of need recognition inside the session.",
    ),
    (
        "A clear next step",
        "The public scan points to a practical next step: test whether the current build improves need recognition, "
        "safe routing and aftercare continuity through interviews and hands-on sessions.",
    ),
]

WATCH_SIGNALS = [
    (
        "Supply density",
        "Whether micro-markets can add workers and jobs without long travel or idle time.",
    ),
    (
        "Repeat behaviour",
        "Whether short chores become a habit rather than a one-off convenience.",
    ),
    (
        "Service quality",
        "Whether training and verification hold as categories widen beyond basic chores.",
    ),
    (
        "Operating discipline",
        "Whether utilisation and cost per job improve as networks mature.",
    ),
    (
        "Category fit",
        "Which services truly benefit from speed, and which still need planning.",
    ),
    (
        "Customer judgement",
        "Whether households get better at deciding DIY, wait, local help or no action.",
    ),
]


def _snapshot_html() -> str:
    """Render a compact side-by-side snapshot table."""
    rows = []
    for item in SNAPSHOT:
        rows.append(
            _clean(
                f"""
                <tr>
                  <td style="padding:12px; border-bottom:1px solid #E6D9EA; font-weight:700; color:#500C6B;">{item['name']}</td>
                  <td style="padding:12px; border-bottom:1px solid #E6D9EA;">{item['founded']}<br>{item['base']}</td>
                  <td style="padding:12px; border-bottom:1px solid #E6D9EA;">{item['promise']}</td>
                  <td style="padding:12px; border-bottom:1px solid #E6D9EA;">{item['categories']}</td>
                  <td style="padding:12px; border-bottom:1px solid #E6D9EA;">{item['scale']}</td>
                  <td style="padding:12px; border-bottom:1px solid #E6D9EA;">{item['funding']}</td>
                </tr>
                """
            )
        )
    return _clean(
        f"""
        <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                    padding:22px; margin-top:20px; margin-bottom:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:12px;">Market snapshot</div>
          <h2 style="margin:0 0 12px 0; font-size:1.45rem; color:#500C6B;">Two instant-help challengers</h2>
          <div style="overflow-x:auto;">
            <table style="border-collapse:collapse; width:100%; min-width:920px; font-size:12px; line-height:1.55; color:#3B4C57;">
              <thead>
                <tr style="background:#EBDFF0; color:#500C6B; text-align:left;">
                  <th style="padding:12px;">Company</th><th style="padding:12px;">Founded / base</th>
                  <th style="padding:12px;">Core promise</th><th style="padding:12px;">Categories</th>
                  <th style="padding:12px;">Scale signal</th><th style="padding:12px;">Funding position</th>
                </tr>
              </thead>
              <tbody>{''.join(rows)}</tbody>
            </table>
          </div>
        </div>
        """
    )


def _facts_html(title: str, facts: list[tuple[str, str]], source_label: str) -> str:
    """Render one named competitor profile."""
    items = "".join(
        _clean(
            f"""
            <div style="margin-bottom:12px;">
              <div style="font-size:12px; font-weight:700; color:#500C6B;">{label}</div>
              <div style="margin-top:3px; font-size:12px; line-height:1.6; color:#52606A;">{body}</div>
            </div>
            """
        )
        for label, body in facts
    )
    return _clean(
        f"""
        <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px;
                    padding:22px; height:100%;">
          <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                      padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                      text-transform:uppercase; font-weight:700; margin-bottom:10px;">{source_label}</div>
          <h2 style="margin:0 0 14px 0; font-size:1.4rem; color:#500C6B;">{title}</h2>
          {items}
        </div>
        """
    )


def render() -> None:
    """Render the competitor briefing page."""
    st.markdown(_header_html(), unsafe_allow_html=True)

    st.markdown(
        _clean(
            """
            <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                        padding:22px; margin-top:14px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:12px;">Competitive Landscape</div>
              <h2 style="margin:0 0 10px 0; font-size:1.45rem; color:#500C6B;">Reading the instant-help wave</h2>
              <div style="font-size:13px; line-height:1.7; color:#3B4C57;">
                <p style="margin:0 0 10px 0;">
                  Two shifts are converging in urban India. Households have become used to on-demand
                  convenience in food and groceries, and they are beginning to expect the same from home help.
                  At the same time, routine household work is being reframed from an informal, arranged-over-phone
                  activity into a managed service that can be requested through an app.
                </p>
                <p style="margin:0 0 10px 0;">
                  Snabbit and Pronto are the two challengers most often named alongside Urban Company in public
                  reporting. Both build dense micro-markets, keep workers close to demand and promise very short
                  arrival times. Their categories are deliberately simple and frequent: cleaning, dishwashing,
                  laundry, kitchen preparation and related chores.
                </p>
                <p style="margin:0 0 10px 0;">
                  Urban Company is also investing in instant services. The competitive question is therefore no
                  longer whether quick help matters. It is how each player creates density, protects service
                  quality and earns repeat use without turning every household need into a transaction.
                </p>
                <p style="margin:0;">
                  The useful distinction is between fulfilment and judgement. Faster dispatch
                  does not tell a household whether a problem is urgent, whether it can be handled safely at home,
                  or what to remember after a service. The current Insta Talk build addresses that gap with seven
                  guidance modes, Quick prompts, clarifying questions, a private Step 2 reminder, browser voice,
                  local snapshots and a session PDF export - all without booking or account access.
                </p>
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    st.markdown(_snapshot_html(), unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(_facts_html("Snabbit - detailed profile", SNABBIT_FACTS, "Challenger 01"), unsafe_allow_html=True)
    with right:
        st.markdown(_facts_html("Pronto - detailed profile", PRONTO_FACTS, "Challenger 02"), unsafe_allow_html=True)

    st.markdown(
        _clean(
            """
            <div style="margin-top:24px; margin-bottom:16px; background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                        padding:22px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:12px;">Comparison</div>
              <h2 style="margin:0 0 14px 0; font-size:1.45rem; color:#500C6B;">How they compare with Urban Company</h2>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    for i, (label, body) in enumerate(COMPARISON, start=1):
        st.markdown(_card(f"{i:02d} · {label}", body, tag="Read"), unsafe_allow_html=True)

    implication_cards = "".join(
        _clean(
            f"""
            <div style="background:#FFFFFF; border:1px solid #D9C6E0; border-radius:14px; padding:16px;">
              <div style="font-size:13px; font-weight:700; color:#500C6B;">
                {i:02d} · {label}
              </div>
              <div style="margin-top:6px; font-size:12px; line-height:1.6; color:#52606A;">{body}</div>
            </div>
            """
        )
        for i, (label, body) in enumerate(IMPLICATIONS, start=1)
    )
    st.markdown(
        _clean(
            f"""
            <div style="margin-top:24px; background:#EBDFF0; border:1px solid #D9C6E0; border-radius:18px;
                        padding:22px;">
              <div style="font-size:11px; font-weight:700; color:#500C6B; letter-spacing:0.08em;
                          text-transform:uppercase;">Implication for Insta Talk</div>
              <h2 style="margin:6px 0 14px 0; font-size:1.45rem; color:#500C6B;">What implication for Insta Talk means</h2>
              <div style="display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px;">
                {implication_cards}
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

    watch_cards = "".join(
        _clean(
            f"""
            <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:14px; padding:14px;">
              <div style="font-size:12px; font-weight:700; color:#500C6B;">
                {i:02d} · {label}
              </div>
              <div style="margin-top:5px; font-size:12px; line-height:1.6; color:#52606A;">{body}</div>
            </div>
            """
        )
        for i, (label, body) in enumerate(WATCH_SIGNALS, start=1)
    )
    st.markdown(
        _clean(
            f"""
            <div style="margin-top:24px; background:#FFFFFF; border:1px solid #E6D9EA; border-radius:18px;
                        padding:22px; box-shadow:0 16px 36px rgba(15,27,38,0.06);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:12px;">Signals to watch</div>
              <h2 style="margin:0 0 14px 0; font-size:1.45rem; color:#500C6B;">What to watch next</h2>
              <div style="display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px;">
                {watch_cards}
              </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


render()
