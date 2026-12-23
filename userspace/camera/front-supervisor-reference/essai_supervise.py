#!/usr/bin/env python3
"""One supervised, bounded front-camera session; never flashes or installs.

Default invocation prints a plan. The real backend is loaded only with the
explicit --execute --supervised arguments. This is an experimental candidate.
"""
import fcntl
import hashlib
import json
import os
import secrets
import select
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

from passerelle_visibilite import Gateway
from pilote_visibilite import DriverAdapter
from protocole_visibilite import Protocol
from transport_visibilite import handle_connection

ROOT = Path(__file__).resolve().parent
APP_DIR = Path('/var/tmp/lmi-snapshot-suivi-avant-v2-isole/usr')
APP = APP_DIR / 'bin/snapshot'
RESOURCE = APP_DIR / 'share/snapshot/resources.gresource'
SCHEMA = APP_DIR / 'share/glib-2.0/schemas'
UNIT = 'lmi-front-visibilite-' + secrets.token_hex(8) + '.service'
RUNTIME = 150


def checked(args, timeout=8):
    return subprocess.run(args, check=True, timeout=timeout, capture_output=True, text=True)


def verify_artifacts():
    manifest_path = ROOT / 'app-manifest.json'
    if manifest_path.stat().st_uid != 0 or manifest_path.stat().st_mode & 0o022:
        raise RuntimeError('untrusted application manifest')
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    for path, key in ((APP, 'app'), (RESOURCE, 'resource'),
                      (SCHEMA / 'gschemas.compiled', 'schema')):
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != manifest[key]:
            raise RuntimeError('application artifact does not match manifest')


def properties():
    text = checked(['systemctl', 'show', UNIT,
                    '--property=LoadState,ActiveState,SubState,MainPID,KillMode,Transient,Delegate,ControlGroup']).stdout
    result = dict(line.split('=', 1) for line in text.splitlines() if '=' in line)
    # A stopped transient unit can be garbage-collected immediately. The
    # caller still has to verify its previously recorded cgroup is empty.
    if result.get('LoadState') == 'not-found':
        return result
    if (result.get('LoadState') != 'loaded' or result.get('Transient') != 'yes'
            or result.get('KillMode') != 'control-group' or result.get('Delegate') != 'no'):
        raise RuntimeError('unexpected service containment')
    return result


def save(path, state):
    class NoDevice:
        pass
    DriverAdapter(NoDevice(), path, lambda: False).persist(state)


def execute():
    import real_front_cycle as base

    if os.geteuid() != 0:
        raise RuntimeError('root required')
    verify_artifacts()
    state_path = ROOT / 'session-state.json'
    if state_path.exists() or (ROOT / 'visibility-state.json').exists():
        raise RuntimeError('existing state must be reviewed manually')
    lock = os.open(ROOT / 'visibility-owner.lock', os.O_CREAT | os.O_RDWR, 0o600)
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    driver = base.Backend()
    # The independent Hall-off guard must outlive the bounded app session.
    driver.guard_timeout = '210s'
    state = {'phase': 'preflight', 'needs_retract': False,
             'up_attempted': False, 'down_attempted': False}
    runtime_dir = Path('/run') / ('lmi-front-' + secrets.token_hex(8))
    listener = None
    started = False
    save(state_path, state)
    try:
        if not driver.contracts_ready() or driver.position() != 'bottom':
            raise RuntimeError('preflight or initial bottom not established')
        state.update(phase='up-intent', up_attempted=True, needs_retract=True)
        save(state_path, state)
        if driver.position() != 'bottom':
            raise RuntimeError('bottom changed before extension')
        driver.move('up')
        if driver.position() != 'top':
            raise RuntimeError('extension not confirmed')

        runtime_dir.mkdir(mode=0o711)
        sock_path = runtime_dir / 'visibility.sock'
        listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        listener.bind(str(sock_path))
        os.chown(sock_path, 1000, 1000)
        os.chmod(sock_path, 0o600)
        listener.listen(4)
        nonce = secrets.token_hex(16)
        env = {'WAYLAND_DISPLAY': 'wayland-0', 'XDG_CURRENT_DESKTOP': 'Phosh:GNOME',
               'XDG_RUNTIME_DIR': '/run/user/1000',
               'DBUS_SESSION_BUS_ADDRESS': 'unix:path=/run/user/1000/bus',
               'GSETTINGS_SCHEMA_DIR': str(SCHEMA), 'GSETTINGS_BACKEND': 'memory',
               'LMI_PREVIEW_CPU': '1', 'LMI_PREVIEW_TRACE': '1',
               'LMI_FRONT_VISIBILITY_SOCKET': str(sock_path),
               'LMI_FRONT_VISIBILITY_NONCE': nonce}
        args = ['systemd-run', '--unit=' + UNIT, '--uid=mobian', '--property=Type=exec',
                '--property=KillMode=control-group', '--property=RemainAfterExit=yes',
                '--property=RuntimeMaxSec=' + str(RUNTIME),
                '--property=BindReadOnlyPaths=' + str(RESOURCE) + ':/usr/share/snapshot/resources.gresource']
        args += ['--setenv=' + key + '=' + value for key, value in env.items()]
        checked(args + ['--', str(APP)])
        started = True
        print('SESSION_UNIT', UNIT, flush=True)
        props = properties()
        cgroup = props.get('ControlGroup', '')
        if cgroup != '/system.slice/' + UNIT:
            raise RuntimeError('unexpected capture cgroup')
        pid = int(props.get('MainPID', '0'))
        if pid <= 0:
            raise RuntimeError('application main process missing')
        protocol = Protocol(uid=1000, pid=pid, unit=UNIT, nonce=nonce)
        adapter = DriverAdapter(driver, ROOT / 'visibility-state.json', base.wait_camera_suspended)
        gateway = Gateway(adapter)
        state['phase'] = 'application'
        save(state_path, state)
        deadline = time.monotonic() + RUNTIME + 5
        while time.monotonic() < deadline:
            if select.select([listener], [], [], 0.4)[0]:
                conn, _ = listener.accept()
                with conn:
                    handle_connection(conn, protocol, gateway.handle)
            props = properties()
            if props.get('LoadState') == 'not-found' or props.get('SubState') in ('exited', 'failed', 'dead'):
                break
        else:
            raise RuntimeError('session deadline exceeded')

        # Stop and certify the whole scope before final retraction.
        if props.get('LoadState') != 'not-found':
            checked(['systemctl', 'stop', UNIT])
        started = False
        cgroup_path = Path('/sys/fs/cgroup') / cgroup.lstrip('/') / 'cgroup.procs'
        if cgroup_path.exists() and cgroup_path.read_text().strip():
            raise RuntimeError('capture cgroup still has processes')
        if subprocess.run(['pgrep', '-u', '1000', '-x', 'snapshot'],
                          stdout=subprocess.DEVNULL).returncode != 1:
            raise RuntimeError('an application process remains')
        if not base.wait_camera_suspended():
            raise RuntimeError('front stream release not established')
        if gateway.controller.model.phase == 'blocked':
            raise RuntimeError('visibility transition blocked; no automatic retry')
        position = driver.position()
        if position == 'top':
            state.update(phase='down-intent', down_attempted=True)
            save(state_path, state)
            if driver.position() != 'top':
                raise RuntimeError('top changed before final retraction')
            driver.move('down')
            if driver.position() != 'bottom':
                raise RuntimeError('final retraction not confirmed')
        elif position != 'bottom':
            raise RuntimeError('final position unknown')
        state.update(phase='complete', needs_retract=False)
        save(state_path, state)
        print('FRONT_VISIBILITY_TEST_FINISHED_CHECK_PHYSICAL_POSITION', flush=True)
    except Exception as exc:
        state.update(phase='blocked', error=str(exc))
        save(state_path, state)
        raise
    finally:
        if started:
            subprocess.run(['systemctl', 'stop', UNIT], timeout=8, check=False)
        if listener is not None:
            listener.close()
        if runtime_dir.exists():
            shutil.rmtree(runtime_dir)
        driver.safe_off()
        os.close(lock)


if __name__ == '__main__':
    if sys.argv[1:] in ([], ['--plan']):
        print('PLAN: supervised front-camera session; bounded movement; no flash')
    elif sys.argv[1:] == ['--execute', '--supervised']:
        execute()
    else:
        raise SystemExit('Use --plan or --execute --supervised')
