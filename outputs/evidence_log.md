# AI Evidence Log — Urban Company Graduation Project

> Public document. Respect docs/constraints.md. No PII.

## Sources & Volume

| Source | Items |
|---|---:|
| App Store (India) | 465 |
| ConsumerComplaints.in (public forum) | 2 |
| Google Play | 170 |
| Reddit r/india | 3 |
| Trustpilot (public search index) | 2 |
| Urban Company Q2 FY27 earnings call | 2 |
| Urban Company Q2 FY27 shareholders' letter | 2 |
| X (public post) | 2 |
| YouTube (public video description) | 3 |

- Total items loaded: **679**
- Total items kept after cleaning/redaction: **651**
- PII redactions: **0**
- Illustrative sample used: **False**

## Theme Taxonomy

- **T1_POST_SERVICE_CLOSURE — Post-service closure gap**: After service, no clear next step/closure; need fades.
- **T2_NEED_RECOGNITION — Need recognition gap**: Customer doesn't recognize when next need arises.
- **T3_MENTAL_AVAILABILITY — Mental availability gap**: UC not top-of-mind when need arises.
- **T4_CATEGORY_AWARENESS — Category awareness gap**: Customer unaware UC offers needed category.
- **T5_LOCAL_WHATSAPP_DEFAULT — Local/WhatsApp default**: Defaults to local provider/neighbour/WhatsApp/family.
- **T6_DECISION_CONFIDENCE — Decision confidence gap**: Unsure what service is needed / DIY vs professional.
- **T7_PLANNING_SEASONALITY — Planning/seasonality gap**: Need is seasonal/planned but not anticipated.
- **T8_EXPERIENCE_QUALITY — Experience/quality issue**: Service quality/experience issue.
- **T9_PRICE_OFFER — Price/offer expectation**: Price/discount/incentive expectation.
- **T10_REDO_REFUND — Redo/refund/warranty**: Redo/warranty/refund case.
- **T11_UNCLASSIFIED — Unclassified**: Insufficient signal.

## Golden Set Agreement

- Status: **ok**
- Labelled rows: **20 / 20**
- Overall agreement: **65.0%**
- Return-signal agreement: **80.0%**

### Disagreements

| Item | Engine | Human | Note |
|---|---|---|---|
| AS_14756309264 | T11_UNCLASSIFIED | T8_EXPERIENCE_QUALITY | Payment deducted, no booking shown, customer-care numbers unreachable; clear experience/support friction, not a continuity gap. No explicit return decision. |
| AS_14728453249 | T11_UNCLASSIFIED | T8_EXPERIENCE_QUALITY | Unauthorized auto-rescheduling, no human support, forced cancellation and failed rebooking; clear experience/friction failure and no completed second booking. |
| AS_14712634466 | T10_REDO_REFUND | T8_EXPERIENCE_QUALITY | Serious unresolved installation and safety complaint with repeated delays and accountability failure; mentions possible switch to a competitor but still requests an appointment, so return outcome is unresolved. |
| AS_14703984678 | T11_UNCLASSIFIED | T6_DECISION_CONFIDENCE | Unclear plumbing scope at booking (internal water pipes excluded) led to visitation charges; service-definition/decision-information gap, not a discount request. No explicit rebooking evidence. |
| AS_14694517436 | T11_UNCLASSIFIED | T8_EXPERIENCE_QUALITY | Repeated appointment inaccuracy, unavailability and late/no-show waiting over two months; clear reliability experience failure, but no explicit return or switch decision stated. |
| AS_14684426684 | T11_UNCLASSIFIED | T8_EXPERIENCE_QUALITY | Pack booking cancelled last minute with chatbot-only support; explicit intent to stop using UC and escalate legally. Clear experience/support failure, not a continuity gap. |
| AS_14665866831 | T11_UNCLASSIFIED | T8_EXPERIENCE_QUALITY | Unauthorized rescheduling without customer approval; experience/friction complaint, not a continuity gap. No explicit rebooking decision stated. |

### Confusion Matrix (rows=human, cols=engine)

| Human \ Engine | T1_POST_SERVICE_CLOSURE | T2_NEED_RECOGNITION | T3_MENTAL_AVAILABILITY | T4_CATEGORY_AWARENESS | T5_LOCAL_WHATSAPP_DEFAULT | T6_DECISION_CONFIDENCE | T7_PLANNING_SEASONALITY | T8_EXPERIENCE_QUALITY | T9_PRICE_OFFER | T10_REDO_REFUND | T11_UNCLASSIFIED |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| T1_POST_SERVICE_CLOSURE | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T2_NEED_RECOGNITION | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T3_MENTAL_AVAILABILITY | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T4_CATEGORY_AWARENESS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T5_LOCAL_WHATSAPP_DEFAULT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T6_DECISION_CONFIDENCE | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| T7_PLANNING_SEASONALITY | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T8_EXPERIENCE_QUALITY | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 5 |
| T9_PRICE_OFFER | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| T10_REDO_REFUND | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T11_UNCLASSIFIED | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |

## Corrections (AI output rejected/corrected)

### AS_14756309264
- **AI output:** T11_UNCLASSIFIED (engine)
- **Human correction:** T8_EXPERIENCE_QUALITY
- **Why it was wrong:** Payment was deducted, no booking was shown and customer-care numbers were unreachable. The engine missed this because the text does not use obvious complaint keywords; it is an experience/support failure, not insufficient signal.
- **What changed:** No prompt/code change yet. Logged rule candidate: treat payment-without-booking and unreachable-support reports as T8_EXPERIENCE_QUALITY rather than T11_UNCLASSIFIED.

### AS_14712634466
- **AI output:** T10_REDO_REFUND (engine)
- **Human correction:** T8_EXPERIENCE_QUALITY
- **Why it was wrong:** The review describes an unfinished installation, a safety concern and repeated delays. The engine over-read this as a redo/refund case; no redo, refund or warranty was requested.
- **What changed:** No prompt/code change yet. Logged rule candidate: require an explicit redo/refund/warranty request before coding T10; unresolved execution and safety complaints belong under T8.

### AS_14703984678
- **AI output:** T11_UNCLASSIFIED (engine)
- **Human correction:** T6_DECISION_CONFIDENCE
- **Why it was wrong:** The customer could not tell that internal water pipes were excluded, so they booked the wrong scope and paid visitation charges. That is a service-definition/decision-information gap, not insufficient signal.
- **What changed:** No prompt/code change yet. Logged rule candidate: code unclear service scope at booking as T6_DECISION_CONFIDENCE, not T11_UNCLASSIFIED.

## Bias Handling

- Source mix: {'app_store': 465, 'play_store': 170, 'transcript': 4, 'reddit': 3, 'youtube': 3, 'trustpilot': 2, 'forum': 2, 'social': 2}
- Complaint-heavy share: 98.2% (639 items)
- Silent-nonreturner proxy count: 0
- Limitation: Public posts over-represent vocal/negative experiences, and customers who quietly never return leave little or no public trace. Interview evidence is required to correct this blind spot.

## Limitations

- Public data over-represents vocal and negative experiences; quiet non-returners are under-observed.
- Illustrative sample data, if used, is for workflow demonstration only and must be replaced with real public evidence before submission.
- LLM coding is probabilistic; golden-set review and human corrections are required.
- This evidence log does not include PII and must not include screenshots, invoices, addresses, phone numbers, or personal documents.