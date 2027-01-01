import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_units(text):

    pattern = (
        r"(?i)\b(?:unit|module|chapter)\s*"
        r"(?:[-:]?\s*)?(?:[IVX]+|\d+)\b"
    )

    matches = list(re.finditer(pattern, text))

    if not matches:
        return {"Complete Syllabus": text}

    units = {}

    for i, match in enumerate(matches):

        start = match.start()

        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        name = match.group().strip()
        content = text[start:end].strip()

        if len(content) > 30:
            units[name] = content

    return units or {"Complete Syllabus": text}


def extract_keywords(text, limit=30):

    text = clean_text(text)

    if len(text.split()) < 3:
        return []

    try:

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=200
        )

        matrix = vectorizer.fit_transform([text])

        scores = matrix.toarray()[0]

        words = vectorizer.get_feature_names_out()

        ranked = sorted(
            zip(words, scores),
            key=lambda x: x[1],
            reverse=True
        )

        return [
            word for word, score in ranked[:limit]
        ]

    except ValueError:
        return []


def split_sentences(text):

    sentences = re.split(
        r"(?<=[.!?])\s+|(?<=;)\s+",
        clean_text(text)
    )

    return [
        s.strip()
        for s in sentences
        if len(s.split()) >= 5
    ]


def analyze_syllabus(text):

    text = clean_text(text)

    units = extract_units(text)

    results = []

    for unit_name, content in units.items():

        keywords = extract_keywords(content, 30)

        sentences = split_sentences(content)

        counts = Counter(
            word.lower()
            for word in re.findall(
                r"\b[a-zA-Z]{3,}\b",
                content
            )
        )

        total_words = max(
            len(content.split()), 1
        )

        for keyword in keywords:

            keyword_words = keyword.lower().split()

            frequency = sum(
                counts.get(word, 0)
                for word in keyword_words
            )

            frequency_score = min(
                frequency / total_words * 1000,
                100
            )

            relevance = sum(
                1 for sentence in sentences
                if all(
                    word in sentence.lower()
                    for word in keyword_words
                )
            )

            relevance_score = min(
                relevance * 10,
                100
            )

            importance = (
                frequency_score * 0.45
                + relevance_score * 0.55
            )

            results.append({
                "unit": unit_name,
                "topic": keyword.title(),
                "frequency": frequency,
                "importance": round(
                    min(importance, 100), 2
                ),
                "content": content[:1500]
            })

    results.sort(
        key=lambda x: x["importance"],
        reverse=True
    )

    return {
        "units": units,
        "topics": results,
        "total_words": len(text.split()),
        "total_units": len(units),
        "total_topics": len(results)
    }
