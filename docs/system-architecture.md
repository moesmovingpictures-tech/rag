# System Architecture — izi's AI Pipeline

## Overview
A privacy-focused personal AI system that routes queries intelligently between local and cloud processing.

## End-to-End Flow
User types a question in OpenWebUI. OpenWebUI sends it as a webhook to n8n on the Linode server. n8n is the central orchestrator — it decides everything. n8n queries the Supabase RAG database for relevant context. Based on the query content, n8n classifies whether the data is sensitive (routes to local Ollama) or general (routes to a cloud API like Claude or OpenAI). n8n builds the final prompt by combining the user's question with RAG context, sends it to the chosen LLM, and returns the response to OpenWebUI.

## Component Roles

### OpenWebUI (Frontend)
- Chat interface for the user
- Connects to n8n as if it were an OpenAI-compatible API
- No intelligence here — just display and input
- Will be deployed on the Linode

### n8n (Orchestrator)
- Runs on Linode (localhost:5678) and Nanode (n8n.connectionlynx.info)
- Linode n8n is the primary orchestrator for the AI pipeline
- Nanode n8n handles external webhooks and automations
- Receives requests via webhook
- Queries RAG for context before every LLM call
- Classifies intent: sensitive vs general, simple vs complex
- Routes to appropriate LLM based on classification
- Handles error fallbacks (if Ollama is down, fall back to cloud with redaction)

### Supabase RAG (System Memory)
- PostgreSQL with pgvector extension
- Stores embedded document chunks for semantic search
- Contains: infrastructure docs, decision logs, troubleshooting playbooks, user preferences
- Will eventually contain: ChatGPT conversation history (parsed and chunked)
- Queried by n8n before every LLM call to provide relevant context
- Uses OpenAI text-embedding-3-small for embeddings (cheap, good quality)

### Ollama (Local LLM)
- Installed on Linode but no models loaded yet (RAM constrained at 3.8GB)
- Candidate model: qwen2.5:1.5b (~1GB)
- When Mac M1 comes online: heavier models for PII redaction and private processing
- Used for: sensitive data, PII-containing queries, private document processing

### Cloud APIs (External LLMs)
- Claude, OpenAI, or other APIs for general queries
- Only receives data that has been classified as non-sensitive
- Or data that has been redacted by Ollama first

## Network Topology
All servers connected via Tailscale mesh VPN (zero-trust, encrypted).
- Linode 4GB (100.93.102.26): Main orchestrator
- Nanode 1GB (100.72.44.40): Cloudron with n8n + Guacamole
- Mac M1 (100.69.248.44): Offline, will handle heavy local LLM
- Supabase: Cloud-hosted, accessed via HTTPS API

## Privacy Model
- Sensitive data never leaves the local network (Ollama only)
- RAG queries go to Supabase (cloud) but only contain the question embedding, not raw text
- PII redaction happens locally before any cloud API call
- n8n classification determines the routing — user doesn't have to think about it

## Build Order
1. Lean out Linode (remove VNC/MATE, free RAM)
2. Token conservation tools (gq command — DONE)
3. ChatGPT history import (parse → chunk → redact → embed → Supabase)
4. n8n Smart Router workflow (intake → classify → RAG → route → respond)
5. Deploy OpenWebUI frontend
6. Mac M1 reconnection (heavy local LLM)
