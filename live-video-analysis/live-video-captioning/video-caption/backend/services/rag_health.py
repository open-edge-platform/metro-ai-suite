# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Short-TTL cached reachability check for the optional RAG service.

Checked server-side (container-to-container) and exposed via /runtime-config.js
so the dashboard can grey out the chat icon without an extra browser round-trip.
"""

import asyncio
import time
from urllib.error import URLError
from urllib.request import urlopen

from ..config import LIVE_VIDEO_RAG_HOST_PORT

_CACHE_TTL_SECONDS = 8
_HEALTH_CHECK_TIMEOUT_SECONDS = 1.5
_RAG_HEALTH_URL = f"http://live-video-captioning-rag:{LIVE_VIDEO_RAG_HOST_PORT}/api/health"

_last_checked_at = 0.0
_last_reachable = False


def _check_now() -> bool:
    try:
        with urlopen(_RAG_HEALTH_URL, timeout=_HEALTH_CHECK_TIMEOUT_SECONDS) as response:
            status = getattr(response, "status", response.getcode())
            return 200 <= status < 300
    except (URLError, OSError, ValueError):
        return False


async def is_rag_reachable() -> bool:
    """Return whether the RAG service is reachable, refreshed at most every TTL window."""
    global _last_checked_at, _last_reachable

    now = time.monotonic()
    if now - _last_checked_at < _CACHE_TTL_SECONDS:
        return _last_reachable

    _last_reachable = await asyncio.to_thread(_check_now)
    _last_checked_at = now
    return _last_reachable
