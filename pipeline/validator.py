import csv, os

_ALERTS_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'cdsco_alerts.csv')
KNOWN_SIGNAL = 'Known Signal'
NOVEL_SIGNAL = 'Novel Signal'
LOW_CONCERN  = 'Low Concern'
_THRESHOLD   = 0.45
_cache       = None

def _load():
    global _cache
    if _cache is not None: return _cache
    _cache = {}
    try:
        with open(os.path.abspath(_ALERTS_PATH), newline='', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                key = row['drug_generic'].strip().lower()
                _cache.setdefault(key, []).append(row)
    except FileNotFoundError:
        pass
    return _cache

def process(drug, safety_score):
    alerts = _load()
    if drug is None or safety_score < _THRESHOLD:
        return {'label': LOW_CONCERN, 'cdsco_matched': False,
                'cdsco_alerts': [], 'matched_year': None}
    matched = alerts.get(drug.strip().lower(), [])
    if matched:
        return {'label': KNOWN_SIGNAL, 'cdsco_matched': True,
                'cdsco_alerts': matched, 'matched_year': matched[0].get('alert_date','')[:4]}
    return {'label': NOVEL_SIGNAL, 'cdsco_matched': False,
            'cdsco_alerts': [], 'matched_year': None}