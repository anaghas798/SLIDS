import re

LEGAL_REPLACEMENTS = {
    # Basic legal terms
    "hereinafter": "from now on called",
    "herein": "in this document",
    "hereof": "of this document",
    "hereunder": "under this agreement",
    "hereto": "to this agreement",
    "heretofore": "until now",
    "hereafter": "from now on",
    "herewith": "with this document",
    "whereas": "since",
    "witnesseth": "states that",
    "notwithstanding": "despite",
    "pursuant to": "following",
    "in lieu of": "instead of",
    "forthwith": "immediately",
    "shall": "must",
    "deemed": "considered",
    "indemnify": "protect and compensate",
    "terminate": "end",
    "amicably": "peacefully",
    "subsequent": "later",
    "prior to": "before",
    "in the event of": "if",
    "with respect to": "about",
    "in accordance with": "following",
    "for the purpose of": "to",
    "notwithstanding the foregoing": "despite what was said above",

    # Indian legal specific terms
    "lessor": "landlord",
    "lessee": "tenant",
    "demised premises": "rented property",
    "schedule property": "the property described below",
    "patta": "land ownership document",
    "sub-registrar": "government registration officer",
    "stamp duty": "government tax on documents",
    "encumbrance": "existing loan or claim on property",
    "conveyance": "transfer of property ownership",
    "easement": "right to use someone else's property",
    "mortgagor": "person who takes loan against property",
    "mortgagee": "bank or lender who gives loan",
    "hypothecation": "pledging asset as loan security",
    "lien": "legal claim on property for unpaid debt",
    "alienate": "transfer or sell property",
    "deponent": "person making a sworn statement",
    "affidavit": "written sworn statement",
    "notarized": "officially certified by a notary",
    "attestation": "official witnessing of signature",
    "execution": "signing of a legal document",
    "registered deed": "officially recorded legal document",
    "absolute owner": "complete and sole owner",
    "legal heirs": "family members who inherit property",
    "intestate": "dying without a will",
    "testator": "person who makes a will",
    "probate": "legal process to validate a will",
    "power of attorney": "legal permission to act for someone",
    "indemnity": "protection against financial loss",
    "arbitration": "settling dispute outside court",
    "injunction": "court order to stop an action",
    "plaint": "written complaint filed in court",
    "defendant": "person being sued in court",
    "plaintiff": "person who files a lawsuit",
    "decree": "official court decision",
    "caveat": "warning or legal notice",
    "suo motu": "on its own initiative",
    "ad valorem": "based on value",
    "bona fide": "genuine and in good faith",
    "prima facie": "at first look",
    "inter alia": "among other things",
    "mutatis mutandis": "with necessary changes",
    "force majeure": "unforeseeable circumstances beyond control",
    "lock in period": "minimum period before termination allowed",
    "tds": "tax deducted at source",
    "neft": "electronic bank transfer",
    "rtgs": "real time bank transfer",

    # Common contract terms
    "consideration": "payment or benefit exchanged",
    "breach": "violation of agreement terms",
    "indemnification": "compensation for loss or damage",
    "warranty": "guarantee about condition or quality",
    "representation": "statement of fact in a contract",
    "covenant": "formal promise or agreement",
    "liquidated damages": "pre-agreed compensation for breach",
    "governing law": "which country or state laws apply",
    "jurisdiction": "which court has authority",
    "confidentiality": "keeping information secret",
    "non disclosure": "agreement not to share information",
    "intellectual property": "ownership of creative work",
    "assignment": "transfer of rights to another party",
    "sub-letting": "renting to another person",
    "notice period": "advance warning time before ending agreement",
    "termination": "ending of the agreement",
    "renewal": "extension of the agreement",
    "amendment": "change to the agreement",
    "addendum": "addition to the agreement",
    "annexure": "attached document to the agreement",
    "schedule": "list attached to the agreement",
    "recital": "background information in agreement",
    "operative clause": "main working part of agreement",
}

def needs_simplification(clause):
    clause_lower = clause.lower()
    return any(
        re.search(r'\b' + re.escape(term) + r'\b', clause_lower)
        for term in LEGAL_REPLACEMENTS.keys()
    )

def simplify_clause(clause):
    simplified = clause
    for legal_term, simple_term in LEGAL_REPLACEMENTS.items():
        simplified = re.sub(
            r'\b' + re.escape(legal_term) + r'\b',
            simple_term,
            simplified,
            flags=re.IGNORECASE
        )
    return simplified

def simplify_clauses(clauses):
    result = []
    for clause in clauses:
        if needs_simplification(clause):
            result.append(simplify_clause(clause))
        else:
            # Leave clause exactly as is
            result.append(clause)
    return result