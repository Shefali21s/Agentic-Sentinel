import re

_PHONE_RE   = re.compile(r'\b(?:\+91[\-\s]?)?[6-9]\d{9}\b')
_EMAIL_RE   = re.compile(r'\b[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}\b')
_NAME_RE    = re.compile(r'\b(?:my name is|i am|mera naam)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)', re.IGNORECASE)
_AADHAAR_RE = re.compile(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b')

def scrub(text: str) -> dict:
    flags = []
    clean = text
    if _PHONE_RE.search(clean):
        clean = _PHONE_RE.sub('[PHONE]', clean)
        flags.append('phone')
    if _EMAIL_RE.search(clean):
        clean = _EMAIL_RE.sub('[EMAIL]', clean)
        flags.append('email')
    if _AADHAAR_RE.search(clean):
        clean = _AADHAAR_RE.sub('[AADHAAR]', clean)
        flags.append('aadhaar')
    if _NAME_RE.search(clean):
        
        clean = _NAME_RE.sub(lambda m: m.group(0).replace(m.group(1), '[NAME]'), clean)
        flags.append('name')
    return {'clean_text': clean, 'pii_found': bool(flags), 'flags': flags}