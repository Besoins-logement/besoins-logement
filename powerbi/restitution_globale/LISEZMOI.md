# Restitution globale « Besoins en logement en France » : projet Power BI

## Dans le dépôt GitHub (depuis le 21 décembre 2026)

Le projet est dans le dossier `powerbi/restitution_globale` du dépôt, version v7 du 21 décembre 2026. Il ne contient que des données publiques : le modèle lit les fichiers publiés sur le site (`docs/data/powerbi/`), rien n'est stocké dans le projet.

Le dépôt est public : n'y mettre aucune donnée interne Procivis.

### Modifier le rapport dans Power BI Desktop, pas à pas

Il faut un compte GitHub qui a accès au dépôt, une version récente de Power BI Desktop et GitHub Desktop (logiciel gratuit : https://desktop.github.com).

1. **Récupérer le dépôt, une seule fois.** Ouvrir GitHub Desktop et se connecter avec son compte GitHub. Menu **File** > **Clone repository**, onglet **GitHub.com**, choisir `Besoins-logement/besoins-logement`, puis **Clone**. Environ 350 Mo sont téléchargés.
2. **Créer sa branche, à chaque série de modifications.** En haut de GitHub Desktop, **Current branch** > **New branch**, donner un nom court (par exemple `modifs-rapport`), puis **Create branch**. Les modifications restent à part tant qu'elles n'ont pas été relues.
3. **Ouvrir le rapport.** Menu **Repository** > **Show in Explorer**, puis ouvrir `powerbi` > `restitution_globale` > `restitution_globale.pbip`.
4. **Charger les données.** À l'ouverture, les pages sont vides : c'est normal, les données ne sont pas dans le dossier. Onglet **Accueil** > **Actualiser**. Si Power BI demande comment se connecter au site, choisir **Anonyme**, puis le niveau de confidentialité **Public**. Les données se chargent depuis le site public en quelques minutes.
5. **Modifier, puis enregistrer** (Ctrl+S). Vérifier ensuite la page masquée **Contrôle** : elle doit afficher « Tous les chiffres de contrôle sont retrouvés (écart 0) ».
6. **Envoyer les modifications.** Revenir dans GitHub Desktop : les fichiers modifiés s'affichent à gauche. En bas à gauche, résumer en une phrase ce qui a changé (champ **Summary**), cliquer sur **Commit to modifs-rapport**, puis sur **Publish branch** en haut. Cliquer enfin sur **Create Pull Request** : GitHub s'ouvre dans le navigateur, cliquer sur **Create pull request**.
7. **Relecture.** L'équipe projet relit la demande, reporte la modification dans les scripts du dossier `outils/` (sinon elle serait effacée à la prochaine génération du rapport), puis l'accepte.

### Modifier par les scripts (méthode de l'équipe projet)

Modifier `outils/` (mesures DAX dans `mesures*.py`, pages dans `pages_v4.py` et `rapport.py`), puis lancer `python outils/generer_pbip.py --forcer` avec Desktop fermé. Les scripts lisent les données de `docs/data/powerbi/`, les contours de `docs/geo/` et les images de `maquette/` (miniatures des pages, logo). Vérifier ensuite la page **Contrôle** (écart 0).

Projet au format PBIP (modèle sémantique en TMDL, rapport en PBIR), créé le 24 novembre 2026, passé à la maquette v4 le 1er décembre 2026 (`rapport/maquette/v4/`, dix images qui font foi), puis à la v5 le 2 décembre 2026 (`prompt_claude_code_v5_analyse.md` : lots A, B et C, voir « Restitution v5 » plus bas), puis à la v6 le même jour (lisibilité et récit, voir « Restitution v6 »), puis à la v7 le 21 décembre 2026 (`prompt_claude_code_v7.md` : méthode et visuel, voir « Restitution v7 »). Il est rangé ici, à côté du dépôt public `besoins-logement`, et non dedans : les rapports à données Procivis ne doivent jamais se retrouver dans le dépôt.

```
restitution_globale.pbip              à ouvrir dans Power BI Desktop
restitution_globale.SemanticModel/    modèle : 26 tables, 4 relations, 518 mesures (TMDL)
restitution_globale.Report/           rapport : 15 pages + pages masquées « Contrôle » et « Essai Deneb » (PBIR)
theme_procivis.json                   thème Procivis 2025 (déjà appliqué au rapport)
outils/generer_pbip.py                génère le projet, ou seulement le rapport (--rapport) : voir plus bas
outils/mesures.py                     mesures DAX de la v1 encore utilisées, contrôles ; importe mesures_v4.py à la fin
outils/mesures_v4.py                  mesures de la v4 (dont les images SVG), tailles des images (TAILLES)
outils/mesures_v5.py                  mesures de la v5 : produits et calage ANCOLS, paramètres, ménages en plus, page Marchés, argiles, contrôles 25 à 51
outils/mesures_v7.py                  mesures de la v7 : PSLA et BRS, rythme unique, forme, publics, tailles, production par produit, code couleur, contrôles 65 à 67
outils/svg_dax.py                     aides pour écrire des images SVG en DAX, pictogrammes de la maquette (ICO)
outils/pages_v4.py                    les treize pages, l'en-tête, le panneau (segment Scénario), les cartes, l'essai Deneb
outils/rapport.py                     briques PBIR (textes, boutons, segments, graphiques, cartes), thème, écriture du rapport
outils/valider_tmdl.ps1               valide le modèle avec la bibliothèque de Power BI Desktop, sans l'ouvrir
../sauvegardes/v1_2026-11-24/         rapport, modèle et outils de la v1 (avant la maquette v4)
../sauvegardes/v6_2026-12-21/         rapport et modèle tels qu'ils étaient avant la régénération v7
../restitution_v7_demo/               copie d'essai de la v7, à ouvrir dans Desktop pour la vérifier
```

## Ouvrir le projet

1. Les données sont lues sur le site de la base (`https://besoins-logement.github.io/besoins-logement/data/powerbi/*.csv.gz`).
   Depuis le 1er décembre 2026 (demande de fusion n° 4 fusionnée, site publié), le projet lit de nouveau les fichiers publiés. L'option `--local` de `generer_pbip.py` sert seulement à essayer des données pas encore publiées (fichiers de `besoins-logement/docs/data/powerbi` sur ce poste) ; régénérer sans elle avant de publier le rapport.
2. Ouvrir `restitution_globale.pbip` dans Power BI Desktop, puis **Actualiser** si les données ne sont pas en cache. Au premier accès au site : authentification **Anonyme**, niveau de confidentialité **Public**.
3. Vérifier la page masquée **Contrôle** : « Tous les chiffres de contrôle sont retrouvés (écart 0) » (62 contrôles : France, Nouvelle-Aquitaine, Gironde, Creuse ; calage ANCOLS ; sommes des produits, tailles, formes et publics égales au besoin ; chiffres des sources du lot B ; rythme unique de la v7). Les contrôles restent sur le scénario haut.

## Les pages (v4)

En synthèse, Aujourd'hui, Demain, Où, Pour qui, Logements, Revenus, Emploi, Climat, Méthode ; le rapport s'ouvre sur En synthèse. Plus d'Accueil ni de Fiche territoire (leurs chiffres sont répartis dans les pages, voir la correspondance v1 → v4 du compte rendu).

- **Cadre commun** : en-tête (logo, titre, sous-titre avec la date de la base, badge « Vous regardez » à droite, image SVG qui raccourcit les noms longs), dix onglets à pictogramme (vert, blanc sur l'onglet actif), panneau de gauche synchronisé entre les pages (Niveau en liste, Territoire avec recherche, « Effacer les sélections », note), ligne des sources. Plus de segments Période ni Besoin : besoin actuel 2020-2030 par défaut (mesure `Période choisie`), les trois décennies sur la page Demain.
- **Panneau** : le segment Niveau filtre seulement la liste des territoires (interactions « aucune » vers les autres visuels) ; le rapport montre le territoire choisi dans Territoire, la France à l'ouverture. Changer de niveau sans choisir de territoire garde donc le dernier choisi au lieu de vider la page. Sans territoire (après « Effacer les sélections »), les images invitent à en choisir un et le badge dit « Aucun territoire ».
- **Blocs sans équivalent natif** (anneau des produits, jauges, pyramide, barres appariées, listes classées...) : mesures qui renvoient une image SVG (dossier `Images` de la table Mesures), affichées par des visuels Image (URL calculée). Quand la source ne publie pas la donnée (Filosofi dans les DOM, DVF en Alsace-Moselle, Mayotte hors champ), l'image affiche une phrase grise au lieu de rester vide.
- **Pictogrammes** : écrits par `pages_v4.ecrire_pictogrammes` dans les ressources du rapport, à partir des tracés de la maquette (`svg_dax.ICO`).
- **Paramètres** : table `Parametres` (plafonds de ressources 2026, prix PSLA par zone) ; changer la valeur là, pas dans les mesures.

## Restitution v5 (2 décembre 2026)

Demande : `prompt_claude_code_v5_analyse.md` (hors dépôt) (lots A, B, C). Données du lot B : demande de fusion n° 6 du dépôt (branche `sources-v5`).

- **Treize pages** : En synthèse, Où, Aujourd'hui, Demain, Pour qui, **Profils**, Logements, **Marchés**, Revenus, Emploi, Climat, Méthode, **Paramètres**. Règle de l'équipe projet « ne supprimer aucune donnée : si une page déborde, la répartir sur deux pages » : Pour qui (combien de ménages, et lesquels : ménages, ménages en plus 2012-2023 par âge et par taille, composition, pyramide 2012/2023) et Profils (qui sont-ils : profils, personnes seules, CSP, pauvreté venue de Revenus) ; Marchés reçoit les blocs du lot B prévus sur Logements, qui était pleine ; Paramètres porte la table complète, trop longue pour la page Méthode. Division Pour qui / Profils confirmée par l'équipe projet le 2 décembre 2026.
- **Paramètres** : toutes les hypothèses chiffrées sont dans la table `Parametres` (colonnes Cle, Libelle, Valeur, Unite ; colonne calculée `Valeur affichée`), lues par la mesure `para(cle)` et listées sur la page Paramètres. Changer une valeur là, puis actualiser. Valeurs par défaut : `mesures_v4.PARAMETRES` (plafonds 2026, prix PSLA, seuil « presque couvert ») et `mesures_v5.PARAMETRES_V5` (calage ANCOLS 25 / 54 / 70 %, Île-de-France × 1,15, crédit 25 ans à 3,3 %, apport 10 %, effort 35 %, frais 2,5 %, neuf / ancien 1,25 dans les DOM, haut de gamme au-delà de 2 fois le seuil du libre, rythme long 2013-2022, réhabiliter d'abord à 5 fois le besoin, argiles 20 %...).
- **Scénarios du SDES** (lot B1) : `besoins_periode` a une ligne par scénario (haut, central, bas). **Toute mesure qui lit `Besoins_periode` doit filtrer le scénario** (`mesures.SCEN` : mesure `Scénario choisi`, segment « Scénario » du panneau, haut par défaut comme la CERC ; les contrôles : `SCEN_HAUT`), sinon les sommes triplent. La fourchette « entre X et Y selon le scénario » (mesure `Fourchette besoin (texte)`) n'est plus affichée depuis la v6.
- **Prix du neuf** (lots A1, B3) : prix moyen ECLN des appartements neufs du territoire ; sous le département, celui du département × l'écart de prix de l'ancien (DVF) ; sans aucune vente ECLN dans le territoire ni son département (14 départements de métropole, les DOM) : ancien × `coef_neuf_ancien`, sans doute sous le coût réel ; la note du bloc le dit (mesure `_Prix neuf estimé sur l’ancien`).
- **Page Marchés** : marché du neuf (ECLN, département et au-dessus, le département avec une mention pour un EPCI ou une zone d'emploi), maison neuve (EPTB, région seulement ; le coût total n'est pas publié), pression sur le logement social (SNE), foncier (Cerema, m² par logement commencé), prêts à taux zéro (2021, communes publiées seulement : des minimums). Un bloc n'apparaît que si sa colonne existe dans les fichiers publiés (`mesures_v5.MARCHES`).
- **Argiles** (lot B6) : bloc de la page Climat ; phrase de « Collectif ou maisons ? » quand l'exposition forte dépasse `seuil_argiles_forte`. Les parts sont publiées en % (0 à 100) : les mesures divisent par 100.
- **Couleurs** : vert pour « couvert » et pour la plus grande valeur d'une comparaison seulement ; territoire choisi en gris foncé et en gras ; rose #FF3E65 pour « non couvert ».
- Les fonctions de génération lisent les en-têtes des fichiers publiés pour savoir quelles colonnes existent (`BESOINS_DONNEES` : autre dossier, pour un essai avant publication).

## Restitution v6 (2 décembre 2026) : lisibilité et récit

Après la v5, jugée plus riche mais plus confuse (trop de tailles de texte, trop de notes, pages sans fil conducteur) :

- **Titres qui répondent** : le titre de six pages donne la conclusion pour le territoire choisi (`mesures_v5.TITRES_PAGES`, mesures `Titre page …`), la question de la page sans territoire ou sans donnée. Exemples (Gironde) : « on construit la moitié du besoin, il manque surtout du logement social » (En synthèse) ; « la construction a ralenti : 53 % du besoin couvert, contre 83 % au rythme 2013-2022 » (Aujourd'hui) ; « 2 160 logements neufs vendus en un an, pour un besoin de 6 000 en marché libre » (Marchés). Nom du territoire devant seulement s'il fait 26 caractères au plus (le titre tient sur une ligne).
- **En synthèse** revenue à la maquette v4 : un chiffre et un libellé par KPI (plus de fourchette ni de rythme 2013-2022 sous les chiffres, plus de bandeau) ; le rythme 2013-2022 est dans le titre d'Aujourd'hui, la production actuelle dans la phrase de chaque bloc, « réhabiliter d'abord » dans le titre.
- **Six tailles de texte dans les images** (`svg_dax.echelle`, appliquée par `S()`) : 12 (notes et texte gris), 14, 17, 22, 28, et les grands chiffres au-delà de 30.
- **Ordre en chapitres** : En synthèse, Aujourd'hui, Demain (le besoin et sa couverture) ; Où ; Pour qui, Profils (les ménages) ; Logements, Revenus, Marchés (les logements et leur prix) ; Emploi, Climat ; Méthode, **Hypothèses** (ancienne page Paramètres, même table `Parametres`).
- **Mêmes tranches d'âge partout** : la pyramide 2012/2023 passe à quatre tranches (moins de 40 ans, 40-64, 65-79, 80 et plus), comme les publics et les ménages en plus.
- **Moins de notes** : notes de bas de bloc de la page Marchés retirées (les sources sont en pied de page) ; note du panneau raccourcie.
- **Retours de l'équipe projet dans Desktop (3 décembre 2026)** : Pour qui : en haut, trois blocs côte à côte (combien de ménages, qui sont-ils, leur âge) ; en bas, sur toute la largeur, « combien de ménages en plus » en trois panneaux égaux (synthèse, par âge, par taille), libellés en 17 ; Profils : colonne de droite élargie (personnes seules, pauvreté), libellés des CSP plus grands ; Loyers en liste (pictogramme, libellé, valeur) ; Passoires sans débordement ; page Marchés en images, une forme par bloc (section « v6e : Marchés en images » de `mesures_v5.py`) : anneau des ventes face au besoin en libre, calendrier des mois pour vendre le stock (un carré par mois), immeubles à la hauteur du prix au m² de l'ancien et du neuf, maison sur son terrain (prix de l'une et de l'autre, total comparé à la France), rangée de demandeurs de logement social, carrés à l'échelle de la surface consommée par logement, dix maisons pour la part des PTZ dans le neuf ; un département sans vente de neuf (Creuse) affiche « pas de stock » et « pas de vente ».
- **Comparaisons** : dans les petits blocs (CSP, pauvreté, loyers, Marchés, argiles, étiquettes DPE), la France seule ; le territoire parent reste là où il fait le graphique (jauges de couverture, besoin pour 1 000 ménages, composition des ménages).
- **Vérifier la déformation** à chaque génération : aperçus de toutes les pages pour plusieurs territoires (noms longs, EPCI, DOM), aucun texte ne doit sortir de sa tuile ou de son bloc.

## Restitution v7 (21 décembre 2026) : méthode et visuel

Demande : `prompt_claude_code_v7.md` (hors dépôt) (retours de la direction et d'un expert UX sur la v6). Données : demandes de fusion n° 6 (lot B) et n° 7 (sources v7) du dépôt, fusionnées le 21 décembre 2026. Avancement et problèmes : `../../rapport/v7_avancement.md` ; décisions D1 à D18 : `../../rapport/v7_journal.md`. Aperçus : `../../rapport/v7_apercus/`.

Pages : En synthèse ; Aujourd'hui, Production, Demain, Où ; Pour qui, Emménagés, Profils, Logements, Revenus, Marchés, Emploi, Climat ; Annexes : Méthode, Hypothèses. « Production » et « Emménagés » sont nées du partage de pages trop pleines (règle de l'équipe projet : ne supprimer aucune donnée utile).

Méthode :
- **M1, accession aidée** : produits Social PLAI, Social PLUS, Intermédiaire (PLS, LLI en Abis, A, B1), PSLA, BRS, Libre, Haut de gamme. Seuil PSLA et BRS = seuil PLS × (plafond PSLA / plafond PLS), × 1,15 en Île-de-France. Prix PSLA : minimum entre le prix plafond HT de la zone ABC majoritaire des logements et le libre neuf ramené hors taxe (÷ 1,20, paramètre `tva_normale`), puis × (1 + TVA 5,5 %) × 70 m² + frais : un PSLA ne coûte jamais plus que le libre ; prix BRS : libre neuf × (1 − 35 %), paramètre `decote_brs`. Entre les plafonds PLUS et PSLA, un ménage solvable au prix BRS mais pas au libre va en PSLA s'il peut payer le PSLA, sinon en BRS ; les autres, sous le plafond PLS, en intermédiaire. Gironde : 1 580 PSLA par an, BRS 0 (avant le plafonnement du prix PSLA par le libre : 1 580 BRS, PSLA 0 ; neuf départements changent, liste dans `../../rapport/v7_changements_psla_brs.csv`). 44 des 97 départements aux revenus publiés n'ont pas d'accession aidée : le libre neuf y est accessible sous le plafond PLUS (dit sur la page Méthode).
- **M2, un seul rythme actuel** : mises en chantier estimées par le SDES en date réelle (`commences_estimes`), moyenne 2023-2025, partout (barres, rythme actuel, rythme 2013-2022, Méthode). Aucun territoire ne change de classe (la construction actuelle ne change pas). Gironde : rythme 2013-2022 de 14 800 par an (13 550 avec la série observée) ; France : 112 % du besoin au rythme 2013-2022.
- **M3, forme** : T1-T2 en collectif ; T3 et plus selon la part de maisons chez les ménages emménagés depuis moins de deux ans (recensement 2023). Production par forme face au besoin de chaque forme ; foncier des maisons (EPTB) face à l'objectif ZAN.
- **M4, publics et tailles** : publics selon l'âge des habitants qui ont changé de logement dans l'année (recensement 2023 ; aucun jeu ouvert ne croise l'ancienneté d'emménagement et l'âge de la personne de référence) ; mal-logement et résidences secondaires à part ; tailles T1 à T5 et plus selon les emménagés récents.
- **M5, production par produit** (page Production) : social face aux mises en service RPLS 2022-2024 (aucune source ouverte des agréments par territoire) et à la demande SNE ; PSLA et BRS « non mesurés » ; libre en promotion face aux réservations ECLN ; maisons en diffus face à l'individuel pur commencé.
- **M6** : fourchette des scénarios sous le besoin et la couverture ; stock de mal-logement et potentiel LOVAC ; passoires calées sur l'ONRE (13,8 %) ; calage ANCOLS à 24 % sous le PLAI ; arrondis au plus fort reste (les sommes bouclent) ; Méthode réécrite.

Visuel :
- **V1, couleurs** : palette de la v6, à la demande de l'équipe projet (3 décembre 2026) au lieu du bleu et du turquoise prévus : territoire choisi en vert `#97C33D`, parent en gris foncé `#515459`, France en gris clair ; couvert vert, couvert avec les vacants jaune, non couvert rose, presque couvert (90 % et plus) rose clair ; catégories en vert et gris ; DPE aux couleurs officielles ; sécheresse en une seule teinte brune (le bleu est exclu, le gris se confondrait avec le parent et la France). Le code couleur est rappelé dans le panneau de gauche.
- **V2** : comparaisons territoire, parent, France en trois barres fines étiquetées, dans cet ordre.
- **V3, cartes** : Deneb pour les cartes (territoire choisi cerné, contours superposés), Shape Map gardée pour les communes d'un EPCI (page Où) ; la carte de « Où construire en priorité ? » numérote les quatre EPCI de la liste. « Publier sur le web » demandera que l'administrateur autorise les visuels du SDK Power BI.
- **V4** : boutons sur une ligne, formats, flèches de tri retirées, étiquettes d'axe courtes.
- **V5** : titres qui concluent sur toutes les pages ; « Vous regardez » en pastille ; « Pages de référence, valables pour tous les territoires » sur Méthode et Hypothèses ; onglets en chapitres, Annexes à droite.
- **V6** : sigles expliqués à leur première apparition ; lexique de 35 termes sur la page Hypothèses.
- **V7** : signaux courts (étudiants, argiles) sur la page 1 ; barres grises, pastille de la classe et étiquettes au bout des lignes sur Demain ; un seul cadre « revenu nécessaire face au revenu médian » et une seule convention d'unités de consommation (celle du ménage acheteur, 1,6) sur Revenus ; schéma de la formule en tête de Méthode.

Contrôles : 62 chiffres, tous à 0 pour huit territoires (France, Île-de-France, Paris, Gironde, Bordeaux Métropole, Creuse, Guadeloupe, Martinique ; aperçus du 21 décembre 2026, modèle chargé avec toutes les données), dont l'accession non nulle en Gironde, les sommes des produits, tailles, formes et publics égales au besoin, le rythme unique (65, 66) et le rythme 2013-2022 de la Gironde (67).

Limites connues de la v7 :
- Guadeloupe, Martinique, Guyane : l'Insee ne publie pas leurs revenus (Filosofi) ; pas de détail par produit (page 1 : « Revenus non publiés (Filosofi) : pas de détail par produit » ; page Production : « besoin non réparti »). Mayotte reste hors champ.
- Région et France : chaque produit est la somme des départements (table calculée `Parts_departements`, parts de chaque département calculées une fois à l'actualisation), jamais un calcul avec des prix et revenus nationaux. En France, le besoin de la Guadeloupe, de la Martinique et de la Guyane n'est pas réparti par produit (dit sous l'anneau de la page 1). Contrôles 29, 62, 68 et 69.
- Prix du neuf estimé sur l'ancien (DVF × coefficient) là où l'ECLN n'a pas de ventes (EPCI, quatorze départements, DOM) : dit dans la note de la page Revenus.
- Aperçus : les visuels natifs (cartes, histogrammes) ne se voient que dans Desktop.

## Cartes

- **Cartes en couches** (En synthèse, Où, Emploi, Climat ; demande de la direction) : une seule carte Shape Map par page, sur les contours de tous les niveaux réunis (`carte_territoires.json`, fait par `pages_v4.topo_combine` à partir de `docs/geo/*.topojson`). Elle montre **toute la France, avec les couches emboîtées** : le lieu choisi dans le panneau découpé au niveau inférieur (la France en régions, une région en départements, un département en EPCI) en couleur vive ; autour, les autres départements de sa région en teinte moyenne et les autres régions en teinte claire (chaque territoire découpé est remplacé par ses parties, rien ne se superpose). Une zone d'emploi ou un EPCI (qui ne s'emboîtent pas), ou un département sans plusieurs EPCI (Paris, petite couronne), apparaissent parmi leurs voisins, le choisi en couleur vive. Règle unique : `mesures_v4.MODE`, `dans_carte()` (le découpage) et `autour_carte()` (le reste de la France) ; mesures `Sur la carte (Où)`, `Niveau de la carte`, `Lieu de la carte`, `Couleur classe (carte)` ; le classement, la légende et les titres (« Gironde, par EPCI ») suivent la même règle. Boutons + et − pour zoomer, info-bulle avec besoin, construction, couverture, manque et besoin pour 1 000 ménages. Un seul choix (celui du panneau), à la demande de l'équipe projet.
- **Pourquoi une seule carte** : quatre cartes superposées (une par niveau) bloquaient la souris (la carte vide du dessus captait le survol). Seuls les territoires qui ont des données sont dessinés, donc une carte avec tous les contours ne montre que le niveau voulu.
- **Communes (page Où seulement)** : quand un EPCI est choisi, ses communes remplacent l'EPCI sur la carte de la page Où, colorées par l'évolution annuelle des ménages 2012-2023 (le besoin n'existe pas sous l'EPCI ; la note sous la carte le dit), info-bulle : ménages 2023, évolution, prix médian au m² des maisons (DVF). Table `Communes` (sans relation) ajoutée à `Carte_territoires` (niveau « Commune ») ; contours dans `carte_territoires_communes.json` (environ 7,5 Mo, chargé par la seule carte de la page Où ; les autres cartes gardent le fichier de 1,2 Mo). La colonne `epci_dep` de `Carte_territoires` évite de recompter les EPCI à chaque ligne de carte (36 554 lignes avec les communes).
- **Police** : Arial partout (charte). Les images de la maquette ont été dessinées en Liberation Sans (remplaçante d'Arial sur un poste sans Arial) : mêmes largeurs, dessin de quelques lettres un peu différent.
- **Collectif ou maisons** (En synthèse) : deux grandes tuiles (part et volume par an), sans la rangée de dix pictogrammes (jugée peu lisible par l'équipe projet). La forme vient des **mises en chantier 2022-2024** par type (maisons : individuel pur et groupé ; collectif : collectif et résidences ; indicateurs `commences_maisons_3ans` et `commences_collectif_3ans`), plus des autorisations (la direction : une autorisation ne prouve pas la construction) ; même règle dans « Où construire en priorité ? » et « Maison ou appartement ? ».
- **Corrections du 1er décembre 2026** (`prompt_claude_code_v4_corrections.md`) :
  - comparaison au **territoire parent** partout où un visuel compare au territoire et à la France (composition, occupation, CSP, revenu fiscal, déciles, DPE, maisons, loyers, pauvreté, effort d'achat, notes) : territoire en vert, parent en gris foncé, France en gris clair ; pour une région, la France seule ; aides `ref_txt`, `par`, `nom_parent` de `mesures_v4.py`. La pyramide des âges reste territoire / France (trois séries la rendraient illisible) ;
  - **presque couvert** : un territoire non couvert dont la couverture atteint le seuil de la table `Parametres` (`seuil_presque_couvert`, 90 %) a une conclusion nuancée (les trois classes ne changent pas) ;
  - **publics en logements par an** (indicatif : besoin × part du public dans les ménages ; nombre de ménages en petit) ;
  - page **Méthode** : bloc « Que construire : comment c'est estimé » (produits, forme, taille, publics, priorités, limites) et lexique (PLAI, PLUS, PLS, LLI, PSLA, BRS, DOC, DAACT) ;
  - **Aujourd'hui** : jauges et tuiles « pour 1 000 ménages » agrandies, plus de vide en bas du bloc ;
  - contrôles 24 et 25 (forme de la Gironde : 42,0 % de maisons dans les mises en chantier, 7 140 maisons par an dans le besoin).
- **Pour qui, Revenus** : EPCI du périmètre du territoire choisi (`Dans le périmètre (EPCI)`). **Demain** : départements de France, une carte par décennie.
- **Périmètre d'un département** : ses EPCI (département principal) ; s'il n'en a aucun (Paris, Hauts-de-Seine, Seine-Saint-Denis), les EPCI qui y ont des communes (colonne `departements` de `territoires`), c'est-à-dire la Métropole du Grand Paris. Pour ces départements et le Val-de-Marne, « Collectif ou maisons » prend leurs propres autorisations, et « Où construire en priorité ? » explique que le besoin n'est pas calculé plus finement que l'EPCI.
- **Clic sur la carte de la page Où** (option A choisie par l'équipe projet le 2 décembre 2026) : la ligne au-dessus de la carte (`Info clic (Où)`) donne les chiffres du territoire ou de la commune cliqués, et le classement le met en vert ; le reste de la page ne change pas. Deneb s'affiche et fonctionne dans Desktop (après avoir rendu ses contours non cliquables, `fill: none`), mais ne peut pas porter les 34 875 communes : la page Où garde la Shape Map.
- **Clic sur les autres cartes** : met le territoire en évidence sans filtrer le reste de la page (interactions « aucune ») ; Power BI ne sait pas faire d'un clic un choix pour toutes les pages, ni descendre d'un niveau dans une Shape Map. Le choix se fait dans le panneau.
- **Deneb** (page masquée « Essai Deneb », point 7 des corrections) : la carte en couches de la page Où en Vega-Lite (contours des départements et des régions par-dessus, info-bulle, clic qui sélectionne et filtre les chiffres de la page). À tester dans Desktop (affichage, clic, temps) avant de remplacer la Shape Map de la page Où. Visuel certifié déclaré dans `report.json` (`publicCustomVisuals`). Pour « Publier sur le web », l'administrateur doit autoriser les visuels du SDK Power BI ; la sélection ne vaut que pour la page. À décider avant de remplacer les Shape Map.

## Ce qui a été vérifié, et comment

- Modèle TMDL relu par la bibliothèque TMDL de Desktop (`outils/valider_tmdl.ps1`) : valide.
- Modèle déployé sur une instance séparée du moteur de Desktop avec **toutes** les données : aucune mesure en erreur, 23 contrôles à 0 ; chaque mesure des pages évaluée pour la France, toutes les régions, départements, zones d'emploi et EPCI : rien de vide ni d'invalide hors lacunes des sources (Mayotte, DOM sans Filosofi, Alsace-Moselle sans DVF).
- JSON du rapport conformes aux schémas publiés par Microsoft (report 3.0.0, page 2.0.0, visualContainer 2.4.0) ; toutes les mesures et colonnes citées existent.
- Aperçus des pages (Gironde, Paris, Seine-Saint-Denis, Guadeloupe) comparés aux images de la maquette ; vérification dans Desktop par l'équipe projet (captures d'écran), décembre 2026.
- **Non vérifié** : « Publier sur le web » ; l'essai Deneb dans Desktop.

## Diffusion

- Service Power BI : actualisation planifiée une fois par jour (la base change au plus une fois par mois), source web en accès anonyme, pas de passerelle.
- « Publier sur le web » : à faire autoriser par l'administrateur Power BI de la Procivis, puis vérifier les cartes et les images sur le lien public.
- Les séparateurs des nombres affichés par les visuels suivent la langue du navigateur du lecteur ; les textes et images calculés sont toujours en français (`FORMAT(..., "fr-FR")`).

## Modifier ou régénérer le projet

Le rapport se modifie dans `outils/pages_v4.py` (et les mesures dans `mesures.py` / `mesures_v4.py`), pas dans Desktop : une modification faite dans Desktop serait perdue à la génération suivante.

- `py outils/generer_pbip.py --rapport` : refait seulement le rapport. Fermer Power BI Desktop avant (sinon il réécrit l'ancien rapport en enregistrant). Le modèle et ses données en cache restent. La version précédente est copiée dans `restitution_globale.Report.avant`.
- `py outils/generer_pbip.py --forcer` : refait tout le projet (modèle compris) ; actualiser ensuite dans Desktop. `--local` : requêtes sur les fichiers locaux (essai avant publication).
- Des mesures seules : remplacer `restitution_globale.SemanticModel/definition/tables/Mesures.tmdl` par celui d'un projet généré à côté, Desktop fermé et projet enregistré (les données en cache restent ; Desktop réécrit les autres fichiers TMDL à sa façon en enregistrant, c'est normal).

## À faire

- **Prix du neuf sans vente ECLN** (Creuse, Cantal, Lozère...) : l'ancien × 1,25 donne environ 1 100 €/m² en Creuse, sous le coût de construction, et presque tous les ménages « peuvent acheter un neuf ». Choisir un plancher (coût de construction) ou un autre repli ; la note du bloc et le titre de Revenus le signalent en attendant.
- **Publier le rapport v7** dans le service Power BI après vérification dans Desktop (ouvrir `../restitution_v7_demo` ou ce projet, actualiser, page Contrôle à 0). Les demandes de fusion n° 6 et n° 7 sont fusionnées : `besoins_periode` reste au scénario haut pour que la v4 en ligne reste juste ; la v7 lit `besoins_periode_scenarios`.
- **Lacunes des sources du lot B** : EPTB par département (seulement dans 13 classeurs régionaux des DREAL) ; ECLN sous le département et dans les DOM ; PTZ après 2021 (base ouverte arrêtée) ; demande de logement social pour 57 EPCI (fusions, parts de département).

- **Communes** : La direction souhaite descendre jusqu'à la commune sur les cartes. Le besoin du SDES n'existe pas sous l'EPCI : choisir l'indicateur à colorer par commune, puis exporter les communes et leurs contours (quelques Mo).
- **Deneb** : décider après l'essai dans Desktop et l'avis de l'administrateur (paramètre « visuels du SDK »).
- **DAACT** (logements achevés) : non intégrés (décision du 2 décembre 2026) ; les mises en chantier (DOC) suffisent.
- **Publier sur le web** : autorisation de l'administrateur, puis vérification du lien public.
