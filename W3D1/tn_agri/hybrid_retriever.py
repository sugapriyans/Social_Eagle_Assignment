import os, sys, certifi
if sys.platform == "win32":                       # Windows SSL fix for Neo4j
    os.environ.setdefault("SSL_CERT_FILE", certifi.where())

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_neo4j import Neo4jGraph

load_dotenv()


class HybridRetriever:
    # Loads FAISS from disk and connects to Neo4j once (reused for every question)
    def __init__(self, faiss_path: str = "faiss_index", k: int = 3):
        self.k = k
        self.vectorstore = FAISS.load_local(
            faiss_path,
            OpenAIEmbeddings(model="text-embedding-3-small"),
            allow_dangerous_deserialization=True,   # safe: it's our own saved index
        )
        self.graph = Neo4jGraph(
            url=os.getenv("NEO4J_URI"),
            username=os.getenv("NEO4J_USERNAME"),
            password=os.getenv("NEO4J_PASSWORD"),
        )
        # Names of shared nodes (Farmers, Subsidy, State...) used to spot entities in questions
        self.entity_names = [r["name"] for r in self.graph.query(
            "MATCH (n) WHERE NOT n:Scheme RETURN DISTINCT n.name AS name")]

    # Vector side: top-k schemes most similar in meaning to the question
    def vector_search(self, question: str):
        return self.vectorstore.similarity_search(question, k=self.k)

    # Finds graph entities mentioned in the question ("farmer" -> Farmers, "subsidy" -> Subsidy)
    def find_entities(self, question: str) -> list[str]:
        q = question.lower()
        return [n for n in self.entity_names if n.lower().rstrip("s") in q]

    # Graph side A: schemes connected to ALL entities in the question (e.g. Farmers AND Subsidy)
    def schemes_by_entities(self, entities: list[str]) -> list[str]:
        if not entities:
            return []
        rows = self.graph.query("""
            MATCH (s:Scheme)
            WHERE ALL(e IN $names WHERE EXISTS { MATCH (s)--(n) WHERE n.name = e })
            RETURN s.name AS name ORDER BY name LIMIT 30
        """, params={"names": entities})
        return [r["name"] for r in rows]

    # Graph side B: connections (department, sponsor, benefit, beneficiaries) of the vector results
    def facts_for_schemes(self, urls: list[str]) -> list[str]:
        rows = self.graph.query("""
            MATCH (s:Scheme)-[r]->(n) WHERE s.url IN $urls
            RETURN s.name AS scheme, collect(type(r) + ': ' + n.name) AS facts
        """, params={"urls": urls})
        return [f"{r['scheme']} -> " + "; ".join(r["facts"]) for r in rows]

    # Runs both searches and returns one combined context + sources for the LLM
    def retrieve(self, question: str) -> dict:
        docs = self.vector_search(question)
        entities = self.find_entities(question)
        matched = self.schemes_by_entities(entities)
        facts = self.facts_for_schemes([d.metadata["url"] for d in docs])

        context = "### Scheme details (vector search)\n"
        context += "\n\n".join(d.page_content for d in docs)
        context += "\n\n### Graph facts (knowledge graph)\n" + "\n".join(facts)
        if matched:
            context += (f"\n\n### All schemes linked to {', '.join(entities)} (knowledge graph)\n"
                        + "\n".join(f"- {m}" for m in matched))

        return {
            "context": context,
            "vector_docs": docs,
            "entities": entities,
            "graph_schemes": matched,
            "graph_facts": facts,
            "sources": [{"name": d.metadata["name"], "url": d.metadata["url"]} for d in docs],
        }


# Interactive test: type a question, see what FAISS and Neo4j each returned
if __name__ == "__main__":
    retriever = HybridRetriever()
    print("Ask a question (type 'quit' to stop)\n")

    while True:
        q = input("Question: ").strip()
        if q.lower() in ("quit", "exit", "q"):
            break
        if not q:
            continue

        result = retriever.retrieve(q)

    """ print("\n========== VECTOR DB (FAISS) ==========")
        for i, d in enumerate(result["vector_docs"], 1):
            print(f"\n[{i}] {d.metadata['name']}")
            print(d.page_content)

        print("\n========== KNOWLEDGE GRAPH (Neo4j) ==========")
        print("Entities found in question:", result["entities"] or "none")
        print("\nFacts for the FAISS schemes:")
        for f in result["graph_facts"]:
            print("  -", f)
        if result["graph_schemes"]:
            print(f"\nSchemes linked to {', '.join(result['entities'])}:")
            for s in result["graph_schemes"]:
                print("  -", s)

        print("\n" + "=" * 50 + "\n")"""