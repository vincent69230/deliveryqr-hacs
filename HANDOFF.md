# Passation développeur : deliveryqr-hacs, intégration Home Assistant

> Document préparé le 21 décembre 2026 sur la branche proposée `agents/handoff-2026-12-21`. Il sert à reprendre le travail sans confondre constat, objectif et preuve. Aucune fusion, aucun déploiement et aucun appel modèle ne sont autorisés par ce document.

## 1. Objectif final du dépôt

Fournir une intégration HACS fiable pour les événements de scan et le statut du jour, avec clés API scopées, webhooks signés et aucune exposition des consignes du foyer. L’objectif final inclut tests automatisés, validation Home Assistant/HACS, gestion de version et recette de bout en bout sur la préprod.

## 2. Repères figés lors de l’inventaire

- Branche principale : `main` à `9a6a2d96d8d9cad7f90f54a4326f8286fd628ddd` ([voir le commit](https://github.com/vincent69230/deliveryqr-hacs/commit/9a6a2d96d8d9cad7f90f54a4326f8286fd628ddd)).
- Inventaire : 1 branche et aucune PR au moment de l’inventaire. Dépôt public.
- Ces repères doivent être relus avant de créer une branche de travail. Une évolution de `main` impose de réviser les états et les contenus lus.

## 3. État constaté

- Le manifest de custom_components/deliveryqr indique la version 0.1.0 et une intégration cloud_polling avec config_flow.
- Le dépôt public contient une branche main et aucune PR.
- Le code présent couvre config flow, API, coordinator, sensors, binary_sensor, select, services et traductions FR/EN.
- Aucun dossier de tests n’apparaît dans l’inventaire de main. Le README décrit un test manuel de bout en bout sur la préprod.
- La compatibilité avec l’API Symfony actuelle et les exécutions de test n’a pas été revérifiée pendant cette passe.

## 4. Décisions à aligner ou à faire arbitrer

- Ne jamais exposer les consignes du foyer dans cette intégration.
- Présenter scan et statut comme des outils d’information, jamais comme une preuve de livraison.
- Stocker les secrets dans le mécanisme sécurisé de Home Assistant et jamais dans le dépôt ou les logs.

## 5. Priorités de finalisation

| Priorité | Chantier | Action attendue |
| --- | --- | --- |
| P0 | Revoir la sécurité de l’API et des webhooks | Vérifier les périmètres d’autorisation, le stockage de clé, HMAC, rejeu, horodatage, limitation de débit et expurgation des journaux sur le code actuel et l’API cible. |
| P1 | Ajouter les tests automatisés | Couvrir le flux de configuration, le coordinateur, l’API, les capteurs, les services et les webhooks avec des données de test synthétiques. |
| P1 | Exécuter la recette Home Assistant et HACS | Valider installation, redémarrage, capteurs, select, binary_sensor et push signé sur une instance de test. |
| P2 | Préparer une version maintenable | Ajouter un journal des changements et une politique de version et décision sur une éventuelle inclusion HACS par défaut. |

## 6. PR ouvertes et action de finalisation

Aucune PR ouverte n’a été inventoriée pour ce dépôt.

## 7. Cartographie des répertoires

### `custom_components`

- **Rôle** : Composant Home Assistant DeliveryQR et ses entités.
- **État constaté** : Le sous-dossier deliveryqr contient le flux de configuration, l’API, le coordinateur, les entités, les services et les traductions. Version 0.1.0 dans le manifest.
- **Objectif final** : Un composant maintenable, testé et compatible avec les versions Home Assistant et HACS déclarées.
- **Preuve attendue** : Tests automatisés et recette HACS consignés avec versions exactes.
- **Fiche du répertoire** : [`custom_components/README.md`](custom_components/README.md).
- **Prochaines actions** :
  - Revoir api.py, config_flow.py, coordinator.py et les webhooks.
  - Ajouter les tests et la CI de validation.
  - Vérifier les traductions et les libellés de statut.

## 8. Limites de cette passe documentaire

- Aucun test Home Assistant, appel API authentifié ou scan réel n’a été exécuté. Le dépôt est public : ne jamais y committer de clé, webhook secret ou donnée de foyer.

## 9. Méthode de reprise recommandée

1. Relire ce guide, le README racine et la fiche du répertoire concerné.
2. Relever le SHA actuel de `main` et le head actuel de la PR éventuelle. Ne pas travailler sur un repère périmé sans le signaler.
3. Choisir une seule priorité et écrire ses critères d’acceptation avant le code.
4. Créer une branche dédiée depuis la base validée. Ne pas écraser une branche existante.
5. Produire la preuve attendue : tests, compilation, recette, captures ou revue selon le chantier.
6. Ouvrir une PR de revue seulement après avoir vérifié que ses événements ne lancent aucun tick, déploiement ou appel payant.
7. Faire relire par une personne différente de l’auteur. Consigner fait, preuve, écart et prochaine action.
8. Ne fusionner, déployer, publier ou supprimer une branche qu’après une autorisation explicite.

## 10. Sécurité et revue des informations sensibles

- Ne jamais versionner de secret, fichier d’environnement réel, certificat, jeton, donnée de foyer ou identifiant de compte de test.
- Ne pas recopier les anciens handoffs contenant des détails d’infrastructure sans revue de redaction.
- Pour `deliveryqr-symfony`, ne pas ouvrir les fichiers `.env` dans le cadre d’une revue documentaire. Leur audit exige une personne autorisée et une procédure dédiée.
- Pour le dépôt public `deliveryqr-hacs`, ne jamais publier de clé, de secret de webhook ou de donnée de foyer.

## 11. Sources de cadrage

- [BRIEF-projet.md](doclib://01a241eb-cafe-7007-94ad-c66c1468a6ff/9a027359-d33d-44aa-baed-149cb553ae3b)
- [BRIEF-github.md](doclib://01a241eb-cafe-7007-94ad-c66c1468a6ff/8b92e32c-b760-4e10-b9d1-9962429329bf)
- [BRIEF-agents.md](doclib://01a241eb-cafe-7007-94ad-c66c1468a6ff/309e5066-58e7-4453-a881-cbaed4ee1eb2)
- [Décisions produits durables DeliveryQR](knowledge://knowledge/deliveryqr/KNOWLEDGE.md)
- Les liens `doclib://` et `knowledge://` sont des références internes à Vibe, pas des URL publiques. Le repreneur doit transcrire les décisions validées dans un document GitHub avant de s’y fier.
- [Dépôt GitHub deliveryqr-hacs](https://github.com/vincent69230/deliveryqr-hacs).

Les sources historiques décrivent leur date de rédaction. En cas de conflit, ouvrir un registre de décision et demander un arbitrage au lieu de choisir silencieusement une version.
