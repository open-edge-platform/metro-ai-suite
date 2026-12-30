# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""
This module implements a custom GStreamer Transform element to drop buffers
that carry no object detection metadata. It reads GstAnalytics detection
metadata (ODMtd) produced by gvadetect and drops frames with no detections.

Replaces the gvapython-based DetectionFilter with a proper GStreamer Python
element, since gvapython is being deprecated.
"""

import gi

gi.require_version("Gst", "1.0")
gi.require_version("GstBase", "1.0")
gi.require_version("GstAnalytics", "1.0")
from gi.repository import Gst, GstBase, GObject, GstAnalytics  # pylint: disable=no-name-in-module

Gst.init_python()


class DetectionFilter(GstBase.BaseTransform):
    """DLStreamer custom element to drop frames without any object detections."""

    __gstmetadata__ = (
        "GVA Detection Filter Python",
        "Transform",
        "Drops frames that do not contain any object detections",
        "Intel DLStreamer",
    )

    __gsttemplates__ = (
        Gst.PadTemplate.new(
            "src", Gst.PadDirection.SRC, Gst.PadPresence.ALWAYS, Gst.Caps.new_any()
        ),
        Gst.PadTemplate.new(
            "sink", Gst.PadDirection.SINK, Gst.PadPresence.ALWAYS, Gst.Caps.new_any()
        ),
    )

    def __init__(self):
        super().__init__()
        # Operate in-place so we don't copy video frames unnecessarily
        self.set_in_place(True)
        self.set_passthrough(False)
        # Logged under the "python" debug category; enable with GST_DEBUG=python:4
        Gst.info("gvadetectionfilter_py: initialized")

    def do_transform_ip(self, buffer):  # pylint: disable=arguments-differ
        """Pass the buffer through only if gvadetect attached an ODMtd to it."""
        rmeta = GstAnalytics.buffer_get_analytics_relation_meta(buffer)
        if rmeta:
            for mtd in rmeta:
                if isinstance(mtd, GstAnalytics.ODMtd):
                    Gst.debug("gvadetectionfilter_py: detection(s) found, passing buffer through")
                    return Gst.FlowReturn.OK

        Gst.debug("gvadetectionfilter_py: no detections found, dropping buffer")
        # GST_BASE_TRANSFORM_FLOW_DROPPED: drops the buffer without an error
        return Gst.FlowReturn.CUSTOM_SUCCESS


GObject.type_register(DetectionFilter)
__gstelementfactory__ = ("gvadetectionfilter_py", Gst.Rank.NONE, DetectionFilter)
