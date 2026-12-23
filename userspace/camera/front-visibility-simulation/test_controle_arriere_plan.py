import unittest
from controle_arriere_plan import Controller


class Backend:
    def __init__(self):self.actions=[];self.saved=[];self.position=('top',True);self.suspended=True
    def persist(self,value):self.saved.append(dict(value))
    def observe_position(self):return self.position
    def front_is_suspended(self):return self.suspended
    def move(self,direction):
        assert self.saved[-1]['motion']==direction
        self.actions.append('move-'+direction)
    def safe_off(self):self.actions.append('safe-off')
    def alert(self,reason):self.actions.append('alert')
    def notify_app(self,action):self.actions.append(action)


class Tests(unittest.TestCase):
    def setUp(self):self.b=Backend();self.c=Controller(self.b)
    def test_hide_and_return_are_ordered(self):
        self.c.dispatch('background');self.c.dispatch('preview-stopped')
        self.c.dispatch('front-suspended',position='top',stopped=True)
        self.b.position=('bottom',True)
        self.c.dispatch('motion-complete',position='bottom',stopped=True)
        self.b.position=('bottom',True)
        self.c.dispatch('foreground',position='bottom',stopped=True)
        self.b.position=('top',True)
        self.c.dispatch('motion-complete',position='top',stopped=True)
        self.assertEqual(self.b.actions,['stop-preview','wait-front-suspended','move-down','move-up','resume-preview'])

    def test_changed_position_prevents_motion(self):
        self.c.dispatch('background');self.c.dispatch('preview-stopped')
        self.b.position=('unknown',False)
        self.c.dispatch('front-suspended',position='top',stopped=True)
        self.assertNotIn('move-down',self.b.actions)
        self.assertEqual(self.b.actions[-2:],['safe-off','alert'])
        self.assertEqual(self.b.saved[-1]['phase'],'blocked')

    def test_recording_is_not_cut_off(self):
        self.c.dispatch('recording-started');self.c.dispatch('background')
        self.assertEqual(self.b.actions,['finish-recording'])
        self.c.dispatch('recording-finalized')
        self.assertEqual(self.b.actions[-1],'stop-preview')

    def test_durable_intent_precedes_each_motion(self):
        self.c.dispatch('background');self.c.dispatch('preview-stopped')
        self.c.dispatch('front-suspended',position='top',stopped=True)
        self.assertEqual(self.b.saved[-1]['phase'],'retracting')
        self.assertIn('move-down',self.b.actions)

    def test_driver_error_blocks_without_retry(self):
        self.c.dispatch('background');self.c.dispatch('preview-stopped')
        self.b.move=lambda direction: (_ for _ in ()).throw(OSError('failure'))
        self.c.dispatch('front-suspended',position='top',stopped=True)
        self.assertEqual(self.b.actions[-2:],['safe-off','alert'])
        self.c.dispatch('foreground',position='bottom',stopped=True)
        self.assertNotIn('move-up',self.b.actions)

    def test_client_cannot_forge_release_or_completion(self):
        self.c.dispatch('background');self.c.dispatch('preview-stopped')
        self.b.suspended=False
        self.c.dispatch('front-suspended',position='top',stopped=True)
        self.assertNotIn('move-down',self.b.actions)
        self.assertEqual(self.b.saved[-1]['phase'],'blocked')

    def test_forged_motion_completion_cannot_resume_preview(self):
        self.c.dispatch('background');self.c.dispatch('preview-stopped')
        self.c.dispatch('front-suspended')
        self.b.position=('unknown',False)
        self.c.dispatch('motion-complete',position='bottom',stopped=True)
        self.assertEqual(self.b.saved[-1]['phase'],'blocked')
        self.assertNotIn('resume-preview',self.b.actions)


if __name__=='__main__':unittest.main()
