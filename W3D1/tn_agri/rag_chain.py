from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from hybrid_retriever import HybridRetriever

load_dotenv()

# Instructions for the LLM: answer only from the retrieved context
SYSTEM_PROMPT = """You are a helpful assistant for Tamil Nadu Government Agriculture schemes.
Answer the user's question using ONLY the context below. The context has two parts:
- "Scheme details" from vector search: full details of the most relevant schemes.
- "Graph facts" / "All schemes linked to ..." from the knowledge graph: connections and complete lists.

Rules:
- Use the scheme details for eligibility, benefits, funding and how to apply.
- Use the knowledge-graph lists when the user asks for all / which / list of schemes.
- Mention the scheme name(s) you used.
- If the answer is not in the context, say: "I couldn't find that in the TN schemes data."
- Keep the answer clear and short; use bullet points for lists.

Context:
{context}"""


# Builds the chain: prompt -> LLM (streaming) -> plain text
def build_chain():
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}"),
    ])
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, streaming=True)
    return prompt | llm | StrOutputParser()


# Yields the answer piece by piece (used by the terminal test and the Streamlit UI)
def stream_answer(chain, context: str, question: str):
    for chunk in chain.stream({"context": context, "question": question}):
        yield chunk


# Terminal test: retrieve with hybrid search, then stream the LLM answer
if __name__ == "__main__":
    retriever = HybridRetriever()
    chain = build_chain()
    print("TN Schemes chatbot (type 'quit' to stop)\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue

        print("  [1/3] Searching vector DB (FAISS)...")
        print("  [2/3] Searching knowledge graph (Neo4j)...")
        result = retriever.retrieve(question)
        print(f"        found {len(result['vector_docs'])} schemes by meaning, "
              f"{len(result['graph_schemes'])} by graph links {result['entities'] or ''}")
        print("  [3/3] Generating answer...\n")

        print("Bot: ", end="", flush=True)
        for piece in stream_answer(chain, result["context"], question):
            print(piece, end="", flush=True)          # print each piece as it arrives

        print("\n\nSources:")
        for s in result["sources"]:
            print(f"  - {s['name']}: {s['url']}")
        print()