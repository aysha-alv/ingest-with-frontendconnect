#!/usr/bin/env python3
"""
Fix and re-import Neo4j relationships with correct identifiers.
Exports from local Neo4j with proper node identifiers and imports to Aura.
"""

import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

# Local Neo4j (for export)
local_uri = 'bolt://localhost:7687'
local_user = 'neo4j'
local_password = 'seven+1=7'  # Your local password

# Aura Neo4j (for import)
aura_uri = os.getenv('NEO4J_URI')
aura_user = os.getenv('NEO4J_USERNAME', 'neo4j')
aura_password = os.getenv('NEO4J_PASSWORD')

print("="*70)
print("Fixing Neo4j Relationships")
print("="*70)
print()

# Step 1: Export relationships from local with correct identifiers
print("📤 Exporting relationships from local Neo4j...")
local_driver = GraphDatabase.driver(local_uri, auth=(local_user, local_password))

relationships = []

try:
    with local_driver.session() as session:
        # Export relationships with correct identifiers for each node type
        query = """
        MATCH (a)-[r]->(b)
        RETURN 
            type(r) as rel_type,
            labels(a)[0] as from_label,
            labels(b)[0] as to_label,
            a.id as from_id,
            CASE 
                WHEN 'Document' IN labels(b) THEN b.id
                WHEN 'CancerType' IN labels(b) THEN b.name
                WHEN 'Treatment' IN labels(b) THEN b.name
                WHEN 'OntologyTerm' IN labels(b) THEN b.code
                ELSE null
            END as to_id
        """
        
        result = session.run(query)
        for record in result:
            relationships.append({
                "type": record['rel_type'],
                "from_label": record['from_label'],
                "from_id": record['from_id'],
                "to_label": record['to_label'],
                "to_id": record['to_id']
            })
        
        print(f"✅ Exported {len(relationships)} relationships")
        print(f"   Sample: {relationships[0] if relationships else 'None'}")
        
finally:
    local_driver.close()

# Step 2: Import to Aura
print(f"\n📥 Importing {len(relationships)} relationships to Neo4j Aura...")
print(f"   URI: {aura_uri}")

aura_driver = GraphDatabase.driver(aura_uri, auth=(aura_user, aura_password))

try:
    with aura_driver.session() as session:
        imported = 0
        errors = 0
        
        for i, rel in enumerate(relationships):
            try:
                from_label = rel['from_label']
                from_id = rel['from_id']
                to_label = rel['to_label']
                to_id = rel['to_id']
                rel_type = rel['type']
                
                if not from_id or not to_id:
                    errors += 1
                    continue
                
                # Build the correct match query based on node types
                if from_label == 'Document' and to_label == 'CancerType':
                    session.run(f"""
                        MATCH (d:Document {{id: $from_id}})
                        MATCH (c:CancerType {{name: $to_id}})
                        MERGE (d)-[:{rel_type}]->(c)
                    """, from_id=from_id, to_id=to_id)
                    imported += 1
                    
                elif from_label == 'Document' and to_label == 'Treatment':
                    session.run(f"""
                        MATCH (d:Document {{id: $from_id}})
                        MATCH (t:Treatment {{name: $to_id}})
                        MERGE (d)-[:{rel_type}]->(t)
                    """, from_id=from_id, to_id=to_id)
                    imported += 1
                    
                elif from_label == 'Document' and to_label == 'OntologyTerm':
                    session.run(f"""
                        MATCH (d:Document {{id: $from_id}})
                        MATCH (o:OntologyTerm {{code: $to_id}})
                        MERGE (d)-[:{rel_type}]->(o)
                    """, from_id=from_id, to_id=to_id)
                    imported += 1
                
                if (i + 1) % 500 == 0:
                    print(f"   ... {i + 1}/{len(relationships)} relationships imported")
                    
            except Exception as e:
                errors += 1
                if errors <= 5:  # Only print first 5 errors
                    print(f"   ⚠️  Error importing relationship {i}: {e}")
        
        print(f"✅ Imported {imported} relationships")
        if errors > 0:
            print(f"⚠️  {errors} relationships had errors (missing identifiers)")
        
        # Verify
        print("\n🔍 Verifying relationships...")
        result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
        count = result.single()[0]
        print(f"✅ Total relationships in Aura: {count}")
        
        # Check by type
        result = session.run("""
            MATCH (d:Document)-[r]->()
            RETURN type(r) as rel_type, count(r) as count
            ORDER BY count DESC
        """)
        print("\n📊 Relationships by type:")
        for record in result:
            print(f"   {record['rel_type']}: {record['count']}")
        
finally:
    aura_driver.close()

print("\n✅ Relationship import complete!")

