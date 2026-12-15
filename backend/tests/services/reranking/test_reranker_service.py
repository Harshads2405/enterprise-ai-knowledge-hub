from types import SimpleNamespace


def test_reranker_model_loads_lazily_and_is_cached(monkeypatch):
    import app.services.retrieval.reranker_service as module

    instances = []

    class FakeModel:
        def predict(self, pairs):
            assert pairs == [("query", "content")]
            return [0.9]

    def fake_constructor(*args, **kwargs):
        instances.append((args, kwargs))
        return FakeModel()

    monkeypatch.setattr(module, "CrossEncoder", fake_constructor)
    service = module.RerankerService()
    result = SimpleNamespace(chunk=SimpleNamespace(content="content"))

    assert service.model is None
    assert service.rerank("query", [result]) == [result]
    assert service.rerank("query", [result]) == [result]
    assert result.reranker_score == 0.9
    assert len(instances) == 1
    assert instances[0] == (("cross-encoder/ms-marco-MiniLM-L-6-v2",), {})
