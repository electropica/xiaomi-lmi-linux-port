"""Backend-independent controller for the front-camera lifecycle model.

Not connected to the telephone. The backend must supply durable persistence,
fresh observations and authenticated application events before real use.
"""
from etat_arriere_plan import Lifecycle


class Controller:
    def __init__(self, backend):
        self.b=backend
        self.model=Lifecycle()

    def dispatch(self, event, *, position=None, stopped=False):
        # Position evidence is always read by the trusted backend; neither a
        # client message nor an event payload is evidence of physical state.
        needs_observation = (event == 'motion-complete'
                             or (event == 'foreground' and self.model.phase == 'inactive')
                             or (event == 'front-suspended' and self.model.phase == 'waiting-suspend'))
        if needs_observation:
            try:
                if event == 'front-suspended' and self.b.front_is_suspended() is not True:
                    self._block('front stream release not confirmed')
                    return
                position, stopped = self.b.observe_position()
            except Exception:
                self._block('independent observation unavailable')
                return
        actions=self.model.event(event,position=position,stopped=stopped)
        self.b.persist(self.snapshot())
        for action in actions:
            if action.startswith('persist-'):
                # The state carrying the intent has already been persisted.
                continue
            if action in ('move-up','move-down'):
                expected='bottom' if action=='move-up' else 'top'
                actual,confirmed=self.b.observe_position()
                if actual!=expected or confirmed is not True:
                    self._block('position changed after intent')
                    return
                try:
                    self.b.move(action[5:])
                except Exception:
                    self._block('motion command failed or uncertain')
                    return
            elif action=='safe-off':self.b.safe_off()
            elif action=='manual-check':self.b.alert(self.model.error)
            else:self.b.notify_app(action)

    def snapshot(self):
        s=self.model
        return {'phase':s.phase,'visible':s.visible,'position':s.position,
                'recording':s.recording,'motion':s.motion,
                'error':getattr(s,'error',None)}

    def _block(self, reason):
        self.model._block(reason)
        self.b.persist(self.snapshot())
        self.b.safe_off()
        self.b.alert(reason)
