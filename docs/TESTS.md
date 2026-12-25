# Validation locale

Exécuter depuis la racine dans PowerShell. Les scripts ajoutent des crédits fictifs persistants. Utiliser une seule session de test à la fois, particulièrement pour le code Telegram à usage unique. Fermer les autres tests sur client1 avant le lancement.

```powershell
$env:JAVA_HOME = "$HOME\.jdks\openjdk-21.0.2"
mvn -B -ntp -f bank/pom.xml test
mvn -B -ntp -f gateway-service/pom.xml test
python -B -m unittest discover -s bot -v
python -m pip install --target target/qa-python playwright
$env:PYTHONPATH = "$PWD\target\qa-python"
.\scripts\health-check.ps1
.\scripts\test-api.ps1
docker compose --env-file .env --env-file .env.bank build bot
python -B tests/telegram_mcp.py
python -B tests/recovery.py
```

Le test navigateur utilise Chrome installé, trois contextes indépendants et les comptes de démonstration. Le test MCP exige client1 sans association et un dépôt Angular préalable. Il simule un identifiant Telegram et force l’expiration d’un code de test en SQL. Keycloak, le transport stdio, les outils et les API sont réels. Le script de reprise arrête puis redémarre le conteneur notification du projet. Il rejoue la ligne de l’outbox sans modifier son contenu.

## Vérification IA isolée

```powershell
python -m pip install --target target/py -r bot/requirements.txt
$env:PYTHONPATH = "$PWD\target\py"
$env:GEMINI_API_KEY = ((Get-Content .env | Where-Object { $_ -match '^GEMINI_API_KEY=' }) -split '=',2)[1].Trim('"',"'")
python -B tests/ai.py
```

## Résultats observés

- Quatre tests Java du module bank, un test de contexte Gateway et six tests Python réussis.
- Compilation Angular réussie avec avertissements de taille et sélecteurs Bootstrap.
- API Telegram getMe validée. Extraction Gemini validée par tests/ai.py sur la phrase fictive de 50 000 DH sur 24 mois. Un premier appel libre hors application n’avait pas produit exactement le JSON attendu.
- Initialisation MCP, découverte des deux outils et refus sans confirmation vérifiés.
- Les erreurs initiales de démarrage 502 et 503 ont laissé place à 200 pour la découverte OIDC et 401 pour les routes protégées sans jeton.
- Le premier essai de dossier inconnu renvoyait 403. Après correction du dispatch interne, le test a obtenu 404. Le contrôle de l’audit a ensuite expiré après remplacement du JAR partagé. Les deux consommateurs ont été recréés.
- Voir [le suivi](../PROGRESS.md) pour les reprises. Une session utilisateur Telegram réelle avec clic sur les boutons reste distincte du test MCP automatisé.

### Gestionnaire Telegram
La commande `python -B tests/conversation.py` utilise le même PYTHONPATH que tests/ai.py. Elle ne nécessite pas de secret. Les quatre tests ont réussi avec un transport simulé. Ils vérifient la collecte progressive, le clic obligatoire, le double clic, l’annulation, le changement de liaison et le refus des conversations de groupe. Les tests MCP exécutés séparément ont utilisé la vraie API de crédit.
## Reprises vérifiées

- tests/browser.py a réussi sous Chrome. Dépôt Angular, réponses 400, 401, 403, 404 et 409, consultation limitée au client, décision, statistiques, dates et acteurs du journal, notification et lecture.
- tests/telegram_mcp.py a réussi après deux essais concurrents en échec sur le code à usage unique. Un verrou Windows protège le test. Gemini a extrait les paramètres en français et en darija. Les clics Telegram sont simulés. Le code expiré, le rejeu du lien, le brouillon annulé, la confirmation répétée, le suivi, le rattachement au même client, le refus d’accès à client2 et la décision du conseiller sont couverts.
- tests/conversation.py a réussi ses quatre tests avec dépendances simulées. Utiliser le même PYTHONPATH que pour tests/ai.py.
- tests/recovery.py a réussi après correction du redémarrage Compose. Le consommateur arrêté a récupéré la décision. Après rejeu du même eventId, il reste une notification et deux entrées dans la chronologie de la demande.
- Le contrôle direct des bases après la reprise comptait 8 identifiants distincts pour 8 notifications et 18 identifiants distincts pour 18 lignes d’audit. Ces totaux sont propres à cette exécution.

Les essais automatisés ne vérifient pas le clic sur le lien profond depuis le téléphone ni la livraison Telegram sur un compte humain. Le test de suivi interroge la liaison fictive de client1. La comparaison avec un second compte Telegram reste manuelle.

### Résultats après redéploiement

Chrome a validé le dépôt Angular, les statuts 400, 401, 403, 404 et 409, les droits, la décision, les statistiques, le filtre de dépôt et les champs du journal. Le scénario tests/recovery.py a validé la reprise du consommateur après une décision prise hors ligne et le rejeu sans doublon. Pour contrôler indépendamment les bases après ce scénario, exécuter `python -B tests/check_replay.py`. Il republie le dernier refus local avec le même identifiant et vérifie une ligne pour cet événement dans chacune des deux bases de consommation. Cette vérification a réussi.