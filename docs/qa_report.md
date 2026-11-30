# QA Report

## Commands
```powershell
python -m scripts.qa_check
python -m scripts.audit_tool_choice
```

## Latest QA run result
**Summary: 15/15 PASS** (exit code 0)

| Check | Result | Detail |
|---|---|---|
| C1 no forbidden phrases in src/mvp.py | PASS | ok |
| C1 no forbidden phrases in src/insta_talk.py | PASS | ok |
| C1 no forbidden phrases in views/1_MVP.py | PASS | ok |
| C1 no forbidden phrases in views/11_Competitors.py | PASS | ok |
| C1 no forbidden phrases in views/12_About_Insta_Talk.py | PASS | ok |
| C1 no forbidden phrases in outputs/deck.pdf text | PASS | ok |
| C2/C3 no network imports in guarded src modules or views | PASS | ok |
| urbancompany.com not used as booking target outside docs/data provenance | PASS | ok |
| Golden set has 20 labelled rows | PASS | 20/20 labelled |
| Interviews 5-6 rows with required coverage | PASS | rows=6, returners=['no', 'yes'], categories=4, total_bookings_filled=True |
| Deck PDF exists and <=10 pages | PASS | pages=10 |
| Deck has no fellow name | PASS | FELLOW_NAME_TO_EXCLUDE is empty; set before final submission |
| Deck min font >=14 (code rule) | PASS | src/deck.py enforces 14pt body/22pt title |
| Evidence log exists and non-empty: evidence_log.md | PASS | size=7353 |
| Evidence log exists and non-empty: evidence_log.pdf | PASS | size=7750 |

## Deterministic tool-choice audit
**18 tasks: 12 router + 6 four-step implementation self-checks (not user tests).**

| Metric | Value |
|---|---|
| Tool accuracy | 94.4% |
| Route accuracy | 94.4% |
| No-action recognition on 3 no-need tasks | 66.7% |
| No-action routes across all 18 tasks | 11.1% |
| Incorrect routes | 5.6% |

Observed mismatch: the vague input “it is acting weird” routed to `UC_CATEGORY` instead of the specified `WAIT_AND_WATCH`; it remains a visible audit failure rather than being relabelled.

The implementation tasks now call the four-step Insta Talk functions directly. Functions without an explicit tool trace report the called function rather than inventing a trace. Expected routes are a written specification; no user outcome or booking lift is claimed.

## Human evidence status
- Golden set: 20/20 hand-labelled rows; agreement 65.0%, return-signal agreement 80.0%.
- Interviews: 6 real anonymized interviews (R01–R06), consent obtained, dated 24-11-2026.
- Research synthesis and deck slide 5 are derived from the real interview rows; no invented quotes.
- MVP Testing page reads `data/mvp_user_tests.csv`; `TO_FILL` rows are templates and are not counted as evidence.

## Fixes applied during QA
- Added and validated the hand-labelled golden set and real anonymized interviews.
- Derived user-research findings from the real interview rows and rebuilt deck slide 5.
- Extended the deterministic audit to cover the implemented four-step Insta Talk flow.
- Updated Success Metrics to show measured golden agreement and measured audit results instead of Pending placeholders.
- Added a 3-row MVP test collection template with no PII and explicit `TO_FILL` sentinels.
- Rebuilt `outputs/NL_UrbanCompany.pdf` (10 pages, 0.01MB).
- Refreshed README and this report to match the current 15/15 QA state.

## Remaining blockers (must be completed manually)
1. **Run 3 MVP user tests:** Fill `data/mvp_user_tests.csv`; only completed rows count toward synthesis.
2. **Set fellow name guard:** Set `FELLOW_NAME_TO_EXCLUDE` locally before final deck QA/submission; do not commit personal name.
3. **Deploy and add public links:** Replace README placeholders after Streamlit Cloud deployment.
