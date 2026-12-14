import time
import streamlit as st
from hybrid_retriever import HybridRetriever
from rag_chain import build_chain, stream_answer

st.set_page_config(page_title="TN Agri Schemes Assistant", page_icon="🌾", layout="centered")

# ---------- Styling: modern look (header, cards, pills) ----------
st.markdown("""
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 820px;}
.hero {background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 55%, #66BB6A 100%);
       color: white; padding: 1.6rem 1.8rem; border-radius: 18px; margin-bottom: 1.2rem;}
.hero h1 {font-size: 1.7rem; margin: 0 0 .3rem 0; color: white;}
.hero p {margin: 0; opacity: .9; font-size: .95rem;}
.pill {display: inline-block; background: rgba(255,255,255,.18); padding: .2rem .7rem;
       border-radius: 999px; font-size: .78rem; margin: .7rem .35rem 0 0;}
.src-card {background: #FFFFFF; border: 1px solid #E3E9E0; border-left: 4px solid #2E7D32;
           border-radius: 10px; padding: .6rem .9rem; margin: .4rem 0;}
.src-card a {color: #1B5E20; font-weight: 600; text-decoration: none;}
.src-card span {color: #6B7A6C; font-size: .8rem;}
.label {font-size: .8rem; font-weight: 600; color: #2E7D32; text-transform: uppercase;
        letter-spacing: .04em; margin-bottom: .3rem;}
</style>
""", unsafe_allow_html=True)


# Loads FAISS + Neo4j + the LLM chain once and reuses them for every question
@st.cache_resource(show_spinner="Loading knowledge base...")
def load_resources():
    return HybridRetriever(), build_chain()


# Shows source schemes as clickable cards
def render_sources(sources: list[dict]):
    st.markdown('<div class="label">Sources</div>', unsafe_allow_html=True)
    for s in sources:
        st.markdown(f'<div class="src-card"><a href="{s["url"]}" target="_blank">{s["name"]}</a>'
                    f'<br><span>tn.gov.in · scheme details</span></div>', unsafe_allow_html=True)


# Shows side by side what the vector DB and the knowledge graph each returned
def render_retrieval_details(details: dict):
    with st.expander("See what each source found"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="label">Vector DB (FAISS)</div>', unsafe_allow_html=True)
            for name in details["vector"]:
                st.markdown(f"- {name}")
        with col2:
            st.markdown('<div class="label">Knowledge graph (Neo4j)</div>', unsafe_allow_html=True)
            st.markdown(f"**Entities:** {', '.join(details['entities']) or 'none'}")
            for f in details["facts"]:
                st.caption(f)
            if details["graph_schemes"]:
                st.markdown(f"**{len(details['graph_schemes'])} linked schemes**")
                for name in details["graph_schemes"]:
                    st.markdown(f"- {name}")


# ---------- Header ----------
st.markdown("""
<div class="hero">
  <h1>🌾 TN Agri Schemes Assistant</h1>
  <p>Ask about Tamil Nadu Agriculture schemes — eligibility, benefits and how to apply.</p>
  <span class="pill">Hybrid RAG</span><span class="pill">FAISS vector search</span>
  <span class="pill">Neo4j knowledge graph</span><span class="pill">GPT-4o mini</span>
</div>
""", unsafe_allow_html=True)

retriever, chain = load_resources()

# ---------- Sidebar: sample questions + clear chat ----------
SAMPLE_QUESTIONS = [
    "Who is eligible for distribution of gypsum for oil seeds?",
    "List all subsidy schemes for farmers",
    "How do I apply for distribution of rhizobium?",
    "What training schemes are available for farmers?",
]
with st.sidebar:
    st.markdown("### Try asking")
    for q in SAMPLE_QUESTIONS:
        if st.button(q, use_container_width=True):
            st.session_state.pending_question = q
    st.divider()
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.caption("Data: tn.gov.in scheme pages · 53 schemes")

# ---------- Chat history ----------
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑‍🌾" if msg["role"] == "user" else "🌾"):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            render_sources(msg["sources"])
            render_retrieval_details(msg["details"])

# ---------- New question (typed or from a sample button) ----------
question = st.chat_input("Ask about any TN agriculture scheme...")
if not question and st.session_state.get("pending_question"):
    question = st.session_state.pop("pending_question")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑‍🌾"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🌾"):
        # Step-by-step process shown live while searching
        with st.status("Thinking...", expanded=True) as status:
            try:
                start = time.time()
                st.write("🔎 Searching vector DB (FAISS) for similar schemes...")
                st.write("🕸️ Searching knowledge graph (Neo4j) for connected schemes...")
                result = retriever.retrieve(question)
                st.write(f"✅ Found {len(result['vector_docs'])} schemes by meaning, "
                         f"{len(result['graph_schemes'])} by graph links "
                         f"({time.time() - start:.1f}s)")
                st.write("✍️ Generating answer...")
                status.update(label="Searched FAISS + knowledge graph", state="complete", expanded=False)
            except Exception as e:
                status.update(label="Search failed", state="error")
                st.error("Couldn't reach the knowledge base. If Neo4j is paused, resume it in "
                         "console.neo4j.io and try again.")
                st.caption(str(e))
                st.stop()

        # Stream the LLM answer word by word
        answer = st.write_stream(stream_answer(chain, result["context"], question))

        details = {
            "vector": [d.metadata["name"] for d in result["vector_docs"]],
            "entities": result["entities"],
            "facts": result["graph_facts"],
            "graph_schemes": result["graph_schemes"],
        }
        render_sources(result["sources"])
        render_retrieval_details(details)

    st.session_state.messages.append({
        "role": "assistant", "content": answer,
        "sources": result["sources"], "details": details,
    })