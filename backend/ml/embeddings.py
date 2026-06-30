"""
Lazy-loaded sentence-transformer model singleton.

The model (all-MiniLM-L6-v2, ~90MB) is downloaded once and cached by
sentence-transformers. Loading is deferred until first use so the Flask
app boots fast. Thread-safe via a double-checked lock.
"""
import threading
import logging

logger = logging.getLogger(__name__)

MODEL_NAME = "all-MiniLM-L6-v2"

_model = None
_lock = threading.Lock()
_load_failed = False


def is_available() -> bool:
    """True if sentence-transformers is importable and the model can load."""
    if _load_failed:
        return False
    try:
        import sentence_transformers  # noqa: F401
        return True
    except ImportError:
        return False


def get_model():
    """Return the cached SentenceTransformer model, loading it on first call.

    Returns None if the library/model is unavailable — callers should
    fall back to the TF-IDF scorer in that case.
    """
    global _model, _load_failed

    if _model is not None:
        return _model
    if _load_failed:
        return None

    with _lock:
        if _model is not None:
            return _model
        if _load_failed:
            return None
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("Loading sentence-transformer model: %s", MODEL_NAME)
            _model = SentenceTransformer(MODEL_NAME)
            logger.info("Model loaded successfully")
        except Exception as e:  # noqa: BLE001
            logger.warning("Failed to load embedding model (%s) — "
                           "falling back to TF-IDF scoring", e)
            _load_failed = True
            return None
    return _model


def warmup() -> bool:
    """Eagerly load the model. Returns True on success."""
    return get_model() is not None
