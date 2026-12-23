"""Translate authenticated app requests into a bounded lifecycle transaction.

No device access by itself. A real backend must supply independent Hall,
driver, stream and durable-persistence evidence. Not installed or enabled.
"""
from controle_arriere_plan import Controller


class Gateway:
    def __init__(self, backend):
        self.controller = Controller(backend)

    def handle(self, event):
        c = self.controller
        if event == 'background-ready':
            if c.model.phase != 'active':
                return 'blocked'
            # The app has finalized its capture and stopped its own stream.
            # The controller still independently confirms PipeWire suspension.
            c.dispatch('background')
            c.dispatch('preview-stopped')
            c.dispatch('front-suspended')
            self._complete_motion()
            return 'ok' if c.model.phase == 'inactive' else 'blocked'
        if event == 'foreground-request':
            if c.model.phase != 'inactive':
                return 'blocked'
            c.dispatch('foreground')
            self._complete_motion()
            return 'ok' if c.model.phase == 'active' else 'blocked'
        raise ValueError('unknown request')

    def _complete_motion(self):
        c = self.controller
        # A movement has already been submitted once; a fresh independent
        # observation must confirm completion before an acknowledgement.
        if c.model.phase in ('retracting', 'extending'):
            c.dispatch('motion-complete')
