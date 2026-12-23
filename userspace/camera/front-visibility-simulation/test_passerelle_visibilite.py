import unittest
import json
import os
import socket
import tempfile
import threading
from pathlib import Path

from passerelle_visibilite import Gateway
from protocole_visibilite import Protocol
from transport_visibilite import handle_connection
from test_controle_arriere_plan import Backend


class MovingBackend(Backend):
    def move(self, direction):
        super().move(direction)
        self.position = ('bottom' if direction == 'down' else 'top', True)


class Tests(unittest.TestCase):
    def test_round_trip(self):
        b = MovingBackend()
        gateway = Gateway(b)
        self.assertEqual(gateway.handle('background-ready'), 'ok')
        self.assertEqual(gateway.handle('foreground-request'), 'ok')
        self.assertEqual([x for x in b.actions if x.startswith('move-')],
                         ['move-down', 'move-up'])

    def test_no_ack_when_motor_completion_is_unknown(self):
        b = Backend()  # Its position does not change after a movement.
        gateway = Gateway(b)
        self.assertEqual(gateway.handle('background-ready'), 'blocked')
        self.assertEqual(gateway.handle('foreground-request'), 'blocked')
        self.assertNotIn('move-up', b.actions)

    def test_no_duplicate_retraction(self):
        b = MovingBackend()
        gateway = Gateway(b)
        self.assertEqual(gateway.handle('background-ready'), 'ok')
        self.assertEqual(gateway.handle('background-ready'), 'blocked')
        self.assertEqual(b.actions.count('move-down'), 1)

    def test_authenticated_socket_round_trip(self):
        backend = MovingBackend()
        gateway = Gateway(backend)
        protocol = Protocol(uid=os.getuid(), pid=os.getpid(),
                            unit='lmi-camera.service', nonce='abc')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / str(os.getpid())
            path.mkdir()
            (path / 'cgroup').write_text('0::/system.slice/lmi-camera.service\n')
            for sequence, event in enumerate(('background-ready', 'foreground-request'), 1):
                left, right = socket.socketpair()
                errors = []
                def serve():
                    try:
                        with left:
                            handle_connection(left, protocol, gateway.handle, proc_root=tmp)
                    except Exception as exc:
                        errors.append(exc)
                thread = threading.Thread(target=serve)
                thread.start()
                with right:
                    right.sendall(json.dumps({'nonce': 'abc', 'sequence': sequence,
                                              'event': event}).encode() + b'\n')
                    self.assertEqual(right.recv(100), b'ok\n')
                thread.join(3)
                self.assertEqual(errors, [])
        self.assertEqual(backend.actions.count('move-down'), 1)
        self.assertEqual(backend.actions.count('move-up'), 1)


if __name__ == '__main__':
    unittest.main()
