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
    HRFlowable
)


def create_question_pdf(paper):
    """Generate a 30-mark ExamForge AI question paper PDF."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    college_style = ParagraphStyle(
        "CollegeTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        alignment=TA_CENTER,
        spaceAfter=4
    )

    center_style = ParagraphStyle(
        "CenterText",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=10
    )

    question_style = ParagraphStyle(
        "QuestionText",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        spaceAfter=7
    )

    story = []

    # College heading
    story.append(Paragraph(
        "M.S.P. Mandal's",
        center_style
    ))

    story.append(Paragraph(
        "Deogiri College (Autonomous)",
        college_style
    ))

    story.append(Paragraph(
        "Chhatrapati Sambhajinagar",
        center_style
    ))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(
        width="100%",
        color=colors.black
    ))
    story.append(Spacer(1, 12))

    # Paper details
    subject = escape(str(paper.get("subject", "General")))

    story.append(Paragraph(
        f"<b>Subject:</b> {subject}",
        styles["Normal"]
    ))

    story.append(Paragraph(
        "<b>Time:</b> 1 Hour"
        " &nbsp;&nbsp;&nbsp; "
        "<b>Maximum Marks:</b> 30",
        styles["Normal"]
    ))

    story.append(Spacer(1, 15))

    # Q1 - Six MCQs
    story.append(Paragraph(
        "<b>Q.1 Choose the correct alternative. (6 Marks)</b>",
        question_style
    ))

    for index, question in enumerate(
        paper.get("unit_one", [])[:6], 1
    ):
        story.append(Paragraph(
            f"<b>{index}.</b> "
            f"{escape(str(question.get('question', '')))}",
            question_style
        ))

        for option_index, option in enumerate(
            question.get("options", [])
        ):
            option_letter = chr(65 + option_index)

            story.append(Paragraph(
                f"&nbsp;&nbsp;&nbsp; "
                f"{option_letter}) {escape(str(option))}",
                styles["Normal"]
            ))

        story.append(Spacer(1, 5))

    # Q2 and Q3
    sections = [
        ("unit_two", "Q.2 Answer any ONE. (8 Marks)"),
        ("unit_three", "Q.3 Answer any ONE. (8 Marks)")
    ]

    for section_key, heading in sections:

        story.append(Spacer(1, 12))

        story.append(Paragraph(
            f"<b>{heading}</b>",
            question_style
        ))

        questions = paper.get(section_key, [])

        for index, question in enumerate(questions[:2]):

            if index == 1:
                story.append(Paragraph(
                    "<b>OR</b>",
                    center_style
                ))

            question_text = escape(
                str(question.get("question", ""))
            )

            marks = question.get("marks", 8)

            story.append(Paragraph(
                f"{question_text} <b>[{marks} Marks]</b>",
                question_style
            ))

    # Q4 - Short notes
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "<b>Q.4 Write short notes on any TWO. (8 Marks)</b>",
        question_style
    ))

    for index, question in enumerate(
        paper.get("q4_short_notes", [])[:3], 1
    ):

        question_text = escape(
            str(question.get("question", ""))
        )

        story.append(Paragraph(
            f"{index}. {question_text} <b>[4 Marks]</b>",
            question_style
        ))

    # Footer and page number
    def add_page_number(canvas, doc):
        canvas.saveState()

        canvas.setFont("Helvetica", 9)

        canvas.drawCentredString(
            A4[0] / 2,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # Build PDF
    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    return buffer.getvalue()
