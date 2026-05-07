CRITICAL_SYMPTOMS = {
    'difficulty breathing','breathing difficulty','shortness of breath',
    'chest pain','anaphylaxis','seizure','unconscious',
    'liver failure','kidney failure',
}

SEVERITY_SCORE = {'severe': 0.80, 'moderate': 0.55, 'mild': 0.20, None: 0.10}

_NEGATIVE_KW = [
    'pain','rash','itch','vomit','nausea','dizziness','dizzy','breathing',
    'breath','swelling','fever','reaction','allerg','hospital','doctor',
    'serious','severe','difficulty','takleef','chakkar','dangerous','stopped',
]

_classifier = None

def _get_classifier():
    global _classifier
    if _classifier is None:
        try:
            from transformers import pipeline as hf
            _classifier = hf('text-classification',
                model='distilbert-base-uncased-finetuned-sst-2-english', top_k=None)
        except Exception:
            _classifier = 'unavailable'
    return _classifier

def _keyword_score(text):
    lower = text.lower()
    hits = sum(1 for kw in _NEGATIVE_KW if kw in lower)
    if hits == 0: return 0.10
    return round(min(0.10 + hits * 0.20, 0.92), 4)

def _ai_score(text):
    clf = _get_classifier()
    if clf == 'unavailable' or not text.strip():
        return _keyword_score(text)
    try:
        results = clf(text[:512])[0]
        for r in results:
            if r['label'] == 'NEGATIVE':
                return round(r['score'], 4)
        return _keyword_score(text)
    except Exception:
        return _keyword_score(text)

def _rule_score(symptoms, severity):
    symptom_set = set(s.lower() for s in symptoms)
    critical    = bool(symptom_set & CRITICAL_SYMPTOMS)
    base        = SEVERITY_SCORE.get(severity, 0.10)
    if critical: base = max(base, 0.80)
    extra = min(len(symptoms) * 0.05, 0.15)
    return round(min(base + extra, 1.0), 4), critical

def process(text, symptoms, severity):
    rule_sc, critical = _rule_score(symptoms, severity)
    ai_sc             = _ai_score(text)
    blended           = round(rule_sc * 0.6 + ai_sc * 0.4, 4)
    confidence        = round(1.0 - abs(rule_sc - ai_sc), 4)
    return {
        'safety_score': blended, 'rule_score': rule_sc,
        'ai_score': ai_sc, 'critical_triggered': critical,
        'confidence': confidence,
    }