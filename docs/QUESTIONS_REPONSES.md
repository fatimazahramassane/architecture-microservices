# Questions pour la soutenance

**Pourquoi conserver le sujet Keycloak ?** Le nom affiché peut changer. Le serveur associe chaque demande au sujet vérifié dans le realm E-Bank.

**Comment prévenir deux décisions ?** La mise à jour exige encore PENDING. Une seule transaction gagne, la suivante reçoit 409.

**Pourquoi deux groupes Kafka ?** Chaque groupe conserve ses positions de lecture et reçoit le flux complet. Une panne des notifications laisse l’audit fonctionner.

**Pourquoi deux identifiants techniques ?** requestId déduplique une tentative de dépôt pour un client. eventId déduplique la livraison d’un événement chez chaque consommateur.

**Que se passe-t-il si le bot redémarre ?** Le brouillon en mémoire disparaît. Le client peut consulter /status pour vérifier les dossiers réellement enregistrés.

**Pourquoi Python ?** Le bot existant emploie ensemble les SDK Google Gen AI, python-telegram-bot et MCP. Le processus stdio isole chaque session. Spring AI 2.0 est compatible avec Boot 4.1. Le choix conserve le travail existant et évite une JVM supplémentaire.
