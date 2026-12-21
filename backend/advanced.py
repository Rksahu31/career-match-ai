"""Optional model-backed components; install the ml extra to enable them."""
from functools import lru_cache
from pathlib import Path
import os
import json
import math
import urllib.request


DEFAULT_MODEL_DIR = Path(__file__).resolve().parent.parent / ".models" / "all-MiniLM-L6-v2"


def model_path():
    configured = os.getenv("CAREER_MATCH_EMBEDDING_MODEL")
    if configured:
        return configured
    return str(DEFAULT_MODEL_DIR) if (DEFAULT_MODEL_DIR / "modules.json").exists() else None


@lru_cache(maxsize=1)
def semantic_runtime_available():
    """Avoid repeated failed PyTorch loads when Windows blocks a native module."""
    if os.getenv("GEMINI_API_KEY"):
        return True
    if model_path() is None:
        return False
    try:
        import faiss  # noqa: F401
        import sentence_transformers  # noqa: F401
    except (ImportError, OSError):
        return False
    return True


@lru_cache(maxsize=16)
def _gemini_document_embeddings(documents):
    model = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:batchEmbedContents"
    payload = {"requests": [{"model": f"models/{model}", "content": {"parts": [{"text": text}]}}
                            for text in documents]}
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={
        "Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(request, timeout=40) as response:
        result = json.load(response)
    return [item["values"] for item in result["embeddings"]]


@lru_cache(maxsize=2)
def _encoder(model_name):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(model_name)


def train_job_classifier(texts, labels):
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    if len(texts) != len(labels) or len(set(labels)) < 2:
        raise ValueError("Need aligned examples from at least two categories")
    model = make_pipeline(TfidfVectorizer(ngram_range=(1,2),stop_words="english"),
                          LogisticRegression(max_iter=1000,class_weight="balanced"))
    return model.fit(texts,labels)


@lru_cache(maxsize=2)
def load_classifier(path):
    from joblib import load
    return load(path)


def tfidf_similarities(query, documents):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if not documents:
        return []
    vectors = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([query] + documents)
    return [float(value) for value in cosine_similarity(vectors[0:1], vectors[1:]).ravel()]


def semantic_search(query, documents, model_name=None, k=10):
    if not documents: return []
    if os.getenv("GEMINI_API_KEY"):
        matrix = _gemini_document_embeddings(tuple(documents))
        vector = _gemini_document_embeddings((query,))[0]
        def cosine(values):
            denominator = math.sqrt(sum(v*v for v in values) * sum(v*v for v in vector))
            return sum(a*b for a, b in zip(values, vector)) / denominator if denominator else 0.0
        best = sorted(enumerate(matrix), key=lambda item: -cosine(item[1]))[:k]
        return [{"index": i, "score": cosine(values), "text": documents[i]} for i, values in best]
    import faiss
    import numpy as np
    model=_encoder(model_name or model_path() or "sentence-transformers/all-MiniLM-L6-v2")
    matrix=np.asarray(model.encode(documents,normalize_embeddings=True),dtype="float32")
    vector=np.asarray(model.encode([query],normalize_embeddings=True),dtype="float32")
    index=faiss.IndexFlatIP(matrix.shape[1]);index.add(matrix)
    scores,ids=index.search(vector,min(k,len(documents)))
    return [{"index":int(i),"score":float(s),"text":documents[int(i)]} for i,s in zip(ids[0],scores[0])]


def resource_retrieval(question, resources, k=5):
    docs=[item["skill"]+" "+item["title"]+" "+item["task"] for item in resources]
    return [{**resources[item["index"]],"retrieval_score":item["score"]}
            for item in semantic_search(question,docs,k=k)]
