"""Balanced, syllabus-grounded question paper generation."""

QUESTION_TEMPLATES = {
    2: [
        "Define {topic}.",
        "List any two features of {topic}.",
        "State two applications of {topic}.",
        "What is the purpose of {topic}?",
    ],
    5: [
        "Explain {topic} with a suitable example.",
        "Write a short note on {topic}.",
        "Describe the main features and applications of {topic}.",
        "Discuss the advantages and limitations of {topic}.",
        "Differentiate between the important concepts of {topic}.",
    ],
    10: [
        "Explain {topic} in detail with a suitable example and diagram.",
        "Discuss the concepts, working and applications of {topic}.",
        "Describe the architecture, components and working principles of {topic}.",
        "Analyze the advantages, limitations and practical applications of {topic}.",
        "Explain the complete process of {topic} with suitable examples.",
    ],
    15: [
        "Discuss {topic} in detail, including its architecture, working, examples and applications.",
        "Explain the principles, major components, implementation and limitations of {topic}.",
        "Analyze {topic} with a labelled diagram, suitable examples and real-world applications.",
    ],
}


def _balanced_topics(topics):
    """Round-robin topics across units so one unit cannot dominate the paper."""
    by_unit = {}
    for item in sorted(topics, key=lambda x: float(x.get("importance", 0)), reverse=True):
        by_unit.setdefault(item.get("unit", "General"), []).append(item)
    ordered = []
    while any(by_unit.values()):
        for unit in list(by_unit):
            if by_unit[unit]:
                ordered.append(by_unit[unit].pop(0))
    return ordered


def generate_questions(analysis, marks=10, mode="Mixed", selected_unit=None,
                       total_questions=7, question_type="Mixed"):
    if marks not in QUESTION_TEMPLATES:
        raise ValueError("Marks must be 2, 5, 10 or 15.")
    if not isinstance(total_questions, int) or not 1 <= total_questions <= 50:
        raise ValueError("Choose between 1 and 50 questions.")

    topics = list(analysis.get("topics", []))
    if mode == "Unit-wise":
        if not selected_unit:
            raise ValueError("Select a unit for unit-wise generation.")
        topics = [t for t in topics if t.get("unit") == selected_unit]
    topics = _balanced_topics(topics)
    if not topics:
        return []

    templates = QUESTION_TEMPLATES[marks]
    questions, used = [], set()
    # Reuse a topic only with a different prompt; never silently return fewer
    # questions because the syllabus has fewer topics than the requested count.
    for index in range(total_questions):
        topic_data = topics[index % len(topics)]
        template = templates[(index // len(topics) + index) % len(templates)]
        topic = str(topic_data.get("topic", "")).strip()
        prompt = template.format(topic=topic)
        if prompt in used:
            for candidate in templates:
                alt = candidate.format(topic=topic)
                if alt not in used:
                    prompt = alt
                    break
        if prompt in used:
            continue
        used.add(prompt)
        questions.append({
            "Rank": len(questions) + 1,
            "Unit": topic_data.get("unit", "General"),
            "Question": prompt,
            "Marks": marks,
            "Importance Score": round(float(topic_data.get("importance", 0)), 2),
            "Topic": topic,
            "Question Type": question_type if question_type != "Mixed" else ("Short Answer" if marks <= 5 else "Descriptive"),
            "Selection": "Recommended"
        })
    if len(questions) != total_questions:
        raise ValueError("Not enough distinct question prompts. Add more syllabus topics or reduce the question count.")
    return questions


def calculate_question_weightage(questions):
    if not questions:
        return {"total_marks": 0, "average_importance": 0, "unit_distribution": {}}
    total = sum(int(q.get("Marks", 0)) for q in questions)
    average = sum(float(q.get("Importance Score", 0)) for q in questions) / len(questions)
    distribution = {}
    for q in questions:
        distribution[q.get("Unit", "General")] = distribution.get(q.get("Unit", "General"), 0) + 1
    return {"total_marks": total, "average_importance": round(average, 2), "unit_distribution": distribution}
