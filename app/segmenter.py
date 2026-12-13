import re
import spacy

nlp = spacy.load("en_core_web_sm")

def segment_clauses(text):
    # Clean up the text first
    text = clean_text(text)

    # Try numbered clause pattern first
    clauses = extract_numbered_clauses(text)

    # Fallback to sentence splitting
    if len(clauses) <= 1:
        clauses = extract_sentences(text)

    # Filter out junk
    clauses = filter_clauses(clauses)

    return clauses


def clean_text(text):
    # Remove excessive whitespace
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r' +', ' ', text)

    # Remove page numbers
    text = re.sub(r'\bPage\s+\d+\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\b\d+\s*/\s*\d+\b', '', text)

    # Remove standalone numbers
    text = re.sub(r'^\s*\d{1,2}\.\s*$', '', text, flags=re.MULTILINE)

    # Remove common header/footer patterns
    text = re.sub(r'VELS\s+GLOBAL\s+SCHOOL.*?\n', '', text, flags=re.IGNORECASE)
    text = re.sub(r'For\s+VAELS.*?\n', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Correspondent.*?\n', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Document\s+No.*?\n', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Contains.*?\n', '', text, flags=re.IGNORECASE)
    text = re.sub(r'Registering\s+Officer.*?\n', '', text, flags=re.IGNORECASE)

    return text.strip()


def extract_numbered_clauses(text):
    # Add line breaks before Clause markers if missing
    # This fixes OCR output where all clauses are on one line
    text = re.sub(
        r'(?<=[.!?-])\s+(Clause\s+\d+)',
        r'\n\1',
        text,
        flags=re.IGNORECASE
    )
    text = re.sub(
        r'(Clause\s+\d+[\.\:])',
        r'\n\1',
        text,
        flags=re.IGNORECASE
    )
    text = re.sub(
        r'(Section\s+\d+[\.\:])',
        r'\n\1',
        text,
        flags=re.IGNORECASE
    )

    # Match patterns like "1.", "2.", "Clause 1", "Section 1"
    pattern = r'(?:^|\n)\s*(?:clause\s+\d+[\.\:]?|section\s+\d+[\.\:]?|\d+[\.\)])\s+'

    parts = re.split(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    markers = re.findall(pattern, text, flags=re.IGNORECASE | re.MULTILINE)

    clauses = []
    for i, part in enumerate(parts[1:]):
        marker = markers[i].strip() if i < len(markers) else f"Clause {i+1}"
        full_clause = f"{marker} {part.strip()}"
        clauses.append(full_clause)

    return clauses


def extract_sentences(text):
    doc = nlp(text)
    sentences = []
    current = ""

    for sent in doc.sents:
        sent_text = sent.text.strip()
        if len(current) + len(sent_text) < 100:
            current += " " + sent_text
        else:
            if current.strip():
                sentences.append(current.strip())
            current = sent_text

    if current.strip():
        sentences.append(current.strip())

    return sentences


def filter_clauses(clauses):
    filtered = []
    for clause in clauses:
        clause = clause.strip()

        # Skip if too short
        if len(clause) < 30:
            continue

        # Skip if just numbers or symbols
        if re.match(r'^[\d\s\.\,\-\/]+$', clause):
            continue

        # Skip signature blocks
        skip_keywords = [
            'correspondent', 'principal', 'registering officer',
            'authorised signatory', 'chairman', 'document no',
            'contains', 'sheets', 'drafted by', 'witnesses',
            'vels global', 'vaels rb', 'for vaels'
        ]
        if any(kw in clause.lower() for kw in skip_keywords):
            continue

        # Skip if too many special characters
        special_chars = len(re.findall(
            r'[^a-zA-Z0-9\s\.\,\-\/\(\)\'\"]', clause
        ))
        if special_chars > len(clause) * 0.3:
            continue

        filtered.append(clause)

    return filtered