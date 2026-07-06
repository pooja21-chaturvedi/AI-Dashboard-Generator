"""
export_report.py
Exports the generated dashboard (KPIs, insights, charts) as:
  - Excel (.xlsx)  -- raw data + KPI table + insights, via openpyxl
  - PDF (.pdf)     -- summary report with KPIs, insights, and chart images, via reportlab
  - PowerPoint (.pptx) -- title slide + KPI slide + insight slide + one slide per chart, via python-pptx

Each function returns raw bytes so app.py can wire them straight into
st.download_button without touching the filesystem.
"""

import io
import pandas as pd

from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import Font, PatternFill

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage,
)
from reportlab.lib import colors

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor


# --------------------------------------------------------------------------
# Excel export
# --------------------------------------------------------------------------
def export_excel(df: pd.DataFrame, kpis: dict, insights: list) -> bytes:
    wb = Workbook()

    ws_kpi = wb.active
    ws_kpi.title = "KPIs"
    header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    ws_kpi.append(["KPI", "Value"])
    for cell in ws_kpi[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
    for key, value in kpis.items():
        ws_kpi.append([key, str(value)])
    ws_kpi.column_dimensions["A"].width = 28
    ws_kpi.column_dimensions["B"].width = 30

    ws_insights = wb.create_sheet("AI Insights")
    ws_insights.append(["Insight"])
    ws_insights["A1"].font = Font(bold=True, color="FFFFFF")
    ws_insights["A1"].fill = header_fill
    for insight in insights:
        clean = insight.replace("**", "")
        ws_insights.append([clean])
    ws_insights.column_dimensions["A"].width = 100

    ws_data = wb.create_sheet("Raw Data")
    for row in dataframe_to_rows(df, index=False, header=True):
        ws_data.append(row)
    for cell in ws_data[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# --------------------------------------------------------------------------
# PDF export
# --------------------------------------------------------------------------
def export_pdf(kpis: dict, insights: list, charts: list, title: str = "AI Dashboard Report") -> bytes:
    """charts: list of (title, matplotlib Figure) tuples."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(title, styles["Title"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Key Performance Indicators", styles["Heading2"]))
    kpi_data = [["KPI", "Value"]] + [[k, str(v)] for k, v in kpis.items()]
    kpi_table = Table(kpi_data, colWidths=[7 * cm, 8 * cm])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")]),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("AI Generated Insights", styles["Heading2"]))
    for insight in insights:
        clean = insight.replace("**", "")
        story.append(Paragraph(f"• {clean}", styles["Normal"]))
        story.append(Spacer(1, 4))
    story.append(Spacer(1, 16))

    if charts:
        story.append(Paragraph("Charts", styles["Heading2"]))
        for chart_title, fig in charts:
            img_buf = io.BytesIO()
            fig.savefig(img_buf, format="png", dpi=140, bbox_inches="tight")
            img_buf.seek(0)
            story.append(Paragraph(chart_title, styles["Heading3"]))
            story.append(RLImage(img_buf, width=15 * cm, height=8 * cm))
            story.append(Spacer(1, 10))

    doc.build(story)
    return buf.getvalue()


# --------------------------------------------------------------------------
# PowerPoint export
# --------------------------------------------------------------------------
def export_pptx(kpis: dict, insights: list, charts: list, title: str = "AI Dashboard Report") -> bytes:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    NAVY = RGBColor(0x1E, 0x27, 0x61)
    ACCENT = RGBColor(0x25, 0x63, 0xEB)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)

    # --- Title slide ---
    slide = prs.slides.add_slide(blank_layout)
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    title_box = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(11.3), Inches(1.5))
    tf = title_box.text_frame
    tf.text = title
    tf.paragraphs[0].font.size = Pt(44)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE

    # --- KPI slide ---
    slide = prs.slides.add_slide(blank_layout)
    _add_slide_title(slide, "Key Performance Indicators", ACCENT)
    top = Inches(1.4)
    for i, (k, v) in enumerate(kpis.items()):
        row, col = divmod(i, 2)
        x = Inches(0.7) + Inches(6.2) * col
        y = top + Inches(1.1) * row
        box = slide.shapes.add_textbox(x, y, Inches(5.8), Inches(1.0))
        tf = box.text_frame
        tf.text = str(v)
        tf.paragraphs[0].font.size = Pt(22)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = ACCENT
        p2 = tf.add_paragraph()
        p2.text = k
        p2.font.size = Pt(13)

    # --- Insights slide(s) ---
    slide = prs.slides.add_slide(blank_layout)
    _add_slide_title(slide, "AI Generated Insights", ACCENT)
    body = slide.shapes.add_textbox(Inches(0.7), Inches(1.3), Inches(11.9), Inches(5.8))
    tf = body.text_frame
    tf.word_wrap = True
    for i, insight in enumerate(insights[:8]):
        clean = insight.replace("**", "")
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {clean}"
        p.font.size = Pt(16)

    # --- Chart slides ---
    for chart_title, fig in charts:
        slide = prs.slides.add_slide(blank_layout)
        _add_slide_title(slide, chart_title, ACCENT)
        img_buf = io.BytesIO()
        fig.savefig(img_buf, format="png", dpi=150, bbox_inches="tight")
        img_buf.seek(0)
        slide.shapes.add_picture(img_buf, Inches(1.5), Inches(1.3), width=Inches(10.3))

    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


def _add_slide_title(slide, text, color):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(0.9))
    tf = box.text_frame
    tf.text = text
    tf.paragraphs[0].font.size = Pt(28)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = color
