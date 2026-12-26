<div align="center">

# E-Bank

### Plateforme de demandes de crédit sur une architecture microservices

**MASSANE Fatima-Zahra**<br>
Master SDIA — ENSET Mohammedia<br>
Encadré par **Pr. Mohamed Youssfi**

</div>

---

## Présentation

E-Bank prolonge le dépôt pédagogique `architecture-microservices` avec un parcours de crédit sécurisé. Un client peut créer et suivre ses demandes depuis l’application Angular ou le bot Telegram. Un conseiller consulte les dossiers, prend une décision motivée et retrouve la chronologie dans le journal d’audit.

Les deux canaux s’appuient sur le même service de crédit, la même identité Keycloak et les mêmes événements Kafka. Le bot utilise Gemini pour comprendre le texte et un serveur MCP réel pour appeler les outils métier après confirmation explicite.

## Aperçu de l’application

### Architecture

![Schéma de l’architecture E-Bank](docs/architecture.svg)

### Dépôt d’un crédit côté client

Capture extraite d’une session réelle de l’application : référence backend, montant, durée et statut.

![Espace client et demande de crédit](docs/screenshots/client-credit-confirmation.jpg)

### Tableau de bord conseiller

Les compteurs et le délai de traitement sont chargés depuis le backend.

![Tableau de bord conseiller E-Bank](docs/screenshots/advisor-dashboard.jpg)

## Fonctionnalités

### Espace client

- Connexion OpenID Connect via Keycloak.
- Dépôt Angular avec récapitulatif et confirmation.
- Association à usage unique du compte Telegram.
- Consultation des demandes, statuts et notifications.
- Dépôt par conversation Telegram après confirmation explicite.
- Commande `/status` servie par l’outil MCP de consultation.

### Espace conseiller

- Vue des demandes des deux canaux.
- Statistiques par période : demandes en attente, acceptées, refusées et délai moyen.
- Recherche et filtres par référence, statut et canal.
- Décision avec motif obligatoire.
- Consultation du journal d’audit par référence.

### Architecture événementielle et sécurité

- Service de crédit avec PostgreSQL et publication via outbox transactionnelle.
- Événements Kafka de dépôt et de décision, avec la référence comme clé.
- Services indépendants de notification et d’audit ; déduplication par `eventId`.
- API sécurisées par JWT, rôles `CLIENT`, `ADVISOR` et identité issue du jeton.
- Serveur MCP en transport stdio ; l’identité et la confirmation sont contrôlées par l’application.
- Validation des montants et durées côté bot, MCP et Credit Service.

## Architecture et technologies

| Composant | Technologies |
|---|---|
| Interface | Angular 19, TypeScript, Bootstrap 5 |
| Authentification et rôles | Keycloak 26, OpenID Connect, OAuth 2.0, JWT |
| Services bancaires | Java 21, Spring Boot 4.1.1, Spring Cloud 2025.1.3 |
| Données | PostgreSQL 16, bases dédiées aux composants bancaires |
| Événements | Apache Kafka en mode KRaft, outbox transactionnelle |
| Assistant | Python 3.11, Google Gen AI SDK, python-telegram-bot, SDK MCP |
| Infrastructure | Docker Compose, NGINX, Eureka, Spring Cloud Config |

Le dépôt conserve aussi son socle e-commerce historique : `customer-service`, `inventory-service`, `billing-service`, `gateway-service`, `discovery-service`, `config-service` et `ecom-client-ang`. Le profil bancaire Compose lance les composants nécessaires à E-Bank.

## Démarrage local

### Prérequis

- Docker Desktop avec Docker Compose.
- JDK 21, Maven, Node.js et npm.
- Python 3.11 pour les outils et tests locaux.
- Accès réseau pour télécharger les images et dépendances au premier lancement.

### Configuration privée

Sur un nouveau clone, créer le fichier local à partir du modèle :

```powershell
Copy-Item .env.example .env
```

Renseigner localement `GEMINI_API_KEY` et `TELEGRAM_BOT_TOKEN` dans `.env`. `GEMINI_MODEL` est configurable ; le modèle par défaut est `gemini-flash-lite-latest`. Ne jamais publier `.env`, `.env.bank`, jetons ou clés. Le script de démarrage crée `.env.bank` au premier lancement ; conserver ce fichier avec le volume PostgreSQL.

### Compiler et lancer

Depuis la racine du dépôt, dans PowerShell :

```powershell
.\build-bank.ps1
.\start.ps1
.\scripts\health-check.ps1
```

Pour démarrer aussi le bot Telegram :

```powershell
.\start.ps1 bot
```

Les interfaces disponibles sont :

- Application E-Bank : <http://localhost:4200/bank>
- Keycloak : <http://localhost:18080>

Les comptes locaux de démonstration et les étapes détaillées figurent dans [EBANK.md](EBANK.md). Les identifiants présentés dans ce guide sont réservés à l’environnement local.

Pour arrêter les composants de cette pile :

```powershell
.\scripts\stop.ps1
```

## Tests et démonstration

Les commandes et résultats vérifiés sont décrits dans [docs/TESTS.md](docs/TESTS.md) et [PROGRESS.md](PROGRESS.md). Pour les scénarios manuels, la matrice de couverture et les limites connues, consulter [docs/REQUIREMENTS_TRACEABILITY.md](docs/REQUIREMENTS_TRACEABILITY.md).

Le montage MP4 de démonstration et les sources vidéo restent locaux et ne sont pas inclus dans Git. Le déroulé est disponible dans [docs/DEMO_VIDEO.md](docs/DEMO_VIDEO.md) ; le texte de narration se trouve dans `demo-video/narration_fr.txt` sur le poste où la vidéo a été produite.

## Documentation

- [Guide d’installation et de démonstration](EBANK.md)
- [Architecture détaillée et séquences](docs/ARCHITECTURE.md)
- [API HTTP et outils MCP](docs/API.md)
- [Exigences et traçabilité](docs/REQUIREMENTS_TRACEABILITY.md)
- [Tests et résultats](docs/TESTS.md)
- [Scénario vidéo](docs/DEMO_VIDEO.md)
- [Questions de soutenance](docs/QUESTIONS_REPONSES.md)

## Structure du dépôt

```text
architecture-microservices/
├── bank/                 # Crédit, notifications et audit Spring Boot
├── bot/                  # Bot Telegram et serveur MCP
├── config-service/       # Configuration Spring Cloud
├── discovery-service/    # Registre Eureka
├── gateway-service/      # API Gateway
├── customer-service/     # Service client historique
├── inventory-service/    # Service catalogue historique
├── billing-service/      # Service de facturation historique
├── ecom-client-ang/      # Frontend Angular réutilisé
├── infra/                # Compose, Keycloak, NGINX et configuration
├── docs/                 # Architecture, API, tests et captures réelles
├── scripts/              # Vérification, santé, arrêt et rejeu Kafka
├── EBANK.md              # Guide détaillé du parcours E-Bank
└── README.md
```

---

**Projet académique — Master SDIA, ENSET Mohammedia**<br>
**Étudiante : MASSANE Fatima-Zahra · Encadrant : Pr. Mohamed Youssfi**
