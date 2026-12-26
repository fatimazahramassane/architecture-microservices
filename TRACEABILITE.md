# E-Bank | Inventaire initial

Consulter la [matrice de vérification](docs/REQUIREMENTS_TRACEABILITY.md).
Les contrôles supplémentaires H et I couvrent le suivi Telegram et les validations.

| Exigence | Implémentation repérée | Test et état | Séquence vidéo proposée |
|---|---|---|---|
| Validation du dépôt | CreditRequest.java, Deposit | DepositValidationTest, 3 réussites | Montrer le rapport Maven et les cas limites |
| Identité | Bank.java | 401 et 403 vérifiés | Ouvrir le tableau conseiller en tant que client |
| Crédit Angular | Credits.java | POST puis GET validés | Déposer puis relever la référence |
| Décision | Credits.java | PUT répété, conflit 409 vérifié | Accepter puis tenter une seconde décision |
| Kafka | Events.java, Publisher | Reprise du consommateur vérifiée | Relancer le consommateur et contrôler la livraison |
| Notifications | Notifications, notification.sql | Événement rejoué, une seule notification | Lire la notification et contrôler le compteur |
| Audit | Audit, audit.sql | GET /api/audit/{reference} validé | Montrer le dépôt puis la décision dans le journal |
| Association Telegram | Credits.java | Réutilisation refusée | Associer puis révoquer le lien |
| Gemini et MCP | assistant_bot.py et server.py | Dépôt MCP confirmé, messagerie simulée | Refuser puis confirmer une demande |
| Bonus Telegram | get_my_credit_requests | Suivi MCP et isolation API validés | Consulter le statut avec deux comptes |
