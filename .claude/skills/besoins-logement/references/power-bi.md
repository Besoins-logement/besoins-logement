# Rapports Power BI du projet

## La restitution globale : ce qu'il faut savoir

- Le rapport répond à : que construire, combien, où, pour qui, quand. Il s'ouvre sur la page **En synthèse**. Pages, par groupe :
  - Synthèse : En synthèse ;
  - Le besoin : Aujourd'hui, Demain, Où ;
  - Le contexte : Pour qui, Profils, Logements, Revenus, Marchés, Emploi, Climat ;
  - Annexes : Méthode, Hypothèses (lexique et paramètres) ;
  - page **Contrôle**, masquée, qui compare les chiffres du rapport à ceux de la base (écart attendu : 0).
- On choisit un territoire (France, région, département, zone d'emploi ou EPCI) dans le panneau de gauche ; toutes les pages s'adaptent et comparent au territoire qui le contient (le parent) et à la France. Le besoin n'est pas calculé sous l'EPCI.
- Le rapport lit les fichiers publiés par le robot dans `docs/data/powerbi/` et les contours de `docs/geo/`, par leur adresse web sur le site, jamais des fichiers d'un poste.
- **Il est généré par des scripts, jamais monté à la main.** Scripts dans `outils/`, projet au format PBIP (dossier de fichiers texte que Power BI Desktop ouvre) dans `powerbi/restitution_globale/`, mode d'emploi technique dans `powerbi/restitution_globale/LISEZMOI.md`. Les hypothèses chiffrées modifiables sont dans la table `Parametres`. Lire `CLAUDE.md` et ce `LISEZMOI.md` avant d'y toucher.
- Si ces dossiers ne sont pas dans le dépôt, le dire tout de suite : le rapport ne peut pas être modifié tant qu'ils n'y sont pas. Ne rien reconstruire de mémoire.

### Les choix de méthode à savoir expliquer (détail dans la page Méthode du rapport)

- **Rythme actuel de construction** : une seule mesure partout, les mises en chantier estimées par le SDES, moyenne 2023-2025 (elle corrige les déclarations tardives d'ouverture de chantier). Le rythme moyen 2013-2022 est montré à titre de comparaison : 2023-2025 sont des années de crise de la construction.
- **Produits** : le besoin est réparti par composante (le mal-logement va au logement très social, les résidences secondaires au marché libre) et, pour le reste, selon les revenus des ménages, calés sur les parts nationales de ménages sous les plafonds du logement social (source ANCOLS). Produits affichés : social PLAI (très social), social PLUS, intermédiaire (PLS, et LLI en zones tendues), PSLA et BRS (accession aidée), libre, haut de gamme. L'accession aidée tient compte du prix plafond PSLA et d'une décote du BRS sur le prix du neuf (paramètre).
- **Forme et taille** : les petits logements vont en collectif ; pour les autres, la part de maisons suit ce que choisissent les ménages qui ont emménagé récemment, pas ce qui se construit déjà. Les tailles (T1 à T5 et plus) suivent la composition des ménages qui emménagent.
- **Publics** : âge de la personne de référence des ménages qui emménagent ; le mal-logement et les résidences secondaires sont montrés à part.
- **Scénarios** : le besoin est celui du scénario haut du SDES, avec la fourchette bas / central / haut affichée à côté.
- Ce sont des ordres de grandeur pour orienter, pas une programmation.

## « Change quelque chose dans la restitution globale »

1. Lire `CLAUDE.md`, le `LISEZMOI.md` du rapport et les scripts concernés. Expliquer ce qui va changer sur quelle page, et attendre son accord.
2. Dans une branche : modifier les scripts (jamais les fichiers générés à la main), régénérer le projet PBIP, vérifier que la page Contrôle reste à 0 et que les chiffres de contrôle sont inchangés quand ils doivent l'être.
3. Ouvrir une demande de modification qui décrit le changement en français simple, avec la page et le visuel concernés.
4. La guider pour l'accepter (**Merge pull request** puis **Confirm merge**), puis pour ouvrir la nouvelle version (section suivante).

## Ouvrir la restitution globale sur son poste (guidage pas à pas)

Power BI Desktop est gratuit ; sans licence Pro, on peut ouvrir, actualiser, vérifier et exporter en PDF, mais pas publier.

1. Sur la page du dépôt GitHub, bouton vert **Code** puis **Download ZIP**.
2. Ouvrir le fichier téléchargé et choisir **Extraire tout** (Windows), dans un dossier facile à retrouver (par exemple Documents).
3. Dans le dossier extrait, aller dans `powerbi`, puis `restitution_globale`, et double-cliquer sur le fichier qui se termine par `.pbip`. Power BI Desktop s'ouvre.
4. Cliquer sur **Actualiser** dans le ruban Accueil.
5. Vérifier la page **Contrôle** : les écarts doivent être à 0. Sinon, s'arrêter et le dire.
6. Pour diffuser sans licence : **Fichier** > **Exporter** > **Exporter au format PDF**.

## Publier un rapport (avec une licence Power BI Pro)

Valable pour la restitution globale et pour la restitution stratégique. Pour la stratégique, partir du fichier `.pbip` de son dossier partagé synchronisé (jamais d'un dépôt GitHub) et lire d'abord le `CLAUDE.md` de ce dossier.

1. Ouvrir le rapport dans Power BI Desktop, **Actualiser**, vérifier la page **Contrôle**.
2. **Accueil** > **Publier** > choisir l'espace de travail du projet > **Sélectionner** > confirmer le remplacement du rapport existant s'il y en a un.
3. La restitution stratégique va dans un espace de travail à accès restreint et n'est **jamais** publiée sur le web.

## Premier jour avec la licence Power BI Pro

À faire une seule fois, quand elle reçoit sa licence, pour que les rapports ne dépendent plus de l'ancienne responsable. Une étape à la fois.

1. Aller sur `app.powerbi.com` et se connecter avec son compte Procivis.
2. Ouvrir **Espaces de travail** dans la colonne de gauche et choisir l'espace du projet. S'il n'apparaît pas, l'administrateur Power BI de Procivis doit lui en donner l'accès (lui rédiger le message), ou bien elle publie les rapports depuis son poste (section précédente) dans un espace de travail qu'elle crée.
3. Si les rapports n'y sont pas encore, les publier (section précédente).
4. Pour chaque rapport, repérer son **modèle sémantique** (même nom que le rapport, icône différente), cliquer sur les trois points **...** puis **Paramètres**.
5. En haut de la page des paramètres, cliquer sur **Reprendre** (Take over) et confirmer. Le modèle lui appartient désormais.
6. Ouvrir **Informations d'identification de la source de données** et cliquer sur **Modifier les informations d'identification** pour chaque source :
   - sources web du site de la base : **Anonyme**, niveau de confidentialité **Public** ;
   - fichiers internes de la restitution stratégique (dossier partagé) : **OAuth2** avec son compte Procivis, niveau **Organisationnel**.
   Puis **Se connecter**.
7. Ouvrir **Actualisation planifiée**, l'activer, choisir une fréquence quotidienne avec une heure en milieu de journée (le robot met à jour la base entre le 3 et le 5 du mois), et cocher l'envoi des notifications d'échec. **Appliquer**.
8. Lancer une actualisation à la main (icône d'actualisation à côté du modèle) et vérifier dans **Historique d'actualisation** qu'elle a réussi.
9. Partage : ajouter dans l'espace de travail les personnes qui doivent voir les rapports (elles ont besoin d'une licence Pro). Pour rendre **la seule restitution globale** publique, rédiger pour elle le message à l'administrateur Power BI de Procivis lui demandant d'autoriser « Publier sur le web » ; la restitution stratégique reste privée.

## Problèmes fréquents

- **Actualisation en échec** : souvent une colonne attendue absente ou une adresse de fichier changée. Vérifier que la dernière mise à jour du robot a réussi, comparer les colonnes de `docs/data/powerbi/` avec celles qu'attend le rapport, corriger par les scripts.
- **Une carte ne s'affiche pas** : vérifier les contours dans `docs/geo/` et, si le rapport est public, que l'administrateur a autorisé les visuels concernés (les cartes Deneb sont des visuels personnalisés).
