# Démonstration vidéo E-Bank

## Livrable local

Le fichier `EBank_Demonstration_Massane_FatimaZahra.mp4` est le montage final des captures réelles présentes dans `sequences/`. Il est exporté en H.264, 1920 × 1080, 30 images/s, avec des sous-titres français et sans piste audio. `narration_fr.txt` fournit le texte de narration à lire séparément ; aucune voix de synthèse n’est intégrée.

Les enregistrements et le MP4 restent locaux et sont exclus de Git. Ils ne doivent pas être poussés sur GitHub.

## Reproduire le montage

Depuis la racine du dépôt, installer les dépendances Python de validation déjà prévues dans `target/qa-python`, puis exécuter :

```powershell
python -B demo-video/record_scenarios.py --help
./demo-video/finalize.ps1
```

Le script final assemble les fichiers vidéo `.webm`, `.mkv` et `.ts` de `demo-video/sequences/`, applique les sous-titres de `subtitles_fr.srt` et vérifie le décodage du MP4 produit.

## Captures réelles présentes

- `00_intro.webm` : titre et diagramme d’architecture du projet.
- `01_client_confirmation.webm` : authentification client et dépôt Angular.
- `02_telegram.ts` : échange réel avec le bot, confirmation du crédit et commande `/status` réussie.
- `03_conseiller.webm` : connexion conseiller, acceptation et refus avec motifs.
- `03_dashboard_current.webm` : compteurs et demandes issus du backend.
- `03_journal_audit.webm` : historique réel par référence.
- `04_notifications.webm` : notifications affichées dans l’espace client.
- `05_kafka_audit.webm` : preuve issue des bases de données et groupes Kafka actifs.

Le scénario d’arrêt, de reprise et de rejeu idempotent a été validé précédemment par les tests du projet. Il n’a pas été rejoué pendant cette capture. La vidéo montre les comptes et données de démonstration de l’application. Elle n’inclut pas d’enregistrement d’un scénario complet de sécurité ou d’abandon Telegram.

## Capture de Telegram

La capture doit être effectuée uniquement lorsque Telegram Desktop affiche le chat E-Bank Assistant. Démarrer avec `./demo-video/start-capture.ps1 -Name 02_telegram -Telegram`, puis arrêter proprement avec `./demo-video/stop-capture.ps1`. Le fichier MPEG-TS produit reste lisible après l’arrêt.

Ne jamais capturer les secrets, d’autres conversations ou les codes de connexion. Ne pas inclure les séquences de `target/` dans le montage.
