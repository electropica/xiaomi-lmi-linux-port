"""Run a direct capture in one bounded transient systemd service.

No motor access. An empty cgroup does not prove that PipeWire released the
camera device; the controller must check its own camera-release contract.
"""
import subprocess
import time
import uuid


def properties(name):
    result = subprocess.run(['systemctl','show',name,
        '--property=LoadState,ActiveState,SubState,ControlGroup,KillMode,Transient,ExecMainCode,ExecMainStatus,Delegate'],
        capture_output=True,text=True,timeout=5)
    if result.returncode:
        raise RuntimeError('cannot query capture unit')
    return dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)


def run_scope(command, *, uid='mobian', timeout=20, runtime=15, environment=None, resource_bind=False):
    if not command or timeout <= 0 or timeout > 130 or runtime <= 0 or runtime > 120:
        raise ValueError('invalid capture command or timeout')
    environment = environment or {}
    allowed = {'WAYLAND_DISPLAY','GSETTINGS_SCHEMA_DIR','GSETTINGS_BACKEND',
               'LMI_PREVIEW_CPU','LMI_PREVIEW_TRACE','XDG_CURRENT_DESKTOP'}
    if any(key not in allowed or '\n' in value or '\0' in value for key,value in environment.items()):
        raise ValueError('invalid capture environment')
    name = 'lmi-front-scope-' + uuid.uuid4().hex + '.service'
    args = ['systemd-run','--unit='+name,'--uid='+uid,
            '--property=Type=exec','--property=KillMode=control-group',
            '--property=RemainAfterExit=yes','--property=RuntimeMaxSec='+str(runtime),
            '--setenv=XDG_RUNTIME_DIR=/run/user/1000',
            '--setenv=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus']
    if resource_bind is True:
        args.append('--property=BindReadOnlyPaths=/var/tmp/lmi-snapshot-par-camera-isole/usr/share/snapshot/resources.gresource:/usr/share/snapshot/resources.gresource')
    elif resource_bind is not False:
        raise ValueError('invalid resource bind')
    args += ['--setenv='+key+'='+value for key,value in environment.items()]
    args += ['--'] + list(command)
    props, error, accepted = {}, None, False
    try:
        start = subprocess.run(args,capture_output=True,text=True,timeout=5)
        if start.returncode:
            raise RuntimeError('capture unit start failed')
        accepted = True
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            props = properties(name)
            if (props.get('LoadState') != 'loaded' or props.get('Transient') != 'yes'
                    or props.get('KillMode') != 'control-group' or props.get('Delegate') != 'no'):
                raise RuntimeError('unexpected capture scope properties')
            if props.get('SubState') in ('exited','failed'):
                break
            time.sleep(.1)
        else:
            raise TimeoutError('capture deadline')
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        error = type(exc).__name__ + ': ' + str(exc)
    # Stop while the retained unit is still loaded. KillMode=control-group
    # causes systemd to terminate remaining processes in this unit.
    try:
        stop = subprocess.run(['systemctl','stop',name],capture_output=True,text=True,timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        return False, None, {'unit':name,'error':'scope cleanup unavailable'}
    empty = (accepted and stop.returncode == 0 and props.get('LoadState') == 'loaded'
             and props.get('KillMode') == 'control-group' and props.get('Delegate') == 'no')
    cert = True if empty else None
    ok = (error is None and cert is True and props.get('ExecMainCode') == '1'
          and props.get('ExecMainStatus') == '0')
    return ok, cert, {'unit':name,'error':error,'stop_rc':stop.returncode,'properties':props}
