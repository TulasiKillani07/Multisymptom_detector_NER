"""
Generate negative and partial examples to fix over-labeling issues
Critical issues to address:
1. Random DISEASE labeling on question phrases
2. Wrong entity types (frequent urination, thirst → SYMPTOM not DISEASE)
3. Filler/context words labeled
4. Over-extended spans
5. Duration over-extension
6. Normal words mislabeled
"""

import json
from pathlib import Path

def generate_negative_examples():
    """Generate examples with NO entities or partial entities"""
    
    examples = []
    
    # ========================================================================
    # 1. PURE NEGATIVE EXAMPLES (NO ENTITIES AT ALL)
    # ========================================================================
    
    # Question phrases that should have NO labels
    pure_negative = [
        "what could be causing this?",
        "should i be worried?",
        "is this related?",
        "what does this mean?",
        "can you help me?",
        "is this normal?",
        "what should i do?",
        "how serious is this?",
        "could this be serious?",
        "is there anything i can do?",
        "what are the options?",
        "should i see a doctor?",
        "is this something to worry about?",
        "what might this indicate?",
        "could you explain this?",
        "is this a problem?",
        "what causes this?",
        "how does this happen?",
        "why is this happening?",
        "what can i do about it?",
        # Filler phrases
        "i have been",
        "i noticed that",
        "it seems like",
        "i think that",
        "i feel like",
        "there is",
        "there are",
        "it has been",
        "i have noticed",
        "recently i",
        # Context words alone
        "even",
        "also",
        "too",
        "very",
        "really",
        "quite",
        "somewhat",
        "rather",
        "been high",
        "been low",
        "noticed sudden",
        "getting worse",
        "getting better",
    ]
    
    for text in pure_negative:
        examples.append({
            "text": text,
            "entities": []  # NO entities
        })
    
    # ========================================================================
    # 2. CONVERSATIONAL SENTENCES WITH QUESTIONS (PARTIAL ENTITIES)
    # ========================================================================
    
    # Only label actual medical terms, NOT question phrases
    conversational = [
        {
            "text": "i have fever, what could be causing this?",
            "entities": [[7, 12, "SYMPTOM"]]  # only "fever"
        },
        {
            "text": "headache for 2 days, should i be worried?",
            "entities": [[0, 8, "SYMPTOM"], [13, 20, "DURATION"]]  # "headache", "for 2 days"
        },
        {
            "text": "chest pain started yesterday, is this related?",
            "entities": [[0, 10, "SYMPTOM"], [19, 28, "DURATION"]]  # "chest pain", "yesterday"
        },
        {
            "text": "nausea and dizziness, could this be serious?",
            "entities": [[0, 6, "SYMPTOM"], [11, 20, "SYMPTOM"]]  # "nausea", "dizziness"
        },
        {
            "text": "severe back pain, what does this mean?",
            "entities": [[0, 6, "SEVERITY"], [7, 16, "SYMPTOM"]]  # "severe", "back pain"
        },
        {
            "text": "cough for a week, should i see a doctor?",
            "entities": [[0, 5, "SYMPTOM"], [6, 16, "DURATION"]]  # "cough", "for a week"
        },
        {
            "text": "fatigue and weakness, is this normal?",
            "entities": [[0, 7, "SYMPTOM"], [12, 20, "SYMPTOM"]]  # "fatigue", "weakness"
        },
        {
            "text": "fever since morning, what should i do?",
            "entities": [[0, 5, "SYMPTOM"], [6, 19, "DURATION"]]  # "fever", "since morning"
        },
    ]
    
    examples.extend(conversational)
    
    # ========================================================================
    # 3. CORRECT SYMPTOM CLASSIFICATION (NOT DISEASE)
    # ========================================================================
    
    # These are SYMPTOMS, not DISEASES
    correct_symptoms = [
        {
            "text": "frequent urination",
            "entities": [[0, 18, "SYMPTOM"]]
        },
        {
            "text": "excessive thirst",
            "entities": [[0, 16, "SYMPTOM"]]
        },
        {
            "text": "thirst and frequent urination",
            "entities": [[0, 6, "SYMPTOM"], [11, 29, "SYMPTOM"]]
        },
        {
            "text": "i have frequent urination",
            "entities": [[7, 25, "SYMPTOM"]]
        },
        {
            "text": "experiencing thirst",
            "entities": [[13, 19, "SYMPTOM"]]
        },
        {
            "text": "increased thirst for 2 days",
            "entities": [[10, 16, "SYMPTOM"], [17, 27, "DURATION"]]
        },
        {
            "text": "frequent urination since yesterday",
            "entities": [[0, 18, "SYMPTOM"], [19, 34, "DURATION"]]
        },
        {
            "text": "excessive thirst and frequent urination",
            "entities": [[0, 16, "SYMPTOM"], [21, 39, "SYMPTOM"]]
        },
    ]
    
    examples.extend(correct_symptoms)
    
    # ========================================================================
    # 4. FILLER WORDS SHOULD NOT BE LABELED
    # ========================================================================
    
    # Context words should be IGNORED
    no_filler_words = [
        {
            "text": "i have been feeling tired",
            "entities": [[20, 25, "SYMPTOM"]]  # only "tired"
        },
        {
            "text": "i noticed sudden headache",
            "entities": [[17, 25, "SYMPTOM"]]  # only "headache"
        },
        {
            "text": "blood pressure has been high",
            "entities": []  # NO entities (context only)
        },
        {
            "text": "temperature has been high",
            "entities": []  # NO entities (context only)
        },
        {
            "text": "pain has been getting worse",
            "entities": [[0, 4, "SYMPTOM"]]  # only "pain"
        },
        {
            "text": "even mild headache bothers me",
            "entities": [[5, 9, "SEVERITY"], [10, 18, "SYMPTOM"]]  # "mild", "headache"
        },
        {
            "text": "also experiencing nausea",
            "entities": [[18, 24, "SYMPTOM"]]  # only "nausea"
        },
        {
            "text": "there is swelling in my leg",
            "entities": [[9, 17, "SYMPTOM"]]  # only "swelling"
        },
    ]
    
    examples.extend(no_filler_words)
    
    # ========================================================================
    # 5. PREVENT OVER-EXTENDED SPANS
    # ========================================================================
    
    # Each symptom should be SEPARATE, not merged
    separate_entities = [
        {
            "text": "headaches almost daily with sensitivity to light",
            "entities": [[0, 9, "SYMPTOM"], [28, 48, "SYMPTOM"]]  # "headaches", "sensitivity to light"
        },
        {
            "text": "nausea and vomiting with dizziness",
            "entities": [[0, 6, "SYMPTOM"], [11, 19, "SYMPTOM"], [25, 34, "SYMPTOM"]]  # separate
        },
        {
            "text": "fever with chills and body ache",
            "entities": [[0, 5, "SYMPTOM"], [11, 17, "SYMPTOM"], [22, 31, "SYMPTOM"]]  # separate
        },
        {
            "text": "cough along with chest pain",
            "entities": [[0, 5, "SYMPTOM"], [17, 27, "SYMPTOM"]]  # "cough", "chest pain"
        },
        {
            "text": "fatigue accompanied by weakness",
            "entities": [[0, 7, "SYMPTOM"], [23, 31, "SYMPTOM"]]  # separate
        },
    ]
    
    examples.extend(separate_entities)
    
    # ========================================================================
    # 6. DURATION BOUNDARIES (NO OVER-EXTENSION)
    # ========================================================================
    
    # Duration should END at time phrase, NOT include question
    duration_boundaries = [
        {
            "text": "over the past few weeks, could this be serious?",
            "entities": [[0, 23, "DURATION"]]  # only "over the past few weeks"
        },
        {
            "text": "for the last month, what should i do?",
            "entities": [[0, 18, "DURATION"]]  # only "for the last month"
        },
        {
            "text": "since yesterday, is this normal?",
            "entities": [[0, 15, "DURATION"]]  # only "since yesterday"
        },
        {
            "text": "headache for 3 days, should i be worried?",
            "entities": [[0, 8, "SYMPTOM"], [9, 19, "DURATION"]]  # "headache", "for 3 days"
        },
        {
            "text": "fever since morning, what could be causing this?",
            "entities": [[0, 5, "SYMPTOM"], [6, 19, "DURATION"]]  # "fever", "since morning"
        },
    ]
    
    examples.extend(duration_boundaries)
    
    # ========================================================================
    # 7. PUNCTUATION AND COMMON WORDS (NO LABELS)
    # ========================================================================
    
    # These should NEVER be labeled
    no_punctuation = [
        {
            "text": "There is pain in my chest",
            "entities": [[9, 13, "SYMPTOM"]]  # only "pain", NOT "There"
        },
        {
            "text": "The headache is severe",
            "entities": [[4, 12, "SYMPTOM"], [16, 22, "SEVERITY"]]  # NOT "The"
        },
        {
            "text": "I have fever, cough, and nausea",
            "entities": [[7, 12, "SYMPTOM"], [14, 19, "SYMPTOM"], [25, 31, "SYMPTOM"]]  # NOT commas
        },
        {
            "text": "My symptoms include fever and chills",
            "entities": [[20, 25, "SYMPTOM"], [30, 36, "SYMPTOM"]]  # NOT "My" or "include"
        },
    ]
    
    examples.extend(no_punctuation)
    
    # ========================================================================
    # 8. LONG CONVERSATIONAL SENTENCES
    # ========================================================================
    
    # Complex sentences with multiple clauses
    long_sentences = [
        {
            "text": "i have been experiencing headache for 2 days and i am wondering what could be causing this",
            "entities": [[25, 33, "SYMPTOM"], [34, 44, "DURATION"]]  # only "headache", "for 2 days"
        },
        {
            "text": "my fever started yesterday and i am not sure if i should be worried about it",
            "entities": [[3, 8, "SYMPTOM"], [17, 26, "DURATION"]]  # only "fever", "yesterday"
        },
        {
            "text": "i noticed that i have chest pain since morning and it is getting worse",
            "entities": [[22, 32, "SYMPTOM"], [33, 46, "DURATION"]]  # only "chest pain", "since morning"
        },
        {
            "text": "there is severe back pain that started for the past week",
            "entities": [[9, 15, "SEVERITY"], [16, 25, "SYMPTOM"], [39, 56, "DURATION"]]  # NOT "there is"
        },
    ]
    
    examples.extend(long_sentences)
    
    return examples

def main():
    """Generate and save negative examples"""
    print("=" * 80)
    print("GENERATING NEGATIVE EXAMPLES TO FIX OVER-LABELING")
    print("=" * 80)
    
    examples = generate_negative_examples()
    
    print(f"\n✅ Generated {len(examples)} examples")
    
    # Breakdown
    pure_negative_count = sum(1 for ex in examples if len(ex['entities']) == 0)
    partial_count = len(examples) - pure_negative_count
    
    print(f"\n📊 Breakdown:")
    print(f"   Pure negative (no entities): {pure_negative_count}")
    print(f"   Partial (some entities): {partial_count}")
    
    # Verify all indices
    print(f"\n🔍 Verifying indices...")
    errors = 0
    for i, ex in enumerate(examples):
        text = ex['text']
        for start, end, label in ex['entities']:
            span = text[start:end]
            if start < 0 or end > len(text) or start >= end:
                print(f"   ❌ Error in example {i+1}: invalid indices ({start}, {end})")
                errors += 1
    
    if errors == 0:
        print(f"   ✅ All indices valid")
    else:
        print(f"   ❌ Found {errors} errors")
        return
    
    # Save
    output_file = Path("data/training/negative_examples.json")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(examples, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Saved to: {output_file}")
    
    # Show samples
    print(f"\n📋 Sample examples:")
    print(f"\n1. Pure negative:")
    for ex in examples[:3]:
        if len(ex['entities']) == 0:
            print(f"   \"{ex['text']}\" → NO entities")
    
    print(f"\n2. Conversational with questions:")
    for ex in examples[40:43]:
        print(f"   \"{ex['text']}\"")
        for start, end, label in ex['entities']:
            print(f"      [{label}] '{ex['text'][start:end]}'")
    
    print("\n" + "=" * 80)
    print("✅ COMPLETE")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Update train_model.py to load this file")
    print("2. Retrain the model")

if __name__ == "__main__":
    main()
