import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path("bot").resolve()))
from assistant_bot import extract, Draft
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run():
    params = StdioServerParameters(command=sys.executable, args=["-B","bot/server.py"],
        env={"BINDING":"dummy","PYTHONPATH":os.environ["PYTHONPATH"]})
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            assert {t.name for t in (await client.list_tools()).tools} == {
                "create_credit_request","get_my_credit_requests"}
            result = await client.call_tool("create_credit_request",{"amount":50,"durationMonths":2})
            assert result.isError
            print("MCP initialisation, outils et refus sans confirmation OK",flush=True)
    try:
        data = await extract("Je souhaite demander un crédit de 50 000 DH sur 24 mois",Draft("test"))
        assert data["amount"] == 50000 and data["months"] == 24
        print("Gemini OK")
    except Exception as e:
        print("Gemini",type(e).__name__,getattr(e,"code",None))
        sys.exit(1)


asyncio.run(run())