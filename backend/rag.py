"""Grounded retrieval across job descriptions and learning resources."""
import os
from .core import data, similarity


def documents(jobs=None):
    try:
        from langchain_core.documents import Document
    except ImportError:
        Document = None
    records = []
    for job in jobs if jobs is not None else data("jobs"):
        content = f"{job['title']}. Required: {', '.join(job['required_skills'])}. Preferred: {', '.join(job['preferred_skills'])}. {job['description']}"
        metadata = {"type": "job", "title": job["title"], "id": job["id"], "url": job.get("apply_url")}
        records.append(Document(page_content=content, metadata=metadata) if Document else {"page_content": content, "metadata": metadata})
    for resource in data("resources"):
        content = f"{resource['skill']}: {resource['title']}. Level: {resource['level']}. Task: {resource['task']}"
        metadata = {"type": "resource", "title": resource["title"], "skill": resource["skill"], "url": resource["url"]}
        records.append(Document(page_content=content, metadata=metadata) if Document else {"page_content": content, "metadata": metadata})
    return records


def _content(record):
    return record.page_content if hasattr(record, "page_content") else record["page_content"]


def _metadata(record):
    return record.metadata if hasattr(record, "metadata") else record["metadata"]


def retrieve(question, skills=(), k=5, jobs=None):
    corpus = documents(jobs)
    query = question + " " + " ".join(skills)
    try:
        from .advanced import semantic_search
        hits = semantic_search(query, [_content(record) for record in corpus], k=k)
        mode = "gemini" if os.getenv("GEMINI_API_KEY") else "faiss"
    except Exception:
        scores = sorted(enumerate(corpus), key=lambda pair: -similarity(query, _content(pair[1])))[:k]
        hits = [{"index": index, "score": similarity(query, _content(record))} for index, record in scores]
        mode = "lexical"
    return {"mode": mode, "hits": [{"text": _content(corpus[hit["index"]]),
                                    "source": _metadata(corpus[hit["index"]]),
                                    "score": round(float(hit["score"]), 4)} for hit in hits]}
