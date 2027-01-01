<div align="center">
  <img src="https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/custom_components/deliveryqr/brand/icon@2x.png" alt="Logo DeliveryQR" width="68" height="68">

  <h1>DeliveryQR pour Home Assistant</h1>

  <p><strong>Reliez votre boîte aux lettres à Home Assistant en 2 minutes avec une seule clé.</strong><br>
  Sans Nabu Casa · Sans DuckDNS · Sans ouvrir de port sur votre box.</p>

  <p>
    <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=vincent69230&repository=deliveryqr-hacs&category=integration">
      <img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Ouvrir dans HACS">
    </a>
    <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=deliveryqr">
      <img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Ajouter l'intégration">
    </a>
  </p>

  <p><a href="https://delivery-qr.com">Découvrir DeliveryQR (delivery-qr.com)</a> · <a href="#english-quickstart-3-steps">English</a></p>
</div>

---

## Ce que ça fait chez vous

| Quand ça arrive | Ce que Home Assistant fait |
| :--- | :--- |
| **Vous partez ou rentrez à la maison** | Passe automatiquement votre plaque en **Absent** ou **Présent** et adapte votre message livreur |
| **Un livreur scanne ou dépose un colis** | Allume l’allée, déclenche une annonce vocale ou envoie une notification sur votre téléphone |
| **Zéro réglage réseau** | Une seule clé à coller : fonctionne sur n’importe quel Home Assistant local |

> **Prérequis :** un compte **DeliveryQR** (offre FamilyQR) et **HACS** installé dans Home Assistant.

---

## Installation en 3 étapes (2 minutes)

### 1. Installer dans HACS

Cliquez sur **[Ouvrir dans HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=vincent69230&repository=deliveryqr-hacs&category=integration)** → **Télécharger** → **Redémarrer Home Assistant**.

![Étape 1 — Installer DeliveryQR dans HACS](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/01-hacs-installation.png)

<details>
<summary><strong>Installation manuelle</strong> (si le bouton bleu ne s’ouvre pas)</summary>

1. Ouvrez **HACS** → **`⋮`** (en haut à droite) → **Dépôts personnalisés**.
2. Collez `https://github.com/vincent69230/deliveryqr-hacs` et choisissez la catégorie **Intégration**.
3. Cliquez sur **Ajouter**, puis **Télécharger** sur **DeliveryQR**.
4. **Redémarrez Home Assistant** (*Paramètres → Système → Redémarrer*).

</details>

---

### 2. Copier votre clé dans DeliveryQR

Dans votre espace abonné : **Compte & Domotique → Home Assistant → Générer ma clé → Copier**.

![Étape 2 — Générer et copier votre clé Home Assistant](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/02-deliveryqr-cle.png)

> *Pensez à la copier tout de suite : par sécurité, elle n’est affichée qu’une seule fois.*

---

### 3. Coller la clé dans Home Assistant

Cliquez sur **[Ajouter l’intégration](https://my.home-assistant.io/redirect/config_flow_start/?domain=deliveryqr)** (ou *Paramètres → Appareils et services → + Ajouter → DeliveryQR*), collez votre clé et cliquez sur **Valider**.

![Étape 3 — Coller votre clé dans Home Assistant](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/03-ha-connexion-cle.png)

**C’est connecté !** Retournez sur **Compte & Domotique → Home Assistant** dans DeliveryQR et cliquez sur **« Envoyer un test »** pour voir votre premier passage arriver en direct.

---

## 3 automatisations prêtes en 30 secondes (sans code)

Ouvrez *Paramètres → Appareils et services → DeliveryQR* puis cliquez sur **`+`** dans **Automatisations** :

![Appareil DeliveryQR et automatisations dans Home Assistant](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/04-ha-appareil-automatisation.png)

| Idée | Quand (Déclencheur) | Alors (Action) |
| :--- | :--- | :--- |
| **Départ maison → mode Absent** | La zone **Maison** passe à `0` personne | **Statut du jour** → `absent` |
| **Retour maison → mode Présent** | La zone **Maison** passe au-dessus de `0` | **Statut du jour** → `present` |
| **Colis déposé → alerte / lumière** | **Passage livreur** = `colis_ok` *(ou `scan`)* | Allumer le porche, enceinte ou notification |

---

<details>
<summary><strong>Utilisateurs avancés : exemples YAML prêts à coller</strong></summary>

#### Basculer automatiquement Présent / Absent au départ
```yaml
alias: "DeliveryQR — Mode Absent automatique au départ"
triggers:
  - trigger: numeric_state
    entity_id: zone.home
    below: 1
actions:
  - action: deliveryqr.set_daily_status
    data:
      status: absent
  - action: deliveryqr.set_consigne_message
    data:
      message: "Bonjour, merci de déposer le colis dans le coffre sous le porche."
```

#### Allumer le porche au scan et notifier au dépôt
```yaml
alias: "DeliveryQR — Lumière au scan et notification au dépôt"
triggers:
  - trigger: state
    entity_id: event.deliveryqr_passage_livreur
    attribute: event_type
    to: "scan"
    id: scan
  - trigger: state
    entity_id: event.deliveryqr_passage_livreur
    attribute: event_type
    to: "colis_ok"
    id: depot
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
            id: depot
        sequence:
          - action: notify.notify
            data:
              title: "DeliveryQR"
              message: "Votre colis vient d'être déposé."
```
*(Événement émis sur le bus : `deliveryqr_event` avec `qr.scan_succeeded` ou `delivery.completed`.)*

</details>

<details>
<summary><strong>Questions fréquentes &amp; dépannage express</strong></summary>

- **DeliveryQR n’apparaît pas dans `+ Ajouter une intégration` :** vérifiez que vous avez bien cliqué sur **Télécharger** dans HACS puis **redémarré Home Assistant**, et actualisez le navigateur (`Ctrl + F5`).
- **J’ai fermé la page avant de copier ma clé :** cliquez sur **Nouvelle clé** dans *Compte & Domotique → Home Assistant* sur DeliveryQR.
- **Ai-je besoin de Nabu Casa ou d’ouvrir un port ?** **Non.** Tout fonctionne en local avec la seule clé. Si vous avez déjà un accès HTTPS externe, le push instantané s’active automatiquement.
- **Comment déconnecter Home Assistant ?** Cliquez sur **Désactiver** dans votre espace DeliveryQR ou supprimez l’intégration dans Home Assistant.

</details>

<details>
<summary><strong>English Quickstart (3 steps)</strong></summary>

1. **Install via HACS**: click **Open in HACS** above (or add `https://github.com/vincent69230/deliveryqr-hacs` as a custom **Integration** repository), click **Download**, then **restart Home Assistant**.
2. **Copy your key**: in DeliveryQR (*Account & Smart Home → Home Assistant*), generate and copy your single key.
3. **Paste in Home Assistant**: go to *Settings → Devices & Services → + Add Integration → DeliveryQR*, paste your key, and click **Submit**.

No port forwarding, no webhook URL, and no Nabu Casa subscription required. Exposes **Daily status** (`present` / `absent`), **Delivery message** (`text`), and **Courier event** (`scan` / `colis_ok`).

</details>
