# Drug Matching Test Queries

This document contains test queries designed to extract symptoms and diseases that match with drugs in `drug_data.json`.

## How to Use

```bash
# Start the API
python api.py

# Run the drug matching tests
python test_drug_matching_queries.py
```

## Query Categories

### 1. Respiratory Conditions

**Query**: `"I have severe asthma with wheezing and difficulty breathing"`
- **Entities**: severe, asthma, wheezing, difficulty breathing
- **Matching Drugs**: Albuterol Nebulizer, Beclomethasone, Budesonide

**Query**: `"chronic cough and bronchospasm since last week"`
- **Entities**: chronic, cough, bronchospasm, since last week
- **Matching Drugs**: Albuterol Nebulizer

---

### 2. Cardiovascular Conditions

**Query**: `"chest pain and high blood pressure"`
- **Entities**: chest pain, high, blood pressure
- **Matching Drugs**: Amlodipine, Aspirin, Atenolol

**Query**: `"atrial fibrillation with irregular heartbeat"`
- **Entities**: atrial fibrillation, irregular heartbeat
- **Matching Drugs**: Amiodarone, Apixaban

---

### 3. Pain and Inflammation

**Query**: `"severe headache and muscle pain for 2 days"`
- **Entities**: severe, headache, muscle pain, for 2 days
- **Matching Drugs**: Acyclovir, Aspirin, Ibuprofen

**Query**: `"joint pain and inflammation from arthritis"`
- **Entities**: joint pain, inflammation, arthritis
- **Matching Drugs**: Celecoxib, Azathioprine, Chloroquine

---

### 4. Infections

**Query**: `"bacterial infection with fever and nausea"`
- **Entities**: bacterial infection, fever, nausea
- **Matching Drugs**: Amoxicillin, Azithromycin, Ampicillin

**Query**: `"pneumonia with high temperature and cough"`
- **Entities**: pneumonia, high temperature, cough
- **Matching Drugs**: Amoxicillin, Azithromycin, Ceftriaxone

**Query**: `"urinary tract infection with abdominal pain"`
- **Entities**: urinary tract infection, abdominal pain
- **Matching Drugs**: Amoxicillin, Cephalexin

---

### 5. Neurological Conditions

**Query**: `"epilepsy with seizures and dizziness"`
- **Entities**: epilepsy, seizures, dizziness
- **Matching Drugs**: Acetazolamide, Carbamazepine

**Query**: `"neuropathic pain and paresthesia"`
- **Entities**: neuropathic pain, paresthesia
- **Matching Drugs**: Acetazolamide, Amitriptyline

---

### 6. Gastrointestinal Conditions

**Query**: `"severe diarrhea and nausea since yesterday"`
- **Entities**: severe, diarrhea, nausea, since yesterday
- **Matching Drugs**: Amoxicillin, Bisacodyl, Cholestyramine

**Query**: `"constipation and bloating"`
- **Entities**: constipation, bloating
- **Matching Drugs**: Bisacodyl, Calcium Carbonate

---

### 7. Skin Conditions

**Query**: `"acne with rash and itching"`
- **Entities**: acne, rash, itching
- **Matching Drugs**: Benzoyl Peroxide

**Query**: `"dermatitis with skin inflammation"`
- **Entities**: dermatitis, skin inflammation
- **Matching Drugs**: Betamethasone

---

### 8. Allergies

**Query**: `"hay fever with sneezing and watery eyes"`
- **Entities**: hay fever, sneezing, watery eyes
- **Matching Drugs**: Bilastine, Cetirizine

**Query**: `"urticaria with severe itching"`
- **Entities**: urticaria, severe, itching
- **Matching Drugs**: Bilastine, Cetirizine

---

### 9. Eye Conditions

**Query**: `"dry eyes with blurred vision"`
- **Entities**: dry eyes, blurred vision
- **Matching Drugs**: Artificial Tears

**Query**: `"glaucoma with elevated intraocular pressure"`
- **Entities**: glaucoma, elevated intraocular pressure
- **Matching Drugs**: Brimonidine Eye Drops

---

### 10. Dental Conditions

**Query**: `"toothache and gum pain"`
- **Entities**: toothache, gum pain
- **Matching Drugs**: Benzocaine

**Query**: `"dental infection with severe pain"`
- **Entities**: dental infection, severe, pain
- **Matching Drugs**: Amoxicillin

---

### 11. Thyroid Conditions

**Query**: `"hyperthyroidism with graves disease"`
- **Entities**: hyperthyroidism, graves disease
- **Matching Drugs**: Carbimazole

---

### 12. Malaria

**Query**: `"malaria with high fever and chills since morning"`
- **Entities**: malaria, high, fever, chills, since morning
- **Matching Drugs**: Artemether-Lumefantrine, Chloroquine

---

### 13. Diabetes

**Query**: `"diabetes with frequent urination"`
- **Entities**: diabetes, frequent urination
- **Matching Drugs**: Bromocriptine

---

### 14. Mental Health

**Query**: `"anxiety disorder with insomnia"`
- **Entities**: anxiety disorder, insomnia
- **Matching Drugs**: Alprazolam, Amitriptyline

---

### 15. Complex Multi-Symptom Queries

**Query**: `"I have severe chest pain, sweating, and dizziness, maybe heart attack"`
- **Entities**: severe, chest pain, sweating, dizziness, heart attack
- **Matching Drugs**: Aspirin, Amlodipine
- **Note**: "maybe" should be trimmed from "heart attack"

**Query**: `"no fever but persistent cough and wheezing for 3 days"`
- **Entities**: persistent, cough, wheezing, for 3 days
- **Matching Drugs**: Albuterol Nebulizer
- **Note**: "fever" should be negated and removed

**Query**: `"lupus with joint pain and inflammation"`
- **Entities**: lupus, joint pain, inflammation
- **Matching Drugs**: Belimumab, Chloroquine

---

## Expected Behavior

### Entity Extraction
- ✅ Symptoms recognized (headache, fever, cough, etc.)
- ✅ Diseases recognized (asthma, diabetes, malaria, etc.)
- ✅ Severities recognized (severe, mild, chronic, etc.)
- ✅ Durations recognized (since morning, for 2 days, etc.)

### Filtering
- ✅ Stopwords removed (maybe, the, a, feeling, etc.)
- ✅ Negated entities removed (no fever → fever not in output)
- ✅ Context words filtered (temperature alone, normal, etc.)

### Drug Matching
Once entities are extracted, they can be matched with:
- `drug_data.json` → `symptoms` field
- `drug_data.json` → `indications` field

---

## Integration with Drug Database

The extracted entities can be used to:

1. **Search for matching drugs** based on symptoms
2. **Filter drugs** by disease/indication
3. **Recommend treatments** based on symptom combinations
4. **Check drug interactions** for multiple conditions

Example workflow:
```python
# 1. Extract entities from user query
entities = api.predict("severe headache and nausea")

# 2. Match with drug database
symptoms = [e['text'] for e in entities if e['label'] == 'SYMPTOM']
diseases = [e['text'] for e in entities if e['label'] == 'DISEASE']

# 3. Find matching drugs
matching_drugs = find_drugs_by_symptoms(symptoms, diseases)
```

---

## Total Test Queries: 28

Run all tests with:
```bash
python test_drug_matching_queries.py
```
