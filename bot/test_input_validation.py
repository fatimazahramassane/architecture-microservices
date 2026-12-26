import unittest

from assistant_bot import InvalidCreditTerms, extract
from dialog import Draft, negative_number_in


class InputValidationTest(unittest.IsolatedAsyncioTestCase):
    async def test_negative_amount_is_rejected_before_gemini(self):
        with self.assertRaises(InvalidCreditTerms):
            await extract("Je souhaite demander un crédit de -5000 DH sur 12 mois", Draft("client-a"))

    async def test_valid_amount_and_duration_pass_preflight(self):
        self.assertFalse(negative_number_in("Je souhaite demander un crédit de 5000 DH sur 12 mois"))

