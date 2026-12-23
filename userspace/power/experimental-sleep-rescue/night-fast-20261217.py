#!/usr/bin/env python3
"""One S6A comparison window then RTC battery checks until 06:00."""
import datetime
import fcntl
import importlib.util
import os
import re
import signal
import struct
import time
from pathlib import Path

from sleep_rescue import LinuxIO, MIN_LEAD, Monitor, StopRequested

ROOT = Path('/var/tmp/lmi-rtc-wake-cost-' + datetime.datetime.now().strftime('%Y%m%dT%H%M%S'))
BASE = '/var/tmp/lmi-rtc-wake-cost-base-audio.py'
PHASE_SECONDS = 7200
AWAKE_SECONDS = 10
LOW = 10
MODE = os.environ.get('LMI_S6A_MODE', 'fast')
STOP_HOUR = int(os.environ.get('LMI_STOP_HOUR', '6'))

def stop_signal(signum, frame):
    raise StopRequested(str(signum))

def load_observer():
    spec = importlib.util.spec_from_file_location('observer', BASE)
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    observer.ROOT = ROOT
    return observer

def boottime():
    return time.clock_gettime(time.CLOCK_BOOTTIME)

def build_plan(now):
    if STOP_HOUR not in (6, 18):
        raise RuntimeError('stop hour must be 6 or 18')
    target = now.replace(hour=STOP_HOUR, minute=0, second=0, microsecond=0)
    if target <= now:
        target += datetime.timedelta(days=1)
    seconds = int(target.timestamp() - now.timestamp())
    if not PHASE_SECONDS + 120 <= seconds <= 16 * 3600:
        raise RuntimeError('target must be 2 h 2 min to 16 h away')
    phases = [('preflight', 120, 120), ('s6a_' + MODE, 1800, PHASE_SECONDS)]
    remaining = seconds - PHASE_SECONDS - 120
    while remaining >= 60:
        duration = min(3600, remaining)
        phases.append(('monitor-' + str(len(phases) - 1), 1800, duration))
        remaining -= duration
    return target, seconds, phases

def screen_snapshot(m, phase, edge):
    details = {}
    for pattern in ('/sys/class/backlight/*/actual_brightness',
                    '/sys/class/backlight/*/bl_power', '/sys/class/backlight/*/brightness',
                    '/sys/class/drm/card*-DSI-*/enabled', '/sys/class/drm/card*-DSI-*/dpms'):
        for path in Path('/').glob(pattern.lstrip('/')):
            details[str(path)] = m.read(path)
    m.log('screen', phase=phase, edge=edge, values=details)

def require_s6a_auto(m, edge):
    path = Path('/proc/device-tree/soc@0/rsc@18200000/regulators-0/smps6/regulator-initial-mode')
    raw = path.read_bytes()
    if len(raw) != 4:
        raise RuntimeError('invalid S6A DT property')
    initial = struct.unpack('>I', raw)[0]
    summary = m.read('/sys/kernel/debug/regulator/regulator_summary')
    rows = re.findall(r'^\s*vreg_s6a_0p95\s+\d+\s+\d+\s+\d+\s+(\w+)', summary, re.M)
    m.log('s6a_mode', edge=edge, initial=initial, modes=rows)
    if not valid_s6a(initial, rows):
        raise RuntimeError('expected S6A mode not confirmed')

def valid_s6a(initial, rows):
    return ((MODE == 'fast' and initial == 3 and rows == ['fast']) or
            (MODE == 'auto' and initial == 2 and rows == ['normal']))

def run_phases(m, monitor, night_deadline, phases):
    io = monitor.io
    for phase, interval, phase_seconds in phases:
        phase_seconds = min(phase_seconds, max(0, int(night_deadline - io.now())))
        if phase_seconds < 60:
            break
        end_boot = io.now() + phase_seconds
        b = m.snapshot(phase, 'start')
        screen_snapshot(m, phase, 'start')
        if not b['msoc']['coherent']:
            m.log('phase_interrupted', phase=phase, reason='inconsistent-gauge', usable=False)
            return
        wakes = 0
        while io.now() < end_boot:
            if not m.battery()['msoc']['coherent']:
                # Rejected for measurement, but a readable battery may still
                # require a low-battery decision before the deadline.
                monitor.gate(night_deadline)
                m.log('phase_interrupted', phase=phase, reason='inconsistent-gauge', usable=False)
                return
            result = monitor.cycle(night_deadline, interval, idle_grace=30, wake_by=end_boot)
            m.log('wake_decision', phase=phase, result=result)
            if result == 'on-time':
                wakes += 1
                m.log('wakeup_irq', phase=phase, value=m.read('/sys/power/pm_wakeup_irq'))
                # Preserve a short passive settle time, not an inhibitor.
                io.pause(min(AWAKE_SECONDS, max(0, end_boot - io.now())))
                continue
            if (result == 'end-window-too-close' and end_boot < night_deadline
                    and end_boot - io.now() < MIN_LEAD):
                io.pause(max(0, end_boot - io.now()))
                break
            if result == 'deadline':
                m.log('phase_interrupted', phase=phase, reason=result, usable=False)
                m.log('campaign_end', reason='deadline')
                return
            m.log('phase_interrupted', phase=phase, reason=result, usable=False)
            if result == 'early':
                monitor.rescue(night_deadline)
            # Never keep measuring after entering the rescue.
            return
        if io.now() >= night_deadline:
            m.log('campaign_end', reason='deadline')
            return
        if wakes == 0:
            m.log('phase_interrupted', phase=phase, reason='no-confirmed-wake', usable=False)
            return
        b = m.snapshot(phase, 'end')
        screen_snapshot(m, phase, 'end')
        require_s6a_auto(m, 'end')
        if b['status'] != 'Discharging' or not b['msoc']['coherent']:
            m.log('phase_interrupted', phase=phase, reason='invalid-phase-end', usable=False)
            return
        if phase == 'preflight':
            result = m.run('/usr/bin/python3', '-B', '/var/tmp/lmi-storage-smoke-audio.py',
                           check=False)
            passed = result.returncode == 0 and 'UFS_SMOKE_1M_WRITE_FSYNC_READ_HASH_OK' in result.stdout
            m.log('post_wake_storage_check', passed=passed, code=result.returncode)
            if not passed:
                m.log('phase_interrupted', phase=phase, reason='storage-check-failed', usable=False)
                return
        m.log('phase_complete', phase=phase, wakes=wakes, planned_seconds=phase_seconds, battery=b)
    m.log('campaign_complete')


def main():
    if MODE not in ('fast', 'auto'):
        raise SystemExit('LMI_S6A_MODE must be fast or auto')
    # This adapter must not be enabled merely because rtc0 exists. Qualify the
    # actual alarmtimer RTC, wake capability and independent cable source first.
    if (os.environ.get('LMI_WAKE_TIMER_QUALIFIED') != '1' or
            not os.environ.get('LMI_CABLE_ONLINE') or not os.environ.get('LMI_RTC_WAKEUP')):
        raise SystemExit('experimental adapter not qualified; no actions taken')
    # A local campaign lock (not an RTC lock); other RTC applications
    # remain independent. Never unlink the inode while a peer may hold it.
    flags = os.O_RDWR | os.O_CREAT | os.O_CLOEXEC | os.O_NOFOLLOW
    fd = os.open('/run/lock/lmi-night-fast.lock', flags, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit('night campaign already running; no actions taken')
        run_qualified()
    finally:
        os.close(fd)


def run_qualified():
    m = load_observer()
    signal.signal(signal.SIGTERM, stop_signal)
    signal.signal(signal.SIGINT, stop_signal)
    ROOT.mkdir(mode=0o700)
    try:
        io = LinuxIO(m.log, qualified=True, online=os.environ['LMI_CABLE_ONLINE'],
                     rtc_wakeup=os.environ['LMI_RTC_WAKEUP'])
        monitor = Monitor(io, LOW)
        # Bind the wall-clock target once to a suspend-inclusive clock.
        target, remaining_seconds, phases = build_plan(datetime.datetime.now().astimezone())
        night_deadline = boottime() + remaining_seconds
        m.log('night_plan', target=target.isoformat(), phases=phases,
              deadline_boottime=night_deadline)
        state = monitor.gate(night_deadline)
        if state != 'ok':
            m.log('campaign_end', reason=state)
            return
        require_s6a_auto(m, 'start')
        run_phases(m, monitor, night_deadline, phases)
    except StopRequested as exc:
        m.log('process_stopped', signal=str(exc), monitoring_ended=True,
              pending_suspend_may_continue=True)
    except Exception as exc:
        m.log('campaign_end', reason='error-monitoring-ended', error=str(exc))


if __name__ == '__main__':
    main()
