"""Supervisor recovery regression suite: simulated devices, clock and processes."""
import copy
import importlib.util
import signal
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('trial', Path(__file__).with_name(
    'trial-front-snapshot-EXPERIMENTAL.py'))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)


class Interrupted(BaseException):
    """Abrupt interruption; bypass application-level exception handlers."""


class Backend:
    def __init__(self):
        self.moves = []
        self.saved = {}
        self.writes = []
        self.events = []
        self.calls = []
        self.physical = 'bottom'
        self.driver = t.STOPPED
        self.hall = 'fresh'
        self.driver_contract = True
        self.containment = True
        self.scope = True
        self.clock = 10.0
        self.generation = 0
        self.move_hook = {}
        self.persist_hook = None
        self.enable_error = None

    def enable(self):
        self.calls.append('enable')
        if self.enable_error:
            raise self.enable_error

    def disable(self): self.calls.append('disable')
    def driver_quiescence_supported(self): return self.driver_contract
    def hall_max_age(self): return None if self.hall == 'no-contract' else 0.1
    def client_scope_supported(self): return self.containment
    def client_scope_empty(self, app): self.calls.append('client-scope'); return self.scope
    def now(self): return self.clock
    def read_driver_state(self): self.calls.append('driver'); return self.driver

    def read_hall_sample(self):
        self.calls.append('hall')
        self.clock += 0.01
        self.generation += 1
        if self.hall == 'io-error': raise OSError('fake Hall fault')
        if self.hall == 'unavailable': return None
        if self.hall == 'stale': return t.HallSample(self.generation, self.clock - 10, 'bottom')
        if self.hall == 'too-old-at-use':
            g = self.generation
            taken = self.clock
            self.clock += 0.1
            return t.HallSample(g, taken, self.physical)
        if self.hall == 'duplicate': return t.HallSample(5, self.clock, 'top')
        if self.hall == 'future': return t.HallSample(self.generation, self.clock + 10, 'top')
        if self.hall == 'disagree':
            return t.HallSample(self.generation, self.clock, ('top' if self.generation % 2 else 'bottom'))
        return t.HallSample(self.generation, self.clock, self.physical)

    def persist(self, s):
        if self.persist_hook: self.persist_hook(s)
        self.saved = copy.deepcopy(s)
        self.writes.append(self.saved)

    def log(self, e): self.events.append(dict(e))

    def deliver(self, d):
        self.moves.append(d)
        self.physical = 'top' if d == 'up' else 'bottom'

    def move(self, d):
        self.calls.append('request-' + d)
        if d in self.move_hook: self.move_hook[d](d)
        else: self.deliver(d)


class Client:
    pid = 123456

    def __init__(self, actions=(0,)):
        self.returncode = None
        self.actions = iter(actions)
        self.waits = []

    def communicate(self, timeout):
        self.waits.append(timeout)
        a = next(self.actions)
        if a == 'timeout': raise t.subprocess.TimeoutExpired('fake', timeout)
        if isinstance(a, BaseException): raise a
        self.returncode = a
        return '', ''


def pending(phase='not-started'):
    s = t.initial_state()
    s.update(phase='extending',up_attempted=True,up_command_transmitted=True,
             needs_retract=True,client_phase=phase)
    return s


def interrupt(_):
    raise Interrupted('simulated abrupt interruption')


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.b = Backend()
        self.s = t.initial_state()
        self.signals = []
        kill = patch.object(t.os, 'killpg', side_effect=lambda pid, sig: self.signals.append(sig))
        kill.start()
        self.addCleanup(kill.stop)

    def cycle(self, app):
        with patch.object(t.subprocess, 'Popen', return_value=app):
            t.cycle(self.b, self.s)

    def reload(self): return copy.deepcopy(self.b.saved)

    def block(self, state, pattern):
        with self.assertRaisesRegex(RuntimeError, pattern):
            t.recovery(self.b, state)
        self.assertTrue(state['needs_retract'])

    def test_normal_close_and_journal_order(self):
        app = Client()
        self.cycle(app)
        self.assertEqual(self.b.moves, ['up','down'])
        self.assertEqual(app.waits, [45])
        self.assertEqual(self.signals, [])
        self.assertFalse(self.s['needs_retract'])
        self.assertTrue(self.s['success'])
        self.assertEqual((self.s['driver_state'],self.s['position_estimate']),('stopped','bottom'))
        self.assertEqual(self.s['client_phase'], 'finished')
        self.assertEqual(self.s['wrapper_returncode'], 0)
        self.assertTrue(self.s['client_finished'])
        for d in ('up','down'):
            writes = [w for w in self.b.writes if w[d+'_attempted']]
            self.assertIsNone(writes[0][d+'_command_transmitted'])
            self.assertEqual(writes[0]['position_estimate'], t.UNKNOWN)
            self.assertTrue(writes[1][d+'_command_transmitted'])
        self.assertEqual(self.b.calls.count('hall'),18)
        t.check_previous_state(self.s)

    def test_timeout_term_kill_confirmed_scope_not_capture_success(self):
        self.cycle(Client(('timeout','timeout',-9)))
        self.assertEqual(self.signals, [signal.SIGTERM,signal.SIGKILL])
        self.assertEqual(self.b.moves, ['up','down'])
        self.assertFalse(self.s['success'])
        self.assertTrue(self.s['client_finished'])
        self.assertFalse(self.s['needs_retract'])

    def test_client_error_then_single_confirmed_recovery(self):
        with self.assertRaisesRegex(RuntimeError,'Snapshot exited with error'):
            self.cycle(Client((1,)))
        state=self.reload()
        t.recovery(self.b,state)
        self.assertEqual(self.b.moves,['up','down'])
        self.assertTrue(state['recovery_attempted'])
        self.assertFalse(state['success'])
        t.recovery(self.b,self.reload())
        self.assertEqual(self.b.moves,['up','down'])

    def test_pid_wrapper_exit_but_surviving_client(self):
        self.b.scope = False
        with self.assertRaisesRegex(RuntimeError,'not confirmed empty'): self.cycle(Client())
        state=self.reload()
        self.assertEqual(state['wrapper_returncode'],0)
        self.assertIs(state['client_finished'],False)
        self.block(state,'End of client not confirmed')
        self.assertEqual(self.b.moves,['up'])
        self.assertEqual(state['position_estimate'],t.UNKNOWN)

    def test_scope_unknown_never_treated_as_finished(self):
        self.b.scope = None
        with self.assertRaisesRegex(RuntimeError,'not confirmed empty'): self.cycle(Client())
        state=self.reload()
        self.assertIsNone(state['client_finished'])
        self.block(state,'End of client not confirmed')
        self.assertEqual(self.b.moves,['up'])

    def test_client_still_unverified_after_final_timeout(self):
        with self.assertRaises(t.subprocess.TimeoutExpired):
            self.cycle(Client(('timeout','timeout','timeout')))
        s=self.reload()
        self.assertEqual(s['client_phase'],'launched')
        self.block(s,'End of client not confirmed')
        self.assertEqual(self.b.moves,['up'])

    def test_revalidates_position_after_application_wait(self):
        class ClosingClient(Client):
            def communicate(inner, timeout):
                self.b.hall='stale'
                return super().communicate(timeout)
        with self.assertRaisesRegex(RuntimeError,'top position not established'):
            self.cycle(ClosingClient())
        s=self.reload()
        self.assertTrue(s['client_finished'])
        self.assertEqual(s['position_estimate'],t.UNKNOWN)
        self.block(s,'fresh position not established')
        self.assertEqual(self.b.moves,['up'])

    def test_incomplete_client_evidence_does_not_authorize_recovery(self):
        self.b.physical='top'
        for phase in ('launch-pending','launched','wrapper-exited','finished'):
            with self.subTest(phase=phase):
                s=pending(phase)
                self.block(s,'End of client not confirmed')
        self.assertNotIn('enable', self.b.calls)
        self.assertEqual(self.b.moves,[])

    def test_interruption_during_client_wait(self):
        with self.assertRaises(Interrupted): self.cycle(Client((Interrupted(),)))
        s=self.reload()
        self.assertEqual(s['client_phase'],'launched')
        self.block(s,'End of client not confirmed')
        self.assertEqual(self.b.moves,['up'])

    def test_interruption_while_launching(self):
        with patch.object(t.subprocess,'Popen',side_effect=Interrupted()):
            with self.assertRaises(Interrupted): t.cycle(self.b,self.s)
        s=self.reload()
        self.assertEqual(s['client_phase'],'launch-pending')
        self.block(s,'End of client not confirmed')
        self.assertEqual(self.b.moves,['up'])

    def test_spawn_error_does_not_prove_scope_empty(self):
        with patch.object(t.subprocess,'Popen',side_effect=OSError('fake spawn error')):
            with self.assertRaises(OSError): t.cycle(self.b,self.s)
        self.block(self.reload(),'End of client not confirmed')
        self.assertEqual(self.b.moves,['up'])

    def test_interrupt_before_up_delivery_fresh_bottom_no_down(self):
        self.b.move_hook['up']=interrupt
        with self.assertRaises(Interrupted): self.cycle(Client())
        s=self.reload()
        self.assertTrue(s['up_attempted'])
        self.assertIsNone(s['up_command_transmitted'])
        self.assertEqual(self.b.moves,[])
        t.recovery(self.b,s)
        self.assertEqual(s['phase'],'already-bottom')
        self.assertFalse(s['needs_retract'])
        self.assertIsNone(s['up_command_transmitted'])
        self.assertEqual(self.b.moves,[])

    def test_interrupt_after_up_delivery_and_ack_loss_one_down_only(self):
        def delivered(d):
            self.b.deliver(d)
            interrupt(d)
        self.b.move_hook['up']=delivered
        with self.assertRaises(Interrupted): self.cycle(Client())
        state=self.reload()
        self.assertTrue(state['up_attempted'])
        self.assertIsNone(state['up_command_transmitted'])
        self.assertEqual(self.b.moves,['up'])
        t.recovery(self.b,state)
        t.recovery(self.b,self.reload())
        self.assertEqual(self.b.moves,['up','down'])
        self.assertIsNone(state['up_command_transmitted'])
        self.assertTrue(state['down_command_transmitted'])

    def test_interrupt_after_ack_before_stop_observation(self):
        def boom():
            if self.b.moves==['up']: raise Interrupted()
            return t.STOPPED
        with patch.object(self.b,'read_driver_state',side_effect=boom):
            with self.assertRaises(Interrupted): self.cycle(Client())
        state=self.reload()
        self.assertTrue(state['up_command_transmitted'])
        self.assertEqual(state['driver_state'], t.UNKNOWN)
        self.assertEqual(state['position_estimate'], t.UNKNOWN)
        t.recovery(self.b,state)
        self.assertEqual(self.b.moves,['up','down'])

    def test_down_interrupt_before_delivery_no_retry(self):
        self.b.move_hook['down']=interrupt
        with self.assertRaises(Interrupted): self.cycle(Client())
        s=self.reload()
        self.assertTrue(s['down_attempted'])
        self.assertIsNone(s['down_command_transmitted'])
        self.block(s,'No automatic retry')
        self.assertEqual(self.b.moves,['up'])
        with self.assertRaisesRegex(RuntimeError,'Previous journal not settled'):
            t.check_previous_state(s)

    def test_down_ioctl_error_no_retry_even_when_delivery_unknown(self):
        def ioerror(d):
            self.b.deliver(d)
            raise OSError('fake late driver error')
        self.b.move_hook['down']=ioerror
        with self.assertRaises(OSError): self.cycle(Client())
        s=self.reload()
        self.assertTrue(s['down_attempted'])
        self.assertIsNone(s['down_command_transmitted'])
        self.block(s,'No automatic retry')
        self.assertEqual(self.b.moves,['up','down'])

    def test_recovery_down_interrupt_after_delivery_no_retry(self):
        self.b.physical='top'
        def delivered(d):
            self.b.deliver(d)
            interrupt(d)
        self.b.move_hook['down']=delivered
        with self.assertRaises(Interrupted): t.recovery(self.b,pending())
        s=self.reload()
        self.assertIsNone(s['down_command_transmitted'])
        self.assertEqual(s['position_estimate'],t.UNKNOWN)
        self.block(s,'No automatic retry')
        self.assertEqual(self.b.moves,['down'])

    def test_freshness_rechecked_after_slow_intent_write(self):
        def write(s):
            if s['down_attempted']:
                self.b.hall='stale'
        self.b.persist_hook=write
        with self.assertRaisesRegex(RuntimeError,'Position changed or expired'):
            self.cycle(Client())
        s=self.reload()
        self.assertTrue(s['down_attempted'])
        self.assertIs(s['down_command_transmitted'],False)
        self.assertEqual(s['position_estimate'],t.UNKNOWN)
        self.assertNotIn('request-down',self.b.calls)
        self.b.hall='fresh'
        self.block(s,'No automatic retry')
        self.assertEqual(self.b.moves,['up'])

    def test_failed_intent_persistence_prevents_delivery(self):
        def write(s):
            if s['up_attempted']: raise OSError('fake disk failure')
        self.b.persist_hook=write
        with self.assertRaises(OSError): self.cycle(Client())
        self.assertNotIn('request-up',self.b.calls)
        self.assertEqual(self.b.moves,[])

    def test_actual_journal_file_syncs_before_rename_and_directory_after(self):
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)
            real=t.Real.__new__(t.Real)
            calls=[]
            replace=t.os.replace
            with patch.object(t,'ROOT',out), \
                 patch.object(t.os,'fsync',side_effect=lambda fd: calls.append('fsync')), \
                 patch.object(t.os,'replace',side_effect=lambda a,b: (calls.append('replace'),replace(a,b))):
                real.persist(self.s)
            self.assertEqual(calls,['fsync','replace','fsync'])
            self.assertEqual(t.json.loads((out/'state.json').read_text()),self.s)

    def test_missing_hall_contract_even_with_stopped_driver(self):
        self.b.hall='no-contract'
        s=pending()
        self.block(s,'Hall acquisition freshness contract missing')
        self.assertEqual(s['driver_state'],t.UNKNOWN)
        self.assertNotIn('enable', self.b.calls)
        self.assertEqual(self.b.moves,[])

    def test_bare_stop_without_driver_contract_is_not_enough(self):
        self.b.driver_contract=False
        self.block(pending(),'Driver quiescence contract missing')
        self.assertEqual(self.b.moves,[])

    def test_client_containment_unsupported_blocks_extension(self):
        self.b.containment=False
        with self.assertRaisesRegex(RuntimeError,'Client containment contract missing'):
            self.cycle(Client())
        self.assertEqual(self.b.moves,[])

    def test_hall_activation_error(self):
        self.b.enable_error=OSError('fake enable failure')
        s=pending()
        self.block(s,'Hall unavailable')
        self.assertEqual(s['position_estimate'],t.UNKNOWN)
        self.assertEqual(self.b.moves,[])

    def test_stopped_driver_never_substitutes_for_hall(self):
        for kind in ('unavailable','io-error','stale','too-old-at-use','duplicate','future','disagree','unknown-position'):
            with self.subTest(kind=kind):
                self.b=Backend();self.b.hall=kind
                if kind=='unknown-position':self.b.physical='between'
                s=pending()
                self.block(s,'fresh position not established')
                self.assertEqual(s['driver_state'],t.STOPPED)
                self.assertEqual(s['position_estimate'],t.UNKNOWN)
                self.assertEqual(self.b.moves,[])

    def test_moving_before_hall_no_down(self):
        self.b.driver=t.NOT_STOPPED
        self.b.physical='top'
        s=pending()
        self.block(s,'fresh position not established')
        self.assertEqual(s['driver_state'],t.NOT_STOPPED)
        self.assertEqual(s['position_estimate'],t.UNKNOWN)
        self.assertNotIn('hall',self.b.calls)
        self.assertEqual(self.b.moves,[])

    def test_moving_or_unreadable_after_hall_invalidates_estimate(self):
        for state in (t.NOT_STOPPED,t.UNKNOWN):
            with self.subTest(state=state):
                self.b=Backend();self.b.physical='top'
                s=pending()
                with patch.object(self.b,'read_driver_state',side_effect=[t.STOPPED,state]):
                    self.block(s,'fresh position not established')
                self.assertEqual(s['driver_state'], state)
                self.assertEqual(s['position_estimate'],t.UNKNOWN)
                self.assertEqual(self.b.moves,[])

    def test_retraction_observation_unknown_leaves_latch(self):
        self.b.physical='top'
        def delivered(d):
            self.b.deliver(d)
            self.b.hall='stale'
        self.b.move_hook['down']=delivered
        s=pending()
        self.block(s,'bottom position not established')
        self.assertTrue(s['down_command_transmitted'])
        self.assertEqual(s['position_estimate'],t.UNKNOWN)
        self.block(self.reload(),'No automatic retry')
        self.assertEqual(self.b.moves,['down'])

    def test_recovery_block_consumes_attempt_even_when_hall_returns(self):
        self.b.physical='top';self.b.hall='unavailable'
        self.block(pending(),'fresh position not established')
        self.b.hall='fresh'
        self.block(self.reload(),'No automatic retry')
        self.assertEqual(self.b.moves,[])

    def test_legacy_or_corrupt_journal_never_arms(self):
        legacy={'up_attempted':True,'needs_retract':True,'down_attempted':False}
        malformed=pending();malformed.pop('up_command_transmitted')
        conflict=pending();conflict.update(down_attempted=False,down_command_transmitted=True)
        for state in (legacy, malformed, conflict, ['not a mapping']):
            with self.subTest(state=state):
                with self.assertRaisesRegex(RuntimeError,'Unrecognized journal'):
                    t.recovery(self.b,state)
                with self.assertRaisesRegex(RuntimeError,'Previous journal not settled'):
                    t.check_previous_state(state)
        self.assertEqual(self.b.moves,[])

    def test_real_backend_unqualified_and_never_opens_devices(self):
        b=t.Real.__new__(t.Real)
        b.hall=b.motor=b.base=None
        with patch.object(b,'persist'), patch.object(b,'enable') as enable, \
             patch.object(t.os,'open') as op, patch.object(b,'move') as move:
            with self.assertRaisesRegex(RuntimeError,'Hall acquisition freshness contract missing'):
                t.cycle(b,t.initial_state())
            with self.assertRaisesRegex(RuntimeError,'Hall acquisition freshness contract missing'):
                t.recovery(b,pending())
        enable.assert_not_called();op.assert_not_called();move.assert_not_called()

    def test_journal_no_state_read_null_and_stop_read_boolean(self):
        for query, answer in ((False,None),(True,True),(True,False)):
            with self.subTest(query=query,answer=answer):
                e=[];r=t.Real.__new__(t.Real);r.hall=11;r.motor=12
                r.table=[None]*9;r.threshold={'BottomMin':0,'BottomMax':1}
                r.poll=type('Poll',(),{'poll':lambda _, ms:[(11,1)]})()
                r.log=e.append
                def ioctl(fd,cmd,payload,_):
                    if cmd==t.STATE:struct.pack_into('<i',payload,32,13 if answer else 0)
                    else:payload[3:]=bytes([2,1,1,1,1,1,1,1])
                with patch.object(t.fcntl,'ioctl',side_effect=ioctl) as calls, \
                     patch.object(t.time,'monotonic',side_effect=[0,.1,.2,.3,1.7]), \
                     patch.object(t,'within_endpoint',return_value={'within_vendor_window':True}):
                    if answer is False:
                        with self.assertRaises(RuntimeError):r.endpoint('bottom',query)
                    else:r.endpoint('bottom',query)
                self.assertEqual(sum(call.args[1]==t.STATE for call in calls.call_args_list),3 if query else 0)
                self.assertEqual([x['driver_stopped'] for x in e],[answer]*3)


if __name__ == '__main__':
    unittest.main()
