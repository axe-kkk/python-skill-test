"""Render a student PDF report from the JSON returned by the Node.js API."""

from datetime import datetime, timezone
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .models import Student

# Palette roughly aligned with the app's MUI theme
PRIMARY = colors.HexColor("#1976d2")
LIGHT_ROW = colors.HexColor("#f4f7fb")
BORDER = colors.HexColor("#d6dde6")
LABEL = colors.HexColor("#5f6b7a")


def _fmt(value) -> str:
    """Human-friendly rendering of a scalar field."""
    if value is None or value == "":
        return "—"
    if isinstance(value, bool):
        return "Enabled" if value else "Disabled"
    return str(value)


def _fmt_date(value) -> str:
    """Format an ISO date/datetime (as returned by PostgreSQL/JSON) as DD Mon YYYY."""
    if not value:
        return "—"
    text = str(value)
    try:
        normalized = text.replace("Z", "+00:00")
        return datetime.fromisoformat(normalized).strftime("%d %b %Y")
    except ValueError:
        return text


def _section_table(rows, styles):
    """Build a two-column label/value table for a group of fields."""
    data = [[Paragraph(label, styles["Label"]), Paragraph(value, styles["Value"])] for label, value in rows]
    table = Table(data, colWidths=[55 * mm, 110 * mm], hAlign="LEFT")
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]
    for idx in range(len(data)):
        if idx % 2 == 0:
            style.append(("BACKGROUND", (0, idx), (-1, idx), LIGHT_ROW))
    table.setStyle(TableStyle(style))
    return table


def build_student_report(student: Student) -> bytes:
    """Return the PDF report for a single student as raw bytes."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        title=f"Student Report - {student.name or ''}".strip(),
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    base = getSampleStyleSheet()
    styles = {
        "Title": ParagraphStyle("Title", parent=base["Title"], textColor=PRIMARY, fontSize=22, spaceAfter=2),
        "Subtitle": ParagraphStyle("Subtitle", parent=base["Normal"], fontSize=10, textColor=LABEL, alignment=TA_CENTER),
        "Section": ParagraphStyle(
            "Section", parent=base["Heading2"], textColor=colors.white, fontSize=12,
            backColor=PRIMARY, leftIndent=6, spaceBefore=4, spaceAfter=4, leading=20,
        ),
        "Label": ParagraphStyle("Label", parent=base["Normal"], fontSize=9.5, textColor=LABEL),
        "Value": ParagraphStyle("Value", parent=base["Normal"], fontSize=10.5, textColor=colors.HexColor("#1f2933")),
    }

    generated_at = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")

    story = []
    story.append(Paragraph("Student Report", styles["Title"]))
    story.append(
        Paragraph(
            f"{_fmt(student.name)} &nbsp;•&nbsp; ID {_fmt(student.id)} "
            f"&nbsp;•&nbsp; Generated {generated_at}",
            styles["Subtitle"],
        )
    )
    story.append(Spacer(1, 10))

    sections = [
        (
            "Account & Personal",
            [
                ("Full name", _fmt(student.name)),
                ("Email", _fmt(student.email)),
                ("Gender", _fmt(student.gender)),
                ("Date of birth", _fmt_date(student.dob)),
                ("Phone", _fmt(student.phone)),
                ("System access", _fmt(student.system_access)),
            ],
        ),
        (
            "Academic",
            [
                ("Class", _fmt(student.class_name)),
                ("Section", _fmt(student.section)),
                ("Roll", _fmt(student.roll)),
                ("Admission date", _fmt_date(student.admission_date)),
                ("Reporter / class teacher", _fmt(student.reporter_name)),
            ],
        ),
        (
            "Parents & Guardian",
            [
                ("Father's name", _fmt(student.father_name)),
                ("Father's phone", _fmt(student.father_phone)),
                ("Mother's name", _fmt(student.mother_name)),
                ("Mother's phone", _fmt(student.mother_phone)),
                ("Guardian's name", _fmt(student.guardian_name)),
                ("Guardian's phone", _fmt(student.guardian_phone)),
                ("Relation of guardian", _fmt(student.relation_of_guardian)),
            ],
        ),
        (
            "Address",
            [
                ("Current address", _fmt(student.current_address)),
                ("Permanent address", _fmt(student.permanent_address)),
            ],
        ),
    ]

    for title, rows in sections:
        story.append(Paragraph(title, styles["Section"]))
        story.append(_section_table(rows, styles))
        story.append(Spacer(1, 12))

    doc.build(story)
    return buffer.getvalue()
