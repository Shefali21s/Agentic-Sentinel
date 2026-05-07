BRAND_TO_GENERIC = {
    "dolo": "Paracetamol", "calpol": "Paracetamol", "crocin": "Paracetamol",
    "combiflam": "Ibuprofen", "brufen": "Ibuprofen", "ibugesic": "Ibuprofen",
    "voveran": "Diclofenac", "voltaren": "Diclofenac",
    "augmentin": "Amoxicillin", "mox": "Amoxicillin", "amoxil": "Amoxicillin",
    "azithral": "Azithromycin", "zithromax": "Azithromycin",
    "cipro": "Ciprofloxacin", "ciplox": "Ciprofloxacin",
    "glycomet": "Metformin", "glucophage": "Metformin",
    "amlodac": "Amlodipine", "norvasc": "Amlodipine",
    "telma": "Telmisartan", "losar": "Losartan",
    "storvas": "Atorvastatin", "lipitor": "Atorvastatin",
    "rozavel": "Rosuvastatin", "crestor": "Rosuvastatin",
    "omez": "Omeprazole", "pan": "Pantoprazole", "pantop": "Pantoprazole",
    "rantac": "Ranitidine", "zantac": "Ranitidine",
    "cetirizine": "Cetirizine", "zyrtec": "Cetirizine",
    "allegra": "Fexofenadine", "montair": "Montelukast",
    "thyronorm": "Levothyroxine", "eltroxin": "Levothyroxine",
    "lonazep": "Clonazepam", "rivotril": "Clonazepam",
    "nexito": "Escitalopram", "cipralex": "Escitalopram",
    "acivir": "Acyclovir", "zovirax": "Acyclovir",
    "tamiflu": "Oseltamivir", "neurobion": "Vitamin B Complex",
}

def normalize(name: str) -> str:
    return BRAND_TO_GENERIC.get(name.lower().strip(), name)