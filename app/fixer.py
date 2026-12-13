def suggest_fixes(conflicts):
    for conflict in conflicts:
        text_a = conflict['text_a'].lower()
        text_b = conflict['text_b'].lower()
        clause_a = conflict['clause_a']
        clause_b = conflict['clause_b']

        fix = generate_smart_fix(text_a, text_b, clause_a, clause_b)
        conflict['fix'] = fix

    return conflicts


def generate_smart_fix(text_a, text_b, clause_a, clause_b):

    # Payment related conflict
    if any(word in text_a or word in text_b for word in
           ['payment', 'rent', 'salary', 'fee', 'pay']):
        return (
            f"{clause_a} and {clause_b} both mention payment terms "
            f"but with different conditions. Consolidate both into a "
            f"single payment clause that clearly states the amount, "
            f"due date, and mode of payment to avoid confusion."
        )

    # Termination related conflict
    if any(word in text_a or word in text_b for word in
           ['terminat', 'cancel', 'end', 'expir']):
        return (
            f"{clause_a} and {clause_b} have conflicting termination "
            f"conditions. Rewrite {clause_b} to clearly state — "
            f"'Termination is subject to the conditions outlined in "
            f"{clause_a}. Both parties must agree on a single "
            f"termination procedure to avoid disputes."
        )

    # Subletting related conflict
    if any(word in text_a or word in text_b for word in
           ['sublet', 'sub-let', 'sublease', 'assign']):
        return (
            f"{clause_a} and {clause_b} contradict each other on "
            f"subletting rights. Rewrite to clearly state whether "
            f"subletting is allowed or not — and if allowed, under "
            f"what specific conditions and with whose written consent."
        )

    # Inspection related conflict
    if any(word in text_a or word in text_b for word in
           ['inspect', 'visit', 'access', 'enter']):
        return (
            f"{clause_a} and {clause_b} have conflicting access or "
            f"inspection rights. Rewrite to clearly define — who can "
            f"inspect, how much advance notice is required, and at "
            f"what times inspection is permitted."
        )

    # Repair and maintenance conflict
    if any(word in text_a or word in text_b for word in
           ['repair', 'maintenance', 'upkeep', 'renovate']):
        return (
            f"{clause_a} and {clause_b} conflict on maintenance "
            f"responsibilities. Rewrite to clearly divide — which "
            f"repairs are the Lessor's responsibility and which are "
            f"the Lessee's responsibility with a clear cost threshold."
        )

    # Notice period conflict
    if any(word in text_a or word in text_b for word in
           ['notice', 'inform', 'notify', 'prior']):
        return (
            f"{clause_a} and {clause_b} have conflicting notice "
            f"period requirements. Standardize to a single notice "
            f"period — clearly stating the number of days, mode of "
            f"communication, and to whom notice must be given."
        )

    # Liability conflict
    if any(word in text_a or word in text_b for word in
           ['liable', 'liability', 'responsible', 'indemnif']):
        return (
            f"{clause_a} and {clause_b} conflict on liability. "
            f"Rewrite to clearly define each party's liability limits "
            f"and add an indemnification clause specifying who "
            f"compensates whom in case of loss or damage."
        )

    # Confidentiality conflict
    if any(word in text_a or word in text_b for word in
           ['confidential', 'disclose', 'secret', 'proprietary']):
        return (
            f"{clause_a} and {clause_b} have conflicting "
            f"confidentiality terms. Consolidate into one clear NDA "
            f"clause specifying exactly what information is "
            f"confidential, for how long, and what exceptions apply."
        )

    # Generic smart fix as fallback
    return (
        f"{clause_a} and {clause_b} appear to contradict each other. "
        f"Review both clauses carefully and rewrite {clause_b} to "
        f"add a specific exception — 'This clause applies except "
        f"where {clause_a} provides otherwise.' Consider consulting "
        f"a legal professional to resolve this conflict properly."
    )