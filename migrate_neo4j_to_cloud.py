#!/usr/bin/env python3
"""
Migrate Neo4j data from localhost to cloud instance (Neo4j Aura or GCP VM).

This script:
1. Connects to local Neo4j
2. Exports all nodes and relationships
3. Connects to cloud Neo4j
4. Imports all data
"""

import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
import json
from typing import Dict, List

load_dotenv()

def export_from_local(local_uri: str = None, local_user: str = None, local_password: str = None) -> Dict:
    """Export all data from local Neo4j."""
    if local_uri is None:
        local_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    if local_user is None:
        local_user = os.getenv('NEO4J_USER') or os.getenv('NEO4J_USERNAME', 'neo4j')
    if local_password is None:
        local_password = os.getenv('NEO4J_PASSWORD')
    
    print("📤 Exporting data from local Neo4j...")
    print(f"   URI: {local_uri}")
    
    driver = GraphDatabase.driver(local_uri, auth=(local_user, local_password))
    
    data = {
        "documents": [],
        "cancer_types": [],
        "treatments": [],
        "ontology_terms": [],
        "relationships": []
    }
    
    try:
        with driver.session() as session:
            # Export Documents
            print("   Exporting documents...")
            doc_result = session.run("MATCH (d:Document) RETURN d")
            for record in doc_result:
                doc = dict(record['d'])
                data["documents"].append(doc)
            
            # Export Cancer Types
            print("   Exporting cancer types...")
            ct_result = session.run("MATCH (c:CancerType) RETURN c")
            for record in ct_result:
                ct = dict(record['c'])
                data["cancer_types"].append(ct)
            
            # Export Treatments
            print("   Exporting treatments...")
            t_result = session.run("MATCH (t:Treatment) RETURN t")
            for record in t_result:
                t = dict(record['t'])
                data["treatments"].append(t)
            
            # Export Ontology Terms
            print("   Exporting ontology terms...")
            o_result = session.run("MATCH (o:OntologyTerm) RETURN o")
            for record in o_result:
                o = dict(record['o'])
                data["ontology_terms"].append(o)
            
            # Export Relationships
            print("   Exporting relationships...")
            rel_result = session.run("""
                MATCH (a)-[r]->(b)
                RETURN type(r) as rel_type, 
                       labels(a)[0] as from_label, 
                       a.id as from_id,
                       labels(b)[0] as to_label,
                       b.id as to_id
            """)
            for record in rel_result:
                data["relationships"].append({
                    "type": record['rel_type'],
                    "from": {"label": record['from_label'], "id": record['from_id']},
                    "to": {"label": record['to_label'], "id": record['to_id']}
                })
        
        print(f"✅ Exported: {len(data['documents'])} documents, {len(data['relationships'])} relationships")
        return data
        
    finally:
        driver.close()


def import_to_cloud(data: Dict, cloud_uri: str, cloud_user: str, cloud_password: str):
    """Import data to cloud Neo4j."""
    print(f"\n📥 Importing data to cloud Neo4j...")
    print(f"   URI: {cloud_uri}")
    
    driver = GraphDatabase.driver(cloud_uri, auth=(cloud_user, cloud_password))
    
    try:
        with driver.session() as session:
            # Clear existing data (optional - comment out if you want to keep existing)
            print("   Clearing existing data...")
            session.run("MATCH (n) DETACH DELETE n")
            
            # Import Documents
            print(f"   Importing {len(data['documents'])} documents...")
            for doc in data['documents']:
                props = {k: v for k, v in doc.items() if k != 'id'}
                session.run(
                    "CREATE (d:Document {id: $id}) SET d += $props",
                    id=doc.get('id'), props=props
                )
            
            # Import Cancer Types
            print(f"   Importing {len(data['cancer_types'])} cancer types...")
            for ct in data['cancer_types']:
                session.run(
                    "MERGE (c:CancerType {name: $name}) SET c += $props",
                    name=ct.get('name'), props={k: v for k, v in ct.items() if k != 'name'}
                )
            
            # Import Treatments
            print(f"   Importing {len(data['treatments'])} treatments...")
            for t in data['treatments']:
                session.run(
                    "MERGE (t:Treatment {name: $name}) SET t += $props",
                    name=t.get('name'), props={k: v for k, v in t.items() if k != 'name'}
                )
            
            # Import Ontology Terms
            print(f"   Importing {len(data['ontology_terms'])} ontology terms...")
            for o in data['ontology_terms']:
                session.run(
                    "MERGE (o:OntologyTerm {code: $code}) SET o += $props",
                    code=o.get('code'), props={k: v for k, v in o.items() if k != 'code'}
                )
            
            # Import Relationships
            print(f"   Importing {len(data['relationships'])} relationships...")
            for rel in data['relationships']:
                from_label = rel['from']['label']
                from_id = rel['from']['id']
                to_label = rel['to']['label']
                to_id = rel['to']['id']
                rel_type = rel['type']
                
                # Build relationship query based on labels
                if from_label == 'Document':
                    if to_label == 'CancerType':
                        session.run(f"""
                            MATCH (d:Document {{id: $from_id}})
                            MATCH (c:CancerType {{name: $to_id}})
                            MERGE (d)-[:{rel_type}]->(c)
                        """, from_id=from_id, to_id=to_id)
                    elif to_label == 'Treatment':
                        session.run(f"""
                            MATCH (d:Document {{id: $from_id}})
                            MATCH (t:Treatment {{name: $to_id}})
                            MERGE (d)-[:{rel_type}]->(t)
                        """, from_id=from_id, to_id=to_id)
                    elif to_label == 'OntologyTerm':
                        session.run(f"""
                            MATCH (d:Document {{id: $from_id}})
                            MATCH (o:OntologyTerm {{code: $to_id}})
                            MERGE (d)-[:{rel_type}]->(o)
                        """, from_id=from_id, to_id=to_id)
        
        print("✅ Import complete!")
        
        # Verify
        with driver.session() as session:
            doc_count = session.run("MATCH (d:Document) RETURN count(d) as count").single()['count']
            rel_count = session.run("MATCH ()-[r]->() RETURN count(r) as count").single()['count']
            print(f"\n✅ Verification:")
            print(f"   Documents: {doc_count}")
            print(f"   Relationships: {rel_count}")
        
    finally:
        driver.close()


def main():
    """Main migration function."""
    print("="*70)
    print("Neo4j Cloud Migration Tool")
    print("="*70)
    print()
    
    # Get cloud Neo4j details from .env
    cloud_uri = os.getenv('NEO4J_URI')
    cloud_user = os.getenv('NEO4J_USER') or os.getenv('NEO4J_USERNAME', 'neo4j')
    cloud_password = os.getenv('NEO4J_PASSWORD')
    
    # Check if we have cloud credentials
    if not cloud_uri or not cloud_password:
        print("❌ Error: Cloud Neo4j credentials not found in .env")
        print("   Required: NEO4J_URI, NEO4J_PASSWORD")
        return
    
    # Check if cloud URI is Aura (not localhost)
    if 'localhost' in cloud_uri or '127.0.0.1' in cloud_uri:
        print("❌ Error: NEO4J_URI in .env is still localhost")
        print("   Please update .env with your Neo4j Aura URI")
        return
    
    print(f"✅ Using cloud Neo4j from .env:")
    print(f"   URI: {cloud_uri}")
    print(f"   User: {cloud_user}")
    print()
    
    # Get local Neo4j details (hardcoded for localhost)
    local_uri = 'bolt://localhost:7687'
    local_user = 'neo4j'
    local_password = os.getenv('NEO4J_PASSWORD', 'seven+1=7')  # Try to get from .env, fallback
    
    print(f"📤 Exporting from local Neo4j:")
    print(f"   URI: {local_uri}")
    print()
    
    # Export from local (using hardcoded localhost credentials)
    # Note: We need to use the local Neo4j password, not the Aura password
    # Try common local passwords or prompt
    if not local_password:
        print("⚠️  Local Neo4j password not found in .env")
        print("   Trying common default password...")
        local_password = 'seven+1=7'  # Your local password from earlier
    
    data = export_from_local(local_uri=local_uri, local_user=local_user, local_password=local_password)
    
    # Save backup
    backup_file = "neo4j_backup.json"
    with open(backup_file, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"\n💾 Backup saved to: {backup_file}")
    
    # Import to cloud
    print(f"\n📥 Importing {len(data['documents'])} documents to Neo4j Aura...")
    import_to_cloud(data, cloud_uri, cloud_user, cloud_password)
    
    print("\n✅ Migration complete!")
    print(f"\nYour .env is already configured with:")
    print(f"  NEO4J_URI={cloud_uri}")
    print(f"  NEO4J_USERNAME={cloud_user}")


if __name__ == "__main__":
    main()

