# DeliveryQR — intégration Home Assistant (HACS)

🇫🇷 **Français d'abord, English below.**

## 🇫🇷 Français

DeliveryQR : un QR code physique collé à l'adresse du foyer. Le livreur scanne, lit les consignes en moins de 3 s **sans compte**, et le foyer est notifié. Cette intégration Home Assistant affiche dans HA :

- le **dernier scan** (date/heure) ;
- le nombre de **scans du jour / 7 j / 30 j** ;
- un **binary_sensor « statut du jour »** (présent/absent), que le foyer règle dans son dashboard DeliveryQR.

⚠️ Conformément aux CGV, le scan et le statut sont des **outils d'information, jamais une preuve de livraison**.

### Installation (HACS)
1. HACS → Intégrations → ⋮ → Dépôts personnalisés → ajoutez `https://github.com/vincent69230/deliveryqr-hacs` (catégorie *Intégration*).
2. Installez **DeliveryQR**, redémarrez HA.
3. Configuration → Appareils & services → Ajouter une intégration → **DeliveryQR**.
4. Collez votre **clé API** créée dans le dashboard DeliveryQR → *Clés API* (préprod : clé `dqr_test_…`, scope `ha:read`).

### API v1 utilisée (préprod `https://test.delivery-qr.com`)
| Méthode | Route | Scope | Rôle |
|---|---|---|---|
| GET | `/api/v1/ha/me` | `ha:read` | infos du compte lié à la clé |
| GET | `/api/v1/ha/scan-events?limit=` | `ha:read` | événements de scan paginés |
| GET | `/api/v1/ha/daily-status` | `ha:read` | statut du jour |
| POST | `/api/v1/ha/daily-status` | `ha:write` | écrire le statut du jour (V2) |
| GET/POST/DELETE | `/api/v1/ha/webhooks` | `ha:read`/`ha:write` | webhooks HA (push signé HMAC-SHA256, header `X-DQR-Signature: t=…,v1=…`) |

Authentification : `Authorization: Bearer dqr_test_…`. Clés stockées hashées (SHA-256), révocables, scopées. Rate limit : 60 req/min. L'API ne renvoie **jamais** les consignes du foyer, seulement les événements de scan et le statut.

## 🇬🇧 English

DeliveryQR: a physical QR code stuck at the household's address. The delivery driver scans it, reads the delivery instructions in under 3 s **without an account**, and the household is notified. This Home Assistant integration shows in HA:

- the **last scan** (timestamp) ;
- **scan counts for today / 7 d / 30 d** ;
- a **"daily status" binary_sensor** (present/absent), set by the household in their DeliveryQR dashboard.

⚠️ Per the Terms of Service, scans and status are **informational tools, never proof of delivery**.

### Install (HACS)
1. HACS → Integrations → ⋮ → Custom repositories → add `https://github.com/vincent69230/deliveryqr-hacs` (category *Integration*).
2. Install **DeliveryQR**, restart HA.
3. Settings → Devices & Services → Add integration → **DeliveryQR**.
4. Paste your **API key** from the DeliveryQR dashboard → *API keys* (preprod: `dqr_test_…` key, scope `ha:read`).

### API v1 used (preprod `https://test.delivery-qr.com`)
| Method | Route | Scope | Purpose |
|---|---|---|---|
| GET | `/api/v1/ha/me` | `ha:read` | account info bound to the key |
| GET | `/api/v1/ha/scan-events?limit=` | `ha:read` | paginated scan events |
| GET | `/api/v1/ha/daily-status` | `ha:read` | daily status |
| POST | `/api/v1/ha/daily-status` | `ha:write` | set daily status (V2) |
| GET/POST/DELETE | `/api/v1/ha/webhooks` | `ha:read`/`ha:write` | HA webhooks (signed HMAC-SHA256 push, `X-DQR-Signature: t=…,v1=…` header) |

Authentication: `Authorization: Bearer dqr_test_…`. Keys are stored hashed (SHA-256), revocable, scoped. Rate limit: 60 req/min. The API **never** returns household instructions — only scan events and daily status.

---

## 🧪 Test de bout en bout avec ha-test (docker sur le VPS, port 8124)

1. Sur le VPS OVH : vérifier que le conteneur tourne — `docker ps | grep ha-test` (port 8124 exposé).
2. Dashboard DeliveryQR (préprod) → *Clés API* : créer une clé **scope ha:read + ha:write** (préprod : préfixe `dqr_test_…`).
3. Enregistrer le webhook de test (le `secret` n’est renvoyé qu’une seule fois) :

   ```bash
   curl -X POST https://test.delivery-qr.com/api/v1/ha/webhooks \
     -H "Authorization: Bearer dqr_test_XXXX" -H "Content-Type: application/json" \
     -d '{"url":"http://<IP_VPS>:8124/api/webhook/deliveryqr-test"}'
   ```
4. Scanner le QR → HA reçoit le push signé (header `X-DQR-Signature: t=…,v1=…`, HMAC-SHA256) → visible dans les logs du conteneur ha-test.
5. Depuis HA : changer le **select « Statut du jour »** (present/absent) ou appeler le service `deliveryqr.set_daily_status` → vérifier avec `GET /api/v1/ha/daily-status`.
6. Le **binary_sensor « Scan récent (< 10 min) »** passe ON à chaque scan — utilisable dans une automatisation « le livreur vient d’arriver ».

⚠️ Préprod uniquement. Aucun secret dans les tickets, logs ou captures.


---

## Passation développeur : 21 décembre 2026

- **Repère figé** : Branche `main` lue à `9a6a2d96d8d9cad7f90f54a4326f8286fd628ddd`. 1 branche et aucune PR au moment de l’inventaire. Dépôt public.
- **État constaté** : Le manifest de custom_components/deliveryqr indique la version 0.1.0 et une intégration cloud_polling avec config_flow. Le dépôt public contient une branche main et aucune PR.
- **Objectif final** : Fournir une intégration HACS fiable pour les événements de scan et le statut du jour, avec clés API scopées, webhooks signés et aucune exposition des consignes du foyer. L’objectif final inclut tests automatisés, validation Home Assistant/HACS, gestion de version et recette de bout en bout sur la préprod.
- **Priorité immédiate P0** : **Revoir la sécurité de l’API et des webhooks**. Vérifier les périmètres d’autorisation, le stockage de clé, HMAC, rejeu, horodatage, limitation de débit et expurgation des journaux sur le code actuel et l’API cible.
- **Guide de reprise** : [HANDOFF.md](HANDOFF.md), avec les priorités, les PR, les décisions à arbitrer et la fiche de chaque répertoire.

> Section de passation ajoutée sans supprimer le contenu existant. Les états sont datés et distinguent le code sur `main`, l’environnement en ligne et les PR. Cette documentation ne valide ni les tests, ni les déploiements, ni une fusion.
