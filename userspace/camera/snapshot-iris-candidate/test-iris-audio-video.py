#!/usr/bin/env python3
"""Encode une mire et un son synthétiques, sans caméra ni micro."""
import time
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst

Gst.init(None)
pipeline = Gst.parse_launch(
    'mp4mux name=mux ! filesink location=/tmp/lmi-iris-audio-video.mp4 '
    'videotestsrc num-buffers=60 pattern=smpte ! '
    'video/x-raw,format=NV12,width=1920,height=1080,framerate=30/1 ! '
    'v4l2h264enc ! h264parse ! queue ! mux. '
    'audiotestsrc num-buffers=94 samplesperbuffer=1024 ! '
    'audioconvert ! audioresample ! audio/x-raw,rate=48000,channels=2 ! '
    'voaacenc ! aacparse ! queue ! mux.')
start = time.monotonic()
pipeline.set_state(Gst.State.PLAYING)
msg = pipeline.get_bus().timed_pop_filtered(60 * Gst.SECOND, Gst.MessageType.ERROR | Gst.MessageType.EOS)
pipeline.set_state(Gst.State.NULL)
if msg is None:
    raise SystemExit('IRIS_AUDIO_VIDEO_TIMEOUT')
if msg.type == Gst.MessageType.ERROR:
    raise SystemExit(str(msg.parse_error()))
print('IRIS_AUDIO_VIDEO_SYNTHETIC_OK seconds=', round(time.monotonic() - start, 2))
