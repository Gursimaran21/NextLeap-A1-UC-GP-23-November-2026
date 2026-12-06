"""Urban Company context page.

Mirrors the structure of public About Us / city pages at a high level.
Public information only. Respects docs/constraints.md (C1/C2/C3).
"""

from __future__ import annotations

import base64
import textwrap

import streamlit as st

from src import config

LOGO_PATH = config.ROOT / "assets" / "urban_company_logo.jpg"
UC_IMAGE_DIR = config.ROOT / "assets" / "Urban Company"
ABOUT_BG_PATH = UC_IMAGE_DIR / "uc-img-6.jpg"
ICON_DIR = config.ROOT / "assets" / "icons"

BUSINESS_UNITS = [
    (
        "India Consumer Services",
        "Trusted home services across Beauty & Wellness and Home Repairs.",
    ),
    (
        "Insta Help",
        "Instant, verified household help.",
    ),
    (
        "Native",
        "Devices under the Native brand for tech-enabled living.",
    ),
    (
        "International",
        "Services in the UAE, Singapore and KSA.",
    ),
]

BUSINESS_IMAGES = [
    ("uc-img-1.jpg", "Urban Company India Consumer Services"),
    ("uc-img-2.jpg", "Urban Company Insta Help"),
    ("uc-img-3.jpg", "Urban Company Native"),
    ("uc-img-4.jpg", "Urban Company International"),
]

SERVICE_GROUPS = [
    (
        "Cleaning & Pest Control",
        "Deep cleaning, room cleaning, pest control",
        "cleaning-pest-control.svg",
        "Cleaning and pest control icon",
    ),
    (
        "AC & Appliance Repair",
        "AC service, appliance and stove repair",
        "ac-appliance-repair.svg",
        "AC and appliance repair icon",
    ),
    (
        "Electrician, Plumber & Carpenter",
        "Repairs and installation work at home",
        "electrician-plumber-carpenter.svg",
        "Electrician, plumber and carpenter icon",
    ),
    (
        "Salon & Spa",
        "Beauty and wellness services at home",
        "salon-spa.svg",
        "Salon and spa icon",
    ),
    (
        "Painting & Water-proofing",
        "Home painting and protection",
        "painting-waterproofing.svg",
        "Painting and waterproofing icon",
    ),
    (
        "Native Smart Products",
        "Water purifiers and smart locks",
        "native-smart-products.svg",
        "Native smart products icon",
    ),
]


def _header_html() -> str:
    """Inline the logo and title in one vertically centred row, like the MVP page."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/jpeg;base64,{encoded}" alt="Urban Company logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "Urban Company</h1>"
        "</div>"
    )


def _about_html() -> str:
    """Title-led About card with a home-care visual, like the MVP page."""
    encoded = base64.b64encode(ABOUT_BG_PATH.read_bytes()).decode("ascii")
    tags = [
        "Home Services",
        "Beauty & Wellness",
        "Home Repairs",
        "Insta Help",
        "Native",
        "International",
    ]
    tag_html = "".join(
        '<span style="background:#EBDFF0; border:1px solid #D9C6E0; color:#500C6B; '
        'padding:5px 11px; border-radius:999px; font-size:11px; '
        f'letter-spacing:0.02em; font-weight:600;">{tag}</span>'
        for tag in tags
    )
    positioning = [
        "Trained professionals for at-home beauty, wellness and repair services.",
        "Transparent, reliable delivery backed by a technology platform.",
        "Four business units: India services, Insta Help, Native and international.",
    ]
    positioning_html = "".join(
        '<div style="display:flex; gap:8px; align-items:flex-start; margin-bottom:7px;">'
        '<span style="flex:0 0 6px; height:6px; margin-top:6px; border-radius:50%; background:#500C6B;"></span>'
        f'<span style="font-size:12px; line-height:1.5; color:#52606A;">{point}</span>'
        "</div>"
        for point in positioning
    )
    service_points = ["Beauty &amp; Wellness", "Home Repairs"]
    service_point_html = "".join(
        f'<li style="margin-bottom:5px;">{point}</li>' for point in service_points
    )
    return f"""
    <div style="display:flex; flex-wrap:wrap; gap:26px; align-items:stretch; background:#F7F1F9;
                border:1px solid #E6D9EA; border-radius:18px; padding:26px;
                box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="flex:1 1 420px; min-width:300px;">
        <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                    padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                    text-transform:uppercase; font-weight:700; margin-bottom:12px;">Urban Company</div>
        <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
          About Us
        </h2>
        <p style="margin:0 0 10px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">
          Urban Company is an online services marketplace that connects customers with
          trained professionals for at-home beauty, wellness, cleaning, repair, and
          maintenance services.
        </p>
        <p style="margin:0 0 12px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">
          Its public positioning is to simplify urban living through reliable, high-quality
          and transparent services.
        </p>
        <div style="margin-bottom:14px;">{positioning_html}</div>
        <div style="margin-bottom:12px;">
          <div style="font-size:12px; font-weight:700; color:#500C6B;">Core consumer service categories</div>
          <ul style="margin:6px 0 0 18px; padding:0; font-size:12px; line-height:1.55; color:#52606A;">
            {service_point_html}
          </ul>
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:8px;">{tag_html}</div>
      </div>
      <div style="flex:1 1 340px; min-width:280px; min-height:376px; display:flex; align-items:center; justify-content:center;">
        <div style="width:100%; max-width:376px; height:376px; border-radius:14px; overflow:hidden; background:#EBDFF0;">
          <img src="data:image/jpeg;base64,{encoded}" alt="Home care planning visual"
               style="display:block; width:100%; height:100%; object-fit:contain; border-radius:14px;" />
        </div>
      </div>
    </div>
    """


def _our_business_html() -> str:
    """Render business units as image-led cards in an About Us-style container."""
    cards = []
    for i, ((title, body), (image_file, alt)) in enumerate(
        zip(BUSINESS_UNITS, BUSINESS_IMAGES)
    ):
        encoded = base64.b64encode((UC_IMAGE_DIR / image_file).read_bytes()).decode("ascii")
        cards.append(
            "\n".join(
                line.strip()
                for line in textwrap.dedent(
                    f"""
                    <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;
                                padding:14px; display:flex; gap:14px; align-items:center;">
                      <div style="flex:0 0 88px; width:88px; height:88px; border-radius:12px; overflow:hidden;
                                  background:#EBDFF0;">
                        <img src="data:image/jpeg;base64,{encoded}" alt="{alt}"
                             style="display:block; width:100%; height:100%; object-fit:cover;" />
                      </div>
                      <div style="min-width:0;">
                        <span style="display:inline-flex; align-items:center; justify-content:center;
                                     padding:4px 10px; border-radius:999px; background:#500C6B; color:#ffffff;
                                     font-size:11px; font-weight:700;">{i + 1:02d}</span>
                        <div style="margin-top:6px; font-size:13px; font-weight:700; color:#500C6B;">
                          {title}
                        </div>
                        <div style="margin-top:6px; font-size:12px; line-height:1.5; color:#52606A;">
                          {body}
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
                        padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:12px;">Business Units</div>
              <h2 style="margin:0 0 18px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
                Our Business
              </h2>
              <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px;">
                {''.join(cards)}
              </div>
            </div>
            """
        ).strip().splitlines()
    )


def _home_services_html() -> str:
    """Render service groups in an About Us-style card with custom icons."""
    cards = []
    for title, body, icon_file, alt in SERVICE_GROUPS:
        encoded = base64.b64encode((ICON_DIR / icon_file).read_bytes()).decode("ascii")
        cards.append(
            "\n".join(
                line.strip()
                for line in textwrap.dedent(
                    f"""
                    <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;
                                padding:16px;">
                      <div style="display:flex; align-items:center; gap:12px;">
                        <div style="width:44px; height:44px; border-radius:12px; background:#EBDFF0;
                                    display:flex; align-items:center; justify-content:center; flex-shrink:0;">
                          <img src="data:image/svg+xml;base64,{encoded}" alt="{alt}"
                               style="width:30px; height:30px; object-fit:contain;" />
                        </div>
                        <div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">
                          {title}
                        </div>
                      </div>
                      <div style="margin-top:10px; font-size:12px; line-height:1.5; color:#52606A;{' text-align:center;' if body in ('AC service, appliance and stove repair', 'Repairs and installation work at home', 'Beauty and wellness services at home', 'Home painting and protection', 'Water purifiers and smart locks') else ''}">
                        {body}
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
                        padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:12px;">Home Services</div>
              <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
                Home Services at your Doorstep
              </h2>
              <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">
                Keep track of what you have had done, spot upcoming care needs early, and decide
                what makes sense for your home - without digging through old chats or guessing
                when maintenance is due.
              </p>
              <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">
                {''.join(cards)}
              </div>
            </div>
            """
        ).strip().splitlines()
    )


def _at_a_glance_html() -> str:
    """Render headline figures in an About Us-style card."""
    metrics = [
        ("Service rating", config.UC_SERVICE_RATING),
        ("Customers globally", config.UC_CUSTOMERS_GLOBALLY),
        ("Repeat share of NTV", f"~{config.REPEAT_NTV_PCT}%"),
    ]
    tiles = []
    for label, value in metrics:
        tiles.append(
            "\n".join(
                line.strip()
                for line in textwrap.dedent(
                    f"""
                    <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px;
                                padding:18px; text-align:center;">
                      <div style="font-size:2rem; font-weight:400; color:#500C6B; line-height:1.1;">{value}</div>
                      <div style="margin-top:8px; font-size:13px; font-weight:700; color:#500C6B;">{label}</div>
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
                        padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
              <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                          padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                          text-transform:uppercase; font-weight:700; margin-bottom:12px;">Key Figures</div>
              <h2 style="margin:0 0 18px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
                At a Glance
              </h2>
              <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">
                {''.join(tiles)}
              </div>
              <p style="margin:14px 0 0 0; font-size:11px; line-height:1.5; color:#6B7A85;">
                Source: {config.UC_FIGURES_SOURCE} · figures as on {config.UC_FIGURES_AS_OF} ·
                see docs/sources.md.
              </p>
            </div>
            """
        ).strip().splitlines()
    )


def _how_it_works_html() -> str:
    steps = [
        ("01", "Choose a service", "Customer selects a home or beauty service based on need, location, and available slots."),
        ("02", "Professional assigned", "A trained service professional is matched/assigned as per platform flow and availability."),
        ("03", "Service delivered at home", "The service is completed at the customer's home with platform-supported tracking/support."),
        ("04", "Feedback & repeat need", "After service, customers may rate the experience and return later for the same or another need."),
    ]
    cards = []
    for num, title, body in steps:
        cards.append(
            f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
  <div style="display:flex; align-items:center; justify-content:center; gap:10px; margin-bottom:8px; flex-wrap:wrap;">
    <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.68rem;padding:3px 9px;border-radius:999px;font-weight:700;">{num}</span>
    <div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{title}</div>
  </div>
  <div style="font-size:12px; line-height:1.55; color:#52606A;">{body}</div>
</div>"""
        )
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                  padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                  text-transform:uppercase; font-weight:700; margin-bottom:12px;">Customer Journey</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
        How Urban Company works
      </h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">
        A simple public view of how customers typically discover, book, and complete a home service.
      </p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">
        {''.join(cards)}
      </div>
    </div>
    """


def _why_it_matters_html() -> str:
    points = [
        ("Trust and convenience", "Customers look for reliable professionals, easy booking, and service at home without coordinating multiple vendors."),
        ("Quality and transparency", "Clear service expectations, pricing visibility, and post-service feedback help customers decide with confidence."),
        ("Repeat home-care needs", "Many home services are recurring (cleaning, AC, plumbing, pest control), which makes timing and follow-up decisions important."),
        ("Digital + human delivery", "The platform combines app/tech workflows with on-ground professional service delivery."),
    ]
    cards = []
    for i, (title, body) in enumerate(points, start=1):
        cards.append(
            f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
  <div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">
    <span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span>
    <div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{title}</div>
  </div>
  <div style="font-size:12px; line-height:1.55; color:#52606A;">{body}</div>
</div>"""
        )
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px;
                padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0;
                  padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em;
                  text-transform:uppercase; font-weight:700; margin-bottom:12px;">Value Proposition</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">
        What customers typically value
      </h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">
        Public-facing themes that shape how users experience home services on Urban Company.
      </p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">
        {''.join(cards)}
      </div>
    </div>
    """


def _glossary_html() -> str:
    terms = [
        ("Anchor booking", "A customer's first completed core-category booking in the anchor month (C4). InstaHelp is excluded as an anchor."),
        ("90-day repeat", "A completed booking in any category within 90 days of the anchor booking (C5). Redos/warranty/refunds do not count."),
        ("Core categories", "Deep Cleaning, AC Service, Plumbing, Salon, Pest Control, Appliance Repair."),
        ("InstaHelp exclusion", "Quick-service housekeeping (InstaHelp) is excluded as an anchor category for this metric (C4)."),
        ("D2-D5", "Need recognition (D2), mental availability (D3), consideration/choice (D4), and confidence to act (D5) in the post-service journey."),
    ]
    cards = []
    for i,(t,b) in enumerate(terms, start=1):
        cards.append(f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;">
<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span>
<div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div>
</div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div>
</div>""")
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Glossary</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Key terms</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">Key terms used across this app to connect Urban Company.</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _lifecycle_html() -> str:
    steps = [
        ("01","Service completed","A customer completes a home service (anchor or any prior service)."),
        ("02","Next need appears","A related or new need shows up later (maintenance, hygiene, repair, seasonality)."),
        ("03","Decide","Customer decides: book now, wait/watch, DIY, or ask for local help."),
        ("04","Action / no action","The right outcome may be a booking - or no action if there is no real need."),
    ]
    cards = []
    for n,t,b in steps:
        cards.append(f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:10px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.68rem;padding:3px 9px;border-radius:999px;font-weight:700;">{n}</span><div style="font-size:13px; font-weight:700; color:#500C6B;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""")
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Repeat Journey</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Customer lifecycle / repeat moments</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">A simple view of how a completed service can lead to a later repeat decision (D2-D5).</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _core_categories_snapshot_html() -> str:
    examples = {
        "Deep Cleaning": "Full-home/room deep clean before guests, move-in, or seasonal reset.",
        "AC Service": "Pre-summer servicing, weak cooling, unusual noise, or routine maintenance.",
        "Plumbing": "Leak, clog, low pressure, tap/fitting repair, or bathroom/kitchen fix.",
        "Salon": "At-home grooming/beauty services for routine or occasion needs.",
        "Pest Control": "Preventive treatment before monsoon or visible pest issue.",
        "Appliance Repair": "Appliance not working properly (washing machine, fridge, stove, etc.).",
    }
    cards=[]
    for i,cat in enumerate(config.CORE_CATEGORIES, start=1):
        body=examples.get(cat,"Core home-service category.")
        cards.append(f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B;">{cat}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{body}</div></div>""")
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">INSTA TALK CATEGORIES</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">INSTA TALK CATEGORIES</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">The 6 core categories used in Insta Talk (InstaHelp excluded as anchor per C4).</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _decision_moments_html() -> str:
    items = [
        ("After AC service","Is AC service due before summer"),
        ("After deep cleaning","Should I deep clean before guests or a move-in"),
        ("After pest control","Do I need pest control before monsoon"),
        ("After plumbing fix","Is this a small DIY fix or do I need a professional"),
        ("No clear need","Nothing seems wrong right now - should I wait"),
        ("Safety/urgency","Is this urgent enough to seek immediate help"),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Decision Moments</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Common decision moments after a service</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">Examples of the real questions that can appear after a service and trigger a repeat/no-action decision.</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _seasonal_examples_html() -> str:
    items=[
        ("AC before summer","Servicing/cleaning before peak heat to avoid last-minute breakdowns."),
        ("Pest control before monsoon","Preventive treatment when damp/weather conditions increase pest risk."),
        ("Deep cleaning before festivals/move-in","Periodic reset for hygiene, guests, or moving homes."),
        ("Appliance/plumbing checks before heavy use","Small checks before high-use periods to reduce urgent failures."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Recurring Needs</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Seasonal / recurring need examples</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">Common-sense examples of recurring home-care needs (not UC-private data).</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _before_during_after_html() -> str:
    items=[
        ("Before service","Customer identifies a need, compares options, checks slot/price fit, and decides whether to book now or wait."),
        ("During service","Professional visits and completes the job; customer expects quality, safety, and clear communication."),
        ("After service","Customer evaluates outcome, gives feedback, and may face a future repeat/maintenance decision."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Service Experience</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Before / during / after service experience</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _why_repeat_matters_html() -> str:
    items=[
        ("Convenience and trust","When the first experience is useful, repeat becomes easier than searching again from scratch."),
        ("Ongoing home-care needs","Many services recur naturally, so timely reminders/decisions can prevent last-minute stress."),
        ("Business outcome (project lens)","The project tracks 90-day repeat completion (C4/C5) as the outcome metric, using guardrails (C1-C3)."),
        ("Right repeat, not forced repeat","A good outcome is the right action ? including wait/DIY/no action when there is no real need."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Project Lens</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Why repeat matters (project lens)</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _trust_signals_html() -> str:
    items=[
        ("Ratings & feedback","Post-service ratings/feedback help customers evaluate quality and decide whether to return."),
        ("Professional matching","Platform-led matching/assignment aims to reduce search effort for customers."),
        ("Support & issue handling","Support channels and service issue flows influence trust and repeat confidence (kept general)."),
        ("Transparent service flow","Clear service selection, expectations, and communication improve decision confidence."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Trust Signals</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Public trust/support signals</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">General/public-safe signals that can influence trust and repeat behavior.</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _business_model_html() -> str:
    items=[
        ("Marketplace role","Urban Company connects customers who need services with service professionals who provide them."),
        ("Supply side","Professionals deliver on-ground services (skills, time, quality)."),
        ("Demand side","Customers look for convenient, trusted home services."),
        ("Platform layer","Technology supports discovery, matching, scheduling, communication, and feedback loops."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Business Model</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">UC business model (high level, public)</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _page_is_isnt_html() -> str:
    items=[
        ("What this page is","Public, high-level context about Urban Company and how it connects to this graduation project."),
        ("What this page is not","Not internal UC data, not a booking flow, not a pricing/promotions page, and not a logged-in/app view."),
        ("Public-only boundary (C3)","Uses permitted public information only; no logged-in UC pages or app scraping."),
        ("No action on behalf of user (C2)","This app does not book services, message professionals, or take account actions."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Scope</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">What this page is / isn?t</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _data_uses_html() -> str:
    items=[
        ("Uses","Public corpus, anonymized interviews (R01?R06 style), MVP tool traces/feedback, and app-generated outputs."),
        ("Does not use","No logged-in UC data, no private customer records, no PII collection, no booking/account actions."),
        ("How to read evidence","Observed vs inferred vs unknown is labeled in project pages where relevant."),
        ("Storage note","Some outputs are local/session artifacts; no account linkage (C3)."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Data Boundaries</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">What data this project uses vs doesn?t use</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _constraints_badges_html() -> str:
    items=[
        ("C1 - No nudges/discounts","No discounts, coupons, memberships, pricing changes, or urgency/spam nudges."),
        ("C2 - No account actions","No booking, messaging, or actions on a customer's behalf."),
        ("C3 - Public sources only","Only permitted public sources; no logged-in UC pages/app scraping; no PII collection."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Constraints</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Constraints applied in this app</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _risks_followup_html() -> str:
    items=[
        ("Missed maintenance","Small issues can grow (e.g., AC/plumbing) when follow-up is forgotten."),
        ("Last-minute booking stress","Urgent needs create hassle when planning is delayed."),
        ("Unnecessary spend/action","Without clarity, users may book too early or take the wrong action."),
        ("Trust drop","Poor timing or irrelevant nudges can reduce confidence in future decisions."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Problem Context</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Risks of poor follow-up</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _personas_html() -> str:
    items=[
        ("Busy working professional","Wants reliable home services with minimal coordination; may forget routine maintenance."),
        ("Family household","Manages multiple recurring needs (cleaning, AC, pest control) and values timing clarity."),
        ("Renter / new mover","Needs setup/cleaning/repairs around move-in and may not know local service cadence."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div>
<div style="margin-top:8px; font-size:11px; color:#6B7A85;">Illustrative persona (anonymous).</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Personas</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Persona/context examples</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _quality_loop_html() -> str:
    steps = [
        ("01", "Booking", "Customer selects the service, slot, and location based on the need."),
        ("02", "Service delivery", "A professional completes the service at the customer's home as scheduled."),
        ("03", "Rating/feedback", "Customer shares feedback on quality, timing, and overall experience."),
        ("04", "Improvement / repeat decision", "Feedback supports improvement, and the customer decides whether to return or wait."),
    ]
    chips = "".join([f"""<div style="background:#FFFFFF;border:1px solid #E6D9EA;border-radius:14px;padding:14px;text-align:center;">
<span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{n}</span>
<div style="margin-top:8px;font-size:13px;font-weight:700;color:#500C6B;">{t}</div>
<div style="margin-top:6px;font-size:12px;line-height:1.55;color:#52606A;">{d}</div></div>""" for n, t, d in steps])
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Feedback Loop</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Service quality loop</h2>
      <p style="margin:0 0 18px 0; font-size:0.96rem; line-height:1.6; color:#3B4C57;">A simple loop showing how service experience and feedback can influence repeat decisions.</p>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:14px;">{chips}</div>
    </div>
    """


def _timeline_html() -> str:
    items=[
        ("Public-company context","Urban Company operates as a technology-enabled home services marketplace (public context)."),
        ("Multi-category services","Covers beauty/wellness and home repairs/maintenance categories across markets."),
        ("Platform + on-ground delivery","Combines digital booking/support with professional service delivery."),
        ("Source note","For specific public milestones/dates, refer to cited public sources in docs/sources.md (C3)."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Public Snapshot</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Urban Company at a glance (public-only snapshot)</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def _sources_note_html() -> str:
    return f"""
    <div style="background:#FFFFFF; border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:14px 16px; margin-top:24px;">
      <div style="font-size:0.84rem; font-weight:700; color:#500C6B; margin-bottom:6px;">Sources / last-updated note</div>
      <div style="font-size:0.82rem; line-height:1.6; color:#3B4C57;">
        Public information only (C3). No logged-in UC pages/app scraping and no PII. Figures shown in "At a Glance" are from: {config.UC_FIGURES_SOURCE} (as on {config.UC_FIGURES_AS_OF}); see <span style="background-color:#EBDFF0;color:#500C6B;padding:1px 5px;border-radius:4px;font-family:monospace;">docs/sources.md</span> for source log.
      </div>
    </div>
    """


def _next_pages_html() -> str:
    items=[
        ("Problem Definition","Understand the target problem, D2?D5 framing, and constraints."),
        ("MVP","Try the 4-step continuity flow (no booking/account actions)."),
        ("Success Metrics","See how the project measures value and guardrails."),
    ]
    cards=[f"""<div style="background:#FFFFFF; border:1px solid #E6D9EA; border-radius:14px; padding:16px; text-align:center;">
<div style="display:flex; align-items:center; justify-content:center; gap:8px; margin-bottom:8px; flex-wrap:wrap;"><span style="display:inline-block;background:#500C6B;color:#FFFFFF;font-size:0.62rem;padding:2px 8px;border-radius:999px;font-weight:700;">{i:02d}</span><div style="font-size:13px; font-weight:700; color:#500C6B; line-height:1.35;">{t}</div></div>
<div style="font-size:12px; line-height:1.55; color:#52606A;">{b}</div></div>""" for i,(t,b) in enumerate(items, start=1)]
    return f"""
    <div style="background:#F7F1F9; border:1px solid #E6D9EA; border-radius:18px; padding:26px; margin-top:24px; box-shadow:0 16px 36px rgba(15,27,38,0.08);">
      <div style="display:inline-block; background:#EBDFF0; color:#500C6B; border:1px solid #D9C6E0; padding:5px 12px; border-radius:999px; font-size:11px; letter-spacing:0.09em; text-transform:uppercase; font-weight:700; margin-bottom:12px;">Navigation</div>
      <h2 style="margin:0 0 10px 0; font-size:1.55rem; line-height:1.25; font-weight:700; color:#500C6B;">Next pages in this app</h2>
      <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px;">{''.join(cards)}</div>
    </div>
    """


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption(
        "A technology-driven platform connecting customers with trusted professionals "
        "for home and beauty needs - from cleaning and repairs to salon and spa services."
    )

    st.markdown(_about_html(), unsafe_allow_html=True)
    st.markdown(_our_business_html(), unsafe_allow_html=True)
    st.markdown(_home_services_html(), unsafe_allow_html=True)
    st.markdown(_how_it_works_html(), unsafe_allow_html=True)
    st.markdown(_why_it_matters_html(), unsafe_allow_html=True)
    st.markdown(_at_a_glance_html(), unsafe_allow_html=True)

    st.markdown(_glossary_html(), unsafe_allow_html=True)
    st.markdown(_lifecycle_html(), unsafe_allow_html=True)
    st.markdown(_core_categories_snapshot_html(), unsafe_allow_html=True)
    st.markdown(_decision_moments_html(), unsafe_allow_html=True)
    st.markdown(_seasonal_examples_html(), unsafe_allow_html=True)
    st.markdown(_before_during_after_html(), unsafe_allow_html=True)
    st.markdown(_trust_signals_html(), unsafe_allow_html=True)
    st.markdown(_business_model_html(), unsafe_allow_html=True)
    st.markdown(_constraints_badges_html(), unsafe_allow_html=True)
    st.markdown(_risks_followup_html(), unsafe_allow_html=True)
    st.markdown(_personas_html(), unsafe_allow_html=True)
    st.markdown(_quality_loop_html(), unsafe_allow_html=True)
    st.markdown(_timeline_html(), unsafe_allow_html=True)
    st.markdown(_sources_note_html(), unsafe_allow_html=True)



render()
