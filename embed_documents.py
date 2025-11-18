#!/usr/bin/env python3
"""
Hybrid Embedding Pipeline for Oncology Documents
- Loads JSONs from GCP bucket (organized by cancer type)
- Creates embeddings with PubMedBERT (medical domain)
- Stores in vector DB (Qdrant - production-ready)
- Stores relationships in Neo4j
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from neo4j import GraphDatabase
from google.cloud import storage
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import uuid

load_dotenv()


class HybridEmbeddingPipeline:
    """Pipeline to embed documents and store in vector DB + Neo4j."""
    
    def __init__(self, load_from_gcp: bool = True):
        """
        Initialize embedding pipeline.
        
        Args:
            load_from_gcp: If True, load documents from GCP bucket. If False, load from local.
        """
        # Initialize PubMedBERT for embeddings (medical domain)
        print("📦 Loading PubMedBERT model...")
        self.embedding_model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
        print("✓ PubMedBERT model loaded")
        
        # Initialize Neo4j
        neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
        neo4j_password = os.getenv('NEO4J_PASSWORD')
        if not neo4j_password:
            raise ValueError("NEO4J_PASSWORD not set in .env")
        
        self.neo4j_driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
        print("✓ Connected to Neo4j")
        
        # Initialize Vector DB (Qdrant - production-ready)
        qdrant_url = os.getenv('QDRANT_URL', 'http://localhost:6333')
        qdrant_api_key = os.getenv('QDRANT_API_KEY')  # Optional for cloud
        
        try:
            if qdrant_api_key:
                self.qdrant_client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
            else:
                self.qdrant_client = QdrantClient(url=qdrant_url)
            
            collection_name = "oncology_documents"
            
            # Create collection if it doesn't exist
            collections = self.qdrant_client.get_collections().collections
            collection_exists = any(c.name == collection_name for c in collections)
            
            if not collection_exists:
                # Create collection with 768 dimensions (PubMedBERT output size)
                self.qdrant_client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(size=768, distance=Distance.COSINE)
                )
                print(f"✓ Created Qdrant collection: {collection_name}")
            else:
                print(f"✓ Connected to Qdrant collection: {collection_name}")
            
            self.collection_name = collection_name
            
        except Exception as e:
            print(f"⚠️  Qdrant connection failed: {e}")
            print("   Make sure Qdrant is running: docker run -p 6333:6333 qdrant/qdrant")
            raise
        
        # Initialize GCP if loading from bucket
        self.load_from_gcp = load_from_gcp
        if load_from_gcp:
            self.gcp_bucket_name = os.getenv('GCP_BUCKET_NAME')
            if not self.gcp_bucket_name:
                raise ValueError("GCP_BUCKET_NAME not set in .env")
            self.gcp_client = storage.Client()
            self.gcp_bucket = self.gcp_client.bucket(self.gcp_bucket_name)
            print(f"✓ Connected to GCP bucket: {self.gcp_bucket_name}")
        
        # Cancer type mappings
        self.cancer_type_mappings = {
            "processed_prostate": {
                "name": "prostate",
                "icd10": ["C61"],
                "snomed": ["126906006"]
            },
            "processed_gyn": {
                "name": "gynecological",
                "icd10": ["C53", "C54", "C55"],
                "snomed": ["363418001", "363349004", "363350004"]
            },
            "processed_gi": {
                "name": "gastrointestinal",
                "icd10": ["C15", "C16", "C18", "C19", "C20"],
                "snomed": ["363418001"]
            },
            "processed_gu": {
                "name": "genitourinary",
                "icd10": ["C64", "C65", "C66", "C67"],
                "snomed": ["363418001"]
            },
            "processed_handn": {
                "name": "head_and_neck",
                "icd10": ["C00", "C01", "C02", "C10", "C11", "C12", "C13", "C14"],
                "snomed": ["363418001"]
            },
            "processed_sarcoma": {
                "name": "sarcoma",
                "icd10": ["C49"],
                "snomed": ["363418001"]
            },
            "processed_benign": {
                "name": "benign",
                "icd10": [],
                "snomed": []
            },
            "processed_radiationoncology": {
                "name": "radiation_oncology",
                "icd10": [],
                "snomed": []
            }
        }
    
    def load_json_from_gcp(self, blob_path: str) -> Optional[Dict]:
        """Load JSON file from GCP bucket."""
        try:
            blob = self.gcp_bucket.blob(blob_path)
            if not blob.exists():
                return None
            content = blob.download_as_text(encoding='utf-8')
            return json.loads(content)
        except Exception as e:
            # Don't print error for missing optional files
            return None
    
    def load_json_local(self, file_path: Path) -> Optional[Dict]:
        """Load JSON file from local filesystem."""
        try:
            if not file_path.exists():
                return None
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️  Error loading {file_path}: {e}")
            return None
    
    def extract_metadata_from_document(self, doc_folder_name: str, parent_folder: str) -> Dict:
        """Extract metadata from document folder structure."""
        metadata = {
            "doc_id": doc_folder_name,
            "cancer_type": None,
            "cancer_type_folder": parent_folder,
            "age_range": None,
            "stage": None,
            "treatment_modality": [],
            "ontology_terms": []
        }
        
        # Get cancer type from folder structure
        if parent_folder in self.cancer_type_mappings:
            mapping = self.cancer_type_mappings[parent_folder]
            metadata["cancer_type"] = mapping["name"]
            metadata["ontology_terms"].extend(mapping.get("icd10", []))
            metadata["ontology_terms"].extend(mapping.get("snomed", []))
        
        return metadata
    
    def extract_treatment_modalities(self, structured_content: Dict) -> List[str]:
        """Extract treatment modalities from structured content."""
        modalities = []
        content_text = json.dumps(structured_content.get("sections", {})).lower()
        
        if any(term in content_text for term in ["radiation", "radiotherapy", "rt", "ebrt", "imrt"]):
            modalities.append("radiation")
        if any(term in content_text for term in ["chemotherapy", "chemo", "systemic"]):
            modalities.append("chemotherapy")
        if any(term in content_text for term in ["surgery", "surgical", "resection"]):
            modalities.append("surgery")
        if any(term in content_text for term in ["immunotherapy", "immune"]):
            modalities.append("immunotherapy")
        if any(term in content_text for term in ["brachytherapy", "brachy"]):
            modalities.append("brachytherapy")
        
        return modalities
    
    def extract_age_range(self, table_dicts: Dict) -> Optional[str]:
        """Extract age range from patient characteristics tables."""
        patient_chars = table_dicts.get("queryable_index", {}).get("patient_characteristics", [])
        if not patient_chars:
            return None
        
        # Search for age patterns in patient characteristics
        age_patterns = [
            r'(\d+)[-\s]+(\d+)',  # "70-80" or "70 80"
            r'age[:\s]+(\d+)',     # "age: 70"
            r'(\d+)\+',            # "70+"
        ]
        
        for char_data in patient_chars:
            char_str = json.dumps(char_data).lower()
            for pattern in age_patterns:
                match = re.search(pattern, char_str)
                if match:
                    if len(match.groups()) == 2:
                        return f"{match.group(1)}-{match.group(2)}"
                    elif len(match.groups()) == 1:
                        age = int(match.group(1))
                        return f"{age}-{age+10}"  # Estimate range
        
        return None
    
    def extract_authors(self, structured_content: Dict, document_index: Optional[Dict] = None) -> Optional[str]:
        """Extract authors from structured content or document index."""
        sections = structured_content.get("sections", {})
        
        # Try to find authors in the title/first section (common location)
        if sections:
            # First section often contains title and authors
            first_section_key = list(sections.keys())[0]
            first_section_content = sections.get(first_section_key, "")
            
            # Look for author patterns in first section
            # Common patterns: "Author1, Author2, Author3" or "Author1 et al."
            author_patterns = [
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)(?:\s*,\s*[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)*(?:\s+et\s+al\.)?',
                r'Corresponding author[:\s]+([^,\n]+)',
            ]
            
            for pattern in author_patterns:
                matches = re.findall(pattern, first_section_content[:2000])  # Check first 2000 chars
                if matches:
                    # Take first match, clean it up
                    authors = matches[0] if isinstance(matches[0], str) else ', '.join(matches[:3])
                    if len(authors) > 5 and len(authors) < 500:  # Reasonable author string length
                        return authors.strip()
        
        # Try document index paragraphs for author information
        if document_index and "paragraphs" in document_index:
            for para in document_index["paragraphs"][:10]:  # Check first 10 paragraphs
                para_text = para.get("text", "")
                if "corresponding author" in para_text.lower() or "author" in para_text.lower():
                    # Extract potential author line
                    lines = para_text.split('\n')
                    for line in lines:
                        if "author" in line.lower() and len(line) < 500:
                            return line.strip()
        
        return None
    
    def prepend_doc_metadata_to_text(self, text: str, doc_id: str, authors: Optional[str] = None) -> str:
        """Prepend document ID and authors to chunk text for embedding."""
        header_parts = [f"Document ID: {doc_id}"]
        if authors:
            header_parts.append(f"Authors: {authors}")
        
        header = "\n".join(header_parts) + "\n\n"
        return header + text
    
    def create_embedding_chunks(self, doc_folder_name: str, parent_folder: str, 
                               structured_content: Dict, table_dicts: Dict, 
                               document_index: Optional[Dict] = None) -> List[Dict]:
        """Create embedding chunks from document JSONs."""
        chunks = []
        metadata = self.extract_metadata_from_document(doc_folder_name, parent_folder)
        
        # Extract additional metadata
        metadata["treatment_modality"] = self.extract_treatment_modalities(structured_content)
        metadata["age_range"] = self.extract_age_range(table_dicts)
        
        # Extract authors for prepending to chunks
        authors = self.extract_authors(structured_content, document_index)
        if authors:
            metadata["authors"] = authors
        
        sections = structured_content.get("sections", {})
        
        # Chunk 1: Document summary (title + abstract)
        if sections:
            title = list(sections.keys())[0]
            abstract = sections.get(title, "")[:1500]  # First 1500 chars
            
            # Add Purpose and Results if available
            purpose = sections.get("# Purpose", "")[:500]
            results = sections.get("# RESULTS", "")[:500]
            
            summary_text = f"{title}\n\n{abstract}"
            if purpose:
                summary_text += f"\n\nPurpose:\n{purpose}"
            if results:
                summary_text += f"\n\nKey Results:\n{results}"
            
            # Prepend doc_id and authors to text before embedding
            summary_text_with_metadata = self.prepend_doc_metadata_to_text(
                summary_text, doc_folder_name, authors
            )
            
            chunks.append({
                "text": summary_text_with_metadata,
                "chunk_type": "document_summary",
                "metadata": {
                    **metadata, 
                    "section": "summary",
                    "chunk_granularity": "document"
                }
            })
        
        # Chunk 1.5: Paragraph-level chunks (if document_index available)
        if document_index and "paragraphs" in document_index:
            for para in document_index["paragraphs"]:
                para_text = para.get("text", "").strip()
                if not para_text or len(para_text) < 50:  # Skip very short paragraphs
                    continue
                
                # Prepend doc_id and authors to paragraph text before embedding
                para_text_with_metadata = self.prepend_doc_metadata_to_text(
                    para_text, doc_folder_name, authors
                )
                
                chunks.append({
                    "text": para_text_with_metadata,
                    "chunk_type": "paragraph",
                    "metadata": {
                        **metadata,
                        "section": para.get("section", "unknown"),
                        "paragraph_id": para.get("id"),
                        "paragraph_ref": para.get("paragraph_ref"),
                        "section_paragraph_num": para.get("section_paragraph_num"),
                        "chunk_granularity": "paragraph"
                    }
                })
        
        # Chunk 2: Treatment sections (section-level)
        treatment_section_keys = [
            "# METHODS AND MATERIALS",
            "# Patient Eligibility, Treatment Description",
            "# Intervention",
            "# Treatment",
            "Methods"
        ]
        
        for section_key in treatment_section_keys:
            if section_key in sections and sections[section_key]:
                section_text = sections[section_key][:3000]  # Limit chunk size
                # Prepend doc_id and authors to section text before embedding
                section_text_with_metadata = self.prepend_doc_metadata_to_text(
                    section_text, doc_folder_name, authors
                )
                
                chunks.append({
                    "text": section_text_with_metadata,
                    "chunk_type": "treatment_section",
                    "metadata": {
                        **metadata, 
                        "section": "treatment", 
                        "section_name": section_key,
                        "chunk_granularity": "section"
                    }
                })
        
        # Chunk 3: Results/Outcomes (section-level)
        results_keys = ["# RESULTS", "# Results", "Results"]
        for key in results_keys:
            if key in sections and sections[key]:
                results_text = sections[key][:3000]
                # Prepend doc_id and authors to results text before embedding
                results_text_with_metadata = self.prepend_doc_metadata_to_text(
                    results_text, doc_folder_name, authors
                )
                
                chunks.append({
                    "text": results_text_with_metadata,
                    "chunk_type": "outcomes_section",
                    "metadata": {
                        **metadata, 
                        "section": "results",
                        "chunk_granularity": "section"
                    }
                })
        
        # Chunk 4: Conclusions (section-level)
        conclusion_keys = ["# CONCLUSIONS", "# Conclusions", "Conclusions"]
        for key in conclusion_keys:
            if key in sections and sections[key]:
                conclusion_text = sections[key][:2000]
                # Prepend doc_id and authors to conclusion text before embedding
                conclusion_text_with_metadata = self.prepend_doc_metadata_to_text(
                    conclusion_text, doc_folder_name, authors
                )
                
                chunks.append({
                    "text": conclusion_text_with_metadata,
                    "chunk_type": "conclusions_section",
                    "metadata": {
                        **metadata, 
                        "section": "conclusions",
                        "chunk_granularity": "section"
                    }
                })
        
        # Chunk 5: Patient characteristics from tables (table-level)
        patient_chars = table_dicts.get("queryable_index", {}).get("patient_characteristics", [])
        if patient_chars:
            patient_chars_text = json.dumps(patient_chars, indent=2)
            # Prepend doc_id and authors to table text before embedding
            patient_chars_text_with_metadata = self.prepend_doc_metadata_to_text(
                patient_chars_text, doc_folder_name, authors
            )
            
            chunks.append({
                "text": patient_chars_text_with_metadata,
                "chunk_type": "table_patient_characteristics",
                "metadata": {
                    **metadata, 
                    "section": "patient_characteristics",
                    "chunk_granularity": "table"
                }
            })
        
        # Chunk 6: Outcomes from tables (table-level)
        outcomes = table_dicts.get("queryable_index", {}).get("outcomes", [])
        if outcomes:
            outcomes_text = json.dumps(outcomes, indent=2)
            # Prepend doc_id and authors to outcomes text before embedding
            outcomes_text_with_metadata = self.prepend_doc_metadata_to_text(
                outcomes_text, doc_folder_name, authors
            )
            
            chunks.append({
                "text": outcomes_text_with_metadata,
                "chunk_type": "table_outcomes",
                "metadata": {
                    **metadata, 
                    "section": "outcomes_data",
                    "chunk_granularity": "table"
                }
            })
        
        # Chunk 7: All tables as structured data
        if document_index and "tables" in document_index:
            for table in document_index.get("tables", []):
                table_text = table.get("text") or table.get("content", "")
                if table_text:
                    # Serialize table for embedding
                    serialized = f"Table {table.get('table_number', '')}: {table.get('title', '')}\n{table_text}"
                    serialized = serialized[:2000]
                    # Prepend doc_id and authors to table text before embedding
                    serialized_with_metadata = self.prepend_doc_metadata_to_text(
                        serialized, doc_folder_name, authors
                    )
                    
                    chunks.append({
                        "text": serialized_with_metadata,
                        "chunk_type": "table",
                        "metadata": {
                            **metadata,
                            "table_id": table.get("table_id"),
                            "table_number": table.get("table_number"),
                            "table_title": table.get("title"),
                            "page": table.get("page"),
                            "chunk_granularity": "table"
                        }
                    })
        
        return chunks
    
    def generate_embeddings(self, text: str) -> List[float]:
        """Generate PubMedBERT embedding."""
        # PubMedBERT expects a list of texts
        embedding = self.embedding_model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def store_in_vector_db(self, chunks: List[Dict], doc_id: str):
        """Store chunks in Qdrant vector database."""
        if not hasattr(self, 'qdrant_client') or not self.qdrant_client:
            return
        
        points = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_chunk_{i}"
            embedding = self.generate_embeddings(chunk["text"])
            
            # Prepare metadata for Qdrant (supports various types)
            metadata = {}
            for key, value in chunk["metadata"].items():
                if isinstance(value, list):
                    metadata[key] = [str(v) for v in value]
                elif value is not None:
                    metadata[key] = str(value)
                else:
                    metadata[key] = ""
            
            # Add text to metadata for retrieval
            metadata["text"] = chunk["text"]
            metadata["chunk_type"] = chunk.get("chunk_type", "unknown")
            
            # Create point with UUID
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk_id))
            points.append(PointStruct(
                id=point_id,
                vector=embedding,
                payload=metadata
            ))
        
        # Upsert points to Qdrant
        self.qdrant_client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        print(f"✓ Stored {len(chunks)} chunks for {doc_id} in Qdrant")
    
    def store_in_neo4j(self, doc_id: str, metadata: Dict, chunks: List[Dict]):
        """Store document and relationships in Neo4j."""
        with self.neo4j_driver.session() as session:
            # Create Document node
            session.run("""
                MERGE (d:Document {id: $doc_id})
                SET d.cancer_type = $cancer_type,
                    d.cancer_type_folder = $cancer_type_folder,
                    d.age_range = $age_range,
                    d.stage = $stage,
                    d.treatment_modality = $treatment_modality,
                    d.chunk_count = $chunk_count
            """, 
                doc_id=doc_id,
                cancer_type=metadata.get("cancer_type"),
                cancer_type_folder=metadata.get("cancer_type_folder"),
                age_range=metadata.get("age_range"),
                stage=metadata.get("stage"),
                treatment_modality=metadata.get("treatment_modality", []),
                chunk_count=len(chunks)
            )
            
            # Create CancerType node and link
            if metadata.get("cancer_type"):
                session.run("""
                    MERGE (c:CancerType {name: $cancer_type})
                    MERGE (d:Document {id: $doc_id})-[:HAS_CANCER_TYPE]->(c)
                """,
                    cancer_type=metadata["cancer_type"],
                    doc_id=doc_id
                )
            
            # Create Treatment nodes and link
            for treatment in metadata.get("treatment_modality", []):
                session.run("""
                    MERGE (t:Treatment {name: $treatment})
                    MERGE (d:Document {id: $doc_id})-[:DESCRIBES_TREATMENT]->(t)
                """,
                    treatment=treatment,
                    doc_id=doc_id
                )
            
            # Create OntologyTerm nodes and link
            for term in metadata.get("ontology_terms", []):
                session.run("""
                    MERGE (o:OntologyTerm {code: $term})
                    MERGE (d:Document {id: $doc_id})-[:HAS_ONTOLOGY_TERM]->(o)
                """,
                    term=term,
                    doc_id=doc_id
                )
            
            print(f"✓ Stored {doc_id} in Neo4j")
    
    def process_document_from_gcp(self, doc_folder_name: str, parent_folder: str):
        """Process a single document from GCP bucket."""
        # Try two possible path structures:
        # 1. processed_documents/{cancer_type}/{doc_folder}/{doc_folder}_*.json
        # 2. processed_documents/{doc_folder}/{doc_folder}_*.json (if parent_folder is "processed_documents")
        
        if parent_folder == "processed_documents":
            # No cancer type folder - direct structure
            base_path = f"processed_documents/{doc_folder_name}"
        else:
            # With cancer type folder
            base_path = f"processed_documents/{parent_folder}/{doc_folder_name}"
        
        # Load JSON files - try primary path first
        primary_path = f"{base_path}/{doc_folder_name}_structured_content.json"
        structured_content = self.load_json_from_gcp(primary_path)
        actual_doc_name = doc_folder_name  # Track the actual document name
        
        if not structured_content:
            # Try alternative paths
            alt_paths = [
                f"processed_documents/{parent_folder}/{doc_folder_name}_structured_content.json",
                f"processed_documents/{doc_folder_name}/{doc_folder_name}_structured_content.json",
            ]
            
            for alt_path in alt_paths:
                structured_content = self.load_json_from_gcp(alt_path)
                if structured_content:
                    # Extract the correct base_path and document name from the working path
                    base_path = "/".join(alt_path.split("/")[:-1])  # Remove filename
                    # Extract actual document name from filename (before _structured_content.json)
                    filename = alt_path.split("/")[-1]
                    actual_doc_name = filename.replace("_structured_content.json", "")
                    print(f"  ✓ Found structured_content at: {alt_path}")
                    print(f"  Using document name: {actual_doc_name}")
                    break
        
        if not structured_content:
            print(f"⚠️  Skipping {doc_folder_name} - structured_content.json not found")
            print(f"    Tried: {primary_path}")
            return
        
        # Load optional files using the ACTUAL document name (matches the path where we found structured_content)
        table_dicts = self.load_json_from_gcp(f"{base_path}/{actual_doc_name}_table_dictionaries.json")
        document_index = self.load_json_from_gcp(f"{base_path}/{actual_doc_name}_document_index.json")
        
        # Use actual_doc_name for processing (should match the files we just loaded)
        doc_folder_name = actual_doc_name
        
        if not table_dicts:
            table_dicts = {"queryable_index": {}}
        
        if not document_index:
            document_index = {}
        
        # Create chunks (now with document_index support)
        chunks = self.create_embedding_chunks(doc_folder_name, parent_folder, structured_content, table_dicts, document_index)
        
        if not chunks:
            print(f"⚠️  No chunks created for {doc_folder_name}")
            return
        
        # Extract metadata
        metadata = self.extract_metadata_from_document(doc_folder_name, parent_folder)
        metadata["treatment_modality"] = self.extract_treatment_modalities(structured_content)
        metadata["age_range"] = self.extract_age_range(table_dicts)
        
        # Store in vector DB and Neo4j
        self.store_in_vector_db(chunks, doc_folder_name)
        self.store_in_neo4j(doc_folder_name, metadata, chunks)
    
    def process_document_local(self, doc_folder: Path, parent_folder: str):
        """Process a single document from local filesystem."""
        doc_folder_name = doc_folder.name
        
        # Load JSON files
        structured_content = self.load_json_local(
            doc_folder / f"{doc_folder_name}_structured_content.json"
        )
        table_dicts = self.load_json_local(
            doc_folder / f"{doc_folder_name}_table_dictionaries.json"
        )
        document_index = self.load_json_local(
            doc_folder / f"{doc_folder_name}_document_index.json"
        )
        
        if not structured_content:
            print(f"⚠️  Skipping {doc_folder_name} - no structured content")
            return
        
        if not table_dicts:
            table_dicts = {"queryable_index": {}}
        
        if not document_index:
            document_index = {}
        
        # Create chunks (now with document_index support)
        chunks = self.create_embedding_chunks(doc_folder_name, parent_folder, structured_content, table_dicts, document_index)
        
        if not chunks:
            print(f"⚠️  No chunks created for {doc_folder_name}")
            return
        
        # Extract metadata
        metadata = self.extract_metadata_from_document(doc_folder_name, parent_folder)
        metadata["treatment_modality"] = self.extract_treatment_modalities(structured_content)
        metadata["age_range"] = self.extract_age_range(table_dicts)
        
        # Store in vector DB and Neo4j
        self.store_in_vector_db(chunks, doc_folder_name)
        self.store_in_neo4j(doc_folder_name, metadata, chunks)
    
    def process_all_documents(self, base_dir: Optional[Path] = None):
        """Process all documents from GCP bucket or local filesystem."""
        if self.load_from_gcp:
            # List all folders in GCP bucket
            print("\n📁 Loading documents from GCP bucket...")
            blobs = list(self.gcp_bucket.list_blobs(prefix="processed_documents/"))
            
            # Group by cancer type folder and document folder
            # Structure: processed_documents/{cancer_type}/{doc_folder}/{doc_folder}_*.json
            # OR: processed_documents/{doc_folder}/{doc_folder}_*.json (if no cancer type folder)
            cancer_type_folders = {}
            
            for blob in blobs:
                parts = blob.name.split("/")
                # Skip files in root or summary files
                if len(parts) < 3 or parts[0] != "processed_documents":
                    continue
                
                # Check if we have cancer_type folder structure or direct doc folders
                if len(parts) >= 4:
                    # Structure: processed_documents/{cancer_type}/{doc_folder}/{doc_folder}_*.json
                    cancer_type = parts[1]
                    doc_folder = parts[2]
                    filename = parts[3]
                else:
                    # Structure: processed_documents/{doc_folder}/{doc_folder}_*.json (no cancer type)
                    cancer_type = "processed_documents"  # Default
                    doc_folder = parts[1]
                    filename = parts[2] if len(parts) > 2 else ""
                
                # Only process if this is a structured_content.json file (indicates a real document)
                if not filename or not filename.endswith("_structured_content.json"):
                    continue
                
                # Extract document name from filename (remove _structured_content.json)
                doc_name = filename.replace("_structured_content.json", "")
                
                # Verify this matches the folder name (or is close enough)
                if doc_name != doc_folder and not doc_folder.endswith(doc_name):
                    # Try reverse - maybe folder name is shorter
                    if not doc_name.startswith(doc_folder):
                        continue
                
                if cancer_type not in cancer_type_folders:
                    cancer_type_folders[cancer_type] = set()
                cancer_type_folders[cancer_type].add(doc_folder)
            
            # Process each document
            total_docs = 0
            for cancer_type, doc_folders in cancer_type_folders.items():
                if cancer_type.startswith("_"):
                    continue
                
                print(f"\n📁 Processing {cancer_type} ({len(doc_folders)} documents)...")
                for doc_folder in sorted(doc_folders):
                    try:
                        self.process_document_from_gcp(doc_folder, cancer_type)
                        total_docs += 1
                    except Exception as e:
                        print(f"✗ Error processing {doc_folder}: {e}")
                        import traceback
                        traceback.print_exc()
            
            print(f"\n✓ Processed {total_docs} documents from GCP")
        
        else:
            # Process from local filesystem
            if not base_dir:
                base_dir = Path(".")
            
            processed_folders = [
                base_dir / "processed_prostate",
                base_dir / "processed_gyn",
                base_dir / "processed_gi",
                base_dir / "processed_gu",
                base_dir / "processed_handn",
                base_dir / "processed_sarcoma",
                base_dir / "processed_benign",
                base_dir / "processed_radiationoncology"
            ]
            
            total_docs = 0
            for folder in processed_folders:
                if not folder.exists():
                    continue
                
                parent_folder = folder.name
                print(f"\n📁 Processing {parent_folder}...")
                for doc_folder in folder.iterdir():
                    if not doc_folder.is_dir() or doc_folder.name.startswith("_"):
                        continue
                    
                    try:
                        self.process_document_local(doc_folder, parent_folder)
                        total_docs += 1
                    except Exception as e:
                        print(f"✗ Error processing {doc_folder.name}: {e}")
            
            print(f"\n✓ Processed {total_docs} documents from local filesystem")
    
    def close(self):
        """Close connections."""
        self.neo4j_driver.close()
        print("✓ Closed Neo4j connection")


if __name__ == "__main__":
    import sys
    
    # Check if loading from GCP
    load_from_gcp = "--gcp" in sys.argv or os.getenv('LOAD_FROM_GCP', 'true').lower() == 'true'
    
    pipeline = HybridEmbeddingPipeline(load_from_gcp=load_from_gcp)
    
    try:
        if load_from_gcp:
            pipeline.process_all_documents()
        else:
            base_dir = Path(".")
            pipeline.process_all_documents(base_dir)
    finally:
        pipeline.close()

