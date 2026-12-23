import json
import tempfile
import unittest
from pathlib import Path

from pilote_visibilite import DriverAdapter


class FakeDriver:
    def __init__(self):
        self.p = 'top'
        self.calls = []

    def position(self): return self.p
    def move(self, direction): self.calls.append(direction)
    def safe_off(self): self.calls.append('off')
    def log(self, event): self.calls.append(event)


class Tests(unittest.TestCase):
    def test_journal_and_independent_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            driver = FakeDriver()
            state = Path(tmp) / 'state.json'
            adapter = DriverAdapter(driver, state, lambda: True)
            adapter.persist({'phase': 'retracting', 'motion': 'down'})
            self.assertEqual(json.loads(state.read_text())['motion'], 'down')
            self.assertEqual(adapter.observe_position(), ('top', True))
            driver.p = 'unknown'
            self.assertEqual(adapter.observe_position(), ('unknown', False))
            self.assertTrue(adapter.front_is_suspended())

    def test_failure_is_not_false_evidence(self):
        driver = FakeDriver()
        adapter = DriverAdapter(driver, '/unused/state.json', lambda: None)
        self.assertFalse(adapter.front_is_suspended())


if __name__ == '__main__':
    unittest.main()
