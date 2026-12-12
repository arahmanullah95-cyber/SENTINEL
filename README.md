# SENTINEL

**Security Intelligence and Investigation Assistant**

SENTINEL is a local, evidence-oriented cybersecurity document investigation application. It combines document ingestion, semantic retrieval and local large-language-model inference to help users investigate information contained in an indexed document collection.

> **Project status:** Working local portfolio prototype. The repository includes the Streamlit application, PDF/TXT ingestion pipeline, persistent ChromaDB retrieval, Ollama-based Qwen 2.5 inference, evidence inspection, evaluation utilities and automated tests.
>
> SENTINEL is an educational defensive-cybersecurity project, not a production security product. It has not been presented as a commercially deployed service.

## Features implemented

- Upload and index PDF and TXT documents.
- Extract document text and retain PDF page references.
- Split text into sentence-aware, overlapping chunks.
- Generate semantic embeddings with Sentence Transformers using `all-MiniLM-L6-v2`.
- Store embeddings, passages and source metadata in a persistent ChromaDB collection using cosine distance.
- Retrieve relevant passages for a user question.
- Generate answers locally through Ollama using `qwen2.5:3b`.
- Run an evidence-completeness verification pass against the retrieved context.
- Abstain when relevant supporting evidence is insufficient.
- Inspect retrieved passages, source references and distance values in the Streamlit interface.
- Run retrieval and RAG evaluation utilities.
- Run the automated test suite.

## Architecture

```text
PDF / TXT documents
        |
        v
Document loader (pypdf / text)
        |
        v
Sentence-aware chunking
        |
        v
Sentence Transformers
all-MiniLM-L6-v2
        |
        v
Persistent ChromaDB collection
        |
User question
        |
        v
Query embedding and cosine retrieval
        |
        v
Retrieved passages and source metadata
        |
        v
Ollama — Qwen 2.5 (3B)
        |
        v
Evidence-based draft answer
        |
        v
Evidence-completeness verification pass
        |
        v
Answer / evidence-based abstention
        |
        v
Streamlit investigation interface
```

### Main modules

| Module | Responsibility |
|---|---|
| `app.py` | Streamlit user interface, upload, indexing and investigation flow |
| `src/ingestion/` | PDF/TXT loading and sentence-aware chunking |
| `src/retrieval/embeddings.py` | Sentence Transformer embedding model |
| `src/retrieval/vector_store.py` | Persistent ChromaDB collection and document storage |
| `src/retrieval/search.py` | Semantic retrieval and distance filtering |
| `src/retrieval/indexer.py` | Ingestion, embedding and indexing orchestration |
| `src/retrieval/rag_engine.py` | Evidence preparation, answer generation, verification and abstention |
| `src/llm/ollama_client.py` | Local Ollama generation client |
| `src/retrieval/evaluation/` | Retrieval and RAG evaluation utilities |
| `tests/` | Automated tests |

## Technology stack

- **Language:** Python
- **Interface:** Streamlit
- **Local language model runtime:** Ollama
- **Generation model:** Qwen 2.5 (3B), model tag `qwen2.5:3b`
- **Embedding model:** Sentence Transformers, `all-MiniLM-L6-v2`
- **Vector database:** ChromaDB (persistent client; cosine distance)
- **PDF extraction:** pypdf
- **HTTP client:** Requests
- **Testing:** pytest
- **Version control:** Git and GitHub

## Requirements

- Python 3.10 or later (the project was developed with Python 3.10.11).
- Git.
- Ollama installed and running locally.
- Sufficient local memory and disk space for the Python dependencies, embedding model and selected Ollama model.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/arahmanullah95-cyber/SENTINEL.git
cd SENTINEL
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Install and start the local language model

Install Ollama using its official instructions: https://ollama.com/

Pull the model used by the application:

```bash
ollama pull qwen2.5:3b
```

Make sure the Ollama service is running locally before starting an investigation. SENTINEL sends generation requests to the local Ollama endpoint at `http://localhost:11434/api/generate`.

### 5. Run SENTINEL

Run the following command from the repository root:

```bash
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Using the application

1. Start Ollama and ensure the `qwen2.5:3b` model is available.
2. Launch SENTINEL with Streamlit.
3. Upload a PDF or TXT cybersecurity document in the Knowledge Base sidebar.
4. Select **Index document** and wait for ingestion and embedding to complete.
5. Enter an investigation question in the workspace.
6. Run the investigation.
7. Review the generated findings, source references and retrieved evidence passages.

Answers are based on the retrieved document context. Users should inspect the cited source passages and original documents before relying on findings.

## Data storage and privacy

- Uploaded source documents are stored locally under `data/raw/`.
- ChromaDB uses a persistent collection named `sentinel_documents` under `data/processed/chroma_db/`.
- Generated evaluation output is written under `data/processed/`.
- The local inference client communicates with the Ollama service on the same machine by default.
- The repository's ignore rules exclude local document data, processed database/output data, virtual environments and common local configuration files.
- ChromaDB and retrieval-evaluation output paths are resolved relative to the repository, so launching from another working directory does not create a second project database.
- Existing databases created outside the repository's data/processed/chroma_db directory are not migrated automatically; move the database files into that location before using this version if necessary.

Do not commit confidential reports, personal data, API keys, credentials, local vector database files or other sensitive material.

## Evaluation and tests

The repository includes:

- Retrieval evaluation utilities with expected-page checks and Hit@k reporting.
- RAG evaluation utilities for retrieval relevance, source validity, answer completeness and abstention behaviour.
- Automated tests for the sentence-aware chunker and repository-relative ChromaDB path.

Run automated tests from the project root:

```bash
python -m pytest -q
```

The previous local baseline reported **7 passing tests**. This branch adds a focused ChromaDB path test; rerun the full suite locally after pulling the branch to confirm the updated test count. These tests do not cover every ingestion, retrieval or generation scenario.

`rag_eval.py` runs answer-generation checks against the indexed evaluation corpus and requires the local Ollama service. `retrieval_eval.py` evaluates retrieval and writes a CSV report. Both are separate from the fast automated unit-test suite.

## Current limitations

- Local prototype; no commercial production deployment is claimed.
- Local Ollama inference requires the model and service to be installed and running.
- The current implementation is a document-grounded RAG workflow, not an autonomous multi-agent system or general-purpose tool-routing framework.
- No Docker or Kubernetes deployment configuration is included.
- No cloud-hosted API or production model-serving endpoint is claimed.
- Evaluation cases are a small project-specific test set and should not be interpreted as a broad benchmark.
- Answer quality depends on source-document quality, retrieval relevance and local model behaviour.

## Screenshots

Add current screenshots of the Streamlit interface here. Do not include screenshots containing private source documents or sensitive information.

## Future work

Potential future improvements, not currently claimed as implemented:

- Expand automated tests for ingestion, retrieval and end-to-end RAG behaviour.
- Improve repeat-indexing and document lifecycle management.
- Add structured evaluation datasets and broader retrieval/answer-quality metrics.
- Add optional API and containerised deployment.
- Explore controlled investigation tools and agent/tool-routing workflows.
- Improve monitoring, error handling and configuration management.

## Disclaimer

SENTINEL is an educational portfolio project for defensive cybersecurity document analysis. It is not a substitute for professional security operations, incident response procedures or independent verification of source evidence.
