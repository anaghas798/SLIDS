def detect_missing(clauses):
    full_text = " ".join(clauses).lower()

    # Critical clauses — must have in every legal document
    critical_clauses = {
        "Payment Terms": [
            "payment", "salary", "rent", "fee",
            "compensation", "remuneration", "wages",
            "tds", "neft", "rtgs", "consideration"
        ],
        "Termination Clause": [
            "terminat", "end of agreement", "expiry",
            "cancel", "rescind", "discontinue"
        ],
        "Dispute Resolution": [
            "dispute", "arbitration", "mediation",
            "court", "litigation", "legal proceedings",
            "settlement", "conciliation"
        ],
        "Governing Law Clause": [
            "governing law", "jurisdiction", "applicable law",
            "courts of", "subject to law", "legal jurisdiction"
        ],
        "Liability Clause": [
            "liability", "indemnif", "damages",
            "compensation", "responsible for loss",
            "financial liability"
        ],
    }

    # Optional clauses — good to have but not mandatory
    optional_clauses = {
        "Notice Period": [
            "notice period", "days notice", "months notice",
            "prior notice", "advance notice",
            "written notice", "before vacating",
            "before termination"
        ],
        "Confidentiality Clause": [
            "confidential", "non-disclosure", "nda",
            "proprietary", "trade secret", "sensitive information"
        ],
        "Force Majeure Clause": [
            "force majeure", "act of god", "unforeseen",
            "natural disaster", "epidemic", "pandemic",
            "flood", "earthquake", "war", "strike"
        ],
        "Renewal Clause": [
            "renewal", "renew", "extension",
            "extend the agreement", "continuation"
        ],
        "Amendment Clause": [
            "amendment", "modify", "change to agreement",
            "variation", "alteration of terms"
        ],
        "Penalty Clause": [
            "penalty", "late fee", "fine",
            "interest on delay", "penal", "surcharge"
        ],
        "Maintenance Clause": [
            "maintenance", "repair", "upkeep",
            "structural repair", "renovation"
        ],
    }

    missing = []

    # Check critical clauses
    for clause_name, keywords in critical_clauses.items():
        found = any(keyword in full_text for keyword in keywords)
        if not found:
            missing.append({
                'name': clause_name,
                'message': f"{clause_name} — No clause found covering this topic",
                'severity': 'critical'
            })

    # Check optional clauses
    for clause_name, keywords in optional_clauses.items():
        found = any(keyword in full_text for keyword in keywords)
        if not found:
            missing.append({
                'name': clause_name,
                'message': f"{clause_name} — Recommended but not found",
                'severity': 'optional'
            })

    return missing