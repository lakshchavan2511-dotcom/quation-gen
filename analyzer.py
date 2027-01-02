import re
from sklearn.feature_extraction.text import TfidfVectorizer


ROMAN_TO_INT = {
    "I": 1,
    "II": 2,
    "III": 3,
    "IV": 4,
    "V": 5,
    "VI": 6,
    "VII": 7,
    "VIII": 8,
    "IX": 9,
    "X": 10,
}


def clean_text(text):
    """Clean extracted syllabus text without removing line structure."""
    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\u2022", "\n")
    text = text.replace("\xa0", " ")

    cleaned_lines = []

    for line in text.split("\n"):
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def get_unit_number(value):
    """Convert Roman or Arabic unit labels into an integer."""
    value = value.strip().upper()

    if value.isdigit():
        return int(value)

    return ROMAN_TO_INT.get(value)


def extract_units(text):
    """Extract syllabus units and normalize their names."""
    text = clean_text(text)

    heading_pattern = re.compile(
        r"^\s*(?:UNIT|MODULE|CHAPTER)\s+"
        r"(X|IX|VIII|VII|VI|V|IV|III|II|I|\d+)"
        r"\s*[-:.)]?\s*(.*?)\s*$",
        re.IGNORECASE
    )

    units = []
    current_unit = None

    for line in text.split("\n"):
        match = heading_pattern.match(line)

        if match:
            number = get_unit_number(match.group(1))
            title = match.group(2).strip(" :-.")

            if number is not None:
                current_unit = {
                    "unit_number": number,
                    "unit": f"Unit {number}",
                    "title": title or f"Unit {number}",
                    "content": []
                }
                units.append(current_unit)
            continue

        if current_unit:
            current_unit["content"].append(line)

    for unit in units:
        unit["content"] = "\n".join(unit["content"])

    return units


def extract_topics(units):
    """Extract topic lines from each unit."""
    topics = []

    for unit in units:
        content = unit.get("content", "")

        for line in content.split("\n"):
            line = line.strip()

            if not line:
                continue

            # Remove common bullet and numbering formats.
            line = re.sub(
                r"^(?:[-*•▪◦]|\d+[.)])\s*",
                "",
                line
            ).strip()

            if not line:
                continue

            # Ignore examination-pattern and administrative lines.
            if re.match(
                r"^(examination pattern|total marks|duration)\s*:",
                line,
                re.IGNORECASE
            ):
                continue

            # Split semicolon-separated topic lists.
            parts = [part.strip() for part in line.split(";")]

            for topic in parts:
                topic = re.sub(r"\s+", " ", topic).strip(" ,:-.")

                if len(topic) >= 3:
                    topics.append({
                        "unit": unit["unit"],
                        "unit_number": unit["unit_number"],
                        "topic": topic
                    })

    return topics


def calculate_importance(topics):
    """Calculate relative topic importance using TF-IDF."""
    if not topics:
        return []

    topic_names = [item["topic"] for item in topics]

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            token_pattern=r"(?u)\b\w+\b"
        )

        matrix = vectorizer.fit_transform(topic_names)
        scores = matrix.sum(axis=1).A1

    except ValueError:
        scores = [1.0] * len(topics)

    maximum = max(scores) if len(scores) else 0

    results = []

    for item, score in zip(topics, scores):
        importance = (
            round((float(score) / maximum) * 100, 2)
            if maximum > 0 else 0
        )

        results.append({
            **item,
            "importance": importance
        })

    return results


def analyze_syllabus(text):
    """Run complete syllabus analysis."""
    cleaned = clean_text(text)

    if not cleaned:
        raise ValueError(
            "No readable text found. Please upload a text-based PDF."
        )

    units = extract_units(cleaned)

    if not units:
        raise ValueError(
            "No units detected. Use headings such as UNIT I, UNIT II, etc."
        )

    topics = extract_topics(units)

    if not topics:
        raise ValueError(
            "Units were detected, but no topics were found inside them."
        )

    analyzed_topics = calculate_importance(topics)

    average_importance = round(
        sum(item["importance"] for item in analyzed_topics)
        / len(analyzed_topics),
        2
    )

    return {
        "units": units,
        "topics": analyzed_topics,
        "total_units": len(units),
        "total_topics": len(analyzed_topics),
        "word_count": len(cleaned.split()),
        "average_importance": average_importance
    }
