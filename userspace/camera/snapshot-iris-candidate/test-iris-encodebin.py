#!/usr/bin/env python3
"""Teste encodebin avec sélection automatique des codecs, sans caméra ni micro."""
import gi
gi.require_version('Gst', '1.0')
gi.require_version('GstPbutils', '1.0')
from gi.repository import Gst, GstPbutils

Gst.init(None)
pipeline = Gst.Pipeline.new(None)
enc = Gst.ElementFactory.make('encodebin', 'enc')
sink = Gst.ElementFactory.make('filesink', 'sink')
sink.set_property('location', '/tmp/lmi-iris-encodebin.mp4')
profile = GstPbutils.EncodingContainerProfile.new(
    'test', 'test', Gst.Caps.from_string('video/quicktime,variant=iso'), None)
video = GstPbutils.EncodingVideoProfile.new(Gst.Caps.from_string('video/x-h264'), None, None, 0)
video.set_variableframerate(True)
audio = GstPbutils.EncodingAudioProfile.new(Gst.Caps.from_string('audio/mpeg,mpegversion=4'), None, None, 0)
assert profile.add_profile(video) and profile.add_profile(audio)
enc.set_property('profile', profile)
pipeline.add(enc)
pipeline.add(sink)
assert enc.link(sink)
video_bin = Gst.parse_bin_from_description(
    'videotestsrc num-buffers=60 pattern=smpte ! '
    'video/x-raw,format=NV12,width=1280,height=720,framerate=30/1 ! queue', True)
audio_bin = Gst.parse_bin_from_description(
    'audiotestsrc num-buffers=94 samplesperbuffer=1024 ! '
    'audio/x-raw,rate=48000,channels=2 ! queue', True)
pipeline.add(video_bin)
pipeline.add(audio_bin)
used = []
def added(bin_, sub_bin, element):
    factory = element.get_factory()
    if factory:
        used.append(factory.get_name())
enc.connect('deep-element-added', added)
video_pad = enc.request_pad_simple('video_%u')
audio_pad = enc.request_pad_simple('audio_%u')
assert video_pad is not None and audio_pad is not None
assert video_bin.get_static_pad('src').link(video_pad) == Gst.PadLinkReturn.OK
assert audio_bin.get_static_pad('src').link(audio_pad) == Gst.PadLinkReturn.OK
pipeline.set_state(Gst.State.PLAYING)
msg = pipeline.get_bus().timed_pop_filtered(60 * Gst.SECOND, Gst.MessageType.ERROR | Gst.MessageType.EOS)
pipeline.set_state(Gst.State.NULL)
if msg is None or msg.type == Gst.MessageType.ERROR:
    raise SystemExit('ENCODEBIN_ERROR: ' + (str(msg.parse_error()) if msg else 'timeout'))
print('ENCODEBIN_SYNTHETIC_OK', ','.join(used))
