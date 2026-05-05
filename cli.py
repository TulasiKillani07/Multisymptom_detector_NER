#!/usr/bin/env python
"""
CLI tool for Medical NER - Same logic as API without web server.
Includes: Entity Ruler, Negation Detection, Stopword Filtering
"""

import spacy
import json
import sys
import re
from typing import List, Optional, Any
from pathlib import Path


# ============================================================================
# STOPWORDS TO FILTER
# ============================================================================
STOPWORDS_TO_FILTER = {
    # Modal verbs and auxiliaries
    "should", "could", "would", "might", "may", "can", "must", "will", "shall",
    "should be", "could be", "would be", "might be", "may be", "can be",
    
    # Severity words when standalone (but keep when modifying symptoms)
    "continuous", "persistent", "chronic", "acute", "constant",
    
    # Positional/directional words when standalone
    "lower", "upper", "left", "right", "inner", "outer",
    
    # Time words when standalone (not part of duration)
    "night", "day", "morning", "afternoon", "evening",
    
    # Filler words and typos
    "goes", "little", "very", "quite", "rather", "somewhat", "fairly",
    "really", "extremely", "highly", "too", "so", "such",
    "almost", "nearly", "mostly", "partly", "partially",
    "aftr", "aft", "bfr", "bf",  # Common typos
    "alot", "a lot",  # Common typos for "a lot"
    
    # Question words and phrases
    "which", "what", "when", "where", "why", "how",
    "which drug", "what medicine", "what drug",
    "need", "need to", "want", "want to", "use", "take",
    "drug", "medicine", "medication", "tablet", "pill",  # Medical terms used in questions
    
    # Medical context words (not symptoms by themselves)
    "temperature", "feeling", "normal", "abnormal",
    
    # Uncertainty words
    "maybe", "perhaps", "possibly", "probably", "likely",
    
    # Articles and determiners
    "the", "a", "an", "this", "that", "these", "those",
    
    # Pronouns
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them",
    
    # Prepositions (when standalone)
    "in", "on", "at", "to", "from", "with", "without", "by", "for", "of",
    
    # Conjunctions
    "and", "or", "but", "nor", "yet", "so",
    
    # Common verbs
    "is", "am", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having",
    "do", "does", "did", "doing",
    "get", "gets", "got", "getting",
    "feel", "feels", "felt", "feeling",
    
    # Other common words
    "not", "no", "yes", "just", "only", "also", "even", "still", "already",
}

# ============================================================================
# NEGATION PATTERNS
# ============================================================================
NEGATION_PATTERNS = [
    # Standard negations
    r'\bno\b', r'\bnot\b', r'\bnever\b', r'\bneither\b', r'\bnor\b',
    r'\bnone\b', r'\bnobody\b', r'\bnothing\b', r'\bnowhere\b',
    
    # Contractions (with and without apostrophes)
    r"\bdon't\b", r"\bdont\b", r"\bdoesn't\b", r"\bdoesnt\b",
    r"\bdidn't\b", r"\bdidnt\b", r"\bwon't\b", r"\bwont\b",
    r"\bwouldn't\b", r"\bwouldnt\b", r"\bcan't\b", r"\bcant\b",
    r"\bcannot\b", r"\bcouldn't\b", r"\bcouldnt\b",
    r"\bisn't\b", r"\bisnt\b", r"\baren't\b", r"\barent\b",
    r"\bwasn't\b", r"\bwasnt\b", r"\bweren't\b", r"\bwerent\b",
    r"\bhasn't\b", r"\bhasnt\b", r"\bhaven't\b", r"\bhavent\b",
    r"\bhadn't\b", r"\bhadnt\b", r"\bshouldn't\b", r"\bshouldnt\b",
    
    # Medical negations
    r'\bdenies\b', r'\bdenied\b', r'\bdenying\b',
    r'\babsent\b', r'\babsence of\b',
    r'\bwithout\b', r'\bfree of\b', r'\bfree from\b',
    r'\bnegative for\b', r'\brule out\b', r'\bruled out\b',
]

# Scope breakers - words that break negation scope
SCOPE_BREAKERS = [
    r'\bbut\b', r'\bbt\b',  # "bt" is common typo for "but"
    r'\bhowever\b', r'\bonly\b', r'\bexcept\b',
    r'\balthough\b', r'\bthough\b', r'\byet\b', r'\bstill\b',
]


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def should_filter_entity(entity_text: str, entity_label: str, doc_text: str, entity_start: int) -> bool:
    """Determine if an entity should be filtered out."""
    entity_lower = entity_text.lower().strip()
    
    if entity_lower in STOPWORDS_TO_FILTER:
        if entity_label == "SEVERITY":
            remaining_text = doc_text[entity_start + len(entity_text):].strip()
            if remaining_text and remaining_text[0].isalpha():
                return False
        return True
    
    return False


def trim_stopwords_from_entity(entity_text: str, entity_start: int, entity_end: int) -> tuple:
    """Trim stopwords from the beginning and end of an entity."""
    words = entity_text.split()
    if not words:
        return entity_text, entity_start, entity_end
    
    start_offset = 0
    end_offset = 0
    
    # Trim from the beginning
    while words and words[0].lower() in STOPWORDS_TO_FILTER:
        removed_word = words.pop(0)
        start_offset += len(removed_word)
        if words:
            start_offset += 1
    
    # Trim from the end
    while words and words[-1].lower() in STOPWORDS_TO_FILTER:
        removed_word = words.pop()
        end_offset += len(removed_word)
        if words:
            end_offset += 1
    
    if not words:
        return "", entity_start, entity_end
    
    cleaned_text = " ".join(words)
    new_start = entity_start + start_offset
    new_end = entity_end - end_offset
    
    return cleaned_text, new_start, new_end


def detect_negation_manual(text: str, entity_start: int, entity_end: int) -> tuple:
    """Manual negation detection with scope breakers."""
    search_start = max(0, entity_start - 50)
    context_before = text[search_start:entity_start].lower()
    
    for pattern in NEGATION_PATTERNS:
        matches = list(re.finditer(pattern, context_before, re.IGNORECASE))
        if matches:
            last_match = matches[-1]
            negation_cue = last_match.group()
            
            text_between = context_before[last_match.end():]
            has_scope_breaker = any(re.search(breaker, text_between, re.IGNORECASE) for breaker in SCOPE_BREAKERS)
            
            if not has_scope_breaker:
                return True, negation_cue
    
    return False, None


def process_entities(doc, text: str) -> List[dict]:
    """Process entities with negation detection and stopword filtering."""
    entities = []
    
    for ent in doc.ents:
        # Check negation first
        is_negated, cue = detect_negation_manual(text, ent.start_char, ent.end_char)
        
        if is_negated:
            continue
        
        # Trim stopwords from entity boundaries
        cleaned_text, new_start, new_end = trim_stopwords_from_entity(
            ent.text, ent.start_char, ent.end_char
        )
        
        if not cleaned_text or not cleaned_text.strip():
            continue
        
        # Filter if entire entity is a stopword
        if should_filter_entity(cleaned_text, ent.label_, text, new_start):
            continue
        
        entities.append({
            "text": cleaned_text,
            "label": ent.label_,
            "start": new_start,
            "end": new_end
        })
    
    return entities


# ============================================================================
# MAIN CLI FUNCTIONS
# ============================================================================
def load_ner_model():
    """Load the NER model with Entity Ruler patterns."""
    print("🔄 Loading spaCy model...")
    
    try:
        nlp = spacy.load("models/medical_ner_model")
        print("✅ Model loaded successfully")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        sys.exit(1)
    
    # Add sentencizer (required for negex if available)
    if "sentencizer" not in nlp.pipe_names:
        nlp.add_pipe("sentencizer", before="ner")
    
    # Load entity ruler patterns
    patterns_path = "patterns/entity_ruler_patterns.json"
    try:
        with open(patterns_path, 'r', encoding='utf-8') as f:
            patterns_data = json.load(f)
        
        patterns = []
        for disease in patterns_data.get("diseases", []):
            patterns.append({"label": "DISEASE", "pattern": disease})
        for symptom in patterns_data.get("symptoms", []):
            patterns.append({"label": "SYMPTOM", "pattern": symptom})
        for severity in patterns_data.get("severities", []):
            patterns.append({"label": "SEVERITY", "pattern": severity})
        for duration in patterns_data.get("durations", []):
            patterns.append({"label": "DURATION", "pattern": duration})
        
        if "entity_ruler" not in nlp.pipe_names:
            ruler = nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})
            ruler.add_patterns(patterns)
            print(f"✅ Entity Ruler added with {len(patterns)} patterns (overwrite mode: ON)")
    
    except FileNotFoundError:
        print(f"⚠️  Pattern file not found: {patterns_path}")
    except Exception as e:
        print(f"⚠️  Error loading patterns: {e}")
    
    print(f"📋 Pipeline: {nlp.pipe_names}\n")
    
    return nlp


def predict_single(nlp, text: str):
    """Predict entities for a single text."""
    doc = nlp(text)
    entities = process_entities(doc, text)
    
    return {
        "text": text,
        "entities": entities,
        "entity_count": len(entities)
    }


def print_result(result: dict):
    """Pretty print the result."""
    print(f"\n{'='*70}")
    print(f"Query: {result['text']}")
    print(f"{'='*70}")
    
    if result['entity_count'] == 0:
        print("No entities found.")
    else:
        print(f"\nFound {result['entity_count']} entities:\n")
        
        # Group by label
        by_label = {}
        for ent in result['entities']:
            label = ent['label']
            if label not in by_label:
                by_label[label] = []
            by_label[label].append(ent['text'])
        
        # Print grouped
        for label in ['SYMPTOM', 'DISEASE', 'SEVERITY', 'DURATION']:
            if label in by_label:
                print(f"  {label}:")
                for text in by_label[label]:
                    print(f"    • {text}")
    
    print(f"{'='*70}\n")


def interactive_mode(nlp):
    """Interactive mode for testing queries."""
    print("\n" + "="*70)
    print("MEDICAL NER - INTERACTIVE MODE")
    print("="*70)
    print("Enter your symptoms/queries (or 'quit' to exit)")
    print("="*70 + "\n")
    
    while True:
        try:
            query = input("Your query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not query:
                continue
            
            result = predict_single(nlp, query)
            print_result(result)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def batch_mode(nlp, queries: List[str]):
    """Batch mode for multiple queries."""
    print("\n" + "="*70)
    print("BATCH PREDICTION MODE")
    print("="*70 + "\n")
    
    for query in queries:
        result = predict_single(nlp, query)
        print_result(result)


def main():
    """Main CLI function."""
    print("="*70)
    print("MEDICAL NER - COMMAND LINE INTERFACE")
    print("="*70 + "\n")
    
    # Load model
    nlp = load_ner_model()
    
    # Check command line arguments
    if len(sys.argv) > 1:
        # Single query mode
        query = " ".join(sys.argv[1:])
        result = predict_single(nlp, query)
        print_result(result)
    else:
        # Interactive mode
        interactive_mode(nlp)


if __name__ == "__main__":
    main()
