<p align="left">
  <img src="https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/custom_components/deliveryqr/brand/icon@2x.png" alt="Logo DeliveryQR" width="56" height="56" align="left" hspace="12">
</p>

# DeliveryQR pour Home Assistant (HACS) — Tutoriel pas-à-pas

<br clear="left"/>

<p align="left">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=vincent69230&repository=deliveryqr-hacs&category=integration">
    <img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Ouvrir dans HACS">
  </a>
  <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=deliveryqr">
    <img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Ajouter l'intégration dans Home Assistant">
  </a>
</p>

Reliez votre plaque **DeliveryQR** à **Home Assistant** en **2 minutes avec une seule clé**.

- **Zéro réglage réseau** : fonctionne sur n'importe quel Home Assistant à la maison (même purement local, **sans abonnement Nabu Casa**, **sans DuckDNS** et **sans ouvrir de port** sur votre box Internet).
- **Une seule clé à copier-coller** : aucun webhook ni adresse technique à configurer.

---

## Avant de commencer (prérequis)

1. Avoir un compte **DeliveryQR** actif.
2. Avoir **HACS** déjà installé dans votre Home Assistant.

---

## Étape 1 — Installer DeliveryQR dans HACS

### Méthode rapide (1 clic)
Cliquez sur le bouton **[Ouvrir dans HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=vincent69230&repository=deliveryqr-hacs&category=integration)**, puis cliquez sur **Télécharger** en bas à droite.

### Méthode manuelle (si la redirection automatique n'est pas activée chez vous)
Suivez les 4 zones entourées en orange ci-dessous :

![Étape 1 — Installer DeliveryQR dans HACS](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/01-hacs-installation.png)

1. **Zone ①** : Dans votre menu de gauche Home Assistant, ouvrez **HACS**, puis cliquez en haut à droite sur les trois points **`⋮`** → **Dépôts personnalisés** (*Custom repositories*).
2. **Zone ②** : Dans le champ **Dépôt**, collez cette adresse :
   ```text
   https://github.com/vincent69230/deliveryqr-hacs
   ```
3. **Zone ③** : Choisissez le type **Intégration** (*Integration*) puis cliquez sur **Ajouter**.
4. **Zone ④** : Cliquez sur **DeliveryQR** dans la liste HACS, cliquez sur **Télécharger** (confirmez dans la fenêtre qui s'ouvre), puis **redémarrez Home Assistant** (*Paramètres → Système → bouton Redémarrer en haut à droite*).

> **Important :** Le redémarrage de Home Assistant après le téléchargement dans HACS est indispensable pour que DeliveryQR apparaisse à l'étape 3.

---

## Étape 2 — Générer et copier votre clé dans DeliveryQR

Connectez-vous à votre espace abonné **DeliveryQR** depuis votre ordinateur ou votre téléphone :

![Étape 2 — Générer et copier votre clé Home Assistant](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/02-deliveryqr-cle.png)

1. **Zone ①** : Dans le menu, ouvrez **Compte & Domotique**.
2. **Zone ②** : Cliquez sur l'onglet **Home Assistant**.
3. **Zone ③** : Cliquez sur **Générer ma clé Home Assistant**, puis cliquez immédiatement sur **Copier la clé**.

> Conservez cette clé dans votre presse-papiers pour l'étape suivante (par sécurité, elle n'est affichée en clair qu'au moment de sa création ; si vous la perdez, vous pourrez en regénérer une nouvelle en 1 clic).

---

## Étape 3 — Coller votre clé dans Home Assistant

De retour dans **Home Assistant** :

![Étape 3 — Coller votre clé dans Home Assistant](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/03-ha-connexion-cle.png)

1. **Zone ①** : Allez dans **Paramètres → Appareils et services**, cliquez en bas à droite sur **`+ Ajouter une intégration`**, puis tapez **DeliveryQR** (ou cliquez directement sur **[Ajouter l'intégration](https://my.home-assistant.io/redirect/config_flow_start/?domain=deliveryqr)**).
2. **Zone ②** : Dans l'unique champ **Clé Home Assistant**, collez la clé copiée à l'étape 2.
3. **Zone ③** : Cliquez sur **Valider**.

**C'est terminé !** Votre plaque DeliveryQR est maintenant reliée à Home Assistant.

---

## Vérifier que tout fonctionne (en 5 secondes)

1. Retournez sur la page **Compte & Domotique → Home Assistant** de votre espace DeliveryQR (ou actualisez la page) : le badge vert **« Connecté à Home Assistant »** s'affiche automatiquement.
2. Cliquez sur le bouton **« Envoyer un test »** : DeliveryQR envoie un passage livreur simulé (*Scan*) que vous voyez arriver directement sur votre appareil DeliveryQR dans Home Assistant.

---

## Ce que vous pouvez faire dans Home Assistant (sans écrire de code)

Ouvrez **Paramètres → Appareils et services → DeliveryQR** pour voir votre appareil :

![Appareil DeliveryQR et création d'automatisations dans Home Assistant](https://raw.githubusercontent.com/vincent69230/deliveryqr-hacs/main/docs/images/04-ha-appareil-automatisation.png)

### Zone ① — Vos 2 contrôles (Home Assistant → DeliveryQR)
- **Statut du jour** (`present` ou `absent`) : bascule automatiquement votre plaque entre *Présent* et *Absent — Dépôt autorisé*.
- **Message de consigne** *(jusqu'à 200 caractères)* : met à jour le texte affiché au livreur lorsqu'il scanne votre plaque.

### Zone ② — Vos 2 détections en direct (DeliveryQR → Home Assistant)
- **Passage livreur** :
  - `scan` : déclenché dès qu'un livreur autorisé scanne votre QR code ou passe son téléphone en sans-contact NFC (après saisie du code PIN si vous en avez activé un).
  - `colis_ok` : déclenché dès que le livreur confirme avoir déposé votre colis.

### Zone ③ — Créer une automatisation en 30 secondes (interface visuelle)

Pas besoin de code : cliquez simplement sur **`+`** dans l'encadré **Automatisations** de votre appareil DeliveryQR :

1. **Passer automatiquement en « Absent » quand tout le monde quitte la maison** :
   - *Quand (Déclencheur)* : la zone **Maison** (`zone.home`) passe à `0` personne.
   - *Alors faire (Action)* : choisir l'appareil **DeliveryQR** → **Modifier l'option de Statut du jour** → choisir `absent`.
2. **Repasser automatiquement en « Présent » dès que quelqu'un rentre** :
   - *Quand (Déclencheur)* : la zone **Maison** (`zone.home`) passe au-dessus de `0`.
   - *Alors faire (Action)* : choisir l'appareil **DeliveryQR** → **Modifier l'option de Statut du jour** → choisir `present`.
3. **Allumer l'entrée ou recevoir une alerte Home Assistant quand un colis est déposé** :
   - *Quand (Déclencheur)* : appareil **DeliveryQR** → **Passage livreur a détecté un événement** → type `colis_ok` (ou `scan`).
   - *Alors faire (Action)* : allumer la lumière du porche, faire parler une enceinte connectée ou envoyer une notification mobile Home Assistant.

<details>
<summary><strong>Pour les utilisateurs avancés : exemples prêts à coller en YAML (optionnel)</strong></summary>

#### 1. Basculer automatiquement Présent / Absent selon la présence au domicile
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

#### 2. Réagir au scan du livreur ou au dépôt confirmé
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
*(Un événement `deliveryqr_event` est également émis sur le bus Home Assistant avec `event: qr.scan_succeeded` ou `event: delivery.completed`.)*
</details>

---

## Questions fréquentes (Dépannage rapide)

- **Je ne trouve pas « DeliveryQR » quand je clique sur `+ Ajouter une intégration`**
  Vérifiez que vous avez bien cliqué sur **Télécharger** dans HACS à l'étape 1, puis que vous avez **redémarré Home Assistant** (*Paramètres → Système → Redémarrer*). Videz ou actualisez aussi la page de votre navigateur (`Ctrl + F5`).
- **J'ai fermé la page avant de copier ma clé, comment faire ?**
  Dans votre espace DeliveryQR (**Compte & Domotique → Home Assistant**), cliquez simplement sur **Nouvelle clé**, copiez-la et remplacez l'intégration dans Home Assistant.
- **Ai-je besoin d'un abonnement Nabu Casa ou d'ouvrir un port sur ma box ?**
  **Non.** L'intégration fonctionne nativement en local grâce à la synchronisation directe avec votre clé. Et si votre Home Assistant dispose déjà d'un accès externe HTTPS (Nabu Casa ou domaine personnel), le mode push instantané s'active tout seul en arrière-plan sans aucune manipulation.
- **Comment couper la connexion avec Home Assistant ?**
  Cliquez sur **Désactiver** dans **Compte & Domotique → Home Assistant** sur DeliveryQR (ou supprimez l'intégration dans Home Assistant).

---

## English — Step-by-Step Quickstart

1. **Install via HACS**: Click **Open in HACS** at the top of this page (or add `https://github.com/vincent69230/deliveryqr-hacs` as a Custom Repository of type **Integration** in HACS), click **Download**, and **restart Home Assistant**.
2. **Copy your single key**: In your DeliveryQR dashboard (**Account & Smart Home → Home Assistant**), click **Generate my Home Assistant key** and copy it.
3. **Paste in Home Assistant**: Go to **Settings → Devices & Services → + Add Integration → DeliveryQR**, paste your key into the single **Home Assistant key** field, and click **Submit**.

No manual webhook URL, no port forwarding, and no Nabu Casa subscription required. Your **DeliveryQR** device automatically exposes **Daily status** (`present` / `absent`), **Delivery instructions** (`text`), and **Courier activity** (`scan` / `colis_ok`).
