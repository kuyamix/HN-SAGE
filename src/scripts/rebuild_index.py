# src/scripts/rebuild_index.py
"""Rebuild FAISS and chunk_vectors from the chunks table.

Removes orphaned vectors left by incremental re-ingestion, so the index and the
mapping table agree one-to-one.

Usage:
    python -m src.scripts.rebuild_index
"""
from src.ingest.orchestrator import force_build_index

if __name__ == "__main__":
    force_build_index()
