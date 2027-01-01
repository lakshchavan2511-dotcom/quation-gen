from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def create_question_pdf(
    questions,
    title="ExamForge AI"
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            f"<b>{title}</b>",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "Important and Expected Questions",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 15))

    for q in questions:

        elements.append(
            Paragraph(
                f"<b>Question {q['Rank']} "
                f"({q['Marks']} Marks)</b>",
                styles["Heading3"]
            )
        )

        elements.append(
            Paragraph(
                q["Question"],
                styles["BodyText"]
            )
        )

        elements.append(
            Paragraph(
                f"Unit: {q['Unit']} | "
                f"Importance: {q['Importance Score']}%",
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 15))

    summary = [
        ["Total Questions", str(len(questions))],
        [
            "Total Marks",
            str(sum(q["Marks"] for q in questions))
        ]
    ]

    table = Table(
        summary,
        colWidths=[2 * inch, 2 * inch]
    )

    table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, -1),
                colors.HexColor("#E8EAF6")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, -1),
                colors.HexColor("#202040")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                8
            )
        ])
    )

    elements.append(table)

    document.build(elements)

    buffer.seek(0)

    return buffer.getvalue()
