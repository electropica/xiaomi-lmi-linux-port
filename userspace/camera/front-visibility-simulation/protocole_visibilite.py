"""Validation of visibility events from one scoped camera process.

No device or network operations. Peer PID/UID and cgroup membership must come
from SO_PEERCRED and /proc, never from the message itself.
"""
import json


class Protocol:
    def __init__(self, *, uid, pid, unit, nonce):
        if (type(uid) is not int or uid<0 or type(pid) is not int or pid<=0
                or not unit.endswith('.service') or not nonce):
            raise ValueError('invalid session')
        self.uid,self.pid,self.unit,self.nonce=uid,pid,unit,nonce
        self.last=0

    def accept(self, data, *, peer_pid, peer_uid, cgroup):
        if type(peer_pid) is not int or peer_pid!=self.pid or peer_uid!=self.uid:
            raise PermissionError('wrong peer')
        # Compare whole cgroup path components; a prefix or log-supplied name
        # cannot establish membership in the capture service.
        if not any(self.unit in line.split(':',2)[-1].split('/') for line in cgroup.splitlines()):
            raise PermissionError('peer outside capture unit')
        if not isinstance(data,bytes) or len(data)>512:
            raise ValueError('invalid message size')
        try:message=json.loads(data)
        except (ValueError,UnicodeDecodeError) as exc:raise ValueError('invalid message') from exc
        if not isinstance(message,dict) or set(message)!={'nonce','sequence','event'}:
            raise ValueError('invalid fields')
        seq=message['sequence'];event=message['event']
        if message['nonce']!=self.nonce or type(seq) is not int or seq<=self.last:
            raise ValueError('wrong session or stale event')
        if event not in ('background-ready','foreground-request'):
            raise ValueError('invalid event')
        self.last=seq
        return event
