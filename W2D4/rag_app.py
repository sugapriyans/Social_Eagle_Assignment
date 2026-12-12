"""
Week 2 - Day 4: Multi-PDF RAG App with Sources
------------------------------------------------
Upload several PDFs, index them into ONE FAISS store, ask questions,
and get answers that cite the file name and page number.

Stack:
  - UI ............ Streamlit
  - Loader ........ PyPDFLoader (keeps page numbers in metadata)
  - Splitter ...... RecursiveCharacterTextSplitter
  - Embeddings .... HuggingFace all-MiniLM-L6-v2 (free, runs locally)
  - Vector store .. FAISS (in memory, kept in st.session_state)
  - LLM ........... OpenAI ChatOpenAI
  - Tracing ....... LangSmith (switched on by env variables only)

Run:  streamlit run rag_app.py
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import find_dotenv, load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ---------------------------------------------------------------------------
# 1. Config
# ---------------------------------------------------------------------------
# find_dotenv() walks up the folders, so the shared Assignments/.env is found
# even though this file lives in Assignments/W2D4/.
load_dotenv(find_dotenv())

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"          # uploaded PDFs are saved here
UPLOAD_DIR.mkdir(exist_ok=True)

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = "gpt-4o-mini"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
TOP_K = 4                                  # chunks retrieved per question

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You answer questions using ONLY the context below. The context comes "
     "from several PDF files; each chunk starts with its [Source: file | page].\n"
     "Rules:\n"
     "1. If the answer is not in the context, say \"I couldn't find that in "
     "the uploaded documents.\" Do not guess.\n"
     "2. If two sources disagree, do NOT pick one. Say they disagree and give "
     "each version with its file name and page.\n"
     "3. Keep the answer short and clear.\n\n"
     "Context:\n{context}"),
    ("human", "{question}"),
])

# ---------------------------------------------------------------------------
# 2. Cached resources (created once per server, not on every rerun)
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading embedding model (first run downloads ~90 MB)...")
def get_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBED_MODEL)


@st.cache_resource
def get_llm():
    return ChatOpenAI(model=LLM_MODEL, temperature=0)


# ---------------------------------------------------------------------------
# 3. Indexing helpers
# ---------------------------------------------------------------------------
def save_upload(uploaded_file) -> Path:
    """Write a Streamlit upload to uploads/ so PyPDFLoader gets a real path."""
    path = UPLOAD_DIR / uploaded_file.name
    path.write_bytes(uploaded_file.getvalue())
    return path


def load_and_split(uploaded_files):
    """Load every PDF, keep file name + page in metadata, split into chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks = []
    for f in uploaded_files:
        pages = PyPDFLoader(str(save_upload(f))).load()   # one Document per page
        for page in pages:
            page.metadata["source"] = f.name             # clean file name, not full path
        chunks.extend(splitter.split_documents(pages))   # metadata survives the split
    return chunks


def build_store(uploaded_files):
    chunks = load_and_split(uploaded_files)
    if not chunks:
        return None, 0
    store = FAISS.from_documents(chunks, get_embeddings())
    return store, len(chunks)


def files_key(uploaded_files):
    """Fingerprint of the current upload, so we re-index only when it changes."""
    return tuple(sorted((f.name, f.size) for f in uploaded_files))


def format_context(docs):
    return "\n\n".join(
        f"[Source: {d.metadata['source']} | page {d.metadata.get('page', 0) + 1}]\n"
        f"{d.page_content}"
        for d in docs
    )


def unique_sources(docs):
    """'file.pdf - page N' list, de-duplicated, in retrieval order."""
    seen = []
    for d in docs:
        label = f"{d.metadata['source']} - page {d.metadata.get('page', 0) + 1}"
        if label not in seen:
            seen.append(label)
    return seen


# ---------------------------------------------------------------------------
# 4. UI
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Multi-PDF RAG", page_icon="📚", layout="centered")
st.title("📚 Multi-PDF RAG with sources")

if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY not found. Add it to your .env file and restart.")
    st.stop()

with st.sidebar:
    st.header("1. Upload PDFs")
    files = st.file_uploader(
        "Choose one or more PDFs", type="pdf", accept_multiple_files=True
    )

    if st.button("Clear index"):
        for k in ("store", "indexed_key", "n_chunks", "file_names", "last"):
            st.session_state.pop(k, None)
        st.rerun()

    if os.getenv("LANGSMITH_TRACING", "").lower() == "true":
        st.caption(f"LangSmith tracing ON · project: {os.getenv('LANGSMITH_PROJECT', 'default')}")
    else:
        st.caption("LangSmith tracing OFF")

# --- Index once per set of files (this is why we use st.session_state) -----
if files and st.session_state.get("indexed_key") != files_key(files):
    with st.spinner(f"Reading and embedding {len(files)} PDF(s)..."):
        store, n_chunks = build_store(files)
    if store is None:
        st.error("No text could be extracted. Are these scanned PDFs?")
    else:
        st.session_state.store = store
        st.session_state.n_chunks = n_chunks
        st.session_state.file_names = [f.name for f in files]
        st.session_state.indexed_key = files_key(files)
        st.session_state.pop("last", None)

if "store" in st.session_state:
    st.success(
        f"Uploaded: {', '.join(st.session_state.file_names)}  \n"
        f"Indexed {st.session_state.n_chunks} chunks."
    )
else:
    st.info("Upload PDFs in the sidebar to begin.")
    st.stop()

# --- Ask ---------------------------------------------------------------------
st.header("2. Ask a question")
with st.form("ask"):
    question = st.text_input("Your question", placeholder="e.g. How many leave days do new joiners get?")
    submitted = st.form_submit_button("Ask")

if submitted and question.strip():
    with st.spinner("Searching your documents..."):
        retriever = st.session_state.store.as_retriever(search_kwargs={"k": TOP_K})
        docs = retriever.invoke(question)
        chain = PROMPT | get_llm()
        answer = chain.invoke(
            {"context": format_context(docs), "question": question}
        ).content
    st.session_state.last = {"q": question, "a": answer, "docs": docs}
elif submitted:
    st.warning("Type a question first.")

# --- Show the answer (kept in session_state so it survives reruns) ----------
if "last" in st.session_state:
    last = st.session_state.last
    st.markdown(f"**Q:** {last['q']}")
    st.markdown(f"**A:** {last['a']}")
    st.caption("Sources: " + " | ".join(unique_sources(last["docs"])))

    with st.expander("See retrieved chunks"):
        for i, d in enumerate(last["docs"], 1):
            st.markdown(
                f"**{i}. {d.metadata['source']} - page {d.metadata.get('page', 0) + 1}**"
            )
            st.text(d.page_content[:800])
