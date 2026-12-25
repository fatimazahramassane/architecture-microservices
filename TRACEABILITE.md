# E-Bank | Matrice provisoire
Périmètre déduit du plan et des phases Git. Les intitulés officiels A à G restent à rapprocher du sujet.

| Exigence | Implémentation repérée | Test et état | Séquence vidéo proposée |
|---|---|---|---|
| Validation du dépôt | CreditRequest.java, Deposit | DepositValidationTest, 3 réussites | Montrer le rapport Maven et les cas limites |
| Identité | Bank.java | HTTP 401 et 403 à vérifier | Ouvrir le tableau conseiller en tant que client |
| Crédit Angular | Credits.java | POST puis GET à vérifier | Déposer puis relever la référence |
| Décision | Credits.java | PUT répété, conflit attendu à vérifier | Accepter puis tenter une seconde décision |
| Kafka | Events.java, Publisher | Reprise après interruption à vérifier | Relancer le courtier et contrôler la livraison |
| Notifications | Notifications, notification.sql | Rejouer un événement, vérifier un seul résultat | Lire la notification et contrôler le compteur |
| Audit | Audit, audit.sql | GET /api/audit/{reference} à vérifier | Montrer le dépôt puis la décision dans le journal |
| Association Telegram | Credits.java | Réutilisation du code à tester | Associer puis révoquer le lien |
| Gemini et MCP | Intégration à confirmer | Dépôt après confirmation à tester | Refuser puis confirmer une demande |
| Bonus Telegram | Suivi à confirmer | Isolation des clients à tester | Consulter le statut avec deux comptes |
