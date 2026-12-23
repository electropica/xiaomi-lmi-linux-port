#!/usr/bin/env python3
"""Experimental supervised one-cycle front test. Never flashes.

Default is a read-only plan. --execute requires the specific experimental
boot and user supervision. Failures never trigger a blind second movement.
"""
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from capture_scope import run_scope
from cycle_borne import run_cycle

ROOT = Path(__file__).resolve().parent
KERNEL = 'kernel_sha=1bb874d79c9166509adae8d50e383e6bfe42790a1da7c13f9947b255c93527fe'
DTB = 'dtb_sha=d2c19ef0ce840e255d8b074960fa85dd26f5d9f73a772718fbde75eeccb833a3'
NODE = 'libcamera_input._base_soc_0_cci_ac4f000_i2c-bus_1_camera_56'
UNIT = 'lmi-front-hall-guard'
CAPTURE = '/var/tmp/lmi-front-scene-capture-20261220.py'
WAIT = '/var/tmp/lmi-wait-front-suspended.py'

spec = importlib.util.spec_from_file_location('supervisor', ROOT/'trial-front-snapshot-EXPERIMENTAL.py')
supervisor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supervisor)


def camera_suspended():
    raw = subprocess.check_output(['runuser','-u','mobian','--','env',
        'XDG_RUNTIME_DIR=/run/user/1000','DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus',
        'pw-dump'],timeout=5)
    nodes = [o for o in json.loads(raw) if o.get('type') == 'PipeWire:Interface:Node'
             and o.get('info',{}).get('props',{}).get('node.name') == NODE]
    return len(nodes)==1 and nodes[0].get('info',{}).get('state') == 'suspended'


def wait_camera_suspended():
    # One runuser session performs all samples, avoiding repeated PAM logs.
    try:
        if hashlib.sha256(Path(WAIT).read_bytes()).hexdigest() != '256ef87839e4d020824f03371075fb80819e27f3aa544234db3df7692c65807c':return False
        result=subprocess.run(['runuser','-u','mobian','--','env',
            'XDG_RUNTIME_DIR=/run/user/1000','DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus',
            '/usr/bin/python3','-B',WAIT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
        return result.returncode==0
    except (OSError,subprocess.SubprocessError):return False


class Backend(supervisor.Real):
    guard_timeout = '50s'
    def __init__(self):
        super().__init__()
        self.guard_started = False
        self.hall_enabled = False

    def contracts_ready(self):
        cmd = Path('/proc/cmdline').read_text().split()
        if KERNEL not in cmd or DTB not in cmd:return False
        if hashlib.sha256(gzip.decompress(Path('/proc/config.gz').read_bytes())).hexdigest() != supervisor.CONFIG:return False
        if hashlib.sha256((ROOT/'mi_camera_config.xml').read_bytes()).hexdigest() != 'REDACTED_LOCAL_CAMERA_CONFIGURATION':return False
        if Path('/sys/module/drv8846/parameters/lmi_movement_enable').read_text().strip().lower() not in ('y','1'):
            return False
        if Path('/sys/class/power_supply/pm8150b-charger/online').read_text().strip() != '1':return False
        if subprocess.run(['pgrep','-u','1000','-x','snapshot'],stdout=subprocess.DEVNULL).returncode != 1:return False
        if not wait_camera_suspended():return False
        if not Path(CAPTURE).is_file():return False
        if hashlib.sha256(Path(CAPTURE).read_bytes()).hexdigest() != 'a21558506be58be6f91a52f137030debff3e71c25a5b09a43b588de43aa7659c':return False
        return True

    def activate_hall(self):
        # A previous calibration file does not establish the current sensor
        # state. Refuse to take over an already-active Hall device.
        fd=os.open('/dev/akm09970',os.O_RDWR|os.O_NONBLOCK|os.O_CLOEXEC)
        try:
            baseline=bytearray(11)
            fcntl.ioctl(fd,supervisor.HALL_DATA,baseline,True)
            if baseline[2] != 0:raise RuntimeError('Hall already active')
        finally:
            os.close(fd)
        # A separate timer requests Hall off if this process is terminated.
        subprocess.run(['systemd-run','--unit='+UNIT,'--on-active='+self.guard_timeout,
                        '/usr/bin/python3',str(Path(__file__).resolve()),'--hall-off'],check=True,timeout=8)
        subprocess.run(['systemctl','is-active','--quiet',UNIT+'.timer'],check=True,timeout=5)
        self.guard_started = True
        self.enable()
        self.hall_enabled = True

    def hall_max_age(self):return .5
    def driver_quiescence_supported(self):
        # Specific experimental driver: exclusive fd, serialized ioctl, and
        # STOP accepted only after the driver's PWM disable path completes.
        # This is software evidence, not proof of electrical/mechanical state.
        return True

    def position(self):
        if not self.hall_enabled:self.activate_hall()
        if self.motor is None:self.motor=os.open('/dev/ti-drv8846',os.O_RDWR|os.O_NONBLOCK|os.O_CLOEXEC)
        self.wait_stopped()
        driver,position=supervisor.observe_position(self)
        if driver != supervisor.STOPPED:return 'unknown'
        return position

    def capture(self):
        ok,empty,details=run_scope(['/usr/bin/python3','-B',CAPTURE,'--capture'])
        self.log({'event':'capture-scope','ok':ok,'empty':empty,'details':details})
        if empty is not True:return ok,None
        # A stopped client alone does not establish that the camera stream
        # is no longer active inside the independently running PipeWire daemon.
        if not wait_camera_suspended():return ok,None
        return ok,True

    def safe_off(self):
        # If Hall shutdown fails, leave the independent timer armed for retry.
        self.disable()
        if self.guard_started:
            subprocess.run(['systemctl','stop',UNIT+'.timer'],timeout=5,check=True)


def main():
    if sys.argv[1:] == ['--hall-off']:
        supervisor.force_sensor_off()
        return
    if sys.argv[1:] == ['--plan'] or not sys.argv[1:]:
        print('PLAN: user present; bounded up, isolated front capture, bounded down; no blind retry')
        return
    if sys.argv[1:] == ['--check-locked'] and os.geteuid()==0:
        cmd=Path('/proc/cmdline').read_text().split()
        lock=Path('/sys/module/drv8846/parameters/lmi_movement_enable').read_text().strip().lower()
        if KERNEL not in cmd or DTB not in cmd or lock not in ('n','0'):
            raise SystemExit('Wrong test boot or movement not locked')
        if not wait_camera_suspended():raise SystemExit('Camera stream not suspended')
        backend=Backend()
        try:
            result=backend.position()
            print('LOCKED_POSITION',result,'SOFTWARE_ESTIMATE_NOT_PHYSICAL_PROOF',flush=True)
            if result!='bottom':raise SystemExit('Bottom estimate unavailable')
        finally:
            backend.safe_off()
        return
    if sys.argv[1:] == ['--check-armed'] and os.geteuid()==0:
        if (ROOT/'state.json').exists():raise SystemExit('Existing cycle state')
        backend=Backend()
        try:
            if not backend.contracts_ready():raise SystemExit('Armed preflight failed')
            result=backend.position()
            print('ARMED_POSITION',result,'SOFTWARE_ESTIMATE_NOT_PHYSICAL_PROOF',flush=True)
            if result!='bottom':raise SystemExit('Bottom estimate unavailable')
        finally:
            backend.safe_off()
        return
    if sys.argv[1:] != ['--execute','--supervised'] or os.geteuid()!=0:
        raise SystemExit('Explicit supervised root execution required')
    lock=os.open(str(ROOT/'owner.lock'),os.O_RDWR|os.O_CREAT,0o600)
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if (ROOT/'state.json').exists():
        raise SystemExit('Existing state: inspect manually; no automatic retry')
    backend=Backend()
    state=run_cycle(backend)
    print(json.dumps(state),flush=True)


if __name__ == '__main__':main()
