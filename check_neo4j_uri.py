#!/usr/bin/env python3
"""
Check Neo4j Connection and URI
Helps you find your Neo4j cloud URI if using Neo4j Aura
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 70)
print("Neo4j Connection Checker")
print("=" * 70)

neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
neo4j_password = os.getenv('NEO4J_PASSWORD')

print(f"\nCurrent Configuration:")
print(f"  NEO4J_URI: {neo4j_uri}")
print(f"  NEO4J_USER: {neo4j_user}")
print(f"  NEO4J_PASSWORD: {'SET' if neo4j_password else 'NOT SET'}")

# Check if it's localhost
if 'localhost' in neo4j_uri or '127.0.0.1' in neo4j_uri:
    print("\n⚠️  WARNING: You're using localhost!")
    print("   For production, you need a Neo4j Cloud instance.")
    print("\n   Options:")
    print("   1. Neo4j Aura (Cloud): https://neo4j.com/cloud/aura/")
    print("   2. Neo4j on GCP VM: Use the VM's external IP")
    print("   3. Docker on server: Use server's public IP")
    
    print("\n   If you have Neo4j Aura:")
    print("   - Go to https://console.neo4j.io/")
    print("   - Select your database")
    print("   - Copy the 'Connection URI' (looks like: neo4j+s://xxxxx.databases.neo4j.io)")
    print("   - Update your .env file with: NEO4J_URI=<your-aura-uri>")
else:
    print(f"\n✓ Using cloud/remote Neo4j: {neo4j_uri}")

# Test connection
print("\n" + "=" * 70)
print("Testing Connection...")
print("=" * 70)

try:
    from neo4j import GraphDatabase
    
    if not neo4j_password:
        print("\n✗ Cannot test: NEO4J_PASSWORD not set")
    else:
        print(f"\nAttempting to connect to {neo4j_uri}...")
        driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
        
        # Test connection
        driver.verify_connectivity()
        print("✓ Connection successful!")
        
        # Get database info
        with driver.session() as session:
            result = session.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0] as version, edition")
            for record in result:
                print(f"  - {record['name']}: {record['version']} ({record['edition']})")
            
            # Count nodes
            doc_count = session.run("MATCH (d:Document) RETURN count(d) as count").single()['count']
            print(f"\n  Documents in database: {doc_count}")
        
        driver.close()
        
except Exception as e:
    print(f"\n✗ Connection failed: {e}")
    print("\nTroubleshooting:")
    print("1. Check if Neo4j is running")
    print("2. Verify URI, username, and password")
    print("3. Check firewall/network settings")
    print("4. For Neo4j Aura, make sure you're using the correct URI format")

print("\n" + "=" * 70)
print("To update your Neo4j URI:")
print("1. Edit your .env file")
print("2. Change NEO4J_URI to your cloud instance URI")
print("3. For Neo4j Aura, it looks like: neo4j+s://xxxxx.databases.neo4j.io")
print("=" * 70)

