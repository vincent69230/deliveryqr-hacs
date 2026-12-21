# custom_components

## Passation : rôle, état et objectif final

- **Rôle** : Composant Home Assistant DeliveryQR et ses entités.
- **État constaté au 21 décembre 2026** : Le sous-dossier deliveryqr contient le flux de configuration, l’API, le coordinateur, les entités, les services et les traductions. Version 0.1.0 dans le manifest.
- **Objectif final** : Un composant maintenable, testé et compatible avec les versions Home Assistant et HACS déclarées.
- **Prochaines actions** :
  - Revoir api.py, config_flow.py, coordinator.py et les webhooks.
  - Ajouter les tests et la CI de validation.
  - Vérifier les traductions et les libellés de statut.
- **Preuve attendue avant de considérer le chantier terminé** : Tests automatisés et recette HACS consignés avec versions exactes.

[Consulter le guide central de passation du dépôt](../HANDOFF.md).
