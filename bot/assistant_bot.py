import json
import logging
import os
import sys
import time
from pathlib import Path
from uuid import UUID

import httpx
from google import genai
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from telegram import InlineKeyboardButton as Button, InlineKeyboardMarkup as Keyboard
from telegram.ext import Application, CallbackQueryHandler, MessageHandler, filters

from backend import bank
from dialog import Draft, negative_number_in, sanitize


class InvalidCreditTerms(ValueError):
    pass

logging.disable(logging.CRITICAL)
labels = {"PENDING": "En attente", "ACCEPTED": "Acceptée", "REFUSED": "Refusée"}


async def tool(binding, draft=None, key=None):
    env = {"BINDING": binding, "BOT_SECRET": os.environ["BOT_SECRET"]}
    name, args = "get_my_credit_requests", {}
    if draft:
        if not draft.confirmed(binding, key):
            raise ValueError("Confirmation absente")
        env.update(CONFIRMED_ID=key, AMOUNT=str(draft.amount), MONTHS=str(draft.months))
        name = "create_credit_request"
        args = dict(amount=draft.amount, durationMonths=draft.months)
    params = StdioServerParameters(command=sys.executable,
                                   args=[str(Path(__file__).with_name("server.py"))], env=env)
    print("MCP appel", name, flush=True)
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            result = await client.call_tool(name, args)
            if result.isError:
                raise RuntimeError("MCP indisponible")
            print("MCP succès", name, flush=True)
            return result.structuredContent or json.loads(result.content[0].text)


async def extract(text, draft):
    if negative_number_in(text):
        raise InvalidCreditTerms("Valeur négative détectée")
    text = sanitize(text)
    if not text:
        raise ValueError()
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    missing = "montant" if draft.amount is None else "durée"
    async with client.aio as ai:
        result = await ai.models.generate_content(
            model=os.getenv("GEMINI_MODEL") or "gemini-flash-lite-latest",
            contents=f"""Extrais les paramètres de crédit français ou darija.
            JSON {{ "amount": nombre ou null, "months": entier ou null, "status": booléen }}.
            status vrai pour une consultation uniquement. Aucune invention.
            Un nombre seul indique le champ {missing}. Regroupe les milliers.
            Texte : {text}""",
            config={"temperature": 0, "response_mime_type": "application/json"})
    return json.loads(result.text)


async def handle(update, context):
    if not update.effective_chat or update.effective_chat.type != "private":
        return
    msg = update.effective_message
    send = msg.reply_text
    query = update.callback_query
    user = str(update.effective_user.id)
    state = context.user_data
    text = (msg.text or "").strip() if not query else ""
    if query:
        await query.answer()
    if text in ("/help", "/start"):
        return await send("Associez Telegram depuis E-Bank. /credit pour déposer, /status pour suivre, /cancel pour annuler. Utilisez uniquement des données fictives.")
    if text == "/cancel":
        state.clear()
        return await send("Conversation annulée.")
    try:
        if text.startswith("/start "):
            state.clear()
            await bank("POST", "link", json=dict(telegram=user, code=str(UUID(text[7:]))))
            return await send("Compte associé. Utilisez /credit ou /status.")
        binding = (await bank("GET", "binding", headers={"Telegram": user}))["binding"]
        draft = state.get("draft")
        if draft and (binding != draft.binding or time.monotonic() > state["until"]):
            state.clear()
            draft = None
        if query:
            key = query.data[1:]
            if not draft or not draft.confirmed(binding, key):
                return await send("Confirmation expirée ou déjà utilisée.")
            if query.data.startswith("n"):
                state.clear()
                return await send("Demande annulée.")
            if query.data != "y" + key:
                return
            row = await tool(binding, draft, key)
            state.clear()
            return await send("Demande enregistrée. Référence " + row["reference"])
        if not draft or text == "/credit":
            draft = Draft(binding)
            state.update(draft=draft, until=time.monotonic()+900)
        if text == "/credit":
            return await send("Quel montant et quelle durée en mois ?")
        if text == "/status":
            data = {"status": True}
        elif draft.confirmation:
            return await send("Utilisez les boutons du récapitulatif ou /cancel.")
        else:
            try:
                data = await extract(text, draft)
            except InvalidCreditTerms:
                state.clear()
                return await send("Montant ou durée négative refusé. Indiquez des valeurs strictement positives.")
            except Exception:
                return await send("Analyse Gemini indisponible. Reformulez ou réessayez plus tard.")
        if data.get("status") is True:
            rows = (await tool(binding))["requests"]
            for i in range(0, len(rows), 40):
                await send("\n".join(r["reference"]+" · "+labels[r["status"]] for r in rows[i:i+40]))
            if not rows:
                await send("Aucune demande.")
            return
        reply = draft.update(data.get("amount"), data.get("months"))
        key = draft.confirmation
        keyboard = Keyboard([[Button("Confirmer", callback_data="y"+key),
                              Button("Annuler", callback_data="n"+key)]]) if key else None
        await send(reply, reply_markup=keyboard)
    except Exception as error:
        if isinstance(error, ValueError) or (isinstance(error, httpx.HTTPStatusError)
                and error.response.status_code in (404, 409, 410)):
            await send("Association absente ou lien invalide. Revenez dans E-Bank.")
        else:
            await send("Service indisponible. Vérifiez /status avant de réessayer.")


if __name__ == "__main__":
    try:
        app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
        app.add_handler(MessageHandler(filters.TEXT, handle))
        app.add_handler(CallbackQueryHandler(handle))
        app.run_polling()
    except Exception:
        sys.exit("Démarrage Telegram impossible. Vérifiez TELEGRAM_BOT_TOKEN et le réseau.")
