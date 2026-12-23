import unittest
from etat_arriere_plan import Lifecycle


class Tests(unittest.TestCase):
    def setUp(self):self.s=Lifecycle()

    def hide(self):
        self.assertEqual(self.s.event('background'),['stop-preview'])
        self.assertEqual(self.s.event('preview-stopped'),['wait-front-suspended'])

    def test_background_then_resume(self):
        self.hide()
        self.assertEqual(self.s.event('front-suspended',position='top',stopped=True),['persist-down-intent','move-down'])
        self.assertEqual(self.s.event('motion-complete',position='bottom',stopped=True),[])
        self.assertEqual(self.s.event('foreground',position='bottom',stopped=True),['persist-up-intent','move-up'])
        self.assertEqual(self.s.event('motion-complete',position='top',stopped=True),['resume-preview'])

    def test_recording_is_finalized_before_retraction(self):
        self.s.event('recording-started')
        self.assertEqual(self.s.event('background'),['finish-recording'])
        self.assertEqual(self.s.event('recording-finalized'),['stop-preview'])
        self.assertEqual(self.s.event('preview-stopped'),['wait-front-suspended'])
        self.assertEqual(self.s.event('front-suspended',position='top',stopped=True),['persist-down-intent','move-down'])

    def test_failed_recording_never_moves(self):
        self.s.event('recording-started');self.s.event('background')
        self.assertEqual(self.s.event('recording-failed'),['safe-off','manual-check'])
        self.assertEqual(self.s.event('front-suspended',position='top',stopped=True),[])

    def test_unknown_top_blocks_retraction(self):
        self.hide()
        self.assertEqual(self.s.event('front-suspended',position='unknown',stopped=True),['safe-off','manual-check'])

    def test_return_during_retraction_waits_until_bottom(self):
        self.hide();self.s.event('front-suspended',position='top',stopped=True)
        self.assertEqual(self.s.event('foreground'),[])
        self.assertEqual(self.s.event('motion-complete',position='bottom',stopped=True),['persist-up-intent','move-up'])

    def test_return_before_retraction_cancels_pending_suspend(self):
        self.hide()
        self.assertEqual(self.s.event('foreground'),['resume-preview'])
        self.assertEqual(self.s.event('front-suspended',position='top',stopped=True),[])

    def test_unconfirmed_motion_never_retries(self):
        self.hide();self.s.event('front-suspended',position='top',stopped=True)
        self.assertEqual(self.s.event('motion-complete',position='unknown',stopped=False),['safe-off','manual-check'])
        self.assertEqual(self.s.event('foreground',position='bottom',stopped=True),[])

    def test_client_loss_never_commands_motion(self):
        self.assertEqual(self.s.event('client-lost'),['safe-off','manual-check'])


if __name__=='__main__':unittest.main()
