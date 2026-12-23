"""No hardware, clock, shell, RTC, suspend, shutdown or on-device observer."""
import ast
import datetime
import errno
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import sleep_rescue as sr


class Rig:
    def __init__(self):
        self.t = 0.0
        self.actions = []
        self.moves = []  # sleep outcomes (delay until transition, early offset, increment)
        self.n = 11
        self.wake = None
        self.private = {}
        self.foreign_alarm = False
        self.rtc = True
        self.good_verify = True
        self.fail_arm = False
        self.fail_counter = False
        self.screen_idle = True
        self.sleep_block = False
        self.shutdown_block = False
        self.bad_shutdown = False
        self.readings = []
        self.default = (False, 'Discharging', 67)
        self.commands = []

    def log(self, name, **details):
        self.actions.append((name, details))

    def now(self):
        return self.t

    def pause(self, amount):
        if amount < 0:
            raise AssertionError('negative pause')
        self.t += amount

    def battery(self):
        reading = self.readings.pop(0) if self.readings else self.default
        if isinstance(reading, Exception):
            raise reading
        return reading

    def idle(self):
        return self.screen_idle

    def inhibited(self, operation):
        return self.sleep_block if operation == 'sleep' else self.shutdown_block

    def rtc_available(self):
        if self.foreign_alarm:
            raise sr.Hold('rtc-already-used')
        return self.rtc

    def counter(self):
        if self.fail_counter:
            raise ValueError('bad counter')
        if self.wake and self.t >= self.wake[0]:
            self.n += self.wake[1]
            self.wake = None
        return self.n

    def arm(self, target):
        if self.fail_arm:
            raise OSError(errno.EINVAL, 'unarmed')
        if self.private:
            raise AssertionError('two alarms from one monitor')
        self.private[12] = target
        self.log('arm', target=target)
        return 12

    def verified(self, fd, target):
        return self.good_verify and self.private[fd] == target and target > self.t

    def release(self, fd):
        del self.private[fd]

    def request_sleep(self):
        self.commands.append('suspend')
        if self.moves:
            step = self.moves.pop(0)
            if isinstance(step, BaseException):
                raise step
            if step is None:
                return
            after, increment = step
            self.wake = (self.t + after, increment)
        else:
            self.wake = (self.private[12], 1)

    def request_poweroff(self):
        self.commands.append('poweroff')
        if self.bad_shutdown:
            raise TimeoutError('no acknowledgement')


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.f = Rig()
        self.m = sr.Monitor(self.f)

    def tearDown(self):
        self.assertFalse(self.f.private, 'private alarm leaked')

    def test_on_time_confirmed_by_counter_not_command(self):
        self.assertEqual(self.m.cycle(100, 30), 'on-time')
        self.assertEqual(self.f.now(), 30)
        self.assertEqual(self.f.n, 12)

    def test_resume_delayed_slightly_after_alarm(self):
        self.f.moves = [(33.1, 1)]
        self.assertEqual(self.m.cycle(100, 30), 'on-time')

    def test_resume_far_after_alarm_is_not_accepted(self):
        self.f.moves = [(41, 1)]
        self.assertEqual(self.m.cycle(100, 30), 'suspend-unconfirmed')

    def test_screen_wakes_during_alarm_setup_then_turns_off(self):
        with patch.object(self.f, 'idle', side_effect=[True, False, False, True]):
            self.assertEqual(self.m.cycle(100, 30, idle_grace=10), 'on-time')
        self.assertIn('suspend', self.f.commands)
        self.assertTrue(any(x[0] == 'waiting_for_idle_after_alarm' for x in self.f.actions))

    def test_screen_stays_on_after_alarm_setup_stops_safely(self):
        with patch.object(self.f, 'idle', side_effect=[True] + [False] * 30):
            self.assertEqual(self.m.cycle(100, 30, idle_grace=2), 'sleep-no-longer-permitted')
        self.assertEqual(self.f.commands, [])

    def test_idle_settles_after_one_minute(self):
        self.f.idle = lambda: self.f.t >= 60
        self.assertEqual(self.m.cycle(200, 30, idle_grace=90), 'on-time')
        self.assertEqual(self.f.commands, ['suspend'])

    def test_idle_never_settles_stops_without_suspend(self):
        self.f.idle = lambda: False
        self.assertEqual(self.m.cycle(200, 30, idle_grace=90), 'screen-or-use-active')
        self.assertEqual(self.f.commands, [])

    def test_early_then_rescue_rearms_and_resuspends(self):
        self.f.moves = [(20, 1)]
        self.assertEqual(self.m.cycle(800, 120), 'early')
        self.assertIn(self.m.rescue(800), ('deadline', 'end-window-too-close'))
        self.assertEqual([x[1]['target'] for x in self.f.actions if x[0] == 'arm'], [120,320,620,800])
        self.assertEqual(self.f.commands, ['suspend']*4)
        self.assertLessEqual(self.f.now(), 800)

    def test_low_at_first_resume_requests_poweroff(self):
        self.f.readings = [self.f.default, self.f.default, (False,'Discharging',10),
                           (False,'Discharging',10)]
        self.assertEqual(self.m.cycle(100,30), 'shutdown-requested')
        self.assertEqual(self.f.commands, ['suspend','poweroff'])

    def test_low_at_start_never_arms(self):
        self.f.default = (False,'Discharging',9)
        self.assertEqual(self.m.rescue(800), 'shutdown-requested')
        self.assertEqual(self.f.commands, ['poweroff'])
        self.assertFalse(any(row[0]=='arm' for row in self.f.actions))

    def test_low_still_checked_if_rtc_absent(self):
        self.f.rtc = False
        self.f.default = (False,'Discharging',10)
        self.assertEqual(self.m.cycle(100,30), 'shutdown-requested')

    def test_low_and_poweroff_block(self):
        self.f.default = (False,'Discharging',9)
        self.f.shutdown_block = True
        self.assertEqual(self.m.cycle(100,30), 'low-shutdown-deferred')
        self.assertFalse(self.f.commands)

    def test_low_and_screen_active_no_shutdown(self):
        self.f.default = (False,'Discharging',10)
        self.f.screen_idle = False
        self.assertEqual(self.m.cycle(100,30), 'low-shutdown-deferred')
        self.assertFalse(self.f.commands)

    def test_low_then_cable_before_shutdown(self):
        self.f.readings = [(False,'Discharging',10), (True,'Discharging',10)]
        self.assertEqual(self.m.cycle(100,30), 'low-shutdown-not-reconfirmed')
        self.assertFalse(self.f.commands)

    def test_shutdown_timeout_no_retry(self):
        self.f.default = (False,'Discharging',10)
        self.f.bad_shutdown = True
        self.assertEqual(self.m.rescue(100), 'shutdown-unconfirmed')
        self.assertEqual(self.f.commands, ['poweroff'])

    def test_bad_or_out_of_range_battery_never_arms(self):
        for reading in (ValueError('bad'), (False,'Discharging',101), (False,'Discharging',True)):
            with self.subTest(reading=reading):
                self.f.readings = [reading]
                self.assertEqual(self.m.cycle(100,30), 'battery-unreadable')
        self.assertFalse(self.f.commands)

    def test_cable_tick_with_stale_status(self):
        self.f.readings = [self.f.default, self.f.default, (True,'Discharging',8)]
        self.assertEqual(self.m.cycle(100,30), 'cable-or-charging')
        self.assertEqual(self.f.commands, ['suspend'])

    def test_replug_before_sleep(self):
        self.f.readings = [self.f.default, (True,'Discharging',60)]
        self.assertEqual(self.m.rescue(100), 'cable-or-charging')
        self.assertFalse(self.f.commands)

    def test_unknown_status(self):
        self.f.default = (False, 'Unknown', 8)
        self.assertEqual(self.m.rescue(100), 'battery-status-unknown')

    def test_rtc_absent(self):
        self.f.rtc = False
        self.assertEqual(self.m.rescue(100), 'rtc-unavailable')
        self.assertFalse(self.f.commands)

    def test_foreign_rtc_untouched(self):
        self.f.foreign_alarm = True
        self.assertEqual(self.m.rescue(100), 'rtc-already-used')
        self.assertTrue(self.f.foreign_alarm)
        self.assertFalse(self.f.commands)

    def test_foreign_rtc_appears_after_arm(self):
        def late(_fd,_target):
            self.f.foreign_alarm = True
            return True
        self.f.verified = late
        self.assertEqual(self.m.rescue(100), 'rtc-already-used')
        self.assertTrue(self.f.foreign_alarm)
        self.assertFalse(self.f.commands)

    def test_arm_error(self):
        self.f.fail_arm = True
        self.assertEqual(self.m.rescue(100), 'monitor-io-error')
        self.assertFalse(self.f.commands)

    def test_arm_readback_wrong(self):
        self.f.good_verify = False
        self.assertEqual(self.m.rescue(100), 'alarm-not-verified')
        self.assertFalse(self.f.commands)

    def test_sleep_unconfirmed_no_second_request(self):
        self.f.moves = [None]
        self.assertEqual(self.m.rescue(800), 'suspend-unconfirmed')
        self.assertEqual(self.f.now(), 310)
        self.assertEqual(self.f.commands, ['suspend'])

    def test_sleep_timeout_but_counter_later_advances(self):
        def asleep_then_timeout():
            self.f.commands.append('suspend')
            self.f.wake = (25,1)
            raise TimeoutError('lost acknowledgement')
        self.f.request_sleep = asleep_then_timeout
        self.assertEqual(self.m.rescue(800), 'wake-doubtful')
        self.assertEqual(self.f.commands,['suspend'])

    def test_missing_counter_before_suspend(self):
        self.f.fail_counter = True
        self.assertEqual(self.m.rescue(100), 'monitor-io-error')
        self.assertFalse(self.f.commands)

    def test_other_inhibitor(self):
        self.f.sleep_block = True
        self.assertEqual(self.m.rescue(100), 'sleep-inhibited')
        self.assertFalse(self.f.commands)

    def test_inhibitor_raised_after_arm(self):
        def after_arm(_fd,_target):
            self.f.sleep_block = True
            return True
        self.f.verified = after_arm
        self.assertEqual(self.m.rescue(100), 'sleep-no-longer-permitted')
        self.assertFalse(self.f.commands)

    def test_active_screen_only_passive_bounded_wait(self):
        self.f.screen_idle = False
        self.assertEqual(self.m.rescue(800), 'screen-or-use-active')
        self.assertEqual(self.f.now(), 90)
        self.assertFalse(self.f.commands)

    def test_screen_settles_without_inhibitor(self):
        self.f.idle = lambda: self.f.t >= 4
        self.assertEqual(self.m.cycle(100,30,idle_grace=30), 'on-time')
        self.assertEqual(self.f.now(), 34)

    def test_repeated_early_wakes_stop_at_three(self):
        self.f.moves = [(2,1)]*4
        self.assertEqual(self.m.rescue(800), 'repeated-early-wakes')
        self.assertEqual(self.f.commands, ['suspend']*3)

    def test_deadline_no_shutdown_or_later_alarm(self):
        self.assertEqual(self.m.cycle(20,300), 'deadline')
        self.assertEqual(self.f.now(), 20)
        self.f.default = (False,'Discharging',5)
        self.assertEqual(self.m.gate(20), 'deadline')
        self.assertEqual(self.f.commands, ['suspend'])

    def test_near_deadline_once_no_busy_loop(self):
        self.assertEqual(self.m.rescue(11), 'end-window-too-close')
        self.assertFalse(self.f.commands)

    def test_cancellation_releases_only_private_alarm(self):
        self.f.moves = [sr.StopRequested('SIGTERM')]
        with self.assertRaises(sr.StopRequested):
            self.m.rescue(500)
        self.assertEqual(self.f.commands,['suspend'])
        self.assertTrue(any(x[0]=='private_timer_released' for x in self.f.actions))

    def test_cancellation_before_arm(self):
        def stop():
            raise sr.StopRequested('SIGINT')
        self.f.battery = stop
        with self.assertRaises(sr.StopRequested):
            self.m.rescue(500)
        self.assertFalse(self.f.commands)


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.io=sr.LinuxIO(lambda *_,**__: None, qualified=True, online='/fake/online',
                           rtc_wakeup='/fake/wakeup', rtc='/fake/rtc',battery='/fake/battery')

    def test_real_adapter_defaults_closed(self):
        with self.assertRaises(sr.Hold):
            sr.LinuxIO(None, qualified=False, online='/fake',rtc_wakeup='/fake')

    def test_replug_between_status_reads(self):
        with patch.object(self.io,'_read',side_effect=['0','Discharging','10','1']):
            self.assertEqual(self.io.battery(), (True,'Discharging',10))

    def test_rtc_absence_not_empty_alarm(self):
        with patch.object(self.io,'_read',side_effect=FileNotFoundError):
            with self.assertRaises(FileNotFoundError):
                self.io.rtc_available()

    def test_foreign_rtc_never_writes(self):
        with patch.object(self.io,'_read',side_effect=['enabled','12345','23456']):
            with self.assertRaisesRegex(sr.Hold,'rtc-already-used'):
                self.io.rtc_available()

    def test_inhibitors_cover_root_weak_and_delay(self):
        for kind in ('block','block-weak','unknown'):
            with patch.object(self.io,'_login',return_value={'data':[[['shutdown:sleep','x','why',kind,0,9]]]}):
                self.assertTrue(self.io.inhibited('sleep'))
                self.assertTrue(self.io.inhibited('shutdown'))
        with patch.object(self.io,'_login',return_value={'data':[[['sleep','x','why','delay',0,9]]]}):
            self.assertFalse(self.io.inhibited('sleep'))

    def test_commands_inhibitor_checks_never_ignored(self):
        with patch.object(self.io,'_command') as cmd:
            self.io.request_sleep()
            self.io.request_poweroff()
            self.assertEqual([x.args for x in cmd.call_args_list],
                [('busctl','--system','call','org.freedesktop.login1',
                  '/org/freedesktop/login1','org.freedesktop.login1.Manager',
                  'SuspendWithFlags','t','1'),
                 ('systemctl','--check-inhibitors=yes','poweroff')])

    def test_timerfd_interface_fake_only(self):
        fake=SimpleNamespace(TFD_CLOEXEC=32768,TFD_TIMER_ABSTIME=1)
        events=[]
        fake.timerfd_create=lambda *a,**kw: (events.append(('create',a,kw)) or 41)
        fake.timerfd_settime=lambda *a,**kw: events.append(('settime',a,kw))
        fake.timerfd_gettime=lambda _: (30,0)
        fake.close=lambda fd: events.append(('close',fd))
        with patch.object(sr,'os',fake), patch.object(self.io,'now',return_value=10):
            fd=self.io.arm(40)
            self.assertTrue(self.io.verified(fd,40))
            self.io.release(fd)
        self.assertEqual(events,[('create',(sr.CLOCK_BOOTTIME_ALARM,),{'flags':32768}),
                                  ('settime',(41,),{'flags':1,'initial':40}),('close',41)])


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        # Extract functions, not the module body; no launcher/observer imported.
        tree=ast.parse(Path(__file__).with_name('night-fast-20261217.py').read_text())
        selected={'run_phases','build_plan'}
        tree.body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in selected]
        self.f=Rig()
        self.monitor=sr.Monitor(self.f)
        self.ns=dict(MIN_LEAD=sr.MIN_LEAD, AWAKE_SECONDS=10,
                     STOP_HOUR=6, PHASE_SECONDS=7200, MODE='fast',
                     datetime=datetime, screen_snapshot=lambda *a: None, require_s6a_auto=lambda *a: None)
        exec(compile(tree,'<functions-only>','exec'),self.ns)
        self.observer=SimpleNamespace(log=self.f.log,read=lambda _: 'synthetic',
            battery=lambda : {'msoc': {'coherent': True}},
            snapshot=lambda *_:{'status':'Discharging','msoc':{'coherent':True}})

    def test_original_schedule_three_examples(self):
        for hour,expected in [(16,14),(22,8),(23,7)]:
            now=datetime.datetime(2026,12,17,hour,tzinfo=datetime.timezone.utc)
            target,secs,phases=self.ns['build_plan'](now)
            self.assertEqual((target.hour,secs),(6,expected*3600))
            self.assertEqual(sum(row[2] for row in phases),secs)

    def test_phase_interrupted_not_continued_after_early(self):
        self.f.moves=[(20,1), (2,1), (2,1), (2,1)]
        self.ns['run_phases'](self.observer,self.monitor,800,[('s6a_fast',120,400),('later',120,300)])
        events=[k for k,_ in self.f.actions]
        self.assertIn('phase_interrupted',events)
        self.assertIn('rescue_begin',events)
        self.assertLess(events.index('phase_interrupted'),events.index('rescue_begin'))
        self.assertNotIn('phase_complete',events)
        phase=next(v for k,v in self.f.actions if k=='phase_interrupted')
        self.assertEqual(phase,dict(phase='s6a_fast',reason='early',usable=False))

    def test_unconfirmed_phase_not_resubmitted(self):
        self.f.moves=[None]
        self.ns['run_phases'](self.observer,self.monitor,800,[('s6a_fast',120,400)])
        events=[k for k,_ in self.f.actions]
        self.assertIn('phase_interrupted',events)
        self.assertNotIn('rescue_begin',events)
        self.assertEqual(self.f.commands,['suspend'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
