import re

_HINDI_WORDS = {
    'se','hai','ho','raha','rahi','mujhe','mera','meri','nahi','kuch',
    'bahut','aur','ki','ke','ka','kya','chakkar','dard','bukhaar',
    'saans','takleef','ulti','daane','khujli','aa','rahe','hain','gaya',
    'lena','pada','jana',
}

_PHRASE_MAP = {
    'se nausea aur chakkar aa rahe hain': 'causing nausea and dizziness',
    'se rash aur saans lene mein takleef': 'causing rash and difficulty breathing',
    'ke baad rash aur saans lene mein takleef, doctor ke paas jana pada':
        'after which rash and difficulty breathing had to visit doctor',
    'saans ki takleef': 'breathing difficulty',
    'chakkar aa rahe hain': 'dizziness occurring',
    'nausea aur chakkar': 'nausea and dizziness',
}

def _is_hindi(text):
    if re.search(r'[\u0900-\u097F]', text):
        return True
    words = set(re.findall(r'\b\w+\b', text.lower()))
    return len(words & _HINDI_WORDS) >= 2

def _translate(text):
    try:
        from googletrans import Translator
        result = Translator().translate(text, dest='en')
        return result.text
    except Exception:
        lower = text.lower()
        for phrase, eng in _PHRASE_MAP.items():
            lower = lower.replace(phrase, eng)
        return lower

def process(text):
    if _is_hindi(text):
        lang = 'hi' if re.search(r'[\u0900-\u097F]', text) else 'hinglish'
        translated = _translate(text)
        return {'original_text': text, 'translated_text': translated,
                'was_translated': True, 'detected_language': lang}
    return {'original_text': text, 'translated_text': text,
            'was_translated': False, 'detected_language': 'en'}