import os
import unittest
from unittest.mock import AsyncMock

os.environ.setdefault("BINDING", "test-binding")
from server import create_credit_request
import server


class MCPValidationTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.original_bank = server.bank
        server.bank = AsyncMock(return_value={"reference": "EB-test", "status": "PENDING"})
        os.environ["CONFIRMED_ID"] = "test-confirmation"

    async def asyncTearDown(self):
        server.bank = self.original_bank
        os.environ.pop("CONFIRMED_ID", None)
        os.environ.pop("AMOUNT", None)
        os.environ.pop("MONTHS", None)

    async def test_mcp_rejects_nonpositive_and_invalid_terms_before_backend(self):
        for amount, months in [(-5000, 12), (0, 12), (5000, -1), (5000, 0), (5000, 12.5)]:
            with self.subTest(amount=amount, months=months):
                os.environ["AMOUNT"] = str(amount)
                os.environ["MONTHS"] = str(months)
                with self.assertRaises(ValueError):
                    await create_credit_request(amount, months)
        server.bank.assert_not_awaited()

    async def test_mcp_accepts_valid_terms_and_calls_credit_service(self):
        os.environ["AMOUNT"] = "5000.0"
        os.environ["MONTHS"] = "12"
        result = await create_credit_request(5000.0, 12)
        self.assertEqual(result, {"reference": "EB-test", "status": "PENDING"})
        server.bank.assert_awaited_once()
