-- ============================================================================
-- RAG System Database Schema
-- Run this in Supabase SQL Editor to set up your knowledge base
-- ============================================================================

-- Enable pgvector extension (safe to run even if already enabled)
-- This adds the "vector" data type for storing embeddings
create extension if not exists vector;

-- ============================================================================
-- DOCUMENTS TABLE
-- Stores your chunked documents with their embeddings
-- ============================================================================
create table if not exists documents (
    -- Unique identifier for each chunk (auto-generated)
    id bigserial primary key,

    -- The actual text content of this chunk
    content text not null,

    -- Flexible metadata storage (filename, chunk number, etc.)
    -- JSONB lets us store structured data without defining columns upfront
    metadata jsonb default '{}'::jsonb,

    -- The embedding vector from OpenAI
    -- 1536 dimensions = size of text-embedding-3-small output
    embedding vector(1536),

    -- When this chunk was added (auto-set on insert)
    created_at timestamptz default now()
);

-- ============================================================================
-- INDEX FOR FAST SIMILARITY SEARCH (OPTIONAL)
-- ============================================================================
-- For small datasets (<1000 docs): No index needed, sequential scan is fast enough
-- For larger datasets: Uncomment the HNSW index below (better than IVFFlat for most cases)
--
-- create index if not exists documents_embedding_idx
--     on documents
--     using hnsw (embedding vector_cosine_ops)
--     with (m = 16, ef_construction = 64);

-- ============================================================================
-- SIMILARITY SEARCH FUNCTION
-- Call this from Python to find chunks similar to a query
-- ============================================================================
create or replace function match_documents(
    query_embedding vector(1536),  -- The embedded question
    match_count int default 5,      -- How many results to return
    match_threshold float default 0.0  -- Minimum similarity (0-1, 0 = return all)
)
returns table (
    id bigint,
    content text,
    metadata jsonb,
    similarity float
)
language plpgsql
as $$
begin
    return query
    select
        documents.id,
        documents.content,
        documents.metadata,
        -- Cosine similarity: 1 = identical, 0 = unrelated, -1 = opposite
        -- We use 1 - distance because pgvector returns distance, not similarity
        1 - (documents.embedding <=> query_embedding) as similarity
    from documents
    where 1 - (documents.embedding <=> query_embedding) > match_threshold
    order by documents.embedding <=> query_embedding
    limit match_count;
end;
$$;

-- ============================================================================
-- QUICK VERIFICATION
-- After running, you should see "documents" in your tables list
-- ============================================================================
