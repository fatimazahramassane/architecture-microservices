# Contrats HTTP et MCP

Base navigateur `http://localhost:4200/api`. En-tête Authorization Bearer avec jeton Keycloak destiné à bank-api. Les identités viennent du claim sub.

| Rôle | Méthode et chemin | Résultat |
|---|---|---|
| CLIENT | POST /client/credits | amount décimal positif, durationMonths entier positif, requestId UUID stable et confirmed true. Retour du dossier |
| CLIENT | GET /client/credits et /client/credits/{id} | Liste personnelle ou détail |
| CLIENT | POST, GET, DELETE /client/link | Générer un code, vérifier ou révoquer |
| CLIENT | GET /client/notifications et /client/notifications/count | Liste et compteur non lu |
| CLIENT | PUT /client/notifications/{id} | Marquer comme lue |
| ADVISOR | GET /advisor/credits | Dossiers des deux canaux |
| ADVISOR | PUT /advisor/credits/{id} | status ACCEPTED ou REFUSED et reason de 1 à 500 caractères |
| ADVISOR | GET /advisor/stats?from=2026-01-01&to=2026-12-31 | Bornes incluses sur dépôt, moyenne en secondes |
| ADVISOR | GET /audit/{reference} | Événements par ordre de réception |

400 indique une saisie invalide, 401 une authentification absente ou invalide, 403 un rôle insuffisant, 404 un dossier client inaccessible et 409 une décision concurrente ou un rejeu incohérent.

Le bot démarre un processus FastMCP par appel et négocie une session stdio. Le contexte de liaison et la confirmation sont transmis par environnement au processus. Le modèle ne reçoit aucun jeton et ne peut choisir le propriétaire. Le serveur obtient un jeton client credentials et appelle /internal/credits. La passerelle ne publie pas ces routes.

| Outil | Entrée JSON | Sortie |
|---|---|---|
| create_credit_request | `{"amount":50000,"durationMonths":24}` | reference et status |
| get_my_credit_requests | `{}` | requests, tableau de couples reference et status |

Une confirmation absente ou des termes différents bloquent la création. Une nouvelle tentative conserve le même UUID. En cas de panne consulter /status avant de recommencer. Les traces MCP indiquent le nom de l’outil et la réussite.
