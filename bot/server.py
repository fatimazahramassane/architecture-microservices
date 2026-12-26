import os
from mcp.server.fastmcp import FastMCP
from backend import bank
from dialog import valid_amount, valid_months

server = FastMCP("E-Bank")
headers = {"Binding": os.environ["BINDING"]}


@server.tool()
async def create_credit_request(amount: float, durationMonths: int) -> dict:
    """Déposer uniquement le devis confirmé de la session."""
    if not valid_amount(amount) or not valid_months(durationMonths):
        raise ValueError("Montant ou durée invalide")
    if (not os.getenv("CONFIRMED_ID") or str(amount) != os.environ["AMOUNT"]
            or str(durationMonths) != os.environ["MONTHS"]):
        raise ValueError("Confirmation requise")
    row = await bank("POST", "credits", headers=headers.copy(),
                     json=dict(amount=amount, durationMonths=durationMonths,
                               confirmed=True, requestId=os.environ["CONFIRMED_ID"]))
    return {"reference": row["reference"], "status": row["status"]}


@server.tool()
async def get_my_credit_requests() -> dict:
    """Lister les références et statuts de la session."""
    rows = await bank("GET", "credits", headers=headers.copy())
    return {"requests": [dict(reference=r["reference"], status=r["status"]) for r in rows]}


if __name__ == "__main__":
    server.run(transport="stdio")
