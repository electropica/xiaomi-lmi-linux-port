"""Pure state model: front camera background / foreground lifecycle.

No device access. Commands are intents only; a real controller must persist
them before motion and check the sensor, driver and PipeWire independently.
"""


class Lifecycle:
    def __init__(self):
        self.phase='active'
        self.visible=True
        self.position='top'
        self.recording=False
        self.motion=None

    def event(self, event, *, position=None, stopped=False):
        actions=[]
        if self.phase=='blocked':return actions
        if event=='recording-started':
            if self.phase!='active':return self._block('recording outside active state')
            self.recording=True
        elif event=='background':
            self.visible=False
            if self.phase=='active':
                if self.recording:
                    self.phase='finalizing'
                    actions.append('finish-recording')
                else:
                    self.phase='stopping-preview'
                    actions.append('stop-preview')
        elif event=='foreground':
            self.visible=True
            if self.phase in ('stopping-preview','waiting-suspend'):
                self.phase='active'
                actions.append('resume-preview')
            elif self.phase=='inactive':
                if position!='bottom' or stopped is not True:
                    return self._block('bottom or stop unknown before extension')
                self.phase='extending';self.motion='up'
                actions += ['persist-up-intent','move-up']
        elif event=='recording-finalized':
            if self.phase!='finalizing':return self._block('unexpected recording completion')
            self.recording=False
            if self.visible:
                self.phase='active'
            else:
                self.phase='stopping-preview'
                actions.append('stop-preview')
        elif event=='recording-failed':
            return self._block('recording finalization not confirmed')
        elif event=='preview-stopped':
            if self.phase!='stopping-preview':return actions  # stale reply after return
            self.phase='waiting-suspend'
            actions.append('wait-front-suspended')
        elif event=='front-suspended':
            if self.phase!='waiting-suspend':return actions  # stale reply after return
            if self.visible:
                self.phase='active';actions.append('resume-preview')
            elif position=='top' and stopped is True:
                self.phase='retracting';self.motion='down'
                actions += ['persist-down-intent','move-down']
            else:
                return self._block('top or stop unknown before retraction')
        elif event=='motion-complete':
            if self.phase=='retracting' and self.motion=='down':
                if position!='bottom' or stopped is not True:return self._block('retraction unconfirmed')
                self.position='bottom';self.motion=None;self.phase='inactive'
                if self.visible:
                    self.phase='extending';self.motion='up'
                    actions += ['persist-up-intent','move-up']
            elif self.phase=='extending' and self.motion=='up':
                if position!='top' or stopped is not True:return self._block('extension unconfirmed')
                self.position='top';self.motion=None
                if self.visible:
                    self.phase='active';actions.append('resume-preview')
                else:
                    self.phase='stopping-preview';actions.append('stop-preview')
            else:
                return self._block('unexpected motion completion')
        elif event in ('client-lost','hardware-error'):
            return self._block(event)
        else:
            raise ValueError('unknown event')
        return actions

    def _block(self, reason):
        self.phase='blocked'
        self.error=reason
        return ['safe-off','manual-check']
