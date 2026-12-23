<p align="left">
  <img src="images/dq-brand-icon.svg" alt="Logo DeliveryQR" width="48" height="48" align="left" hspace="12">
</p>

# Tutoriel détaillé — Connecter DeliveryQR à Home Assistant

<br clear="left"/>

Ce guide pas-à-pas accompagne tout utilisateur Home Assistant — même débutant — pour relier sa plaque **DeliveryQR** en **3 étapes simples avec une seule clé**, sans configuration réseau complexe.

---

## Étape 1 — Ajouter et télécharger DeliveryQR dans HACS

1. Ouvrez **Home Assistant**, puis cliquez sur **HACS** dans la barre latérale gauche.
2. En haut à droite de l'écran HACS, cliquez sur le menu **`⋮`** puis sur **Dépôts personnalisés** *(Zone ①)*.
3. Dans le champ **Dépôt**, collez `https://github.com/vincent69230/deliveryqr-hacs` *(Zone ②)*.
4. Sélectionnez le type **Intégration** puis cliquez sur **Ajouter** *(Zone ③)*.
5. Ouvrez la fiche **DeliveryQR**, cliquez sur **Télécharger**, validez, puis **redémarrez Home Assistant** dans *Paramètres → Système → Redémarrer* *(Zone ④)*.

![Étape 1 — HACS](images/01-hacs-installation.png)

---

## Étape 2 — Générer votre clé dans votre espace DeliveryQR

1. Connectez-vous à votre espace abonné **DeliveryQR**.
2. Cliquez dans le menu sur **Compte & Domotique** *(Zone ①)* puis sur l'onglet **Home Assistant** *(Zone ②)*.
3. Cliquez sur **Générer ma clé Home Assistant**, puis sur **Copier la clé** *(Zone ③)*.

![Étape 2 — Clé DeliveryQR](images/02-deliveryqr-cle.png)

---

## Étape 3 — Coller la clé dans Home Assistant

1. Dans Home Assistant, ouvrez **Paramètres → Appareils et services** et cliquez sur **`+ Ajouter une intégration`** en bas à droite *(Zone ①)*.
2. Recherchez et sélectionnez **DeliveryQR**.
3. Collez votre clé dans l'unique champ **Clé Home Assistant** *(Zone ②)* et cliquez sur **Valider** *(Zone ③)*.

![Étape 3 — Coller la clé dans Home Assistant](images/03-ha-connexion-cle.png)

---

## Étape 4 — Tester et créer vos automatisations

De retour sur votre page **Home Assistant** dans DeliveryQR :
- Le badge vert **« Connecté à Home Assistant »** confirme que la liaison est active.
- Le bouton **« Envoyer un test »** permet de simuler immédiatement un scan livreur vers Home Assistant.

Dans Home Assistant (**Paramètres → Appareils et services → DeliveryQR**), tout est prêt :

![Étape 4 — Appareil et automatisations](images/04-ha-appareil-automatisation.png)

- **Contrôles *(Zone ①)*** : modifiez votre **Statut du jour** (`present` / `absent`) et votre **Message de consigne**.
- **Événements *(Zone ②)*** : **Passage livreur** passe sur `scan` à l'ouverture de la consigne par le livreur et sur `colis_ok` à la confirmation de dépôt.
- **Automatisations sans code *(Zone ③)*** : cliquez sur **`+`** dans le bloc **Automatisations** de la fiche appareil pour créer vos scénarios visuellement en quelques clics.
