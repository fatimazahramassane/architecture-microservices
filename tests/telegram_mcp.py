import subprocess
import msvcrt
from pathlib import Path

# Un seul test à la fois peut générer un lien pour client1.
Path("target").mkdir(exist_ok=True)
lock = open("target/link-test.lock", "a+b")
msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
from browser import login, origin, sync_playwright

compose = ["docker","compose","--env-file",".env","--env-file",".env.bank"]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome",headless=True)
    page, auth = login(browser, "client1")
    link = origin+"/api/client/link"
    api = page.request
    assert api.get(link,headers=auth).json() is False, "Compte déjà associé, test ignoré"
    try:
        for expired in (True,False):
            code = api.post(link,headers=auth).json()["code"]
            if expired:
                subprocess.run(compose+["exec","-T","db","psql","-U","credit","-d","credit"],
                    input=f"update binding set expires=now()-interval '1 minute' where code='{code}';",
                    text=True,check=True)
            valid = subprocess.run(compose+["exec","-T","db","psql","-U","credit","-d","credit","-At"],
                input=f"select expires>clock_timestamp() from binding where code='{code}' and telegram is null;",
                text=True,stdout=subprocess.PIPE,check=True)
            assert valid.stdout.strip()==("f" if expired else "t"), "État de liaison inattendu"
            print("Validité vérifiée", not expired, flush=True)
            result = subprocess.run(compose+["run","--rm","-T","--no-deps","-v","./bot:/bot:ro",
                "bot","python","-B","probe.py"]+(["--expired"] if expired else []),
                text=True,input=code+"\n",stdout=subprocess.PIPE,check=True)
            if not expired:
                reference = result.stdout.strip().splitlines()[-1]
                page.get_by_text("Actualiser",exact=True).click()
                page.locator(".rowitem").filter(has_text=reference).wait_for()
                rows = api.get(origin+"/api/client/credits",headers=auth).json()
                record = next(r for r in rows if r["reference"] == reference)
                assert record["channel"] == "TELEGRAM" and record["status"] == "PENDING"
                assert any(r["channel"] == "ANGULAR" and r["customerId"] == record["customerId"] for r in rows)
                _, other = login(browser, "client2")
                assert api.get(origin+"/api/client/credits/"+record["id"], headers=other).status == 404
                _, advisor = login(browser, "advisor1")
                endpoint = origin+"/api/advisor/"
                before = api.get(endpoint+"stats",headers=advisor).json()
                decision = api.put(endpoint+"credits/"+record["id"],headers=advisor,
                                   data=dict(status="ACCEPTED",reason="Simulation Telegram"))
                assert decision.ok and decision.json()["status"] == "ACCEPTED"
                after = api.get(endpoint+"stats",headers=advisor).json()
                assert after["accepted"] == before["accepted"]+1
                assert after["pending"] == before["pending"]-1 and after["seconds"] >= 0
                print("Association, expiration, annulation, doublon et suivi MCP OK")
    finally:
        api.delete(link,headers=auth)
        browser.close()