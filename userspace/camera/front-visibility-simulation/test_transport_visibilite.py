import json
import os
import socket
import tempfile
import threading
import unittest
from pathlib import Path

from protocole_visibilite import Protocol
from transport_visibilite import handle_connection


class Tests(unittest.TestCase):
    def exchange(self, raw, *, expected_pid=None):
        left, right = socket.socketpair()
        called, failures = [], []
        pid = os.getpid()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / str(pid)
            path.mkdir()
            (path / 'cgroup').write_text('0::/system.slice/lmi-camera.service\n')
            protocol = Protocol(uid=os.getuid(), pid=expected_pid or pid,
                                unit='lmi-camera.service', nonce='abc')

            def serve():
                try:
                    with left:
                        handle_connection(left, protocol,
                                          lambda event: called.append(event) or 'ok',
                                          proc_root=tmp)
                except Exception as exc:
                    failures.append(exc)

            thread = threading.Thread(target=serve)
            thread.start()
            with right:
                right.sendall(raw)
                right.shutdown(socket.SHUT_WR)
                response = right.recv(100)
            thread.join(3)
            self.assertFalse(thread.is_alive())
        return called, failures, response

    def test_valid(self):
        payload = json.dumps({'nonce':'abc','sequence':1,
                              'event':'background-ready'}).encode() + b'\n'
        called, failures, response = self.exchange(payload)
        self.assertEqual((called, failures, response), (['background-ready'], [], b'ok\n'))

    def test_wrong_pid_cannot_invoke_handler(self):
        payload = b'{"nonce":"abc","sequence":1,"event":"background-ready"}\n'
        called, failures, _ = self.exchange(payload, expected_pid=os.getpid()+1)
        self.assertEqual(called, [])
        self.assertIsInstance(failures[0], PermissionError)

    def test_incomplete_or_multiple_messages_rejected(self):
        for payload in (b'{}', b'{}\n{}\n', b'x'*513):
            called, failures, _ = self.exchange(payload)
            self.assertEqual(called, [])
            self.assertTrue(failures)


if __name__ == '__main__':
    unittest.main()
