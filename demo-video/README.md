# Enregistrement de démonstration E-Bank

Les sources de capture et le MP4 final restent sur le poste et sont exclus de Git. Chrome est enregistré par Playwright. Telegram Desktop est capturé uniquement dans une région de l’écran correspondant au chat du bot. Le script refuse de démarrer si Telegram n’est pas au premier plan. FFmpeg portable provient de `target/qa-python` via `imageio-ffmpeg`.

## Enregistrement

1. Démarrer le projet et le bot avec `./start.ps1`, puis `./start.ps1 bot`. Vérifier `./scripts/health-check.ps1`.
2. Pour le titre et les parcours Angular, lancer `python -B demo-video/record_browser.py --name 01_client`. Exécuter le dépôt Angular réel, vérifier la référence et arrêter avec Ctrl+C dans la console. Le clip est `demo-video/sequences/01_client.webm`.
3. Pour l’échange Telegram réel, afficher Telegram Desktop et le chat E-Bank Assistant au premier plan. Lancer `./demo-video/start-capture.ps1 -Name 02_telegram -Telegram`. Montrer le vrai parcours puis arrêter avec `./demo-video/stop-capture.ps1`. Le flux MPEG-TS local reste lisible après l’arrêt.
4. Pour le conseiller, lancer `python -B demo-video/record_browser.py --name 03_conseiller`, se connecter avec `advisor1`, montrer les statistiques et traiter des demandes avec motif. Arrêter avec Ctrl+C.
5. Ajouter les séquences réelles manquantes sous des noms ordonnés (`04_kafka.ts`, `05_securite.webm`, etc.). Ne montrer ni secrets, ni conversations sans lien avec le bot, ni QR de connexion.
6. Ajuster les horaires de `subtitles_fr.srt` à la durée réelle, puis lancer `./demo-video/finalize.ps1`.

## Sortie

Le MP4 final est sous-titré, exporté en 1920×1080 et sans musique. `narration_fr.txt` contient le texte d’accompagnement. Les fichiers vidéo originaux et les captures d’écran sont conservés localement. Ne publier aucun clip de démonstration sur GitHub.
