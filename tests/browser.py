"""Parcours local avec de nouveaux dossiers fictifs. Aucun jeton sur disque."""
import time
import uuid
import sys
import traceback

def safe_error(kind, value, tb):
    # Playwright peut inclure les en-têtes Authorization dans le texte d’une erreur.
    frame = traceback.extract_tb(tb)
    for item in frame:
        if "tests" in item.filename:
            print(item.name, item.lineno)
    print(kind.__name__)

sys.excepthook = safe_error
from playwright.sync_api import sync_playwright

origin = "http://localhost:4200"


def login(browser, user):
    page = browser.new_page()
    page.set_default_timeout(90000)
    page.goto(origin + "/bank")
    page.get_by_text("Se connecter", exact=True).click()
    page.locator("#username").fill(user)
    page.locator("#password").fill("Demo-" + user + "!")
    with page.expect_request(lambda r: "/api/" in r.url and "credits" in r.url) as request:
        page.locator("#kc-login").click()
    token = request.value.header_value("authorization")
    assert token
    page.get_by_text("Actualiser", exact=True).wait_for()
    return page, {"Authorization": token}


def run(browser):
    page, client = login(browser, "client1")
    api = page.request
    base = origin + "/api/"
    credits = base + "client/credits"
    assert api.get(credits).status == 401
    assert api.get(credits, headers={"Authorization": "Bearer invalid"}).status == 401
    assert api.get(base+"advisor/stats", headers=client).status == 403
    assert api.get(credits+"/"+str(uuid.uuid4()), headers=client).status == 404
    for amount, duration in [(-1, 12), (0, 12), (30, -1), (30, 0)]:
        invalid = dict(amount=amount, durationMonths=duration, confirmed=True, requestId=str(uuid.uuid4()))
        assert api.post(credits, headers=client, data=invalid).status == 400
    page.get_by_text("Nouvelle demande", exact=True).first.click()
    page.locator('[name=amount]').fill("50000")
    page.locator('[name=months]').fill("24")
    page.get_by_text("Vérifier", exact=True).click()
    with page.expect_response(lambda r:r.url == credits and r.request.method == "POST") as created:
        page.get_by_text("Confirmer le dépôt").click()
    assert created.value.ok, created.value.status
    row = created.value.json()
    assert row["status"] == "PENDING" and row["channel"] == "ANGULAR"
    page.locator(".rowitem").filter(has_text=row["reference"]).wait_for()
    print("Dépôt Angular OK", flush=True)
    _, other = login(browser, "client2")
    assert api.get(credits+"/"+row["id"], headers=other).status == 404
    path = base+"advisor/credits/"+row["id"]
    decision = dict(status="ACCEPTED", reason="Dossier complet")
    assert api.put(path, headers=client, data=decision).status == 403
    audit = base+"audit/"+row["reference"]
    assert api.get(audit, headers=client).status == 403
    print("Cloisonnement OK", flush=True)
    advisor, auth = login(browser, "advisor1")
    assert api.put(path, headers=auth, data=dict(status="REFUSED", reason=" ")).status == 400
    assert api.put(path, headers=auth, data=dict(status="ACCEPTED")).status == 400
    advisor.locator(".rowitem").filter(has_text=row["reference"]).click()
    advisor.locator("textarea").fill("Dossier complet")
    advisor.on("dialog", lambda dialog: dialog.accept())
    advisor.get_by_text("Accepter", exact=True).click()
    advisor.get_by_text("Décision enregistrée.").wait_for()
    assert api.put(path, headers=auth, data=decision).status == 409
    stats = api.get(base+"advisor/stats", headers=auth).json()
    assert stats["accepted"] and stats["seconds"] >= 0
    assert not api.get(base+"advisor/stats?to=2000-01-01", headers=auth).json()["accepted"]
    for _ in range(30):
        events = api.get(audit, headers=auth).json()
        alerts = api.get(base+"client/notifications", headers=client).json()
        matching = [a for a in alerts if a["reference"] == row["reference"]]
        if len(events)==2 and matching:
            break
        time.sleep(1)
    assert len(events)==2 and len(matching)==1
    from datetime import datetime
    assert [e["eventType"] for e in events] == ["CreditRequestCreatedEvent", "CreditRequestDecidedEvent"]
    assert events[0]["eventId"] != events[1]["eventId"]
    assert all(e["reference"] == row["reference"] and e["channel"] == "ANGULAR" for e in events)
    assert events[0]["actor"] == row["customerId"]
    updated = api.get(credits+"/"+row["id"], headers=client).json()
    assert events[1]["actor"] == updated["decidedBy"]
    assert events[1]["reason"] == decision["reason"]
    assert datetime.fromisoformat(events[0]["timestamp"]) <= datetime.fromisoformat(events[1]["timestamp"])
    assert api.put(base+"client/notifications/"+str(matching[0]["id"]),headers=client).ok
    print("Décision, statistiques, audit et notification OK", flush=True)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        try:
            run(browser)
        finally:
            browser.close()