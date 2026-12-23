# DeliveryQR — Intégration Home Assistant (HACS)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=vincent69230&repository=deliveryqr-hacs&category=integration)

## Connexion en 3 clics (une seule clé)

Aucun webhook à configurer, aucune redirection de port ni abonnement Nabu Casa requis :

1. **Installer dans HACS** : cliquez sur le bouton ci-dessus (ou ajoutez `https://github.com/vincent69230/deliveryqr-hacs` dans HACS → *Intégrations*), téléchargez **DeliveryQR** puis redémarrez Home Assistant.
2. **Copier votre clé** : dans votre espace DeliveryQR (**Compte & Domotique → Home Assistant**), cliquez sur **Générer ma clé Home Assistant**.
3. **Coller la clé dans Home Assistant** : allez dans **Paramètres → Appareils et services → Ajouter une intégration → DeliveryQR** et collez votre clé. C'est terminé.

## Ce qui apparaît automatiquement dans votre appareil DeliveryQR

- **Statut du jour** (`select` : `present` / `absent`) — basculez automatiquement entre *Présent* et *Absent* quand vous quittez ou rentrez à la maison ;
- **Message de consigne** (`text`, 200 caractères max) — adaptez la consigne affichée au livreur ;
- **Passage livreur** (`event` : `scan` / `colis_ok`, ainsi que `deliveryqr_event` sur le bus) — déclenchez vos automatisations dès qu'un livreur scanne votre plaque ou confirme le dépôt du colis.

> **Fonctionne partout :** sur un Home Assistant local (`192.168.x.x`) sans accès externe grâce à la synchronisation directe, et en push instantané automatique dès qu'une adresse HTTPS externe (Nabu Casa / domaine personnel) est détectée par Home Assistant.

---

## English — 3-click setup (single key)

1. Install **DeliveryQR** via **HACS** (`https://github.com/vincent69230/deliveryqr-hacs`) and restart Home Assistant.
2. Generate and copy your **Home Assistant key** in DeliveryQR (**Account & Smart Home → Home Assistant**).
3. In Home Assistant (**Settings → Devices & Services → Add Integration → DeliveryQR**), paste your key. Done!

Automatically exposes **Daily status** (`present` / `absent`), **Delivery instructions** (`text`), and **Courier activity** (`scan` / `colis_ok`), working out-of-the-box even on local-only Home Assistant instances without Nabu Casa or port forwarding.
