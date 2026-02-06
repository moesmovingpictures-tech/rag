# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Project Is

A RAG (Retrieval-Augmented Generation) system - a searchable knowledge base that uses AI embeddings to find relevant information by meaning, not just keywords. Documents are ingested, chunked, embedded, and stored in a vector database for semantic search.

## Owner Context

- Solo developer, comfortable with CLI basics but not an expert coder
- First time using Claude Code
- **Wants explanations at each step** - don't rush ahead
- **Wants commented code** - learning as we build
- Do one step, confirm it worked, then move to the next

## Infrastructure & Constraints

| Resource | Specs | Notes |
|----------|-------|-------|
| Linode (this machine) | 2GB RAM Ubuntu | Memory constrained - keep everything lean |
| Nanode | 1GB | Runs n8n - don't touch |
| Mac M1 | 16GB + Docker + Ollama | For heavy batch work later, not always on |
| Supabase | Free tier | pgvector for embeddings storage |
| Tailscale | Mesh VPN | Connects all machines |
| Cloudflare | Domain + tunnels | Available for exposure |
| Budget | ~$40-50/month | No room for extra services |

## Tech Stack

- **Language**: Python 3
- **Embeddings**: OpenAI `text-embedding-3-small` (cheap, good quality)
- **Vector DB**: Supabase with pgvector extension
- **Chunking**: ~500 tokens with overlap, using tiktoken

## Development Roadmap

### Layer 1: Basic RAG (CURRENT)
- Ingest documents from `docs/` folder
- Query by semantic similarity
- CLI-based: `python scripts/ingest.py` and `python scripts/query.py "question"`

### Layer 2: n8n Integration (FUTURE)
- Webhook to receive documents
- Automated triggers

### Layer 3: GitHub Auto-Ingestion (FUTURE)
- Watch repos for changes
- Auto-ingest documentation

### Layer 4: Privacy Pipeline (FUTURE)
- Ollama on Mac for local embeddings
- Self-learning loop

## Project Structure

```
rag-system/
├── CLAUDE.md          # This file - project context for Claude
├── .env               # Secrets (SUPABASE_URL, SUPABASE_KEY, OPENAI_API_KEY)
├── .gitignore         # Keeps .env and Python artifacts out of git
├── requirements.txt   # Python dependencies (minimal for 2GB server)
├── db/
│   └── setup.sql      # Supabase schema: pgvector, documents table, search function
├── scripts/
│   ├── ingest.py      # Reads docs/, chunks, embeds, stores in Supabase
│   └── query.py       # CLI tool: embeds question, finds similar chunks
├── docs/              # Put markdown/text files here to be ingested
└── n8n/
    └── README.md      # Placeholder for Phase 2
```

## Commands

```bash
# Set up Python environment (run once)
cd ~/rag-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Ingest all documents in docs/
python scripts/ingest.py

# Query the knowledge base
python scripts/query.py "your question here"
```

## Important Notes

- All secrets in `.env`, never in code, never committed
- Keep dependencies minimal - this is a memory-constrained server
- Chunk size ~500 tokens with overlap to preserve context across boundaries
- Using cosine similarity for vector search (built into pgvector)
