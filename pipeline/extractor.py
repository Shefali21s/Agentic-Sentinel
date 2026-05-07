import re

SYMPTOM_SEVERITY = {
    'difficulty breathing': 'severe', 'breathing difficulty': 'severe',
    'shortness of breath': 'severe', 'chest pain': 'severe',
    'anaphylaxis': 'severe', 'seizure': 'severe', 'unconscious': 'severe',
    'liver failure': 'severe', 'kidney failure': 'severe',
    'rash': 'moderate', 'hives': 'moderate', 'swelling': 'moderate',
    'vomiting': 'moderate', 'high fever': 'moderate', 'jaundice': 'moderate',
    'dizziness': 'moderate', 'vertigo': 'moderate', 'itching': 'moderate',
    'allergic reaction': 'moderate', 'palpitation': 'moderate',
    'nausea': 'mild', 'headache': 'mild', 'fatigue': 'mild',
    'drowsiness': 'mild', 'stomach pain': 'mild', 'constipation': 'mild',
    'diarrhea': 'mild', 'mild nausea': 'mild', 'loss of appetite': 'mild',
}

KNOWN_DRUGS = {
    'paracetamol','ibuprofen','diclofenac','amoxicillin','azithromycin',
    'ciprofloxacin','metformin','atorvastatin','rosuvastatin','omeprazole',
    'pantoprazole','cetirizine','montelukast','levothyroxine','amlodipine',
    'telmisartan','losartan','escitalopram','clonazepam','ranitidine',
}

_SEV = {'severe': 3, 'moderate': 2, 'mild': 1, None: 0}

def process(text):
    lower = text.lower()
    drug = None
    for d in KNOWN_DRUGS:
        if re.search(r'\b' + re.escape(d) + r'\b', lower):
            drug = d.title()
            break
    symptoms, highest = [], None
    for symptom, severity in SYMPTOM_SEVERITY.items():
        if symptom in lower:
            symptoms.append(symptom)
            if _SEV[severity] > _SEV[highest]:
                highest = severity
    return {'drug': drug, 'symptoms': symptoms, 'severity': highest}