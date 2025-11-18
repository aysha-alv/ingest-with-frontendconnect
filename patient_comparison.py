#!/usr/bin/env python3
"""
Patient Comparison Module
Compares patient characteristics across multiple documents to find best matches.
"""

import os
from typing import Dict, List, Optional
from dataclasses import dataclass
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from neo4j import GraphDatabase
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue

load_dotenv()


@dataclass
class PatientProfile:
    """Patient profile for comparison."""
    age: Optional[int] = None
    cancer_type: Optional[str] = None
    stage: Optional[str] = None
    treatment_modality: Optional[str] = None
    comorbidities: Optional[List[str]] = None
    performance_status: Optional[str] = None


class PatientComparison:
    """Compare patient profiles with clinical trial documents."""
    
    def __init__(self):
        # Initialize PubMedBERT for embeddings
        self.embedding_model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
        
        # Initialize Qdrant
        qdrant_url = os.getenv('QDRANT_URL', 'http://localhost:6333')
        qdrant_api_key = os.getenv('QDRANT_API_KEY')
        if qdrant_api_key:
            self.qdrant_client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        else:
            self.qdrant_client = QdrantClient(url=qdrant_url)
        self.qdrant_collection = "oncology_documents"
        
        self.neo4j_driver = GraphDatabase.driver(
            os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
            auth=(os.getenv('NEO4J_USER', 'neo4j'), os.getenv('NEO4J_PASSWORD'))
        )
        
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def find_matching_documents(self, patient: PatientProfile, limit: int = 20) -> List[Dict]:
        """
        Find documents matching patient profile.
        
        Args:
            patient: Patient profile
            limit: Maximum number of documents to return
            
        Returns:
            List of matching documents with similarity scores
        """
        # Build Qdrant filter
        query_text = "patient characteristics treatment outcomes"
        query_embedding = self.embedding_model.encode(query_text, convert_to_numpy=True).tolist()
        
        filter_conditions = []
        if patient.cancer_type:
            filter_conditions.append(
                FieldCondition(key="cancer_type", match=MatchValue(value=patient.cancer_type))
            )
        if patient.treatment_modality:
            filter_conditions.append(
                FieldCondition(key="treatment_modality", match=MatchValue(value=patient.treatment_modality))
            )
        
        qdrant_filter = Filter(must=filter_conditions) if filter_conditions else None
        
        # Search Qdrant
        search_response = self.qdrant_client.query_points(
            collection_name=self.qdrant_collection,
            query=query_embedding,  # Direct vector list
            query_filter=qdrant_filter,
            limit=limit * 2,  # Get more to filter by age
            with_payload=True
        )
        search_results = search_response.points
        
        # Filter and score by patient characteristics
        scored_documents = []
        
        for result in search_results:
            payload = result.payload
            score = result.score  # Start with Qdrant similarity score
            
            doc = {
                "doc_id": payload.get('doc_id', 'unknown'),
                "cancer_type": payload.get('cancer_type', 'N/A'),
                "age_range": payload.get('age_range', 'N/A'),
                "treatment_modality": payload.get('treatment_modality', 'N/A'),
                "section": payload.get('section', 'N/A'),
                "content": payload.get('text', ''),
                "score": score
            }
            
            # Boost score by cancer type match (if not already filtered)
            if patient.cancer_type and doc['cancer_type'] == patient.cancer_type:
                score *= 1.2  # Boost similarity score
            
            # Boost score by age range match
            if patient.age and doc['age_range']:
                age_range = doc['age_range']
                try:
                    if '-' in age_range:
                        min_age, max_age = map(int, age_range.split('-'))
                        if min_age <= patient.age <= max_age:
                            score *= 1.3  # Perfect age match
                        elif abs(patient.age - min_age) <= 5 or abs(patient.age - max_age) <= 5:
                            score *= 1.1  # Partial age match
                except:
                    pass
            
            # Boost score by treatment modality match (if not already filtered)
            if patient.treatment_modality:
                doc_treatments = doc['treatment_modality']
                if isinstance(doc_treatments, str):
                    doc_treatments = [t.strip() for t in doc_treatments.split(',')]
                elif isinstance(doc_treatments, list):
                    doc_treatments = [str(t) for t in doc_treatments]
                else:
                    doc_treatments = []
                
                if patient.treatment_modality.lower() in [t.lower() for t in doc_treatments]:
                    score *= 1.2  # Treatment match
            
            doc['score'] = score
            scored_documents.append(doc)  # Include all results (score is from Qdrant)
        
        # Sort by score and return top matches
        scored_documents.sort(key=lambda x: x['score'], reverse=True)
        return scored_documents[:limit]
    
    def compare_treatment_options(self, patient: PatientProfile) -> Dict:
        """
        Compare treatment options for patient profile.
        
        Returns:
            Dictionary with treatment options and their characteristics
        """
        matching_docs = self.find_matching_documents(patient, limit=50)
        
        # Group by treatment modality
        treatment_groups = {}
        
        for doc in matching_docs:
            treatments = doc.get('treatment_modality', '')
            if isinstance(treatments, str):
                treatments = [t.strip() for t in treatments.split(',') if t.strip()]
            
            for treatment in treatments:
                if treatment not in treatment_groups:
                    treatment_groups[treatment] = {
                        "treatment": treatment,
                        "document_count": 0,
                        "age_ranges": set(),
                        "cancer_types": set(),
                        "documents": []
                    }
                
                treatment_groups[treatment]["document_count"] += 1
                if doc.get('age_range'):
                    treatment_groups[treatment]["age_ranges"].add(doc['age_range'])
                if doc.get('cancer_type'):
                    treatment_groups[treatment]["cancer_types"].add(doc['cancer_type'])
                treatment_groups[treatment]["documents"].append(doc['doc_id'])
        
        # Convert sets to lists for JSON serialization
        for treatment in treatment_groups.values():
            treatment["age_ranges"] = list(treatment["age_ranges"])
            treatment["cancer_types"] = list(treatment["cancer_types"])
        
        return {
            "patient_profile": {
                "age": patient.age,
                "cancer_type": patient.cancer_type,
                "stage": patient.stage,
                "treatment_modality": patient.treatment_modality
            },
            "treatment_options": list(treatment_groups.values()),
            "total_matching_documents": len(matching_docs)
        }
    
    def get_patient_characteristics_summary(self, patient: PatientProfile) -> Dict:
        """
        Get summary of patient characteristics from matching documents.
        """
        matching_docs = self.find_matching_documents(patient, limit=30)
        
        # Query Neo4j for aggregated statistics
        with self.neo4j_driver.session() as session:
            # Get common characteristics
            query = """
                MATCH (d:Document)
            """
            
            if patient.cancer_type:
                query += """
                    MATCH (d)-[:HAS_CANCER_TYPE]->(c:CancerType {name: $cancer_type})
                """
            
            query += """
                RETURN d.age_range as age_range, count(d) as count
                WHERE d.age_range IS NOT NULL
                ORDER BY count DESC
                LIMIT 10
            """
            
            age_distribution = session.run(query, cancer_type=patient.cancer_type).data()
        
        return {
            "matching_documents": len(matching_docs),
            "age_distribution": age_distribution,
            "top_matches": matching_docs[:5]
        }
    
    def generate_comparison_report(self, patient: PatientProfile) -> str:
        """
        Generate a human-readable comparison report.
        """
        comparison = self.compare_treatment_options(patient)
        
        report = f"""
PATIENT PROFILE COMPARISON REPORT
==================================

Patient Characteristics:
- Age: {patient.age or 'Not specified'}
- Cancer Type: {patient.cancer_type or 'Not specified'}
- Stage: {patient.stage or 'Not specified'}
- Treatment Modality: {patient.treatment_modality or 'Not specified'}

Matching Documents: {comparison['total_matching_documents']}

Treatment Options:
"""
        
        for treatment in comparison['treatment_options']:
            report += f"""
{treatment['treatment']}:
  - Found in {treatment['document_count']} documents
  - Age ranges: {', '.join(treatment['age_ranges']) if treatment['age_ranges'] else 'N/A'}
  - Cancer types: {', '.join(treatment['cancer_types']) if treatment['cancer_types'] else 'N/A'}
"""
        
        return report
    
    def close(self):
        """Close connections."""
        self.neo4j_driver.close()


if __name__ == "__main__":
    # Example usage
    comparator = PatientComparison()
    
    patient = PatientProfile(
        age=70,
        cancer_type="prostate",
        treatment_modality="radiation"
    )
    
    matches = comparator.find_matching_documents(patient)
    print(f"Found {len(matches)} matching documents")
    
    comparison = comparator.compare_treatment_options(patient)
    print(comparison)
    
    report = comparator.generate_comparison_report(patient)
    print(report)
    
    comparator.close()

