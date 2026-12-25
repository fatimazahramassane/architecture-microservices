# Matrice des exigences

Les numéros de minute renvoient au [guide vidéo](DEMO_VIDEO.md). Les résultats observés figurent dans [TESTS.md](TESTS.md). Une procédure manuelle ne vaut pas preuve d’exécution.

| Scénario | Implémentation | Vérification | Vidéo |
|---|---|---|---|
| A. Dépôt, référence, PENDING et événement | bank.ts, Credits, CreditService, CreditRepository, Publisher | browser.py puis audit de la référence | 01–02 |
| B. Association, Gemini, confirmation et dépôt MCP | Credits.link/consume, assistant_bot.py, dialog.py, server.py | ai.py, telegram_mcp.py et échange Telegram réel manuel | 02–05 |
| C. Décision et statistiques communes | Credits.stats, CreditRepository.decide, bank.html | browser.py, puis décision sur B et filtres manuels | 05–07 |
| D. JWT, rôles, propriété, expiration et réutilisation | Bank.java, realm.json, Credits | browser.py, telegram_mcp.py | 02–03 et 09–10 |
| E. Annulation et confirmation répétée | Draft, handle, contrainte customer_id/request_id | test_confirmation.py, probe.py et contrôle outbox manuel | 03–05 |
| F. Panne, reprise et déduplication | Publisher, Notifications, notification.sql | recovery.py, replay.ps1 | 06–09 |
| G. Journal protégé et idempotent | Audit, audit.sql, bank.html | browser.py, recovery.py et comparaison des champs | 07–09 |
| H. Suivi limité au client | get_my_credit_requests, Credits.status | probe.py et comparaison manuelle avec client2 | 10–11 |
| I. Contraintes, dossier inconnu et décision finale | CreditRequest.java, CreditRepository, Credits.detail | DepositValidationTest, RulesTest et browser.py | 05–06 et 09–10 |
| Infrastructure et conservation de l’existant | docker-compose.yml, gateway-service, main.ts | check-environment.ps1, health-check.ps1, ouvrir / et /bank | 00–01 |
