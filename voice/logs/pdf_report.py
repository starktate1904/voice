from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib import colors
from reportlab.lib.units import cm
from pathlib import Path
from datetime import datetime
import uuid


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(
        A4[0] - 2 * cm,
        1.5 * cm,
        f"Page {doc.page}"
    )
    canvas.restoreState()


def generate_call_log_pdf(
    summary: dict,
    output_path: Path,
    *,
    analyst: str = "SYSTEM (V.O.I.C.E)",
    source_description: str = "ISP Call Detail Records",
):
    """
    Generates a forensic-grade executive PDF report for call log analysis.
    """

    report_id = str(uuid.uuid4()).upper()

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    story = []

    # --------------------------------------------------
    # CUSTOM STYLES
    # --------------------------------------------------

    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=22,
        spaceAfter=16,
    )

    subtitle_style = ParagraphStyle(
        "SubtitleStyle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=24,
    )

    section_style = ParagraphStyle(
        "SectionStyle",
        parent=styles["Heading2"],
        fontSize=14,
        spaceBefore=18,
        spaceAfter=8,
    )

    meta_style = ParagraphStyle(
        "MetaStyle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
        spaceAfter=6,
    )

    normal_style = styles["Normal"]

    # --------------------------------------------------
    # COVER / HEADER
    # --------------------------------------------------

    story.append(Paragraph("V.O.I.C.E", title_style))
    story.append(
        Paragraph(
            "Voice Operations Intelligence & Call Evaluation",
            subtitle_style,
        )
    )

    story.append(
        Paragraph(
            "Forensic Call Log Intelligence Report",
            ParagraphStyle(
                "ReportTitle",
                parent=styles["Heading1"],
                alignment=TA_CENTER,
                fontSize=16,
                spaceAfter=20,
            ),
        )
    )

    story.append(Paragraph(f"Report ID: {report_id}", meta_style))
    story.append(Paragraph(f"Analyst: {analyst}", meta_style))
    story.append(Paragraph(f"Data Source: {source_description}", meta_style))
    story.append(
        Paragraph(
            f"Generated On: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}",
            meta_style,
        )
    )

    story.append(Spacer(1, 20))

    # --------------------------------------------------
    # EXECUTIVE SUMMARY
    # --------------------------------------------------

    story.append(Paragraph("1. Executive Summary", section_style))

    summary_table_data = [
        ["Metric", "Value"],
        ["Total Calls Analyzed", summary["total_calls"]],
        ["Total Call Duration (minutes)", summary["total_minutes"]],
        ["Most Frequently Called Number", summary["most_called_number"]],
        ["Busiest Communication Day", summary["busiest_day"]],
        ["Longest Call Recipient", summary["longest_call_receiver"]],
        ["Longest Call Duration (minutes)", summary["longest_call_duration"]],
    ]

    summary_table = Table(summary_table_data, colWidths=[9 * cm, 5 * cm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111827")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
            ]
        )
    )

    story.append(summary_table)
    story.append(Spacer(1, 18))

    # --------------------------------------------------
    # TOP COMMUNICATION TARGETS
    # --------------------------------------------------

    story.append(Paragraph("2. Top Communication Targets", section_style))

    top_calls_data = [["Called Number", "Call Frequency"]]
    for number, count in summary["top_called_numbers"].items():
        top_calls_data.append([number, count])

    top_calls_table = Table(top_calls_data, colWidths=[9 * cm, 5 * cm])
    top_calls_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#374151")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )

    story.append(top_calls_table)

    # --------------------------------------------------
    # METHODOLOGY
    # --------------------------------------------------

    story.append(PageBreak())
    story.append(Paragraph("3. Methodology", section_style))
    story.append(
        Paragraph(
            """
            The analysis presented in this report was conducted using automated
            data-processing techniques. Uploaded call detail records were parsed,
            validated, and analyzed using statistical aggregation methods.
            Corrupted or incomplete records were excluded during preprocessing.
            All calculations were performed without manual intervention.
            """,
            normal_style,
        )
    )

    # --------------------------------------------------
    # LIMITATIONS & DISCLAIMER
    # --------------------------------------------------

    story.append(Paragraph("4. Limitations & Disclaimer", section_style))
    story.append(
        Paragraph(
            """
            This report is generated based on data supplied to the V.O.I.C.E system.
            The accuracy of findings is dependent on the completeness and integrity
            of the source data. Network anomalies, ISP formatting inconsistencies,
            or missing records may affect results. This report is intended for
            intelligence and investigative support purposes only and should be
            corroborated through independent investigative procedures.
            """,
            normal_style,
        )
    )

    # --------------------------------------------------
    # FOOTER NOTE
    # --------------------------------------------------

    story.append(Spacer(1, 30))
    story.append(
        Paragraph(
            "<i>End of Report – Generated by V.O.I.C.E</i>",
            ParagraphStyle(
                "FooterNote",
                parent=styles["Normal"],
                fontSize=8,
                alignment=TA_RIGHT,
                textColor=colors.grey,
            ),
        )
    )

    # --------------------------------------------------
    # BUILD DOCUMENT
    # --------------------------------------------------

    doc.build(story, onLaterPages=_footer, onFirstPage=_footer)
