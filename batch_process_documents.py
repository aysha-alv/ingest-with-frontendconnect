#!/usr/bin/env python3
"""
Batch Document Processor

Process multiple PDF documents and organize outputs per document.
Each document gets its own folder with all outputs.
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()


class BatchDocumentProcessor:
    """Process multiple documents in batch."""

    def __init__(self, input_dir: str, output_base_dir: str = "processed_documents"):
        """
        Initialize batch processor.
        
        Args:
            input_dir: Directory containing PDF files
            output_base_dir: Base directory for all processed outputs
        """
        self.input_dir = Path(input_dir)
        self.output_base_dir = Path(output_base_dir)
        self.output_base_dir.mkdir(exist_ok=True)
        
        # Find all PDF files
        self.pdf_files = list(self.input_dir.glob("*.pdf"))
        
        print(f"✓ Found {len(self.pdf_files)} PDF files in {input_dir}")

    def process_all(self, skip_existing: bool = True) -> Dict:
        """
        Process all PDF files.
        
        Args:
            skip_existing: Skip documents that already have output folders
            
        Returns:
            Summary of processing results
        """
        results = {
            "total_documents": len(self.pdf_files),
            "processed": 0,
            "skipped": 0,
            "failed": 0,
            "documents": []
        }
        
        print("\n" + "="*70)
        print("BATCH DOCUMENT PROCESSING")
        print("="*70)
        print(f"Total documents: {len(self.pdf_files)}")
        print(f"Output directory: {self.output_base_dir}")
        print("="*70 + "\n")
        
        for i, pdf_file in enumerate(self.pdf_files, 1):
            doc_name = pdf_file.stem
            output_dir = self.output_base_dir / doc_name
            
            print(f"\n[{i}/{len(self.pdf_files)}] Processing: {pdf_file.name}")
            print("-" * 70)
            
            # Check if already processed
            if skip_existing and output_dir.exists():
                # Check if it has the key files
                required_files = [
                    output_dir / f"{doc_name}_tables.json",
                    output_dir / f"{doc_name}_document_index.json"
                ]
                
                if all(f.exists() for f in required_files):
                    print(f"⏭️  Skipping (already processed)")
                    results["skipped"] += 1
                    results["documents"].append({
                        "name": doc_name,
                        "status": "skipped",
                        "output_dir": str(output_dir)
                    })
                    continue
            
            # Process document
            try:
                from process_document_complete import CompleteDocumentProcessor
                
                processor = CompleteDocumentProcessor(str(pdf_file))
                result = processor.process_complete()
                
                results["processed"] += 1
                results["documents"].append({
                    "name": doc_name,
                    "status": "success",
                    "output_dir": str(output_dir),
                    "files": result.get("files", {})
                })
                
                print(f"✓ Successfully processed: {doc_name}")
                
            except Exception as e:
                print(f"✗ Failed to process {doc_name}: {e}")
                results["failed"] += 1
                results["documents"].append({
                    "name": doc_name,
                    "status": "failed",
                    "error": str(e)
                })
        
        # Save batch summary
        self._save_batch_summary(results)
        
        return results

    def _save_batch_summary(self, results: Dict):
        """Save batch processing summary."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_file = self.output_base_dir / f"_BATCH_SUMMARY_{timestamp}.json"
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Also create human-readable summary
        txt_summary_file = self.output_base_dir / f"_BATCH_SUMMARY_{timestamp}.txt"
        
        summary_text = f"""
{'='*70}
BATCH PROCESSING SUMMARY
{'='*70}

Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Input Directory: {self.input_dir}
Output Directory: {self.output_base_dir}

{'='*70}
STATISTICS
{'='*70}

Total Documents: {results['total_documents']}
Successfully Processed: {results['processed']}
Skipped (Already Processed): {results['skipped']}
Failed: {results['failed']}

Success Rate: {(results['processed'] / results['total_documents'] * 100):.1f}%

{'='*70}
PROCESSED DOCUMENTS
{'='*70}

"""
        
        for doc in results['documents']:
            status_icon = "✓" if doc['status'] == 'success' else "⏭️" if doc['status'] == 'skipped' else "✗"
            summary_text += f"{status_icon} {doc['name']}\n"
            summary_text += f"   Status: {doc['status']}\n"
            if doc['status'] == 'success' or doc['status'] == 'skipped':
                summary_text += f"   Output: {doc.get('output_dir', 'N/A')}\n"
            elif doc['status'] == 'failed':
                summary_text += f"   Error: {doc.get('error', 'Unknown error')}\n"
            summary_text += "\n"
        
        summary_text += f"""
{'='*70}
OUTPUT STRUCTURE
{'='*70}

{self.output_base_dir}/
├── Document_1/
│   ├── Document_1_structured_content.json
│   ├── Document_1_pixtral_content.txt
│   ├── Document_1_document_index.json
│   ├── Document_1_tables.json
│   ├── Document_1_table_dictionaries.json
│   ├── Document_1_SUMMARY.txt
│   └── tables_csv/
│       ├── Page5_Table_1_*.csv
│       └── ...
├── Document_2/
│   └── ...
└── Document_N/
    └── ...

cache/
├── Document_1_processed_content.json
├── Document_2_processed_content.json
└── ...

{'='*70}
NEXT STEPS
{'='*70}

1. Review individual document summaries:
   - Check each Document_Name/Document_Name_SUMMARY.txt

2. Validate table extractions:
   - Review CSV files in each document's tables_csv/ folder

3. Run extractors on all documents:
   - Use cache/Document_Name_processed_content.json files

4. Aggregate results across documents:
   - Load all table_dictionaries.json files
   - Compare outcomes, patient characteristics, etc.

{'='*70}
"""
        
        with open(txt_summary_file, 'w', encoding='utf-8') as f:
            f.write(summary_text)
        
        print(f"\n✓ Batch summary saved:")
        print(f"  - {summary_file}")
        print(f"  - {txt_summary_file}")


def main():
    """Main function for batch processing."""
    import sys
    
    # Get input directory
    if len(sys.argv) > 1:
        input_dir = sys.argv[1]
    else:
        # Try to get from environment variable
        input_dir = os.getenv('BATCH_INPUT_DIR')
        if not input_dir:
            input_dir = input("Enter directory containing PDF files: ").strip()
    
    if not Path(input_dir).exists():
        print(f"✗ Directory not found: {input_dir}")
        return
    
    # Initialize batch processor
    processor = BatchDocumentProcessor(input_dir)
    
    if len(processor.pdf_files) == 0:
        print("✗ No PDF files found in directory")
        return
    
    # Confirm before processing
    print(f"\nReady to process {len(processor.pdf_files)} documents.")
    response = input("Continue? (y/n): ").strip().lower()
    
    if response != 'y':
        print("Cancelled.")
        return
    
    # Process all documents
    results = processor.process_all(skip_existing=True)
    
    # Auto-sync to GCP if configured
    if os.getenv('AUTO_SYNC_GCP', '').lower() in ['true', '1', 'yes']:
        print("\n" + "="*70)
        print("AUTO-SYNCING TO GCP BUCKET")
        print("="*70)
        
        try:
            from sync_to_gcp import GCPBucketSync
            
            sync = GCPBucketSync()
            sync_stats = sync.sync_folder("processed_documents")
            
            print(f"\n✓ Auto-sync to GCP complete!")
            print(f"  Uploaded: {sync_stats['uploaded']} files")
            print(f"  Skipped: {sync_stats['skipped']} files")
            print(f"  Total size: {sync_stats['total_size_mb']:.2f} MB")
            
        except Exception as e:
            print(f"\n⚠️  Auto-sync to GCP failed: {e}")
            print("Continuing without sync...")
    
    # Print final summary
    print("\n" + "="*70)
    print("BATCH PROCESSING COMPLETE")
    print("="*70)
    print(f"\nTotal: {results['total_documents']}")
    print(f"✓ Processed: {results['processed']}")
    print(f"⏭️  Skipped: {results['skipped']}")
    print(f"✗ Failed: {results['failed']}")
    
    if results['failed'] > 0:
        print("\nFailed documents:")
        for doc in results['documents']:
            if doc['status'] == 'failed':
                print(f"  - {doc['name']}: {doc.get('error', 'Unknown error')}")
    
    print(f"\n✓ All outputs saved to: {processor.output_base_dir}")
    print(f"✓ Check _BATCH_SUMMARY_*.txt for details")


if __name__ == "__main__":
    main()
