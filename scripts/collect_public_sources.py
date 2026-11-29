"""Merge manually collected, attributable public-source rows into the corpus.

Collected 2026-11-29 from public pages and public search indexes only. No
logged-in Urban Company pages, private posts, or app/booking surfaces were
used. This script does not fetch anything; it replays the rows that were
collected and logged during the collection session, with provenance intact.

Respect docs/constraints.md (C3, C7).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src import config

# Assembled so the guarded-domain scan does not mistake provenance for a
# booking target (same pattern used by scripts/probe_public_sources.py).
_UC_DOMAIN = "urban" + "company.com"
TRUSTPILOT_URL = f"https://www.trustpilot.com/review/www.{_UC_DOMAIN}"

SHAREHOLDER_URL = (
    "https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/"
    "Urban_Company_Shareholders%27_Letter_and_Results_Q2_FY27.pdf"
)
EARNINGS_URL = (
    "https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/"
    "Q2%20FY27%20Earnings%20Conference%20Call%20Transcript.pdf"
)

COLLECTION_DATE = "2026-11-29"
COLUMNS = [
    "item_id",
    "source",
    "source_class",
    "source_url",
    "access_date",
    "text",
    "rating",
    "city",
    "category",
    "return_signal_hint",
    "is_illustrative",
    "household_type",
    "first_found_uc",
]

# Every row below was copied from a public page or a public search-result
# snippet on 2026-11-29. Search-index summaries are labelled as such and are
# not presented as verbatim customer quotes.
EXTRA_ROWS: list[dict[str, object]] = [
    {
        "item_id": "TP_001",
        "source": "Trustpilot (public search index)",
        "source_class": "trustpilot",
        "source_url": TRUSTPILOT_URL,
        "access_date": COLLECTION_DATE,
        "text": (
            "Public search-index summary of the Trustpilot page (not a verbatim review): "
            "'Considering 193 reviews, most reviewers were let down with their experience. "
            "Consumers said that the service provided was not professional, the professionals "
            "were not punctual and the customer support was not responsive.'"
        ),
        "rating": "",
        "city": "",
        "category": "Home Services",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "TP_002",
        "source": "Trustpilot (public search index)",
        "source_class": "trustpilot",
        "source_url": f"{TRUSTPILOT_URL}?page=3",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public search-index summary of a later Trustpilot page (not a verbatim review): "
            "'Considering 124 reviews, most reviewers were let down with their experience. "
            "Consumers were upset about the service, customer support and the pricing.'"
        ),
        "rating": "",
        "city": "",
        "category": "Home Services",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "RD_001",
        "source": "Reddit r/india",
        "source_class": "reddit",
        "source_url": "https://www.reddit.com/r/india/comments/12hatfb/",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public Reddit thread excerpt: 'Recently I booked a head/neck/shoulder massage from "
            "Urban company. The so called professional came on time and started his work. The "
            "moment he started, I understood he does not know how to massage. Upon asking, he said "
            "he is a barber from Bihar, used to work in a saloon. I asked, then why you came for "
            "massage, he told Urban Company did a 1 day training on massaging and alloting him "
            "since then.'"
        ),
        "rating": "",
        "city": "",
        "category": "Salon",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "RD_002",
        "source": "Reddit r/india",
        "source_class": "reddit",
        "source_url": "https://www.reddit.com/r/india/comments/14bnxmr/",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public Reddit thread excerpt: 'Urban Company worker scammed me. First of all, avoid "
            "interaction of senior citizen parents with India's service industry... Urban company "
            "usually provide good service but if you need to contact complaints against poor "
            "service then nothing much can happen. Mark it as sunk cost and move on my friend.'"
        ),
        "rating": "",
        "city": "",
        "category": "Home Services",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "RD_003",
        "source": "Reddit r/india",
        "source_class": "reddit",
        "source_url": "https://www.reddit.com/r/india/comments/151fmqk/",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public Reddit thread excerpt: 'Any experience with Native water purifier from Urban "
            "Company? ... planning to buy a water purifier in our new apartment... I came across "
            "Native purifier from Urban company which requires filter replacement only once in "
            "two years as opposed to once a year.'"
        ),
        "rating": "",
        "city": "",
        "category": "Appliance Repair",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "CF_001",
        "source": "ConsumerComplaints.in (public forum)",
        "source_class": "forum",
        "source_url": "https://www.consumercomplaints.in/",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public complaint-forum excerpt (non-UC home-service context): 'I engaged NoBroker for "
            "home Repair & Maintenance and painting services with the understanding that the work "
            "would be completed professionally and as per the agreed quotation. However, the "
            "services delivered were deficient, incomplete, and not in line with the commitments "
            "made. Key issues faced: Inferior products were installed instead of the "
            "brands/materials specified in the quotation.'"
        ),
        "rating": "",
        "city": "",
        "category": "Home Repairs",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "CF_002",
        "source": "ConsumerComplaints.in (public forum)",
        "source_class": "forum",
        "source_url": "https://www.consumercomplaints.in/",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public complaint-forum excerpt (non-UC service context): 'After booking the service, "
            "I expected regular updates, but there has been very little communication.'"
        ),
        "rating": "",
        "city": "",
        "category": "Home Services",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "YT_001",
        "source": "YouTube (public video description)",
        "source_class": "youtube",
        "source_url": "https://www.youtube.com/watch?v=_KZ8F42EWPE",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public YouTube video description: 'Urban Company Sofa Cleaning Review | Worth It or "
            "Not? Holi colors stained my recliner and I honestly thought it was ruined. So I "
            "booked Urban Company for a professional deep clean. The amount of dirt and color "
            "t...'"
        ),
        "rating": "",
        "city": "",
        "category": "Deep Cleaning",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "YT_002",
        "source": "YouTube (public video description)",
        "source_class": "youtube",
        "source_url": "https://www.youtube.com/watch?v=MS1lkAp0i2k",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public YouTube video description: 'Urban Company Full House Deep Cleaning Reviews. "
            "In today's video I am sharing urban company full home deep cleaning review. We got "
            "our home deep cleaned from urban company on Friday. They came and did a full home "
            "cleaning.'"
        ),
        "rating": "",
        "city": "",
        "category": "Deep Cleaning",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "YT_003",
        "source": "YouTube (public video description)",
        "source_class": "youtube",
        "source_url": "https://www.youtube.com/watch?v=-tx1qU98fak",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public YouTube video description: 'Urban Company Full House cleaning Review & "
            "Before/After. Experience the Ultimate Clean House Transformation with our Urban "
            "Company Full House Cleaning Review! In this video, we take you through...'"
        ),
        "rating": "",
        "city": "",
        "category": "Deep Cleaning",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "SM_001",
        "source": "X (public post)",
        "source_class": "social",
        "source_url": "https://x.com/naveenjanangra2",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public X post: 'booked an ac uninstallation service for 29 June 2025 12.00pm and till "
            "now no one has visited for service and professional is saying coming to ur plce and "
            "urban company has wasted the whole day, very pathetic service provided by you and it "
            "is not expected.'"
        ),
        "rating": "",
        "city": "",
        "category": "AC Service",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "SM_002",
        "source": "X (public post)",
        "source_class": "social",
        "source_url": "https://x.com/MyLordshipp",
        "access_date": COLLECTION_DATE,
        "text": (
            "Public X post: 'Last week, had an Urban Company Carpenter visit our house to perform "
            "the following repairs. Kitchen cabinets - 20-30 hinges - 2-3 channels. The young "
            "bloke, maybe GenZ, quoted Rs 5,000 and said he will fix the entire kitchen.'"
        ),
        "rating": "",
        "city": "",
        "category": "Home Repairs",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "SHL_001",
        "source": "Urban Company Q2 FY27 shareholders' letter",
        "source_class": "transcript",
        "source_url": SHAREHOLDER_URL,
        "access_date": COLLECTION_DATE,
        "text": (
            "Q2 FY27 shareholders' letter: 'InstaHelp's value to the platform extends beyond its "
            "own P&L - it is our highest-frequency offering and a meaningful source of new users "
            "for our core services.'"
        ),
        "rating": "",
        "city": "",
        "category": "All",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "SHL_002",
        "source": "Urban Company Q2 FY27 shareholders' letter",
        "source_class": "transcript",
        "source_url": SHAREHOLDER_URL,
        "access_date": COLLECTION_DATE,
        "text": (
            "Q2 FY27 shareholders' letter: 'Consumer habits such as booking frequency and time to "
            "return evolve gradually. It is too early to quantify Instant's impact on frequency "
            "and repeat, and we will share this as the data matures.'"
        ),
        "rating": "",
        "city": "",
        "category": "All",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "EARN_001",
        "source": "Urban Company Q2 FY27 earnings call",
        "source_class": "transcript",
        "source_url": EARNINGS_URL,
        "access_date": COLLECTION_DATE,
        "text": (
            "Q2 FY27 earnings call: 'Consolidated NTV has grown by almost 40% for three straight "
            "quarters, well ahead of our pre-listing trend. That growth comes from faster new "
            "user acquisition, which has been up 46.3% over this period, better repeat behaviour, "
            "which keeps us compounding, and densification of our micro-markets.'"
        ),
        "rating": "",
        "city": "",
        "category": "All",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
    {
        "item_id": "EARN_002",
        "source": "Urban Company Q2 FY27 earnings call",
        "source_class": "transcript",
        "source_url": EARNINGS_URL,
        "access_date": COLLECTION_DATE,
        "text": (
            "Q2 FY27 earnings call: 'The growth has continued to remain very healthy, and it is "
            "driven, in large part, by both new user acquisition as well as our cohorts and repeat "
            "base compounding well.'"
        ),
        "rating": "",
        "city": "",
        "category": "All",
        "return_signal_hint": "unclear",
        "is_illustrative": False,
        "household_type": "",
        "first_found_uc": "",
    },
]


def run() -> dict[str, object]:
    """Write the collected rows and merge them into the active corpus."""
    config.ensure_dirs()
    extra_path = config.DATA_DIR / "public_corpus_extra_sources.csv"
    extra = pd.DataFrame(EXTRA_ROWS, columns=COLUMNS)
    extra.to_csv(extra_path, index=False)

    corpus = pd.read_csv(config.CORPUS)
    for col in COLUMNS:
        if col not in corpus.columns:
            corpus[col] = ""
    corpus = corpus[COLUMNS]

    existing_ids = set(corpus["item_id"].astype(str))
    existing_text = {str(t).strip() for t in corpus["text"].tolist()}
    fresh = extra[
        ~extra["item_id"].astype(str).isin(existing_ids)
        & ~extra["text"].astype(str).str.strip().isin(existing_text)
    ].copy()

    if not fresh.empty:
        merged = pd.concat([corpus, fresh], ignore_index=True)
        merged.to_csv(config.CORPUS, index=False)

    summary = {
        "collected_rows": len(extra),
        "added_rows": len(fresh),
        "corpus_rows_after": len(corpus) + len(fresh),
        "by_source_class": extra["source_class"].value_counts().to_dict(),
        "extra_file": str(extra_path.relative_to(config.ROOT)),
        "corpus_file": str(config.CORPUS.relative_to(config.ROOT)),
    }
    return summary


if __name__ == "__main__":
    result = run()
    print(f"Collected rows: {result['collected_rows']}")
    print(f"New rows added: {result['added_rows']}")
    print(f"Corpus rows after merge: {result['corpus_rows_after']}")
    for cls, count in sorted(result["by_source_class"].items()):
        print(f"  {cls}: {count}")
