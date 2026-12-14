import os, sys, certifi
if sys.platform == "win32":                       # Windows SSL fix for Neo4j's secure connection
    os.environ.setdefault("SSL_CERT_FILE", certifi.where())

import json
import re
from dotenv import load_dotenv
from langchain_neo4j import Neo4jGraph

load_dotenv()


# Cleans a field value: trims spaces and treats "na" / "-" as empty
def clean(value: str) -> str:
    value = (value or "").strip()
    return "" if value.lower() in ("na", "-", "n/a") else value


# Splits a beneficiaries value like "Farmers, Women / SC-ST" into separate names
def split_beneficiaries(value: str) -> list[str]:
    parts = re.split(r",|/|;", clean(value))
    return [p.strip() for p in parts if p.strip()]


# Turns schemes.json into rows ready to send to Neo4j (entity extraction by rules)
def prepare_rows(schemes: list[dict]) -> list[dict]:
    return [{
        "url": s["url"],
        "name": s["name"],
        "description": clean(s.get("description")),
        "funding_pattern": clean(s.get("funding_pattern")),
        "how_to_avail": clean(s.get("how_to_avail")),
        "department": clean(s.get("department")),
        "sponsored_by": clean(s.get("sponsored_by")),
        "benefit_type": clean(s.get("benefit_type")),
        "beneficiaries": split_beneficiaries(s.get("beneficiaries")),
    } for s in schemes]


# Cypher: creates Scheme nodes and links them to shared nodes (relationship mapping; MERGE = no duplicates)
BUILD_QUERY = """
UNWIND $rows AS row
MERGE (s:Scheme {url: row.url})
SET s.name = row.name,
    s.description = row.description,
    s.funding_pattern = row.funding_pattern,
    s.how_to_avail = row.how_to_avail
FOREACH (d IN CASE WHEN row.department <> '' THEN [row.department] ELSE [] END |
    MERGE (n:Department {name: d})   MERGE (s)-[:OFFERED_BY]->(n))
FOREACH (sp IN CASE WHEN row.sponsored_by <> '' THEN [row.sponsored_by] ELSE [] END |
    MERGE (n:Sponsor {name: sp})     MERGE (s)-[:SPONSORED_BY]->(n))
FOREACH (bt IN CASE WHEN row.benefit_type <> '' THEN [row.benefit_type] ELSE [] END |
    MERGE (n:BenefitType {name: bt}) MERGE (s)-[:PROVIDES]->(n))
FOREACH (b IN row.beneficiaries |
    MERGE (n:Beneficiary {name: b})  MERGE (s)-[:FOR_BENEFICIARY]->(n))
"""


# Main: connect to Neo4j, clear old data, store the graph, print a summary and a test
if __name__ == "__main__":
    with open("schemes.json", encoding="utf-8") as f:
        schemes = json.load(f)

    graph = Neo4jGraph(
        url=os.getenv("NEO4J_URI"),
        username=os.getenv("NEO4J_USERNAME"),
        password=os.getenv("NEO4J_PASSWORD"),
    )
    print("Connected to Neo4j")

    graph.query("MATCH (n) DETACH DELETE n")                         # remove old data (movie demo)
    graph.query(BUILD_QUERY, params={"rows": prepare_rows(schemes)}) # graph storage in Neo4j
    print(f"Loaded {len(schemes)} schemes into the graph\n")

    # Summary: how many nodes of each type
    for row in graph.query("MATCH (n) RETURN labels(n)[0] AS type, count(*) AS count ORDER BY count DESC"):
        print(f"  {row['type']:12} {row['count']}")

    # Test: subsidy schemes for farmers
    print("\nTest: subsidy schemes for farmers")
    rows = graph.query("""
        MATCH (s:Scheme)-[:FOR_BENEFICIARY]->(:Beneficiary {name: 'Farmers'}),
              (s)-[:PROVIDES]->(:BenefitType {name: 'Subsidy'})
        RETURN s.name AS scheme LIMIT 10
    """)
    for r in rows:
        print("  -", r["scheme"])