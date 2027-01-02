import re
from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s.,:;()/-]", " ", text)
    return text.strip()


def extract_units(text):
    pattern = re.compile(
        r"(?im)^\s*(?:UNIT|MODULE|CHAPTER)\s*[-:]?\s*"
        r"([IVXLCDM]+|\d+)\s*[-:–.]?\s*(.*?)\s*$"
    )

    matches = list(pattern.finditer(text))
    units = []

    if not matches:
        return [{
            "unit": "General Syllabus",
            "content": text.strip()
        }]

    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        heading = match.group(2).strip()
        content = text[start:end].strip()

        units.append({
            "unit": f"Unit {match.group(1)}: {heading}",
            "content": content
        })

    return units


def extract_topics(text):
    topics = []

    for line in text.splitlines():
        line = line.strip(" •-*–\t")
        if not line:
            continue

        parts = re.split(r"[;,\n]", line)

        for part in parts:
            part = part.strip()
            if len(part.split()) >= 2 and len(part) < 120:
                topics.append(part)

    if not topics:
        topics = [
            sentence.strip()
            for sentence in re.split(r"[.!?]", text)
            if len(sentence.split()) >= 3
        ]

    return list(dict.fromkeys(topics))


def analyze_syllabus(text):
    text = clean_text(text)

    units = extract_units(text)
    all_topics = []

    for unit in units:
        topics = extract_topics(unit["content"])

        for topic in topics:
            all_topics.append({
                "unit": unit["unit"],
                "topic": topic
            })

    topic_texts = [item["topic"] for item in all_topics]

    if topic_texts:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        try:
            matrix = vectorizer.fit_transform(topic_texts)
            scores = np.asarray(matrix.sum(axis=1)).ravel()

            maximum = scores.max() if scores.size else 0

            if maximum > 0:
                scores = scores / maximum * 100

        except ValueError:
            scores = np.ones(len(topic_texts)) * 50
    else:
        scores = []

    topics_result = []

    for item, score in zip(all_topics, scores):
        topics_result.append({
            "unit": item["unit"],
            "topic": item["topic"],
            "importance": round(float(score), 2)
        })

    topics_result.sort(
        key=lambda x: x["importance"],
        reverse=True
    )

    return {
        "units": units,
        "topics": topics_result,
        "total_units": len(units),
        "total_topics": len(topics_result),
        "word_count": len(text.split()),
        "average_importance": (
            round(
                sum(x["importance"] for x in topics_result)
                / len(topics_result),
                2
            )
            if topics_result else 0
        )
    }
