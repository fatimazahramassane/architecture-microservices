"""Essai local du protocole avec un identifiant Telegram fictif, sans message externe."""
import asyncio
import sys
from types import SimpleNamespace
from unittest.mock import AsyncMock
from assistant_bot import handle, tool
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
    # Seule la messagerie Telegram est simulée.
    context = SimpleNamespace(user_data={})
    message = SimpleNamespace(text="Je souhaite un crédit de 30 000 DH sur 12 mois", reply_text=AsyncMock())
    update = SimpleNamespace(effective_chat=SimpleNamespace(type="private"),
                             effective_user=SimpleNamespace(id=identity["telegram"]),
                             effective_message=message, callback_query=None)
    await handle(update, context)
    draft = context.user_data["draft"]
    assert (draft.amount, draft.months) == (30000, 12) and draft.confirmation
    message.text = "/cancel"
    await handle(update, context)
    assert not context.user_data and before == await tool(binding)
    update.callback_query = SimpleNamespace(data="y"+draft.confirmation, answer=AsyncMock())
    await handle(update, context)
    assert not context.user_data
    update.callback_query = None
    message.text = "Bghit crédit dyal 30000 DH sur 12 mois"
    await handle(update, context)
    draft = context.user_data["draft"]
    assert (draft.amount, draft.months) == (30000, 12) and draft.confirmation
    update.callback_query = SimpleNamespace(data="y"+draft.confirmation, answer=AsyncMock())
    await handle(update, context)
    assert not context.user_data
    reference = message.reply_text.await_args.args[0].split()[-1]
    assert reference.startswith("EB-")
    await handle(update, context)
    row = await tool(binding, draft, draft.confirmation)
    assert reference == row["reference"]
    after = await tool(binding)
    assert len(after["requests"]) == 1 + len(before["requests"])
    assert row in after["requests"]
    print(row["reference"])


if __name__ == "__main__":
    asyncio.run(probe())