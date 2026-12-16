# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Tests for app bootstrap and route wiring in main.py."""

from types import ModuleType
import runpy
import sys

from fastapi import APIRouter


class TestRouteRegistration:
    """All public API routers are mounted."""

    def test_health_route_registered(self, client):
        """The health check route is registered and returns 200."""
        resp = client.get("/api/health")
        assert resp.status_code == 200

    def test_model_route_registered(self, client):
        """The model info route is registered and returns 200."""
        resp = client.get("/api/model")
        assert resp.status_code == 200

    def test_embedding_route_registered(self, client):
        """The embedding route is registered and returns 200."""
        resp = client.post("/api/embeddings", json={"image_data": "abc", "metadata": {"result": "x"}})
        assert resp.status_code == 200

    def test_chat_route_registered(self, client):
        """The chat route is registered and returns 200."""
        resp = client.post("/api/chat", json={"input": "hello"})
        assert resp.status_code == 200


def test_main_dunder_invokes_uvicorn(monkeypatch):
    """Running main as __main__ should call uvicorn.run with configured host/port."""
    cfg_mod = ModuleType("backend.config")
    cfg_mod.APP_PORT = 4999

    routes_mod = ModuleType("backend.routes")
    routes_mod.chat_router = APIRouter()
    routes_mod.model_router = APIRouter()
    routes_mod.embedding_router = APIRouter()
    routes_mod.health_router = APIRouter()

    uvicorn_mod = ModuleType("uvicorn")
    calls = {}

    def _fake_run(*args, **kwargs):
        calls["args"] = args
        calls["kwargs"] = kwargs

    uvicorn_mod.run = _fake_run

    monkeypatch.setitem(sys.modules, "backend.config", cfg_mod)
    monkeypatch.setitem(sys.modules, "backend.routes", routes_mod)
    monkeypatch.setitem(sys.modules, "uvicorn", uvicorn_mod)
    sys.modules.pop("main", None)

    runpy.run_module("main", run_name="__main__")

    assert calls["args"] == ("main:app",)
    assert calls["kwargs"]["host"] == "0.0.0.0"
    assert calls["kwargs"]["port"] == 4999
    assert calls["kwargs"]["reload"] is True
