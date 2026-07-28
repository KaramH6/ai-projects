# Multilingual RAG Pipeline for University Policies

An advanced Retrieval-Augmented Generation (RAG) system built to parse, embed, index, and query university policy documents in both English and Arabic. Designed for Hussein Technical University (HTU), this pipeline leverages cross-lingual semantic vector search and custom LLM synthesis to provide precise answers with automatic source citation.

---

## Technical Overview & Architecture

* **Text Ingestion & Parsing:** Utilizes PyMuPDF (`fitz`) and PyMuPDF4LLM to extract text from digital PDF documents.
* **Text Chunking:** Applies recursive text splitting with controlled size and overlap constraints to maintain semantic context.
* **Embeddings & Vector Database:** Powered by the `paraphrase-multilingual-MiniLM-L12-v2` transformer model, mapping both English and Arabic into a shared 384-dimensional mathematical vector space. Persistently stored and queried via **ChromaDB**.
* **Smart Keyword Booster:** Implements a fallback mechanism that cross-references query terms against filenames to prevent semantic drift on targeted domain queries.
* **Generation & Synthesis:** Connects to custom LLM deployments via the OpenAI Python client configured with an enterprise Azure Foundry / DeepSeek endpoint.
* **Terminal Display Utilities:** Integrates `arabic-reshaper` and `python-bidi` to correctly render Right-to-Left (RTL) Arabic text streams directly in command-line environments without mutating raw memory values.

---

## Known Limitations: Scanned vs. Digital PDFs

During the data ingestion phase across the 20 university policy documents:

* **Digital Text PDFs (4 files):** Successfully parsed and indexed. These files contain native character mapping layers that allow direct text extraction.
* **Scanned Image-Based PDFs (16 files):** Currently yield no text out-of-the-box. These documents are rasterized images rather than native digital text files. Without an external OCR engine (such as Tesseract-OCR) configured on the host machine, these 16 files are skipped during parsing.

---

## Project Structure

```text
phase 2 project (RAG)/
│
├── src/
│   └── htu_rag/
│       ├── __init__.py
│       ├── ingestion.py
│       ├── chunking.py
│       ├── database.py
│       ├── retrieval.py
│       └── generation.py
│
├── htu_pdfs/               # Source PDF policy documents
├── chroma_db/              # Persistent ChromaDB vector store
├── .env                    # Environment configuration
└── requirements.txt