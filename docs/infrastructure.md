# My Infrastructure Overview

## Linode 2GB (Ubuntu)
This is my main development server where Claude Code runs. It's memory constrained at 2GB RAM, so everything needs to stay lean. This machine hosts the RAG system and handles document ingestion and queries.

## Nanode 1GB
The Nanode runs n8n, my workflow automation tool. It handles webhooks and automated tasks. This is a separate machine so n8n can run independently without affecting other services.

## Mac M1 16GB
My local laptop with Docker and Ollama installed. Used for heavy batch processing work since it has more resources. Not always on - I turn it on when needed for intensive tasks. In the future, this will handle local embeddings for privacy-sensitive documents.

## Supabase (Free Tier)
PostgreSQL database with pgvector extension for storing document embeddings. Handles vector similarity search for the RAG system. Free tier works well for my scale.

## Networking
- Tailscale mesh VPN connects all machines securely
- Cloudflare provides domain management and tunnels for external access

## Budget
Monthly budget is around $40-50 total. No room for additional paid services, so everything needs to work within free tiers or existing infrastructure.

# RAG System Architecture

The RAG (Retrieval-Augmented Generation) system works in two phases:

## Ingestion Phase
1. Documents are placed in the docs/ folder
2. ingest.py reads each file and splits it into ~500 token chunks
3. Each chunk is sent to OpenAI's text-embedding-3-small API
4. The embedding (1536 numbers representing meaning) is stored in Supabase alongside the text

## Query Phase
1. User asks a question via query.py
2. The question is embedded using the same OpenAI model
3. Supabase performs vector similarity search (cosine distance)
4. Top 5 most similar chunks are returned with similarity scores

## Future Plans (Not Yet Implemented)
- Layer 2: n8n webhook integration for automated ingestion
- Layer 3: GitHub auto-ingestion for documentation
- Layer 4: Ollama on Mac for private/local embeddings
