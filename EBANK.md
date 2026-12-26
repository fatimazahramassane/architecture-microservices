# E-Bank | Démonstration locale
MASSANE Fatima-Zahra · Master SDIA, ENSET Mohammedia · Pr. Mohamed YOUSSFI

## Démarrer dans PowerShell

Docker Desktop, Java 21, Maven, Node et npm sont requis. Le script de compilation sélectionne le JDK local 21 lorsqu’il existe. Angular reste en version 19. Le projet Maven à la racine ne regroupe pas les modules.

```powershell
.\build-bank.ps1
.\start.ps1
docker compose --env-file .env --env-file .env.bank ps -a
```

Ouvrir [E-Bank](http://localhost:4200/bank). Attendre le démarrage de Keycloak et l’enregistrement Eureka avant de se connecter. Les comptes locaux sont client1 / Demo-client1!, client2 / Demo-client2! et advisor1 / Demo-advisor1!. Utiliser des profils de navigateur distincts. Le profil ebank de la Gateway désactive ses routes dynamiques. Les modules e-commerce restent lançables avec leurs profils habituels.

Pour activer le bot, renseigner les noms de .env.example dans .env si nécessaire, puis exécuter `.\start.ps1 bot`. Ne pas partager les fichiers .env et .env.bank ni la sortie de docker compose config. Le secret de service est généré au premier lancement et utilisé à l’import du realm. Conserver .env.bank avec le volume PostgreSQL. Keycloak ignore un realm déjà importé. Arrêter uniquement ce projet avec `docker compose --env-file .env --env-file .env.bank stop`.

## Architecture

Angular utilise Keycloak JS avec code et PKCE S256. Nginx transmet /api à la Gateway 8888 interne. Eureka 8761 résout les services par nom. Config Server 9999 utilise le dépôt natif infra/config. Les trois JVM du module bank ont chacune un profil, une base et un rôle PostgreSQL. Le même artefact évite trois copies de la configuration JWT. Chaque service contrôle issuer, signature via JWKS, dates, audience bank-api, rôle et propriété via sub. BOT est réservé aux appels internes OAuth client credentials. Aucun endpoint interne n’est routé par la Gateway.

| Rôle | Opérations |
|---|---|
| CLIENT | GET et POST /api/client/credits, GET /api/client/credits/{id}, GET POST DELETE /api/client/link |
| CLIENT | GET /api/client/notifications et /count, PUT /api/client/notifications/{id} |
| ADVISOR | GET /api/advisor/credits, PUT /api/advisor/credits/{id}, GET /api/advisor/stats?from=AAAA-MM-JJ&to=AAAA-MM-JJ, GET /api/audit/{reference} |

Le dépôt contient amount, durationMonths, confirmed=true et requestId UUID conservé lors des reprises. Une décision contient status et reason. L’UPDATE conditionnel sur PENDING protège la décision concurrente. Le délai moyen en secondes exclut les dossiers en attente. Les bornes de dépôt sont inclusives en UTC.

L’outbox contient le JSON original et sa référence. Après commit, le producteur lit les lignes par séquence, attend l’accusé Kafka puis marque les lignes. Une panne intermédiaire peut doubler un message. Les groupes audit-v1 et notification-v1 enregistrent chacun event_id UNIQUE avec ON CONFLICT DO NOTHING. Le topic credits.v1 a une partition, une réplique et la référence comme clé. Les erreurs transitoires sont réessayées. Un message illisible demande une intervention. Aucun mécanisme haute disponibilité sur ce poste.

## Telegram et MCP

[Spring AI 2](https://docs.spring.io/spring-ai/reference/2.0/getting-started.html) prend en charge Boot 4.1. Le choix Python 3.11 pour le seul bot permet de lancer le SDK MCP en sous-processus sans JVM supplémentaire dans les 5,79 Gio. Google Gen AI reçoit des mots filtrés et quantités fictives. GEMINI_MODEL permet de remplacer gemini-flash-lite-latest. Ne jamais saisir de données réelles. Les références et les décisions proviennent exclusivement du serveur.

Le lien valable cinq minutes remplace le code précédent. Un UPDATE atomique consomme le code. La dissociation invalide le contexte précédent. Le bot accepte uniquement les conversations privées. Le brouillon en mémoire expire après 15 minutes ou redémarrage. Les boutons sont liés à un UUID et à l’association courante. Le processus serveur MCP reçoit par environnement privé l’identifiant opaque de liaison et, pour le dépôt, le devis confirmé et sa clé de reprise. Le transport stdio du SDK fait initialize puis tools/call, sans port réseau. Les outils n’acceptent aucune identité en argument.

| Outil | Entrée | Sortie |
|---|---|---|
| create_credit_request | amount numérique, durationMonths entier | reference, status |
| get_my_credit_requests | objet vide | requests, liste de reference et status |

Les erreurs d’association demandent un nouveau lien. Une indisponibilité laisse le brouillon disponible. Après une réponse incertaine, utiliser /status puis réessayer le même bouton. Le bot écrit le nom de l’outil et la réussite sans contenu métier.

## Séquence vidéo et contrôles

1. Avec client1, vérifier le récapitulatif de 50 000 DH sur 24 mois. Confirmer et noter la référence en attente.
2. Dans Telegram, générer le lien depuis Angular, ouvrir le bot et démarrer. Vérifier le retour dans Angular. Envoyer « Bghit crédit dyal 30000 DH sur 12 mois ». Confirmer et actualiser Angular. Montrer les deux canaux et /status.
3. Avec advisor1, chercher la référence Telegram et filtrer le canal. Accepter avec un motif, actualiser, montrer compteurs et délai, puis exclure la date de dépôt.
4. Tester l’isolation avec client2. Réutiliser un lien consommé, puis un lien expiré après cinq minutes. Tester /cancel avant confirmation et une seconde pression du bouton. Comparer les références et le nombre de dépôts avant et après.
5. Arrêter les notifications, refuser le dossier Angular, vérifier l’audit puis reprendre le consommateur. Rejouer la décision avec le même eventId et actualiser les notifications.

```powershell
docker compose --env-file .env --env-file .env.bank stop -t 45 notification
# Décider dans Angular puis reprendre
docker compose --env-file .env --env-file .env.bank up -d --no-deps notification
.\replay.ps1 -ReferenceId <UUID-sans-EB->
```

6. Dans le détail conseiller, actualiser le journal et comparer les deux acteurs, dates et motif. Le rejeu doit laisser exactement deux lignes pour cette référence.

## Tests

```powershell
mvn -f bank test
python -B -m unittest discover -s bot
python -m pip install --target target/browser playwright
$env:PYTHONPATH="$PWD\target\browser"
python -B tests/browser.py
```

Le test navigateur nécessite Chrome et la pile démarrée. Il crée de vrais dossiers fictifs locaux. Le réseau interne HTTP, Kafka en clair, les mots de passe de démonstration, le mode start-dev et les scripts SQL initiaux sont réservés au poste local. Pour un déploiement partagé, prévoir TLS, rotation des secrets, migrations versionnées et durcissement des comptes.
### Contrôles complémentaires

```powershell
python -B tests/wait.py
python -B tests/browser.py
docker compose --env-file .env --env-file .env.bank build bot
python -B tests/telegram_mcp.py
python -B tests/recovery.py
```

Conserver PYTHONPATH du test navigateur. L’essai MCP exige que client1 ne soit pas déjà associé. Il simule uniquement l’identité Telegram, utilise le transport stdio et les services réels, puis retire le lien fictif. Le test de reprise arrête temporairement le seul consommateur de notifications. Pour vérifier l’extraction Gemini indépendamment, installer les dépendances bot/requirements.txt dans un environnement isolé, exporter GEMINI_API_KEY dans le processus et définir PYTHONPATH vers les dépendances avant de lancer tests/ai.py. Ne jamais joindre les journaux OAuth complets aux rapports.