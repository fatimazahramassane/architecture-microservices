"""Essai local du protocole avec un identifiant Telegram fictif, sans message externe."""
import asyncio
import sys
from assistant_bot import Draft, tool
from backend import bank
from httpx import HTTPStatusError


async def probe():
    code = input().strip()
    identity = {"telegram": "99999999999999999999", "code": code}
    if "--expired" not in sys.argv:
        await bank("POST", "link", json=identity)
    try:
        await bank("POST", "link", json=identity)
    except HTTPStatusError as error:
        assert error.response.status_code == 410
    else:
        raise AssertionError("Code accepté deux fois ou après expiration")
    if "--expired" in sys.argv:
        return
    binding = (await bank("GET", "binding", headers={"Telegram":identity["telegram"]}))["binding"]
    before = await tool(binding)
    draft = Draft(binding)
    draft.update(30000, 12)
    draft = None
    assert before == await tool(binding)
    draft = Draft(binding)
    draft.update(30000, 12)
    row = await tool(binding, draft, draft.confirmation)
    assert row == await tool(binding, draft, draft.confirmation)
    after = await tool(binding)
    assert len(after["requests"]) == 1 + len(before["requests"])
    assert row in after["requests"]
    print(row["reference"])


if __name__ == "__main__":
    asyncio.run(probe())