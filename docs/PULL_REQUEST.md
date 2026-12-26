# E-Bank — Dépôt multicanal et suivi des demandes de crédit

Branche source `feature/ebank-credit-mcp`, destination `main`.

## Changements

- Réutilisation des modules Angular, Gateway, Config et Discovery.
- Dépôt authentifié depuis Angular ou le chatbot, décision unique et statistiques par période.
- Association Telegram à usage unique, extraction Gemini et deux outils MCP via stdio.
- Publication Kafka depuis une outbox PostgreSQL, notification et journal d’audit dédupliqués.
- Scripts PowerShell et tests fonctionnels sur comptes locaux fictifs.

## Vérification avant fusion

Consulter [les résultats](TESTS.md), [les scénarios A à I](REQUIREMENTS_TRACEABILITY.md) et [la démonstration](DEMO_VIDEO.md). Vérifier le parcours depuis le téléphone de l’étudiante et l’absence de données privées dans les captures. Les comptes de démonstration et le réseau interne sont réservés au poste local.

Aucune fusion sans validation de MASSANE Fatima-Zahra.
