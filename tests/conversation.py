"""Transport Telegram simulé, gestionnaire réel. Aucun message réseau."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

sys.path.insert(0,str(Path("bot").resolve()))
import assistant_bot as bot


class Conversation(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.context = SimpleNamespace(user_data={})
        self.reply = AsyncMock()
        self.message = SimpleNamespace(text="",reply_text=self.reply)
        self.update = SimpleNamespace(effective_chat=SimpleNamespace(type="private"),
            effective_user=SimpleNamespace(id=123),effective_message=self.message,callback_query=None)
        self.bank = self.enterContext(patch.object(bot,"bank",new=AsyncMock(return_value={"binding":"a"})))
        self.extract = self.enterContext(patch.object(bot,"extract",new=AsyncMock(
            side_effect=[{"amount":20000},{"months":12}])))
        self.tool = self.enterContext(patch.object(bot,"tool",new=AsyncMock(return_value={"reference":"EB-fictif"})))

    async def send(self, text="", button=None):
        self.message.text=text
        self.update.callback_query=SimpleNamespace(data=button, answer=AsyncMock()) if button else None
        await bot.handle(self.update,self.context)

    async def quote(self):
        await self.send("/credit")
        await self.send("Crédit de 20 000 DH")
        self.assertIn("mois",self.reply.call_args.args[0])
        await self.send("12 mois")
        self.tool.assert_not_awaited()
        return self.reply.call_args.kwargs["reply_markup"].inline_keyboard[0][0].callback_data

    async def test_confirm(self):
        button=await self.quote()
        await self.send("oui")
        self.tool.assert_not_awaited()
        await self.send(button=button)
        self.assertIn("EB-fictif",self.reply.call_args.args[0])
        await self.send(button=button)
        self.tool.assert_awaited_once()

    async def test_cancel(self):
        button=await self.quote()
        await self.send("/cancel")
        await self.send(button=button)
        self.tool.assert_not_awaited()

    async def test_rebind(self):
        button=await self.quote()
        self.bank.return_value={"binding":"b"}
        await self.send(button=button)
        self.tool.assert_not_awaited()

    async def test_group(self):
        self.update.effective_chat.type="group"
        await self.send("/credit")
        self.bank.assert_not_awaited()
        self.reply.assert_not_awaited()


if __name__=="__main__":
    unittest.main()