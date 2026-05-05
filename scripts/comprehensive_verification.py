"""
Comprehensive verification of all training data:
1. Check for duplicate sentences
2. Check for overlapping entities
3. Check for missing entity labels
4. Check for inconsistent disease labels
5. Check grammar issues
6. Verify entity offsets
"""

import json
from pathlib import Path
from collections import Counter, defaultdict

def check_duplicates(training_dir):
    """Check for duplicate sentences across all files"""
    print("\n" + "="*80)
    print("1. CHECKING FOR DUPLICATES")
    print("="*80)
    
    all_texts = []
    text_to_files = defaultdict(list)
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text']
            all_texts.append(text)
            text_to_files[text].append(file.stem)
    
    # Find duplicates
    text_counts = Counter(all_texts)
    duplicates = {text: count for text, count in text_counts.items() if count > 1}
    
    print(f"   Total sentences: {len(all_texts)}")
    print(f"   Unique sentences: {len(text_counts)}")
    print(f"   Duplicate sentences: {len(duplicates)}")
    
    if duplicates:
        print("\n   ⚠️  Duplicates found:")
        for text, count in list(duplicates.items())[:5]:
            print(f"      '{text}' appears {count} times")
            print(f"         in files: {', '.join(text_to_files[text])}")
    else:
        print("   ✅ No duplicates found")
    
    return len(duplicates)

def check_overlapping_entities(training_dir):
    """Check for overlapping entities"""
    print("\n" + "="*80)
    print("2. CHECKING FOR OVERLAPPING ENTITIES")
    print("="*80)
    
    overlaps = []
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for i, item in enumerate(data):
            entities = sorted(item['entities'], key=lambda x: x['start'])
            for j in range(len(entities) - 1):
                if entities[j]['end'] > entities[j+1]['start']:
                    overlaps.append({
                        'file': file.stem,
                        'text': item['text'],
                        'entity1': entities[j],
                        'entity2': entities[j+1]
                    })
    
    print(f"   Overlapping entities found: {len(overlaps)}")
    
    if overlaps:
        print("\n   ⚠️  Overlaps:")
        for overlap in overlaps[:3]:
            print(f"      File: {overlap['file']}")
            print(f"      Text: {overlap['text']}")
            print(f"      Entity 1: {overlap['entity1']}")
            print(f"      Entity 2: {overlap['entity2']}")
    else:
        print("   ✅ No overlapping entities")
    
    return len(overlaps)

def check_missing_labels(training_dir):
    """Check for potentially missing entity labels"""
    print("\n" + "="*80)
    print("3. CHECKING FOR MISSING LABELS")
    print("="*80)
    
    severity_words = {'mild', 'moderate', 'severe', 'acute', 'chronic'}
    missing = []
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text'].lower()
            entities = item['entities']
            
            # Count severity words in text
            text_words = text.split()
            severity_in_text = sum(1 for w in text_words if w in severity_words)
            
            # Count severity labels
            severity_labels = sum(1 for e in entities if e['label'] == 'SEVERITY')
            
            if severity_in_text > severity_labels:
                missing.append({
                    'file': file.stem,
                    'text': item['text'],
                    'in_text': severity_in_text,
                    'labeled': severity_labels
                })
    
    print(f"   Sentences with potential missing labels: {len(missing)}")
    
    if missing:
        print("\n   ⚠️  Potential missing labels:")
        for m in missing[:5]:
            print(f"      File: {m['file']}")
            print(f"      Text: {m['text']}")
            print(f"      Severity words in text: {m['in_text']}, labeled: {m['labeled']}")
    else:
        print("   ✅ All severity words appear to be labeled")
    
    return len(missing)

def check_disease_consistency(training_dir):
    """Check for symptoms labeled as diseases"""
    print("\n" + "="*80)
    print("4. CHECKING DISEASE LABEL CONSISTENCY")
    print("="*80)
    
    symptoms_not_diseases = {
        'inflammation', 'bedwetting', 'post-surgical inflammation',
        'eye fatigue', 'cold intolerance', 'inattention', 'agitation',
        'fatigue', 'weakness', 'pain', 'nausea', 'dizziness', 'headache',
        'fever', 'chills', 'sweating', 'tremor', 'confusion', 'anxiety',
        'insomnia', 'drowsiness', 'irritability', 'restlessness'
    }
    
    issues = []
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text']
            for entity in item['entities']:
                if entity['label'] == 'DISEASE':
                    span = text[entity['start']:entity['end']].lower().strip()
                    if span in symptoms_not_diseases:
                        issues.append({
                            'file': file.stem,
                            'text': text,
                            'span': span
                        })
    
    print(f"   Symptoms labeled as DISEASE: {len(issues)}")
    
    if issues:
        print("\n   ⚠️  Inconsistent labels:")
        for issue in issues[:5]:
            print(f"      File: {issue['file']}")
            print(f"      '{issue['span']}' in: {issue['text']}")
    else:
        print("   ✅ All disease labels are consistent")
    
    return len(issues)

def check_grammar_issues(training_dir):
    """Check for common grammar issues"""
    print("\n" + "="*80)
    print("5. CHECKING GRAMMAR ISSUES")
    print("="*80)
    
    issues = []
    
    grammar_patterns = [
        ('for for', 'double "for"'),
        ('for and', 'broken pattern'),
        ('with and', 'broken pattern'),
        ('for since', 'mixed duration'),
        ('since for', 'mixed duration'),
        ('  ', 'double space')
    ]
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text']
            for pattern, description in grammar_patterns:
                if pattern in text:
                    issues.append({
                        'file': file.stem,
                        'text': text,
                        'issue': description
                    })
    
    print(f"   Grammar issues found: {len(issues)}")
    
    if issues:
        print("\n   ⚠️  Grammar issues:")
        for issue in issues[:5]:
            print(f"      File: {issue['file']}")
            print(f"      Issue: {issue['issue']}")
            print(f"      Text: {issue['text']}")
    else:
        print("   ✅ No grammar issues found")
    
    return len(issues)

def check_entity_offsets(training_dir):
    """Verify entity offsets are correct"""
    print("\n" + "="*80)
    print("6. CHECKING ENTITY OFFSETS")
    print("="*80)
    
    offset_errors = []
    
    for file in training_dir.glob('*.json'):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for item in data:
            text = item['text']
            for entity in item['entities']:
                start = entity['start']
                end = entity['end']
                
                # Check if offsets are within text bounds
                if start < 0 or end > len(text) or start >= end:
                    offset_errors.append({
                        'file': file.stem,
                        'text': text,
                        'entity': entity,
                        'error': 'out of bounds'
                    })
                else:
                    # Verify the span makes sense
                    span = text[start:end]
                    if not span.strip():
                        offset_errors.append({
                            'file': file.stem,
                            'text': text,
                            'entity': entity,
                            'error': 'empty span'
                        })
    
    print(f"   Entity offset errors: {len(offset_errors)}")
    
    if offset_errors:
        print("\n   ⚠️  Offset errors:")
        for error in offset_errors[:5]:
            print(f"      File: {error['file']}")
            print(f"      Error: {error['error']}")
            print(f"      Text: {error['text']}")
            print(f"      Entity: {error['entity']}")
    else:
        print("   ✅ All entity offsets are correct")
    
    return len(offset_errors)

def check_file_statistics(training_dir):
    """Show statistics for each file"""
    print("\n" + "="*80)
    print("7. FILE STATISTICS")
    print("="*80)
    
    print(f"\n{'File':<40s} {'Sentences':>10s} {'Entities':>10s} {'Avg/Sent':>10s}")
    print("-"*80)
    
    total_sentences = 0
    total_entities = 0
    
    for file in sorted(training_dir.glob('*.json')):
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        sentences = len(data)
        entities = sum(len(item['entities']) for item in data)
        avg = entities / sentences if sentences > 0 else 0
        
        total_sentences += sentences
        total_entities += entities
        
        print(f"{file.stem:<40s} {sentences:>10d} {entities:>10d} {avg:>10.1f}")
    
    print("-"*80)
    avg_total = total_entities / total_sentences if total_sentences > 0 else 0
    print(f"{'TOTAL':<40s} {total_sentences:>10d} {total_entities:>10d} {avg_total:>10.1f}")

def main():
    print("="*80)
    print("COMPREHENSIVE TRAINING DATA VERIFICATION")
    print("="*80)
    
    training_dir = Path('data/training')
    
    # Run all checks
    duplicates = check_duplicates(training_dir)
    overlaps = check_overlapping_entities(training_dir)
    missing = check_missing_labels(training_dir)
    disease_issues = check_disease_consistency(training_dir)
    grammar = check_grammar_issues(training_dir)
    offset_errors = check_entity_offsets(training_dir)
    
    # Show statistics
    check_file_statistics(training_dir)
    
    # Final summary
    print("\n" + "="*80)
    print("VERIFICATION SUMMARY")
    print("="*80)
    
    total_issues = duplicates + overlaps + missing + disease_issues + grammar + offset_errors
    
    print(f"\n   Duplicate sentences: {duplicates}")
    print(f"   Overlapping entities: {overlaps}")
    print(f"   Missing labels: {missing}")
    print(f"   Disease label issues: {disease_issues}")
    print(f"   Grammar issues: {grammar}")
    print(f"   Offset errors: {offset_errors}")
    print(f"\n   TOTAL ISSUES: {total_issues}")
    
    if total_issues == 0:
        print("\n   ✅ ALL CHECKS PASSED - DATA IS PRODUCTION READY!")
    else:
        print(f"\n   ⚠️  {total_issues} issues found - review needed")
    
    print("="*80)

if __name__ == "__main__":
    main()
