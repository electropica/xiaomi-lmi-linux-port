#!/usr/bin/env python3
import importlib.util
import pathlib
import struct
import unittest

spec = importlib.util.spec_from_file_location('bt_address', pathlib.Path(__file__).with_name('lmi-bt-address.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SocketStub:
    def __init__(self, packets):
        self.packets = iter(packets)
    def send(self, value):
        self.request = value
    def recv(self, _):
        return next(self.packets)


def event(kind, data):
    return struct.pack('<HHH', kind, 0xffff, len(data)) + data


class ManagementTests(unittest.TestCase):
    def test_skip_async_then_read_unconfigured_index(self):
        sock = SocketStub([event(0x001d, b''), event(1, struct.pack('<HBHH', 0x36, 0, 1, 0))])
        self.assertEqual(module.indices(sock, 0x36), (0,))

    def test_invalid_index_is_failure(self):
        sock = SocketStub([event(2, struct.pack('<HB', 0x39, 0x11))])
        with self.assertRaisesRegex(RuntimeError, 'status 17'):
            module.command(sock, 0x39, 0, bytes(6))

    def test_truncated_index_list_is_failure(self):
        sock = SocketStub([event(1, struct.pack('<HBH', 0x36, 0, 1))])
        with self.assertRaisesRegex(RuntimeError, 'invalid index list'):
            module.indices(sock, 0x36)

    def test_controller_identity_matches_exactly(self):
        sock = SocketStub([event(1, struct.pack('<HB', 4, 0) + b'\x01\x02\x03\x04\x05\x06')])
        self.assertTrue(module.configured_with(sock, 0, b'\x01\x02\x03\x04\x05\x06'))

    def test_short_controller_info_is_failure(self):
        sock = SocketStub([event(1, struct.pack('<HB', 4, 0) + b'\x01')])
        with self.assertRaisesRegex(RuntimeError, 'short controller info'):
            module.configured_with(sock, 0, bytes(6))


if __name__ == '__main__':
    unittest.main()
