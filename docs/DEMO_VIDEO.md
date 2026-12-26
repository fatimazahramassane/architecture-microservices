# Démonstration E-Bank

Avant la capture, exécuter les commandes du [guide](../EBANK.md) et attendre la réussite de scripts/health-check.ps1. Ouvrir trois profils Chrome isolés. Masquer le fichier .env, les mots de passe, les jetons, les codes d’association et les notifications personnelles. Utiliser exclusivement les comptes fictifs. Les étapes ci-dessous sont un scénario à filmer.

| Temps | Action | Preuve à montrer |
|---|---|---|
| 00–01 min | Présenter [l’architecture](ARCHITECTURE.md) et docker compose ps | Services séparés, trois bases métier et deux groupes Kafka |
| 01–02 min | client1 ouvre /bank, remplit 50 000 DH et 24 mois, vérifie puis confirme | Référence A, statut En attente, canal Angular |
| 02–03 min | Depuis la page Telegram ouvrir le lien en privé puis actualiser | Association réussie, identité issue de Keycloak |
| 03–04 min | Envoyer /credit, saisir 20 000 DH puis 12 mois, annuler et actualiser Angular | Aucun nouveau dossier. Vérifier aussi le nombre d’événements dans l’outbox |
| 04–05 min | Envoyer « Bghit crédit dyal 30000 DH sur 12 mois », confirmer puis réessayer le bouton | Trace MCP, une seule référence B et deux canaux pour client1 |
| 05–06 min | advisor1 recherche B, filtre Telegram et la période du jour, affiche le détail | Compteurs avant décision. Montrer le refus du motif vide |
| 06–07 min | Arrêter les notifications, accepter B avec un motif fictif, actualiser le tableau | Décision définitive, compteurs et délai moyen recalculés |
| 07–08 min | Consulter le journal B, comparer les deux acteurs, dates, motifs, référence et canal | Deux événements distincts. L’audit fonctionne pendant la panne |
| 08–09 min | Relancer les notifications. Actualiser client1, lire la notification, rejouer le même événement | Un seul message, deux entrées d’audit, compteur non lu mis à jour |
| 09–10 min | Montrer les tests d’accès client2 et de rôles. Refuser A avec motif | 401, 403, 404 et conflit 409 au second traitement |
| 10–11 min | Envoyer /status puis dissocier Telegram | Références et statuts issus du deuxième outil, puis accès refusé |

```powershell
.\scripts\stop-notifications.ps1
# Décider B et consulter son audit avant de reprendre
.\scripts\start-notifications.ps1
# Saisir la référence complète avec le préfixe EB-
$ref = Read-Host 'Reference'
.\scripts\replay-event.ps1 -ReferenceId ($ref -replace '^EB-', '')
```

Pour le contrôle avant et après annulation, comparer les résultats sur une base de démonstration sans autre activité.

```powershell
docker compose --env-file .env --env-file .env.bank exec -T db psql -U credit -d credit -c "select count(*) from outbox"
```

Placer les captures réelles anonymisées dans docs/screenshots/ après vérification.
