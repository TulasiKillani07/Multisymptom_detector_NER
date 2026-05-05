"""
Create medical and colloquial term mappings from drugs.json ONLY
"""
import json
from pathlib import Path

# Load symptoms and diseases from drugs.json
drugs_path = Path("data/raw/drugs.json")
with open(drugs_path, 'r', encoding='utf-8') as f:
    drugs_data = json.load(f)

symptoms_from_drugs = set()
diseases_from_drugs = set()

for drug in drugs_data:
    if 'symptoms' in drug:
        symp_list = [s.strip().lower() for s in drug['symptoms'].split(',') if s.strip()]
        symptoms_from_drugs.update(symp_list)
    if 'indications' in drug:
        ind_list = [i.strip().lower() for i in drug['indications'].split(',') if i.strip()]
        diseases_from_drugs.update(ind_list)

symptoms_from_drugs = sorted(symptoms_from_drugs)
diseases_from_drugs = sorted(diseases_from_drugs)

print("="*80)
print("COMPLETE SYMPTOM LIST FROM DRUGS.JSON")
print("="*80)
print(f"Total: {len(symptoms_from_drugs)} symptoms\n")
for i, symptom in enumerate(symptoms_from_drugs, 1):
    print(f"{i:3}. {symptom}")

print("\n" + "="*80)
print("COMPLETE DISEASE LIST FROM DRUGS.JSON")
print("="*80)
print(f"Total: {len(diseases_from_drugs)} diseases\n")
for i, disease in enumerate(diseases_from_drugs, 1):
    print(f"{i:3}. {disease}")

print("\n" + "="*80)
print("A. MEDICAL TERM MAPPINGS (symptoms in drugs.json)")
print("="*80)

# Potential medical term mappings
medical_mappings = {
    "cephalgia": "headache",
    "pyrexia": "fever",
    "dyspnea": "shortness of breath",
    "emesis": "vomiting",
    "myalgia": "muscle pain",
    "arthralgia": "joint pain",
    "pruritus": "itching",
    "edema": "swelling",
    "hyperglycemia": "high blood sugar",
    "hypoglycemia": "low blood sugar",
    "vertigo": "dizziness",
    "syncope": "fainting",
    "epistaxis": "nosebleed",
    "hemoptysis": "coughing blood",
    "dysphagia": "difficulty swallowing",
    "tachycardia": "rapid heart rate",
    "bradycardia": "slow heart rate",
    "diaphoresis": "sweating",
    "erythema": "redness",
    "rhinorrhea": "runny nose",
    "otalgia": "ear pain",
    "odynophagia": "painful swallowing",
    "paresthesia": "tingling",
    "nausea": "nausea",
    "palpitations": "palpitations",
}

valid_medical_mappings = {}
for medical_term, common_term in medical_mappings.items():
    if common_term in symptoms_from_drugs:
        valid_medical_mappings[medical_term] = common_term

print(f"\nFound {len(valid_medical_mappings)} valid medical term mappings:\n")
for medical_term, common_term in sorted(valid_medical_mappings.items()):
    print(f'"{common_term:30}" → {medical_term}')

print("\n" + "="*80)
print("B. COLLOQUIAL TERM MAPPINGS (symptoms in drugs.json)")
print("="*80)

# Potential colloquial mappings
colloquial_mappings = {
    "feverish": "fever",
    "burning up": "fever",
    "running a temperature": "fever",
    "feeling hot": "fever",
    "head is spinning": "dizziness",
    "room is spinning": "dizziness",
    "lightheaded": "dizziness",
    "woozy": "dizziness",
    "can't breathe": "shortness of breath",
    "breathless": "shortness of breath",
    "out of breath": "shortness of breath",
    "throwing up": "vomiting",
    "puking": "vomiting",
    "feeling sick": "nausea",
    "queasy": "nausea",
    "tummy ache": "stomach pain",
    "belly ache": "stomach pain",
    "belly pain": "stomach pain",
    "tummy pain": "stomach pain",
    "body ache": "body pain",
    "sore all over": "body pain",
    "aching all over": "body pain",
    "runny nose": "runny nose",
    "stuffy nose": "nasal congestion",
    "blocked nose": "nasal congestion",
    "heart racing": "palpitations",
    "heart pounding": "palpitations",
    "pins and needles": "tingling",
    "pee a lot": "frequent urination",
    "always thirsty": "excessive thirst",
}

valid_colloquial_mappings = {}
for colloquial_term, common_term in colloquial_mappings.items():
    if common_term in symptoms_from_drugs:
        if common_term not in valid_colloquial_mappings:
            valid_colloquial_mappings[common_term] = []
        valid_colloquial_mappings[common_term].append(colloquial_term)

print(f"\nFound {len(valid_colloquial_mappings)} symptoms with colloquial equivalents:\n")
for common_term, colloquial_list in sorted(valid_colloquial_mappings.items()):
    colloquial_str = ", ".join(colloquial_list)
    print(f'"{common_term:30}" → {colloquial_str}')

print("\n" + "="*80)
print("C. DISEASE ABBREVIATIONS (diseases in drugs.json)")
print("="*80)

# Potential disease abbreviations
disease_abbrev = {
    "hypertension": "HTN",
    "diabetes mellitus": "DM",
    "diabetes": "DM",
    "chronic obstructive pulmonary disease": "COPD",
    "copd": "COPD",
    "gastroesophageal reflux disease": "GERD",
    "gerd": "GERD",
    "urinary tract infection": "UTI",
    "uti": "UTI",
    "myocardial infarction": "MI",
    "congestive heart failure": "CHF",
    "rheumatoid arthritis": "RA",
    "osteoarthritis": "OA",
    "tuberculosis": "TB",
    "human immunodeficiency virus": "HIV",
    "hiv": "HIV",
    "acquired immunodeficiency syndrome": "AIDS",
    "aids": "AIDS",
}

valid_disease_abbrev = {}
for disease, abbrev in disease_abbrev.items():
    if disease in diseases_from_drugs:
        valid_disease_abbrev[disease] = abbrev

print(f"\nFound {len(valid_disease_abbrev)} diseases with abbreviations:\n")
for disease, abbrev in sorted(valid_disease_abbrev.items()):
    print(f'"{disease:40}" → {abbrev}')

print("\n" + "="*80)
print("D. CHECKING MISSING TERMS")
print("="*80)

missing_terms = [
    "dizziness",
    "stomach pain",
    "body pain",
    "diabetes",
    "fast heart rate",
    "slow heart rate",
    "excessive sweating",
    "skin redness",
    "fainting",
    "nosebleed",
    "coughing blood",
    "difficulty swallowing",
    "irregular heartbeat",
    "tingling",
    "ear pain",
    "painful swallowing",
    "low blood sugar",
]

print("\nSearching for alternative terms in drugs.json:\n")

for term in missing_terms:
    # Search for similar terms
    similar = [s for s in symptoms_from_drugs if term.split()[0] in s or (len(term.split()) > 1 and term.split()[1] in s)]
    
    if similar:
        print(f'❓ "{term}" NOT found, but found similar:')
        for sim in similar[:5]:
            print(f'   → "{sim}"')
    else:
        print(f'❌ "{term}" NOT found in drugs.json')

# Check diseases
print("\nSearching for disease alternatives:\n")
disease_missing = ["diabetes"]
for term in disease_missing:
    similar = [d for d in diseases_from_drugs if term in d]
    if similar:
        print(f'❓ "{term}" NOT found, but found similar:')
        for sim in similar[:5]:
            print(f'   → "{sim}"')
    else:
        print(f'❌ "{term}" NOT found in drugs.json')

print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print(f"✅ Valid medical term mappings: {len(valid_medical_mappings)}")
print(f"✅ Valid colloquial mappings: {len(valid_colloquial_mappings)}")
print(f"✅ Valid disease abbreviations: {len(valid_disease_abbrev)}")
print("="*80)
