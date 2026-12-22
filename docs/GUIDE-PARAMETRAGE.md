# Guide de paramétrage — DeliveryQR × Home Assistant (HACS)

Ce guide explique comment installer et utiliser l’intégration **DeliveryQR** dans **Home Assistant** (périmètre simplifié : **2 événements + 2 contrôles**).

---

## 1. Prérequis

- **Home Assistant** `2024.1.0+` & **HACS** `1.34.0+`
- Un compte **DeliveryQR** actif
- *(Pour les événements temps réel `Scan` et `Colis OK`)* Une **URL HTTPS publique** pointant vers Home Assistant (Nabu Casa, Cloudflare Tunnel, DuckDNS + TLS). Les adresses privées/locales (`192.168.x.x`, `localhost`, `http://`) sont bloquées par la protection anti-SSRF.

---

## 2. Générer votre Jeton de connexion Home Assistant

1. Connectez-vous à votre espace abonné DeliveryQR.
2. Ouvrez **Compte & Domotique → Home Assistant**.
3. Dans l’encart **Jeton de connexion Home Assistant**, cliquez sur **Générer un jeton** et copiez immédiatement la valeur affichée une seule fois.

---

## 3. Configurer l’intégration dans Home Assistant

1. Allez dans **Paramètres → Appareils et services → Ajouter une intégration → DeliveryQR**.
2. Renseignez :
   - **Jeton de connexion Home Assistant** : le jeton généré à l’étape 2 ;
   - **URL du service DeliveryQR** : ex. `https://test.delivery-qr.com` (préprod) ;
   - **ID du webhook** *(optionnel)* : ex. `deliveryqr-foyer` (expose `/api/webhook/deliveryqr-foyer`) ;
   - **Secret HMAC du webhook** *(optionnel)* : le secret affiché lors de l’ajout du webhook dans DeliveryQR.

---

## 4. Périmètre fonctionnel (2 contrôles + 2 événements)

### Actions pilotables depuis Home Assistant vers DeliveryQR

| Entité / Service | Type | Rôle |
|---|---|---|
| **Statut du jour** / `deliveryqr.set_daily_status` | `select` | Bascule votre statut entre `present` (*Présent*) et `absent` (*Absent — Dépôt autorisé*) |
| **Message de consigne** / `deliveryqr.set_consigne_message` | `text` | Modifie le message de consigne affiché au livreur (200 caractères max, retours à la ligne conservés) |

### Événements envoyés par DeliveryQR vers Home Assistant (`deliveryqr_event`)

| Événement | Nom technique | Déclenchement |
|---|---|---|
| **Scan** | `qr.scan_succeeded` | QR scanné ou lecture NFC autorisée (après code PIN valide le cas échéant) |
| **Colis OK** | `delivery.completed` | Dépôt confirmé par le livreur |

---

## 5. Exemple d’automatisation (absence automatique)

```yaml
alias: "DeliveryQR — Basculer en mode absent au départ du domicile"
triggers:
  - trigger: state
    entity_id: zone.home
    to: "0"
actions:
  - action: deliveryqr.set_daily_status
    data:
      status: absent
  - action: deliveryqr.set_consigne_message
    data:
      message: |-
        Bonjour,
        Merci de déposer le colis dans le coffre sous le porche.
```
