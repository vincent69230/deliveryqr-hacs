# Guide de paramétrage — DeliveryQR × Home Assistant (HACS)

Ce guide explique étape par étape comment installer, configurer, simuler et dépanner l’intégration **DeliveryQR** dans **Home Assistant**.

> **Rappel important :** Conformément aux CGV DeliveryQR, le scan du QR code et le statut du jour sont des **outils d’information**, jamais une preuve juridique de livraison.

---

## 1. Prérequis

- **Home Assistant** : version `2024.1.0` ou supérieure
- **HACS** : version `1.34.0` ou supérieure (si vous passez par HACS)
- Un compte **DeliveryQR** actif (en préprod : `https://test.delivery-qr.com`)
- *(Optionnel, uniquement pour les webhooks temps réel)* Une **URL HTTPS publique** pointant vers votre instance Home Assistant :
  - Nabu Casa (`https://<id>.ui.nabu.casa`),
  - Cloudflare Tunnel (`https://ha.votredomaine.fr`),
  - DuckDNS + certificat TLS valide.

> Les adresses locales ou privées (`http://`, `localhost`, `127.0.0.1`, `192.168.x.x`, `10.x.x.x`, `172.16.x.x`, `::1`) sont **systématiquement bloquées** par la protection anti-SSRF de DeliveryQR.

---

## 2. Installation de l’intégration dans Home Assistant

1. Ouvrez **HACS** dans Home Assistant.
2. Cliquez sur le menu **⋮** (en haut à droite) → **Dépôts personnalisés** (*Custom repositories*).
3. Ajoutez :
   - **Dépôt** : `https://github.com/vincent69230/deliveryqr-hacs`
   - **Type** : **Intégration** (*Integration*)
4. Cliquez sur **Ajouter**, puis recherchez **DeliveryQR** dans HACS et cliquez sur **Télécharger**.
5. **Redémarrez Home Assistant**.

---

## 3. Créer une clé API dans DeliveryQR

1. Connectez-vous à votre tableau de bord DeliveryQR (préprod : `https://test.delivery-qr.com`).
2. Ouvrez l’onglet **Compte & HA** (section **Clés API**).
3. Créez une clé avec les droits nécessaires :
   - `ha:read` *(obligatoire)* : lire le dernier scan, les compteurs et le statut du jour ;
   - `ha:write` *(recommandé)* : modifier le statut du jour (`present` / `absent`) depuis Home Assistant et gérer les webhooks par API.
4. **Copiez immédiatement la clé** (`dqr_test_…` en préprod). Elle n’est affichée qu’une seule fois (stockée hachée en SHA-256 côté serveur).

---

## 4. Configurer l’intégration dans Home Assistant

1. Allez dans **Paramètres → Appareils et services → Ajouter une intégration**.
2. Recherchez **DeliveryQR**.
3. Renseignez :
   - **Clé API** : votre clé `dqr_test_…`
   - **URL de l’API** : `https://test.delivery-qr.com` (préprod)
   - **ID du webhook** *(optionnel, v0.3.0+)* : ex. `deliveryqr-foyer` — expose automatiquement l’URL `/api/webhook/deliveryqr-foyer`
   - **Secret HMAC du webhook** *(optionnel, v0.3.0+)* : secret affiché une seule fois à la création du webhook dans DeliveryQR
4. Validez. L’intégration teste automatiquement la clé via `GET /api/v1/ha/me`.

### Entités créées automatiquement (polling toutes les 30 s + rafraîchissement instantané sur webhook)

| Entité | Type | Rôle |
|---|---|---|
| `Dernier scan` | `sensor` | Date/heure ISO du dernier événement |
| `Scans day (1 j)` | `sensor` | Nombre de scans sur les dernières 24 h |
| `Scans week (7 j)` | `sensor` | Nombre de scans sur les 7 derniers jours |
| `Scans month (30 j)` | `sensor` | Nombre de scans sur les 30 derniers jours |
| `Statut du jour (présent)` | `binary_sensor` | `on` si présent, `off` si absent |
| `Scan récent (< 10 min)` | `binary_sensor` | `on` lorsqu’un scan a eu lieu il y a moins de 10 min |
| `Statut du jour` | `select` | Permet de basculer `present` / `absent` *(requiert `ha:write`)* |
| `Message du jour` | `text` | Modifie le message court visible au scan (max 60 car., vide = effacer, *requiert `ha:write`*) |

### Services disponibles

- **`deliveryqr.set_daily_status`** : change le statut du jour depuis une automatisation (`status: present` ou `status: absent`, requiert `ha:write`).
- **`deliveryqr.set_daily_message`** : change le message court affiché au livreur (`message: "..."`, max 60 car., vide pour effacer, requiert `ha:write`).

---

## 5. Configurer les webhooks signés (temps réel)

1. Dans le tableau de bord DeliveryQR, ouvrez **Compte & HA** → **Domotique / Home Assistant** (`/dashboard/domotique`).
2. Collez votre **URL HTTPS publique** de webhook Home Assistant (ex. `https://votre-ha.example.com/api/webhook/deliveryqr-test`).
3. Enregistrez et **copiez le secret HMAC** affiché une seule fois.
4. Cliquez sur **« Envoyer un test »** pour vérifier que DeliveryQR atteint bien votre instance (réponse HTTP `2xx` attendue).

### Événements canoniques émis (réussis uniquement)

| Événement | Déclenchement |
|---|---|
| `qr.scan_succeeded` | Uniquement après accès validé (immédiatement sans PIN, ou **uniquement après saisie d’un PIN valide**). Jamais sur un écran PIN verrouillé ni un PIN erroné. |
| `delivery.completed` | Livraison simple enregistrée |
| `delivery.message_sent` | Message ou photo envoyé par le livreur |
| `signature.requested` | Demande de signature à distance créée |
| `signature.validated` | Remise contre signature validée |

### Sécurité & signature HMAC

- **En-têtes HTTP** : `X-DeliveryQR-Event` et `X-DeliveryQR-Signature: t=<unix>,v1=<hex>` (compatibilité ascendante `X-DQR-Event` / `X-DQR-Signature`).
- **Calcul** : `HMAC-SHA256(secret, "<timestamp>.<raw_json_body>")`.
- **Anti-rejeu** : tolérance maximale de **5 minutes** (`300 s`).

> **Temps réel natif (v0.3.0+) :** Dès que `webhook_id` et `webhook_secret` sont renseignés dans la configuration de l’intégration, Home Assistant enregistre automatiquement la route `POST /api/webhook/<webhook_id>`, vérifie la signature HMAC-SHA256 et l’anti-rejeu 5 min, publie `deliveryqr_event` sur le bus HA et rafraîchit immédiatement les capteurs (`Dernier scan`, compteurs, `Scan récent (< 10 min)`).

---

## 6. Simuler un scan réussi en local (sans serveur HA)

Vous pouvez vérifier toute la chaîne `scan réussi → signature HMAC → bus HA deliveryqr_event → capteurs` en une commande depuis ce dépôt :

```bash
python3 scripts/simulate_scan_to_ha.py
```

Le script vérifie aussi le rejet des cas non valides :
- événement non autorisé (`pin.failed`),
- corps JSON modifié (signature HMAC invalide),
- horodatage expiré (`> 5 min`, protection anti-rejeu).

Pour lancer la suite de tests unitaires :

```bash
python3 -m unittest discover -s tests -v
```

---

## 7. Exemples d’automatisations YAML

### A. Allumer le porche + notifier sur scan récent (polling natif, zéro webhook requis)

```yaml
alias: "DeliveryQR — Livreur détecté (capteur)"
trigger:
  - platform: state
    entity_id: binary_sensor.deliveryqr_scan_recent_10_min
    from: "off"
    to: "on"
action:
  - service: light.turn_on
    target:
      entity_id: light.porche_entree
  - service: notify.mobile_app_telephone
    data:
      title: "Livreur devant le portail"
      message: "Un QR DeliveryQR vient d'être consulté."
```

### B. Réagir à l’événement bus `deliveryqr_event` (webhook vérifié HMAC)

```yaml
alias: "DeliveryQR — Allumer le porche sur scan validé"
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
      message: "QR DeliveryQR validé pour le foyer #{{ trigger.event.data.house_id }}."
```

### C. Passer « absent » + mettre à jour le message livreur automatiquement

```yaml
alias: "DeliveryQR — Passer absent automatiquement"
trigger:
  - platform: state
    entity_id: zone.home
    to: "0"
action:
  - service: deliveryqr.set_daily_status
    data:
      status: absent
  - service: deliveryqr.set_daily_message
    data:
      message: "Absent — merci de déposer au portail"
```

---

## 8. Dépannage rapide

| Symptôme | Cause probable | Solution |
|---|---|---|
| `Clé invalide ou révoquée` (`401`) | Clé mal copiée, révoquée ou mauvaise URL (préprod vs prod) | Vérifier l’URL (`https://test.delivery-qr.com` pour `dqr_test_…`) et régénérer une clé dans **Compte & HA** |
| `Rate limit dépassé` (`429`) | Plus de 60 requêtes/minute sur la même clé | Réduire les appels manuels ou vérifier qu’une seule instance HA utilise la clé |
| URL webhook refusée | Adresse HTTP non chiffrée ou IP privée/locale | Utiliser une URL HTTPS publique (Nabu Casa, Cloudflare Tunnel, DuckDNS + TLS) |
| `invalid_signature` | Secret HMAC incorrect ou corps JSON reformaté par un proxy | Vérifier que le secret correspond à la création et signer/vérifier le corps **brut** exact |
| `timestamp_out_of_range` | Horloge serveur HA décalée de plus de 5 min | Activer la synchronisation NTP sur la machine Home Assistant |
| `unknown_event` | Événement non canonique (ex. `pin.failed`) | Comportement normal : seuls les 5 événements réussis sont acceptés |
