#!/usr/bin/env python3
"""
Upload all processed document folders (by cancer type) to GCP bucket.
"""

import sys
from pathlib import Path
from sync_to_gcp import GCPBucketSync

# Folders to upload
cancer_type_folders = [
    "processed_prostate",
    "processed_gyn",
    "processed_gi",
    "processed_gu",
    "processed_handn",
    "processed_sarcoma",
    "processed_benign",
    "processed_radiationoncology"
]

def main():
    print("="*70)
    print("UPLOADING ALL PROCESSED DOCUMENTS TO GCP")
    print("="*70)
    print()
    
    sync = GCPBucketSync()
    base_dir = Path(".")
    
    total_uploaded = 0
    total_skipped = 0
    total_failed = 0
    
    for folder_name in cancer_type_folders:
        folder_path = base_dir / folder_name
        
        if not folder_path.exists():
            print(f"⏭️  Skipping {folder_name} (folder doesn't exist)")
            continue
        
        if not any(folder_path.iterdir()):
            print(f"⏭️  Skipping {folder_name} (folder is empty)")
            continue
        
        print(f"\n📁 Uploading {folder_name}...")
        print("-" * 70)
        
        try:
            # Upload folder to GCP with proper prefix
            # Structure: processed_documents/{cancer_type_folder}/{doc_folder}/...
            stats = sync.sync_folder(str(folder_path), gcp_prefix=f"processed_documents/{folder_name}")
            
            total_uploaded += stats['uploaded']
            total_skipped += stats['skipped']
            total_failed += stats['failed']
            
            print(f"✓ {folder_name}: Uploaded {stats['uploaded']}, Skipped {stats['skipped']}, Failed {stats['failed']}")
            
        except Exception as e:
            print(f"✗ Error uploading {folder_name}: {e}")
            total_failed += 1
    
    print("\n" + "="*70)
    print("UPLOAD SUMMARY")
    print("="*70)
    print(f"Total uploaded: {total_uploaded} files")
    print(f"Total skipped: {total_skipped} files")
    print(f"Total failed: {total_failed} files")
    print("="*70)
    print("\n✓ Upload complete! Now run: python embed_documents.py --gcp")

if __name__ == "__main__":
    main()

