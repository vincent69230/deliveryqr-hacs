# DeliveryQR — Intégration Home Assistant (HACS)

🇫🇷 **Français d'abord, English below.**

## 🇫🇷 Français

DeliveryQR est une plaque extérieure sans contact (NFC) + QR code. Le livreur ouvre la consigne en une seconde sans application, récupère l'attestation pré-signée électroniquement en Image HD si besoin et confirme le dépôt en un geste.

Cette intégration Home Assistant (HACS) couvre un périmètre volontairement simple et fiable (**2 événements + 2 actions**) :

### 1. Événements envoyés par DeliveryQR vers Home Assistant (webhook HTTPS signé)

| Événement | Nom technique | Déclenchement |
|---|---|---|
| **Scan** | `qr.scan_succeeded` | QR scanné ou lecture NFC autorisée (immédiatement si pas de code PIN, ou **uniquement après saisie d'un code PIN valide**) |
| **Colis OK** | `delivery.completed` | Dépôt confirmé par le livreur |

Chaque webhook reçu et vérifié (signature `HMAC-SHA256`, tolérance anti-rejeu de 5 minutes) publie un événement `deliveryqr_event` sur le bus Home Assistant.

### 2. Actions pilotables depuis Home Assistant vers DeliveryQR

À l'aide de votre **Jeton de connexion Home Assistant** (créé dans *Compte & Domotique → Home Assistant*) :

- **Modification du statut** : entité `select` **Statut du jour** (`present` / `absent`) et service `deliveryqr.set_daily_status` ;
- **Modification du message de consigne** : entité `text` **Message de consigne** (200 caractères max, retours à la ligne conservés) et service `deliveryqr.set_consigne_message`.

### Sécurité des webhooks
- **En-têtes :** `X-DeliveryQR-Event` et `X-DeliveryQR-Signature: t=<unix>,v1=<hmac_sha256>` (compatibilité `X-DQR-Event` / `X-DQR-Signature`).
- **URL HTTPS publique obligatoire (anti-SSRF) :** Nabu Casa, Cloudflare Tunnel, DuckDNS + TLS ou domaine HTTPS public. Les adresses IP privées/locales et HTTP en clair sont refusés.

### Exemple d'automatisation Home Assistant (YAML)

```yaml
alias: "DeliveryQR — Allumer l'entrée au scan et notifier au dépôt"
triggers:
  - trigger: event
    event_type: deliveryqr_event
    event_data:
      event: qr.scan_succeeded
    id: scan
  - trigger: event
    event_type: deliveryqr_event
    event_data:
      event: delivery.completed
    id: colis_ok
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: scan
        sequence:
          - action: light.turn_on
            target:
              entity_id: light.porche_entree
      - conditions:
          - condition: trigger
            id: colis_ok
        sequence:
          - action: notify.mobile_app_telephone
            data:
              title: "Colis déposé"
              message: "Dépôt confirmé via DeliveryQR."
```

### API REST v1 utilisée
| Méthode | Route | Scope | Rôle |
|---|---|---|---|
| `GET` | `/api/v1/ha/me` | `ha:read` | Vérification du jeton de connexion Home Assistant |
| `GET` / `POST` | `/api/v1/ha/daily-status` | `ha:read` / `ha:write` | Lecture et modification du statut (`present` / `absent`) |
| `GET` / `POST` | `/api/v1/ha/consigne` | `ha:read` / `ha:write` | Lecture et modification du message de consigne |

---

## 🇬🇧 English

DeliveryQR is an outdoor contactless (NFC) + QR plate. Couriers open delivery instructions in one second without installing any app, retrieve the pre-signed HD Image release when needed, and confirm parcel drop-off in one tap.

This Home Assistant (HACS) integration exposes a streamlined **2 events + 2 controls** scope:

### 1. Events pushed from DeliveryQR to Home Assistant
- **Scan** (`qr.scan_succeeded`) — fired strictly after validated access (immediately if no PIN, or after a valid PIN).
- **Parcel OK** (`delivery.completed`) — fired when the courier confirms parcel drop-off.

### 2. Controls from Home Assistant to DeliveryQR
Using your **Home Assistant connection token** (*Account & Smart Home → Home Assistant*):
- **Daily status** (`select` entity `present` / `absent` + `deliveryqr.set_daily_status` service)
- **Delivery instructions message** (`text` entity up to 200 chars + `deliveryqr.set_consigne_message` service)

### Tests
```bash
python3 -m unittest discover -s tests -v
python3 scripts/simulate_scan_to_ha.py
```
