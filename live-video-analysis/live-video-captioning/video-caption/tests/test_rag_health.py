# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Tests for backend.services.rag_health, cached RAG reachability check."""

import importlib

import pytest


@pytest.fixture(autouse=True)
def _reset_cache():
    """Reset the module-level cache before and after each test."""
    import backend.services.rag_health as rag_health

    importlib.reload(rag_health)
    yield
    importlib.reload(rag_health)


class TestIsRagReachable:
    @pytest.mark.asyncio
    async def test_reachable_when_health_check_succeeds(self, monkeypatch):
        import backend.services.rag_health as rag_health

        monkeypatch.setattr(rag_health, "_check_now", lambda: True)
        assert await rag_health.is_rag_reachable() is True

    @pytest.mark.asyncio
    async def test_unreachable_when_health_check_fails(self, monkeypatch):
        import backend.services.rag_health as rag_health

        monkeypatch.setattr(rag_health, "_check_now", lambda: False)
        assert await rag_health.is_rag_reachable() is False

    @pytest.mark.asyncio
    async def test_result_is_cached_within_ttl(self, monkeypatch):
        import backend.services.rag_health as rag_health

        calls = {"count": 0}

        def _fake_check():
            calls["count"] += 1
            return True

        monkeypatch.setattr(rag_health, "_check_now", _fake_check)
        monkeypatch.setattr(rag_health, "_CACHE_TTL_SECONDS", 60)

        assert await rag_health.is_rag_reachable() is True
        assert await rag_health.is_rag_reachable() is True
        assert calls["count"] == 1

    @pytest.mark.asyncio
    async def test_result_refreshes_after_ttl_expires(self, monkeypatch):
        import backend.services.rag_health as rag_health

        responses = iter([True, False])
        monkeypatch.setattr(rag_health, "_check_now", lambda: next(responses))
        monkeypatch.setattr(rag_health, "_CACHE_TTL_SECONDS", 0)

        assert await rag_health.is_rag_reachable() is True
        assert await rag_health.is_rag_reachable() is False

    def test_check_now_returns_false_on_connection_error(self, monkeypatch):
        import backend.services.rag_health as rag_health

        def _raise(*_args, **_kwargs):
            raise OSError("connection refused")

        monkeypatch.setattr(rag_health, "urlopen", _raise)
        assert rag_health._check_now() is False

    def test_check_now_returns_true_on_200_response(self, monkeypatch):
        import backend.services.rag_health as rag_health

        class _FakeResponse:
            status = 200

            def getcode(self):
                return self.status

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

        monkeypatch.setattr(rag_health, "urlopen", lambda *_a, **_kw: _FakeResponse())
        assert rag_health._check_now() is True
