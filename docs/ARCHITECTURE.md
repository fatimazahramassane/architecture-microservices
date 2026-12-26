# Architecture E-Bank

[Schéma vectoriel SVG](architecture.svg)

```mermaid
flowchart LR
 A[Angular 19] --> G[NGINX et API Gateway]
 A --> K[Keycloak]
 T[Telegram] --> B[Bot Python]
 B --> AI[Gemini]
 B -->|stdio| M[Serveur MCP]
 M -->|OAuth BOT| C[Credit Service]
 B -->|association| C
 G --> C
 G --> N[Notification Service]
 G --> U[Audit Service]
 G --> E[Eureka]
 C --> E
 C --> S[Config Server]
 C --> K
 C --> D[(credit et outbox)]
 C -->|clé référence| F[Kafka KRaft]
 F --> N --> P[(notification)]
 F --> U --> H[(audit)]
 K --> I[(identity)]
```

Les profils credit, notification et audit lancent trois JVM séparées. PostgreSQL héberge quatre bases. Les tables métier et la boîte d’envoi sont écrites dans la même transaction. Après validation, le producteur attend l’accusé Kafka avant de marquer l’événement envoyé. Une panne entre ces étapes peut provoquer une nouvelle livraison. Les consommateurs utilisent une contrainte unique sur event_id. Un courtier unique ne fournit aucune réplication. Les tentatives illimitées peuvent bloquer une partition sur un message invalide.

## Dépôt Angular
```mermaid
sequenceDiagram
 Client->>Angular: Montant, durée puis confirmation
 Angular->>Gateway: POST avec JWT et requestId
 Gateway->>Credit: Demande
 Credit->>PostgreSQL: Crédit et événement atomiques
 Credit-->>Angular: Référence et statut PENDING
```

## Association
```mermaid
sequenceDiagram
 Angular->>Gateway: POST client/link avec JWT
 Gateway->>Credit: Code pour le sujet authentifié
 Credit-->>Angular: UUID valable cinq minutes
 Angular-->>Telegram: Lien profond ouvert par le client
 Telegram->>Bot: /start avec code
 Bot->>Credit: Code et identifiant Telegram avec rôle BOT
 Credit->>Credit: Consommer une fois et créer la liaison
 Angular->>Gateway: Vérifier la liaison
```

## Dépôt Telegram
```mermaid
sequenceDiagram
 Telegram->>Bot: Demande en langage naturel
 Bot->>Credit: Vérifier la liaison
 Bot->>Gemini: Termes filtrés
 Gemini-->>Bot: Montant et durée
 Bot-->>Telegram: Récapitulatif
 Telegram->>Bot: Bouton Confirmer
 Bot->>MCP: create_credit_request
 MCP->>Credit: POST interne authentifié
 Credit-->>MCP: Référence
 MCP-->>Bot: Résultat structuré
 Bot-->>Telegram: Référence réelle
```

## Décision
```mermaid
sequenceDiagram
 Conseiller->>Gateway: PUT avec motif
 Gateway->>Credit: JWT ADVISOR
 Credit->>PostgreSQL: UPDATE si PENDING
 alt Première décision
 Credit->>PostgreSQL: Insérer événement dans outbox
 Credit-->>Conseiller: Décision
 else Déjà traité
 Credit-->>Conseiller: HTTP 409
 end
```

## Notification
```mermaid
sequenceDiagram
 Credit->>Kafka: Décision sur credits.v1
 Kafka->>Notifications: Groupe notification-v1
 Notifications->>PostgreSQL: Insérer si eventId inédit
 Angular->>Gateway: GET client/notifications
 Gateway->>Notifications: Filtrer par sujet
```

## Audit
```mermaid
sequenceDiagram
 Kafka->>Audit: Groupe audit-v1, dépôt et décision
 Audit->>PostgreSQL: Ignorer les eventId déjà présents
 Conseiller->>Gateway: GET audit par référence
 Gateway->>Audit: JWT ADVISOR
 Audit-->>Conseiller: Chronologie en lecture seule
```
