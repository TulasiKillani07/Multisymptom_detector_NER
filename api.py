"""
FastAPI application for Medical NER prediction with negation detection and stopword filtering.

Features:
- Entity Ruler with 245 patterns (92 diseases, 87 symptoms, 18 severities, 48 durations)
- Negation detection using negspacy (negex component)
- Negation scope breakers: "but", "only", "however", etc.
- Stopword filtering to remove standalone context words
- Negated entities are REMOVED from output (not just marked)
- Auto-reload enabled with reload_delay=2
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from pathlib import Path
import spacy
from spacy.language import Language
import json
from contextlib import asynccontextmanager
import re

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
# PYDANTIC MODELS
# ============================================================================
class Entity(BaseModel):
    """Entity model with Pydantic V2 configuration"""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    text: str
    label: str
    start: int
    end: int


class PredictionRequest(BaseModel):
    """Request model for single prediction"""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    text: str


class BatchPredictionRequest(BaseModel):
    """Request model for batch prediction"""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    texts: List[str]


class PredictionResponse(BaseModel):
    """Response model for single prediction"""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    text: str
    entities: List[Entity]
    entity_count: int


class BatchPredictionResponse(BaseModel):
    """Response model for batch prediction"""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    predictions: List[PredictionResponse]
    total_texts: int


# ============================================================================
# GLOBAL VARIABLES
# ============================================================================
nlp: Optional[Language] = None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def should_filter_entity(entity_text: str, entity_label: str, doc_text: str, entity_start: int) -> bool:
    """
    Determine if an entity should be filtered out.
    
    Rules:
    - Filter standalone stopwords
    - Keep severity words when they modify symptoms (e.g., "severe headache")
    - Filter severity words when standalone
    """
    entity_lower = entity_text.lower().strip()
    
    # Check if it's a stopword
    if entity_lower in STOPWORDS_TO_FILTER:
        # If it's a severity word, check if it's modifying a symptom
        if entity_label == "SEVERITY":
            # Look ahead to see if there's a symptom nearby
            remaining_text = doc_text[entity_start + len(entity_text):].strip()
            # If there's text after and it starts with a letter, it might be modifying something
            if remaining_text and remaining_text[0].isalpha():
                return False  # Keep it, it's modifying something
        
        return True  # Filter it out
    
    return False  # Don't filter


def trim_stopwords_from_entity(entity_text: str, entity_start: int, entity_end: int) -> tuple[str, int, int]:
    """
    Trim stopwords from the beginning and end of an entity.
    
    Returns:
        tuple: (cleaned_text, new_start, new_end)
    """
    words = entity_text.split()
    if not words:
        return entity_text, entity_start, entity_end
    
    # Track position adjustments
    start_offset = 0
    end_offset = 0
    
    # Trim from the beginning
    while words and words[0].lower() in STOPWORDS_TO_FILTER:
        removed_word = words.pop(0)
        start_offset += len(removed_word)
        # Account for space after the word
        if words:
            start_offset += 1
    
    # Trim from the end
    while words and words[-1].lower() in STOPWORDS_TO_FILTER:
        removed_word = words.pop()
        end_offset += len(removed_word)
        # Account for space before the word
        if words:
            end_offset += 1
    
    if not words:
        # All words were stopwords
        return "", entity_start, entity_end
    
    cleaned_text = " ".join(words)
    new_start = entity_start + start_offset
    new_end = entity_end - end_offset
    
    return cleaned_text, new_start, new_end


def detect_negation_manual(text: str, entity_start: int, entity_end: int) -> tuple[bool, Optional[str]]:
    """
    Manual negation detection with scope breakers.
    
    Returns:
        tuple: (is_negated, negation_cue)
    """
    # Look 50 characters before the entity
    search_start = max(0, entity_start - 50)
    context_before = text[search_start:entity_start].lower()
    
    # Check for scope breakers between negation and entity
    entity_text = text[entity_start:entity_end]
    
    # Find negation cues
    for pattern in NEGATION_PATTERNS:
        matches = list(re.finditer(pattern, context_before, re.IGNORECASE))
        if matches:
            # Get the last match (closest to entity)
            last_match = matches[-1]
            negation_cue = last_match.group()
            
            # Check if there's a scope breaker between negation and entity
            text_between = context_before[last_match.end():]
            has_scope_breaker = any(re.search(breaker, text_between, re.IGNORECASE) for breaker in SCOPE_BREAKERS)
            
            if not has_scope_breaker:
                return True, negation_cue
    
    return False, None


def detect_negation_negspacy(doc, entity) -> tuple[bool, Optional[str]]:
    """
    Detect negation using negspacy (negex component).
    
    Returns:
        tuple: (is_negated, negation_cue)
    """
    try:
        # Find the span in the doc
        span = doc.char_span(entity.start, entity.end, alignment_mode="expand")
        
        if span is None:
            return False, None
        
        # Check if any token in the span is negated
        for token in span:
            if hasattr(token._, 'negex') and token._.negex:
                # Find the negation cue
                # Look backwards for negation words
                for i in range(max(0, token.i - 5), token.i):
                    if doc[i].text.lower() in ["no", "not", "never", "without", "dont", "doesn't", "didn't"]:
                        return True, doc[i].text.lower()
                return True, "negated"
    except Exception:
        # If negex fails, return False
        pass
    
    return False, None


def process_entities(doc, text: str) -> List[Entity]:
    """
    Process entities with negation detection and stopword filtering.
    
    Steps:
    1. Extract all entities from doc
    2. Detect negation using both manual and negspacy methods
    3. Trim stopwords from entity boundaries
    4. Filter out entities that are entirely stopwords
    5. Remove negated entities from output
    """
    entities = []
    
    for ent in doc.ents:
        # Check negation first
        is_negated_manual, cue_manual = detect_negation_manual(text, ent.start_char, ent.end_char)
        is_negated_negspacy, cue_negspacy = detect_negation_negspacy(doc, Entity(
            text=ent.text,
            label=ent.label_,
            start=ent.start_char,
            end=ent.end_char
        ))
        
        # If either method detects negation, skip this entity
        if is_negated_manual or is_negated_negspacy:
            continue
        
        # Trim stopwords from entity boundaries
        cleaned_text, new_start, new_end = trim_stopwords_from_entity(
            ent.text, ent.start_char, ent.end_char
        )
        
        # Skip if entity is empty after trimming
        if not cleaned_text or not cleaned_text.strip():
            continue
        
        # Create entity object with cleaned text
        entity = Entity(
            text=cleaned_text,
            label=ent.label_,
            start=new_start,
            end=new_end
        )
        
        # Filter if entire entity is a stopword
        if should_filter_entity(entity.text, entity.label, text, entity.start):
            continue
        
        entities.append(entity)
    
    return entities


# ============================================================================
# LIFESPAN CONTEXT MANAGER
# ============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for loading model on startup.
    """
    global nlp
    
    try:
        print("🔄 Loading spaCy model...")
        
        # Try to load trained model first, fallback to base model
        model_path = "models/medical_ner_model"
        try:
            nlp = spacy.load(model_path)
            print(f"✅ Loaded trained model from {model_path}")
        except (OSError, IOError, FileNotFoundError):
            # Fallback to base model (for deployment without trained model)
            print(f"⚠️  Trained model not found at {model_path}")
            nlp = spacy.load("en_core_web_md")
            print("✅ Loaded base model: en_core_web_md")
            print("⚠️  Using base model without custom training")
        
        print("✅ Model loaded successfully")
        
        # Add sentencizer (required for negex)
        if "sentencizer" not in nlp.pipe_names:
            nlp.add_pipe("sentencizer", before="ner")
            print("✅ Sentencizer added")
        
        # Load entity ruler patterns
        patterns_path = "patterns/entity_ruler_patterns.json"
        try:
            with open(patterns_path, 'r', encoding='utf-8') as f:
                patterns_data = json.load(f)
            
            # Create entity ruler patterns
            patterns = []
            for disease in patterns_data.get("diseases", []):
                patterns.append({"label": "DISEASE", "pattern": disease})
            for symptom in patterns_data.get("symptoms", []):
                patterns.append({"label": "SYMPTOM", "pattern": symptom})
            for severity in patterns_data.get("severities", []):
                patterns.append({"label": "SEVERITY", "pattern": severity})
            for duration in patterns_data.get("durations", []):
                patterns.append({"label": "DURATION", "pattern": duration})
            
            # Add entity ruler with overwrite mode
            if "entity_ruler" not in nlp.pipe_names:
                ruler = nlp.add_pipe("entity_ruler", before="ner", config={"overwrite_ents": True})
                ruler.add_patterns(patterns)
                print(f"✅ Entity Ruler added with {len(patterns)} patterns")
                print(f"   - Diseases: {len(patterns_data.get('diseases', []))}")
                print(f"   - Symptoms: {len(patterns_data.get('symptoms', []))}")
                print(f"   - Severities: {len(patterns_data.get('severities', []))}")
                print(f"   - Durations: {len(patterns_data.get('durations', []))}")
                print(f"   - Total: {len(patterns)} patterns")
                print(f"   - Overwrite mode: ON (Entity Ruler takes priority)")
            
        except FileNotFoundError:
            print(f"⚠️  Pattern file not found: {patterns_path}")
        except Exception as e:
            print(f"⚠️  Error loading patterns: {e}")
        
        # Add negation detection (negex) - optional
        try:
            if "negex" not in nlp.pipe_names:
                import negspacy
                # Configure negex with expanded patterns
                nlp.add_pipe(
                    "negex",
                    config={
                        "neg_termset": {
                            "preceding_negations": [
                                "no", "not", "never", "without", "absent", "denies",
                                "dont", "doesn't", "didn't", "won't", "wouldn't",
                                "can't", "cannot", "couldn't", "isn't", "aren't",
                                "wasn't", "weren't", "hasn't", "haven't", "hadn't",
                                "shouldn't", "negative for", "free of", "free from"
                            ],
                            "following_negations": ["denied", "absent", "negative"],
                            "termination": ["but", "bt", "however", "only", "except", "although", "though", "yet", "still"]
                        },
                        "chunk_prefix": ["no", "not", "never", "without", "dont", "doesn't", "didn't"]
                    }
                )
                print("✅ Negation detection (negex) added")
        except Exception as e:
            print(f"⚠️  Could not add negation detection (using manual fallback): {e}")
        
        # Print pipeline
        print(f"📋 Pipeline: {nlp.pipe_names}")
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        raise
    
    yield
    
    # Cleanup (if needed)
    print("🔄 Shutting down...")


# ============================================================================
# FASTAPI APP
# ============================================================================
app = FastAPI(
    title="Medical NER API",
    description="Named Entity Recognition for medical text with negation detection",
    version="1.0.0",
    lifespan=lifespan
)


# ============================================================================
# ENDPOINTS
# ============================================================================
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Medical NER API",
        "version": "1.0.0",
        "endpoints": {
            "predict": "/predict",
            "batch_predict": "/batch-predict",
            "health": "/health"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": nlp is not None,
        "pipeline": nlp.pipe_names if nlp else []
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Predict entities in a single text.
    
    Features:
    - Entity extraction with Entity Ruler patterns
    - Negation detection (negated entities are removed)
    - Stopword filtering
    """
    if nlp is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Process text
        doc = nlp(request.text)
        
        # Extract and process entities
        entities = process_entities(doc, request.text)
        
        return PredictionResponse(
            text=request.text,
            entities=entities,
            entity_count=len(entities)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/batch-predict", response_model=BatchPredictionResponse)
async def batch_predict(request: BatchPredictionRequest):
    """
    Predict entities in multiple texts.
    
    Features:
    - Batch processing for efficiency
    - Entity extraction with Entity Ruler patterns
    - Negation detection (negated entities are removed)
    - Stopword filtering
    """
    if nlp is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        predictions = []
        
        for text in request.texts:
            # Process text
            doc = nlp(text)
            
            # Extract and process entities
            entities = process_entities(doc, text)
            
            predictions.append(PredictionResponse(
                text=text,
                entities=entities,
                entity_count=len(entities)
            ))
        
        return BatchPredictionResponse(
            predictions=predictions,
            total_texts=len(request.texts)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")


# ============================================================================
# MAIN
# ============================================================================
# MAIN
# ============================================================================
if __name__ == "__main__":
    import uvicorn
    import os
    
    # Get port from environment variable (for Render deployment) or use default
    port = int(os.getenv("PORT", 8001))
    
    print("🚀 Starting Medical NER API...")
    print(f"📍 Server will be available at: http://localhost:{port}")
    print(f"📖 API docs: http://localhost:{port}/docs")
    print("🔄 Auto-reload enabled (reload_delay=2s)")
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        reload_delay=2
    )
