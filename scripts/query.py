#!/usr/bin/env python3
"""
query.py - Query the RAG Knowledge Base

Takes a natural language question, embeds it, and finds the most
semantically similar chunks from your ingested documents.

Usage: python scripts/query.py "your question here"

Example: python scripts/query.py "what runs on the nanode?"
"""

import os
import sys

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# OpenAI for generating the query embedding
from openai import OpenAI

# Supabase for searching documents
from supabase import create_client

# =============================================================================
# CONFIGURATION
# =============================================================================

# Must match the model used in ingest.py!
# If you embed documents with one model and query with another, results will be garbage
EMBEDDING_MODEL = "text-embedding-3-small"

# How many results to return
TOP_K = 5

# Minimum similarity score (0-1)
# 0.0 = return anything, 0.5 = only reasonably similar, 0.8 = very similar
SIMILARITY_THRESHOLD = 0.0

# =============================================================================
# INITIALIZE CLIENTS
# =============================================================================

# Check environment variables
if not os.getenv('OPENAI_API_KEY'):
    print("ERROR: OPENAI_API_KEY not found in .env file")
    sys.exit(1)

if not os.getenv('SUPABASE_URL') or not os.getenv('SUPABASE_KEY'):
    print("ERROR: SUPABASE_URL or SUPABASE_KEY not found in .env file")
    sys.exit(1)

# Initialize clients
openai_client = OpenAI()
supabase = create_client(
    os.getenv('SUPABASE_URL'),
    os.getenv('SUPABASE_KEY')
)

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_embedding(text: str) -> list[float]:
    """
    Generate an embedding vector for the query text.

    This must use the SAME model as ingest.py, otherwise the vectors
    won't be comparable (like comparing apples to oranges).
    """
    response = openai_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return response.data[0].embedding


def search_documents(query_embedding: list[float], top_k: int = TOP_K) -> list[dict]:
    """
    Search for documents similar to the query embedding.

    Uses the match_documents function we created in Supabase.
    This function does a vector similarity search using cosine distance.

    Args:
        query_embedding: The embedded query (1536 floats)
        top_k: Number of results to return

    Returns:
        List of matching documents with similarity scores
    """
    # Call the PostgreSQL function we created in setup.sql
    # rpc() = "remote procedure call" - calls a database function
    response = supabase.rpc(
        'match_documents',
        {
            'query_embedding': query_embedding,
            'match_count': top_k,
            'match_threshold': SIMILARITY_THRESHOLD
        }
    ).execute()

    return response.data


def format_result(result: dict, rank: int) -> str:
    """
    Format a single search result for display.

    Args:
        result: A document match from Supabase
        rank: The result ranking (1, 2, 3, etc.)

    Returns:
        Formatted string for printing
    """
    # Extract metadata
    metadata = result.get('metadata', {})
    filename = metadata.get('filename', 'Unknown')
    chunk_index = metadata.get('chunk_index', '?')
    total_chunks = metadata.get('total_chunks', '?')

    # Similarity score as percentage (easier to read than 0.823)
    similarity = result.get('similarity', 0)
    similarity_pct = f"{similarity * 100:.1f}%"

    # Truncate content if too long (for readable output)
    content = result.get('content', '')
    max_preview = 300
    if len(content) > max_preview:
        content = content[:max_preview] + "..."

    # Build the output
    output = f"""
┌─ Result #{rank} ─────────────────────────────────────────────
│ 📄 Source: {filename} (chunk {chunk_index}/{total_chunks})
│ 📊 Similarity: {similarity_pct}
├───────────────────────────────────────────────────────────
│ {content.replace(chr(10), chr(10) + '│ ')}
└───────────────────────────────────────────────────────────"""

    return output


# =============================================================================
# MAIN QUERY LOGIC
# =============================================================================

def main():
    """Main entry point: parse args, embed query, search, display results."""

    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python scripts/query.py \"your question here\"")
        print("Example: python scripts/query.py \"what runs on the nanode?\"")
        sys.exit(1)

    # Get the query from command line
    # Join all arguments in case they forgot quotes
    query = ' '.join(sys.argv[1:])

    print("=" * 60)
    print("RAG System - Knowledge Base Query")
    print("=" * 60)
    print(f"🔍 Query: \"{query}\"")
    print("-" * 60)

    # Step 1: Embed the query
    print("🔢 Generating query embedding...", end=" ", flush=True)
    try:
        query_embedding = get_embedding(query)
        print("✅")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

    # Step 2: Search for similar documents
    print(f"🔎 Searching for top {TOP_K} matches...", end=" ", flush=True)
    try:
        results = search_documents(query_embedding, TOP_K)
        print(f"✅ Found {len(results)} results")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

    # Step 3: Display results
    if not results:
        print("\n⚠️  No matching documents found.")
        print("   Try ingesting some documents first: python scripts/ingest.py")
        sys.exit(0)

    print("\n" + "=" * 60)
    print("📚 SEARCH RESULTS")
    print("=" * 60)

    for i, result in enumerate(results, 1):
        print(format_result(result, i))

    print("\n" + "=" * 60)


# =============================================================================
# RUN THE SCRIPT
# =============================================================================

if __name__ == '__main__':
    main()
