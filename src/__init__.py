"""
Medical NER Model Package
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .train_ner_model import train_ner_model
from .inference import load_model, extract_entities, find_matching_drugs

__all__ = [
    "train_ner_model",
    "load_model",
    "extract_entities",
    "find_matching_drugs",
]
