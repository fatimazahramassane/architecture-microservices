import unittest
from dialog import Draft, sanitize


class Flow(unittest.TestCase):
    def test_confirm(self):
        d = Draft("one")
        self.assertFalse(d.confirmed("one", None))
        d.update(50000, None)
        self.assertIsNone(d.confirmation)
        d.update(None, 24)
        self.assertTrue(d.confirmed("one", d.confirmation))
        self.assertFalse(d.confirmed("two", d.confirmation))
        self.assertFalse(Draft("one").confirmed("one", d.confirmation))
        d.update(30, 3)
        self.assertEqual(d.amount, 50000)

    def test_bad_data(self):
        for a, m in [(0, 1), (-3, 1), (1.012, 12), (500, 0), (50, 1.5)]:
            d = Draft("one")
            d.update(a, m)
            self.assertIsNone(d.confirmation)

    def test_filtered(self):
        self.assertEqual(sanitize("personne 1234567891234567 24 mois"), "24 mois")