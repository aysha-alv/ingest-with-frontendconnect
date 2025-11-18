#!/usr/bin/env python3
"""
Check Neo4j Relationships
Verifies that all expected relationships are created in Neo4j
"""

import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
neo4j_password = os.getenv('NEO4J_PASSWORD')

print("=" * 70)
print("Neo4j Relationships Checker")
print("=" * 70)

try:
    driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
    driver.verify_connectivity()
    
    with driver.session() as session:
        # Check node counts
        print("\n1. Node Counts:")
        print("-" * 70)
        
        doc_count = session.run("MATCH (d:Document) RETURN count(d) as count").single()['count']
        print(f"   Documents: {doc_count}")
        
        cancer_type_count = session.run("MATCH (c:CancerType) RETURN count(c) as count").single()['count']
        print(f"   Cancer Types: {cancer_type_count}")
        
        treatment_count = session.run("MATCH (t:Treatment) RETURN count(t) as count").single()['count']
        print(f"   Treatments: {treatment_count}")
        
        ontology_count = session.run("MATCH (o:OntologyTerm) RETURN count(o) as count").single()['count']
        print(f"   Ontology Terms: {ontology_count}")
        
        # Check relationship types
        print("\n2. Relationship Types:")
        print("-" * 70)
        
        rel_types = session.run("""
            CALL db.relationshipTypes() YIELD relationshipType
            RETURN relationshipType
            ORDER BY relationshipType
        """).data()
        
        if rel_types:
            for rel in rel_types:
                rel_type = rel['relationshipType']
                count = session.run(f"MATCH ()-[r:{rel_type}]->() RETURN count(r) as count").single()['count']
                print(f"   {rel_type}: {count} relationships")
        else:
            print("   ⚠️  No relationships found!")
        
        # Check specific expected relationships
        print("\n3. Expected Relationships:")
        print("-" * 70)
        
        expected_rels = [
            ("HAS_CANCER_TYPE", "Document → CancerType"),
            ("DESCRIBES_TREATMENT", "Document → Treatment"),
            ("HAS_ONTOLOGY_TERM", "Document → OntologyTerm"),
        ]
        
        for rel_type, description in expected_rels:
            try:
                count = session.run(f"MATCH ()-[r:{rel_type}]->() RETURN count(r) as count").single()['count']
                if count > 0:
                    print(f"   ✅ {rel_type} ({description}): {count} relationships")
                else:
                    print(f"   ❌ {rel_type} ({description}): NOT FOUND")
            except Exception as e:
                print(f"   ❌ {rel_type} ({description}): ERROR - {e}")
        
        # Sample relationships
        print("\n4. Sample Relationships:")
        print("-" * 70)
        
        # Document → CancerType
        sample_cancer = session.run("""
            MATCH (d:Document)-[:HAS_CANCER_TYPE]->(c:CancerType)
            RETURN d.id as doc_id, c.name as cancer_type
            LIMIT 5
        """).data()
        
        if sample_cancer:
            print("   Document → CancerType:")
            for rel in sample_cancer:
                print(f"      {rel.get('doc_id', 'N/A')} → {rel.get('cancer_type', 'N/A')}")
        else:
            print("   ⚠️  No Document → CancerType relationships found")
        
        # Document → Treatment
        sample_treatment = session.run("""
            MATCH (d:Document)-[:DESCRIBES_TREATMENT]->(t:Treatment)
            RETURN d.id as doc_id, t.name as treatment
            LIMIT 5
        """).data()
        
        if sample_treatment:
            print("\n   Document → Treatment:")
            for rel in sample_treatment:
                print(f"      {rel.get('doc_id', 'N/A')} → {rel.get('treatment', 'N/A')}")
        else:
            print("\n   ⚠️  No Document → Treatment relationships found")
        
        # Document → OntologyTerm
        sample_ontology = session.run("""
            MATCH (d:Document)-[:HAS_ONTOLOGY_TERM]->(o:OntologyTerm)
            RETURN d.id as doc_id, o.code as ontology_code
            LIMIT 5
        """).data()
        
        if sample_ontology:
            print("\n   Document → OntologyTerm:")
            for rel in sample_ontology:
                print(f"      {rel.get('doc_id', 'N/A')} → {rel.get('ontology_code', 'N/A')}")
        else:
            print("\n   ⚠️  No Document → OntologyTerm relationships found")
        
        # Check document properties
        print("\n5. Document Properties:")
        print("-" * 70)
        
        sample_doc = session.run("""
            MATCH (d:Document)
            RETURN keys(d) as props, d.id as doc_id
            LIMIT 1
        """).data()
        
        if sample_doc:
            props = sample_doc[0].get('props', [])
            print(f"   Document properties: {', '.join(props)}")
            print(f"   Sample doc_id: {sample_doc[0].get('doc_id', 'N/A')}")
        else:
            print("   ⚠️  No documents found")
        
    driver.close()
    
    print("\n" + "=" * 70)
    print("✅ Relationship check complete!")
    print("=" * 70)
    
except Exception as e:
    print(f"\n❌ Error connecting to Neo4j: {e}")
    print("\nTroubleshooting:")
    print("1. Check NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD in .env")
    print("2. Verify Neo4j is running")
    print("3. Run: python3 check_neo4j_uri.py")

