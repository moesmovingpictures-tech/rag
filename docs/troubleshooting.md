# Troubleshooting Playbook

## Problem: n8n workflow webhook returns error or timeout
- Check if the workflow is active: n8n REST API GET /workflows/{id}
- Check n8n service status: systemctl status n8n (Linode) or check Cloudron dashboard (Nanode)
- Check memory: free -h — n8n may have been OOM-killed
- Linode n8n is localhost only — cannot be reached from outside without Tailscale
- Nanode n8n is behind Cloudron reverse proxy — check Cloudron logs

## Problem: RAG query returns no results
- Check if documents are ingested: run query.py with a known term
- Verify Supabase connection: check ~/rag-system/.env has correct URL and key
- The match_documents() function in Supabase must exist (created in db/setup.sql)
- Embedding model must match between ingest.py and query.py (both use text-embedding-3-small)
- Check if OPENAI_API_KEY is valid — embeddings require an API call

## Problem: Gemini CLI (gq) not working
- Check GEMINI_API_KEY: should be in ~/.gemini/.env and exported in ~/.bashrc
- Run: source ~/.bashrc, then try gq "test"
- If "Hook registry" noise appears, stderr redirect may be missing (gq already handles this)
- If exit code 41: API key not set or invalid

## Problem: SSH to Nanode fails
- Key: ~/.ssh/id_ed25519 (must be present on Linode)
- User: root (only user on Cloudron)
- IP: 100.72.44.40 (Tailscale, not public IP)
- Check Tailscale status: tailscale status — Nanode should show as online
- If "Connection refused": Cloudron may have restarted, wait a moment

## Problem: Tailscale node shows offline
- Mac M1 has been offline since ~Dec 2025 — user needs to physically bring it online
- For Linode/Nanode: check tailscaled service: systemctl status tailscaled
- Re-authenticate if needed: tailscale up --authkey=...

## Problem: Linode running out of memory
- VNC + MATE desktop use ~550MB — candidate for removal
- n8n is capped at 750MB (900MB max) via systemd MemoryHigh/MemoryMax
- Ollama service runs but has no models — minimal memory when idle
- Docker may have orphaned containers: docker ps -a, docker system prune
- Check top consumers: ps aux --sort=-%mem | head -20

## Problem: Nanode disk 93% full
- Cloudron stores app data in /home/yellowtent/
- Docker images and layers take significant space
- Check: df -h and du -sh /home/yellowtent/*
- Safe cleanup: docker system prune (removes unused images/containers)
- Do NOT remove Cloudron system files — it manages its own lifecycle

## Problem: VNC/Guacamole connection refused
- TigerVNC defaults to -localhost=1 on Ubuntu 24.04
- Fix: create ~/.vnc/config with content: localhost=no
- Restart VNC: vncserver -kill :1 && vncserver :1
- Guacamole connects to PUBLIC IP 172.233.110.10:5901 (not Tailscale)
- VNC password file: ~/.vnc/passwd

## Problem: n8n API returns 401 Unauthorized
- Nanode n8n API key: stored in infrastructure.md (JWT token)
- Linode n8n API key: NOT YET CREATED — user needs to create from UI (localhost:5678 → Settings → API)
- API header: X-N8N-API-KEY: <key>
- Cloudron n8n API: REST only, no CLI access

## General debugging approach
1. Check the service status first (systemctl status <service>)
2. Check memory (free -h) — OOM kills are common on constrained servers
3. Check logs (journalctl -u <service> --since "10 min ago")
4. Check Tailscale connectivity (tailscale ping <ip>)
5. Don't hack around the problem — if it's a UI task, use the UI
