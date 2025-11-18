#!/usr/bin/env python3
"""
Complete Document Processor

Processes a clinical trial PDF document and generates all outputs:
1. Mistral OCR structured content
2. Pixtral detailed content
3. Document index
4. Extracted tables (JSON)
5. Extracted tables (CSV)
6. Extracted figures/charts
7. Table dictionaries
8. Processed content cache

All outputs saved in one organized folder per document.
"""

import json
import os
import csv
import base64
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from io import BytesIO
from dotenv import load_dotenv

load_dotenv()


class CompleteDocumentProcessor:
    """Process entire document and generate all outputs."""

    def __init__(self, pdf_path: str):
        """Initialize with PDF path."""
        import openai
        from mistralai import Mistral
        
        # Initialize OpenAI client
        openai_api_key = os.getenv('OPENAI_API_KEY')
        if not openai_api_key:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY in .env file.")
        
        self.openai_client = openai.OpenAI(api_key=openai_api_key)
        self.openai_model = os.getenv('OPENAI_MODEL', 'gpt-4o')
        
        # Initialize Mistral client
        mistral_api_key = os.getenv('MISTRAL_API_KEY')
        if not mistral_api_key:
            raise ValueError("Mistral API key not found. Please set MISTRAL_API_KEY in .env file.")
        
        self.mistral_client = Mistral(api_key=mistral_api_key)
        self.mistral_model = os.getenv('MISTRAL_MODEL', 'pixtral-large-latest')
        self.mistral_ocr_model = os.getenv('MISTRAL_OCR_MODEL', 'mistral-ocr-latest') #####todo update to the correct model
        self.pdf_path = pdf_path
        self.doc_name = Path(pdf_path).stem
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create output directory for this document
        self.output_dir = Path("processed_documents") / self.doc_name
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Storage for extracted data
        self.structured_content = {}
        self.pixtral_content = ""
        self.document_index = {}
        self.extracted_tables = []
        self.extracted_figures = []
        
        print(f"✓ Initialized Complete Document Processor")
        print(f"  Document: {self.doc_name}")
        print(f"  Output directory: {self.output_dir}")

    def process_complete(self) -> Dict:
        """
        Process entire document and generate all outputs.
        
        Returns summary of all generated files.
        """
        print("\n" + "="*70)
        print("COMPLETE DOCUMENT PROCESSING")
        print("="*70)
        print(f"Document: {self.doc_name}")
        print(f"Timestamp: {self.timestamp}")
        print("="*70)
        
        generated_files = {
            "document": self.doc_name,
            "timestamp": self.timestamp,
            "output_directory": str(self.output_dir),
            "files": {}
        }
        
        # Phase 1: Mistral OCR - Structured Content
        print("\n📄 PHASE 1: Extracting structured content (Mistral OCR)...")
        self.structured_content = self._extract_with_mistral_ocr()
        ocr_file = self._save_structured_content()
        generated_files["files"]["structured_content"] = str(ocr_file)
        
        # Phase 2: Pixtral - Detailed Content
        print("\n🔍 PHASE 2: Extracting detailed content (Pixtral)...")
        self.pixtral_content = self._extract_with_pixtral()
        pixtral_file = self._save_pixtral_content()
        generated_files["files"]["pixtral_content"] = str(pixtral_file)
        
        # Phase 3: Document Indexing
        print("\n📇 PHASE 3: Creating document index...")
        self.document_index = self._create_document_index()
        index_file = self._save_document_index()
        generated_files["files"]["document_index"] = str(index_file)
        
        # Phase 4: Extract Tables and Figures
        print("\n📊 PHASE 4: Extracting tables and figures...")
        self._extract_tables_and_figures()
        tables_json_file = self._save_tables_json()
        generated_files["files"]["tables_json"] = str(tables_json_file)
        
        # Phase 5: Save Tables as CSV
        print("\n📋 PHASE 5: Saving tables as CSV...")
        csv_files = self._save_tables_as_csv()
        generated_files["files"]["tables_csv"] = csv_files
        
        # Phase 6: Create Table Dictionaries
        print("\n🗂️  PHASE 6: Creating table dictionaries...")
        dict_file = self._create_table_dictionaries()
        generated_files["files"]["table_dictionaries"] = str(dict_file)
        
        # Phase 7: Save Complete Processed Content (for cache)
        print("\n💾 PHASE 7: Saving complete processed content to cache...")
        cache_file = self._save_processed_content_to_cache()
        generated_files["files"]["processed_content_cache"] = str(cache_file)
        
        # Phase 8: Generate Summary Report
        print("\n📝 PHASE 8: Generating summary report...")
        summary_file = self._generate_summary_report(generated_files)
        generated_files["files"]["summary_report"] = str(summary_file)
        
        # Phase 9: Auto-sync to GCP (if enabled)
        if os.getenv('AUTO_SYNC_GCP', '').lower() in ['true', '1', 'yes']:
            print("\n☁️  PHASE 9: Auto-syncing to GCP bucket...")
            try:
                from sync_to_gcp import GCPBucketSync
                
                sync = GCPBucketSync()
                sync_stats = sync.sync_document(self.doc_name)
                
                print(f"  ✓ Synced to GCP: {sync_stats['uploaded']} files uploaded")
                generated_files["gcp_sync"] = sync_stats
                
            except Exception as e:
                print(f"  ⚠️  GCP sync failed: {e}")
        
        print("\n" + "="*70)
        print("✓ PROCESSING COMPLETE!")
        print("="*70)
        print(f"\nAll outputs saved to: {self.output_dir}")
        
        if os.getenv('AUTO_SYNC_GCP', '').lower() in ['true', '1', 'yes']:
            bucket_name = os.getenv('GCP_BUCKET_NAME', 'your-bucket')
            print(f"✓ Synced to: gs://{bucket_name}/processed_documents/{self.doc_name}")
        
        return generated_files

    def _extract_with_mistral_ocr(self) -> Dict:
        """Extract structured content using Mistral OCR."""
        try:
            from mistralai.models import DocumentURLChunk
            
            with open(self.pdf_path, 'rb') as f:
                pdf_bytes = f.read()

            uploaded = self.mistral_client.files.upload(
                file={"file_name": os.path.basename(self.pdf_path), "content": pdf_bytes},
                purpose="ocr"
            )

            signed_url = self.mistral_client.files.get_signed_url(file_id=uploaded.id)

            ocr_response = self.mistral_client.ocr.process(
                document=DocumentURLChunk(document_url=signed_url.url),
                model="mistral-ocr-latest"
            )

            content_by_heading = {}
            for page in ocr_response.pages:
                lines = page.markdown.split('\n')
                current_heading = None
                current_content = []

                for line in lines:
                    if line.startswith("#"):
                        if current_heading is not None:
                            content_by_heading[current_heading] = '\n'.join(current_content)
                        current_heading = line[1:].strip()
                        current_content = []
                    else:
                        if current_heading is not None:
                            current_content.append(line)

                if current_heading is not None:
                    content_by_heading[current_heading] = '\n'.join(current_content)

            # Filter out References
            filtered_content = {}
            for heading, content in content_by_heading.items():
                if not any(ref_kw in heading.lower() for ref_kw in ['references', 'bibliography', 'citations']):
                    filtered_content[heading] = content

            print(f"  ✓ Extracted {len(filtered_content)} structured sections")
            return filtered_content

        except Exception as e:
            print(f"  ⚠ Mistral OCR failed: {e}")
            return {}

    def _extract_with_pixtral(self) -> str:
        """Extract detailed content using Pixtral."""
        try:
            from pdf2image import convert_from_path
            
            images = convert_from_path(self.pdf_path, dpi=200)
            print(f"  ✓ Converted to {len(images)} images")
            
            extracted_text = ""
            key_pages = min(len(images), 10)
            
            for i in range(key_pages):
                print(f"  🔍 Processing page {i+1}/{key_pages}...")
                
                buffer = BytesIO()
                images[i].save(buffer, format='PNG')
                image_base64 = base64.b64encode(buffer.getvalue()).decode()
                
                response = self.mistral_client.chat.complete(
                    model=self.mistral_model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": """Extract ALL text from this medical document page with attention to:
1. Drug names and dosages
2. Treatment schedules
3. Numbers and measurements
4. Tables and structured data
5. Patient characteristics
6. Survival data and outcomes

Preserve exact formatting and numbers."""
                                },
                                {
                                    "type": "image_url",
                                    "image_url": f"data:image/png;base64,{image_base64}"
                                }
                            ]
                        }
                    ]
                )
                
                page_text = response.choices[0].message.content
                if page_text:
                    extracted_text += f"\n--- Page {i+1} (Pixtral) ---\n{page_text}\n"
            
            print(f"  ✓ Extracted {len(extracted_text)} characters")
            return extracted_text
            
        except Exception as e:
            print(f"  ⚠ Pixtral extraction failed: {e}")
            return ""

    def _create_document_index(self) -> Dict:
        """Create document index using DocumentIndexer."""
        from document_indexer import DocumentIndexer
        
        indexer = DocumentIndexer()
        index = indexer.create_index(
            structured_content=self.structured_content,
            pixtral_content=self.pixtral_content
        )
        
        return index

    def _extract_tables_and_figures(self):
        """Extract tables and figures from PDF."""
        try:
            from pdf2image import convert_from_path
            
            images = convert_from_path(self.pdf_path, dpi=200)
            
            for i, image in enumerate(images):
                page_num = i + 1
                print(f"  📊 Page {page_num}/{len(images)}...")
                
                buffer = BytesIO()
                image.save(buffer, format='PNG')
                image_base64 = base64.b64encode(buffer.getvalue()).decode()
                
                # Extract tables
                tables = self._extract_tables_from_page(image_base64, page_num)
                self.extracted_tables.extend(tables)
                
                # Extract figures
                figures = self._extract_figures_from_page(image_base64, page_num)
                self.extracted_figures.extend(figures)
            
            print(f"  ✓ Extracted {len(self.extracted_tables)} tables, {len(self.extracted_figures)} figures")
            
        except Exception as e:
            print(f"  ⚠ Error: {e}")

    def _extract_tables_from_page(self, image_base64: str, page_num: int) -> List[Dict]:
        """Extract tables from a page."""
        prompt = """Extract ALL tables from this page EXACTLY as they appear.

Preserve exact structure, values, and formatting.

RESPOND WITH VALID JSON:
{
  "tables": [
    {
      "table_number": "Table 1",
      "title": "Exact title",
      "headers": ["Col1", "Col2"],
      "rows": [["val1", "val2"]],
      "footnotes": ["* footnote"]
    }
  ]
}"""

        try:
            response = self.mistral_client.chat.complete(
                model=self.mistral_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": f"data:image/png;base64,{image_base64}"}
                        ]
                    }
                ]
            )
            
            result_text = response.choices[0].message.content
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(result_text)
            tables = result.get("tables", [])
            
            for table in tables:
                table["page"] = page_num
            
            return tables
            
        except Exception as e:
            return []

    def _extract_figures_from_page(self, image_base64: str, page_num: int) -> List[Dict]:
        """Extract figures from a page."""
        prompt = """Extract ALL figures and charts from this page.

For survival curves, extract median survival, p-values, and survival rates.

RESPOND WITH VALID JSON:
{
  "figures": [
    {
      "figure_number": "Figure 1",
      "title": "Exact title",
      "type": "survival_curve",
      "p_value": "0.023",
      "groups": [{"name": "Treatment A", "median_survival_months": 24.1}]
    }
  ]
}"""

        try:
            response = self.mistral_client.chat.complete(
                model=self.mistral_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": f"data:image/png;base64,{image_base64}"}
                        ]
                    }
                ]
            )
            
            result_text = response.choices[0].message.content
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(result_text)
            
            if isinstance(result, dict):
                figures = result.get("figures", [])
            elif isinstance(result, list):
                figures = result
            else:
                figures = []
            
            for figure in figures:
                if isinstance(figure, dict):
                    figure["page"] = page_num
            
            return figures
            
        except Exception as e:
            return []

    def _save_structured_content(self) -> Path:
        """Save Mistral OCR structured content."""
        file_path = self.output_dir / f"{self.doc_name}_structured_content.json"
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "source": "mistral_ocr",
            "sections": self.structured_content
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Saved: {file_path.name}")
        return file_path

    def _save_pixtral_content(self) -> Path:
        """Save Pixtral detailed content."""
        file_path = self.output_dir / f"{self.doc_name}_pixtral_content.txt"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(self.pixtral_content)
        
        print(f"  ✓ Saved: {file_path.name}")
        return file_path

    def _save_document_index(self) -> Path:
        """Save document index."""
        file_path = self.output_dir / f"{self.doc_name}_document_index.json"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.document_index, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Saved: {file_path.name}")
        return file_path

    def _save_tables_json(self) -> Path:
        """Save extracted tables as JSON."""
        file_path = self.output_dir / f"{self.doc_name}_tables.json"
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "total_tables": len(self.extracted_tables),
            "total_figures": len(self.extracted_figures),
            "tables": self.extracted_tables,
            "figures": self.extracted_figures
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Saved: {file_path.name}")
        return file_path

    def _save_tables_as_csv(self) -> List[str]:
        """Save each table as CSV."""
        csv_dir = self.output_dir / "tables_csv"
        csv_dir.mkdir(exist_ok=True)
        
        csv_files = []
        
        for i, table in enumerate(self.extracted_tables):
            table_number = table.get('table_number', f'Table_{i+1}')
            table_title = table.get('title', 'Untitled')
            page = table.get('page', 0)
            
            safe_title = "".join(c for c in table_title if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
            filename = f"Page{page}_{table_number.replace(' ', '_')}_{safe_title}.csv"
            filepath = csv_dir / filename
            
            try:
                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    
                    if table_title:
                        writer.writerow([f"# {table_title}"])
                    
                    headers = table.get('headers', [])
                    if headers:
                        writer.writerow(headers)
                    
                    rows = table.get('rows', [])
                    for row in rows:
                        if len(row) < len(headers):
                            row = row + [''] * (len(headers) - len(row))
                        elif len(row) > len(headers):
                            row = row[:len(headers)]
                        writer.writerow(row)
                    
                    footnotes = table.get('footnotes', [])
                    if footnotes:
                        writer.writerow([])
                        for footnote in footnotes:
                            writer.writerow([f"# {footnote}"])
                
                csv_files.append(str(filepath))
                
            except Exception as e:
                print(f"  ⚠ Error saving {filename}: {e}")
        
        print(f"  ✓ Saved {len(csv_files)} CSV files")
        return csv_files

    def _create_table_dictionaries(self) -> Path:
        """Create queryable table dictionaries."""
        file_path = self.output_dir / f"{self.doc_name}_table_dictionaries.json"
        
        # Convert tables to dictionaries
        tables_dict = {}
        for i, table in enumerate(self.extracted_tables):
            table_number = table.get('table_number', f'Table_{i+1}')
            table_key = table_number.replace(' ', '_').replace('.', '_')
            
            tables_dict[table_key] = {
                "metadata": {
                    "title": table.get('title', 'Untitled'),
                    "page": table.get('page', 0),
                    "table_number": table_number
                },
                "headers": table.get('headers', []),
                "data": {},
                "footnotes": table.get('footnotes', [])
            }
            
            # Convert rows to dict
            headers = table.get('headers', [])
            rows = table.get('rows', [])
            
            for row in rows:
                if len(row) > 0:
                    row_label = row[0]
                    row_data = {}
                    for j, value in enumerate(row[1:], start=1):
                        if j < len(headers):
                            row_data[headers[j]] = value
                    tables_dict[table_key]["data"][row_label] = row_data
        
        # Create queryable index
        queryable_index = {
            "patient_characteristics": [],
            "outcomes": [],
            "adverse_events": [],
            "dosage": [],
            "other": []
        }
        
        for table_key, table_data in tables_dict.items():
            title_lower = table_data["metadata"]["title"].lower()
            
            if any(kw in title_lower for kw in ["baseline", "characteristic", "demographic"]):
                queryable_index["patient_characteristics"].append(table_key)
            elif any(kw in title_lower for kw in ["survival", "outcome", "response"]):
                queryable_index["outcomes"].append(table_key)
            elif any(kw in title_lower for kw in ["adverse", "toxicity", "safety"]):
                queryable_index["adverse_events"].append(table_key)
            elif any(kw in title_lower for kw in ["dose", "treatment", "regimen"]):
                queryable_index["dosage"].append(table_key)
            else:
                queryable_index["other"].append(table_key)
        
        output = {
            "tables_as_dicts": tables_dict,
            "queryable_index": queryable_index
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Saved: {file_path.name}")
        return file_path

    def _save_processed_content_to_cache(self) -> Path:
        """Save complete processed content to cache directory."""
        # Save to cache/ directory instead of document folder
        cache_dir = Path("cache")
        cache_dir.mkdir(exist_ok=True)
        
        file_path = cache_dir / f"{self.doc_name}_processed_content.json"
        
        data = {
            "timestamp": datetime.now().isoformat(),
            "source_pdf": self.pdf_path,
            "structured_content": self.structured_content,
            "pixtral_content": self.pixtral_content,
            "document_index": self.document_index,
            "processing_metadata": {
                "mistral_sections": len(self.structured_content),
                "pixtral_content_length": len(self.pixtral_content),
                "total_paragraphs": self.document_index.get("metadata", {}).get("total_paragraphs", 0),
                "total_sentences": self.document_index.get("metadata", {}).get("total_sentences", 0),
                "total_tables": len(self.extracted_tables),
                "total_figures": len(self.extracted_figures)
            }
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Saved to cache: {file_path.name}")
        return file_path

    def _generate_summary_report(self, generated_files: Dict) -> Path:
        """Generate human-readable summary report."""
        file_path = self.output_dir / f"{self.doc_name}_SUMMARY.txt"
        
        report = f"""
{'='*70}
DOCUMENT PROCESSING SUMMARY
{'='*70}

Document: {self.doc_name}
Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Output Directory: {self.output_dir}

{'='*70}
EXTRACTION STATISTICS
{'='*70}

Structured Content (Mistral OCR):
  - Sections extracted: {len(self.structured_content)}
  - Total characters: {sum(len(content) for content in self.structured_content.values())}

Detailed Content (Pixtral):
  - Pages processed: {self.pixtral_content.count('--- Page')}
  - Total characters: {len(self.pixtral_content)}

Document Index:
  - Total paragraphs: {self.document_index.get('metadata', {}).get('total_paragraphs', 0)}
  - Total sentences: {self.document_index.get('metadata', {}).get('total_sentences', 0)}

Tables & Figures:
  - Tables extracted: {len(self.extracted_tables)}
  - Figures extracted: {len(self.extracted_figures)}

{'='*70}
GENERATED FILES
{'='*70}

"""
        
        for file_type, file_path in generated_files["files"].items():
            if isinstance(file_path, list):
                report += f"\n{file_type}:\n"
                for fp in file_path[:5]:  # Show first 5
                    report += f"  - {Path(fp).name}\n"
                if len(file_path) > 5:
                    report += f"  ... and {len(file_path) - 5} more\n"
            else:
                report += f"\n{file_type}:\n  - {Path(file_path).name}\n"
        
        report += f"""
{'='*70}
TABLES EXTRACTED
{'='*70}

"""
        
        for i, table in enumerate(self.extracted_tables, 1):
            title = table.get('title', 'Untitled')
            page = table.get('page', 0)
            rows = len(table.get('rows', []))
            cols = len(table.get('headers', []))
            report += f"{i}. {title}\n"
            report += f"   Page: {page}, Size: {rows} rows × {cols} columns\n\n"
        
        if self.extracted_figures:
            report += f"""
{'='*70}
FIGURES EXTRACTED
{'='*70}

"""
            for i, figure in enumerate(self.extracted_figures, 1):
                title = figure.get('title', 'Untitled')
                page = figure.get('page', 0)
                fig_type = figure.get('type', 'unknown')
                report += f"{i}. {title}\n"
                report += f"   Page: {page}, Type: {fig_type}\n\n"
        
        report += f"""
{'='*70}
NEXT STEPS
{'='*70}

1. Review CSV tables in: {self.output_dir}/tables_csv/
2. Use processed_content.json for RAG/extraction
3. Query table_dictionaries.json for structured data
4. Check SUMMARY.txt for overview

{'='*70}
"""
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"  ✓ Saved: {Path(file_path).name}")
        return file_path


def main():
    """Main function to process document."""
    
    # Get PDF path
    pdf_path = os.getenv('DOCUMENT_PATH', 
        "/Users/ahalfon/Downloads/References for RAG Questions/Trastuzumab with trimodality treatment for esophageal adenocarcinoma with HER2 overexpression - Q76.pdf")
    
    if pdf_path.startswith('"') and pdf_path.endswith('"'):
        pdf_path = pdf_path[1:-1]
    
    if not os.path.exists(pdf_path):
        print(f"✗ PDF file not found: {pdf_path}")
        return
    
    # Initialize processor
    try:
        processor = CompleteDocumentProcessor(pdf_path)
    except ValueError as e:
        print(f"✗ {e}")
        return
    
    # Process complete document
    result = processor.process_complete()
    
    # Print final summary
    print("\n" + "="*70)
    print("📁 OUTPUT DIRECTORY")
    print("="*70)
    print(f"\n{result['output_directory']}/")
    print(f"├── {processor.doc_name}_structured_content.json")
    print(f"├── {processor.doc_name}_pixtral_content.txt")
    print(f"├── {processor.doc_name}_document_index.json")
    print(f"├── {processor.doc_name}_tables.json")
    print(f"├── {processor.doc_name}_table_dictionaries.json")
    print(f"├── {processor.doc_name}_processed_content.json")
    print(f"├── {processor.doc_name}_SUMMARY.txt")
    print(f"└── tables_csv/")
    print(f"    ├── Page5_Table_1_Baseline_characteristics.csv")
    print(f"    ├── Page6_Table_2_Multivariable_analyses.csv")
    print(f"    └── ...")
    
    print(f"\n✓ All processing complete!")
    print(f"✓ Check {processor.doc_name}_SUMMARY.txt for details")


if __name__ == "__main__":
    main()
