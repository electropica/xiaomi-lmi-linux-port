"""Bounded local IPC transport; the handler must implement all motor checks.

This module does not operate a camera or a motor. It is not installed on the
telephone. Peer identity comes from the kernel and cgroup membership from proc.
"""
import socket
import struct

from protocole_visibilite import Protocol


def handle_connection(conn, protocol: Protocol, handler, *, proc_root='/proc'):
    conn.settimeout(2.0)
    peer_pid, peer_uid, _peer_gid = struct.unpack(
        '3i', conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
    with open(f'{proc_root}/{peer_pid}/cgroup', encoding='utf-8') as stream:
        cgroup = stream.read(16385)
    if len(cgroup) > 16384:
        raise ValueError('cgroup data too large')
    data = bytearray()
    while b'\n' not in data:
        part = conn.recv(513 - len(data))
        if not part:
            raise ValueError('incomplete message')
        data.extend(part)
        if len(data) > 512:
            raise ValueError('message too large')
    if not data.endswith(b'\n') or data.count(b'\n') != 1:
        raise ValueError('one message required')
    event = protocol.accept(bytes(data[:-1]), peer_pid=peer_pid,
                            peer_uid=peer_uid, cgroup=cgroup)
    result = handler(event)
    if result not in ('ok', 'blocked'):
        raise ValueError('invalid handler result')
    conn.sendall(result.encode('ascii') + b'\n')
