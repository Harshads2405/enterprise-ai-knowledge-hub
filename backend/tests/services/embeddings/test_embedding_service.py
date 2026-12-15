from types import SimpleNamespace


def test_embedding_model_loads_lazily_and_is_cached(monkeypatch):
    import app.services.embeddings.embedding_service as module

    instances = []

    class FakeModel:
        def encode(self, text, normalize_embeddings):
            assert normalize_embeddings is True
            return SimpleNamespace(tolist=lambda: [1.0, 2.0])

    def fake_constructor(*args, **kwargs):
        instances.append((args, kwargs))
        return FakeModel()

    monkeypatch.setattr(module, "SentenceTransformer", fake_constructor)
    service = module.EmbeddingService()

    assert service.model is None
    assert service.embed_query("question") == [1.0, 2.0]
    assert service.embed_document("document") == [1.0, 2.0]
    assert len(instances) == 1
    assert instances[0] == (
        ("Orange/orange-nomic-v1.5-1536",),
        {"trust_remote_code": True},
    )
