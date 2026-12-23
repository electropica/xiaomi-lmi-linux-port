#!/usr/bin/env python3
"""One user session monitors one front node until three suspended samples."""
import json
import subprocess
import sys
import time

NODE='libcamera_input._base_soc_0_cci_ac4f000_i2c-bus_1_camera_56'


def wait(timeout=6):
    deadline=time.monotonic()+timeout
    count=0
    while time.monotonic()<deadline:
        try:
            data=json.loads(subprocess.check_output(['pw-dump'],timeout=3))
            nodes=[o for o in data if o.get('type')=='PipeWire:Interface:Node'
                   and o.get('info',{}).get('props',{}).get('node.name')==NODE]
            count=count+1 if len(nodes)==1 and nodes[0].get('info',{}).get('state')=='suspended' else 0
        except (OSError,ValueError,subprocess.SubprocessError):
            count=0
        if count>=3:return True
        time.sleep(.2)
    return False


if __name__=='__main__':
    wait_result=wait()
    print('FRONT_NODE_SUSPENDED' if wait_result else 'FRONT_NODE_NOT_CONFIRMED',flush=True)
    sys.exit(0 if wait_result else 1)
