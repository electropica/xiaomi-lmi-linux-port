#!/usr/bin/env python3
"""Capture five frames after dropping 100 from an explicitly identified source."""
import json
import subprocess
import sys
from pathlib import Path
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst

Gst.init(None)
if sys.argv[1:] not in (['--selftest'], ['--capture']):
    raise SystemExit('Use --selftest or --capture')
testing = sys.argv[1] == '--selftest'
root = Path('/run/user/1000')
prefix = 'lmi-scene-selftest-' if testing else 'lmi-front-scene-20261206-'
if list(root.glob(prefix + '*.jpg')):
    raise SystemExit('Output exists; not overwriting')
if testing:
    source = 'videotestsrc num-buffers=105'
else:
    name = 'libcamera_input._base_soc_0_cci_ac4f000_i2c-bus_1_camera_56'
    objects = json.loads(subprocess.check_output(['pw-dump'], timeout=5))
    matches = [o['info']['props'].get('object.serial') for o in objects
               if o.get('type') == 'PipeWire:Interface:Node' and
               o.get('info', {}).get('props', {}).get('node.name') == name]
    if len(matches) != 1 or not str(matches[0]).isdigit():
        raise RuntimeError('Front camera node absent or ambiguous')
    source = 'pipewiresrc path="' + str(matches[0]) + '" num-buffers=105'
pipeline = Gst.parse_launch(source + ' ! video/x-raw,format=RGBA,width=640,height=480 ! '
                            'identity name=dropper ! videoconvert ! jpegenc ! multifilesink location=' +
                            str(root / (prefix + '%02d.jpg')))
counter={'total':0}
def drop_initial(pad, info):
    counter['total'] += 1
    return Gst.PadProbeReturn.DROP if counter['total'] <= 100 else Gst.PadProbeReturn.OK
pipeline.get_by_name('dropper').get_static_pad('src').add_probe(Gst.PadProbeType.BUFFER, drop_initial)
try:
    if pipeline.set_state(Gst.State.PLAYING) == Gst.StateChangeReturn.FAILURE:
        msg=pipeline.get_bus().timed_pop_filtered(Gst.SECOND,Gst.MessageType.ERROR)
        raise RuntimeError(str(msg.parse_error()) if msg else 'Pipeline failed to start')
    msg=pipeline.get_bus().timed_pop_filtered(10*Gst.SECOND,Gst.MessageType.ERROR | Gst.MessageType.EOS)
    if msg is None:raise TimeoutError('No completion within 10 seconds')
    if msg.type==Gst.MessageType.ERROR:
        err,detail=msg.parse_error();raise RuntimeError(str(err)+': '+str(detail))
    files=sorted(root.glob(prefix+'*.jpg'))
    if counter['total'] != 105 or len(files) != 5 or any(f.stat().st_size<128 for f in files):
        raise RuntimeError('Unexpected frame count')
    print(('SELFTEST_OK' if testing else 'FRONT_FRAMES_SAVED'), 'buffers',counter['total'],
          ' '.join(f.name+':'+str(f.stat().st_size) for f in files), flush=True)
finally:
    pipeline.set_state(Gst.State.NULL)
    if testing:
        for f in root.glob(prefix+'*.jpg'):f.unlink()
