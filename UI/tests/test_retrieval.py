from components.hybrid_retriever import HybridRetriever


def test_hybrid_retriever_returns_items():
    results = HybridRetriever().retrieve("timeline", claim_id="CN001")
    assert results
