# src/core/embedder.py
"""Process-wide shared SentenceTransformer.

`retrieval.init_retrieval()` and `ingest.orchestrator` each used to construct
their own SentenceTransformer. During an ingestion run that meant two copies of
the same ~90 MB model resident at once, which is what pushed peak RSS to ~846 MB
against a 1 GB container limit.

Loading once and sharing the instance keeps the model warm across ingestion
cycles and removes that duplication.
"""
import logging
import threading

from sentence_transformers import SentenceTransformer

from src.config import EMBED_MODEL

log = logging.getLogger("core.embedder")

_model: SentenceTransformer | None = None
_lock = threading.Lock()


def get_model() -> SentenceTransformer:
    """Return the shared embedding model, loading it on first use."""
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                log.info("Loading embedding model: %s", EMBED_MODEL)
                _model = SentenceTransformer(EMBED_MODEL)
    return _model
