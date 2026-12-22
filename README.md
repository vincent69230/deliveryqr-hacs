# DeliveryQR — intégration Home Assistant (HACS)

🇫🇷 **Français d'abord, English below.**

## 🇫🇷 Français

📘 **[Guide complet de paramétrage (installation HACS, clé API, webhooks HMAC, exemples YAML & dépannage)](docs/GUIDE-PARAMETRAGE.md)**

DeliveryQR : un QR code physique collé à l'adresse du foyer. Le livreur scanne, lit les consignes en moins de 3 s **sans compte**, et le foyer est notifié. Cette intégration Home Assistant expose :

- le **dernier scan** (date/heure) ;
- le nombre de **scans du jour / 7 j / 30 j** ;
- un **binary_sensor « statut du jour »** (présent/absent), réglé dans le dashboard DeliveryQR ;
- un **binary_sensor « scan récent (< 10 min) »** ;
- la vérification cryptographique des **webhooks HMAC-SHA256** (anti-rejeu 5 min) publiés sur le bus HA (`deliveryqr_event`).

⚠️ Conformément aux CGV, le scan et le statut sont des **outils d'information, jamais une preuve de livraison**.

### Événements webhooks canoniques (réussis uniquement)

| Événement | Déclenchement |
|---|---|
| `qr.scan_succeeded` | **Uniquement après accès validé** (immédiatement si pas de PIN, ou **uniquement après saisie d'un PIN valide** — jamais sur un écran PIN verrouillé ni un PIN erroné) |
| `delivery.completed` | Livraison simple enregistrée (`deposited`, `absent`, `problem`) |
| `delivery.message_sent` | Message livreur envoyé |
| `signature.requested` | Demande de signature à distance créée |
| `signature.validated` | Remise contre signature validée (OTP ou décharge manuscrite) |

### Sécurité des webhooks
- **En-têtes principaux :** `X-DeliveryQR-Event` et `X-DeliveryQR-Signature: t=<unix>,v1=<hmac_sha256>` (compatibilité ascendante `X-DQR-Event` / `X-DQR-Signature`).
- **Signature :** `HMAC-SHA256(secret, "<timestamp>.<raw_json_body>")`, tolérance anti-rejeu de **5 minutes** (`300 s`).
- **URL HTTPS publique obligatoire (anti-SSRF) :** utilisez Nabu Casa, Cloudflare Tunnel, DuckDNS + TLS ou votre domaine HTTPS public. Les adresses IP privées, locales (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `::1`, etc.) et HTTP non chiffrés sont bloqués à l'enregistrement et à chaque livraison.

### Exemple d'automatisation Home Assistant (YAML)

```yaml
alias: "DeliveryQR — Allumer le porche sur scan réussi"
trigger:
  - platform: event
    event_type: deliveryqr_event
    event_data:
      event: qr.scan_succeeded
action:
  - service: light.turn_on
    target:
      entity_id: light.porche_entree
  - service: notify.mobile_app_telephone
    data:
      title: "Livreur devant le portail"
      message: "QR DeliveryQR validé pour {{ trigger.event.data.member_name | default('le foyer') }}."
```

### API v1 utilisée (préprod `https://test.delivery-qr.com`)
| Méthode | Route | Scope | Rôle |
|---|---|---|---|
| GET | `/api/v1/ha/me` | `ha:read` | infos du compte lié à la clé |
| GET | `/api/v1/ha/scan-events?limit=` | `ha:read` | événements de scan paginés |
| GET | `/api/v1/ha/daily-status` | `ha:read` | statut du jour |
| POST | `/api/v1/ha/daily-status` | `ha:write` | écrire le statut du jour |
| GET/POST/DELETE | `/api/v1/ha/webhooks` | `ha:read`/`ha:write` | webhooks HA HTTPS signés HMAC-SHA256 |

Authentification : `Authorization: Bearer dqr_test_…`. Clés stockées hashées (SHA-256), révocables, scopées. Rate limit : 60 req/min.

### Test d'enregistrement de webhook (HTTPS public uniquement)

```bash
curl -X POST https://test.delivery-qr.com/api/v1/ha/webhooks \
  -H "Authorization: Bearer dqr_test_XXXX" -H "Content-Type: application/json" \
  -d '{"url":"https://votre-instance-ha.example.com/api/webhook/deliveryqr-test"}'
```

---

## 🇬🇧 English

DeliveryQR: a physical QR code at the household entrance. Couriers scan and read instructions in under 3 s **without an account**, and the household is notified.

### Canonical webhook events (succeeded events only)
- `qr.scan_succeeded` (fired **only after validated access** — immediately if no PIN, or strictly after a valid PIN; never on a locked PIN screen or wrong PIN)
- `delivery.completed`
- `delivery.message_sent`
- `signature.requested`
- `signature.validated`

Headers: `X-DeliveryQR-Event` and `X-DeliveryQR-Signature: t=<unix>,v1=<hmac_sha256>` (legacy `X-DQR-Event` / `X-DQR-Signature` supported). Public `https://` URLs only (anti-SSRF enforced at registration and DNS resolution time). Replay tolerance: 5 minutes (`300 s`).

### Tests & Simulation
```bash
python3 -m unittest discover -s tests -v
python3 scripts/simulate_scan_to_ha.py
```
