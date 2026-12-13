import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import os
import re
import requests
from dotenv import load_dotenv
from spellchecker import SpellChecker

load_dotenv()

pytesseract.pytesseract.tesseract_cmd = \
    r'C:\Program Files\Tesseract-OCR\tesseract.exe'

OCR_SPACE_KEY = os.getenv('OCR_SPACE_API_KEY', '')
spell = SpellChecker()

# Legal words — never auto correct these
LEGAL_WORDS = {
    'clause', 'tenant', 'lessor', 'lessee', 'sublet',
    'terminate', 'notice', 'rent', 'property', 'party',
    'agreement', 'lease', 'landlord', 'payment', 'monthly',
    'rs', 'per', 'shall', 'cannot', 'either', 'without',
    'herein', 'hereof', 'hereunder', 'pursuant', 'whereas',
    'notwithstanding', 'indemnify', 'arbitration',
    'jurisdiction', 'confidential', 'termination',
    'renewal', 'amendment', 'mortgagor', 'mortgagee',
    'patta', 'neft', 'rtgs', 'tds', 'demised', 'premises',
    'thereof', 'therein', 'hereby', 'hereto', 'heretofore',
    'hereafter', 'witnesseth', 'aforesaid', 'aforementioned',
    'abovementioned', 'execute', 'execution', 'deed',
    'conveyance', 'mortgage', 'hypothecation', 'lien',
    'encumbrance', 'covenant', 'indemnity', 'liable',
    'liability', 'penalty', 'arbitral', 'tribunal',
    'plaintiff', 'defendant', 'injunction', 'decree',
    'registrar', 'notarized', 'attestation', 'affidavit',
    'deponent', 'sublease', 'subletting', 'vacate',
    'evict', 'forfeiture', 'compensation', 'damages',
    'consideration', 'breach', 'rescind', 'rescission',
    'annul', 'void', 'voidable', 'enforceable',
    'unenforceable', 'assignment', 'assignee', 'assignor',
    'nominee', 'beneficiary', 'testator', 'intestate',
    'probate', 'executor', 'administrator', 'guardian',
    'ward', 'minor', 'majority', 'competent', 'capacity',
    'ownership', 'possession', 'transfer', 'registered',
    'stamp', 'duty', 'witness', 'sign', 'signed',
    'signature', 'contract', 'obligation', 'rights',
    'parties', 'section', 'article', 'schedule',
    'annexure', 'appendix', 'between', 'undersigned',
    'covenant', 'penalty', 'forfeiture', 'breach',
    'assignment', 'subletting', 'herby', 'thereof',
    'thereon', 'thereunder', 'therefor', 'therefrom',
}

# Legal keywords to detect if image is a legal document
LEGAL_KEYWORDS = [
    'clause', 'agreement', 'contract', 'lease', 'deed',
    'tenant', 'landlord', 'lessor', 'lessee', 'party',
    'parties', 'rent', 'payment', 'terminate', 'termination',
    'notice', 'property', 'premises', 'shall', 'hereby',
    'herein', 'whereas', 'signed', 'witness', 'stamp',
    'registered', 'legal', 'law', 'court', 'liability',
    'arbitration', 'dispute', 'compensation', 'damages',
    'mortgage', 'loan', 'ownership', 'transfer', 'rights',
    'obligation', 'condition', 'terms', 'section',
    'article', 'schedule', 'annexure', 'appendix',
    'between', 'undersigned', 'executor', 'beneficiary',
    'covenant', 'indemnity', 'penalty', 'forfeiture',
    'breach', 'consideration', 'assignment', 'subletting',
    'sign', 'signature', 'execute', 'execution',
    'lump sum', 'monthly', 'annual', 'renewal',
    'amendment', 'void', 'enforceable', 'jurisdiction',
]

# Common OCR misreads and corrections
OCR_FIXES = {
    'aause': 'clause',
    'clouse': 'clause',
    'claise': 'clause',
    'claus': 'clause',
    'cluase': 'clause',
    'cleuse': 'clause',
    'tennant': 'tenant',
    'tenent': 'tenant',
    'teanant': 'tenant',
    'landiord': 'landlord',
    'iandlord': 'landlord',
    'landord': 'landlord',
    'propety': 'property',
    'proprty': 'property',
    'agrement': 'agreement',
    'agreemnt': 'agreement',
    'termnate': 'terminate',
    'terrninate': 'terminate',
    'withoutt': 'without',
    'wihtout': 'without',
    'subiet': 'sublet',
    'subiett': 'sublet',
    'shal': 'shall',
    'shali': 'shall',
    'canot': 'cannot',
    'cannott': 'cannot',
    'etiher': 'either',
    'eitherr': 'either',
    'perty': 'party',
    'pariy': 'party',
    'remt': 'rent',
    'rerit': 'rent',
    'montth': 'month',
    'monht': 'month',
    'paymnt': 'payment',
    'paymet': 'payment',
    'noitce': 'notice',
    'notiice': 'notice',
    'proeprty': 'property',
    'prioperty': 'property',
    'lanlord': 'landlord',
    'tennat': 'tenant',
    'paied': 'paid',
    'recieve': 'receive',
    'recieved': 'received',
    'aggreed': 'agreed',
    'writen': 'written',
    'writtten': 'written',
    'writting': 'writing',
    'signd': 'signed',
    'contarct': 'contract',
    'conract': 'contract',
    'caluse': 'clause',
    'clauase': 'clause',
}



# CHECK 1 — Does image have enough readable text?


def has_sufficient_text(text):
    if not text or not text.strip():
        return False

    clean = text.strip()

    # Must have at least 30 characters
    if len(clean) < 30:
        return False

    # Must have at least 6 words
    words = [w for w in clean.split() if len(w) > 1]
    if len(words) < 6:
        return False

    # Must have enough alphabetic characters (at least 40%)
    alpha = len(re.findall(r'[a-zA-Z]', clean))
    if alpha < len(clean) * 0.4:
        return False

    return True



# CHECK 2 — Is this a legal document?


def is_legal_document(text):
    text_lower = text.lower()

    # Count legal keyword matches
    matches = sum(
        1 for keyword in LEGAL_KEYWORDS
        if re.search(r'\b' + re.escape(keyword) + r'\b',
                     text_lower)
    )

    # Need at least 3 legal keyword matches
    return matches >= 3


# ================================================
# MAIN EXTRACTION
# ================================================

def extract_from_image(filepath):
    try:
        print("=" * 50)
        print("Starting OCR extraction...")

        # Get raw text from OCR
        raw_text = ""
        if OCR_SPACE_KEY:
            print("Trying OCR.space API...")
            raw_text = extract_with_ocrspace(filepath)
            if not raw_text or len(raw_text.strip()) < 10:
                print("OCR.space empty — trying Tesseract...")
                raw_text = extract_with_tesseract_raw(filepath)
        else:
            raw_text = extract_with_tesseract_raw(filepath)

        print("RAW TEXT:", raw_text[:200] if raw_text else "EMPTY")

        # CHECK 1 — Is there enough text?
        if not has_sufficient_text(raw_text):
            print("REJECTED — Not enough text in image")
            return "ERROR_NO_TEXT"

        # Clean the text
        cleaned = clean_ocr_text(raw_text)

        # CHECK 2 — Is it legal related?
        if not is_legal_document(cleaned):
            print("REJECTED — Not a legal document")
            return "ERROR_NOT_LEGAL"

        print("ACCEPTED — Legal document!")
        print("CLEANED:", cleaned[:200])
        print("=" * 50)
        return cleaned

    except Exception as e:
        print(f"OCR Error: {e}")
        return "ERROR_NO_TEXT"


def extract_with_ocrspace(filepath):
    try:
        url = 'https://api.ocr.space/parse/image'
        with open(filepath, 'rb') as f:
            response = requests.post(
                url,
                files={'file': f},
                data={
                    'apikey': OCR_SPACE_KEY,
                    'language': 'eng',
                    'isOverlayRequired': False,
                    'detectOrientation': True,
                    'isCreateSearchablePdf': False,
                    'isSearchablePdfHideTextLayer': False,
                    'scale': True,
                    'isTable': False,
                    'OCREngine': 2
                }
            )
        result = response.json()
        if result.get('IsErroredOnProcessing'):
            print("OCR.space error:", result.get('ErrorMessage'))
            return ""
        if 'ParsedResults' in result and result['ParsedResults']:
            return result['ParsedResults'][0].get('ParsedText', '')
        return ""
    except Exception as e:
        print(f"OCR.space error: {e}")
        return ""


def extract_with_tesseract_raw(filepath):
    try:
        image = Image.open(filepath)
        if image.mode not in ['RGB', 'L']:
            image = image.convert('RGB')
        image = preprocess_image(image)
        custom_config = r'--oem 3 --psm 6'
        return pytesseract.image_to_string(
            image, config=custom_config
        )
    except Exception as e:
        print(f"Tesseract error: {e}")
        return ""


# Keep old name for backward compatibility
def extract_with_tesseract(filepath):
    text = extract_with_tesseract_raw(filepath)
    return clean_ocr_text(text)


def preprocess_image(image):
    try:
        width, height = image.size
        left = int(width * 0.02)
        top = int(height * 0.02)
        right = int(width * 0.98)
        bottom = int(height * 0.98)
        image = image.crop((left, top, right, bottom))
        image = image.convert('L')

        import numpy as np
        img_array = np.array(image)
        img_min = img_array.min()
        img_max = img_array.max()
        if img_max > img_min:
            img_array = ((img_array - img_min) /
                        (img_max - img_min) * 255).astype(np.uint8)
        threshold = 140
        img_array = np.where(
            img_array > threshold, 255, 0
        ).astype(np.uint8)
        image = Image.fromarray(img_array)
        image = image.resize(
            (width * 2, height * 2), Image.LANCZOS
        )
        return image
    except Exception as e:
        print(f"Preprocessing error: {e}")
        return image


def apply_ocr_fixes(text):
    words = text.split()
    fixed = []
    for word in words:
        clean = re.sub(r'[^a-zA-Z]', '', word).lower()
        if clean in OCR_FIXES:
            correction = OCR_FIXES[clean]
            if word and word[0].isupper():
                correction = correction.capitalize()
            fixed.append(correction)
        else:
            fixed.append(word)
    return ' '.join(fixed)


def fix_spelling(text):
    words = text.split()
    corrected = []

    for word in words:
        clean = re.sub(r'[^a-zA-Z]', '', word).lower()

        # Skip short, numeric, or legal words
        if (len(clean) < 4 or
                clean in LEGAL_WORDS or
                not clean.isalpha()):
            corrected.append(word)
            continue

        # Only fix if word is unknown
        if clean in spell.unknown([clean]):
            correction = spell.correction(clean)

            # Only apply if correction is very close in length
            # and different from original
            if (correction and
                    correction != clean and
                    abs(len(correction) - len(clean)) <= 1):
                if word and word[0].isupper():
                    correction = correction.capitalize()
                corrected.append(correction)
            else:
                # Keep original if correction seems wrong
                corrected.append(word)
        else:
            corrected.append(word)

    return ' '.join(corrected)


def clean_ocr_text(text):
    # Fix spacing issues
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    text = re.sub(r'\.([A-Za-z])', r'. \1', text)
    text = re.sub(r':([A-Za-z])', r': \1', text)
    text = re.sub(r'(\d)([A-Za-z])', r'\1 \2', text)
    text = re.sub(r'([A-Za-z])(\d)', r'\1 \2', text)

    # Fix Clause misreads
    text = re.sub(r'[Cc]lause\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Cc]ause\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Cc]laus[ce]\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Cc]louse\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Cc]lainse\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Aa]ause\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Cc]aluse\s*(\d)', r'Clause \1', text)
    text = re.sub(r'[Cc]luase\s*(\d)', r'Clause \1', text)

    # Remove excessive whitespace
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)

    # Remove garbage characters
    text = re.sub(r'[|}{~`@#$%^&*_=<>\\]', '', text)

    # Filter bad lines
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if len(line) < 4:
            continue
        letter_count = len(re.findall(r'[a-zA-Z]', line))
        if letter_count < len(line) * 0.3:
            continue
        cleaned_lines.append(line)

    text = '\n'.join(cleaned_lines)

    # Apply OCR fixes first
    text = apply_ocr_fixes(text)

    # Then spell check conservatively
    text = fix_spelling(text)

    return text


def get_confidence_score(filepath):
    try:
        if OCR_SPACE_KEY:
            text = extract_with_ocrspace(filepath)
            if text and len(text.strip()) > 20:
                return 85.0

        image = Image.open(filepath)
        if image.mode not in ['RGB', 'L']:
            image = image.convert('RGB')
        image = preprocess_image(image)
        data = pytesseract.image_to_data(
            image,
            output_type=pytesseract.Output.DICT
        )
        confidences = [
            int(conf) for conf in data['conf']
            if str(conf) != '-1' and int(conf) > 0
        ]
        if confidences:
            return round(sum(confidences) / len(confidences), 1)
        return 0

    except Exception as e:
        print(f"Confidence check error: {e}")
        return 0