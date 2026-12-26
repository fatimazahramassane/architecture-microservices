# Suivi
Inventaire terminé. Branche dédiée créée. Six services Spring, Angular 19, aucun module crédit existant. Java 21 local sélectionné.

## Validation du dépôt de crédit
Java 21, mvn -B -ntp -f bank/pom.xml test. DepositValidationTest a réussi ses trois tests, sans erreur ni exclusion. Les contrôles HTTP et les traitements distribués restent à vérifier.
Contrats de crédit et contraintes Jakarta validés. Compilation propre du module local sous Java 21, quatre tests réussis dont trois sur le dépôt.
Dialogue Telegram local. Trois tests réussis avec python -B -m unittest discover -s bot -p test_confirmation.py -v. Le transport Telegram et MCP restent à vérifier.
Crédit, association et décision. Quatre tests Java réussis après séparation du service métier et du dépôt JDBC. Autorisations HTTP à valider en intégration.
Kafka. Compilation et tests unitaires Java réussis. Rejeu et reprise à vérifier en environnement Docker.

## Vérifications complémentaires
- Compilation Java 21 des quatre JAR et compilation Angular 19 réussies. Avertissements Angular sur le budget initial et quatre sélecteurs Bootstrap.
- 4 tests Java et 6 tests Python réussis.
- tests/ai.py vérifie initialize, tools/list, tools/call et le refus sans confirmation sur le vrai SDK MCP. Extraction Gemini vérifiée pour 50 000 DH sur 24 mois avec gemini-flash-lite-latest.
- Compose validé avec config -q, volume Kafka corrigé et démarrage des conteneurs lancé. Vérifications de bout en bout en cours.

Exclusions vérifiées avec git check-ignore pour les environnements, les caches Python et Angular, node_modules et target.
npm run build réussi. Avertissements sur le budget initial de 500 ko et quatre sélecteurs Bootstrap.
Six tests Python réussis. Telegram getMe et extraction Gemini via tests/ai.py réussis. Initialisation MCP, liste des outils et refus sans confirmation validés. Aucun message Telegram envoyé.
gateway-service testé avec Maven et Java 21, un test de contexte réussi.
Configuration Compose validée. Scripts PowerShell analysés et check-environment exécuté. Premier test Chrome bloqué au démarrage de Keycloak.
Après redéploiement, le dossier inconnu retourne 404 et les entrées invalides 400. Scripts analysés, sélection des services vérifiée, arrêt automatique avant reconstruction non exécuté.
Chrome réel et services Docker. Dépôt Angular, validations HTTP, isolement des clients, décision, statistiques, filtre, événements et lecture de notification réussis après reprise.
Test MCP réussi après deux échecs 410 lors des essais concurrents. Identifiant Telegram fictif, expiration, code consommé, abandon du brouillon, confirmation répétée, suivi réel, visibilité Angular, décision et compteurs vérifiés.

Quatre contrôles supplémentaires sur le gestionnaire Telegram réussis avec transport simulé (tests/conversation.py). Les traces des tests navigateur sont limitées après constat que les exceptions Playwright pouvaient inclure les en-têtes de la session de démonstration.
Parcours étendu réussi via tests/telegram_mcp.py avec Gemini réel en français et darija, clics simulés, confirmation répétée et services Docker réels. Quatre tests simulés distincts réussis dans tests/conversation.py.
Reprise et rejeu réussis après correction de Compose. Vérification indépendante avec tests/check_replay.py réussie, un exemplaire du même événement par base.

Scénario F réussi après reprise. tests/recovery.py puis tests/check_replay.py ont confirmé la déduplication dans les bases des deux consommateurs après acquittement Kafka.
Guide vidéo, sept diagrammes Mermaid, SVG, matrice A à I et projet de Pull Request rédigés. Validation Telegram depuis un téléphone encore requise.


2026-12-26 — Capture locale : scripts de démarrage et d’arrêt FFmpeg limités au chat Telegram, sortie MPEG-TS et assemblage MKV/WebM/TS. Analyse PowerShell sans erreur et python -B demo-video/record_browser.py --help réussis. Aucune capture finale n’est validée à ce stade ; le chat Telegram doit être au premier plan pour enregistrer /status réellement.
2026-12-26 — Démonstration finale enregistrée. Telegram Desktop a été capturé sur le seul chat E-Bank Assistant ; la commande /status a réussi selon confirmation de l’utilisatrice. Captures Playwright réelles : dépôt Angular, décisions conseiller, dashboard, journal d’audit et notifications. Capture Kafka issue de lectures réelles des bases et groupes consommateurs ; 25 événements outbox envoyés, 11 notifications avec 11 eventId distincts et 25 lignes d’audit avec 25 eventId distincts au moment de la capture. Le rejeu idempotent a déjà été validé auparavant et n’a pas été relancé.

MP4 local : demo-video/EBank_Demonstration_Massane_FatimaZahra.mp4, durée 00:03:01.27, H.264 1920×1080 à 30 i/s, sans piste audio. Vérification FFmpeg du décodage intégral réussie ; échantillons d’image contrôlés. Les sous-titres français et le script de narration texte sont présents ; aucune narration audio n’a été générée. Les vidéos sources et le MP4 restent exclus de Git.
2026-12-26 — Correction ciblée du bot Telegram : le signe négatif était conservé dans le texte filtré, mais Gemini pouvait normaliser -5000 en 5000. Un précontrôle déterministe rejette maintenant toute valeur négative avant l’appel à Gemini ; la validation Draft et le serveur MCP refusent aussi montant <= 0, montant non fini/hors précision ou durée non entière/non positive. Le Credit Service garde Bean Validation @Positive et la contrainte SQL ; test ajouté pour durée négative.

Tests ciblés réussis : 9 tests Python dans l’image bot (validation de saisie, Draft et garde MCP, cas valides et invalides) ; 3 tests DepositValidationTest Java. Le cas négatif est bloqué avant Gemini ; aucun appel réel à Gemini/Telegram n’a été fait par les tests. Image bot reconstruite et conteneurs bot et credit recréés ; les deux sont en état Up. Aucune modification des fichiers .env/.env.bank. Le dossier local non suivi capture/ a été laissé intact.
2026-12-26 — README principal refondu en français, avec présentation de MASSANE Fatima-Zahra, Master SDIA à l’ENSET Mohammedia, architecture réelle, démarrage, documentation et fonctionnalités E-Bank. Deux captures d’écran réelles extraites des clips bruts (client et dashboard conseiller) ont été ajoutées dans docs/screenshots ; le schéma SVG existant est intégré. Liens locaux des images vérifiés. Aucun test applicatif relancé pour ce changement de documentation.