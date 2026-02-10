"""NLP pre-filtering to identify sentences likely containing normative rules."""

import re

NORMATIVE_KEYWORDS = [
    # Modal verbs
    "muss", "müssen", "darf", "dürfen", "soll", "sollte", "sollten",
    # Quantifiers
    "mindestens", "höchstens", "maximal", "minimal", "wenigstens",
    # Comparisons
    "größer", "kleiner", "nicht mehr als", "nicht weniger als",
    "nicht stärker als", "nicht schwächer als",
    "nicht überschreiten", "nicht unterschreiten",
    # Requirement indicators
    "erforderlich", "notwendig", "vorzusehen", "einzuhalten",
    "betragen", "aufweisen", "besitzen",
]

MEASUREMENT_PATTERN = re.compile(
    r"\d+[,.]?\d*\s*(m|cm|mm|%|°|Grad|kg|kN|lx|dB)(?!\w)",
    re.IGNORECASE
)

HEADING_PATTERN = re.compile(r"^\*{0,2}\d+(\.\d+)*\*{0,2}\s*\*{0,2}(.+?)\*{0,2}$")


def contains_normative_keywords(text: str) -> bool:
    """Check if text contains any normative keywords."""
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in NORMATIVE_KEYWORDS)


def contains_measurement(text: str) -> bool:
    """Check if text contains a measurement pattern."""
    return bool(MEASUREMENT_PATTERN.search(text))


def extract_heading(text: str) -> str | None:
    """Extract heading text if this is a heading paragraph."""
    # Remove markdown bold markers for matching
    clean = text.replace("**", "").strip()
    match = HEADING_PATTERN.match(clean)
    if match:
        return match.group(2).strip()
    return None


def filter_normative_sentences(markdown_text: str) -> list[str]:
    """
    Filter markdown text to extract sentences likely containing normative rules.
    Includes section context for paragraphs that reference previous content.

    Args:
        markdown_text: Markdown text from PDF.

    Returns:
        List of sentences that likely contain normative requirements.
    """
    paragraphs = re.split(r"\n\s*\n", markdown_text)

    candidates = []
    current_heading = None

    for para in paragraphs:
        clean_para = para.strip()
        if not clean_para:
            continue

        # Check if this is a heading and track it
        heading = extract_heading(clean_para)
        if heading:
            current_heading = heading
            continue

        # Check if paragraph contains normative content
        if contains_normative_keywords(clean_para) and contains_measurement(clean_para):
            # Always add section context if available
            if current_heading:
                contextual_para = f"[Kontext: {current_heading}] {clean_para}"
                candidates.append(contextual_para)
            else:
                candidates.append(clean_para)

    return candidates
