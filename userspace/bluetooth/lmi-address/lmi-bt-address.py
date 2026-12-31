#!/usr/bin/python3
"""Configure the unconfigured hci0 with the locally recorded identity."""
import ctypes
import os
import re
import socket
import struct
import time

ADDRESS_FILE = '/etc/bluetooth/lmi-public-address'
NONE = 0xffff


def command(sock, opcode, index, payload=b''):
    sock.send(struct.pack('<HHH', opcode, index, len(payload)) + payload)
    while True:
        event = sock.recv(4096)
        if len(event) < 6:
            raise RuntimeError('short management event')
        kind, _, size = struct.unpack_from('<HHH', event)
        if len(event) != size + 6:
            raise RuntimeError('invalid management event size')
        if kind == 1:
            if size < 3:
                raise RuntimeError('short command complete event')
            command_opcode, status = struct.unpack_from('<HB', event, 6)
            if command_opcode == opcode:
                if status:
                    raise RuntimeError(f'management command rejected: status {status}')
                return event[9:]
        if kind == 2:
            if size < 3:
                raise RuntimeError('short command status event')
            command_opcode, status = struct.unpack_from('<HB', event, 6)
            if command_opcode == opcode:
                if status:
                    raise RuntimeError(f'management command rejected: status {status}')
                return b''


def indices(sock, opcode):
    data = command(sock, opcode, NONE)
    if len(data) < 2:
        raise RuntimeError('short index list')
    count, = struct.unpack_from('<H', data)
    if len(data) != 2 + count * 2:
        raise RuntimeError('invalid index list')
    return struct.unpack_from('<' + 'H' * count, data, 2) if count else ()


def configured_with(sock, index, address_bytes):
    info = command(sock, 0x0004, index)
    if len(info) < 6:
        raise RuntimeError('short controller info')
    return info[:6] == address_bytes


def main():
    if os.path.islink(ADDRESS_FILE):
        raise RuntimeError('address file is a symlink')
    with open(ADDRESS_FILE, encoding='ascii') as f:
        address = f.read().strip()
    if not re.fullmatch(r'(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}', address):
        raise RuntimeError('invalid address format')
    if address.upper() in ('00:00:00:00:00:00', '02:00:00:00:00:00', 'FF:FF:FF:FF:FF:FF'):
        raise RuntimeError('invalid placeholder address')

    sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_RAW, socket.BTPROTO_HCI)
    sock.settimeout(4)
    sockaddr = ctypes.create_string_buffer(struct.pack('=HHH', socket.AF_BLUETOOTH, NONE, 3))
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.bind(sock.fileno(), sockaddr, 6):
        raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))

    address_bytes = bytes.fromhex(address.replace(':', ''))[::-1]
    for _ in range(30):
        if 0 in indices(sock, 0x0003):
            if not configured_with(sock, 0, address_bytes):
                raise RuntimeError('configured controller identity differs')
            print('Bluetooth controller already configured with recorded identity')
            return
        if 0 in indices(sock, 0x0036):
            break
        time.sleep(1)
    else:
        raise RuntimeError('hci0 not available for configuration')

    command(sock, 0x0039, 0, address_bytes)
    for _ in range(15):
        if 0 in indices(sock, 0x0003):
            if not configured_with(sock, 0, address_bytes):
                raise RuntimeError('configured controller identity differs')
            print('Bluetooth controller configured')
            return
        time.sleep(1)
    raise RuntimeError('controller did not become configured')


if __name__ == '__main__':
    main()
