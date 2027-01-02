from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def create_question_pdf(paper):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="MainTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#6546C8"),
        fontSize=21,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="UnitHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#6546C8"),
        fontSize=14,
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="QuestionText",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        spaceAfter=5
    ))

    story = []

    story.append(Paragraph(
        "EXAMFORGE AI",
        styles["MainTitle"]
    ))

    story.append(Paragraph(
        escape(paper.get("title", "Question Paper Generator")),
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "Generated Question Paper",
        styles["Normal"]
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "UNIT I – MULTIPLE CHOICE QUESTIONS",
        styles["UnitHeading"]
    ))

    story.append(Paragraph(
        "Answer all questions.",
        styles["Normal"]
    ))

    for q in paper.get("unit_one_mcqs", []):
        story.append(Paragraph(
            f"<b>Q{q['number']}. {escape(str(q['question']))}</b> "
            f"({q['marks']} mark)",
            styles["QuestionText"]
        ))

        for index, option in enumerate(q["options"]):
            letter = chr(65 + index)

            story.append(Paragraph(
                f"&nbsp;&nbsp;{letter}. {escape(str(option))}",
                styles["QuestionText"]
            ))

        story.append(Spacer(1, 5))

    story.append(Paragraph(
        "UNIT II – DESCRIPTIVE QUESTIONS",
        styles["UnitHeading"]
    ))

    story.append(Paragraph(
        "Answer both questions.",
        styles["Normal"]
    ))

    for q in paper.get("unit_two_questions", []):
        story.append(Paragraph(
            f"<b>Q{q['number']}. {escape(str(q['question']))}</b> "
            f"({q['marks']} marks)",
            styles["QuestionText"]
        ))

    story.append(Paragraph(
        "UNIT III – SHORT ANSWER QUESTIONS",
        styles["UnitHeading"]
    ))

    story.append(Paragraph(
        "Answer the two compulsory questions. The third question is optional.",
        styles["Normal"]
    ))

    for q in paper.get("unit_three_questions", []):
        optional = " [OPTIONAL]" if q.get("optional") else ""

        story.append(Paragraph(
            f"<b>Q{q['number']}. {escape(str(q['question']))}</b>"
            f"{optional} ({q['marks']} marks)",
            styles["QuestionText"]
        ))

    def add_page_number(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(
            A4[0] / 2,
            10 * mm,
            f"ExamForge AI | Page {document.page}"
        )
        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)
    return buffer.getvalue()
