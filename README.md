<h1 align="center">Urban Company - Insta Talk</h1>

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

- **Build:** MVP (Insta Talk), Discovery Engine, Evidence Log, Research/Strategy pages, supporting project pages, and 10-slide deck are implemented.
- **App pages:** Urban Company, MVP, AI Discovery Engine, AI Evidence Log, Metric Decomposition, Problem Definition, User Research, MVP Testing, Success Metrics, Risks, Deck, Competitors, and About Insta Talk.
- **Real data:** active corpus `data/public_corpus_merged.csv` holds **679 real public rows** across nine source classes (App Store, Google Play, Trustpilot, Reddit, consumer-complaint forums, YouTube, X, shareholder letter, earnings transcript); 651 rows kept after ingest/redaction. Discovery results, evidence log, and deck regenerated from real data.
- **Human validation:** `data/golden_set.csv` has **20/20 hand-labelled rows** (golden agreement **65.0%**, return-signal agreement **80.0%**). `data/interviews.csv` has **6 real anonymized interviews** (R01–R06, consent obtained, 24-11-2026); synthesis and deck slide 5 are derived from those rows.
- **QA:** `python -m scripts.qa_check` currently reports **15/15 PASS**.
- **Deterministic audit:** `python -m scripts.audit_tool_choice` covers **18 tasks** (12 router + 6 four-step implementation); tool accuracy **94.4%**, route accuracy **94.4%**, no-action recognition **66.7%** on 3 no-need tasks, incorrect routes **5.6%**. This is a system self-check, not user testing.
- **Insta Talk (implemented):** 4-step MVP with combined Step 1 home-details save/reset, Step 2 guided 3-question intake + own-care-plan builder (including personal notes), Step 3 quick prompts + Need Decider/No-action routing + public-reference grounding, and Step 4 post-service continuity loop/reflection. Includes next-cycle care plans (Watch for / Note down / Review), need cues, category awareness, decision-confidence questions, route-choice guidance, confidence v2 (source class + freshness + match), coverage badges, private session summary with edit/reset, leading-indicator capture, and local-only exports (PDF/Markdown/.ics/JSON/checklist where applicable). No booking, no account access, no discounts/nudges.
- **Pending before submission:** >=3 real MVP user tests (template: `data/mvp_user_tests.csv`), fellow-name exclusion set locally, Streamlit deployment/public links. No measured 90-day booking lift is claimed.

## What This Repo Contains

- **Home Care Companion MVP / Insta Talk** (Streamlit): 4-step customer-side flow — Step 1 anonymous home details (combined profile + service history, single Save/Reset), Step 2 guided 3-question intake and own-care-plan builder (with personal notes and PDF export), Step 3 Insta Talk quick prompts + Need Decider/route-choice guidance + explicit no-action path + public-reference grounding, Step 4 post-service reflection/continuity loop. Includes next-cycle care plans (Watch for / Note down / Review), need cues, category awareness, decision-confidence questions, confidence v2, coverage badges, private session summary/edit/reset, local leading-indicator capture, and local exports (PDF/Markdown/.ics/JSON/checklist where applicable).
- **AI Discovery Engine**: ingests public feedback, codes into fixed T1–T11 taxonomy, aggregates, bias report, golden-set evaluation; includes “How your AI Discovery Engine works” PDF export.
- **Evidence Log**: sources/volume, corpus processing summary, agreement, per-theme precision/recall, confusion matrix, corrections, bias/limitations; MD/PDF downloads.
- **Research / strategy pages**: Metric Decomposition, Problem Definition, User Research, MVP Testing, Success Metrics, Risks.
- **Supporting pages**: Urban Company (project context), Competitors, About Insta Talk, Deck.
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
  - MVP/Insta Talk (src/mvp.py, src/insta_talk.py): profile + history, guided intake, own care plan, next-cycle care plan, need cues, route/decider/no-action guidance, reflection + continuity loop, session summary, local exports
  - Discovery/Evidence (views + src/engine.py, src/eval.py): corpus coding, evidence log, discovery "how it works" export
  - Research/Strategy pages: Urban Company, Metric Decomposition, Problem Definition, User Research, MVP Testing, Success Metrics, Risks, Competitors, About Insta Talk
  - Deck: 10-slide narrative view + PDF artifact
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
| AI Discovery Engine | `views/2_Discovery_Engine.py` | Implemented (corpus coding, results, bias, exports, “How your AI Discovery Engine works” PDF) |
| 10-slide deck | `outputs/NL_UrbanCompany.pdf`, `views/10_Deck.py` | Draft generated |
| Deployed AI-native MVP (Insta Talk) | `app.py`, `views/1_MVP.py`, `src/insta_talk.py` | Implemented locally: 4-step flow, guided intake, own/next-cycle care plans, quick prompts, Need Decider/no-action route, continuity loop, session summary/edit-reset, local PDF/MD/ICS/JSON/checklist exports, public-reference grounding; deploy pending |
| AI Evidence Log | `views/3_Evidence_Log.py`, `outputs/evidence_log.md`, `outputs/evidence_log.pdf` | Implemented / draft artifact generated |
| Research & strategy pages | `views/4_Metric_Decomposition.py`, `views/6_Problem_Definition.py`, `views/5_User_Research.py`, `views/7_MVP_Testing.py`, `views/8_Success_Metrics.py`, `views/9_Risks.py` | Implemented |
| Supporting pages | `views/0_Urban_Company.py`, `views/11_Competitors.py`, `views/12_About_Insta_Talk.py` | Implemented |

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

## SCREENSHOTS

Screenshots 1-135 from `outputs/screenshots`.

| Screenshot 1 | Screenshot 2 | Screenshot 3 |
| --- | --- | --- |
| <a href="outputs/screenshots/Urban_Company_1_Scrsht-12-06-2026_08_53_AM.png"><img src="outputs/screenshots/Urban_Company_1_Scrsht-12-06-2026_08_53_AM.png" width="260" alt="Screenshot 1"></a> | <a href="outputs/screenshots/Urban_Company_Competitors_2_Scrsht-12-06-2026_08_57_AM.png"><img src="outputs/screenshots/Urban_Company_Competitors_2_Scrsht-12-06-2026_08_57_AM.png" width="260" alt="Screenshot 2"></a> | <a href="outputs/screenshots/About_Insta_Talk_Steps_3_Scrsht-12-06-2026_08_59_AM.png"><img src="outputs/screenshots/About_Insta_Talk_Steps_3_Scrsht-12-06-2026_08_59_AM.png" width="260" alt="Screenshot 3"></a> |

| Screenshot 4 | Screenshot 5 | Screenshot 6 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_4_Scrsht-12-06-2026_09_01_AM.png"><img src="outputs/screenshots/Insta_Talk_4_Scrsht-12-06-2026_09_01_AM.png" width="260" alt="Screenshot 4"></a> | <a href="outputs/screenshots/Insta_Talk_5_Scrsht-12-06-2026_02_06_PM.png"><img src="outputs/screenshots/Insta_Talk_5_Scrsht-12-06-2026_02_06_PM.png" width="260" alt="Screenshot 5"></a> | <a href="outputs/screenshots/Insta_Talk_6_Scrsht-12-06-2026_02_11_PM.png"><img src="outputs/screenshots/Insta_Talk_6_Scrsht-12-06-2026_02_11_PM.png" width="260" alt="Screenshot 6"></a> |

| Screenshot 7 | Screenshot 8 | Screenshot 9 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_7_Scrsht-12-06-2026_02_12_PM.png"><img src="outputs/screenshots/Insta_Talk_7_Scrsht-12-06-2026_02_12_PM.png" width="260" alt="Screenshot 7"></a> | <a href="outputs/screenshots/Insta_Talk_8_Scrsht-12-06-2026_02_14_PM.png"><img src="outputs/screenshots/Insta_Talk_8_Scrsht-12-06-2026_02_14_PM.png" width="260" alt="Screenshot 8"></a> | <a href="outputs/screenshots/Insta_Talk_9_Scrsht-12-06-2026_02_15_PM.png"><img src="outputs/screenshots/Insta_Talk_9_Scrsht-12-06-2026_02_15_PM.png" width="260" alt="Screenshot 9"></a> |

| Screenshot 10 | Screenshot 11 | Screenshot 12 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_10_Scrsht-12-06-2026_02_17_PM.png"><img src="outputs/screenshots/Insta_Talk_10_Scrsht-12-06-2026_02_17_PM.png" width="260" alt="Screenshot 10"></a> | <a href="outputs/screenshots/Insta_Talk_11_Scrsht-12-06-2026_02_18_PM.png"><img src="outputs/screenshots/Insta_Talk_11_Scrsht-12-06-2026_02_18_PM.png" width="260" alt="Screenshot 11"></a> | <a href="outputs/screenshots/Insta_Talk_12_Scrsht-12-06-2026_02_20_PM.png"><img src="outputs/screenshots/Insta_Talk_12_Scrsht-12-06-2026_02_20_PM.png" width="260" alt="Screenshot 12"></a> |

| Screenshot 13 | Screenshot 14 | Screenshot 15 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_13_Scrsht12-06-2026_02_21_PM.png"><img src="outputs/screenshots/Insta_Talk_13_Scrsht12-06-2026_02_21_PM.png" width="260" alt="Screenshot 13"></a> | <a href="outputs/screenshots/Insta_Talk_14_Scrsht-12-06-2026_02_22_PM.png"><img src="outputs/screenshots/Insta_Talk_14_Scrsht-12-06-2026_02_22_PM.png" width="260" alt="Screenshot 14"></a> | <a href="outputs/screenshots/Insta_Talk_15_Scrsht-12-06-2026_02_23_PM.png"><img src="outputs/screenshots/Insta_Talk_15_Scrsht-12-06-2026_02_23_PM.png" width="260" alt="Screenshot 15"></a> |

| Screenshot 16 | Screenshot 17 | Screenshot 18 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_16_Scrsht-12-06-2026_02_26_PM.png"><img src="outputs/screenshots/Insta_Talk_16_Scrsht-12-06-2026_02_26_PM.png" width="260" alt="Screenshot 16"></a> | <a href="outputs/screenshots/Insta_Talk_17_Scrsht-12-06-2026_02_28_PM.png"><img src="outputs/screenshots/Insta_Talk_17_Scrsht-12-06-2026_02_28_PM.png" width="260" alt="Screenshot 17"></a> | <a href="outputs/screenshots/Insta_Talk_18_Scrsht-12-06-2026_02_29_PM.png"><img src="outputs/screenshots/Insta_Talk_18_Scrsht-12-06-2026_02_29_PM.png" width="260" alt="Screenshot 18"></a> |

| Screenshot 19 | Screenshot 20 | Screenshot 21 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_19_Scrsht-12-06-2026_02_31_PM.png"><img src="outputs/screenshots/Insta_Talk_19_Scrsht-12-06-2026_02_31_PM.png" width="260" alt="Screenshot 19"></a> | <a href="outputs/screenshots/Insta_Talk_20_Scrsht-12-06-2026_02_32_PM.png"><img src="outputs/screenshots/Insta_Talk_20_Scrsht-12-06-2026_02_32_PM.png" width="260" alt="Screenshot 20"></a> | <a href="outputs/screenshots/Insta_Talk_21_Scrsht-12-06-2026_02_35_PM.png"><img src="outputs/screenshots/Insta_Talk_21_Scrsht-12-06-2026_02_35_PM.png" width="260" alt="Screenshot 21"></a> |

| Screenshot 22 | Screenshot 23 | Screenshot 24 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_22_Scrsht-12-10-2026_11_30_AM.png"><img src="outputs/screenshots/Insta_Talk_22_Scrsht-12-10-2026_11_30_AM.png" width="260" alt="Screenshot 22"></a> | <a href="outputs/screenshots/Insta_Talk_23_Scrsht-12-06-2026_02_37_PM.png"><img src="outputs/screenshots/Insta_Talk_23_Scrsht-12-06-2026_02_37_PM.png" width="260" alt="Screenshot 23"></a> | <a href="outputs/screenshots/Insta_Talk_24_Scrsht-12-06-2026_02_39_PM.png"><img src="outputs/screenshots/Insta_Talk_24_Scrsht-12-06-2026_02_39_PM.png" width="260" alt="Screenshot 24"></a> |

| Screenshot 25 | Screenshot 26 | Screenshot 27 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_25_Scrsht-12-06-2026_02_40_PM.png"><img src="outputs/screenshots/Insta_Talk_25_Scrsht-12-06-2026_02_40_PM.png" width="260" alt="Screenshot 25"></a> | <a href="outputs/screenshots/Insta_Talk_26_Scrsht-12-06-2026_02_43_PM.png"><img src="outputs/screenshots/Insta_Talk_26_Scrsht-12-06-2026_02_43_PM.png" width="260" alt="Screenshot 26"></a> | <a href="outputs/screenshots/Insta_Talk_27_Scrsht-12-06-2026_02_45_PM.png"><img src="outputs/screenshots/Insta_Talk_27_Scrsht-12-06-2026_02_45_PM.png" width="260" alt="Screenshot 27"></a> |

| Screenshot 28 | Screenshot 29 | Screenshot 30 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_28_Scrsht-12-06-2026_02_47_PM.png"><img src="outputs/screenshots/Insta_Talk_28_Scrsht-12-06-2026_02_47_PM.png" width="260" alt="Screenshot 28"></a> | <a href="outputs/screenshots/Insta_Talk_29_Scrsht-12-06-2026_02_48_PM.png"><img src="outputs/screenshots/Insta_Talk_29_Scrsht-12-06-2026_02_48_PM.png" width="260" alt="Screenshot 29"></a> | <a href="outputs/screenshots/Insta_Talk_30_Scrsht12-06-2026_02_49_PM.png"><img src="outputs/screenshots/Insta_Talk_30_Scrsht12-06-2026_02_49_PM.png" width="260" alt="Screenshot 30"></a> |

| Screenshot 31 | Screenshot 32 | Screenshot 33 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_31_Scrsht12-06-2026_02_50_PM.png"><img src="outputs/screenshots/Insta_Talk_31_Scrsht12-06-2026_02_50_PM.png" width="260" alt="Screenshot 31"></a> | <a href="outputs/screenshots/Insta_Talk_32_Scrsht-12-06-2026_02_52_PM.png"><img src="outputs/screenshots/Insta_Talk_32_Scrsht-12-06-2026_02_52_PM.png" width="260" alt="Screenshot 32"></a> | <a href="outputs/screenshots/Insta_Talk_33_Scrsht-12-06-2026_02_54_PM.png"><img src="outputs/screenshots/Insta_Talk_33_Scrsht-12-06-2026_02_54_PM.png" width="260" alt="Screenshot 33"></a> |

| Screenshot 34 | Screenshot 35 | Screenshot 36 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_34_Scrsht-12-06-2026_02_55_PM.png"><img src="outputs/screenshots/Insta_Talk_34_Scrsht-12-06-2026_02_55_PM.png" width="260" alt="Screenshot 34"></a> | <a href="outputs/screenshots/Insta_Talk_35_Scrsht-12-06-2026_02_57_PM.png"><img src="outputs/screenshots/Insta_Talk_35_Scrsht-12-06-2026_02_57_PM.png" width="260" alt="Screenshot 35"></a> | <a href="outputs/screenshots/Insta_Talk_36_Scrsht-12-06-2026_02_58_PM.png"><img src="outputs/screenshots/Insta_Talk_36_Scrsht-12-06-2026_02_58_PM.png" width="260" alt="Screenshot 36"></a> |

| Screenshot 37 | Screenshot 38 | Screenshot 39 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_37_Scrsht-12-06-2026_02_59_PM.png"><img src="outputs/screenshots/Insta_Talk_37_Scrsht-12-06-2026_02_59_PM.png" width="260" alt="Screenshot 37"></a> | <a href="outputs/screenshots/Insta_Talk_38_Scrsht-12-06-2026_03_01_PM.png"><img src="outputs/screenshots/Insta_Talk_38_Scrsht-12-06-2026_03_01_PM.png" width="260" alt="Screenshot 38"></a> | <a href="outputs/screenshots/Insta_Talk_39_Scrsht-12-06-2026_03_02_PM.png"><img src="outputs/screenshots/Insta_Talk_39_Scrsht-12-06-2026_03_02_PM.png" width="260" alt="Screenshot 39"></a> |

| Screenshot 40 | Screenshot 41 | Screenshot 42 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_40_Scrsht-12-06-2026_03_04_PM.png"><img src="outputs/screenshots/Insta_Talk_40_Scrsht-12-06-2026_03_04_PM.png" width="260" alt="Screenshot 40"></a> | <a href="outputs/screenshots/Insta_Talk_41_Scrsht-12-06-2026_03_06_PM.png"><img src="outputs/screenshots/Insta_Talk_41_Scrsht-12-06-2026_03_06_PM.png" width="260" alt="Screenshot 41"></a> | <a href="outputs/screenshots/Insta_Talk_42_Scrsht-12-06-2026_03_07_PM.png"><img src="outputs/screenshots/Insta_Talk_42_Scrsht-12-06-2026_03_07_PM.png" width="260" alt="Screenshot 42"></a> |

| Screenshot 43 | Screenshot 44 | Screenshot 45 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_43_Scrsht-12-06-2026_03_09_PM.png"><img src="outputs/screenshots/Insta_Talk_43_Scrsht-12-06-2026_03_09_PM.png" width="260" alt="Screenshot 43"></a> | <a href="outputs/screenshots/Insta_Talk_44_Scrsht-12-06-2026_03_10_PM.png"><img src="outputs/screenshots/Insta_Talk_44_Scrsht-12-06-2026_03_10_PM.png" width="260" alt="Screenshot 44"></a> | <a href="outputs/screenshots/Insta_Talk_45_Scrsht-12-06-2026_03_11_PM.png"><img src="outputs/screenshots/Insta_Talk_45_Scrsht-12-06-2026_03_11_PM.png" width="260" alt="Screenshot 45"></a> |

| Screenshot 46 | Screenshot 47 | Screenshot 48 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_46_Scrsht-12-06-2026_03_12_PM.png"><img src="outputs/screenshots/Insta_Talk_46_Scrsht-12-06-2026_03_12_PM.png" width="260" alt="Screenshot 46"></a> | <a href="outputs/screenshots/Insta_Talk_47_Scrsht-12-06-2026_03_14_PM.png"><img src="outputs/screenshots/Insta_Talk_47_Scrsht-12-06-2026_03_14_PM.png" width="260" alt="Screenshot 47"></a> | <a href="outputs/screenshots/Insta_Talk_48_Scrsht-12-06-2026_03_15_PM.png"><img src="outputs/screenshots/Insta_Talk_48_Scrsht-12-06-2026_03_15_PM.png" width="260" alt="Screenshot 48"></a> |

| Screenshot 49 | Screenshot 50 | Screenshot 51 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_49_Scrsht-12-06-2026_03_17_PM.png"><img src="outputs/screenshots/Insta_Talk_49_Scrsht-12-06-2026_03_17_PM.png" width="260" alt="Screenshot 49"></a> | <a href="outputs/screenshots/Insta_Talk_50_Scrsht-12-06-2026_03_19_PM.png"><img src="outputs/screenshots/Insta_Talk_50_Scrsht-12-06-2026_03_19_PM.png" width="260" alt="Screenshot 50"></a> | <a href="outputs/screenshots/Insta_Talk_51_Scrsht-12-06-2026_03_20_PM.png"><img src="outputs/screenshots/Insta_Talk_51_Scrsht-12-06-2026_03_20_PM.png" width="260" alt="Screenshot 51"></a> |

| Screenshot 52 | Screenshot 53 | Screenshot 54 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_52_Scrsht-12-06-2026_03_23_PM.png"><img src="outputs/screenshots/Insta_Talk_52_Scrsht-12-06-2026_03_23_PM.png" width="260" alt="Screenshot 52"></a> | <a href="outputs/screenshots/Insta_Talk_53_Scrsht-12-06-2026_03_24_PM.png"><img src="outputs/screenshots/Insta_Talk_53_Scrsht-12-06-2026_03_24_PM.png" width="260" alt="Screenshot 53"></a> | <a href="outputs/screenshots/Insta_Talk_54_Scrsht-12-06-2026_03_26_PM.png"><img src="outputs/screenshots/Insta_Talk_54_Scrsht-12-06-2026_03_26_PM.png" width="260" alt="Screenshot 54"></a> |

| Screenshot 55 | Screenshot 56 | Screenshot 57 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_55_Scrsht-12-06-2026_03_29_PM.png"><img src="outputs/screenshots/Insta_Talk_55_Scrsht-12-06-2026_03_29_PM.png" width="260" alt="Screenshot 55"></a> | <a href="outputs/screenshots/Insta_Talk_56_Scrsht-12-06-2026_03_30_PM.png"><img src="outputs/screenshots/Insta_Talk_56_Scrsht-12-06-2026_03_30_PM.png" width="260" alt="Screenshot 56"></a> | <a href="outputs/screenshots/Insta_Talk_57_Scrsht-12-06-2026_03_34_PM.png"><img src="outputs/screenshots/Insta_Talk_57_Scrsht-12-06-2026_03_34_PM.png" width="260" alt="Screenshot 57"></a> |

| Screenshot 58 | Screenshot 59 | Screenshot 60 |
| --- | --- | --- |
| <a href="outputs/screenshots/Insta_Talk_58_Scrsht-12-06-2026_03_33_PM.png"><img src="outputs/screenshots/Insta_Talk_58_Scrsht-12-06-2026_03_33_PM.png" width="260" alt="Screenshot 58"></a> | <a href="outputs/screenshots/Insta_Talk_59_Scrsht-12-06-2026_03_37_PM.png"><img src="outputs/screenshots/Insta_Talk_59_Scrsht-12-06-2026_03_37_PM.png" width="260" alt="Screenshot 59"></a> | <a href="outputs/screenshots/Insta_Talk_60_Scrsht-12-06-2026_03_39_PM.png"><img src="outputs/screenshots/Insta_Talk_60_Scrsht-12-06-2026_03_39_PM.png" width="260" alt="Screenshot 60"></a> |

| Screenshot 61 | Screenshot 62 | Screenshot 63 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_61_Scrsht-12-08-2026_03_08_PM.png"><img src="outputs/screenshots/Discovery_Engine_61_Scrsht-12-08-2026_03_08_PM.png" width="260" alt="Screenshot 61"></a> | <a href="outputs/screenshots/Discovery_Engine_62_Scrsht-12-06-2026_03_42_PM.png"><img src="outputs/screenshots/Discovery_Engine_62_Scrsht-12-06-2026_03_42_PM.png" width="260" alt="Screenshot 62"></a> | <a href="outputs/screenshots/Discovery_Engine_63_Scrsht-12-06-2026_03_45_PM.png"><img src="outputs/screenshots/Discovery_Engine_63_Scrsht-12-06-2026_03_45_PM.png" width="260" alt="Screenshot 63"></a> |

| Screenshot 64 | Screenshot 65 | Screenshot 66 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_64_Scrsht-12-06-2026_03_50_PM.png"><img src="outputs/screenshots/Discovery_Engine_64_Scrsht-12-06-2026_03_50_PM.png" width="260" alt="Screenshot 64"></a> | <a href="outputs/screenshots/Discovery_Engine_65_Scrsht-12-06-2026_03_52_PM.png"><img src="outputs/screenshots/Discovery_Engine_65_Scrsht-12-06-2026_03_52_PM.png" width="260" alt="Screenshot 65"></a> | <a href="outputs/screenshots/Discovery_Engine_66_Scrsht-12-06-2026_03_54_PM.png"><img src="outputs/screenshots/Discovery_Engine_66_Scrsht-12-06-2026_03_54_PM.png" width="260" alt="Screenshot 66"></a> |

| Screenshot 67 | Screenshot 68 | Screenshot 69 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_67_Scrsht-12-06-2026_03_55_PM.png"><img src="outputs/screenshots/Discovery_Engine_67_Scrsht-12-06-2026_03_55_PM.png" width="260" alt="Screenshot 67"></a> | <a href="outputs/screenshots/Discovery_Engine_68_Scrsht-12-06-2026_04_04_PM.png"><img src="outputs/screenshots/Discovery_Engine_68_Scrsht-12-06-2026_04_04_PM.png" width="260" alt="Screenshot 68"></a> | <a href="outputs/screenshots/Discovery_Engine_69_Scrsht12-06-2026_04_05_PM.png"><img src="outputs/screenshots/Discovery_Engine_69_Scrsht12-06-2026_04_05_PM.png" width="260" alt="Screenshot 69"></a> |

| Screenshot 70 | Screenshot 71 | Screenshot 72 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_70_Scrsht-12-06-2026_04_08_PM.png"><img src="outputs/screenshots/Discovery_Engine_70_Scrsht-12-06-2026_04_08_PM.png" width="260" alt="Screenshot 70"></a> | <a href="outputs/screenshots/Discovery_Engine_71_Scrsht-12-06-2026_04_11_PM.png"><img src="outputs/screenshots/Discovery_Engine_71_Scrsht-12-06-2026_04_11_PM.png" width="260" alt="Screenshot 71"></a> | <a href="outputs/screenshots/Discovery_Engine_72_Scrsht-12-06-2026_04_13_PM.png"><img src="outputs/screenshots/Discovery_Engine_72_Scrsht-12-06-2026_04_13_PM.png" width="260" alt="Screenshot 72"></a> |

| Screenshot 73 | Screenshot 74 | Screenshot 75 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_73_Scrsht-12-06-2026_04_16_PM.png"><img src="outputs/screenshots/Discovery_Engine_73_Scrsht-12-06-2026_04_16_PM.png" width="260" alt="Screenshot 73"></a> | <a href="outputs/screenshots/Discovery_Engine_74_Scrsht12-06-2026_04_17_PM.png"><img src="outputs/screenshots/Discovery_Engine_74_Scrsht12-06-2026_04_17_PM.png" width="260" alt="Screenshot 74"></a> | <a href="outputs/screenshots/Discovery_Engine_75_Scrsht-12-06-2026_04_18_PM.png"><img src="outputs/screenshots/Discovery_Engine_75_Scrsht-12-06-2026_04_18_PM.png" width="260" alt="Screenshot 75"></a> |

| Screenshot 76 | Screenshot 77 | Screenshot 78 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_76_Scrsht-12-06-2026_04_19_PM.png"><img src="outputs/screenshots/Discovery_Engine_76_Scrsht-12-06-2026_04_19_PM.png" width="260" alt="Screenshot 76"></a> | <a href="outputs/screenshots/Discovery_Engine_77_Scrsht-12-06-2026_04_21_PM.png"><img src="outputs/screenshots/Discovery_Engine_77_Scrsht-12-06-2026_04_21_PM.png" width="260" alt="Screenshot 77"></a> | <a href="outputs/screenshots/Discovery_Engine_78_Scrsht-12-06-2026_04_22_PM.png"><img src="outputs/screenshots/Discovery_Engine_78_Scrsht-12-06-2026_04_22_PM.png" width="260" alt="Screenshot 78"></a> |

| Screenshot 79 | Screenshot 80 | Screenshot 81 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_79_Scrsht-12-06-2026_04_24_PM.png"><img src="outputs/screenshots/Discovery_Engine_79_Scrsht-12-06-2026_04_24_PM.png" width="260" alt="Screenshot 79"></a> | <a href="outputs/screenshots/Discovery_Engine_80_Scrsht-12-06-2026_04_25_PM.png"><img src="outputs/screenshots/Discovery_Engine_80_Scrsht-12-06-2026_04_25_PM.png" width="260" alt="Screenshot 80"></a> | <a href="outputs/screenshots/Discovery_Engine_81_Scrsht-12-06-2026_04_27_PM.png"><img src="outputs/screenshots/Discovery_Engine_81_Scrsht-12-06-2026_04_27_PM.png" width="260" alt="Screenshot 81"></a> |

| Screenshot 82 | Screenshot 83 | Screenshot 84 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_82_Scrsht-12-06-2026_04_28_PM.png"><img src="outputs/screenshots/Discovery_Engine_82_Scrsht-12-06-2026_04_28_PM.png" width="260" alt="Screenshot 82"></a> | <a href="outputs/screenshots/Discovery_Engine_83_Scrsht12-06-2026_04_31_PM.png"><img src="outputs/screenshots/Discovery_Engine_83_Scrsht12-06-2026_04_31_PM.png" width="260" alt="Screenshot 83"></a> | <a href="outputs/screenshots/Discovery_Engine_84_Scrsht-12-06-2026_04_32_PM.png"><img src="outputs/screenshots/Discovery_Engine_84_Scrsht-12-06-2026_04_32_PM.png" width="260" alt="Screenshot 84"></a> |

| Screenshot 85 | Screenshot 86 | Screenshot 87 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_85_Scrsht-12-06-2026_04_33_PM.png"><img src="outputs/screenshots/Discovery_Engine_85_Scrsht-12-06-2026_04_33_PM.png" width="260" alt="Screenshot 85"></a> | <a href="outputs/screenshots/Discovery_Engine_86_Scrsht-12-06-2026_04_35_PM.png"><img src="outputs/screenshots/Discovery_Engine_86_Scrsht-12-06-2026_04_35_PM.png" width="260" alt="Screenshot 86"></a> | <a href="outputs/screenshots/Discovery_Engine_87_Scrsht-12-06-2026_04_36_PM.png"><img src="outputs/screenshots/Discovery_Engine_87_Scrsht-12-06-2026_04_36_PM.png" width="260" alt="Screenshot 87"></a> |

| Screenshot 88 | Screenshot 89 | Screenshot 90 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_88_Scrsht-12-06-2026_04_38_PM.png"><img src="outputs/screenshots/Discovery_Engine_88_Scrsht-12-06-2026_04_38_PM.png" width="260" alt="Screenshot 88"></a> | <a href="outputs/screenshots/Discovery_Engine_89_Scrsht-12-06-2026_04_39_PM.png"><img src="outputs/screenshots/Discovery_Engine_89_Scrsht-12-06-2026_04_39_PM.png" width="260" alt="Screenshot 89"></a> | <a href="outputs/screenshots/Discovery_Engine_90_Scrsht-12-06-2026_04_41_PM.png"><img src="outputs/screenshots/Discovery_Engine_90_Scrsht-12-06-2026_04_41_PM.png" width="260" alt="Screenshot 90"></a> |

| Screenshot 91 | Screenshot 92 | Screenshot 93 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_91_Scrsht-12-06-2026_04_43_PM.png"><img src="outputs/screenshots/Discovery_Engine_91_Scrsht-12-06-2026_04_43_PM.png" width="260" alt="Screenshot 91"></a> | <a href="outputs/screenshots/Discovery_Engine_92_Scrsht12-06-2026_04_44_PM.png"><img src="outputs/screenshots/Discovery_Engine_92_Scrsht12-06-2026_04_44_PM.png" width="260" alt="Screenshot 92"></a> | <a href="outputs/screenshots/Discovery_Engine_93_Scrsht-12-06-2026_04_45_PM.png"><img src="outputs/screenshots/Discovery_Engine_93_Scrsht-12-06-2026_04_45_PM.png" width="260" alt="Screenshot 93"></a> |

| Screenshot 94 | Screenshot 95 | Screenshot 96 |
| --- | --- | --- |
| <a href="outputs/screenshots/Discovery_Engine_94_Scrsht-12-06-2026_04_47_PM.png"><img src="outputs/screenshots/Discovery_Engine_94_Scrsht-12-06-2026_04_47_PM.png" width="260" alt="Screenshot 94"></a> | <a href="outputs/screenshots/Discovery_Engine_95_Scrsht-12-10-2026_11_40_AM.png"><img src="outputs/screenshots/Discovery_Engine_95_Scrsht-12-10-2026_11_40_AM.png" width="260" alt="Screenshot 95"></a> | <a href="outputs/screenshots/Evidence_Log_96_Scrsht-12-06-2026_04_53_PM.png"><img src="outputs/screenshots/Evidence_Log_96_Scrsht-12-06-2026_04_53_PM.png" width="260" alt="Screenshot 96"></a> |

| Screenshot 97 | Screenshot 98 | Screenshot 99 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_97_Scrsht-12-06-2026_04_55_PM.png"><img src="outputs/screenshots/Evidence_Log_97_Scrsht-12-06-2026_04_55_PM.png" width="260" alt="Screenshot 97"></a> | <a href="outputs/screenshots/Evidence_Log_98_Scrsht-12-06-2026_04_56_PM.png"><img src="outputs/screenshots/Evidence_Log_98_Scrsht-12-06-2026_04_56_PM.png" width="260" alt="Screenshot 98"></a> | <a href="outputs/screenshots/Evidence_Log_99_Scrsht-12-06-2026_04_58_PM.png"><img src="outputs/screenshots/Evidence_Log_99_Scrsht-12-06-2026_04_58_PM.png" width="260" alt="Screenshot 99"></a> |

| Screenshot 100 | Screenshot 101 | Screenshot 102 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_100_Scrsht-12-06-2026_04_59_PM.png"><img src="outputs/screenshots/Evidence_Log_100_Scrsht-12-06-2026_04_59_PM.png" width="260" alt="Screenshot 100"></a> | <a href="outputs/screenshots/Evidence_Log_101_Scrsht-12-06-2026_05_00_PM.png"><img src="outputs/screenshots/Evidence_Log_101_Scrsht-12-06-2026_05_00_PM.png" width="260" alt="Screenshot 101"></a> | <a href="outputs/screenshots/Evidence_Log_102_Scrsht-12-06-2026_05_02_PM.png"><img src="outputs/screenshots/Evidence_Log_102_Scrsht-12-06-2026_05_02_PM.png" width="260" alt="Screenshot 102"></a> |

| Screenshot 103 | Screenshot 104 | Screenshot 105 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_103_Scrsht-12-06-2026_05_03_PM.png"><img src="outputs/screenshots/Evidence_Log_103_Scrsht-12-06-2026_05_03_PM.png" width="260" alt="Screenshot 103"></a> | <a href="outputs/screenshots/Evidence_Log_104_Scrsht-12-06-2026_05_05_PM.png"><img src="outputs/screenshots/Evidence_Log_104_Scrsht-12-06-2026_05_05_PM.png" width="260" alt="Screenshot 104"></a> | <a href="outputs/screenshots/Evidence_Log_105_Scrsht-12-06-2026_05_06_PM.png"><img src="outputs/screenshots/Evidence_Log_105_Scrsht-12-06-2026_05_06_PM.png" width="260" alt="Screenshot 105"></a> |

| Screenshot 106 | Screenshot 107 | Screenshot 108 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_106_Scrsht-12-06-2026_05_07_PM.png"><img src="outputs/screenshots/Evidence_Log_106_Scrsht-12-06-2026_05_07_PM.png" width="260" alt="Screenshot 106"></a> | <a href="outputs/screenshots/Evidence_Log_107_Scrsht-12-06-2026_05_09_PM.png"><img src="outputs/screenshots/Evidence_Log_107_Scrsht-12-06-2026_05_09_PM.png" width="260" alt="Screenshot 107"></a> | <a href="outputs/screenshots/Evidence_Log_108_Scrsht-12-06-2026_05_10_PM.png"><img src="outputs/screenshots/Evidence_Log_108_Scrsht-12-06-2026_05_10_PM.png" width="260" alt="Screenshot 108"></a> |

| Screenshot 109 | Screenshot 110 | Screenshot 111 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_109_Scrsht12-06-2026_05_12_PM.png"><img src="outputs/screenshots/Evidence_Log_109_Scrsht12-06-2026_05_12_PM.png" width="260" alt="Screenshot 109"></a> | <a href="outputs/screenshots/Evidence_Log_110_Scrsht12-06-2026_05_14_PM.png"><img src="outputs/screenshots/Evidence_Log_110_Scrsht12-06-2026_05_14_PM.png" width="260" alt="Screenshot 110"></a> | <a href="outputs/screenshots/Evidence_Log_111_Scrsht-12-06-2026_05_15_PM.png"><img src="outputs/screenshots/Evidence_Log_111_Scrsht-12-06-2026_05_15_PM.png" width="260" alt="Screenshot 111"></a> |

| Screenshot 112 | Screenshot 113 | Screenshot 114 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_112_Scrsht-12-06-2026_05_16_PM.png"><img src="outputs/screenshots/Evidence_Log_112_Scrsht-12-06-2026_05_16_PM.png" width="260" alt="Screenshot 112"></a> | <a href="outputs/screenshots/Evidence_Log_113_Scrsht-12-06-2026_05_18_PM.png"><img src="outputs/screenshots/Evidence_Log_113_Scrsht-12-06-2026_05_18_PM.png" width="260" alt="Screenshot 113"></a> | <a href="outputs/screenshots/Evidence_Log_114_Scrsht-12-06-2026_05_19_PM.png"><img src="outputs/screenshots/Evidence_Log_114_Scrsht-12-06-2026_05_19_PM.png" width="260" alt="Screenshot 114"></a> |

| Screenshot 115 | Screenshot 116 | Screenshot 117 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_115_Scrsht-12-06-2026_05_21_PM.png"><img src="outputs/screenshots/Evidence_Log_115_Scrsht-12-06-2026_05_21_PM.png" width="260" alt="Screenshot 115"></a> | <a href="outputs/screenshots/Evidence_Log_116_Scrsht-12-06-2026_05_22_PM.png"><img src="outputs/screenshots/Evidence_Log_116_Scrsht-12-06-2026_05_22_PM.png" width="260" alt="Screenshot 116"></a> | <a href="outputs/screenshots/Evidence_Log_117_Scrsht-12-06-2026_05_24_PM.png"><img src="outputs/screenshots/Evidence_Log_117_Scrsht-12-06-2026_05_24_PM.png" width="260" alt="Screenshot 117"></a> |

| Screenshot 118 | Screenshot 119 | Screenshot 120 |
| --- | --- | --- |
| <a href="outputs/screenshots/Evidence_Log_118_Scrsht-12-06-2026_05_26_PM.png"><img src="outputs/screenshots/Evidence_Log_118_Scrsht-12-06-2026_05_26_PM.png" width="260" alt="Screenshot 118"></a> | <a href="outputs/screenshots/Evidence_Log_119_Scrsht-12-06-2026_05_27_PM.png"><img src="outputs/screenshots/Evidence_Log_119_Scrsht-12-06-2026_05_27_PM.png" width="260" alt="Screenshot 119"></a> | <a href="outputs/screenshots/User_Research_120_Scrsht-12-06-2026_06_06_PM.png"><img src="outputs/screenshots/User_Research_120_Scrsht-12-06-2026_06_06_PM.png" width="260" alt="Screenshot 120"></a> |

| Screenshot 121 | Screenshot 122 | Screenshot 123 |
| --- | --- | --- |
| <a href="outputs/screenshots/User_Research_121_Scrsht-12-06-2026_06_09_PM.png"><img src="outputs/screenshots/User_Research_121_Scrsht-12-06-2026_06_09_PM.png" width="260" alt="Screenshot 121"></a> | <a href="outputs/screenshots/User_Research_122_Scrsht-12-06-2026_06_11_PM.png"><img src="outputs/screenshots/User_Research_122_Scrsht-12-06-2026_06_11_PM.png" width="260" alt="Screenshot 122"></a> | <a href="outputs/screenshots/Problem_Definition_123_Scrsht-12-06-2026_06_13_PM.png"><img src="outputs/screenshots/Problem_Definition_123_Scrsht-12-06-2026_06_13_PM.png" width="260" alt="Screenshot 123"></a> |

| Screenshot 124 | Screenshot 125 | Screenshot 126 |
| --- | --- | --- |
| <a href="outputs/screenshots/MVP_Testing_124_Scrsht-12-06-2026_06_15_PM.png"><img src="outputs/screenshots/MVP_Testing_124_Scrsht-12-06-2026_06_15_PM.png" width="260" alt="Screenshot 124"></a> | <a href="outputs/screenshots/MVP_Testing_125_Scrsht-12-06-2026_06_18_PM.png"><img src="outputs/screenshots/MVP_Testing_125_Scrsht-12-06-2026_06_18_PM.png" width="260" alt="Screenshot 125"></a> | <a href="outputs/screenshots/MVP_Testing_126_Scrsht-12-06-2026_06_20_PM.png"><img src="outputs/screenshots/MVP_Testing_126_Scrsht-12-06-2026_06_20_PM.png" width="260" alt="Screenshot 126"></a> |

| Screenshot 127 | Screenshot 128 | Screenshot 129 |
| --- | --- | --- |
| <a href="outputs/screenshots/Success_Metrics_127_Scrsht-12-06-2026_06_22_PM.png"><img src="outputs/screenshots/Success_Metrics_127_Scrsht-12-06-2026_06_22_PM.png" width="260" alt="Screenshot 127"></a> | <a href="outputs/screenshots/Metric_Breakdown_128_Scrsht.png"><img src="outputs/screenshots/Metric_Breakdown_128_Scrsht.png" width="260" alt="Screenshot 128"></a> | <a href="outputs/screenshots/Metric_Breakdown_129_Scrsht.png"><img src="outputs/screenshots/Metric_Breakdown_129_Scrsht.png" width="260" alt="Screenshot 129"></a> |

| Screenshot 130 | Screenshot 131 | Screenshot 132 |
| --- | --- | --- |
| <a href="outputs/screenshots/Metric_Breakdown_130_Scrsht.png"><img src="outputs/screenshots/Metric_Breakdown_130_Scrsht.png" width="260" alt="Screenshot 130"></a> | <a href="outputs/screenshots/Metric_Breakdown_131_Scrsht.png"><img src="outputs/screenshots/Metric_Breakdown_131_Scrsht.png" width="260" alt="Screenshot 131"></a> | <a href="outputs/screenshots/Metric_Breakdown_132_Scrsht.png"><img src="outputs/screenshots/Metric_Breakdown_132_Scrsht.png" width="260" alt="Screenshot 132"></a> |

| Screenshot 133 | Screenshot 134 | Screenshot 135 |
| --- | --- | --- |
| <a href="outputs/screenshots/Risks_Limitations_133_Scrsht-12-10-2026_11_48_AM.png"><img src="outputs/screenshots/Risks_Limitations_133_Scrsht-12-10-2026_11_48_AM.png" width="260" alt="Screenshot 133"></a> | <a href="outputs/screenshots/Risks_Limitations_134_Scrsht-12-10-2026_11_50_AM.png"><img src="outputs/screenshots/Risks_Limitations_134_Scrsht-12-10-2026_11_50_AM.png" width="260" alt="Screenshot 134"></a> | <a href="outputs/screenshots/Risks_Limitations_135_Scrsht-12-10-2026_12_00_PM.png"><img src="outputs/screenshots/Risks_Limitations_135_Scrsht-12-10-2026_12_00_PM.png" width="260" alt="Screenshot 135"></a> |

