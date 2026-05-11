from services.semantic_cache import SemanticCache


def test_semantic_cache_roundtrip():
    cache = SemanticCache()
    cache.set("claim:CN001", {"status": "Fail"})
    assert cache.get("claim:CN001") == {"status": "Fail"}
