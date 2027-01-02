import re
from sklearn.feature_extraction.text import TfidfVectorizer


ROMAN_TO_INT = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5,
    "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10
}

HEADING_PATTERN = re.compile(
    r"^\s*(?:UNIT|MODULE|CHAPTER)\s*[-:–—]?\s*"
    r"(VIII|VII|VI|IV|V|III|II|IX|X|I|\d{1,2})"
    r"\s*(?:[-:–—.)]\s*)?(.*)$",
    re.IGNORECASE
)


def clean_text(text):
    if not text:
        return ""

    text = str(text)
    text = text.replace("\r", "\n")
    text = text.replace("\xa0", " ")
    text = text.replace("\u2022", "\n")
    text = text.replace("\uf0b7", "\n")
    text = text.replace("\u2013", "-")
    text = text.replace("\u2014", "-")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]*\n+", "\n", text)

    return text.strip()


def heading_number(value):
    value = value.strip().upper()

    if value.isdigit():
        return int(value)

    return ROMAN_TO_INT.get(value)


def extract_units(text):
    text = clean_text(text)
    lines = text.split("\n")

    units = []
    current_unit = None

    for line in lines:
        line = line.strip()

        if not line:
            continue

        match = HEADING_PATTERN.match(line)

        if match:
            number = heading_number(match.group(1))

            if number is None:
                continue

            title = match.group(2).strip(" :-.")

            current_unit = {
                "unit_number": number,
                "unit": f"Unit {number}",
                "title": title or f"Unit {number}",
                "content": ""
            }

            units.append(current_unit)
            continue

        if current_unit is not None:
            current_unit["content"] += line + "\n"

    # Remove empty units.
    units = [
        unit for unit in units
        if unit["content"].strip() or unit["title"]
    ]

    return units


def extract_topics(units):
    topics = []

    ignored_phrases = [
        "examination scheme",
        "question paper pattern",
        "total marks",
        "reference books",
        "text books",
        "evaluation scheme",
        "course outcomes"
    ]

    for unit in units:
        content = unit.get("content", "")

        lines = re.split(r"[\n;]+", content)

        for line in lines:
            topic = line.strip()

            topic = re.sub(
                r"^[\s•\-*]+",
                "",
                topic
            )

            topic = re.sub(
                r"^\d+[\.)]\s*",
                "",
                topic
            )

            if len(topic) < 4:
                continue

            if any(
                phrase in topic.lower()
                for phrase in ignored_phrases
            ):
                continue

            if topic.upper() in ROMAN_TO_INT:
                continue

            topics.append({
                "topic": topic,
                "unit": unit["unit"],
                "unit_number": unit["unit_number"],
                "importance": 0
            })

    # Remove duplicate topics.
    unique_topics = []
    seen = set()

    for item in topics:
        key = re.sub(
            r"\s+",
            " ",
            item["topic"].lower()
        ).strip()

        if key not in seen:
            seen.add(key)
            unique_topics.append(item)

    return unique_topics


def calculate_importance(topics):
    if not topics:
        return topics

    documents = [item["topic"] for item in topics]

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        matrix = vectorizer.fit_transform(documents)

        scores = matrix.sum(axis=1).A1

        maximum = max(scores) if len(scores) else 0

        for index, item in enumerate(topics):
            if maximum > 0:
                item["importance"] = round(
                    float(scores[index] / maximum * 100), 2
                )
            else:
                item["importance"] = 0

    except ValueError:
        for item in topics:
            item["importance"] = 0

    return topics


def analyze_syllabus(text):
    cleaned_text = clean_text(text)

    if not cleaned_text:
        raise ValueError(
            "No readable text found in the uploaded PDF."
        )

    units = extract_units(cleaned_text)

    if not units:
        raise ValueError(
            "No units detected. Check whether the PDF contains "
            "readable headings such as UNIT-I, UNIT I or UNIT 1. "
            "Scanned image PDFs may need OCR."
        )

    topics = extract_topics(units)
    topics = calculate_importance(topics)

    if not topics:
        raise ValueError(
            "Units were detected, but no topics were extracted. "
            "Check the syllabus PDF text."
        )

    average_importance = round(
        sum(item["importance"] for item in topics) / len(topics),
        2
    )

    return {
        "units": units,
        "topics": topics,
        "total_units": len(units),
        "total_topics": len(topics),
        "word_count": len(cleaned_text.split()),
        "average_importance": average_importance
    }
