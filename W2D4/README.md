# Week 2 · Day 4 — Multi-PDF RAG App with Sources

Upload several PDFs, index them into one FAISS vector store, ask questions, and get answers that cite the **file name and page number**.

## Folder structure

```
Assignments/
├── .env                  # shared API keys (already exists, NOT committed)
├── .gitignore            # already exists
├── venv/                 # shared virtual env
└── W2D4/
    ├── rag_app.py        # the whole app (single file, as required)
    ├── requirements.txt  # pip dependencies
    ├── .env.example      # which env variables are needed (no real keys)
    ├── .gitignore        # ignores uploads/ and __pycache__/
    ├── README.md         # this file
    └── uploads/          # created automatically; uploaded PDFs land here
```

## Architecture

**Indexing (runs once per set of files)**
Upload PDFs → save to `uploads/` → `PyPDFLoader` (page metadata) → `RecursiveCharacterTextSplitter` → HuggingFace embeddings (`all-MiniLM-L6-v2`, free, local) → FAISS store kept in `st.session_state`

**Query (every question)**
Question → FAISS retriever (top 4 chunks) → grounded prompt → `ChatOpenAI` (`gpt-4o-mini`) → answer + sources (`file.pdf - page N`)

**Tracing:** LangSmith picks up every retriever and LLM call automatically from the env variables.

## Design choices

- **Free embeddings:** HuggingFace `all-MiniLM-L6-v2` runs locally, so OpenAI is only used for the final answer. (The assignment hint uses `OpenAIEmbeddings`; swapping is a one-line change.)
- **`st.session_state`:** Streamlit reruns the whole script on every click. The FAISS store is saved in session state so PDFs are embedded once, not on every question. The app re-indexes automatically when the uploaded files change.
- **Sources:** `PyPDFLoader` stores the page (0-based) in metadata; the splitter keeps it. The app shows `page + 1` and overwrites `source` with the clean file name.
- **Conflicting documents:** the prompt tells the model to report disagreements with both sources instead of silently picking one.
- **Chunk size:** 1000 characters with 150 overlap. If one answer cites many scattered pages, try smaller chunks or a lower `TOP_K`.

## Setup (Windows, from the Assignments folder)

```bat
venv\Scripts\activate
cd W2D4
pip install -r requirements.txt
```

Add these to `Assignments/.env` (see `.env.example`):

```
OPENAI_API_KEY=...
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=...
LANGSMITH_PROJECT=multi-pdf-rag
```

## Run

```bat
streamlit run rag_app.py
```

The first run downloads the embedding model (about 90 MB).

## Example output

```
Uploaded: policy.pdf, handbook.pdf, faq.pdf
Indexed 412 chunks.
Q: How many leave days do new joiners get?
A: New joiners get 12 days in their first year.
Sources: handbook.pdf - page 7 | policy.pdf - page 2
```

## Submission checklist

- [ ] Screenshot of an answer with its sources underneath
- [ ] `rag_app.py` on GitHub, link shared in WhatsApp
- [ ] Screen-recorded video posted in the community
