# Guide rapide — DeliveryQR × Home Assistant

## Installation & connexion en 1 minute

1. **HACS** → ajoutez et téléchargez l’intégration **DeliveryQR** (`https://github.com/vincent69230/deliveryqr-hacs`), puis redémarrez Home Assistant.
2. Dans votre espace abonné DeliveryQR (**Compte & Domotique → Home Assistant**), cliquez sur **Générer ma clé Home Assistant** puis **Copier la clé**.
3. Dans Home Assistant (**Paramètres → Appareils et services → Ajouter une intégration → DeliveryQR**), collez votre clé et validez.

C’est tout : aucun webhook, aucune ouverture de port et aucun accès distant (Nabu Casa / DuckDNS) ne sont nécessaires.

---

## Automatiser depuis l’interface visuelle Home Assistant

Ouvrez **Paramètres → Appareils et services → DeliveryQR** puis cliquez sur **+ Automatisation** :

- **Quand vous quittez la maison** → passez **Statut du jour** sur `absent` ;
- **Quand vous rentrez** → repassez **Statut du jour** sur `present` ;
- **Quand Passage livreur détecte `scan` ou `colis_ok`** → allumez le porche ou envoyez une notification sur votre téléphone.
