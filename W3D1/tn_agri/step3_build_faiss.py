import json
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

# Fields to include in each scheme's text, with the label shown before each value
TEXT_FIELDS = [
    ("name", "Scheme"),
    ("department", "Department"),
    ("sponsored_by", "Sponsored by"),
    ("beneficiaries", "Beneficiaries"),
    ("benefit_type", "Type of benefit"),
    ("funding_pattern", "Funding pattern / benefit amount"),
    ("description", "Description / eligibility"),
    ("income", "Income limit"),
    ("age_from", "Minimum age"),
    ("age_to", "Maximum age"),
    ("community", "Community"),
    ("how_to_avail", "How to avail"),
]


# Joins one scheme's fields into a single readable text, skipping empty fields
def scheme_to_text(s: dict) -> str:
    lines = []
    for key, label in TEXT_FIELDS:
        value = s.get(key, "").strip()
        if value and value.lower() != "na":
            lines.append(f"{label}: {value}")
    return "\n".join(lines)


# Makes one LangChain Document per scheme: text to search + metadata (name, url, department...)
def build_documents(schemes: list[dict]) -> list[Document]:
    return [
        Document(
            page_content=scheme_to_text(s),
            metadata={
                "name": s["name"],
                "url": s["url"],
                "department": s.get("department", ""),
                "beneficiaries": s.get("beneficiaries", ""),
                "benefit_type": s.get("benefit_type", ""),
                "sponsored_by": s.get("sponsored_by", ""),
            },
        )
        for s in schemes
    ]


# Main: load schemes.json, embed all documents, save the FAISS index, run one test search
if __name__ == "__main__":
    with open("schemes.json", encoding="utf-8") as f:
        schemes = json.load(f)

    docs = build_documents(schemes)
    print(f"Created {len(docs)} documents\n")
    print("Example:\n" + docs[0].page_content + "\n")

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectorstore = FAISS.from_documents(docs, embeddings)   # embed all docs and build the index
    vectorstore.save_local("faiss_index")                  # save to disk for the chatbot
    print("Saved FAISS index to faiss_index/\n")

    # Quick test: the gypsum oil seeds scheme should come first
    question = "Who is eligible for distribution of gypsum for oil seeds?"
    print(f"Test: {question}")
    for doc, score in vectorstore.similarity_search_with_score(question, k=3):
        print(f"  {score:.3f} | {doc.metadata['name']}")