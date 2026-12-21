# Base « Besoins en logement » : consignes pour Claude Code

Lire ce fichier en entier avant de travailler. Les personnes qui reprennent le projet ne sont pas techniciennes : la compétence `.claude/skills/besoins-logement/` dit comment leur parler et quelles demandes reviennent souvent. Ce fichier-ci donne les règles techniques.

## Le projet

- Projet « Besoins en logement », commandité par Procivis (réseau coopératif de l'immobilier) : combien de logements construire en France, où, pour qui et quand, jusqu'en 2050. Méthode du SDES (besoins en logements, 2025), hypothèses de l'outil Trajectoire Logements 2050 de la CERC Auvergne-Rhône-Alpes, étendues à la France entière.
- Ce dépôt porte la **base de données publique**, le **site de consultation** (`docs/`, GitHub Pages), le **robot de mise à jour** (GitHub Actions) et le **rapport Power BI de la restitution globale** (`powerbi/restitution_globale/`).
- **Tout ce qui est dans ce dépôt est public, historique compris : aucune donnée interne de Procivis ici.** La restitution stratégique, qui utilise des données internes, vit dans un autre dossier et un dépôt privé ; ne jamais y copier de fichier depuis ce dépôt ni l'inverse.
- Sécurité : ne jamais demander, lire ni écrire de mot de passe ou de jeton ; la personne se connecte elle-même. Toute modification passe par une branche et une demande de modification (pull request) qu'une personne responsable du projet accepte. Demander son accord avant toute suppression et avant de publier quoi que ce soit.
- Langue des textes : français simple, sans tiret cadratin, sans jargon (expliquer un terme technique entre parenthèses). Charte Procivis 2025 : vert `#97C33D`, gris `#515459`, fond `#F5F5F5`, touches rose `#FF3E65`, bleu `#005CCE`, turquoise `#61D2D1`, bleu clair `#00ACFF`, jaune `#FFC400`. Jamais `#004B87` ni `#E30613`. Police Gotham, sinon Arial.

## Structure

```
pipeline/
  geo.py               géographie : communes au 1er janvier 2026 (COG), passage des anciens codes (vers_cog2026), appartenances
  CONTRAT_SOURCES.md   contrat d'un module de source (à lire avant d'en ajouter ou d'en modifier un)
  sources/*.py         un module par source (charger(cache) -> blocs) ; _melodi_commun.py = outils Insee Melodi
  tester_source.py     teste un module : cd pipeline && python3 tester_source.py <module> (doit afficher CONTRAT RESPECTÉ)
  run_all.py           exécute tous les modules (second essai en cas d'échec), l'assemblage, powerbi.py, puis collecte.py ;
                       s'arrête en erreur (code 1, rien n'est publié par le robot) si une source reste en échec, si des
                       indicateurs publiés disparaissent, si powerbi.py échoue ou si un des TopoJSON de docs/geo manque ;
                       compte rendu dans docs/data/derniere_execution.json et le résumé GitHub Actions
  assembler.py         produit docs/data : un Parquet par thème (7 niveaux empilés), CSV compressés, territoires, dictionnaire, sources, meta.json
  powerbi.py           produit docs/data/powerbi/ pour le rapport Power BI ; table de correspondance des noms stables en tête
  test_powerbi.py      tests des fichiers Power BI sur les chiffres de contrôle : python pipeline/test_powerbi.py
  contours.py          produit docs/geo/ (contours simplifiés) ; lancé à la main une fois par an, pas par le robot (Node.js nécessaire)
  collecte.py          produit COLLECTE.md (une fiche par source : page, adresse de téléchargement, millésime)
  sne.py               demande de logement social, lancé à la main
  catalogue/registre_sources.csv        catalogue des sources repérées et leur état d'intégration
  catalogue/suppressions_acceptees.csv  indicateurs retirés volontairement (indicateur, date, raison), lu par le robot
docs/                  site GitHub Pages : index.html, assets/, .nojekyll
  data/*.parquet       la base publiée ; csv/<theme>.csv.gz ; dictionnaire.csv ; sources.csv ; meta.json ; derniere_execution.json
  data/powerbi/        fichiers légers du rapport Power BI (CSV point-virgule, gzip, noms de colonnes stables)
  geo/                 contours simplifiés (régions, départements, zones d'emploi, EPCI, communes) en .topojson et .geojson
powerbi/restitution_globale/   projet Power BI (PBIP) de la restitution globale et son générateur : lire son LISEZMOI.md
.github/workflows/     mise-a-jour.yml (robot mensuel) et vigie.yml (contrôle du 10 du mois)
.claude/skills/besoins-logement/   compétence Claude du projet (règles de conduite, demandes courantes)
documentation/         guide du projet pour les personnes (PDF et Word)
outils/serveur_local.py   serveur local avec requêtes Range pour tester le site
cache/                 téléchargements (ignoré par git)
```

## La base

- Environ 2 600 indicateurs (voir `docs/data/meta.json`), 13 thèmes, 7 niveaux : France, régions, départements, zones d'emploi 2020, EPCI 2026, territoires d'industrie, communes 2026 (36 738 territoires).
- Thèmes : territoire, population, menages, profils, logement, construction, besoins, marche, revenus, emploi, economie, equipements, risques_energie. Colonnes communes : `niveau`, `code`, `nom`, puis les indicateurs (libellé, définition, unité, source dans le dictionnaire).
- Chiffres de contrôle France (scénario haut du SDES) : besoin en construction 340 804 logements par an en 2020-2030, 335 354 en 2030-2040, 179 622 en 2040-2050 ; mises en chantier estimées 278 500 par an (moyenne 2023-2025). `pipeline/test_powerbi.py` les vérifie : à mettre à jour si le SDES ou Sitadel changent.

## Règles de la base (ne pas casser)

- Une seule géographie : communes COG 2026, toujours via `geo.vers_cog2026()`. Une source qui donne la ville entière ET ses arrondissements (Paris, Lyon, Marseille) doit écarter les arrondissements, sinon double compte.
- Agrégation : `somme` (effectifs), `ratio` (somme du numérateur / somme du dénominateur, jamais de moyenne de taux), `non_additif` (médianes, prix, indices : valeur publiée au niveau quand elle existe, sinon moyenne pondérée, sinon vide), `texte` (commune seulement), `calcul` (synthèse du besoin recalculée par niveau dans `assembler.synthese_besoins`).
- Valeur secrète ou absente = vide, jamais 0.
- Chaque indicateur documenté (libellé, définition simple avec la source, unité, année). Une source nouvelle entre dans le catalogue et passe de « À intégrer » à intégré.
- Données ouvertes uniquement, téléchargeables sans compte ni clé.
- Les noms de colonnes de `docs/data/powerbi/` sont stables : à une nouvelle édition d'une source, seule la table de correspondance en tête de `powerbi.py` change. Ne jamais renommer ni supprimer une colonne lue par le rapport sans adapter le rapport.

## Le robot

- `mise-a-jour.yml` tourne le 3, le 4 et le 5 de chaque mois à 4 h 17 (UTC), et à la main (bouton « Run workflow »). GitHub retarde parfois une exécution planifiée : celle du 3 décembre 2026 n'a démarré que le 4. Un essai planifié qui trouve une exécution réussie dans le mois s'arrête sans rien faire.
- Il lance `pipeline/run_all.py`, puis publie `docs/data` et `COLLECTE.md` par un commit signé `robot-mise-a-jour`, seulement si `run_all.py` se termine sans erreur. Sans donnée nouvelle, il ne publie rien, c'est normal.
- En cas d'échec, il ouvre un ticket (onglet Issues) « La mise à jour de la base a échoué (AAAA-MM) », un seul par mois, avec les sources en échec et les indicateurs disparus. Une exécution réussie ferme les tickets d'alerte ouverts. Les personnes qui suivent le dépôt (bouton « Watch ») reçoivent les tickets par courriel.
- `vigie.yml`, le 10 de chaque mois, ouvre un ticket si la dernière exécution réussie date de plus de 40 jours.
- Une disparition d'indicateur voulue (nouvelle édition qui remplace l'ancienne) se déclare dans `pipeline/catalogue/suppressions_acceptees.csv` ; les autres disparitions arrêtent la publication. Exemple : en novembre 2026, la SNCF ne publie plus que la fréquentation 2025 des gares.
- GitHub suspend les tâches planifiées d'un dépôt public après 60 jours sans activité. Une suite d'échecs ne crée pas de commit : traiter les échecs sans attendre ; si la suspension arrive, bouton « Enable workflow » dans l'onglet Actions.

## Le rapport Power BI de la restitution globale

- Projet PBIP (modèle en TMDL, rapport en PBIR) dans `powerbi/restitution_globale/`, version v7 du 21 décembre 2026. **Lire son `LISEZMOI.md` avant toute modification.**
- Il lit les fichiers publiés sur le site (`docs/data/powerbi/`, `docs/geo/`) par adresse web, jamais des fichiers locaux. Connexion aux sources web : Anonyme, niveau de confidentialité Public.
- **Il est généré par des scripts** (`powerbi/restitution_globale/outils/`) : une modification faite à la main dans Power BI Desktop est perdue à la génération suivante. Modifier les scripts, régénérer, vérifier la page masquée Contrôle (écart 0), proposer le tout par une demande de modification.
- Hypothèses modifiables dans la table `Parametres` du modèle ; méthode expliquée dans les pages Méthode et Hypothèses du rapport.

## À faire

1. **Dates des sources lues en continu** : `dpe`, `dvf_stats`, `catnat`, `gares` ont des dates écrites en dur dans leurs libellés. Les lire dans les données (date du dernier enregistrement), en gardant des noms de colonnes stables pour Power BI.
2. **Veille des nouvelles éditions.** Presque tous les scripts visent une édition précise : le robot les relance, mais ils retéléchargent la même édition.
   - Écrire `pipeline/veille.py`, lancé par le robot avant le recalcul : pour chaque source, trouver la dernière édition publiée (API data.gouv, catalogue Melodi de l'Insee, millésimes DiDo du SDES, portails Opendatasoft et data-fair) et la comparer à celle du script ; si elle est plus récente, ouvrir ou compléter un ticket « Nouvelle édition disponible : <source> ».
   - Ensuite, source par source, faire chercher la dernière édition par le script lui-même quand la structure du fichier ne change pas ; sinon les garde-fous de `run_all.py` bloquent la publication, c'est voulu.
   - Adresse de fichier figée : `aav`, `copro`, `densite`, `dispositifs_anct`, `ircom`, `lovac`, `loyers`, `qpv`, `sru`, `trait_de_cote`, `zonage_abc`, `zones_tendues`.
   - Millésime, date ou années écrits dans le script : `sitadel` (change chaque mois, à traiter en premier), `rpls`, `caf`, `accueil_enfant`, `apl`, `energie_conso`, `france_travail`, `urssaf`, `thrs`.
   - Insee Melodi (`rp_*`, `filosofi`, `economie_insee`, `equipements_insee`, recensement de `besoins_sdes`) : un nouveau millésime fera échouer le script ou changer des noms de colonnes ; adapter alors le script.
   - Fixes par nature : `besoins_sdes` (étude du SDES, juin 2025), `zone_climatique`, `ptz` (dernier fichier ouvert : prêts 2017 à 2021).
3. **Compléter la base** avec les sources « À intégrer » du catalogue, en tête : consommation d'espaces (P2-005), Cartofriches (E7-09), EmpCom (E7-21), DPE des logements neufs. Puis les zonages inondation, DRIAS, FINESS, Sirene.
4. **Contours** : refaire `docs/geo/` en janvier quand la géographie des communes change, et mettre à jour la correspondance des communes dans `geo.py`.

## Points de vigilance des données

- Recensement : rien pour Mayotte. Filosofi : à la commune, seulement médiane et taux de pauvreté ; déciles aux niveaux supérieurs ; valeur France = France métropolitaine.
- DVF : pas de médiane annuelle publiée (moyenne des médianes mensuelles pondérée par les ventes). Alsace-Moselle et Mayotte absentes.
- LOVAC : effectifs masqués dans beaucoup de petites communes (sommes = minimums) ; rupture de méthode en 2026.
- PTZ : commune publiée seulement par groupes d'au moins 11 prêts (sommes très sous-estimées).
- SRU : taux publié seulement. CAF : effectifs arrondis à 5. France Travail : catégories ABC, 4e trimestre. DPE : nombre de diagnostics, pas de logements.
- Valeurs publiées aux niveaux supérieurs parfois en géographie 2025 : les codes disparus en 2026 retombent sur la moyenne pondérée.
- Le besoin est un scénario (scénario haut du SDES, fourchette bas / central / haut dans `besoins_periode_scenarios`), pas une prévision.

## Points de vigilance techniques

- Historique git : chaque version publiée d'un thème modifié s'ajoute à l'historique. Les sorties sont reproductibles (bibliothèques épinglées, CSV sans date) : un thème inchangé ne crée pas de version. Si le dépôt approche 1 Go, publier le site par `actions/upload-pages-artifact` et `actions/deploy-pages` ou alléger l'historique.
- Power BI : chaque actualisation télécharge les CSV des thèmes utilisés ; une actualisation par jour suffit (bande passante de GitHub Pages : 100 Go par mois, limite souple).
- Ne pas mettre à jour DuckDB-WASM au-delà de 1.29.0 sans retester la lecture partielle des Parquet.
- Sous Windows, Python se lance par `py` (l'alias `python` ouvre le Microsoft Store) ; utiliser un environnement virtuel avec `requirements.txt` pour `run_all.py`.

## Commandes

```
pip install -r requirements.txt
python pipeline/run_all.py                 # tout recalculer (long : environ 2,2 Go à télécharger si le cache est vide)
python pipeline/run_all.py lovac dvf_stats # quelques modules puis assemblage
cd pipeline && python3 tester_source.py <module>
python pipeline/collecte.py                # régénérer COLLECTE.md seul
python pipeline/powerbi.py                 # régénérer docs/data/powerbi seul, à partir de docs/data
python pipeline/test_powerbi.py            # tests des fichiers Power BI (chiffres de contrôle France)
python pipeline/contours.py                # contours de docs/geo (une fois par an ; Node.js nécessaire)
python3 outils/serveur_local.py docs 8000 --prefix /besoins-logement/   # tester le site sur http://localhost:8000/besoins-logement/
```
