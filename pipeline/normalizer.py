import re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.indian_drugs import BRAND_TO_GENERIC

def process(text):
    normalised = text
    drugs_found, brands_found = [], []
    for brand, generic in BRAND_TO_GENERIC.items():
        pattern = re.compile(r'\b' + re.escape(brand) + r'\b', re.IGNORECASE)
        if pattern.search(normalised):
            normalised = pattern.sub(generic, normalised)
            drugs_found.append(generic)
            brands_found.append(brand)
    return {
        'normalised_text': normalised,
        'drug_found':      drugs_found[0]  if drugs_found  else None,
        'brand_found':     brands_found[0] if brands_found else None,
        'all_drugs_found': list(set(drugs_found)),
    }