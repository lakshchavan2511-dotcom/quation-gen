import random


DISTRACTORS = [
    "Computer hardware maintenance",
    "Internet browsing history",
    "Printer installation",
    "Keyboard shortcut settings",
    "Computer network cables",
    "Desktop wallpaper design",
    "Monitor screen resolution",
    "Computer power supply"
]


def get_topic_list(analysis, unit_number=None):
    """Get syllabus topics, optionally filtered by unit."""
    topics = analysis.get("topics", [])
    result = []

    for item in topics:
        if isinstance(item, str):
            topic = item
            number = None
        else:
            topic = item.get("topic", "").strip()
            number = item.get("unit_number")

            if number is None:
                unit_name = item.get("unit", "")
                number = next(
                    (
                        int(x) for x in str(unit_name).split()
                        if x.isdigit()
                    ),
                    None
                )

        if topic and (
            unit_number is None or number == unit_number
        ):
            result.append(topic)

    return list(dict.fromkeys(result))


def get_all_topics(analysis):
    """Collect topics from every syllabus unit."""
    topics = get_topic_list(analysis)

    if not topics:
        raise ValueError(
            "No syllabus topics found. Upload and analyse a syllabus first."
        )

    return topics


def make_mcq(topic, all_topics, number):
    """
    Create an MCQ asking students to identify a topic
    that appears in the uploaded syllabus.
    """
    wrong_options = [
        item for item in DISTRACTORS
        if item.lower() != topic.lower()
    ]

    random.shuffle(wrong_options)

    options = [topic] + wrong_options[:3]
    random.shuffle(options)

    correct_answer = options.index(topic)

    return {
        "question": (
            f"Which of the following topics is included "
            f"in the uploaded syllabus? (Question {number})"
        ),
        "options": options,
        "answer": correct_answer,
        "answer_text": topic,
        "marks": 1,
        "topic": topic
    }


def make_descriptive_question(topic, marks, question_number):
    """Generate a descriptive question from a syllabus topic."""
    patterns = [
        "Explain {} in detail with suitable examples.",
        "Describe {} and discuss its important features.",
        "Write a detailed note on {} with practical examples.",
        "What is {}? Explain its concepts and applications.",
        "Discuss {} with suitable explanations and examples."
    ]

    pattern = patterns[(question_number - 1) % len(patterns)]

    return {
        "question": pattern.format(topic),
        "marks": marks,
        "topic": topic
    }


def make_short_note(topic, number):
    """Generate a four-mark short-note question."""
    patterns = [
        "Write a short note on {}.",
        "Explain the important points of {}.",
        "Briefly describe {} with an example."
    ]

    return {
        "question": patterns[(number - 1) % len(patterns)].format(topic),
        "marks": 4,
        "topic": topic
    }


def generate_mcqs(analysis, count=6):
    """Generate six MCQs using syllabus topics."""
    topics = get_all_topics(analysis)

    selected = random.sample(
        topics, min(count, len(topics))
    )

    questions = []

    for index in range(count):
        topic = selected[index % len(selected)]

        questions.append(
            make_mcq(topic, topics, index + 1)
        )

    return questions


def generate_unit_two(analysis):
    """Generate Q2: one main question and one OR alternative."""
    topics = get_all_topics(analysis)
    selected = random.sample(topics, min(2, len(topics)))

    questions = []

    for index, topic in enumerate(selected):
        questions.append({
            **make_descriptive_question(topic, 8, index + 1),
            "question_number": "Q2",
            "choice": "Main" if index == 0 else "OR",
            "section": "Descriptive"
        })

    if len(questions) == 1:
        questions.append({
            **make_descriptive_question(topics[0], 8, 2),
            "question_number": "Q2",
            "choice": "OR",
            "section": "Descriptive"
        })

    return questions


def generate_unit_three(analysis):
    """Generate Q3: one main question and one OR alternative."""
    topics = get_all_topics(analysis)

    selected = random.sample(
        topics, min(2, len(topics))
    )

    questions = []

    for index, topic in enumerate(selected):
        questions.append({
            **make_descriptive_question(topic, 8, index + 3),
            "question_number": "Q3",
            "choice": "Main" if index == 0 else "OR",
            "section": "Descriptive"
        })

    if len(questions) == 1:
        questions.append({
            **make_descriptive_question(topics[0], 8, 4),
            "question_number": "Q3",
            "choice": "OR",
            "section": "Descriptive"
        })

    return questions


def generate_short_notes(analysis):
    """Generate three four-mark short-note choices for Q4."""
    topics = get_all_topics(analysis)

    selected = random.sample(
        topics, min(3, len(topics))
    )

    questions = []

    for index, topic in enumerate(selected):
        questions.append({
            **make_short_note(topic, index + 1),
            "question_number": "Q4",
            "choice": f"Option {chr(65 + index)}",
            "section": "Short Note"
        })

    while len(questions) < 3:
        topic = topics[len(questions) % len(topics)]

        questions.append({
            **make_short_note(topic, len(questions) + 1),
            "question_number": "Q4",
            "choice": f"Option {chr(65 + len(questions))}",
            "section": "Short Note"
        })

    return questions


def generate_question_paper(analysis, subject="General"):
    """Generate a 30-mark Deogiri-style question paper."""

    paper = {
        "title": "ExamForge AI - Question Paper",
        "subject": subject,
        "pattern": "Deogiri College Sample Pattern - 30 Marks",

        "unit_one": generate_mcqs(analysis, 6),

        "unit_two": generate_unit_two(analysis),

        "unit_three": generate_unit_three(analysis),

        "q4_short_notes": generate_short_notes(analysis)
    }

    paper["statistics"] = get_paper_statistics(paper)

    return paper


def get_paper_statistics(paper):
    """Calculate the examination marks correctly."""

    mcqs = paper.get("unit_one", [])
    q2 = paper.get("unit_two", [])
    q3 = paper.get("unit_three", [])
    q4 = paper.get("q4_short_notes", [])

    return {
        "total_questions": (
            len(mcqs) + len(q2) + len(q3) + len(q4)
        ),
        "attempted_questions": 10,
        "total_marks": 30,
        "mcq_count": len(mcqs),
        "q2_options": len(q2),
        "q3_options": len(q3),
        "q4_options": len(q4),
        "q4_attempt": 2,
        "optional_questions": 3
    }
