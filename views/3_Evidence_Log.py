"""AI Evidence Log page. Respect docs/constraints.md (C10)."""

from __future__ import annotations

import base64
import html
import io
import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from src import config, engine, eval as eval_mod, ingest
from src.export import md_to_pdf_bytes


LOGO_PATH = config.ROOT / "assets" / "HCA-LOGO-8.png"


def _header_html() -> str:
    """Inline the HCA-LOGO-8 mark beside the page title."""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        '<div style="display:flex; align-items:center; gap:10px; margin-bottom:6px;">'
        f'<img src="data:image/png;base64,{encoded}" alt="Home Care Assistant logo" '
        'style="width:44px; height:44px; object-fit:contain; flex-shrink:0;" />'
        '<h1 style="margin:0; line-height:1.2; font-size:2.25rem; color:#500C6B;">'
        "AI Evidence Log</h1>"
        "</div>"
    )


def _html_table(
    df: pd.DataFrame,
    height: int | None = None,
    border_color: str = "#E6D9EA",
    bold_first: bool = False,
    body_color: str | None = None,
) -> None:
    """Render a DataFrame as an HTML table with a guaranteed #EBDFF0 header row."""
    if df is None or (hasattr(df, "empty") and df.empty):
        st.info("No rows to display.")
        return
    cols = [str(c) for c in df.columns]
    wrap_style = (
        f"max-height: {height}px; overflow: auto; border: 1px solid #E6D9EA; border-radius: 8px;"
        if height
        else "border: 1px solid #E6D9EA; border-radius: 8px;"
    )
    html_out = f'<div style="{wrap_style}"><table style="width:100%; border-collapse:collapse; font-size:0.85rem; border:1px solid {border_color};">'
    html_out += "<thead><tr>"
    for c in cols:
        esc = c.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        html_out += (
            f'<th style="background-color:#EBDFF0; color:#500C6B; padding:8px 10px; '
            f'text-align:left; border-bottom:1px solid {border_color}; position:sticky; top:0; '
            f'white-space:nowrap; font-weight:600;">{esc}</th>'
        )
    html_out += "</tr></thead><tbody>"
    for _, row in df.iterrows():
        html_out += "<tr>"
        for idx, c in enumerate(cols):
            val = row[c]
            if isinstance(val, float) and pd.isna(val):
                val = ""
            elif val is None:
                val = ""
            else:
                val = str(val)
            val = val.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            bold = "font-weight:700;" if (bold_first and idx == 0) else ""
            color = f"color:{body_color};" if body_color else ""
            html_out += f'<td style="padding:6px 10px; border-bottom:1px solid #F1E4F5; {bold}{color}">{val}</td>'
        html_out += "</tr>"
    html_out += "</tbody></table></div>"
    st.markdown(html_out, unsafe_allow_html=True)


def _build_xlsx(df: pd.DataFrame, sheet_title: str = "Data") -> bytes:
    """Build a styled XLSX (openpyxl)."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title

    thin = Side(style="thin", color="500C6B")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    fill = PatternFill(start_color="EBDFF0", end_color="EBDFF0", fill_type="solid")
    header_font = Font(bold=True, color="500C6B")
    data_font = Font(color="500C6B")

    for j, col in enumerate(df.columns, start=1):
        cell = ws.cell(row=1, column=j, value=str(col))
        cell.fill = fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    sno_cols = {j for j, col in enumerate(df.columns, start=1) if str(col) == "S.No."}
    for i, row in enumerate(df.itertuples(index=False), start=2):
        for j, val in enumerate(row, start=1):
            cell = ws.cell(row=i, column=j, value=val)
            cell.fill = fill
            cell.font = Font(bold=True, color="500C6B") if j in sno_cols else data_font
            cell.border = border
            cell.alignment = Alignment(vertical="center", wrap_text=True)

    for j, col in enumerate(df.columns, start=1):
        ws.column_dimensions[get_column_letter(j)].width = max(12, min(42, len(str(col)) + 6))

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def render() -> None:
    st.markdown(_header_html(), unsafe_allow_html=True)
    st.caption("Public evidence log: sources, golden-set evaluation, corrections, and bias handling.")
    st.success("Anyone with the link can view - no login.")

    config.ensure_dirs()
    sample_path = config.DATA_DIR / "public_corpus_sample.csv"
    if not sample_path.exists():
        ingest.build_sample_corpus(sample_path, write=True)

    if config.DISCOVERY_JSON.exists():
        results = json.loads(config.DISCOVERY_JSON.read_text(encoding="utf-8"))
    else:
        results = engine.run(sample_path, llm=None, out_path=config.OUTPUTS_DIR / "discovery_results_sample.json")

    coded = pd.DataFrame(results.get("items", []))
    golden = eval_mod.load_golden()

    st.markdown('<h3 style="color:#500C6B;">Golden set</h3>', unsafe_allow_html=True)

    st.caption("20 rows. Choose a fixed theme and return signal for every row, then save. Nothing is auto-labelled.")
    editor = st.data_editor(
        golden,
        key="golden_editor",
        width="stretch",
        hide_index=True,
        column_config={
            "item_id": st.column_config.TextColumn("item_id", disabled=True),
            "text": st.column_config.TextColumn("text", disabled=True, width="large"),
            "human_primary_theme": st.column_config.SelectboxColumn(
                "human_primary_theme", options=["TODO"] + [str(c) for c in config.THEME_CODES]
            ),
            "human_return_signal": st.column_config.SelectboxColumn(
                "human_return_signal", options=["TODO"] + [str(s) for s in config.RETURN_SIGNALS]
            ),
            "human_note": st.column_config.TextColumn("human_note"),
        },
    )

    golden_view_df = editor.copy()
    if not golden_view_df.empty:
        golden_view_df.insert(0, "S.No.", range(1, len(golden_view_df) + 1))
    _html_table(golden_view_df, bold_first=True, body_color="#500C6B")

    xlsx_bytes = _build_xlsx(golden_view_df, sheet_title="Golden set")
    csv_bytes = golden_view_df.to_csv(index=False).encode("utf-8-sig")
    d1, d2, _ = st.columns([1, 1, 6], gap="small")
    with d1:
        if st.download_button(
            "Download Golden set (XLSX)",
            data=xlsx_bytes,
            file_name="golden_set.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="golden_dl_xlsx",
        ):
            st.session_state["golden_xlsx_downloaded"] = True
            st.session_state["golden_csv_downloaded"] = False
    with d2:
        if st.download_button(
            "Download Golden set (CSV)",
            data=csv_bytes,
            file_name="golden_set.csv",
            mime="text/csv",
            type="primary",
            key="golden_dl_csv",
        ):
            st.session_state["golden_csv_downloaded"] = True
            st.session_state["golden_xlsx_downloaded"] = False

    m1, _ = st.columns([2, 6], gap="small")
    with m1:
        if st.session_state.get("golden_xlsx_downloaded"):
            st.success("Golden set (XLSX) is downloaded.")
        elif st.session_state.get("golden_csv_downloaded"):
            st.success("Golden set (CSV) is downloaded.")
    if st.button("Save golden labels"):
        bad = editor[
            (~editor["human_primary_theme"].isin(set(config.THEME_CODES)))
            | (~editor["human_return_signal"].isin(set(config.RETURN_SIGNALS)))
        ]
        if len(editor) != config.GOLDEN_N or not bad.empty:
            st.error(f"Need all {config.GOLDEN_N} rows labelled with valid codes; {len(bad)} rows are still invalid.")
        else:
            editor.to_csv(config.GOLDEN, index=False)
            st.session_state.pop("eval_result", None)
            st.success("Golden labels saved. Agreement metrics are now computed from real human labels.")
            st.rerun()

    if st.button("Recompute agreement"):
        if not config.DISCOVERY_JSON.exists():
            engine.run(sample_path, llm=None, out_path=config.OUTPUTS_DIR / "discovery_results_sample.json")
        coded = pd.DataFrame(results.get("items", []))
        golden = eval_mod.load_golden()
        st.session_state["eval_result"] = eval_mod.evaluate(coded, golden)

    eval_result = st.session_state.get("eval_result") or eval_mod.evaluate(coded, golden)
    corr = eval_mod.corrections()

    c1, c2, c3 = st.columns(3)
    c1.metric("Labelled rows", f"{eval_result.get('n_labelled', 0)}/{eval_result.get('n_required', config.GOLDEN_N)}")
    c2.metric("Agreement", f"{eval_result.get('agreement_pct', 'N/A')}%")
    c3.metric("Return-signal agreement", f"{eval_result.get('return_signal_agreement_pct', 'N/A')}%")
    st.info(eval_result.get("message", "Evaluation computed from available golden labels."))

    st.subheader("Sources & volume")
    corpus = results.get("corpus", {})
    by_src = {}
    for it in results.get("items", []):
        by_src[str(it.get("source", "unknown"))] = by_src.get(str(it.get("source", "unknown")), 0) + 1
    src_df = pd.DataFrame([{"source": k, "count": v} for k, v in sorted(by_src.items())])
    st.dataframe(src_df, width="stretch", hide_index=True)
    st.write({
        "rows_loaded": corpus.get("rows_loaded"),
        "rows_kept": corpus.get("rows_kept"),
        "redactions": corpus.get("redactions"),
        "illustrative": corpus.get("illustrative"),
    })

    st.subheader("MVP implementation evidence (local, session-only)")
    st.markdown(
        """
        - **Tool trace:** route and decision events from all four Insta Talk steps in `outputs/tool_trace.jsonl`.
        - **Local snapshots:** home, intake check, continuity check, service and feedback S. No. tables with
          side-by-side XLSX and CSV downloads.
        - **Private exports:** session PDF, own-care plan PDF, next-cycle care plan PDF, Markdown, .ics, JSON
          and checklist files generated in the browser session.
        - **Feedback:** two-question MVP feedback and the four-question Quick feedback snapshot in
          `outputs/mvp_feedback.jsonl`.
        - **Self-check:** tool-choice audit results in `outputs/audit_results.json`.
        """
    )
    st.caption(
        "These artifacts show what the implemented experience can produce. Nothing is uploaded or linked to an "
        "account, and they do not demonstrate a booking-rate lift."
    )

    st.subheader("Per-theme precision/recall")
    per_theme = eval_result.get("per_theme", {})
    if per_theme:
        pt_df = pd.DataFrame([
            {"theme": k, "precision": v.get("precision"), "recall": v.get("recall"), "f1": v.get("f1-score"), "support": v.get("support")}
            for k, v in per_theme.items()
        ])
        st.dataframe(pt_df, width="stretch", hide_index=True)
    else:
        st.warning("Per-theme metrics will appear after golden set is fully labelled.")

    st.subheader("Confusion matrix")
    cm = eval_result.get("confusion_matrix", [])
    labels = eval_result.get("labels", [])
    if cm and labels:
        cm_rows = []
        for i, row in enumerate(cm):
            for j, val in enumerate(row):
                cm_rows.append({"human": labels[i], "engine": labels[j], "count": val})
        cm_df = pd.DataFrame(cm_rows)
        heat = alt.Chart(cm_df).mark_rect().encode(
            x=alt.X("engine:N", title="Engine"),
            y=alt.Y("human:N", title="Human"),
            color=alt.Color("count:Q", scale=alt.Scale(scheme="blues")),
            tooltip=["human", "engine", "count"],
        ).properties(height=360)
        text = heat.mark_text(baseline="middle").encode(text="count:Q", color=alt.value("#12212B"))
        st.altair_chart(heat + text, width="stretch")
    else:
        st.warning("Confusion matrix will appear after golden set is fully labelled.")

    st.subheader("Corrections")
    for c in corr:
        with st.container(border=True):
            st.markdown(f"**{c.get('item_id')}**")
            st.write("AI output:", c.get("ai_output"))
            st.write("Human correction:", c.get("human_correction"))
            st.write("Why it was wrong:", c.get("why_it_was_wrong"))
            st.write("What changed:", c.get("what_we_changed_in_the_prompt"))

    st.subheader("Bias handling")
    bias = results.get("bias_report", {})
    st.write(bias)
    st.warning(bias.get("limitation", ""))

    cov_path = config.OUTPUTS_DIR / "source_availability.json"
    if cov_path.exists():
        st.subheader("Public source availability")
        cov = json.loads(cov_path.read_text(encoding="utf-8"))
        cov_df = pd.DataFrame(cov.get("rows", []))
        if not cov_df.empty:
            st.dataframe(
                cov_df[["source", "source_class", "http_status", "reachable", "error"]],
                width="stretch", hide_index=True,
            )
        st.caption("Availability probe only. Unreachable sources contributed no data; nothing was invented.")

    audit_path = config.OUTPUTS_DIR / "audit_results.json"
    if audit_path.exists():
        st.subheader("AI tool-choice audit (system self-check)")
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Tool accuracy", f"{audit.get('tool_accuracy_pct')}%")
        a2.metric("Route accuracy", f"{audit.get('route_accuracy_pct')}%")
        a3.metric("No-action routes", f"{audit.get('no_action_route_pct')}%")
        a4.metric("Incorrect routes", f"{audit.get('incorrect_route_pct')}%")
        st.dataframe(pd.DataFrame(audit.get("rows", [])), width="stretch", hide_index=True)
        st.caption(audit.get("limitation", ""))

    st.subheader("Limitations")
    st.markdown(
        """
        - Public data over-represents vocal and negative experiences; quiet non-returners are under-observed.
        - Illustrative sample data, if used, is for workflow demonstration only and must be replaced before submission.
        - LLM coding is probabilistic; golden-set review and human corrections are required.
        - No PII, screenshots, invoices, addresses, phone numbers, or personal documents are included.
        - MVP snapshots and exports stay in the current session; they are implementation evidence, not booked outcomes.
        """
    )

    md = eval_mod.render_evidence_md(results, eval_result, corr)
    st.download_button(
        "Download evidence_log.md",
        data=md.encode("utf-8"),
        file_name="evidence_log.md",
        mime="text/markdown",
    )
    try:
        pdf_bytes = md_to_pdf_bytes(md)
        st.download_button(
            "Download evidence_log.pdf",
            data=pdf_bytes,
            file_name="evidence_log.pdf",
            mime="application/pdf",
        )
    except Exception as e:
        st.info(f"PDF export unavailable in this environment: {e}. MD download is available.")


render()