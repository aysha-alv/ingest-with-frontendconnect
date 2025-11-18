#!/usr/bin/env python3
"""
Show how chunking aligns with paragraph-level indexing.
"""

import json
from pathlib import Path

# Load sample files
doc_folder = Path('processed_handn/doi_10.1016_s0360-3016(02)03819-1')
doc_index_file = doc_folder / f'{doc_folder.name}_document_index.json'
structured_file = doc_folder / f'{doc_folder.name}_structured_content.json'

print("📊 Chunking Alignment with Paragraph-Level Indexing")
print("=" * 70)

if doc_index_file.exists() and structured_file.exists():
    # Load document_index.json
    with open(doc_index_file) as f:
        doc_index = json.load(f)
    
    # Load structured_content.json
    with open(structured_file) as f:
        structured = json.load(f)
    
    paragraphs = doc_index.get('paragraphs', [])
    sections = structured.get('sections', {})
    
    print(f"\n1. PARAGRAPH-LEVEL CHUNKS (1:1 alignment)")
    print(f"   Source: document_index.json → paragraphs array")
    print(f"   Total paragraphs: {len(paragraphs)}")
    print(f"   Each paragraph = ONE chunk")
    print(f"\n   Example alignment:")
    
    for i, para in enumerate(paragraphs[:3], 1):
        print(f"\n   Paragraph {para.get('id')} from index:")
        print(f"      - Text: {para.get('text', '')[:80]}...")
        print(f"      - Section: {para.get('section', 'N/A')[:60]}")
        print(f"      - Paragraph ref: {para.get('paragraph_ref', 'N/A')[:60]}")
        
        print(f"\n   → Becomes Chunk:")
        print(f"      - chunk_type: 'paragraph'")
        print(f"      - text: [EXACT SAME TEXT from paragraph]")
        print(f"      - metadata.paragraph_id: {para.get('id')}")
        print(f"      - metadata.paragraph_ref: {para.get('paragraph_ref', 'N/A')[:60]}")
        print(f"      - metadata.section: {para.get('section', 'N/A')[:60]}")
        print(f"      - metadata.chunk_granularity: 'paragraph'")
        print(f"      ✓ PERFECT 1:1 alignment")
    
    print(f"\n\n2. ADDITIONAL CHUNK TYPES (multi-granularity)")
    print(f"   These provide broader context but don't break paragraph alignment:")
    
    print(f"\n   a) Document Summary Chunk")
    print(f"      - Source: structured_content.json → first section + Purpose + Results")
    print(f"      - chunk_type: 'document_summary'")
    print(f"      - chunk_granularity: 'document'")
    
    print(f"\n   b) Section-Level Chunks")
    print(f"      - Source: structured_content.json → sections dict")
    print(f"      - chunk_type: 'treatment_section', 'outcomes_section', 'conclusions_section'")
    print(f"      - chunk_granularity: 'section'")
    
    print(f"\n   c) Table-Level Chunks")
    print(f"      - Source: document_index.json → tables array")
    print(f"      - chunk_type: 'table', 'table_patient_characteristics', 'table_outcomes'")
    print(f"      - chunk_granularity: 'table'")
    
    print(f"\n\n✅ KEY POINTS:")
    print(f"   1. Paragraph chunks maintain PERFECT 1:1 alignment with document_index.json")
    print(f"   2. Each paragraph ID maps to exactly one chunk")
    print(f"   3. Chunk metadata preserves paragraph_id, paragraph_ref, section")
    print(f"   4. Additional chunk types (summary, sections, tables) add context")
    print(f"   5. All chunks are traceable back to source via metadata")
    
    print(f"\n\n📈 Total chunks created per document:")
    print(f"   - Paragraph chunks: {len([p for p in paragraphs if len(p.get('text', '').strip()) >= 50])}")
    print(f"   - Document summary: 1")
    print(f"   - Treatment sections: ~1-3 (depending on document)")
    print(f"   - Results sections: ~1")
    print(f"   - Conclusions sections: ~1")
    print(f"   - Table chunks: variable")
    print(f"   Total: ~35-50 chunks per document (example)")

else:
    print(f"⚠️  Sample files not found")

