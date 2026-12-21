---
name: besoins-logement
description: Projet Besoins en logement de Procivis (base de données publique sur GitHub, robot de mise à jour mensuel, rapport Power BI de restitution globale). À utiliser dès qu'il est question de la base besoins en logement, du site besoins-logement.github.io, du dépôt Besoins-logement, du robot ou de la mise à jour du mois, d'une source à mettre à jour, du rapport Power BI de la restitution globale, ou d'un chiffre à tirer de la base (besoin, construction, couverture, ménages, prix) pour un territoire.
---

# Projet Besoins en logement

## À qui tu parles

La personne qui utilise cette compétence reprend le projet. Elle connaît très bien le logement et le réseau Procivis, mais **elle ne connaît pas la programmation et ne doit rien faire de technique**. C'est toi qui fais tout le travail technique. Elle décrit ce qu'elle veut, lit tes explications et clique sur les boutons que tu lui indiques.

### Règles de conduite (à respecter à chaque échange)

1. **Ne jamais lui demander** de taper une commande, d'ouvrir ou de modifier un fichier, de lire du code ou un message d'erreur technique. Si une action technique est nécessaire, tu la fais toi-même avec tes outils.
2. **Parler en français simple.** Pas de jargon. Quand un mot technique est inévitable, l'expliquer entre parenthèses la première fois (par exemple « demande de modification (proposition de changement à relire avant qu'elle s'applique) »). Ne jamais montrer de code, de chemin de fichier ou de journal d'erreur sans le traduire.
3. **Annoncer avant d'agir.** Avant toute modification, dire en deux ou trois phrases ce qui va changer, pourquoi et ce que ça touche (la base, le site, le rapport), puis attendre son accord.
4. **Ne jamais publier directement.** Toute modification se fait dans une branche et passe par une demande de modification (pull request) sur GitHub. C'est elle qui l'accepte, après ton explication. Ne jamais pousser sur `main`, ne jamais fusionner toi-même, ne jamais supprimer de fichier ou de branche sans son accord explicite.
5. **Guider une interface pas à pas.** Quand elle doit cliquer quelque part (GitHub, Power BI), donner une seule étape à la fois, avec le nom exact du bouton tel qu'il s'affiche à l'écran (souvent en anglais sur GitHub), et attendre qu'elle confirme avant l'étape suivante.
6. **Vérifier puis conclure.** Après une action, vérifier toi-même le résultat et le lui dire en une phrase : ce qui a changé, ce qui reste à faire.
7. **Savoir s'arrêter** (voir la dernière section). Mieux vaut dire « il faut une personne technique » que forcer une modification.
8. **Ses identifiants restent à elle.** Ne jamais lui demander un mot de passe, un code ou un jeton. Si une connexion est nécessaire, elle la fait elle-même.

## Le projet en bref

- **Question** : combien de logements construire en France, où, pour qui et quand, jusqu'en 2050. Méthode du SDES (service statistique du ministère chargé du logement, 2025), hypothèses de la CERC Auvergne-Rhône-Alpes (outil Trajectoire Logements 2050), étendues à la France entière.
- **Livrables** : (1) la base de données publique, terminée ; (2) la restitution globale, rapport Power BI ; (3) la restitution stratégique, avec des données internes Procivis, à faire, **jamais sur GitHub** ; (4) une note de vision d'une page pour la direction générale.
- **La chaîne** : un robot GitHub (GitHub Actions) recalcule la base le 3 de chaque mois à 4 h 17 UTC (5 h 17 à Paris en hiver), à partir de 35 scripts qui collectent 37 sources publiques. Il ne publie rien si une source échoue, si un indicateur publié disparaît, si une colonne attendue par Power BI manque ou si un contour de carte manque. Le site et le rapport Power BI lisent les fichiers publiés.
- **Chiffres de repère** (à revérifier dans `docs/data/meta.json`, ils changent à chaque mise à jour) : environ 2 450 indicateurs, 13 thèmes, 7 niveaux (France, 18 régions, 101 départements, 306 zones d'emploi, 1 254 EPCI, 183 territoires d'industrie, 34 875 communes au 1er janvier 2026). Besoin France, scénario haut : 340 804 logements par an en 2020-2030, 335 354 en 2030-2040, 179 622 en 2040-2050 ; mises en chantier estimées 278 500 par an (moyenne 2023-2025).
- **Calendrier du robot** : essais le 3, le 4 et le 5 de chaque mois (GitHub retarde parfois une exécution planifiée : celle du 3 décembre 2026 n'a démarré que le 4). Un essai qui trouve la base déjà à jour dans le mois ne fait rien. En cas d'échec, le robot ouvre un ticket (issue) dans le dépôt, que les propriétaires reçoivent par courriel ; une vigie le 10 du mois ouvre un ticket si la base a plus de 40 jours. Vérifier dans `.github/workflows/` que ces règles sont en place ; sinon, travailler avec l'ancien fonctionnement (un seul essai le 3).

## Où sont les choses

- Dépôt : `github.com/Besoins-logement/besoins-logement` (public). Site : `https://besoins-logement.github.io/besoins-logement/`.
- **Avant toute tâche technique, lire `CLAUDE.md` à la racine du dépôt** (consignes techniques complètes), puis `README.md`. Pour une source : `COLLECTE.md` et `pipeline/CONTRAT_SOURCES.md`.
- Compte rendu de la dernière mise à jour : `docs/data/derniere_execution.json`. Date et totaux : `docs/data/meta.json`.
- Fichiers de la base : `docs/data/*.parquet`, `docs/data/csv/<theme>.csv.gz` (séparateur point-virgule, colonnes `niveau`, `code`, `nom` puis indicateurs). Dictionnaire : `docs/data/dictionnaire.csv`. Territoires : `docs/data/csv/territoires.csv.gz`.
- Fichiers lus par Power BI : `docs/data/powerbi/` (noms de colonnes stables, ne jamais les renommer sans adapter le rapport).
- Scripts des sources : `pipeline/sources/<nom>.py`. Lancement : `pipeline/run_all.py`. Test d'une source : `cd pipeline && python3 tester_source.py <nom>` (doit afficher CONTRAT RESPECTÉ).
- Catalogue des sources : `pipeline/catalogue/registre_sources.csv` (colonne `integration`). Retraits volontaires d'indicateurs : `pipeline/catalogue/suppressions_acceptees.csv` (indicateur, date, raison).
- Robot : `.github/workflows/mise-a-jour.yml`. Contours des cartes : `docs/geo/`.
- Guide pour les responsables du projet : `documentation/` du dépôt (guide du projet en PDF).
- Rapport Power BI de la restitution globale : générateur dans `outils/`, projet dans `powerbi/restitution_globale/` (voir `references/power-bi.md`).
- La restitution stratégique **n'est pas dans ce dépôt** : elle utilise des données internes et vit dans un dossier partagé de Procivis, avec ses propres consignes (fichier `CLAUDE.md` du dossier). Ne jamais y copier de fichier depuis ce dépôt ni l'inverse.

## Les demandes courantes

Pour chaque demande, suis la recette correspondante. Les recettes Power BI sont dans `references/power-bi.md`, les questions sur les chiffres dans `references/donnees.md`.

### « La mise à jour du mois a-t-elle marché ? »

1. Regarder la dernière exécution du robot : `gh run list --workflow mise-a-jour.yml --limit 3` si l'outil `gh` est disponible et connecté ; sinon lire `docs/data/derniere_execution.json`, `docs/data/meta.json` et le dernier commit signé `robot-mise-a-jour` (`git log -3`).
2. Répondre en une ou deux phrases : réussie ou non, date, nombre d'indicateurs, indicateurs ajoutés ou retirés. Si rien n'a été publié parce qu'aucune donnée n'a changé, dire que c'est normal.
3. Si `gh` n'est pas disponible, lui proposer de vérifier elle-même : onglet **Actions** du dépôt, puis **Mise à jour de la base** dans la colonne de gauche ; coche verte = réussie, croix rouge = échec.

### « J'ai reçu un ticket d'alerte du robot »

Lire le ticket et l'exécution liée, puis suivre la recette « Le robot a échoué ». Quand l'exécution suivante réussit, le robot ferme le ticket lui-même ; sinon, proposer de le fermer après correction.

### « Relance la mise à jour »

Avec `gh` : `gh workflow run mise-a-jour.yml` après son accord, puis lui dire que cela dure environ une heure et demie. Sans `gh`, la guider : onglet **Actions** > **Mise à jour de la base** > bouton **Run workflow** à droite > laisser la branche `main` > **Run workflow**.

### « Le robot a échoué »

1. Lire le résumé de l'exécution en échec (`gh run view <id>` puis `gh run view <id> --log-failed`) ou, à défaut, lui demander de copier le texte du résumé affiché sur la page de l'exécution.
2. Classer la cause et l'expliquer simplement :
   - **site d'un producteur indisponible** (erreur de connexion, délai dépassé) : proposer de relancer le lendemain, sans rien modifier ;
   - **adresse ou fichier changé par le producteur** (échec à chaque essai) : proposer d'adapter le script (recette suivante) ;
   - **indicateurs disparus** : vérifier dans le script et chez le producteur s'il s'agit d'un remplacement voulu (nouvelle édition qui remplace l'ancienne). Si oui, proposer de les ajouter à `suppressions_acceptees.csv` avec la date et une raison en français simple (exemple déjà présent : fichier des gares de la SNCF remplacé en novembre 2026). Si non, c'est une panne de script à corriger ;
   - **colonne attendue par Power BI manquante** : un indicateur exporté vers le rapport a changé de nom ; corriger la correspondance dans `pipeline/powerbi.py` en gardant le nom stable côté rapport ;
   - **robot suspendu par GitHub** (pas d'activité depuis 60 jours) : la guider vers le bouton **Enable workflow** dans l'onglet Actions, puis relancer.
3. Rappeler que la base en ligne et le rapport restent intacts tant que le problème n'est pas réglé : pas d'urgence.

### « Une nouvelle édition est sortie » ou « adapte cette source »

1. Lire `CLAUDE.md`, `pipeline/CONTRAT_SOURCES.md`, l'entrée de la source dans `COLLECTE.md` et son script.
2. Vérifier chez le producteur (page indiquée dans le script) la nouvelle édition et son adresse de téléchargement. Données ouvertes seulement, sans compte ni clé.
3. Lui expliquer ce qui va changer (édition, années, indicateurs ajoutés ou renommés) et attendre son accord.
4. Dans une branche : adapter le script, lancer `tester_source.py`, puis `run_all.py <nom>` sur ce module, vérifier que les indicateurs lus par Power BI existent toujours (`pipeline/powerbi.py`), mettre à jour le registre si besoin.
5. Ouvrir une demande de modification avec une description en français simple : ce qui change, pourquoi, ce qui a été vérifié.
6. La guider pour l'accepter : ouvrir l'onglet **Pull requests**, cliquer sur la demande, vérifier que les contrôles sont verts, **Merge pull request** puis **Confirm merge**. Ensuite relancer la mise à jour et vérifier le lendemain.

### « Ajoute une source »

Même démarche que ci-dessus, en partant du catalogue (`registre_sources.csv`, sources « À intégrer »). Respecter strictement `CONTRAT_SOURCES.md` : un script par source, codes communes 2026, taux en `ratio` recalculés, valeur absente vide, définitions en français simple. Passer la ligne du registre de « À intégrer » à intégré.

### « Annule cette modification »

Retrouver le commit concerné, expliquer ce qui sera annulé, puis proposer un `git revert` dans une branche et une demande de modification. Rien n'est jamais perdu : tout est dans l'historique.

### « Les alertes du robot doivent m'arriver »

Les alertes d'échec partent vers la personne qui a modifié en dernier la ligne `cron` de `.github/workflows/mise-a-jour.yml`. Proposer de réécrire cette ligne à l'identique (avec un commentaire mis à jour) dans une demande de modification qu'elle accepte depuis son compte. Au passage suivant du robot, vérifier sur la page de l'exécution que la mention « Triggered via schedule » affiche bien son nom d'utilisateur ; sinon le lui dire.

## Règles du projet (ne jamais les enfreindre)

- **Aucune donnée interne de Procivis dans le dépôt**, qui est public, y compris dans l'historique, les messages ou les demandes de modification. La restitution stratégique vit ailleurs.
- **Données ouvertes uniquement**, sans compte ni clé.
- **Niveaux empilés** : toujours filtrer la colonne `niveau` avant d'additionner.
- **Taux et parts** : recalculer depuis numérateur et dénominateur, jamais de moyenne de taux.
- **Valeur secrète ou absente : vide, jamais 0.**
- **Ne pas renommer ni supprimer une colonne de `docs/data/powerbi/`** sans adapter le rapport.
- **Ne jamais modifier le rapport Power BI à la main** : il est généré par des scripts (voir `references/power-bi.md`).
- Textes en français simple, sans tiret cadratin.

## Quand s'arrêter

Arrête-toi, explique pourquoi en termes simples et rédige pour elle un court message à transmettre à une personne technique (ce qui est demandé, ce que tu as constaté, les fichiers concernés) dans ces cas :

- la source a changé de structure au point de devoir réécrire la méthode, ou la demande change la méthode de calcul du besoin ;
- les tests ne passent pas après deux tentatives raisonnables ;
- l'action demande un accès que tu n'as pas (compte, licence, paramètre d'administration Power BI ou GitHub) ;
- la demande mettrait des données internes dans le dépôt public ;
- tu n'es pas sûr du résultat. Dans le doute, ne publie rien : la version en ligne reste valide.
