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
    safe_title = "".join("-" if c in '[]:*?/\\' else c for c in str(sheet_title))[:31]
    ws.title = safe_title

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
            col_name = str(df.columns[j - 1])
            horizontal = "center" if (j in sno_cols or col_name == "Value") else "left"
            cell.alignment = Alignment(horizontal=horizontal, vertical="center", wrap_text=True)

    for j, col in enumerate(df.columns, start=1):
        ws.column_dimensions[get_column_letter(j)].width = max(12, min(42, len(str(col)) + 6))

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _matrix_chart_img(labels: list[str], matrix: list[list[int]], title: str = "", fmt: str = "PNG") -> bytes:
    """Render a simple confusion-matrix heatmap image using Pillow."""
    from PIL import Image, ImageDraw, ImageFont

    fmt = fmt.upper()
    if fmt not in {"PNG", "JPEG"}:
        fmt = "PNG"

    font = ImageFont.load_default()
    n = len(labels)
    cell = 70
    margin_l, margin_t, margin_r, margin_b = 140, 70, 40, 90
    width = margin_l + margin_r + max(n, 1) * cell
    height = margin_t + margin_b + max(n, 1) * cell
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    if title:
        draw.text((margin_l, 20), title, fill="#500C6B", font=font)

    max_v = max((int(v) for row in matrix for v in row), default=0) or 1
    for i in range(n):
        for j in range(n):
            val = int(matrix[i][j]) if i < len(matrix) and j < len(matrix[i]) else 0
            intensity = val / max_v
            # light-to-deep purple/blue tint
            r = int(235 - 155 * intensity)
            g = int(223 - 143 * intensity)
            b = int(240 - 129 * intensity)
            x0 = margin_l + j * cell
            y0 = margin_t + i * cell
            x1, y1 = x0 + cell, y0 + cell
            draw.rectangle([x0, y0, x1, y1], fill=(r, g, b), outline="#D9C6E0")
            txt = str(val)
            tw, th = draw.textbbox((0, 0), txt, font=font)[2:]
            draw.text((x0 + (cell - tw) / 2, y0 + (cell - th) / 2), txt, fill="#12212B", font=font)

    for idx, lab in enumerate(labels):
        short = (lab[:12] + "…") if len(lab) > 13 else lab
        # y labels (human)
        draw.text((10, margin_t + idx * cell + cell / 2 - 5), short, fill="#500C6B", font=font)
        # x labels (engine)
        draw.text((margin_l + idx * cell + 8, margin_t + n * cell + 10), short, fill="#500C6B", font=font)

    draw.text((10, margin_t - 20), "Human", fill="#500C6B", font=font)
    draw.text((margin_l, height - 25), "Engine", fill="#500C6B", font=font)

    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def _bar_chart_png(df: pd.DataFrame, label_col: str, value_col: str, title: str = "", fmt: str = "PNG") -> bytes:
    """Render a simple bar chart image using Pillow."""
    from PIL import Image, ImageDraw, ImageFont

    fmt = fmt.upper()
    if fmt not in {"PNG", "JPEG"}:
        fmt = "PNG"

    labels = [str(x) for x in df[label_col].tolist()] if not df.empty else []
    values = [float(x or 0) for x in df[value_col].tolist()] if not df.empty else []
    width, height = 900, 420
    margin_l, margin_r, margin_t, margin_b = 60, 30, 50, 80
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    if title:
        draw.text((margin_l, 15), title, fill="#500C6B", font=font)

    if not values:
        draw.text((margin_l, height // 2), "No data", fill="#500C6B", font=font)
        buf = io.BytesIO()
        img.save(buf, format=fmt)
        return buf.getvalue()

    max_v = max(values) or 1
    chart_w = width - margin_l - margin_r
    chart_h = height - margin_t - margin_b
    n = len(values)
    gap = 12
    bar_w = max(20, int((chart_w - gap * (n + 1)) / max(n, 1)))

    # axes
    x0, y0 = margin_l, margin_t
    x1, y1 = width - margin_r, height - margin_b
    draw.line([(x0, y0), (x0, y1), (x1, y1)], fill="#D9C6E0", width=2)

    for i, (lab, val) in enumerate(zip(labels, values)):
        x = x0 + gap + i * (bar_w + gap)
        bar_h = int((val / max_v) * (chart_h - 20))
        y_top = y1 - bar_h
        draw.rectangle([x, y_top, x + bar_w, y1], fill="#500C6B")
        draw.text((x, y_top - 12), str(int(val) if val.is_integer() else val), fill="#500C6B", font=font)
        lab_short = (lab[:10] + "…") if len(lab) > 11 else lab
        draw.text((x, y1 + 8), lab_short, fill="#500C6B", font=font)

    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def render() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stElementToolbar"],
        .stElementToolbarButtonContainer {
            display: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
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

    golden_view_df = golden.copy()
    if not golden_view_df.empty:
        golden_view_df.insert(0, "S.No.", range(1, len(golden_view_df) + 1))
    _html_table(golden_view_df, bold_first=True, body_color="#500C6B")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    xlsx_bytes = _build_xlsx(golden_view_df, sheet_title="Golden set")
    csv_bytes = golden_view_df.to_csv(index=False).encode("utf-8-sig")
    with st.container(horizontal=True, gap="small"):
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

    eval_result = st.session_state.get("eval_result") or eval_mod.evaluate(coded, golden)
    corr = eval_mod.corrections()

    c1, c2, c3 = st.columns(3)
    for col, label, value in [
        (c1, "Labelled rows", f"{eval_result.get('n_labelled', 0)}/{eval_result.get('n_required', config.GOLDEN_N)}"),
        (c2, "Agreement", f"{eval_result.get('agreement_pct', 'N/A')}%"),
        (c3, "Return-signal agreement", f"{eval_result.get('return_signal_agreement_pct', 'N/A')}%"),
    ]:
        with col:
            st.markdown(
                f"""<div style="color:#500C6B;">
                    <div style="font-size:0.875rem; line-height:1.4;">{label}</div>
                    <div style="font-size:2rem; font-weight:400; line-height:1.2;">{html.escape(str(value))}</div>
                </div>""",
                unsafe_allow_html=True,
            )
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.info(eval_result.get("message", "Evaluation computed from available golden labels."))

    st.markdown('<h3 style="color:#500C6B;">Sources &amp; volume</h3>', unsafe_allow_html=True)
    corpus = results.get("corpus", {})
    by_src = {}
    for it in results.get("items", []):
        by_src[str(it.get("source", "unknown"))] = by_src.get(str(it.get("source", "unknown")), 0) + 1
    src_df = pd.DataFrame([{"source": k, "count": v} for k, v in sorted(by_src.items())])
    src_view_df = src_df.copy()
    if not src_view_df.empty:
        src_view_df.insert(0, "S.No.", range(1, len(src_view_df) + 1))
    _html_table(src_view_df, bold_first=True, body_color="#500C6B")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    src_xlsx_bytes = _build_xlsx(src_view_df, sheet_title="Source & volume")
    src_csv_bytes = src_view_df.to_csv(index=False).encode("utf-8-sig")
    with st.container(horizontal=True, gap="small"):
        if st.download_button(
            "Download Source & volume (XLSX)",
            data=src_xlsx_bytes,
            file_name="source_volume.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="src_vol_dl_xlsx",
        ):
            st.session_state["src_vol_xlsx_downloaded"] = True
            st.session_state["src_vol_csv_downloaded"] = False
        if st.download_button(
            "Download Source & volume (CSV)",
            data=src_csv_bytes,
            file_name="source_volume.csv",
            mime="text/csv",
            type="primary",
            key="src_vol_dl_csv",
        ):
            st.session_state["src_vol_csv_downloaded"] = True
            st.session_state["src_vol_xlsx_downloaded"] = False

    msrc, _ = st.columns([2, 6], gap="small")
    with msrc:
        if st.session_state.get("src_vol_xlsx_downloaded"):
            st.success("Source & volume (XLSX) is downloaded.")
        elif st.session_state.get("src_vol_csv_downloaded"):
            st.success("Source & volume (CSV) is downloaded.")

    st.markdown('<h3 style="color:#500C6B;">Corpus processing summary</h3>', unsafe_allow_html=True)
    summary_df = pd.DataFrame([
        {"Metric": "Rows loaded", "Value": int(corpus.get("rows_loaded") or 0)},
        {"Metric": "Rows kept", "Value": int(corpus.get("rows_kept") or 0)},
        {"Metric": "Redactions", "Value": int(corpus.get("redactions") or 0)},
    ])
    chart = (
        alt.Chart(summary_df)
        .mark_bar(color="#500C6B")
        .encode(
            x=alt.X("Metric:N", sort=None, title=None, axis=alt.Axis(labelColor="#500C6B", titleColor="#500C6B")),
            y=alt.Y("Value:Q", title="Count", axis=alt.Axis(labelColor="#500C6B", titleColor="#500C6B")),
            tooltip=["Metric", "Value"],
        )
        .properties(height=260)
    )
    st.altair_chart(chart, use_container_width=True)

    corpus_png_bytes = _bar_chart_png(summary_df, "Metric", "Value", title="Corpus processing summary", fmt="PNG")
    corpus_jpg_bytes = _bar_chart_png(summary_df, "Metric", "Value", title="Corpus processing summary", fmt="JPEG")
    with st.container(horizontal=True, gap="small"):
        if st.download_button(
            "Download Corpus processing summary chart (PNG)",
            data=corpus_png_bytes,
            file_name="corpus_processing_summary_chart.png",
            mime="image/png",
            type="primary",
            key="corpus_chart_dl_png",
        ):
            st.session_state["corpus_chart_png_downloaded"] = True
            st.session_state["corpus_chart_jpg_downloaded"] = False
        if st.download_button(
            "Download Corpus processing summary chart (JPG)",
            data=corpus_jpg_bytes,
            file_name="corpus_processing_summary_chart.jpg",
            mime="image/jpeg",
            type="primary",
            key="corpus_chart_dl_jpg",
        ):
            st.session_state["corpus_chart_jpg_downloaded"] = True
            st.session_state["corpus_chart_png_downloaded"] = False

    if st.session_state.get("corpus_chart_png_downloaded"):
        st.success("Corpus processing summary chart (PNG) is downloaded.")
    elif st.session_state.get("corpus_chart_jpg_downloaded"):
        st.success("Corpus processing summary chart (JPG) is downloaded.")

    summary_view_df = summary_df.copy()
    summary_view_df = pd.concat(
        [summary_view_df, pd.DataFrame([{"Metric": "Illustrative", "Value": str(corpus.get("illustrative"))}])],
        ignore_index=True,
    )
    if not summary_view_df.empty:
        summary_view_df.insert(0, "S.No.", range(1, len(summary_view_df) + 1))
    _html_table(summary_view_df, bold_first=True, body_color="#500C6B")
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    summary_xlsx_bytes = _build_xlsx(summary_view_df, sheet_title="Corpus processing")
    summary_csv_bytes = summary_view_df.to_csv(index=False).encode("utf-8-sig")
    with st.container(horizontal=True, gap="small"):
        if st.download_button(
            "Download Corpus processing summary (XLSX)",
            data=summary_xlsx_bytes,
            file_name="corpus_processing_summary.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            key="corpus_summary_dl_xlsx",
        ):
            st.session_state["corpus_summary_xlsx_downloaded"] = True
            st.session_state["corpus_summary_csv_downloaded"] = False
        if st.download_button(
            "Download Corpus processing summary (CSV)",
            data=summary_csv_bytes,
            file_name="corpus_processing_summary.csv",
            mime="text/csv",
            type="primary",
            key="corpus_summary_dl_csv",
        ):
            st.session_state["corpus_summary_csv_downloaded"] = True
            st.session_state["corpus_summary_xlsx_downloaded"] = False

    msum, _ = st.columns([3, 5], gap="small")
    with msum:
        if st.session_state.get("corpus_summary_xlsx_downloaded"):
            st.success("Corpus processing summary (XLSX) is downloaded.")
        elif st.session_state.get("corpus_summary_csv_downloaded"):
            st.success("Corpus processing summary (CSV) is downloaded.")

    st.markdown('<h3 style="color:#500C6B;">MVP implementation evidence (local, session-only)</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="color:#500C6B; line-height:1.7;">
          <ul style="margin:0 0 0 1.2rem; padding:0;">
            <li><strong>Tool trace:</strong> route and decision events from all four Insta Talk steps in <code style="color:#500C6B; background:#EBDFF0; padding:1px 4px; border-radius:4px;">outputs/tool_trace.jsonl</code>.</li>
            <li><strong>Local snapshots:</strong> home, intake check, continuity check, service and feedback S. No. tables with side-by-side XLSX and CSV downloads.</li>
            <li><strong>Private exports:</strong> session PDF, own-care plan PDF, next-cycle care plan PDF, Markdown, .ics, JSON and checklist files generated in the browser session.</li>
            <li><strong>Feedback:</strong> two-question MVP feedback and the four-question Quick feedback snapshot in <code style="color:#500C6B; background:#EBDFF0; padding:1px 4px; border-radius:4px;">outputs/mvp_feedback.jsonl</code>.</li>
            <li><strong>Self-check:</strong> tool-choice audit results in <code style="color:#500C6B; background:#EBDFF0; padding:1px 4px; border-radius:4px;">outputs/audit_results.json</code>.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "These artifacts show what the implemented experience can produce. Nothing is uploaded or linked to an "
        "account, and they do not demonstrate a booking-rate lift."
    )

    st.markdown('<h3 style="color:#500C6B;">Per-theme precision/recall</h3>', unsafe_allow_html=True)
    per_theme = eval_result.get("per_theme", {})
    if per_theme:
        pt_df = pd.DataFrame([
            {"theme": k, "precision": v.get("precision"), "recall": v.get("recall"), "f1": v.get("f1-score"), "support": v.get("support")}
            for k, v in per_theme.items()
        ])
        pt_view_df = pt_df.copy()
        if not pt_view_df.empty:
            pt_view_df.insert(0, "S.No.", range(1, len(pt_view_df) + 1))
        _html_table(pt_view_df, bold_first=True, body_color="#500C6B")
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        pt_xlsx_bytes = _build_xlsx(pt_view_df, sheet_title="Per-theme precision-recall")
        pt_csv_bytes = pt_view_df.to_csv(index=False).encode("utf-8-sig")
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download Per-theme precision/recall (XLSX)",
                data=pt_xlsx_bytes,
                file_name="per_theme_precision_recall.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="pt_dl_xlsx",
            ):
                st.session_state["pt_xlsx_downloaded"] = True
                st.session_state["pt_csv_downloaded"] = False
            if st.download_button(
                "Download Per-theme precision/recall (CSV)",
                data=pt_csv_bytes,
                file_name="per_theme_precision_recall.csv",
                mime="text/csv",
                type="primary",
                key="pt_dl_csv",
            ):
                st.session_state["pt_csv_downloaded"] = True
                st.session_state["pt_xlsx_downloaded"] = False

        mpt, _ = st.columns([3, 5], gap="small")
        with mpt:
            if st.session_state.get("pt_xlsx_downloaded"):
                st.success("Per-theme precision/recall (XLSX) is downloaded.")
            elif st.session_state.get("pt_csv_downloaded"):
                st.success("Per-theme precision/recall (CSV) is downloaded.")
    else:
        st.warning("Per-theme metrics will appear after golden set is fully labelled.")

    st.markdown('<h3 style="color:#500C6B;">Confusion matrix</h3>', unsafe_allow_html=True)
    cm = eval_result.get("confusion_matrix", [])
    labels = eval_result.get("labels", [])
    if cm and labels:
        cm_rows = []
        for i, row in enumerate(cm):
            for j, val in enumerate(row):
                cm_rows.append({"Human": labels[i], "Engine": labels[j], "Count": val})
        cm_df = pd.DataFrame(cm_rows)
        heat = alt.Chart(cm_df).mark_rect().encode(
            x=alt.X("Engine:N", title="Engine"),
            y=alt.Y("Human:N", title="Human"),
            color=alt.Color("Count:Q", scale=alt.Scale(scheme="blues")),
            tooltip=["Human", "Engine", "Count"],
        ).properties(height=360)
        text = heat.mark_text(baseline="middle").encode(text="Count:Q", color=alt.value("#12212B"))
        st.altair_chart(heat + text, width="stretch")

        cm_png_bytes = _matrix_chart_img(labels, cm, title="Confusion matrix", fmt="PNG")
        cm_jpg_bytes = _matrix_chart_img(labels, cm, title="Confusion matrix", fmt="JPEG")
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download Confusion matrix chart (PNG)",
                data=cm_png_bytes,
                file_name="confusion_matrix_chart.png",
                mime="image/png",
                type="primary",
                key="cm_chart_dl_png",
            ):
                st.session_state["cm_chart_png_downloaded"] = True
                st.session_state["cm_chart_jpg_downloaded"] = False
            if st.download_button(
                "Download Confusion matrix chart (JPG)",
                data=cm_jpg_bytes,
                file_name="confusion_matrix_chart.jpg",
                mime="image/jpeg",
                type="primary",
                key="cm_chart_dl_jpg",
            ):
                st.session_state["cm_chart_jpg_downloaded"] = True
                st.session_state["cm_chart_png_downloaded"] = False

        if st.session_state.get("cm_chart_png_downloaded"):
            st.success("Confusion matrix chart (PNG) is downloaded.")
        elif st.session_state.get("cm_chart_jpg_downloaded"):
            st.success("Confusion matrix chart (JPG) is downloaded.")

        cm_view_df = cm_df.copy()
        if not cm_view_df.empty:
            cm_view_df.insert(0, "S.No.", range(1, len(cm_view_df) + 1))
        _html_table(cm_view_df, bold_first=True, body_color="#500C6B")
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        cm_xlsx_bytes = _build_xlsx(cm_view_df, sheet_title="Confusion matrix")
        cm_csv_bytes = cm_view_df.to_csv(index=False).encode("utf-8-sig")
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download Confusion matrix (XLSX)",
                data=cm_xlsx_bytes,
                file_name="confusion_matrix.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="cm_dl_xlsx",
            ):
                st.session_state["cm_xlsx_downloaded"] = True
                st.session_state["cm_csv_downloaded"] = False
            if st.download_button(
                "Download Confusion matrix (CSV)",
                data=cm_csv_bytes,
                file_name="confusion_matrix.csv",
                mime="text/csv",
                type="primary",
                key="cm_dl_csv",
            ):
                st.session_state["cm_csv_downloaded"] = True
                st.session_state["cm_xlsx_downloaded"] = False

        mcm, _ = st.columns([3, 5], gap="small")
        with mcm:
            if st.session_state.get("cm_xlsx_downloaded"):
                st.success("Confusion matrix (XLSX) is downloaded.")
            elif st.session_state.get("cm_csv_downloaded"):
                st.success("Confusion matrix (CSV) is downloaded.")
    else:
        st.warning("Confusion matrix will appear after golden set is fully labelled.")

    st.markdown('<h3 style="color:#500C6B;">Corrections</h3>', unsafe_allow_html=True)
    if not corr:
        st.info("No corrections logged.")
    for i, c in enumerate(corr, start=1):
        st.markdown(
            f"""
            <div style="border:1px solid #E6D9EA; border-left:5px solid #500C6B; border-radius:12px; padding:16px 18px; background:#FFFFFF; margin-bottom:12px;">
              <div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
                <span style="display:inline-block; background:#EBDFF0; color:#500C6B; font-size:0.72rem; font-weight:700; padding:3px 10px; border-radius:999px;">{i:02d}</span>
                <span style="color:#500C6B; font-size:1rem; font-weight:700;">{html.escape(str(c.get('item_id', '')))}</span>
              </div>
              <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">AI output</div>
                  <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(str(c.get('ai_output', '')))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Human correction</div>
                  <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(str(c.get('human_correction', '')))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">Why it was wrong</div>
                  <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(str(c.get('why_it_was_wrong', '')))}</div>
                </div>
                <div style="background:#FAF6FC; border:1px solid #EFE3F3; border-radius:8px; padding:10px 12px;">
                  <div style="font-size:0.68rem; text-transform:uppercase; letter-spacing:0.05em; font-weight:700; color:#500C6B; margin-bottom:4px;">What changed</div>
                  <div style="font-size:0.85rem; line-height:1.55; color:#3B4C57;">{html.escape(str(c.get('what_we_changed_in_the_prompt', '')))}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<h3 style="color:#500C6B;">Bias handling</h3>', unsafe_allow_html=True)
    bias = results.get("bias_report", {})

    b1, b2, b3, b4 = st.columns(4)
    for col, label, value in [
        (b1, "Total items", bias.get("total_items", 0)),
        (b2, "Complaint-heavy count", bias.get("complaint_heavy_count", 0)),
        (b3, "Complaint-heavy %", f"{bias.get('complaint_heavy_pct', 0)}%"),
        (b4, "Silent non-returner proxy", bias.get("silent_nonreturner_proxy_count", 0)),
    ]:
        with col:
            st.markdown(
                f"""<div style="color:#500C6B;">
                    <div style="font-size:0.8rem; line-height:1.4;">{html.escape(str(label))}</div>
                    <div style="font-size:1.6rem; font-weight:400; line-height:1.2;">{html.escape(str(value))}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:48px'></div>", unsafe_allow_html=True)

    source_mix = bias.get("source_mix", {}) or {}
    if source_mix:
        mix_df = pd.DataFrame([{"Source": k, "Count": v} for k, v in source_mix.items()])
        mix_chart = (
            alt.Chart(mix_df)
            .mark_bar(color="#500C6B")
            .encode(
                x=alt.X("Source:N", sort="-y", title=None, axis=alt.Axis(labelColor="#500C6B", titleColor="#500C6B")),
                y=alt.Y("Count:Q", title="Items", axis=alt.Axis(labelColor="#500C6B", titleColor="#500C6B")),
                tooltip=["Source", "Count"],
            )
            .properties(height=280)
        )
        st.altair_chart(mix_chart, use_container_width=True)

        bias_png_bytes = _bar_chart_png(mix_df, "Source", "Count", title="Bias handling - source mix", fmt="PNG")
        bias_jpg_bytes = _bar_chart_png(mix_df, "Source", "Count", title="Bias handling - source mix", fmt="JPEG")
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download Bias handling chart (PNG)",
                data=bias_png_bytes,
                file_name="bias_handling_chart.png",
                mime="image/png",
                type="primary",
                key="bias_dl_png",
            ):
                st.session_state["bias_png_downloaded"] = True
                st.session_state["bias_jpg_downloaded"] = False
            if st.download_button(
                "Download Bias handling chart (JPG)",
                data=bias_jpg_bytes,
                file_name="bias_handling_chart.jpg",
                mime="image/jpeg",
                type="primary",
                key="bias_dl_jpg",
            ):
                st.session_state["bias_jpg_downloaded"] = True
                st.session_state["bias_png_downloaded"] = False

        if st.session_state.get("bias_png_downloaded"):
            st.success("Bias handling chart (PNG) is downloaded.")
        elif st.session_state.get("bias_jpg_downloaded"):
            st.success("Bias handling chart (JPG) is downloaded.")

        bias_view_df = mix_df.copy()
        if not bias_view_df.empty:
            bias_view_df.insert(0, "S.No.", range(1, len(bias_view_df) + 1))
        _html_table(bias_view_df, bold_first=True, body_color="#500C6B")
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        bias_xlsx_bytes = _build_xlsx(bias_view_df, sheet_title="Bias handling")
        bias_csv_bytes = bias_view_df.to_csv(index=False).encode("utf-8-sig")
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download Bias handling (XLSX)",
                data=bias_xlsx_bytes,
                file_name="bias_handling.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="bias_dl_xlsx",
            ):
                st.session_state["bias_xlsx_downloaded"] = True
                st.session_state["bias_csv_downloaded"] = False
            if st.download_button(
                "Download Bias handling (CSV)",
                data=bias_csv_bytes,
                file_name="bias_handling.csv",
                mime="text/csv",
                type="primary",
                key="bias_dl_csv",
            ):
                st.session_state["bias_csv_downloaded"] = True
                st.session_state["bias_xlsx_downloaded"] = False

        mbias, _ = st.columns([3, 5], gap="small")
        with mbias:
            if st.session_state.get("bias_xlsx_downloaded"):
                st.success("Bias handling (XLSX) is downloaded.")
            elif st.session_state.get("bias_csv_downloaded"):
                st.success("Bias handling (CSV) is downloaded.")

    st.warning(bias.get("limitation", ""))

    cov_path = config.OUTPUTS_DIR / "source_availability.json"
    if cov_path.exists():
        st.markdown('<h3 style="color:#500C6B;">Public source availability</h3>', unsafe_allow_html=True)
        cov = json.loads(cov_path.read_text(encoding="utf-8"))
        cov_df = pd.DataFrame(cov.get("rows", []))
        if not cov_df.empty:
            cols = [c for c in ["source", "source_class", "http_status", "reachable", "error"] if c in cov_df.columns]
            cov_view_df = cov_df[cols].copy() if cols else cov_df.copy()
            cov_view_df.insert(0, "S.No.", range(1, len(cov_view_df) + 1))
            _html_table(cov_view_df, bold_first=True, body_color="#500C6B")
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            cov_xlsx_bytes = _build_xlsx(cov_view_df, sheet_title="Public source availability")
            cov_csv_bytes = cov_view_df.to_csv(index=False).encode("utf-8-sig")
            with st.container(horizontal=True, gap="small"):
                if st.download_button(
                    "Download Public source availability (XLSX)",
                    data=cov_xlsx_bytes,
                    file_name="public_source_availability.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    key="cov_dl_xlsx",
                ):
                    st.session_state["cov_xlsx_downloaded"] = True
                    st.session_state["cov_csv_downloaded"] = False
                if st.download_button(
                    "Download Public source availability (CSV)",
                    data=cov_csv_bytes,
                    file_name="public_source_availability.csv",
                    mime="text/csv",
                    type="primary",
                    key="cov_dl_csv",
                ):
                    st.session_state["cov_csv_downloaded"] = True
                    st.session_state["cov_xlsx_downloaded"] = False

            mcov, _ = st.columns([3, 5], gap="small")
            with mcov:
                if st.session_state.get("cov_xlsx_downloaded"):
                    st.success("Public source availability (XLSX) is downloaded.")
                elif st.session_state.get("cov_csv_downloaded"):
                    st.success("Public source availability (CSV) is downloaded.")
        st.caption("Availability probe only. Unreachable sources contributed no data; nothing was invented.")

    audit_path = config.OUTPUTS_DIR / "audit_results.json"
    if audit_path.exists():
        st.markdown('<h3 style="color:#500C6B;">AI tool-choice audit (system self-check)</h3>', unsafe_allow_html=True)
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        a1, a2, a3, a4 = st.columns(4)
        for col, label, value in [
            (a1, "Tool accuracy", f"{audit.get('tool_accuracy_pct')}%"),
            (a2, "Route accuracy", f"{audit.get('route_accuracy_pct')}%"),
            (a3, "No-action routes", f"{audit.get('no_action_route_pct')}%"),
            (a4, "Incorrect routes", f"{audit.get('incorrect_route_pct')}%"),
        ]:
            with col:
                st.markdown(
                    f"""<div style="color:#500C6B;">
                        <div style="font-size:0.875rem; line-height:1.4;">{html.escape(str(label))}</div>
                        <div style="font-size:2rem; font-weight:400; line-height:1.2;">{html.escape(str(value))}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
        st.markdown("<div style='height:48px'></div>", unsafe_allow_html=True)
        audit_df = pd.DataFrame(audit.get("rows", []))
        audit_view_df = audit_df.copy()
        if not audit_view_df.empty:
            audit_view_df.insert(0, "S.No.", range(1, len(audit_view_df) + 1))
        audit_height = 520 if len(audit_view_df.columns) > 11 else None
        _html_table(audit_view_df, height=audit_height, bold_first=True, body_color="#500C6B")
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        audit_xlsx_bytes = _build_xlsx(audit_view_df, sheet_title="AI tool-choice audit")
        audit_csv_bytes = audit_view_df.to_csv(index=False).encode("utf-8-sig")
        with st.container(horizontal=True, gap="small"):
            if st.download_button(
                "Download AI tool-choice audit (XLSX)",
                data=audit_xlsx_bytes,
                file_name="ai_tool_choice_audit.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                key="audit_dl_xlsx",
            ):
                st.session_state["audit_xlsx_downloaded"] = True
                st.session_state["audit_csv_downloaded"] = False
            if st.download_button(
                "Download AI tool-choice audit (CSV)",
                data=audit_csv_bytes,
                file_name="ai_tool_choice_audit.csv",
                mime="text/csv",
                type="primary",
                key="audit_dl_csv",
            ):
                st.session_state["audit_csv_downloaded"] = True
                st.session_state["audit_xlsx_downloaded"] = False

        maudit, _ = st.columns([3, 5], gap="small")
        with maudit:
            if st.session_state.get("audit_xlsx_downloaded"):
                st.success("AI tool-choice audit (XLSX) is downloaded.")
            elif st.session_state.get("audit_csv_downloaded"):
                st.success("AI tool-choice audit (CSV) is downloaded.")
        st.caption(audit.get("limitation", ""))

    st.markdown('<h3 style="color:#500C6B;">Limitations</h3>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="color:#500C6B; line-height:1.7;">
          <ul style="margin:0 0 0 1.2rem; padding:0;">
            <li>Public data over-represents vocal and negative experiences; quiet non-returners are under-observed.</li>
            <li>Illustrative sample data, if used, is for workflow demonstration only and must be replaced before submission.</li>
            <li>LLM coding is probabilistic; golden-set review and human corrections are required.</li>
            <li>No PII, screenshots, invoices, addresses, phone numbers, or personal documents are included.</li>
            <li>MVP snapshots and exports stay in the current session; they are implementation evidence, not booked outcomes.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    md = eval_mod.render_evidence_md(results, eval_result, corr)
    try:
        pdf_bytes = md_to_pdf_bytes(md)
        if st.download_button(
            "Download Evidence log (PDF)",
            data=pdf_bytes,
            file_name="evidence_log.pdf",
            mime="application/pdf",
            type="primary",
        ):
            st.session_state["evidence_pdf_downloaded"] = True
        if st.session_state.get("evidence_pdf_downloaded"):
            st.success("Evidence log (PDF) is downloaded.")
    except Exception as e:
        st.info(f"PDF export unavailable in this environment: {e}.")


render()