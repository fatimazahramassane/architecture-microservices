"""Arrêt contrôlé, reprise puis rejeu d'une décision fictive."""
import subprocess
import time
import uuid
from browser import login, origin, sync_playwright

compose = ["docker","compose","--env-file",".env","--env-file",".env.bank"]


def wait_until(condition):
    for _ in range(120):
        if condition():
            return
        time.sleep(2)
    raise AssertionError("Délai dépassé")


def sql(statement):
    return subprocess.check_output(compose+["exec","-T","db","psql","-U","credit","-d","credit",
        "-At","-c",statement], text=True).strip()


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    page, client = login(browser, "client1")
    _, advisor = login(browser, "advisor1")
    api = page.request
    root = origin+"/api/"
    body = dict(amount=27000,durationMonths=36,requestId=str(uuid.uuid4()),confirmed=True)
    row = api.post(root+"client/credits",headers=client,data=body).json()
    assert api.post(root+"client/credits",headers=client,data=body).json()["id"] == row["id"]
    ref = row["reference"]

    def count():
        r = api.get(root+"client/notifications",headers=client)
        return sum(x["reference"]==ref for x in r.json()) if r.ok else -1

    try:
        subprocess.run(compose+["stop","-t","45","notification"],check=True)
        assert api.put(root+"advisor/credits/"+row["id"],headers=advisor,
                       data=dict(status="REFUSED",reason="Dossier fictif incomplet")).ok
        audit = root+"audit/"+ref
        wait_until(lambda: len(api.get(audit,headers=advisor).json())==2)
    finally:
        subprocess.run(compose+["up","-d","--no-deps","notification"],check=True)
    wait_until(lambda: count()==1)
    event = api.get(audit,headers=advisor).json()[1]["eventId"]
    condition = f"payload::jsonb->>'eventId'='{uuid.UUID(event)}'"
    assert "UPDATE 1" in sql(f"update outbox set sent=false where {condition}")
    wait_until(lambda: sql(f"select sent from outbox where {condition}")=="t")
    time.sleep(10)
    assert count()==1 and len(api.get(audit,headers=advisor).json())==2
    print("Reprise et rejeu sans doublon OK")
    browser.close()