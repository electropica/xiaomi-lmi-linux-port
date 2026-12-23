import json
import unittest
from protocole_visibilite import Protocol


class Tests(unittest.TestCase):
    def setUp(self):self.p=Protocol(uid=1000,pid=77,unit='lmi-camera.service',nonce='session')
    def msg(self,seq=1,event='background-ready',nonce='session'):
        return json.dumps({'nonce':nonce,'sequence':seq,'event':event}).encode()
    def accept(self,data,**kwargs):
        args={'peer_pid':77,'peer_uid':1000,'cgroup':'0::/system.slice/lmi-camera.service\n'}
        args.update(kwargs)
        return self.p.accept(data,**args)
    def test_valid_and_replay_rejected(self):
        self.assertEqual(self.accept(self.msg()),'background-ready')
        with self.assertRaises(ValueError):self.accept(self.msg())
        self.assertEqual(self.accept(self.msg(2,'foreground-request')),'foreground-request')
    def test_wrong_uid_or_cgroup_rejected(self):
        with self.assertRaises(PermissionError):self.accept(self.msg(),peer_uid=1001)
        with self.assertRaises(PermissionError):self.accept(self.msg(),peer_pid=78)
        with self.assertRaises(PermissionError):self.accept(self.msg(),cgroup='0::/system.slice/lmi-camera.service-evil')
    def test_wrong_nonce_and_bad_payload_rejected(self):
        with self.assertRaises(ValueError):self.accept(self.msg(nonce='other'))
        with self.assertRaises(ValueError):self.accept(b'x'*513)
        with self.assertRaises(ValueError):self.accept(b'[]')
    def test_bool_sequence_is_not_integer(self):
        with self.assertRaises(ValueError):self.accept(self.msg(True))


if __name__=='__main__':unittest.main()
