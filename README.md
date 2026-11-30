# Urban Company — Home Care Companion

Public, customer-side prototype for the **NextLeap PM Fellowship Graduation Project** (Nov 2026, PMF Cohort 52).  
**Constraint:** No bookings, no account access, no discounts/coupons/pricing/professional-pay changes. Public information only.  
All work must respect [`docs/constraints.md`](docs/constraints.md).

## Key Docs

| Doc | Purpose |
|---|---|
| [`PRD.md`](PRD.md) | Product requirements, scope, acceptance criteria, milestones |
| [`docs/brief.md`](docs/brief.md) | Original graduation project brief |
| [`docs/constraints.md`](docs/constraints.md) | Canonical C1–C10 constraints and QA assertions |
| [`docs/methodology.md`](docs/methodology.md) | Discovery/evaluation methodology |
| [`docs/sources.md`](docs/sources.md) | Public source log and access notes |
| [`docs/deploy_streamlit_cloud.md`](docs/deploy_streamlit_cloud.md) | Streamlit Cloud deployment guide |
| [`docs/interview_guide.md`](docs/interview_guide.md) | Ready-to-run kit for the 5–6 anonymized interviews (C6/C7) |
| [`docs/mvp_test_script.md`](docs/mvp_test_script.md) | Moderator script + tasks for the 3 real MVP user tests |
| [`docs/qa_report.md`](docs/qa_report.md) | QA report snapshot |
| [`prompts/cursor-gemini-prompts.md`](prompts/cursor-gemini-prompts.md) | Cursor/Gemini prompt pack (P0–P13) |

## Current Status

- **Build:** MVP, Discovery Engine, Evidence Log, Research/Strategy pages, and 10-slide deck are implemented.
- **Real data:** active corpus `data/public_corpus_merged.csv` holds **679 real public rows** across nine source classes (App Store, Google Play, Trustpilot, Reddit, consumer-complaint forums, YouTube, X, shareholder letter, earnings transcript); 651 rows kept after ingest/redaction. Discovery results, evidence log, and deck regenerated from real data.
- **Human validation:** `data/golden_set.csv` has **20/20 hand-labelled rows** (golden agreement **65.0%**, return-signal agreement **80.0%**). `data/interviews.csv` has **6 real anonymized interviews** (R01–R06, consent obtained, 24-11-2026); synthesis and deck slide 5 are derived from those rows.
- **QA:** `python -m scripts.qa_check` currently reports **15/15 PASS**.
- **Deterministic audit:** `python -m scripts.audit_tool_choice` covers **18 tasks** (12 router + 6 four-step implementation); tool accuracy **94.4%**, route accuracy **94.4%**, no-action recognition **66.7%** on 3 no-need tasks, incorrect routes **5.6%**. This is a system self-check, not user testing.
- **Insta Talk guidance:** next-cycle care plans (Watch for / Note down / Review), 3-question guided intake with safety pausing, need cues, category awareness, decision-confidence questions, route-choice guidance, confidence v2 (source class + freshness + match), coverage badges per review cue, quick prompt chips, a private session summary with edit/reset, leading-indicator capture for intake and continuity, post-service continuity loop, and a no-action path. All are local, guidance-only, and based on user input plus `data/public_reference.csv`.
- **Pending before submission:** >=3 real MVP user tests (template: `data/mvp_user_tests.csv`), fellow-name exclusion set locally, Streamlit deployment/public links. No measured 90-day booking lift is claimed.

## What This Repo Contains

- **Home Care Companion MVP** (Streamlit): 4-step wizard — one combined Step 1 form for anonymous home profile + household service history with a single Save/Reset pair, guided 3-question intake, private 90-day care plan with Watch for / Note down / Review sections, coverage badges and confidence breakdown, need cues, category awareness, decision-confidence questions and route-choice guidance, grounded summary with Markdown/.ics/JSON export, Need Decider with quick prompt chips and explicit no-action route, post-service continuity loop, private session summary, and local leading-indicator capture.
- **AI Discovery Engine**: ingests public feedback, codes into fixed T1–T11 taxonomy, aggregates, bias report, golden-set evaluation.
- **Evidence Log**: sources/volume, agreement, per-theme precision/recall, confusion matrix, corrections, bias/limitations; MD/PDF downloads.
- **Deck**: 10-slide message-first PDF (`outputs/NL_UrbanCompany.pdf`).
- **QA**: `python -m scripts.qa_check`.

## Architecture

```text
Public sources (CSV/paste/public URLs metadata)
        │
        ▼
src/ingest.py  ── PII redaction, C3 guard, dedupe
        │
        ▼
src/engine.py  ── T1–T11 coding (LLM or deterministic fallback)
        │
        ├── src/eval.py        ── golden set, agreement, evidence log
        ├── src/opportunity.py ── D1–D6 opportunity ranking (T9 excluded)
        ▼
outputs/discovery_results.json, evidence_log.md/pdf
        │
        ▼
Streamlit app (app.py + views/*)
  - MVP (src/mvp.py): build_calendar, route_need, reflect
  - Guidance (src/insta_talk.py): guided_intake_plan, care_plan, confidence_v2, coverage_badge, continuity_loop, mode_response, guardrails, why-not notes
  - Discovery/Evidence/Research/Problem/Testing/Metrics/Risks/Deck
        │
        ▼
outputs/NL_UrbanCompany.pdf, tool_trace.jsonl, mvp_feedback.jsonl
```

## Run Locally

```powershell
cd C:\Users\Daman-Simran\Desktop\NextLeap-PMF-Projects-2026\NextLeap-A1-UC-GP-23-November-2026
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env  # optional: add GEMINI_API_KEY
python -m streamlit run app.py --server.headless true --server.address 0.0.0.0 --server.port 8501 --browser.gatherUsageStats false
```

Optional LLM: set `GEMINI_API_KEY` in `.env` or Streamlit secrets. The app should run without it using deterministic fallback.

## Run the Pipeline

```powershell
# Build/load sample corpus and run discovery
python -m src.ingest
python -m src.engine

# Generate golden template / evaluate (after manual labeling)
python -m src.eval

# Build deck PDF
python -m src.deck

# Run the deterministic tool-choice audit
python -m scripts.audit_tool_choice

# Run QA
python -m scripts.qa_check
```

## Data Files (Public / Anonymized Only)

| File | Expected columns | Notes |
|---|---|---|
| `data/public_corpus.csv` | `item_id,source,source_class,source_url,access_date,text,rating,city,category,return_signal_hint,is_illustrative` | Public sources only (C3). No logged-in UC/app scraping. |
| `data/golden_set.csv` | `item_id,text,human_primary_theme,human_return_signal,human_note` | 20 rows hand-labelled by the user; **do not fabricate labels**. |
| `data/interviews.csv` | `respondent_id,interview_date,consent,city_tier,household_type,decision_maker,last_booking_date,category,total_bookings,anchor_booking_date,returner_90d,subsequent_need,Q4_discovery,Q5_booking_reason,Q6_provider_choice,Q7_post_service,Q8_expectations,Q9_next_need,Q10_arrangement,Q11_considered_UC,Q12_alternative,Q13_return_motivation,Q14_barriers,Q15_planning,Q16_tracking_value,Q17_decision_information,Q18_usefulness,main_barrier,notes,quote,theme_code` | 6 real anonymized interviews (R01–R06), both `returner_90d` values, 4 categories, consent and date recorded, no PII (C6/C7). |
| `data/mvp_user_tests.csv` | `test_id,participant_id,test_date,segment,task_id,task,expected_evidence,observed,time_on_task_min,task_success,feedback_useful,feedback_relevance,tool_evidence,pii_check,no_account_action,change_next_iteration` | 3-row collection template. `TO_FILL` means not yet collected; only filled rows count as evidence. No names or contact details. |
| `data/public_reference.csv` | `need,trigger,typical_timing_days,public_basis,source_url,source_class,freshness,match_strength` | Public, non-UC-specific reference facts with source class, link-freshness state and source-to-need match strength. |

## Re-collect / Replace Data

1. Collect **public** feedback only (app stores, public forums, public social posts, public transcripts). Do **not** scrape logged-in Urban Company surfaces or use private data.
   - App Store (India) reviews can be refreshed with `python -m scripts.collect_appstore` (public Apple RSS endpoint).
2. Replace or append rows in `data/public_corpus.csv` with the schema above; keep provenance (`source_url`, `access_date`, `source_class`).
3. Run discovery via `python -m src.engine` or the Discovery Engine page.
4. Manually label 20 rows in `data/golden_set.csv`. Do not fabricate labels.
5. Keep `data/interviews.csv` as real anonymized interviews only; R01–R06 are complete.
6. Run >=3 MVP user tests, fill `data/mvp_user_tests.csv`, and the MVP Testing page will count only completed rows. Do not fabricate observations.

## Deliverables

| Deliverable | App / Artifact | Status |
|---|---|---|
| AI Discovery Engine | `views/2_Discovery_Engine.py` | Implemented |
| 10-slide deck | `outputs/NL_UrbanCompany.pdf`, `views/10_Deck.py` | Draft generated |
| Deployed AI-native MVP | `app.py`, `views/1_MVP.py`, `src/insta_talk.py` | Implemented locally with history input, guided intake, coverage badges, confidence v2, quick prompts, session summary, continuity loop, leading-indicator capture, plan export, reminders, and explicit no-action; deploy pending |
| AI Evidence Log | `views/3_Evidence_Log.py`, `outputs/evidence_log.md`, `outputs/evidence_log.pdf` | Draft generated |

## Deployed URLs

- Streamlit app: `<ADD_STREAMLIT_CLOUD_URL>`
- Evidence log: `<ADD_PUBLIC_EVIDENCE_LOG_URL>`
- Deck PDF: `<ADD_PUBLIC_DECK_PDF_URL>`

## Submission Checklist

- [ ] `docs/constraints.md` respected; no C1/C2/C3 violations.
- [x] Public corpus collected (real public data, not only illustrative sample) — 679 rows across nine public source classes; 651 kept after ingest.
- [x] `data/golden_set.csv` has 20 manually labelled rows (agreement 65.0%).
- [x] `data/interviews.csv` has 6 real anonymized interviews (R01–R06), both `returner_90d` values, 4 categories.
- [ ] >=3 MVP user tests completed in `data/mvp_user_tests.csv`; synthesis counts only completed rows.
- [x] `outputs/evidence_log.md` and `outputs/evidence_log.pdf` regenerated after real data updates.
- [x] `outputs/NL_UrbanCompany.pdf` rebuilt with real interview slide (10 slides max, no fellow name).
- [x] `python -m scripts.qa_check` passes 15/15; `python -m scripts.audit_tool_choice` covers 18 deterministic tasks.
- [ ] App deployed on Streamlit Cloud; public links added above.
- [ ] `config.FELLOW_NAME_TO_EXCLUDE` set locally before final deck QA (do not commit personal name).
