# Infrastructure Overview (Updated 2026-02-15)

## Linode 4GB — Main Orchestrator
- Tailscale IP: 100.93.102.26
- Ubuntu 24.04, 2 vCPU (AMD EPYC 7713), 3.8GB RAM, 79GB disk
- Services: Claude Code, n8n (localhost:5678), Ollama (no models), Gemini CLI, Docker, VNC+MATE
- n8n runs as systemd service, memory capped 750M/900M, public API enabled
- n8n user: admin@smartrouter.local (API key not yet created)
- Gemini CLI available via `gq` command (~/bin/gq)
- VNC + MATE desktop use ~550MB RAM — planned for removal to free resources

## Nanode 1GB — External Services (Cloudron)
- Tailscale IP: 100.72.44.40
- Cloudron-managed, domain: connectionlynx.info (Cloudflare)
- Apps: n8n (https://n8n.connectionlynx.info), Guacamole (https://guac.connectionlynx.info)
- SSH: root only, key-based auth from Linode
- Disk 93% full — needs cleanup
- n8n handles external webhooks and automations

## Mac M1 — Local Heavy LLM (OFFLINE)
- Tailscale IP: 100.69.248.44
- Offline since ~December 2025
- Intended role: Ollama with large models, PII redaction gateway
- Will handle privacy-sensitive processing when back online

## Supabase — RAG Vector Database
- PostgreSQL with pgvector extension
- Project: aisjroscdioaqceyvcyn
- Tables: documents (content, embedding, metadata)
- Function: match_documents() for cosine similarity search
- Accessed via HTTPS API from Linode

## Networking
- All nodes connected via Tailscale mesh VPN (encrypted, zero-trust)
- Tailscale version: 1.94.1
- Nanode exposed to internet via Cloudflare/Cloudron
- Linode n8n is localhost-only (not externally accessible)

## RAG System (~/rag-system)
- Python 3 + OpenAI text-embedding-3-small + Supabase pgvector
- Ingest: place .md/.txt files in docs/, run `python scripts/ingest.py`
- Query: `python scripts/query.py "your question"`
- Chunks: ~500 tokens with 50-token overlap
- Status: Working, connected to Supabase

## Budget
Monthly ~$40-50 total for all infrastructure. Free tiers used where possible (Supabase, Gemini CLI, Tailscale).
