import unittest
from cycle_borne import run_cycle


class Backend:
    def __init__(self):
        self.positions = iter(['bottom','bottom','top','top','top','bottom'])
        self.moves = []
        self.capture_result = (True,True)
        self.history = []
        self.off = False
        self.ready = True

    def contracts_ready(self): return self.ready
    def position(self): return next(self.positions)
    def persist(self, state): self.history.append(dict(state))
    def move(self, direction): self.moves.append(direction)
    def capture(self): return self.capture_result
    def safe_off(self): self.off = True


class Tests(unittest.TestCase):
    def setUp(self): self.b = Backend()

    def test_complete_cycle(self):
        s = run_cycle(self.b)
        self.assertEqual(self.b.moves, ['up','down'])
        self.assertFalse(s['needs_retract'])
        self.assertTrue(s['capture_ok'])
        self.assertTrue(self.b.off)

    def test_client_unknown_blocks_retraction(self):
        self.b.capture_result = (False,None)
        with self.assertRaises(RuntimeError): run_cycle(self.b)
        self.assertEqual(self.b.moves, ['up'])
        self.assertTrue(self.b.history[-1]['needs_retract'])
        self.assertTrue(self.b.off)

    def test_capture_failure_retracts_if_client_is_empty(self):
        self.b.capture_result = (False,True)
        s = run_cycle(self.b)
        self.assertEqual(self.b.moves, ['up','down'])
        self.assertFalse(s['capture_ok'])
        self.assertFalse(s['needs_retract'])

    def test_changed_bottom_blocks_extension(self):
        self.b.positions = iter(['bottom','unknown'])
        with self.assertRaises(RuntimeError): run_cycle(self.b)
        self.assertEqual(self.b.moves, [])
        self.assertTrue(self.b.history[-1]['needs_retract'])

    def test_missing_contract_blocks_all_moves(self):
        self.b.ready = False
        with self.assertRaises(RuntimeError): run_cycle(self.b)
        self.assertEqual(self.b.moves, [])
        self.assertTrue(self.b.off)

    def test_unknown_top_blocks_retraction(self):
        self.b.positions = iter(['bottom','bottom','top','unknown'])
        with self.assertRaises(RuntimeError): run_cycle(self.b)
        self.assertEqual(self.b.moves, ['up'])
        self.assertTrue(self.b.history[-1]['needs_retract'])

    def test_intent_persisted_before_each_move(self):
        original = self.b.move
        def move(direction):
            self.assertTrue(self.b.history[-1][direction+'_attempted'])
            original(direction)
        self.b.move = move
        run_cycle(self.b)


if __name__ == '__main__':
    unittest.main()
