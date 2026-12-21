import os
import tempfile
import json
import logging
import math
from typing import List, Dict, Any, Tuple
from app.rag.loader import loader

logger = logging.getLogger("campaignmind.vector_store")

INDEX_CACHE_PATH = os.path.join(os.path.dirname(__file__), "tfidf_index.json")
HASH_CACHE_PATH = os.path.join(os.path.dirname(__file__), "kb_hash.txt")

class SimpleVectorizer:
    """Robust TF-IDF Semantic Vectorizer for offline or zero-dependency RAG matching."""
    def __init__(self):
        self.vocab = {}
        self.idf = {}
        self.doc_vectors = []

    def fit_transform(self, documents: List[str]) -> List[Dict[int, float]]:
        doc_count = len(documents)
        term_doc_freq = {}
        
        # Build vocabulary & term frequencies
        tokenized_docs = []
        for doc in documents:
            tokens = self._tokenize(doc)
            tokenized_docs.append(tokens)
            unique_tokens = set(tokens)
            for t in unique_tokens:
                term_doc_freq[t] = term_doc_freq.get(t, 0) + 1

        self.vocab = {term: idx for idx, term in enumerate(term_doc_freq.keys())}
        self.idf = {term: math.log((1 + doc_count) / (1 + freq)) + 1 for term, freq in term_doc_freq.items()}

        vectors = []
        for tokens in tokenized_docs:
            vec = self._transform_tokens(tokens)
            vectors.append(vec)
        self.doc_vectors = vectors
        return vectors

    def transform_query(self, query: str) -> Dict[int, float]:
        tokens = self._tokenize(query)
        return self._transform_tokens(tokens)

    def _transform_tokens(self, tokens: List[str]) -> Dict[int, float]:
        tf = {}
        for t in tokens:
            if t in self.vocab:
                tf[t] = tf.get(t, 0) + 1
        
        vec = {}
        norm_sq = 0.0
        for term, count in tf.items():
            idx = self.vocab[term]
            val = (count / max(len(tokens), 1)) * self.idf.get(term, 1.0)
            vec[idx] = val
            norm_sq += val * val

        norm = math.sqrt(norm_sq) or 1.0
        return {idx: val / norm for idx, val in vec.items()}

    def _tokenize(self, text: str) -> List[str]:
        cleaned = "".join([c.lower() if c.isalnum() else " " for c in text])
        return [w for w in cleaned.split() if len(w) > 2]

    def cosine_similarity(self, vec1: Dict[int, float], vec2: Dict[int, float]) -> float:
        score = 0.0
        for idx, val in vec1.items():
            if idx in vec2:
                score += val * vec2[idx]
        return min(max(score, 0.0), 1.0)


class VectorStoreManager:
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer = SimpleVectorizer()
        self.current_hash = ""
        self.index_ready = False
        self.load_or_rebuild_index()

    def check_needs_rebuild(self) -> Tuple[bool, str]:
        latest_hash = loader.calculate_kb_hash()
        if os.path.exists(HASH_CACHE_PATH) and os.path.exists(INDEX_CACHE_PATH):
            try:
                with open(HASH_CACHE_PATH, "r", encoding="utf-8") as f:
                    cached_hash = f.read().strip()
                if cached_hash == latest_hash and len(cached_hash) > 0:
                    return False, latest_hash
            except Exception:
                pass
        return True, latest_hash

    def load_or_rebuild_index(self, force_rebuild: bool = False):
        needs_rebuild, latest_hash = self.check_needs_rebuild()

        engine = SimpleVectorizer()
        if not force_rebuild and not needs_rebuild:
            try:
                with open(INDEX_CACHE_PATH, encoding="utf-8") as source:
                    cache = json.load(source)
                docs = cache["documents"]
                engine.vocab = cache["vocab"]
                engine.idf = cache["idf"]
                engine.doc_vectors = [
                    {int(k): float(v) for k, v in row.items()}
                    for row in cache["vectors"]
                ]
                if (cache["hash"] != latest_hash or len(docs) != len(engine.doc_vectors)
                        or not isinstance(docs, list) or not isinstance(engine.vocab, dict)
                        or not isinstance(engine.idf, dict)):
                    raise ValueError("Invalid cached index")
                self.documents, self.vectorizer = docs, engine
                self.current_hash, self.index_ready = latest_hash, True
                return
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                logger.warning("Index cache unavailable or outdated, rebuilding")

        docs = loader.load_all_docs()
        engine.fit_transform([doc["text"] for doc in docs])
        self.documents, self.vectorizer = docs, engine
        self.current_hash, self.index_ready = latest_hash, True
        payload = {"documents": docs, "vocab": engine.vocab, "idf": engine.idf,
                   "vectors": engine.doc_vectors, "hash": latest_hash}
        try:
            for path, data in ((INDEX_CACHE_PATH, payload), (HASH_CACHE_PATH, latest_hash)):
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                                 dir=os.path.dirname(path), delete=False) as tmp:
                    if path == INDEX_CACHE_PATH:
                        json.dump(data, tmp)
                    else:
                        tmp.write(data)
                os.replace(tmp.name, path)
        except OSError:
            logger.warning("Could not persist index, using memory", exc_info=True)

    def query_knowledge_base(self, query: str, category_filter: str = None, top_k: int = 5) -> List[Dict[str, Any]]:
        if not self.documents or not query.strip() or top_k <= 0:
            return []

        q_vec = self.vectorizer.transform_query(query)
        scored_docs = []
        terms = query.lower().split()

        for idx, doc in enumerate(self.documents):
            if category_filter and doc["category"] != category_filter:
                continue

            doc_vec = self.vectorizer.doc_vectors[idx] if idx < len(self.vectorizer.doc_vectors) else {}
            score = self.vectorizer.cosine_similarity(q_vec, doc_vec)
            
            # Boost score if query terms exist directly in raw item
            raw_str = str(doc["raw_item"]).lower()
            if any(term in raw_str for term in terms):
                score = min(score + 0.15, 0.98)

            scored_docs.append((score, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        top_results = []
        for score, doc in scored_docs[:top_k]:
            res_item = dict(doc)
            res_item["similarity_score"] = round(float(score), 4)
            top_results.append(res_item)

        return top_results

vector_store = VectorStoreManager()
