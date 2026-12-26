"""Lance une page E-Bank visible et enregistre sa vidéo avec Playwright."""
from pathlib import Path
import argparse
import os
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
PYTHON_TOOLS = ROOT / "target" / "qa-python"
sys.path.insert(0, str(PYTHON_TOOLS))
import imageio_ffmpeg
PLAYWRIGHT_CACHE = ROOT / "target" / "qa-playwright"
FFMPEG_DIR = PLAYWRIGHT_CACHE / "ffmpeg-1013"
FFMPEG_DIR.mkdir(parents=True, exist_ok=True)
shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), FFMPEG_DIR / "ffmpeg-win64.exe")
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(PLAYWRIGHT_CACHE)
from playwright.sync_api import sync_playwright

SEQUENCES = ROOT / "demo-video" / "sequences"
SEQUENCES.mkdir(parents=True, exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument("--name", required=True)
args = parser.parse_args()
destination = SEQUENCES / (args.name + ".webm")
work = SEQUENCES / (".playwright-" + args.name)
if destination.exists():
    raise SystemExit("Cette séquence existe déjà.")
if work.exists():
    raise SystemExit("Une prise Playwright interrompue existe déjà.")
work.mkdir()

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", headless=False, args=["--start-maximized"])
    context = browser.new_context(
        no_viewport=True,
        record_video_dir=str(work),
        record_video_size={"width": 1920, "height": 1080},
    )
    bank = context.new_page()
    bank.goto((ROOT / "demo-video" / "title.html").as_uri(), wait_until="domcontentloaded")
    bank.bring_to_front()
    print("Chrome E-Bank visible. Le titre ouvre l’application après douze secondes.")
    print("Ctrl+C ferme Playwright et enregistre la vidéo originale de cette séquence.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        context.close()
        shutil.copy2(bank.video.path(), destination)
        shutil.rmtree(work)
        browser.close()
