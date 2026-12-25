import unittest

from dialog import Draft


class ConfirmationTest(unittest.TestCase):
    def test_only_complete_draft_can_be_confirmed(self):
        draft = Draft("client-a")
        draft.update(1500.25, None)
        self.assertFalse(draft.confirmed("client-a", None))
        draft.update(None, 12)
        key = draft.confirmation
        self.assertTrue(draft.confirmed("client-a", key))
        self.assertFalse(draft.confirmed("client-b", key))
        self.assertFalse(draft.confirmed("client-a", "expired"))

    def test_quote_is_frozen_until_cancelled(self):
        draft = Draft("client-a")
        draft.update(100, 6)
        key = draft.confirmation
        draft.update(900, 36)
        self.assertEqual((100, 6, key), (draft.amount, draft.months, draft.confirmation))
        self.assertFalse(Draft("client-a").confirmed("client-a", key))

    def test_invalid_terms_never_generate_confirmation(self):
        for amount, months in [(0, 12), (-1, 12), (0.001, 6), (20, 0), (20, True), (20, 1.5)]:
            with self.subTest(amount=amount, months=months):
                draft = Draft("client-a")
                draft.update(amount, months)
                self.assertIsNone(draft.confirmation)
