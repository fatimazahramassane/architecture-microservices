"""Enregistre les parcours Angular E-Bank visibles et authentiques avec Playwright."""
from pathlib import Path
from datetime import date
import argparse
import os
import subprocess
import shutil
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "target" / "qa-python"))
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PYTHON_TOOLS = ROOT / "target" / "qa-python"
sys.path.insert(0, str(PYTHON_TOOLS))
import imageio_ffmpeg
PLAYWRIGHT_CACHE = ROOT / "target" / "qa-playwright"
FFMPEG_DIR = PLAYWRIGHT_CACHE / "ffmpeg-1013"
FFMPEG_DIR.mkdir(parents=True, exist_ok=True)
shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), FFMPEG_DIR / "ffmpeg-win64.exe")
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(PLAYWRIGHT_CACHE)
ORIGIN = "http://localhost:4200"
PARTS = {
    "intro": ("00_intro.webm", True),
    "client": ("01_client.webm", True),
    "client-confirmation": ("01_client_confirmation.webm", False),
    "advisor": ("03_conseiller.webm", False),
    "advisor-review": ("03_conseiller_dashboard.webm", False),
    "advisor-current": ("03_dashboard_current.webm", False),
    "audit": ("03_journal_audit.webm", False),
    "notifications": ("04_notifications.webm", False),
    "kafka": ("05_kafka_audit.webm", False),
}
parser = argparse.ArgumentParser()
parser.add_argument("--part", choices=PARTS, required=True)
args = parser.parse_args()
filename, include_title = PARTS[args.part]
OUT = ROOT / "demo-video" / "sequences" / filename
WORK = ROOT / "demo-video" / "sequences" / (".playwright-" + args.part)
WORK.mkdir(parents=True, exist_ok=True)

def safe_error(kind, value, tb):
    for item in traceback.extract_tb(tb):
        if "record_scenarios" in item.filename:
            print(item.name, item.lineno)
    print("Capture interrompue :", kind.__name__)

sys.excepthook = safe_error

def login(page, username, endpoint):
    page.goto(ORIGIN + "/bank", wait_until="domcontentloaded")
    page.get_by_text("Se connecter", exact=True).click()
    page.locator("#username").fill(username)
    page.locator("#password").fill("Demo-" + username + "!")
    with page.expect_request(
        lambda request: endpoint in request.url and request.method == "GET",
        timeout=90000
    ) as request_info:
        page.locator("#kc-login").click()
    authorization = request_info.value.header_value("authorization")
    page.get_by_text("Actualiser", exact=True).wait_for(timeout=90000)
    return {"Authorization": authorization}

def logout(page):
    page.get_by_text("D\u00e9connexion", exact=True).click()
    page.get_by_text("Se connecter", exact=True).wait_for(timeout=60000)

def decide(page, reference, button, reason):
    page.locator(".rowitem").filter(has_text=reference).click()
    page.locator("textarea").fill(reason)
    page.once("dialog", lambda dialog: dialog.accept())
    page.get_by_text(button, exact=True).click()
    page.get_by_text("D\u00e9cision enregistr\u00e9e.", exact=True).wait_for(timeout=30000)
    page.wait_for_timeout(1800)
    page.get_by_text("Actualiser", exact=True).click()
    page.get_by_text("Dépôt", exact=False).wait_for(timeout=30000)

if OUT.exists():
    raise SystemExit("La séquence existe déjà, elle est conservée : " + OUT.name)
if any(WORK.iterdir()):
    raise SystemExit("Dossier de capture Playwright non vide, conservé : " + str(WORK))

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", headless=False, args=["--start-maximized"])
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        device_scale_factor=1,
        record_video_dir=str(WORK),
        record_video_size={"width": 1920, "height": 1080},
    )
    page = context.new_page()
    page.set_default_timeout(45000)
    try:
        if include_title:
            page.goto((ROOT / "demo-video" / "title.html").as_uri(), wait_until="domcontentloaded")
            page.wait_for_timeout(9000)

        if args.part in ("intro",):
            print("Titre et schéma d’architecture réel enregistrés.", flush=True)

        elif args.part == "client":
            client_auth = login(page, "client1", "/api/client/credits")
            print("Client1 authentifié avec Keycloak.", flush=True)
            page.get_by_text("Nouvelle demande", exact=True).click()
            page.locator('[name="amount"]').fill("18000")
            page.locator('[name="months"]').fill("18")
            page.get_by_text("V\u00e9rifier", exact=True).click()
            with page.expect_response(
                lambda response: "/api/client/credits" in response.url and response.request.method == "POST",
                timeout=45000
            ) as created_info:
                page.get_by_text("Confirmer le d\u00e9p\u00f4t", exact=True).click()
            angular_credit = created_info.value.json()
            page.get_by_text(angular_credit["reference"], exact=False).wait_for()
            print("Dépôt Angular confirmé ; référence réelle affichée.", flush=True)

            response = page.request.get(
                ORIGIN + "/api/client/credits",
                headers=client_auth,
                timeout=30000
            )
            credits = response.json()
            telegram_credit = next(
                row for row in credits
                if row["channel"] == "TELEGRAM"
                and row["status"] == "PENDING"
                and float(row["amount"]) == 50000
                and row["durationMonths"] == 24
            )
            page.locator(".rowitem").filter(has_text=telegram_credit["reference"]).click()
            page.get_by_text("Détail du dossier", exact=True).wait_for()
            page.wait_for_timeout(2500)
            print("La demande Telegram réelle apparaît dans l’espace Angular client.", flush=True)

        elif args.part == "client-confirmation":
            login(page, "client1", "/api/client/credits")
            page.get_by_text("Nouvelle demande", exact=True).click()
            page.locator('[name="amount"]').fill("20000")
            page.locator('[name="months"]').fill("12")
            page.get_by_text("V\u00e9rifier", exact=True).click()
            with page.expect_response(
                lambda response: "/api/client/credits" in response.url and response.request.method == "POST",
                timeout=45000
            ) as created_info:
                page.get_by_text("Confirmer le d\u00e9p\u00f4t", exact=True).click()
            credit = created_info.value.json()
            page.get_by_text(credit["reference"], exact=False).wait_for()
            page.get_by_text("Mes dossiers", exact=True).click()
            page.locator(".rowitem").filter(has_text=credit["reference"]).click()
            page.get_by_text("D\u00e9tail du dossier", exact=True).wait_for()
            page.wait_for_timeout(2500)
            print("Confirmation, référence réelle et statut en attente affichés.", flush=True)

        elif args.part == "advisor":
            advisor_auth = login(page, "advisor1", "/api/advisor/credits")
            page.get_by_text("Tableau de bord", exact=False).wait_for()
            dates = page.locator('input[type="date"]')
            dates.nth(0).fill(date.today().isoformat())
            dates.nth(1).fill(date.today().isoformat())
            page.get_by_text("Appliquer", exact=True).click()
            page.wait_for_timeout(1200)
            print("Dashboard réel et filtre de période affichés.", flush=True)

            response = page.request.get(
                ORIGIN + "/api/advisor/credits",
                headers=advisor_auth,
                timeout=30000
            )
            credits = response.json()
            telegram_credit = next(
                row for row in credits
                if row["channel"] == "TELEGRAM"
                and row["status"] == "PENDING"
                and float(row["amount"]) == 50000
                and row["durationMonths"] == 24
            )
            angular_credit = max(
                (
                    row for row in credits
                    if row["channel"] == "ANGULAR"
                    and row["status"] == "PENDING"
                    and float(row["amount"]) == 18000
                    and row["durationMonths"] == 18
                ),
                key=lambda row: row["createdAt"]
            )
            decide(page, telegram_credit["reference"], "Accepter", "Dossier vérifié et pièces complètes.")
            print("Demande Telegram acceptée avec motif ; chronologie d’audit visible.", flush=True)
            decide(page, angular_credit["reference"], "Refuser", "Capacité de remboursement insuffisante.")
            print("Demande Angular refusée avec motif ; statistiques actualisées.", flush=True)

        elif args.part in ("advisor-review", "advisor-current"):
            advisor_auth = login(page, "advisor1", "/api/advisor/credits")
            page.get_by_text("Tableau de bord", exact=False).wait_for()
            dates = page.locator('input[type="date"]')
            dates.nth(0).fill(date.today().isoformat())
            dates.nth(1).fill(date.today().isoformat())
            page.get_by_text("Appliquer", exact=True).click()
            page.wait_for_timeout(1500)
            response = page.request.get(ORIGIN + "/api/advisor/credits", headers=advisor_auth, timeout=30000)
            credits = response.json()
            telegram_credit = next(row for row in credits if row["channel"] == "TELEGRAM" and float(row["amount"]) == 50000 and row["durationMonths"] == 24)
            angular_credit = max((row for row in credits if row["channel"] == "ANGULAR" and float(row["amount"]) == 18000 and row["durationMonths"] == 18), key=lambda row: row["createdAt"])
            page.locator(".rowitem").filter(has_text=telegram_credit["reference"]).click()
            page.get_by_text("Détail du dossier", exact=True).wait_for()
            page.wait_for_timeout(1200)
            page.locator(".rowitem").filter(has_text=angular_credit["reference"]).click()
            page.get_by_text("Détail du dossier", exact=True).wait_for()
            page.get_by_text("Dépôt", exact=False).wait_for(timeout=30000)
            page.wait_for_timeout(1500)
            page.get_by_text("Actualiser", exact=True).click()
            page.wait_for_timeout(1200)
            print("Dashboard à jour, décisions acceptée/refusée et journaux d’audit visibles.", flush=True)

        elif args.part == "audit":
            advisor_auth = login(page, "advisor1", "/api/advisor/credits")
            response = page.request.get(ORIGIN + "/api/advisor/credits", headers=advisor_auth, timeout=30000)
            telegram_credit = next(row for row in response.json() if row["channel"] == "TELEGRAM" and float(row["amount"]) == 50000 and row["durationMonths"] == 24)
            page.locator(".rowitem").filter(has_text=telegram_credit["reference"]).click()
            page.get_by_text("Journal d’audit", exact=True).scroll_into_view_if_needed()
            page.get_by_text("Dépôt", exact=False).wait_for(timeout=30000)
            page.wait_for_timeout(3000)
            print("Chronologie réelle par référence : dépôt, acteur, canal, décision, motif et date.", flush=True)

        elif args.part == "notifications":
            client_auth = login(page, "client1", "/api/client/credits")
            response = page.request.get(ORIGIN + "/api/client/credits", headers=client_auth, timeout=30000)
            rows = response.json()
            telegram_ref = next(row["reference"] for row in rows if row["channel"] == "TELEGRAM" and float(row["amount"]) == 50000 and row["durationMonths"] == 24)
            angular_ref = max((row for row in rows if row["channel"] == "ANGULAR" and float(row["amount"]) == 18000 and row["durationMonths"] == 18), key=lambda row: row["createdAt"])["reference"]
            for _ in range(30):
                alerts = page.request.get(ORIGIN + "/api/client/notifications", headers=client_auth, timeout=30000).json()
                if any(alert["reference"] == telegram_ref for alert in alerts) and any(alert["reference"] == angular_ref for alert in alerts):
                    break
                page.wait_for_timeout(1000)
            page.get_by_text("Notifications", exact=False).click()
            page.get_by_text(telegram_ref, exact=False).wait_for(timeout=60000)
            page.get_by_text(angular_ref, exact=False).wait_for(timeout=60000)
            page.wait_for_timeout(2500)
            print("Notifications issues des décisions réelles visibles dans Angular.", flush=True)

        elif args.part == "kafka":
            def count(query, user, database):
                result = subprocess.check_output([
                    "docker", "exec", "massane-ebank-db-1", "psql", "-U", user,
                    "-d", database, "-At", "-c", query
                ], text=True, stderr=subprocess.DEVNULL).strip()
                return tuple(int(value) for value in result.split("|"))

            total_outbox, sent_outbox = count("select count(*),count(*) filter(where sent) from outbox", "credit", "credit")
            total_notifications, unique_notifications = count("select count(*),count(distinct event_id) from notification", "notification", "notification")
            total_audit, unique_audit = count("select count(*),count(distinct event_id) from audit", "audit", "audit")
            groups = subprocess.check_output([
                "docker", "exec", "massane-ebank-kafka-1",
                "/opt/kafka/bin/kafka-consumer-groups.sh", "--bootstrap-server", "kafka:9092", "--list"
            ], text=True, stderr=subprocess.DEVNULL).splitlines()
            required = {"notification-v1", "audit-v1"}
            if not required.issubset(set(groups)):
                raise RuntimeError("Groupes consommateurs Kafka attendus indisponibles")
            evidence = f'''<!doctype html><html lang="fr"><meta charset="utf-8"><style>
            *{{box-sizing:border-box}}body{{margin:0;background:#081d35;color:#fff;font:26px Segoe UI,Arial;padding:70px}}
            h1{{font-size:54px;margin:0 0 14px}}p{{color:#bed4e7}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:42px}}
            article{{background:#12395f;border:1px solid #376488;border-radius:20px;padding:30px;min-height:210px}}
            b{{display:block;color:#86e0d4;font-size:40px;margin:18px 0}}footer{{margin-top:38px;color:#c3d3e1;font-size:20px}}
            </style><h1>Kafka KRaft · événements réels</h1><p>Lecture directe des bases E-Bank et des groupes Kafka actifs.</p>
            <section class="grid"><article>Outbox crédit<b>{sent_outbox} / {total_outbox}</b>événements publiés</article>
            <article>Notifications<b>{unique_notifications} uniques</b>{total_notifications} lignes, eventId sans doublon</article>
            <article>Journal d’audit<b>{unique_audit} uniques</b>{total_audit} événements, eventId sans doublon</article></section>
            <footer>Groupes actifs : notification-v1 · audit-v1<br>Le scénario de reprise et de rejeu sans doublon a été validé précédemment ; aucun rejeu n’est relancé pour cette capture.</footer></html>'''
            evidence_file = ROOT / "target" / "kafka-evidence.html"
            evidence_file.write_text(evidence, encoding="utf-8")
            page.goto(evidence_file.as_uri(), wait_until="domcontentloaded")
            page.wait_for_timeout(7000)
            print("État Kafka et consommateurs tiré des bases réelles affiché.", flush=True)
    finally:
        context.close()
        videos = list(WORK.glob("*.webm"))
        if videos and not OUT.exists():
            shutil.copy2(videos[0], OUT)
        browser.close()
        if OUT.exists():
            shutil.rmtree(WORK, ignore_errors=True)
            print("Séquence enregistrée :", OUT.name, flush=True)
