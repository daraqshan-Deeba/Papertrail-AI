RULES = {
    "Aadhaar card": ("aadhaar", "uidai", "unique identification authority"),
    "PAN card": ("permanent account number", "income tax department", "pan card"),
    "Income certificate": ("income certificate", "annual income", "family income"),
    "Caste certificate": ("caste certificate", "scheduled caste", "scheduled tribe", "other backward class"),
    "Residence certificate": ("residence certificate", "domicile", "proof of residence"),
    "Birth certificate": ("birth certificate", "date of birth", "place of birth"),
    "Educational certificate": ("marksheet", "school certificate", "university", "educational certificate"),
    "Bank passbook": ("passbook", "account number", "ifsc", "bank of"),
    "Government letter / notice": ("government of", "department notice", "notice is hereby", "official memorandum", "government order"),
    "Scheme guidelines / circular": ("scheme guidelines", "guidelines for", "government circular", "circular no", "notification no"),
    "Application form": ("application form", "applicant's signature", "applicant signature", "form no", "application number"),
}


def classify_document(text: str) -> str:
    normalized = text.casefold()
    scores = {name: sum(term in normalized for term in terms) for name, terms in RULES.items()}
    best = max(scores, key=scores.get) if scores else "Other"
    return best if scores.get(best, 0) else "Other"
