# Decision Log — Why We Chose What We Chose

## D1: n8n as orchestrator (not LangChain, not custom code)
- **Decision**: Use n8n workflows for all AI routing and orchestration
- **Why**: Visual workflow editor, webhook support, easy to modify without coding, already deployed on both servers
- **Alternative rejected**: LangChain (too complex, Python dependency hell on constrained servers), custom Node.js (harder to maintain for solo dev)
- **Trade-off**: n8n has memory overhead (~750MB), but the flexibility is worth it

## D2: Supabase for RAG (not Chroma, not Pinecone)
- **Decision**: Use Supabase with pgvector extension for vector storage
- **Why**: Already using Supabase (free tier), PostgreSQL is battle-tested, pgvector handles similarity search, no extra service to run
- **Alternative rejected**: Chroma (would need to run locally, eats RAM), Pinecone (another cloud vendor, costs money)
- **Trade-off**: Supabase free tier has limits, but sufficient for personal use

## D3: OpenAI text-embedding-3-small for embeddings
- **Decision**: Use OpenAI's cheapest embedding model
- **Why**: $0.02 per 1M tokens, 1536 dimensions, good quality, simple API
- **Alternative considered**: Local embeddings via Ollama (nomic-embed-text), but RAM too tight right now
- **Future**: May switch to local embeddings when Mac M1 is online

## D4: Tailscale for networking (not WireGuard manual, not public IPs)
- **Decision**: Use Tailscale mesh VPN to connect all nodes
- **Why**: Zero-config, encrypted, works through NAT, free for personal use, MagicDNS
- **Alternative rejected**: Manual WireGuard (complex config), public IP exposure (security risk)
- **Trade-off**: Dependency on Tailscale service, but the simplicity is worth it

## D5: Gemini CLI for token conservation
- **Decision**: Use Google's Gemini CLI (free tier) to offload simple tasks from Claude Code
- **Why**: Claude tokens/requests are the bottleneck, Gemini is free, headless mode works for scripting
- **Implementation**: Created `gq` command (~/bin/gq), Claude auto-delegates via Bash
- **What gets delegated**: Research, summarization, boilerplate generation, file parsing
- **What stays with Claude**: Architecture decisions, complex debugging, multi-system coordination

## D6: Linode as headless orchestrator (not desktop)
- **Decision**: Plan to remove VNC + MATE desktop from Linode
- **Why**: VNC + MATE use ~550MB RAM on a 3.8GB server — that's RAM needed for Ollama models and n8n
- **Access alternative**: SSH + Claude Code + Gemini CLI for all management
- **Status**: Planned but not yet executed (VNC still running)

## D7: Two n8n instances (Linode + Nanode)
- **Decision**: Run n8n on both servers with different roles
- **Linode n8n**: Internal orchestrator, AI pipeline, localhost only
- **Nanode n8n**: External-facing webhooks, automations, Cloudron-managed with HTTPS
- **Why**: Separation of concerns — internal AI routing vs external automations
- **Connection**: Both on Tailscale, can call each other's webhooks

## D8: Privacy-first data routing
- **Decision**: All data classified before routing — sensitive stays local
- **Why**: User wants personal AI that doesn't leak private data to cloud providers
- **Implementation plan**: n8n classifies queries, routes sensitive to Ollama, general to cloud
- **PII redaction**: Local Ollama strips PII before any cloud call (when available)
- **Status**: Architecture designed, not yet implemented
