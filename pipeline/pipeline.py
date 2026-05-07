import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from pipeline import privacy, translator, normalizer, extractor, detector, validator

def run_pipeline(raw_post):
    text  = raw_post.get('content', '')
    trail = []

    priv = privacy.scrub(text)
    text = priv['clean_text']
    trail.append({'step': 1, 'name': 'Privacy',
        'detail': f"PII removed: {priv['flags']}" if priv['pii_found'] else 'No PII detected'})

    trans = translator.process(text)
    text  = trans['translated_text']
    trail.append({'step': 2, 'name': 'Translate',
        'detail': f"Translated from {trans['detected_language']}: \"{text}\""
                  if trans['was_translated'] else 'Already in English'})

    norm = normalizer.process(text)
    text = norm['normalised_text']
    trail.append({'step': 3, 'name': 'Normalise',
        'detail': f"Brand '{norm['brand_found']}' → Generic '{norm['drug_found']}'"
                  if norm['drug_found'] else 'No brand name detected'})

    ext = extractor.process(text)
    trail.append({'step': 4, 'name': 'Extract',
        'detail': f"Drug: {ext['drug']} | Symptoms: {ext['symptoms']} | Severity: {ext['severity']}"})

    det = detector.process(text, ext['symptoms'], ext['severity'])
    trail.append({'step': 5, 'name': 'Score',
        'detail': f"Rule: {det['rule_score']} | AI: {det['ai_score']} | Final: {det['safety_score']}"})

    val = validator.process(ext['drug'], det['safety_score'])
    trail.append({'step': 6, 'name': 'CDSCO Validate',
        'detail': f"CDSCO match found ({val['matched_year']})"
                  if val['cdsco_matched'] else 'No CDSCO alert match'})

    return {
        **raw_post,
        'clean_text': priv['clean_text'], 'translated_text': trans['translated_text'],
        'normalised_text': norm['normalised_text'], 'pii_found': priv['pii_found'],
        'pii_flags': priv['flags'], 'was_translated': trans['was_translated'],
        'detected_language': trans['detected_language'],
        'drug': ext['drug'], 'symptoms': ext['symptoms'], 'severity': ext['severity'],
        'brand_found': norm['brand_found'], 'safety_score': det['safety_score'],
        'rule_score': det['rule_score'], 'ai_score': det['ai_score'],
        'confidence': det['confidence'], 'critical_triggered': det['critical_triggered'],
        'label': val['label'], 'cdsco_matched': val['cdsco_matched'],
        'cdsco_alerts': val['cdsco_alerts'], 'matched_year': val['matched_year'],
        'trail': trail,
    }