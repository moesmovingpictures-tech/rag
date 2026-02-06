#!/usr/bin/env python3
"""
ingest.py - Document Ingestion Script for RAG System

Reads documents from the docs/ folder, splits them into chunks,
generates embeddings via OpenAI, and stores them in Supabase.

Usage: python scripts/ingest.py
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# Load environment variables from .env file
# This must happen before importing openai/supabase so they pick up the keys
from dotenv import load_dotenv
load_dotenv()

# OpenAI for generating embeddings
from openai import OpenAI

# Supabase for storing documents and embeddings
from supabase import create_client

# tiktoken: OpenAI's tokenizer - we use it to count tokens accurately
# This ensures our chunks are actually ~500 tokens, not just guessing by characters
import tiktoken

# =============================================================================
# CONFIGURATION
# =============================================================================

# Chunk size in tokens (not characters!)
# 500 tokens ≈ 375 words ≈ 1.5-2 paragraphs
# This size balances context (enough to be meaningful) vs precision (not too broad)
CHUNK_SIZE = 500

# Overlap between chunks in tokens
# This prevents losing context that spans chunk boundaries
# Example: if a sentence is split between chunks, both chunks have the full sentence
CHUNK_OVERLAP = 50

# OpenAI embedding model
# text-embedding-3-small: cheapest option, 1536 dimensions, good quality
# Cost: $0.02 per 1M tokens (very cheap)
EMBEDDING_MODEL = "text-embedding-3-small"

# File extensions we'll process
SUPPORTED_EXTENSIONS = {'.md', '.txt', '.markdown'}

# =============================================================================
# INITIALIZE CLIENTS
# =============================================================================

# Check that environment variables are set
if not os.getenv('OPENAI_API_KEY'):
    print("ERROR: OPENAI_API_KEY not found in .env file")
    sys.exit(1)

if not os.getenv('SUPABASE_URL') or not os.getenv('SUPABASE_KEY'):
    print("ERROR: SUPABASE_URL or SUPABASE_KEY not found in .env file")
    sys.exit(1)

# Initialize OpenAI client (reads OPENAI_API_KEY from environment automatically)
openai_client = OpenAI()

# Initialize Supabase client
supabase = create_client(
    os.getenv('SUPABASE_URL'),
    os.getenv('SUPABASE_KEY')
)

# Initialize the tokenizer for the embedding model
# This lets us count tokens exactly as OpenAI does
tokenizer = tiktoken.encoding_for_model("gpt-3.5-turbo")  # Same tokenizer for embeddings

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def count_tokens(text: str) -> int:
    """Count the number of tokens in a text string."""
    return len(tokenizer.encode(text))


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Split text into overlapping chunks of approximately chunk_size tokens.

    Why overlap? If an important concept spans two chunks, both chunks
    will contain it, so searches can find it regardless of which chunk matches.

    Args:
        text: The full document text
        chunk_size: Target size of each chunk in tokens
        overlap: Number of tokens to overlap between chunks

    Returns:
        List of text chunks
    """
    # Encode the entire text into tokens
    tokens = tokenizer.encode(text)

    # If the text is smaller than one chunk, return it as-is
    if len(tokens) <= chunk_size:
        return [text]

    chunks = []
    start = 0

    while start < len(tokens):
        # Get a chunk of tokens
        end = start + chunk_size
        chunk_tokens = tokens[start:end]

        # Decode tokens back to text
        chunk_text = tokenizer.decode(chunk_tokens)
        chunks.append(chunk_text)

        # Move start position forward, accounting for overlap
        start = end - overlap

        # Safety check: if we're not making progress, break
        if start >= len(tokens):
            break

    return chunks


def get_embedding(text: str) -> list[float]:
    """
    Generate an embedding vector for the given text using OpenAI's API.

    An embedding is a list of 1536 numbers that represent the "meaning" of the text.
    Similar texts will have similar embeddings (close in vector space).

    Args:
        text: The text to embed

    Returns:
        List of 1536 floats representing the embedding
    """
    response = openai_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    # The API returns a list of embeddings (one per input), we sent one input
    return response.data[0].embedding


def store_chunk(content: str, embedding: list[float], metadata: dict) -> None:
    """
    Store a document chunk and its embedding in Supabase.

    Args:
        content: The text content of the chunk
        embedding: The 1536-dimensional embedding vector
        metadata: Additional info (filename, chunk number, etc.)
    """
    supabase.table('documents').insert({
        'content': content,
        'embedding': embedding,
        'metadata': metadata
    }).execute()


# =============================================================================
# MAIN INGESTION LOGIC
# =============================================================================

def ingest_file(filepath: Path) -> int:
    """
    Process a single file: read, chunk, embed, and store.

    Args:
        filepath: Path to the file to ingest

    Returns:
        Number of chunks created from this file
    """
    print(f"\n📄 Processing: {filepath.name}")

    # Read the file content
    try:
        content = filepath.read_text(encoding='utf-8')
    except Exception as e:
        print(f"   ❌ Error reading file: {e}")
        return 0

    # Skip empty files
    if not content.strip():
        print(f"   ⚠️  Skipping empty file")
        return 0

    # Split into chunks
    chunks = chunk_text(content)
    print(f"   📦 Split into {len(chunks)} chunks")

    # Process each chunk
    for i, chunk in enumerate(chunks, 1):
        try:
            # Generate embedding
            print(f"   🔢 Embedding chunk {i}/{len(chunks)}...", end=" ", flush=True)
            embedding = get_embedding(chunk)

            # Prepare metadata
            metadata = {
                'filename': filepath.name,
                'filepath': str(filepath),
                'chunk_index': i,
                'total_chunks': len(chunks),
                'token_count': count_tokens(chunk),
                'ingested_at': datetime.now().isoformat()
            }

            # Store in Supabase
            store_chunk(chunk, embedding, metadata)
            print("✅")

        except Exception as e:
            print(f"❌ Error: {e}")
            # Continue with next chunk instead of crashing
            continue

    return len(chunks)


def main():
    """Main entry point: find all documents and ingest them."""

    # Find the docs folder (relative to project root)
    # This script is in scripts/, so docs/ is at ../docs/
    script_dir = Path(__file__).parent
    docs_dir = script_dir.parent / 'docs'

    if not docs_dir.exists():
        print(f"ERROR: docs folder not found at {docs_dir}")
        sys.exit(1)

    # Find all supported files
    files = [
        f for f in docs_dir.iterdir()
        if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS
    ]

    if not files:
        print(f"No documents found in {docs_dir}")
        print(f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}")
        sys.exit(0)

    print("=" * 60)
    print("RAG System - Document Ingestion")
    print("=" * 60)
    print(f"Found {len(files)} document(s) to process")

    # Process each file
    total_chunks = 0
    for filepath in sorted(files):
        chunks = ingest_file(filepath)
        total_chunks += chunks

    # Summary
    print("\n" + "=" * 60)
    print(f"✅ Ingestion complete!")
    print(f"   Documents processed: {len(files)}")
    print(f"   Total chunks stored: {total_chunks}")
    print("=" * 60)


# =============================================================================
# RUN THE SCRIPT
# =============================================================================

if __name__ == '__main__':
    main()
