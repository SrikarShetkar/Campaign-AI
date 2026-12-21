from app.rag import vector_store as store


def test_cache_roundtrip_and_recovery(tmp_path, monkeypatch):
    index = tmp_path / "index.json"
    monkeypatch.setattr(store, "INDEX_CACHE_PATH", str(index))
    monkeypatch.setattr(store, "HASH_CACHE_PATH", str(tmp_path / "hash"))
    monkeypatch.setattr(store.loader, "calculate_kb_hash", lambda: "fixture")
    calls = []

    def load():
        calls.append(1)
        return [{"text": "fruit salad", "raw_item": {}, "category": "food"}]

    monkeypatch.setattr(store.loader, "load_all_docs", load)
    first = store.VectorStoreManager()
    second = store.VectorStoreManager()
    assert len(calls) == 1
    assert first.query_knowledge_base("fruit") == second.query_knowledge_base("fruit")
    assert second.query_knowledge_base(" ") == []
    index.write_text("{")
    second.load_or_rebuild_index()
    second.load_or_rebuild_index(force_rebuild=True)
    assert len(calls) == 3
