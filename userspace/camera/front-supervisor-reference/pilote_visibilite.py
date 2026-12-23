"""Adapter for the existing Hall and bounded-motor driver.

This module does not start a session. The caller must enforce the existing
kernel/DTB, user-presence, exclusive ownership and time-limit contracts.
"""
import json
import os
from pathlib import Path


class DriverAdapter:
    def __init__(self, driver, state_file, wait_camera_suspended):
        self.driver = driver
        self.state_file = Path(state_file)
        self.wait_camera_suspended = wait_camera_suspended

    def persist(self, value):
        tmp = self.state_file.with_suffix('.tmp')
        with tmp.open('w', encoding='utf-8') as stream:
            json.dump(value, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, self.state_file)
        fd = os.open(self.state_file.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def observe_position(self):
        # The existing backend waits for STOP and obtains fresh Hall samples.
        position = self.driver.position()
        return (position, position in ('top', 'bottom'))

    def front_is_suspended(self):
        return self.wait_camera_suspended() is True

    def move(self, direction):
        self.driver.move(direction)

    def safe_off(self):
        self.driver.safe_off()

    def alert(self, reason):
        self.driver.log({'event': 'visibility-blocked', 'reason': reason})

    def notify_app(self, action):
        # The IPC acknowledgement is the only permission to restart preview.
        self.driver.log({'event': 'visibility-action', 'action': action})
