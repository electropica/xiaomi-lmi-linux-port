"""Experimental, bounded RTC-backed safety monitoring. No action at import."""
import json
import os
from pathlib import Path
import subprocess
import time

MIN_LEAD = 12
POLL = 0.5
EARLY_TOLERANCE = 1.0
RESUME_GRACE = 10.0
RESCUE_INTERVAL = 300
MAX_EARLY = 3
CLOCK_BOOTTIME_ALARM = getattr(time, 'CLOCK_BOOTTIME_ALARM', 9)  # Linux UAPI


class StopRequested(BaseException):
    """Stop gracefully; never enter a new fallback after SIGINT/SIGTERM."""


class Hold(RuntimeError):
    """Unsafe to continue; restore normal system policy by doing nothing."""


class LinuxIO:
    """Candidate adapter; never writes sysfs or uses rtcwake/systemd-inhibit."""
    def __init__(self, log, *, qualified, online, rtc_wakeup,
                 rtc=Path('/sys/class/rtc/rtc0'),
                 battery=Path('/sys/class/power_supply/qcom-battery')):
        self.log = log
        self.rtc = Path(rtc)
        self.battery_path = Path(battery)
        self.online = Path(online) if online else None
        self.rtc_wakeup = Path(rtc_wakeup) if rtc_wakeup else None
        if not qualified or self.online is None or self.rtc_wakeup is None:
            raise Hold('real-adapter-not-qualified')

    @staticmethod
    def _read(path):
        return path.read_text().strip()

    @staticmethod
    def now():
        return time.clock_gettime(time.CLOCK_BOOTTIME)

    @staticmethod
    def pause(seconds):
        time.sleep(seconds)

    def battery(self):
        before = self._read(self.online)
        status = self._read(self.battery_path / 'status')
        cap = int(self._read(self.battery_path / 'capacity'))
        after = self._read(self.online)
        if before not in ('0', '1') or after not in ('0', '1') or not 0 <= cap <= 100:
            raise Hold('battery-unreadable')
        # A connection observed at either endpoint invalidates discharge even if
        # BAT status is delayed or disagrees.
        return before == '1' or after == '1', status, cap

    def _command(self, *args):
        return subprocess.run(args, text=True, capture_output=True, check=True, timeout=4).stdout

    def _login(self, method, *args):
        return json.loads(self._command(
            'busctl', '--system', '--json=short', 'call', 'org.freedesktop.login1',
            '/org/freedesktop/login1', 'org.freedesktop.login1.Manager', method, *args))

    def inhibited(self, operation):
        rows, = self._login('ListInhibitors')['data']
        if not isinstance(rows, list) or any(
                not isinstance(row, list) or len(row) != 6 or not isinstance(row[0], str)
                for row in rows):
            raise Hold('inhibitors-unreadable')
        # Delay locks are handled by logind during suspend; unknown modes fail closed.
        return any(operation in row[0].split(':') and row[3] != 'delay' for row in rows)

    def idle(self):
        panels = tuple(Path('/sys/class/drm').glob('card*-DSI-*/dpms'))
        if not panels or any(self._read(panel) != 'Off' for panel in panels):
            return False
        # IdleHint is a guardrail, not proof of no input or of a panel power rail.
        obj = json.loads(self._command(
            'busctl', '--system', '--json=short', 'get-property', 'org.freedesktop.login1',
            '/org/freedesktop/login1', 'org.freedesktop.login1.Manager', 'IdleHint'))
        if obj.get('type') != 'b' or type(obj.get('data')) is not bool:
            raise Hold('idle-hint-unreadable')
        return obj['data']

    def rtc_available(self):
        if self._read(self.rtc_wakeup) != 'enabled':
            raise Hold('rtc-wakeup-disabled-or-unknown')
        # Read only; never clear a stale value and never treat an error as free.
        int(self._read(self.rtc / 'since_epoch'))
        alarm = self._read(self.rtc / 'wakealarm')
        if alarm:
            int(alarm)
            raise Hold('rtc-already-used')
        return True

    def counter(self):
        return int(self._read(Path('/sys/power/suspend_stats/success')))

    def arm(self, target):
        fd = os.timerfd_create(CLOCK_BOOTTIME_ALARM, flags=os.TFD_CLOEXEC)
        try:
            os.timerfd_settime(fd, flags=os.TFD_TIMER_ABSTIME, initial=target)
            return fd
        except BaseException:
            os.close(fd)
            raise

    def verified(self, fd, target):
        left, repeat = os.timerfd_gettime(fd)
        return left >= 2 and repeat == 0 and abs(left - (target - self.now())) <= 1

    def release(self, fd):
        os.close(fd)  # Only this descriptor; never touches another alarm.

    def request_sleep(self):
        self._command('busctl', '--system', 'call', 'org.freedesktop.login1',
                      '/org/freedesktop/login1', 'org.freedesktop.login1.Manager',
                      'SuspendWithFlags', 't', '1')

    def request_poweroff(self):
        self._command('systemctl', '--check-inhibitors=yes', 'poweroff')


class Monitor:
    def __init__(self, io, threshold=10):
        self.io = io
        self.low = threshold

    def emit(self, event, **info):
        self.io.log(event, **info)

    def battery_state(self):
        try:
            plugged, status, cap = self.io.battery()
            if type(plugged) is not bool or type(cap) is not int or not 0 <= cap <= 100:
                raise Hold('battery-unreadable')
        except Exception as exc:
            self.emit('battery_unknown', error=str(exc))
            return 'battery-unreadable'
        self.emit('safety_battery', plugged=plugged, status=status, capacity=cap)
        if plugged or status in ('Charging', 'Full'):
            return 'cable-or-charging'
        if status != 'Discharging':
            return 'battery-status-unknown'
        return 'low' if cap <= self.low else 'ok'

    def gate(self, deadline):
        state = self.battery_state()
        if self.io.now() >= deadline:
            return 'deadline'
        if state != 'low':
            return state
        try:
            if self.io.inhibited('shutdown') or not self.io.idle():
                return 'low-shutdown-deferred'
            # Last check before transmitting: reconnection or unreadable data
            # aborts the request. A physical cable race cannot be made atomic.
            if (self.battery_state() != 'low' or self.io.inhibited('shutdown') or
                    not self.io.idle() or self.io.now() >= deadline):
                return 'low-shutdown-not-reconfirmed'
            self.emit('poweroff_requested', threshold=self.low)
            self.io.request_poweroff()
            self.emit('poweroff_request_accepted', completion_proven=False)
            return 'shutdown-requested'
        except Exception as exc:
            self.emit('poweroff_unconfirmed', error=str(exc))
            return 'shutdown-unconfirmed'

    def cycle(self, deadline, delay, *, idle_grace=0, wake_by=None):
        """One private wake and suspend. Non-normal outcomes never count as a measurement."""
        io = self.io
        fd = None
        try:
            state = self.gate(deadline)
            if state != 'ok':
                return state
            grace_end = min(deadline, io.now() + idle_grace,
                            deadline if wake_by is None else wake_by)
            while not io.idle():
                if io.inhibited('sleep'):
                    return 'sleep-inhibited'
                left = grace_end - io.now()
                if left <= 0:
                    return 'screen-or-use-active'
                self.emit('waiting_for_idle_without_inhibitor')
                io.pause(min(2, left))
                state = self.gate(deadline)
                if state != 'ok':
                    return state
            if io.inhibited('sleep'):
                return 'sleep-inhibited'
            if not io.rtc_available():
                return 'rtc-unavailable'
            target = min(deadline, io.now() + delay, deadline if wake_by is None else wake_by)
            if target - io.now() < MIN_LEAD:
                return 'end-window-too-close'
            before = io.counter()
            if type(before) is not int or before < 0:
                return 'suspend-counter-unknown'
            fd = io.arm(target)
            if not io.verified(fd, target):
                return 'alarm-not-verified'
            self.emit('wake_timer_verified', target_boottime=target,
                      scope='private-timer-not-hardware-proof')
            state = self.gate(deadline)
            if state != 'ok':
                return state
            while not io.idle():
                if io.inhibited('sleep'):
                    return 'sleep-no-longer-permitted'
                left = min(grace_end, target - MIN_LEAD / 2) - io.now()
                if left <= 0:
                    return 'sleep-no-longer-permitted'
                self.emit('waiting_for_idle_after_alarm')
                io.pause(min(POLL, left))
                state = self.gate(deadline)
                if state != 'ok':
                    return state
            if io.inhibited('sleep'):
                return 'sleep-no-longer-permitted'
            if not io.rtc_available() or not io.verified(fd, target):
                return 'alarm-not-verified'
            if target - io.now() < MIN_LEAD / 2:
                return 'alarm-too-close-for-sleep'
            self.emit('suspend_requested', target_boottime=target, before=before)
            accepted = False
            try:
                io.request_sleep()
                accepted = True
                self.emit('suspend_request_accepted', completion_proven=False)
            except Exception as exc:
                self.emit('suspend_request_outcome_unknown', error=str(exc))
            # The command is asynchronous. Do not send another command while
            # pending and retain our alarm through the planned wake. A matching
            # system-wide counter increment is observational, not attribution.
            probe_end = min(deadline, target + RESUME_GRACE)
            while True:
                try:
                    current = io.counter()
                    if type(current) is not int or current < before:
                        raise Hold('suspend-counter-reset-or-unknown')
                except Exception as exc:
                    self.emit('suspend_counter_unavailable', error=str(exc))
                    current = before
                    accepted = False
                if current > before:
                    woke_at = io.now()
                    self.emit('suspend_completion_observed', before=before, after=current,
                              woke_at=woke_at, cause='unknown')
                    state = self.gate(deadline)
                    if state != 'ok':
                        return state
                    if not accepted or current != before + 1 or woke_at > target + RESUME_GRACE:
                        return 'wake-doubtful'
                    return 'early' if woke_at < target - EARLY_TOLERANCE else 'on-time'
                left = probe_end - io.now()
                if left <= 0:
                    self.battery_state()  # do not request shutdown during unknown transition
                    return 'suspend-unconfirmed'
                io.pause(min(POLL, left))
        except Hold as exc:
            return str(exc)
        except Exception as exc:
            self.emit('monitor_io_error', error=str(exc))
            return 'monitor-io-error'
        finally:
            if fd is not None:
                io.release(fd)
                self.emit('private_timer_released')

    def rescue(self, deadline):
        self.emit('rescue_begin', deadline_boottime=deadline, interval=RESCUE_INTERVAL)
        early = 0
        while True:
            result = self.cycle(deadline, RESCUE_INTERVAL, idle_grace=90)
            self.emit('rescue_decision', result=result, consecutive_early=early)
            if result == 'on-time':
                early = 0
            elif result == 'early':
                early += 1
                if early >= MAX_EARLY:
                    result = 'repeated-early-wakes'
                    break
            else:
                break
        self.emit('rescue_end', reason=result, can_monitor_in_suspend=False,
                  policy='no-held-inhibitor; no-forced-suspension')
        return result
