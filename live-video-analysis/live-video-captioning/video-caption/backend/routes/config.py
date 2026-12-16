# Copyright (C) 2025 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

import json
from fastapi import APIRouter, Response
from ..config import (
    ALERT_MODE,
    CAPTION_HISTORY,
    DEFAULT_RTSP_URL,
    PEER_ID,
    SIGNALING_URL,
    ENABLE_DETECTION_PIPELINE,
    ENABLE_RAG,
    MQTT_TOPIC_PREFIX,
    METRICS_SERVICE_PORT,
    LIVE_VIDEO_RAG_HOST_PORT,
)
from ..models.requests import DEFAULT_PROMPT
from ..services import is_rag_reachable

router = APIRouter()


@router.get("/runtime-config.js")
async def runtime_config() -> Response:
    """Return runtime configuration as JavaScript for the frontend."""
    rag_reachable = await is_rag_reachable() if ENABLE_RAG else False
    payload = {
        "signalingUrl": SIGNALING_URL,
        "defaultPeerId": PEER_ID,
        "mqttTopicPrefix": MQTT_TOPIC_PREFIX,
        "alertMode": ALERT_MODE,
        "defaultPrompt": DEFAULT_PROMPT,
        "defaultRtspUrl": DEFAULT_RTSP_URL,
        "enableDetectionPipeline": ENABLE_DETECTION_PIPELINE,
        "enableRag": ENABLE_RAG,
        "ragReachable": rag_reachable,
        "captionHistory": CAPTION_HISTORY,
        "metricsServicePort": METRICS_SERVICE_PORT,
        "liveVideoRagHostPort": LIVE_VIDEO_RAG_HOST_PORT,
    }
    body = f"window.RUNTIME_CONFIG = {json.dumps(payload)};"
    return Response(content=body, media_type="application/javascript")
