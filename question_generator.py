QUESTION_TEMPLATES = {
    5: [
        "Explain {topic} with a suitable example.",
        "Write a short note on {topic}.",
        "Describe the main features of {topic}.",
        "Explain the importance and applications of {topic}.",
        "Discuss the advantages and limitations of {topic}.",
        "What is {topic}? Explain its key concepts.",
        "Differentiate between the important concepts related to {topic}."
    ],

    10: [
        "Explain {topic} in detail with a suitable example and diagram.",
        "Discuss the concepts, working and applications of {topic}.",
        "Describe the architecture and working principles of {topic}.",
        "Explain {topic} with its features, advantages and limitations.",
        "Discuss the different methods and techniques related to {topic}.",
        "Analyze the importance and practical applications of {topic}.",
        "Explain the complete process of {topic} with suitable examples."
    ]
}


def generate_questions(
    analysis,
    marks=10,
    mode="Mixed",
    selected_unit=None,
    total_questions=7
):

    if marks not in [5, 10]:
        raise ValueError("Marks must be 5 or 10.")

    topics = analysis.get("topics", [])

    if mode == "Unit-wise" and selected_unit:
        topics = [
            item for item in topics
            if item["unit"] == selected_unit
        ]

    topics = sorted(
        topics,
        key=lambda x: x["importance"],
        reverse=True
    )

    if not topics:
        return []

    templates = QUESTION_TEMPLATES[marks]

    questions = []
    used = set()

    for index in range(total_questions):

        topic_data = topics[index % len(topics)]

        topic = topic_data["topic"]

        template = templates[index % len(templates)]

        question = template.format(topic=topic)

        if question in used:
            continue

        used.add(question)

        questions.append({
            "Rank": len(questions) + 1,
            "Unit": topic_data["unit"],
            "Question": question,
            "Marks": marks,
            "Importance Score": topic_data["importance"],
            "Topic": topic,
            "Selection": "Recommended"
        })

    return questions


def calculate_question_weightage(questions):

    if not questions:
        return {
            "total_marks": 0,
            "average_importance": 0
        }

    total_marks = sum(
        q["Marks"] for q in questions
    )

    average_importance = sum(
        q["Importance Score"] for q in questions
    ) / len(questions)

    return {
        "total_marks": total_marks,
        "average_importance": round(
            average_importance, 2
        )
    }
