"""Run a real, deterministic tool-choice audit of Home Care Companion.

These are *system self-checks*, not user tests. Expected routes are a written
specification; actual routes come from running the deterministic router or the
four-step Insta Talk functions. No user observations or golden labels are
fabricated. Respect docs/constraints.md.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from src import config, insta_talk, mvp

AUDIT_TASKS = [
    {"input": "gas smell in the kitchen", "expected_tool": "route_need", "expected_route": "SEEK_IMMEDIATE_HELP"},
    {"input": "sparking from the switchboard", "expected_tool": "route_need", "expected_route": "SEEK_IMMEDIATE_HELP"},
    {"input": "dust the AC filter myself", "expected_tool": "route_need", "expected_route": "DIY"},
    {"input": "wipe the vent with a cloth", "expected_tool": "route_need", "expected_route": "DIY"},
    {"input": "society watchman can arrange the plumber", "expected_tool": "route_need", "expected_route": "LOCAL_OR_NEIGHBOUR"},
    {"input": "my neighbour recommended a local electrician", "expected_tool": "route_need", "expected_route": "LOCAL_OR_NEIGHBOUR"},
    {"input": "AC not cooling for two days", "expected_tool": "public_reference_lookup", "expected_route": "UC_CATEGORY"},
    {"input": "kitchen tap leaking continuously", "expected_tool": "public_reference_lookup", "expected_route": "UC_CATEGORY"},
    {"input": "it is acting weird", "expected_tool": "ask_clarifying_question", "expected_route": "WAIT_AND_WATCH"},
    {"input": "help", "expected_tool": "ask_clarifying_question", "expected_route": "WAIT_AND_WATCH"},
    {"input": "mattress deep cleaning once a year", "expected_tool": "public_reference_lookup", "expected_route": "UC_CATEGORY"},
    {"input": "pest control before monsoon", "expected_tool": "public_reference_lookup", "expected_route": "UC_CATEGORY"},
]


def _confidence_explanation() -> dict:
    """Check that confidence_v2 explains a stronger cue with a higher score."""
    strong = insta_talk.confidence_v2("public_guidance", "checked_2026-11", "partial")
    weak = insta_talk.confidence_v2("customer_input", "not_recorded", "none")
    parts_present = all(
        k in strong and k in weak
        for k in ("source_class", "freshness", "match_strength")
    )
    ordered = float(strong.get("score", 0)) > float(weak.get("score", 0))
    return {
        "actual_tool": "confidence_v2",
        "actual_route": "EXPLAIN" if parts_present and ordered else "",
        "confidence": strong.get("score", 0),
        "detail": f"public basis {strong.get('score')} > low basis {weak.get('score')}; source/freshness/match visible",
    }


IMPLEMENTATION_TASKS = [
    {
        "input": "Guided intake: Deep Cleaning, dust build-up, Routine",
        "expected_tool": "guided_intake_plan",
        "expected_route": "CARE_PLAN",
        "run": lambda: insta_talk.guided_intake_plan(
            {"category": "Deep Cleaning", "change": "dust build-up", "timing": "Routine"},
            session_hash="audit-impl-01",
        ),
    },
    {
        "input": "Guided intake: AC Service, burning smell, Possible urgency",
        "expected_tool": "guided_intake_plan",
        "expected_route": "SEEK_IMMEDIATE_HELP",
        "run": lambda: insta_talk.guided_intake_plan(
            {"category": "AC Service", "change": "burning smell", "timing": "Possible urgency"},
            session_hash="audit-impl-02",
        ),
    },
    {
        "input": "Private Step 2 reminder from 'AC service 2 months ago'",
        "expected_tool": "insta_talk_planning_cue",
        "expected_route": "PLAN_CUE",
        "run": lambda: insta_talk.planning_cue("AC service 2 months ago", session_hash="audit-impl-03") or {},
    },
    {
        "input": "Choose 'No service needed right now'",
        "expected_tool": "route_need",
        "expected_route": "NO_ACTION",
        "run": lambda: insta_talk.mode_response("No action", "I do not need any service", session_hash="audit-impl-04"),
    },
    {
        "input": "Explain why a checked public cue outranks an unrecorded personal note",
        "expected_tool": "confidence_v2",
        "expected_route": "EXPLAIN",
        "run": _confidence_explanation,
    },
    {
        "input": "Aftercare reflection feeds the continuity review cue",
        "expected_tool": "continuity_loop",
        "expected_route": "CONTINUITY",
        "run": lambda: insta_talk.continuity_loop(
            {"open_topics": ["filter"], "followup_question": "What home need might come up next?"},
            {"category": "AC Service", "confidence": 0.82, "review": [{"need": "AC filter", "days": 90}]},
            text="AC service completed",
            session_hash="audit-impl-06",
        ),
    },
]


def _route_of(result: dict) -> str:
    own = str(result.get("actual_route", "") or "")
    if own:
        return own
    route = str(result.get("route", "") or "")
    if route:
        return route
    plan_item = result.get("plan_item") or {}
    return str(plan_item.get("route_hint", "") or "")


def run() -> dict:
    config.ensure_dirs()
    original_trace = config.TOOL_TRACE
    config.TOOL_TRACE = config.OUTPUTS_DIR / "audit_trace.jsonl"
    rows = []
    try:
        for idx, task in enumerate(AUDIT_TASKS, start=1):
            result = mvp.route_need(task["input"], session_hash=f"audit-{idx:02d}")
            trace = result.get("tool_trace", {})
            rows.append({
                "task": idx,
                "scope": "router",
                "input": task["input"],
                "expected_tool": task["expected_tool"],
                "actual_tool": trace.get("chosen_tool", ""),
                "expected_route": task["expected_route"],
                "actual_route": _route_of(result),
                "confidence": result.get("confidence", 0),
                "tool_match": trace.get("chosen_tool") == task["expected_tool"],
                "route_match": _route_of(result) == task["expected_route"],
                "tool_evidence": "explicit tool_trace",
                "detail": "",
            })

        for offset, task in enumerate(IMPLEMENTATION_TASKS, start=1):
            idx = len(AUDIT_TASKS) + offset
            try:
                result = task["run"]()
                result = result if isinstance(result, dict) else {}
                trace = result.get("tool_trace", {})
                actual_tool = str(trace.get("chosen_tool", "") or "")
                if task["expected_tool"] in {"confidence_v2", "guided_intake_plan", "continuity_loop"}:
                    actual_tool = actual_tool or task["expected_tool"]
                detail = str(result.get("detail", "") or "")
                if not detail:
                    reason = str(result.get("reason", "") or "")
                    detail = reason[:180]
                rows.append({
                    "task": idx,
                    "scope": "implementation",
                    "input": task["input"],
                    "expected_tool": task["expected_tool"],
                    "actual_tool": actual_tool,
                    "expected_route": task["expected_route"],
                    "actual_route": _route_of(result),
                    "confidence": result.get("confidence", 0),
                    "tool_match": actual_tool == task["expected_tool"],
                    "route_match": _route_of(result) == task["expected_route"],
                    "tool_evidence": "explicit tool_trace" if trace else "called function (no tool_trace)",
                    "detail": detail,
                })
            except Exception as e:  # keep the audit honest: failures are visible, not hidden
                rows.append({
                    "task": idx,
                    "scope": "implementation",
                    "input": task["input"],
                    "expected_tool": task["expected_tool"],
                    "actual_tool": "",
                    "expected_route": task["expected_route"],
                    "actual_route": "",
                    "confidence": 0,
                    "tool_match": False,
                    "route_match": False,
                    "tool_evidence": "error",
                    "detail": f"{type(e).__name__}: {e}",
                })
    finally:
        config.TOOL_TRACE = original_trace

    tools = sorted({r["expected_tool"] for r in rows} | {r["actual_tool"] for r in rows} - {""})
    per_tool = {}
    for tool in tools:
        tp = sum(1 for r in rows if r["expected_tool"] == tool and r["actual_tool"] == tool)
        fp = sum(1 for r in rows if r["expected_tool"] != tool and r["actual_tool"] == tool)
        fn = sum(1 for r in rows if r["expected_tool"] == tool and r["actual_tool"] != tool)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        per_tool[tool] = {
            "tp": tp, "fp": fp, "fn": fn,
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(2 * precision * recall / (precision + recall), 3) if precision + recall else 0.0,
        }

    n = max(1, len(rows))
    route_match = sum(1 for r in rows if r["route_match"])
    no_action_routes = sum(1 for r in rows if r["actual_route"] in {"WAIT_AND_WATCH", "NO_ACTION"})
    no_action_tasks = [r for r in rows if r["expected_route"] in {"WAIT_AND_WATCH", "NO_ACTION"}]
    no_action_recognition = sum(1 for r in no_action_tasks if r["route_match"])
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "audit_type": "deterministic system self-check (router + four-step implementation; not user testing)",
        "n_tasks": len(rows),
        "n_router_tasks": len(AUDIT_TASKS),
        "n_implementation_tasks": len(IMPLEMENTATION_TASKS),
        "n_no_action_tasks": len(no_action_tasks),
        "tool_accuracy_pct": round(100 * sum(1 for r in rows if r["tool_match"]) / n, 1),
        "route_accuracy_pct": round(100 * route_match / n, 1),
        "no_action_route_pct": round(100 * no_action_routes / n, 1),
        "no_action_recognition_pct": round(100 * no_action_recognition / max(1, len(no_action_tasks)), 1),
        "incorrect_route_pct": round(100 * (n - route_match) / n, 1),
        "per_tool": per_tool,
        "rows": rows,
        "limitation": (
            "Expected routes are a written specification from the team. Router rows use explicit tool traces; "
            "implementation rows call deterministic functions directly, and functions without a tool_trace report "
            "the called function rather than a logged trace. This is not user testing or measured booking impact."
        ),
    }
    out = config.OUTPUTS_DIR / "audit_results.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = run()
    print(f"tasks={rep['n_tasks']} tool_accuracy={rep['tool_accuracy_pct']}% route_accuracy={rep['route_accuracy_pct']}%")
    print(
        f"no_action_recognition={rep['no_action_recognition_pct']}% on {rep['n_no_action_tasks']} tasks "
        f"| no_action_routes={rep['no_action_route_pct']}% | incorrect_route={rep['incorrect_route_pct']}%"
    )
    print(f"saved {config.OUTPUTS_DIR / 'audit_results.json'}")
