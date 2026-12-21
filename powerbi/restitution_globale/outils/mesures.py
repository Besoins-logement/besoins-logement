# -*- coding: utf-8 -*-
"""Mesures DAX de la restitution globale, rangées par dossier d'affichage (une page du rapport = un dossier).

Chaque mesure : (dossier, nom, expression DAX, format, description en français).
Règles : une mesure ne renvoie une valeur que pour un seul territoire (sinon vide : pas de total trompeur) ; taux et parts
recalculés à partir des numérateurs et des dénominateurs ; valeur absente = vide ; textes en français avec FORMAT(..., "fr-FR")
pour garder l'espace des milliers et la virgule décimale quelle que soit la langue du lecteur.
Le millésime des libellés est lu dans la table Correspondance (il change avec les éditions des sources)."""

import csv as _csv
import gzip as _gzip
import os as _os
from pathlib import Path as _Path

NBSP = 'UNICHAR(160)'
UN = 'HASONEVALUE(Territoires[id])'

# fichiers publiés lus pour savoir quelles colonnes existent (BESOINS_DONNEES : autre dossier, pour un essai)
_R = _Path(__file__).resolve().parents[3]   # racine du dépôt GitHub (ou dossier qui contient le dépôt)
DONNEES = _Path(_os.environ.get('BESOINS_DONNEES') or next((d for d in (_R / 'docs' / 'data' / 'powerbi', _R / 'besoins-logement' / 'docs' / 'data' / 'powerbi')
                                                            if d.exists()), _R / 'docs' / 'data' / 'powerbi'))


def entete(fichier):
    with _gzip.open(DONNEES / f'{fichier}.csv.gz', 'rt', encoding='utf-8') as f:
        return next(_csv.reader(f, delimiter=';'))


# v5, lot B1 : une ligne de besoins_periode par scénario du SDES ; toujours filtrer le scénario (choisi dans le panneau, haut par
# défaut ; les contrôles restent sur le haut, celui de la CERC Auvergne-Rhône-Alpes)
FICHIER_BP = 'besoins_periode_scenarios' if (DONNEES / 'besoins_periode_scenarios.csv.gz').exists() else 'besoins_periode'  # v7
SCENARIOS = 'scenario' in entete(FICHIER_BP)
SCEN = ', TREATAS({[Scénario choisi]}, Besoins_periode[scenario])' if SCENARIOS else ''
SCEN_HAUT = ', Besoins_periode[scenario] = "haut"' if SCENARIOS else ''

# formats d'affichage (codes invariants de Power BI ; l'espace avant % et € est insécable)
F_VOL = '#,0'
F_PCT = '0 %'
F_PCT1 = '0.0 %'
F_PCT2 = '0.00 %'
F_EUR = '#,0 €'
F_EUR2 = '0.00 €'
F_DEC1 = '0.0'
F_DEC2 = '0.00'
F_ENT = '0'

D_REG = '0 Réglages'
D_TXT = '0 Textes et titres'
D_CQ = '1 Combien et quand'
D_CQC = '1 Combien et quand\\Calculs'
D_OU = '2 Où'
D_FT = '3 Fiche territoire'
D_PQ = '4 Pour qui'
D_QL = '5 Quels logements'
D_RV = '6 Revenus'
D_EM = '7 Emploi'
D_CL = '8 Climat et risques'
D_CT = '9 Contrôle'


def mil(fichier, nom):
    """Millésime d'un indicateur lu dans la table de correspondance."""
    return f'LOOKUPVALUE(Correspondance[millesime], Correspondance[fichier], "{fichier}", Correspondance[nom_stable], "{nom}")'


def ind(col):
    """Valeur d'une colonne d'Indicateurs pour le territoire choisi (vide si plusieurs territoires)."""
    return f'IF({UN}, SUM(Indicateurs[{col}]))'


def arrondi(expr, n='[Arrondi effectifs]'):
    return f'VAR _x = {expr}\nRETURN IF(NOT ISBLANK(_x), ROUND(_x, {n}))'


def france(expr):
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{"FR"}}, Territoires[id]))'


def parent(expr):
    return (f'VAR _p = SELECTEDVALUE(Territoires[id_parent])\n'
            f'RETURN IF({UN} && NOT ISBLANK(_p), CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{_p}}, Territoires[id])))')


def compare(expr):
    """Ligne 1 = territoire, 2 = parent, 3 = France (table Comparaison) ; lignes en double masquées."""
    return (f'VAR _o = SELECTEDVALUE(Comparaison[Ordre])\nVAR _niv = SELECTEDVALUE(Territoires[niveau])\n'
            f'VAR _p = SELECTEDVALUE(Territoires[id_parent])\n'
            f'RETURN IF({UN},\n    SWITCH(TRUE(),\n        _o = 1, {expr},\n'
            f'        _o = 2 && NOT ISBLANK(_p), CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{_p}}, Territoires[id])),\n'
            f'        _o = 3 && NOT (_niv IN {{"France", "Région"}}), CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{"FR"}}, Territoires[id]))))')


def txt_nombre(x, fmt='#,0'):
    return f'FORMAT({x}, "{fmt}", "fr-FR")'


def txt_pct(x, dec=0):
    f = '0' if dec == 0 else '0.' + '0' * dec
    return f'FORMAT({x} * 100, "{f}", "fr-FR") & {NBSP} & "%"'


def besoin_periode(col):
    return (f'VAR _p = [Période choisie]\n'
            f'RETURN IF({UN}, CALCULATE(SUM(Besoins_periode[{col}]), KEEPFILTERS(Besoins_periode[periode] = _p){SCEN}))')


def serie(nom, arr=True):
    e = f'IF({UN}, CALCULATE(SUM(Series[valeur]), KEEPFILTERS(Series[serie] = "{nom}")))'
    return arrondi(e) if arr else e


MESURES = []


def m(dossier, nom, expr, fmt=None, desc=''):
    MESURES.append((dossier, nom, expr.strip(), fmt, desc))


# ----------------------------------------------------------------------------------------------------------- réglages
m(D_REG, 'Arrondi besoins', '-1', F_ENT,
  "Arrondi des volumes du besoin et de la construction : -1 = à la dizaine (choix par défaut), 0 = à l'unité. "
  "Les calculs (couverture, classe, contrôle) utilisent toujours les valeurs exactes.")
m(D_REG, 'Arrondi effectifs', '-1', F_ENT,
  "Arrondi des effectifs observés (population, ménages, logements, salariés, foyers) : -1 = à la dizaine (choix par défaut), "
  "0 = chiffres exacts.")
m(D_REG, 'Surface de référence', '70', F_ENT, "Surface de l'appartement de l'effort d'achat indicatif, en m².")
m(D_REG, 'Facteur besoin', 'SELECTEDVALUE(Type_besoin[Facteur], 1)', F_ENT,
  "1 pour un besoin par an, 10 pour un besoin cumulé sur la décennie (segment « Besoin »).")
m(D_REG, 'Période choisie', 'SELECTEDVALUE(Periode[Periode], "2020-2030")', None,
  "Décennie du besoin actuel : 2020-2030 (restitution v4) si aucun segment « Période » ne choisit autre chose.")
if SCENARIOS:
    m(D_REG, 'Scénario choisi', 'VAR _s = SELECTEDVALUE(\'Scénario\'[Cle])\nRETURN IF(ISBLANK(_s), "haut", _s)', None,
      "Scénario de population du SDES (segment « Scénario » du panneau) : haut si aucun ou plusieurs (celui de la CERC et des contrôles).")
m(D_REG, 'Niveau affiché', '[Niveau de la carte]', None,
  "Niveau de la carte et du classement de la page « Où » : celui de la carte en couches (voir « Niveau de la carte »).")

# ------------------------------------------------------------------------------------------------------ textes, titres
m(D_TXT, 'Territoire', f'IF({UN}, SELECTEDVALUE(Territoires[nom]))', None, "Nom du territoire choisi.")
m(D_TXT, 'Territoire parent', f'IF({UN}, SELECTEDVALUE(Territoires[nom_parent]))', None,
  "Territoire de comparaison : région pour un département ou une zone d'emploi, département pour un EPCI, France pour une région.")
m(D_TXT, 'Vous regardez', f'''
VAR _nom = SELECTEDVALUE(Territoires[nom])
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _reg = SELECTEDVALUE(Territoires[nom_region])
VAR _nivTexte = SWITCH(_niv, "Région", "région", "Département", "département", "Zone d'emploi", "zone d'emploi", "EPCI", "EPCI")
RETURN
    IF({UN},
        "Vous regardez : " & _nom
            & IF(_niv <> "France", " · " & _nivTexte)
            & IF(_niv IN {{"Département", "Zone d'emploi", "EPCI"}} && NOT ISBLANK(_reg), " · " & _reg),
        "Vous regardez : choisissez un territoire dans la liste")''', None,
  "Ligne « Vous regardez : territoire · niveau · région », calculée à partir de la sélection du panneau de gauche.")
m(D_TXT, 'Vous regardez (Où)', '''
VAR _niv = [Niveau affiché]
VAR _reg = IF(HASONEVALUE(Territoires[nom_region]) && ISFILTERED(Territoires[nom_region]), VALUES(Territoires[nom_region]))
VAR _par = SWITCH(_niv, "Région", "par région", "Département", "par département", "Zone d'emploi", "par zone d'emploi", "EPCI", "par EPCI")
RETURN "Vous regardez : " & IF(ISBLANK(_reg), "France", _reg) & ", " & _par''', None,
  "Ligne « Vous regardez » de la page « Où » : zone affichée (France ou la région filtrée) et niveau de la carte.")
m(D_TXT, 'Date de mise à jour', 'VAR _d = MAX(Meta[date])\nRETURN IF(NOT ISBLANK(_d), FORMAT(_d, "d mmmm yyyy", "fr-FR"))', None,
  "Date de la dernière mise à jour de la base (meta.json), par exemple « 4 novembre 2026 ».")
m(D_TXT, 'Données au', '"Données au " & [Date de mise à jour]', None, "Mention de l'en-tête : « Données au 4 novembre 2026 ».")
m(D_TXT, 'Libellé période', 'VAR _p = [Période choisie]\nRETURN "entre " & LEFT(_p, 4) & " et " & RIGHT(_p, 4)', None,
  "« entre 2030 et 2040 » pour la période choisie.")
m(D_TXT, 'Titre besoin par an', 'IF([Facteur besoin] = 10, "Besoin cumulé ", "Besoin par an ") & [Période choisie]', None,
  "Titre de la carte « Besoin par an 2030-2040 » (fiche territoire).")
m(D_TXT, 'Titre décomposition', '"D\'où vient le besoin ? " & IF([Facteur besoin] = 10, "Logements sur 10 ans, ", "Logements par an, ") & [Période choisie]',
  None, "Titre de l'équation des composantes du besoin.")
m(D_TXT, 'Titre construction', '"Logements autorisés et mis en chantier chaque année depuis " & CALCULATE(MIN(Series[annee]), REMOVEFILTERS(Territoires), REMOVEFILTERS(Series), Series[serie] = "commences")',
  None, "Titre du graphique de la construction (première année de la série).")
m(D_TXT, 'Note construction', f'''
VAR _c = [Construction actuelle par an]
RETURN IF(NOT ISBLANK(_c), "Pointillés : construction actuelle, " & {txt_nombre('_c')} & " logements par an (moyenne " & {mil('indicateurs', 'construction_actuelle')} & ").")''',
  None, "Note sous le graphique du besoin par décennie.")
m(D_TXT, 'Titre carte (Où)', '''
"Le besoin actuel est-il couvert ? " & [Découpage de la carte (texte)] & ", " & [Période choisie]
    & IF(SELECTEDVALUE(Territoires[niveau]) = "EPCI" && HASONEVALUE(Territoires[id]), " ; communes de " & SELECTEDVALUE(Territoires[nom]))''', None,
  "Titre de la carte de la page « Où » : lieu et découpage de la carte en couches.")
m(D_TXT, 'Titre décompte', '''
VAR _niv = [Niveau affiché]
VAR _fem = LOOKUPVALUE(Niveau[Feminin], Niveau[Niveau], _niv)
RETURN "Combien de " & LOOKUPVALUE(Niveau[Pluriel], Niveau[Niveau], _niv) & " sont " & IF(_fem = 1, "couvertes", "couverts") & " ?"''', None,
  "Titre de la barre du nombre de territoires par classe.")
m(D_TXT, 'Titre composition', '"Qui sont les ménages ? (" & ' + mil('repartitions', 'composition_menages') + ' & ")"', None,
  "Titre avec le millésime du recensement.")
m(D_TXT, 'Note âge', '"Part des ménages, " & ' + mil('repartitions', 'age_reference') + ' & "."', None, "Note sous le graphique de l'âge.")
m(D_TXT, 'Titre profils', '"Les profils de ménages, en nombre de ménages (" & ' + mil('repartitions', 'profils_menages') + ' & ")"', None,
  "Titre avec le millésime.")
m(D_TXT, 'Titre revenu fiscal', '"Revenu fiscal de référence des foyers (" & ' + mil('repartitions', 'revenu_fiscal') + ' & ")"', None,
  "Titre avec le millésime de l'IRCOM.")
m(D_TXT, 'Titre écarts de niveau de vie', '"Écarts de niveau de vie (" & ' + mil('indicateurs', 'niveau_vie_median') + ' & ")"', None,
  "Titre avec le millésime de Filosofi.")
m(D_TXT, 'Titre DPE', '"Étiquettes énergie des logements existants (DPE " & ' + mil('repartitions', 'dpe') + ' & ")"', None,
  "Titre avec la période des DPE.")
m(D_TXT, 'Titre sécheresse', '''
"Reconnaissances sécheresse " & ''' + mil('indicateurs', 'catnat_secheresse') + ''' & " : " & [Découpage de la carte (texte)]''',
  None, "Titre de la carte de la page « Climat, risques ».")
m(D_TXT, 'Titre emploi', '''
"Emploi salarié privé " & ''' + mil('indicateurs', 'salaries_prives_debut') + ''' & "-" & ''' + mil('indicateurs', 'salaries_prives') + ''' & " : " & [Découpage de la carte (texte)]''',
  None, "Titre de la carte de la page « Emploi ».")
m(D_TXT, 'Titre population', '"Population depuis " & CALCULATE(MIN(Series[annee]), REMOVEFILTERS(Territoires), REMOVEFILTERS(Series), Series[serie] = "population")',
  None, "Titre de la courbe de population (première année de la série).")
m(D_TXT, 'Libellé population', '"Population " & ' + mil('indicateurs', 'population'), None, "« Population 2023 ».")
m(D_TXT, 'Titre comparaison', '''
VAR _n = [Territoire]
VAR _p = [Territoire parent]
RETURN IF(NOT ISBLANK(_n), "Comparaison : " & _n & IF(LEN(_p) > 0, ", " & _p) & IF(NOT (SELECTEDVALUE(Territoires[niveau]) IN {"France", "Région"}), ", France"))''',
  None, "Titre du tableau comparé de la fiche territoire (le parent de la France est un texte vide : LEN, pas ISBLANK).")

# ------------------------------------------------------------------------------------------------- combien et quand
m(D_CQC, '_Besoin brut', besoin_periode('besoin_construction'), F_VOL,
  "Besoin en construction de la période choisie, par an, non arrondi (base des autres calculs).")
m(D_CQC, '_Avant vacants brut', besoin_periode('besoin_avant_vacants'), F_VOL,
  "Besoin avant la remise sur le marché de logements vacants, période choisie, par an, non arrondi.")
m(D_CQC, '_Construction brute', ind('construction_actuelle'), F_VOL,
  "Construction actuelle (mises en chantier par an, moyenne des trois dernières années), non arrondie.")
m(D_CQC, '_Manque brut', 'VAR _b = [_Besoin brut]\nVAR _c = [_Construction brute]\nRETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_c), _b - _c)',
  F_VOL, "Besoin en construction moins construction actuelle, par an, non arrondi (négatif : excédent).")
for nom, col, desc in [
        ('Besoin', 'besoin_construction', "Besoin en construction de la période choisie, par an ou cumulé sur 10 ans selon le segment « Besoin »."),
        ('Besoin avant vacants', 'besoin_avant_vacants', "Ménages + fluidité + résidences secondaires + renouvellement + mal-logement, avant la remise sur le marché de vacants."),
        ('Croissance des ménages', 'menages', "Composante du besoin : logements pour loger les ménages supplémentaires."),
        ('Fluidité du parc', 'fluidite', "Composante du besoin : logements libres nécessaires pour déménager."),
        ('Résidences secondaires (besoin)', 'residences_secondaires', "Composante du besoin : nouvelles résidences secondaires."),
        ('Renouvellement du parc', 'renouvellement', "Composante du besoin : logements démolis ou transformés à remplacer."),
        ('Résorption du mal-logement', 'mal_logement', "Composante du besoin : ménages sans logement autonome à loger, résorbés de 2027 à 2042."),
        ('Vacants remis sur le marché', 'vacants_mobilises', "Composante retirée du besoin : vacants remis sur le marché si la vacance revient à 5 % par zone d'emploi.")]:
    m(D_CQ, nom, f'''
VAR _p = [Période choisie]
VAR _v = IF({UN}, CALCULATE(SUM(Besoins_periode[{col}]), KEEPFILTERS(Besoins_periode[periode] = _p){SCEN}))
RETURN IF(NOT ISBLANK(_v), ROUND(_v * [Facteur besoin], [Arrondi besoins]))''', F_VOL, desc + " Arrondi selon « Arrondi besoins ».")

m(D_CQ, 'Besoin par décennie', f'''
VAR _v = IF({UN}, CALCULATE(SUM(Besoins_periode[besoin_construction]){SCEN}))
RETURN IF(NOT ISBLANK(_v), ROUND(_v * [Facteur besoin], [Arrondi besoins]))''', F_VOL,
  "Besoin en construction de chaque décennie (à mettre avec Besoins_periode[periode] en axe), par an ou cumulé.")
m(D_CQ, 'Logements commencés (série)', serie('commences'), F_VOL,
  "Logements mis en chantier chaque année (Sitadel) : Series[annee] en axe.")
m(D_CQ, 'Logements autorisés (série)', serie('autorises'), F_VOL,
  "Logements autorisés chaque année (Sitadel) : Series[annee] en axe, en pointillés.")
m(D_CQ, 'Besoin par an (ligne)', arrondi('[_Besoin brut]', '[Arrondi besoins]'), F_VOL,
  "Besoin en construction par an de la période choisie, pour la ligne en pointillés du graphique de la construction.")
m(D_CQ, 'Couleur barre période', '''
VAR _v = [Besoin par décennie]
VAR _max = MAXX(ALL(Besoins_periode[periode]), [Besoin par décennie])
RETURN IF(_v = _max, "#97C33D", "#C9CBCE")''', None,
  "Couleur des barres du besoin par décennie : la plus grande en vert, les autres en gris (v5 : le vert est réservé à « couvert » "
  "et à la plus grande valeur).")
m(D_CQ, 'Construction actuelle', arrondi('[_Construction brute] * [Facteur besoin]', '[Arrondi besoins]'), F_VOL,
  "Logements mis en chantier par an, moyenne des trois dernières années (Sitadel), multipliés par 10 en cumulé. France sans Mayotte.")
m(D_CQ, 'Construction actuelle par an', arrondi('[_Construction brute]', '[Arrondi besoins]'), F_VOL,
  "Construction actuelle par an, pour la ligne en pointillés des graphiques.")
m(D_CQ, 'Couverture', 'DIVIDE([_Construction brute], [_Besoin brut])', F_PCT,
  "Taux de couverture = construction actuelle / besoin en construction de la période choisie.")
m(D_CQ, 'Manque', arrondi('[_Manque brut] * [Facteur besoin]', '[Arrondi besoins]'), F_VOL,
  "Besoin en construction - construction actuelle, par an ou cumulé. Négatif : excédent (voir « Manque (texte) »).")
m(D_CQ, 'Manque (texte)', f'''
VAR _m = [Manque]
RETURN IF(NOT ISBLANK(_m), IF(_m < 0, "excédent de " & {txt_nombre('-_m')}, {txt_nombre('_m')}))''', None,
  "Manque affiché en texte : « 56 850 », ou « excédent de 1 230 » quand la construction dépasse le besoin.")
m(D_CQ, 'Besoin pour 1 000 ménages', f'''
VAR _men = {ind('menages')}
RETURN DIVIDE([_Besoin brut], _men) * 1000''', F_DEC1,
  "Besoin en construction par an de la période choisie pour 1 000 ménages actuels : compare des territoires de taille différente.")
m(D_CQ, 'Classe', '''
VAR _b = [_Besoin brut]
VAR _av = [_Avant vacants brut]
VAR _c = [_Construction brute]
RETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_c), IF(_c >= _av, 1, IF(_c >= _b, 2, 3)))''', F_ENT,
  "Classe de conclusion pour la période choisie : 1 si la construction actuelle atteint le besoin avant vacants, 2 si elle atteint "
  "le besoin en construction, sinon 3 ; vide hors champ (Mayotte). Même règle que la CERC.")
m(D_CQ, 'Conclusion', f'''
SWITCH([Classe],
    1, "Couvert si la construction se maintient",
    2, "Couvert avec la remise sur le marché des vacants",
    3, IF([Presque couvert] = 1, "Presque couvert (" & {txt_pct('[Couverture]')} & "), non couvert même avec les vacants",
          "Non couvert, même avec les vacants remis sur le marché"),
    IF({UN}, "Hors champ (Mayotte)"))''', None, "Libellé de la classe de conclusion (« presque couvert » à partir du seuil de Parametres).")
m(D_CQ, 'Presque couvert', '''
VAR _s = LOOKUPVALUE(Parametres[Valeur], Parametres[Cle], "seuil_presque_couvert")
RETURN IF([Classe] = 3 && [Couverture] >= _s, 1, 0)''', F_ENT,
  "1 si le territoire est non couvert mais que la couverture atteint le seuil de la table Parametres (90 %) : la conclusion "
  "dit « presque couvert » (les trois classes ne changent pas).")
m(D_CQ, 'Conclusion (titre)', f'''
VAR _n = [Territoire]
RETURN IF(NOT ISBLANK(_n), _n & " : " & IF([Presque couvert] = 1,
    "le besoin actuel est presque couvert (" & {txt_pct('[Couverture]')} & ")",
    SWITCH([Classe],
    1, "le besoin actuel est couvert si la construction se maintient",
    2, "le besoin actuel est couvert avec la remise sur le marché des logements vacants",
    3, "le besoin actuel n'est pas couvert, même avec les logements vacants remis sur le marché",
    "hors champ de l'étude du SDES")))''', None,
  "Phrase de conclusion en tête de la page Aujourd'hui ; « presque couvert » à partir du seuil de la table Parametres.")
m(D_CQ, 'Conclusion (phrase)', f'''
VAR _f = [Facteur besoin]
VAR _b = [Besoin]
VAR _c = [Construction actuelle]
VAR _m = [Manque]
VAR _cv = [Couverture]
RETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_c),
    IF([Presque couvert] = 1 && _f = 1, "Il manque " & {txt_nombre('_m')} & " logements par an, même avec les vacants remis sur le marché. ")
    & "Il faudrait construire " & {txt_nombre('_b')} & IF(_f = 10, " logements ", " logements par an ") & [Libellé période] & ". "
    & IF(_f = 10, "Au rythme actuel, " & {txt_nombre('_c')} & " mises en chantier en 10 ans en couvrent ",
                  "Le rythme actuel, " & {txt_nombre('_c')} & " mises en chantier par an, en couvre ")
    & {txt_pct('_cv')}
    & IF([Presque couvert] = 1 && _f = 1, ".",
        " : " & IF(_m >= 0, "il manque " & {txt_nombre('_m')}, "la construction dépasse le besoin de " & {txt_nombre('-_m')})
        & IF(_f = 10, " logements.", " logements par an.")))''', None,
  "Phrase sous la conclusion : besoin, rythme actuel, couverture et manque (ou excédent).")
m(D_CQ, 'Conclusion (phrase fiche)', f'''
VAR _f = [Facteur besoin]
VAR _b = [Besoin]
VAR _c = [Construction actuelle]
VAR _m = [Manque]
VAR _r = DIVIDE([Besoin pour 1 000 ménages], {france('[Besoin pour 1 000 ménages]')})
VAR _comp = SWITCH(TRUE(),
    _r < 0.5, "moins de la moitié de la moyenne française",
    _r < 0.8, "nettement inférieur à la moyenne française",
    _r < 0.95, "un peu inférieur à la moyenne française",
    _r <= 1.05, "proche de la moyenne française",
    _r < 1.3, "un peu supérieur à la moyenne française",
    _r < 1.7, "nettement supérieur à la moyenne française",
    _r < 2, "presque le double de la moyenne française",
    _r < 2.5, "environ le double de la moyenne française",
    "plus du double de la moyenne française")
RETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_c),
    "Besoin de " & {txt_nombre('_b')} & IF(_f = 10, " logements en ", " logements par an en ") & [Période choisie]
    & ", pour " & {txt_nombre('_c')} & " mises en chantier : "
    & IF(_m >= 0, "il manque " & {txt_nombre('_m')}, "excédent de " & {txt_nombre('-_m')}) & IF(_f = 10, ".", " par an.")
    & IF(SELECTEDVALUE(Territoires[niveau]) <> "France" && NOT ISBLANK(_r), " Pour 1 000 ménages, le besoin est " & _comp & "."))''', None,
  "Phrase de conclusion de la fiche territoire, avec la comparaison du besoin pour 1 000 ménages à la France.")
m(D_CQ, 'Couleur classe', 'SWITCH([Classe], 1, "#97C33D", 2, "#FFC400", 3, "#FF3E65", "#A9ABAF")', None,
  "Couleur de la classe pour la mise en forme conditionnelle : vert couvert, jaune couvert avec les vacants, rose non couvert, gris hors champ.")
m(D_CQ, 'Pictogramme classe', '''
VAR _k = [Classe]
VAR _coul = SWITCH(_k, 1, "%2397C33D", 2, "%23FFC400", 3, "%23FF3E65", "%23A9ABAF")
VAR _trait = SWITCH(_k,
    1, "<path d='M17 31 L26 40 L43 21' />",
    2, "<path d='M17 31 L26 40 L43 21' />",
    3, "<path d='M21 21 L39 39 M39 21 L21 39' />",
    "<path d='M19 30 L41 30' />")
RETURN IF(HASONEVALUE(Territoires[id]),
    "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 60'><circle cx='30' cy='30' r='30' fill='" & _coul
    & "'/><g fill='none' stroke='white' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'>" & _trait & "</g></svg>")''',
  None, "Pastille de la conclusion (image SVG) : à afficher dans une carte ou un tableau avec la catégorie « URL de l'image ».")
m(D_CQ, 'Stock de mal-logement', arrondi(ind('stock_mal_logement'), '[Arrondi besoins]'), F_VOL,
  "Stock de mal-logement de référence (2021), résorbé de 2027 à 2042 dans le calcul du besoin.")
m(D_CQ, 'Besoin autres périodes (texte)', f'''
VAR _p = [Période choisie]
VAR _f = [Facteur besoin]
RETURN IF({UN},
    CONCATENATEX(
        FILTER(ALL(Besoins_periode[periode]), Besoins_periode[periode] <> _p),
        Besoins_periode[periode] & " : " & {txt_nombre(f'ROUND(CALCULATE(SUM(Besoins_periode[besoin_construction]){SCEN}) * _f, [Arrondi besoins])')},
        " ; ", Besoins_periode[periode], ASC) & ".")''', None,
  "« 2020-2030 : 16 380 ; 2040-2050 : 10 740. » (les deux autres décennies), sous le besoin de la fiche territoire.")
m(D_CQ, 'Note mal-logement (texte)', f'''
VAR _s = [Stock de mal-logement]
RETURN IF(NOT ISBLANK(_s), "Stock de mal-logement " & {mil('indicateurs', 'stock_mal_logement')} & " : " & {txt_nombre('_s')} & " logements, résorbés de 2027 à 2042.")''',
  None, "Note sous le besoin par décennie de la fiche territoire.")

# ------------------------------------------------------------------------------------------------------------------ où
m(D_OU, 'Dans le niveau affiché', 'IF(SELECTEDVALUE(Territoires[niveau]) = [Niveau affiché], 1, 0)', F_ENT,
  "1 si le territoire de la ligne est au niveau affiché : filtre de visuel (« est 1 ») pour le classement et les cartes.")
for k, nom, desc in [(1, 'Territoires couverts', 'couverts si la construction se maintient'),
                     (2, 'Territoires couverts avec les vacants', 'couverts avec la remise sur le marché des vacants'),
                     (3, 'Territoires non couverts', 'non couverts, même avec les vacants')]:
    m(D_OU, nom, f'''
VAR _niv = [Niveau affiché]
RETURN COUNTROWS(FILTER(
    CALCULATETABLE(VALUES(Territoires[id]),
        REMOVEFILTERS(Territoires[id], Territoires[nom], Territoires[nom_affiche], Territoires[code], Territoires[niveau]),
        Territoires[niveau] = _niv),
    [Classe] = {k})) + 0''', F_ENT,
      f"Nombre de territoires du niveau affiché {desc}, pour la période choisie (respecte le filtre de région, pas le territoire choisi).")
m(D_OU, 'Territoires hors champ', '''
VAR _niv = [Niveau affiché]
RETURN COUNTROWS(FILTER(
    CALCULATETABLE(VALUES(Territoires[id]),
        REMOVEFILTERS(Territoires[id], Territoires[nom], Territoires[nom_affiche], Territoires[code], Territoires[niveau]),
        Territoires[niveau] = _niv),
    ISBLANK([Classe]))) + 0''', F_ENT, "Nombre de territoires du niveau affiché hors champ (Mayotte).")
m(D_OU, 'Décompte (texte)', '''
VAR _niv = [Niveau affiché]
VAR _fem = LOOKUPVALUE(Niveau[Feminin], Niveau[Niveau], _niv)
VAR _c1 = [Territoires couverts]
VAR _c2 = [Territoires couverts avec les vacants]
VAR _c3 = [Territoires non couverts]
VAR _c0 = [Territoires hors champ]
RETURN "Sur " & (_c1 + _c2 + _c3) & " " & LOOKUPVALUE(Niveau[Pluriel], Niveau[Niveau], _niv) & " : "
    & _c1 & IF(_fem = 1, " couvertes, ", " couverts, ") & _c2 & " avec les vacants, "
    & _c3 & IF(_fem = 1, " non couvertes", " non couverts")
    & IF(_c0 > 0, " ; Mayotte hors champ") & "."''', None, "Phrase sous la barre du nombre de territoires par classe.")
m(D_OU, 'Valeur de tri', '''
SWITCH(SELECTEDVALUE('Tri classement'[Tri classement Ordre], 0),
    0, [_Manque brut],
    1, [Besoin pour 1 000 ménages],
    2, -[Couverture],
    3, [_Besoin brut])''', F_DEC1,
  "Valeur qui ordonne le classement selon le choix « Trier par » (manque par an par défaut ; couverture : la plus faible d'abord).")
m(D_OU, 'Rang', f'''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _v = [Valeur de tri]
RETURN IF({UN} && NOT ISBLANK(_v),
    RANKX(FILTER(ALLSELECTED(Territoires), Territoires[niveau] = _niv && NOT ISBLANK([Valeur de tri])), [Valeur de tri], _v, DESC, DENSE))''',
  F_ENT, "Rang du territoire dans le classement de son niveau (1 = le plus de besoin non couvert selon le tri choisi).")
m(D_OU, 'Couleur carte', '''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _o = SELECTEDVALUE('Indicateur carte'[Indicateur carte Ordre], 0)
VAR _cv = [Couverture]
VAR _b = [Besoin pour 1 000 ménages]
VAR _m = [_Manque brut]
VAR _s = SWITCH(_niv, "Région", 2000, "Département", 500, "Zone d'emploi", 200, 50)
RETURN SWITCH(_o,
    0, [Couleur classe],
    1, SWITCH(TRUE(), ISBLANK(_cv), "#D9DADB", _cv < 0.5, "#FF3E65", _cv < 0.75, "#FF8BA3", _cv < 1, "#FFC400", _cv < 1.25, "#C5E08F", "#97C33D"),
    2, SWITCH(TRUE(), ISBLANK(_b), "#D9DADB", _b < 5, "#E8F3D3", _b < 10, "#C5E08F", _b < 15, "#97C33D", _b < 20, "#6E9A26", "#46661A"),
    3, SWITCH(TRUE(), ISBLANK(_m), "#D9DADB", _m <= 0, "#97C33D", _m < _s, "#FFE08A", _m < 3 * _s, "#FFC400", _m < 6 * _s, "#FF8BA3", "#FF3E65"))''',
  None, "Couleur de remplissage des cartes selon l'indicateur choisi (« Colorer selon ») : classes fixées par la mesure, pas par la palette.")
m(D_OU, 'Légende carte (texte)', '''
VAR _niv = [Niveau affiché]
VAR _s = SWITCH(_niv, "Région", 2000, "Département", 500, "Zone d'emploi", 200, 50)
RETURN SWITCH(SELECTEDVALUE('Indicateur carte'[Indicateur carte Ordre], 0),
    0, "Vert : couvert si la construction se maintient. Jaune : couvert avec la remise sur le marché des vacants. Rose : non couvert. Gris : hors champ.",
    1, "Couverture : moins de 50 %, 50 à 75 %, 75 à 100 %, 100 à 125 %, 125 % et plus (du rose au vert).",
    2, "Besoin par an pour 1 000 ménages : moins de 5, 5 à 10, 10 à 15, 15 à 20, 20 et plus (du clair au foncé).",
    3, "Manque par an : excédent (vert), moins de " & FORMAT(_s, "#,0", "fr-FR") & ", moins de " & FORMAT(3 * _s, "#,0", "fr-FR") & ", moins de " & FORMAT(6 * _s, "#,0", "fr-FR") & ", au-delà (rose).")''',
  None, "Légende de la carte selon l'indicateur choisi.")

# ---------------------------------------------------------------------------------------------------- fiche territoire
m(D_FT, 'Population', arrondi(ind('population')), F_VOL, "Population municipale.")
m(D_FT, 'Ménages', arrondi(ind('menages')), F_VOL, "Nombre de ménages (résidences principales occupées).")
m(D_FT, 'Évolution annuelle de la population', f'''
VAR _a = {ind('population')}
VAR _d = {ind('population_debut')}
VAR _n = VALUE({mil('indicateurs', 'population')}) - VALUE({mil('indicateurs', 'population_debut')})
RETURN IF(_a > 0 && _d > 0 && _n > 0, (_a / _d) ^ (1 / _n) - 1)''', F_PCT2,
  "Évolution annuelle moyenne de la population entre les deux recensements de la table de correspondance (2017-2023).")
m(D_FT, 'Évolution annuelle des ménages', f'''
VAR _a = {ind('menages')}
VAR _d = {ind('menages_debut')}
VAR _n = VALUE({mil('indicateurs', 'menages')}) - VALUE({mil('indicateurs', 'menages_debut')})
RETURN IF(_a > 0 && _d > 0 && _n > 0, (_a / _d) ^ (1 / _n) - 1)''', F_PCT2,
  "Évolution annuelle moyenne du nombre de ménages (2012-2023).")
m(D_FT, 'Personnes par ménage', f"DIVIDE({ind('population_menages')}, {ind('menages')})", F_DEC2,
  "Population des ménages / nombre de ménages.")
m(D_FT, 'Part des maisons', f"DIVIDE({ind('logements_maisons')}, {ind('logements')})", F_PCT, "Maisons / ensemble des logements.")
m(D_FT, 'Part des logements vacants', f"DIVIDE({ind('logements_vacants')}, {ind('logements')})", F_PCT1, "Logements vacants / ensemble des logements.")
m(D_FT, 'Part des résidences secondaires', f"DIVIDE({ind('logements_secondaires')}, {ind('logements')})", F_PCT1,
  "Résidences secondaires et logements occasionnels / ensemble des logements.")
m(D_FT, 'Prix médian m2 maison', ind('prix_m2_maison'), F_EUR,
  "Prix médian au m² des maisons (DVF), tel que publié à chaque niveau ; vide en Alsace-Moselle et à Mayotte.")
m(D_FT, 'Prix médian m2 appartement', ind('prix_m2_appartement'), F_EUR, "Prix médian au m² des appartements (DVF).")
m(D_FT, 'Loyer m2 appartement', ind('loyer_m2_appartement'), F_EUR2, "Loyer d'annonce au m² d'un appartement, charges comprises (carte des loyers).")
m(D_FT, 'Loyer m2 maison', ind('loyer_m2_maison'), F_EUR2, "Loyer d'annonce au m² d'une maison, charges comprises (carte des loyers).")
m(D_FT, 'Niveau de vie médian', ind('niveau_vie_median'), F_EUR,
  "Niveau de vie médian par unité de consommation (Filosofi) ; France = France métropolitaine ; vide si secret statistique.")
m(D_FT, 'Taux de pauvreté', f"DIVIDE({ind('taux_pauvrete')}, 100)", F_PCT1, "Taux de pauvreté à 60 % du niveau de vie médian (Filosofi).")
m(D_FT, '_Fiche texte', f'''
VAR _k = SELECTEDVALUE(Fiche_indicateurs[Cle])
VAR _v = SWITCH(_k,
    "population", [Population],
    "evo_population", [Évolution annuelle de la population] * 100,
    "evo_menages", [Évolution annuelle des ménages] * 100,
    "taille_menages", [Personnes par ménage],
    "part_maisons", [Part des maisons] * 100,
    "part_vacants", [Part des logements vacants] * 100,
    "part_rs", [Part des résidences secondaires] * 100,
    "prix_maison", [Prix médian m2 maison],
    "prix_appartement", [Prix médian m2 appartement],
    "loyer_appartement", [Loyer m2 appartement],
    "niveau_vie", [Niveau de vie médian],
    "pauvrete", [Taux de pauvreté] * 100)
VAR _f = SWITCH(_k, "evo_population", "0.00", "evo_menages", "0.00", "taille_menages", "0.00", "part_maisons", "0",
    "part_vacants", "0.0", "part_rs", "0.0", "loyer_appartement", "0.00", "pauvrete", "0.0", "#,0")
VAR _s = SWITCH(_k, "evo_population", " %", "evo_menages", " %", "part_maisons", " %", "part_vacants", " %", "part_rs", " %",
    "pauvrete", " %", "prix_maison", " €", "prix_appartement", " €", "loyer_appartement", " €", "niveau_vie", " €", "")
RETURN IF(NOT ISBLANK(_v), FORMAT(_v, _f, "fr-FR") & SUBSTITUTE(_s, " ", {NBSP}))''', None,
  "Valeur mise en forme de l'indicateur de la ligne (table Fiche_indicateurs), pour le territoire du contexte.")
m(D_FT, 'Fiche valeur (territoire)', '[_Fiche texte]', None, "Colonne « territoire » du tableau comparé de la fiche.")
m(D_FT, 'Fiche valeur (parent)', parent('[_Fiche texte]'), None, "Colonne « territoire parent » du tableau comparé (TREATAS sur id_parent).")
m(D_FT, 'Fiche valeur (France)', f"IF({UN} && SELECTEDVALUE(Territoires[niveau]) <> \"France\", {france('[_Fiche texte]')})", None,
  "Colonne « France » du tableau comparé.")
m(D_FT, 'Nom comparé', compare('SELECTEDVALUE(Territoires[nom])'), None,
  "Nom de la ligne de comparaison (table Comparaison) : territoire, parent, France.")
m(D_FT, 'Couverture comparée', compare('[Couverture]'), F_PCT, "Couverture du territoire, de son parent et de la France (table Comparaison).")
m(D_FT, 'Besoin pour 1 000 ménages comparé', compare('[Besoin pour 1 000 ménages]'), F_DEC1,
  "Besoin pour 1 000 ménages du territoire, de son parent et de la France (table Comparaison).")
m(D_FT, 'Couverture (parent)', parent('[Couverture]'), F_PCT, "Couverture du territoire parent.")
m(D_FT, 'Couverture (France)', france('[Couverture]'), F_PCT, "Couverture de la France.")
m(D_FT, 'Besoin pour 1 000 ménages (parent)', parent('[Besoin pour 1 000 ménages]'), F_DEC1, "Besoin pour 1 000 ménages du territoire parent.")
m(D_FT, 'Besoin pour 1 000 ménages (France)', france('[Besoin pour 1 000 ménages]'), F_DEC1, "Besoin pour 1 000 ménages de la France.")

# --------------------------------------------------------------------------------------------------------- pour qui
m(D_PQ, 'Ménages (série)', serie('menages'), F_VOL, "Nombre de ménages aux recensements de la série (2012, 2017, 2023) : Series[annee] en axe.")
m(D_PQ, 'Évolution des ménages', f"VAR _a = {ind('menages')}\nVAR _d = {ind('menages_debut')}\nRETURN IF(_a > 0 && _d > 0, _a / _d - 1)", F_PCT,
  "Évolution du nombre de ménages entre les deux recensements (2012-2023).")
m(D_PQ, 'Évolution des ménages (France)', france('[Évolution des ménages]'), F_PCT, "Même évolution pour la France.")
m(D_PQ, 'Années évolution ménages', f"VALUE({mil('indicateurs', 'menages')}) - VALUE({mil('indicateurs', 'menages_debut')})", F_ENT,
  "Nombre d'années entre les deux recensements comparés.")
m(D_PQ, 'Personnes par ménage (début)', f"DIVIDE({ind('population_menages_debut')}, {ind('menages_debut')})", F_DEC2,
  "Taille moyenne des ménages au premier recensement (2012).")
m(D_PQ, 'Part des personnes seules', f"DIVIDE({ind('menages_1_personne')}, {ind('menages')})", F_PCT, "Ménages d'une personne / ménages.")
m(D_PQ, 'Texte ménages', f'''
VAR _e = [Évolution des ménages]
VAR _ef = [Évolution des ménages (France)]
VAR _t = [Personnes par ménage]
VAR _t0 = [Personnes par ménage (début)]
VAR _b = [Croissance des ménages]
RETURN IF(NOT ISBLANK(_e),
    IF(_e >= 0, "+", "") & {txt_pct('_e')} & " en " & [Années évolution ménages] & " ans"
    & IF(SELECTEDVALUE(Territoires[niveau]) <> "France", " (France " & IF(_ef >= 0, "+", "") & {txt_pct('_ef')} & ")")
    & " ; " & {txt_nombre('_t', '0.00')} & " personnes par ménage (" & {txt_nombre('_t0', '0.00')} & " en " & {mil('indicateurs', 'menages_debut')} & ")."
    & IF(NOT ISBLANK(_b), " Besoin lié à cette croissance : " & {txt_nombre('_b')} & IF([Facteur besoin] = 10, " logements en ", " logements par an en ") & [Période choisie] & "."))''',
  None, "Texte sous le graphique « Combien de ménages ? ».")
m(D_PQ, 'Valeur répartition', arrondi(f'IF({UN}, SUM(Repartitions[valeur]))'), F_VOL,
  "Effectif de la modalité (Repartitions) : à utiliser avec Repartitions[modalite] en axe et un filtre sur Repartitions[repartition].")
m(D_PQ, 'Part répartition', f'''
IF({UN}, DIVIDE(SUM(Repartitions[valeur]),
    CALCULATE(SUM(Repartitions[valeur]), REMOVEFILTERS(Repartitions[modalite], Repartitions[ordre], Repartitions[affiche]))))''', F_PCT,
  "Part de la modalité dans le total de la répartition, recalculée à partir des effectifs.")
m(D_PQ, 'Part répartition (France)', france('[Part répartition]'), F_PCT, "Même part pour la France.")
m(D_PQ, 'Part répartition comparée', compare('[Part répartition]'), F_PCT,
  "Part de la modalité pour le territoire, son parent et la France (table Comparaison en axe, modalité en légende).")
m(D_PQ, 'À retenir (Pour qui)', f'''
VAR _e = [Évolution des ménages]
VAR _s = [Part des personnes seules]
VAR _n = ROUND(_s * 10, 0)
RETURN IF(NOT ISBLANK(_e),
    IF(ABS(_e) < 0.005, "Le nombre de ménages est stable en " & [Années évolution ménages] & " ans",
       "Les ménages ont " & IF(_e > 0, "augmenté", "diminué") & " de " & {txt_pct('ABS(_e)')} & " en " & [Années évolution ménages] & " ans")
    & IF(NOT ISBLANK(_s), " ; " & _n & " sur 10 " & IF(_n <= 1, "est une personne seule", "sont une personne seule")) & ".")''',
  None, "Phrase « À retenir » de la page « Pour qui ».")

# ------------------------------------------------------------------------------------------------- quels logements
m(D_QL, 'Part des maisons (résidences principales)', f"DIVIDE({ind('rp_maisons')}, {ind('residences_principales')})", F_PCT,
  "Maisons parmi les résidences principales.")
m(D_QL, 'Part des maisons autorisées', f"DIVIDE({ind('autorises_maisons_3ans')}, {ind('autorises_3ans')})", F_PCT,
  "Maisons parmi les logements autorisés des trois dernières années (Sitadel).")
m(D_QL, 'Maisons France (texte)', f'''
VAR _a = {france('[Part des maisons (résidences principales)]')}
VAR _b = {france('[Part des maisons autorisées]')}
RETURN "France : " & {txt_pct('_a')} & " et " & {txt_pct('_b')} & "."''', None, "Rappel France sous les deux chiffres des maisons.")
m(D_QL, 'Libellé autorisations', '"des logements autorisés en " & ' + mil('indicateurs', 'autorises_3ans') + ' & " sont des maisons"', None,
  "Libellé sous la part des maisons autorisées, avec les années.")
for nom, s, desc in [('Prix maisons (série)', 'prix_m2_maisons', 'maisons'), ('Prix appartements (série)', 'prix_m2_appartements', 'appartements')]:
    m(D_QL, nom, serie(s, arr=False), F_EUR, f"Prix médian au m² des {desc} par année (Series[annee] en axe).")
    m(D_QL, nom.replace('(série)', 'France (série)'), france(f'CALCULATE(SUM(Series[valeur]), KEEPFILTERS(Series[serie] = "{s}"))'), F_EUR,
      f"Prix médian au m² des {desc} en France, pour la courbe en pointillés.")
m(D_QL, 'Nombre de communes', f'IF({UN}, SELECTEDVALUE(Territoires[nb_communes]))', F_VOL, "Nombre de communes du territoire (COG 2026).")
m(D_QL, 'Communes en zone tendue', ind('communes_zone_tendue'), F_VOL, "Communes en zone tendue (encadrement des loyers et taxe sur les logements vacants).")
m(D_QL, 'Logements vacants depuis plus de 2 ans', arrondi(ind('vacants_longue_duree')), F_VOL,
  "Logements du parc privé vacants depuis plus de deux ans (LOVAC) ; minimum quand des petites communes sont masquées.")
m(D_QL, 'Logements sociaux', arrondi(ind('logements_sociaux')), F_VOL, "Logements du parc social (RPLS).")
m(D_QL, 'Zonage ABC (texte)', f'''
VAR _t = {{("Abis", {ind('communes_abis')}, 1), ("A", {ind('communes_a')}, 2), ("B1", {ind('communes_b1')}, 3), ("B2", {ind('communes_b2')}, 4), ("C", {ind('communes_c')}, 5)}}
VAR _l = FILTER(_t, [Value2] > 0)
VAR _premier = MINX(_l, [Value3])
RETURN IF({UN} && COUNTROWS(_l) > 0, "Zonage ABC : " & CONCATENATEX(_l,
    FORMAT([Value2], "#,0", "fr-FR") & IF([Value3] = _premier, " commune" & IF([Value2] > 1, "s")) & " en " & [Value1], ", ", [Value3], ASC))''',
  None, "« Zonage ABC : 15 communes en A, 75 en B1, 16 en B2, 428 en C ».")
m(D_QL, 'Loyers et tension (texte)', f'''
VAR _l = [Loyer m2 appartement]
VAR _lf = {france('[Loyer m2 appartement]')}
VAR _zt = [Communes en zone tendue]
VAR _nc = [Nombre de communes]
VAR _v = [Logements vacants depuis plus de 2 ans]
RETURN IF({UN},
    IF(NOT ISBLANK(_l), "Loyer d'annonce d'un appartement : " & {txt_nombre('_l', '0.00')} & {NBSP} & "€/m² (France " & {txt_nombre('_lf', '0.00')} & {NBSP} & "€). ")
    & "Communes en zone tendue : " & FORMAT(_zt + 0, "#,0", "fr-FR") & " sur " & {txt_nombre('_nc')} & ". "
    & [Zonage ABC (texte)] & ". "
    & IF(NOT ISBLANK(_v), "Logements vacants depuis plus de 2 ans (parc privé) : " & {txt_nombre('_v')} & "."))''',
  None, "Texte du cartouche « Loyers et tension du marché ».")
m(D_QL, 'Note taille (texte)', f'''
VAR _m = CALCULATE([Part répartition], KEEPFILTERS(Repartitions[repartition] = "menages_taille"), KEEPFILTERS(Repartitions[modalite] = "1"))
VAR _r = CALCULATE([Part répartition], KEEPFILTERS(Repartitions[repartition] = "rp_pieces"), KEEPFILTERS(Repartitions[modalite] = "1"))
RETURN IF(NOT ISBLANK(_m), {txt_pct('_m')} & " des ménages sont seuls, " & {txt_pct('_r')} & " des logements ont une pièce.")''',
  None, "Note sous le graphique du parc face aux ménages.")
m(D_QL, 'À retenir (Quels logements)', f'''
VAR _a = ROUND([Part des maisons (résidences principales)] * 10, 0)
VAR _b = ROUND([Part des personnes seules] * 10, 0)
RETURN IF(NOT ISBLANK([Part des maisons (résidences principales)]),
    _a & IF(_a <= 1, " résidence principale sur 10 est une maison", " résidences principales sur 10 sont des maisons")
    & ", alors que " & _b & IF(_b <= 1, " ménage sur 10 vit seul.", " ménages sur 10 vivent seuls."))''',
  None, "Phrase « À retenir » de la page « Quels logements ».")

# ------------------------------------------------------------------------------------------------------------ revenus
m(D_RV, 'Niveau de vie des locataires', ind('niveau_vie_locataires'), F_EUR, "Niveau de vie médian des ménages locataires (Filosofi).")
m(D_RV, 'Niveau de vie des propriétaires', ind('niveau_vie_proprietaires'), F_EUR, "Niveau de vie médian des ménages propriétaires (Filosofi).")
m(D_RV, 'Niveau de vie D1', ind('niveau_vie_d1'), F_EUR, "1er décile du niveau de vie : 10 % des habitants ont moins (Filosofi).")
m(D_RV, 'Niveau de vie D9', ind('niveau_vie_d9'), F_EUR, "9e décile du niveau de vie : 10 % des habitants ont plus (Filosofi).")
for nom, base in [('Niveau de vie D1 comparé', '[Niveau de vie D1]'), ('Niveau de vie médian comparé', '[Niveau de vie médian]'),
                  ('Niveau de vie D9 comparé', '[Niveau de vie D9]')]:
    m(D_RV, nom, compare(base), F_EUR, "Valeur du territoire, de son parent et de la France (table Comparaison) pour le graphique des écarts.")
m(D_RV, 'Niveau de vie médian (France)', france('[Niveau de vie médian]'), F_EUR, "Niveau de vie médian de la France métropolitaine.")
m(D_RV, 'Taux de pauvreté (France)', france('[Taux de pauvreté]'), F_PCT1, "Taux de pauvreté de la France métropolitaine.")
m(D_RV, 'Foyers aidés au logement', arrondi(ind('foyers_aide_logement')), F_VOL, "Foyers percevant une aide personnelle au logement (APL, ALF, ALS), CAF.")
m(D_RV, 'Part des allocataires aidés au logement', f"DIVIDE({ind('foyers_aide_logement')}, {ind('foyers_allocataires')})", F_PCT,
  "Foyers aidés au logement / foyers allocataires de la CAF.")
m(D_RV, 'Effort pour acheter (indicatif)', 'DIVIDE([Prix médian m2 appartement] * [Surface de référence], [Niveau de vie médian])', F_DEC1,
  "Indicatif : prix médian au m² d'un appartement x 70 / niveau de vie médian, en années. Ordre de grandeur, hors crédit et apport ; "
  "le niveau de vie est par unité de consommation, pas par ménage.")
m(D_RV, 'Effort pour acheter (France)', france('[Effort pour acheter (indicatif)]'), F_DEC1, "Même calcul pour la France.")
m(D_RV, 'Effort pour acheter (texte)', f'''
VAR _e = [Effort pour acheter (indicatif)]
RETURN IF(NOT ISBLANK(_e), {txt_nombre('_e', '0.0')} & " années")''', None, "« 9,5 années ».")
m(D_RV, 'Effort pour acheter (explication)', f'''
VAR _f = [Effort pour acheter (France)]
RETURN "de niveau de vie médian pour acheter un appartement de " & [Surface de référence] & {NBSP} & "m² au prix médian"
    & IF(SELECTEDVALUE(Territoires[niveau]) <> "France" && NOT ISBLANK(_f), " (France " & {txt_nombre('_f', '0.0')} & ")") & ". Indicatif."''',
  None, "Texte sous l'effort d'achat, avec la mention « indicatif ».")
m(D_RV, 'Niveau de vie (texte)', f'''
VAR _f = [Niveau de vie médian (France)]
RETURN "par an et par unité de consommation" & IF(SELECTEDVALUE(Territoires[niveau]) <> "France", " (France " & {txt_nombre('_f')} & {NBSP} & "€)")''',
  None, "Texte sous le niveau de vie médian.")
m(D_RV, 'Aides au logement (texte)', f'''
VAR _p = [Part des allocataires aidés au logement]
RETURN IF(NOT ISBLANK(_p), "foyers aidés, soit " & {txt_pct('_p')} & " des allocataires CAF")''', None, "Texte sous les aides au logement.")
m(D_RV, 'À retenir (Revenus)', f'''
VAR _r = DIVIDE([Niveau de vie médian], [Niveau de vie médian (France)])
VAR _e = [Effort pour acheter (indicatif)]
VAR _ef = [Effort pour acheter (France)]
VAR _pos = SWITCH(TRUE(), _r > 1.02, "au-dessus de", _r < 0.98, "en dessous de", "proche de celui de")
VAR _mais = IF((_r > 1 && _e > _ef) || (_r < 1 && _e < _ef), ", mais ", ", et ")
RETURN SWITCH(TRUE(),
    NOT {UN}, BLANK(),
    ISBLANK([Niveau de vie médian]), "Niveau de vie non diffusé pour ce territoire (secret statistique).",
    SELECTEDVALUE(Territoires[niveau]) = "France",
        "Un appartement de " & [Surface de référence] & {NBSP} & "m² vaut " & {txt_nombre('_e', '0.0')} & " années de niveau de vie médian.",
    "Un niveau de vie médian " & _pos & " la France" & _mais & "un appartement de " & [Surface de référence] & {NBSP} & "m² vaut "
        & {txt_nombre('_e', '0.0')} & " années de ce niveau de vie.")''', None, "Phrase « À retenir » de la page « Revenus ».")

# ------------------------------------------------------------------------------------------------------------- emploi
m(D_EM, 'Salariés du privé', arrondi(ind('salaries_prives')), F_VOL, "Salariés du secteur privé au 31 décembre (Urssaf).")
m(D_EM, 'Évolution des salariés du privé', f"VAR _a = {ind('salaries_prives')}\nVAR _d = {ind('salaries_prives_debut')}\nRETURN IF(_a > 0 && _d > 0, _a / _d - 1)",
  F_PCT, "Évolution de l'emploi salarié privé sur la période de la table de correspondance (2015-2025).")
m(D_EM, 'Évolution des salariés du privé (France)', france('[Évolution des salariés du privé]'), F_PCT, "Même évolution pour la France.")
m(D_EM, 'Années évolution emploi', f"VALUE({mil('indicateurs', 'salaries_prives')}) - VALUE({mil('indicateurs', 'salaries_prives_debut')})", F_ENT,
  "Nombre d'années de l'évolution de l'emploi.")
m(D_EM, 'Salariés industrie', arrondi(ind('salaries_industrie')), F_VOL, "Salariés de l'industrie au 31 décembre (Urssaf).")
m(D_EM, 'Évolution des salariés industrie', f"VAR _a = {ind('salaries_industrie')}\nVAR _d = {ind('salaries_industrie_debut')}\nRETURN IF(_a > 0 && _d > 0, _a / _d - 1)",
  F_PCT, "Évolution de l'emploi salarié de l'industrie.")
m(D_EM, 'Part industrie', f"DIVIDE({ind('salaries_industrie')}, {ind('salaries_prives')})", F_PCT1, "Salariés de l'industrie / salariés du privé.")
m(D_EM, 'Part industrie (France)', france('[Part industrie]'), F_PCT1, "Même part pour la France.")
m(D_EM, 'Part des nouveaux arrivants', f"DIVIDE({ind('arrivants')}, {ind('population_1an_plus')})", F_PCT1,
  "Habitants d'un an ou plus qui vivaient dans une autre commune un an avant / population d'un an ou plus.")
m(D_EM, 'Part des nouveaux arrivants (France)', france('[Part des nouveaux arrivants]'), F_PCT1, "Même part pour la France.")
m(D_EM, 'Communes Territoires industrie', ind('communes_territoires_industrie'), F_VOL, "Communes du programme Territoires d'industrie (ANCT).")
m(D_EM, 'Population (série)', serie('population'), F_VOL,
  "Population de 1968 à 2023 (sans doubles comptes jusqu'en 1999, municipale ensuite) : Series[annee] en axe.")
m(D_EM, 'Couleur évolution emploi', '''
VAR _e = [Évolution des salariés du privé]
RETURN SWITCH(TRUE(), ISBLANK(_e), "#D9DADB", _e <= 0.02, "#E8F3D3", _e < 0.12, "#C5E08F", _e < 0.25, "#97C33D", "#46661A")''', None,
  "Couleur de la carte de l'évolution de l'emploi : stable ou en baisse, jusqu'à +12 %, jusqu'à +25 %, au-delà.")
m(D_EM, 'Salariés (texte)', f'''
VAR _e = [Évolution des salariés du privé]
VAR _ef = [Évolution des salariés du privé (France)]
RETURN IF(NOT ISBLANK(_e), "fin " & {mil('indicateurs', 'salaries_prives')} & ", " & IF(_e >= 0, "+", "") & {txt_pct('_e')} & " en " & [Années évolution emploi] & " ans"
    & IF(SELECTEDVALUE(Territoires[niveau]) <> "France", " (France " & IF(_ef >= 0, "+", "") & {txt_pct('_ef')} & ")"))''', None,
  "Texte sous les salariés du privé.")
m(D_EM, 'Industrie (texte)', f'''
VAR _e = [Évolution des salariés industrie]
VAR _p = [Part industrie]
VAR _pf = [Part industrie (France)]
RETURN IF(NOT ISBLANK(_e), IF(_e >= 0, "+", "") & {txt_pct('_e')} & " en " & [Années évolution emploi] & " ans ; " & {txt_pct('_p', 1)} & " de l'emploi privé"
    & IF(SELECTEDVALUE(Territoires[niveau]) <> "France", " (France " & {txt_pct('_pf', 1)} & ")"))''', None, "Texte sous les salariés de l'industrie.")
m(D_EM, 'Arrivants (texte)', f'''
VAR _pf = [Part des nouveaux arrivants (France)]
RETURN "des habitants vivaient dans une autre commune un an avant" & IF(SELECTEDVALUE(Territoires[niveau]) <> "France", " (France " & {txt_pct('_pf', 1)} & ")")''',
  None, "Texte sous les nouveaux arrivants.")
m(D_EM, 'Territoires industrie (texte)', f'''
VAR _n = [Nombre de communes]
RETURN IF(NOT ISBLANK(_n), "communes sur " & {txt_nombre('_n')} & " dans le programme Territoires d'industrie")''', None,
  "Texte sous les communes en Territoires d'industrie.")
m(D_EM, 'À retenir (Emploi)', f'''
VAR _e = [Évolution des salariés du privé]
VAR _ef = [Évolution des salariés du privé (France)]
VAR _r = DIVIDE(_e, _ef)
VAR _n = [Années évolution emploi]
RETURN SWITCH(TRUE(),
    ISBLANK(_e), BLANK(),
    SELECTEDVALUE(Territoires[niveau]) = "France", "L'emploi privé a " & IF(_e >= 0, "progressé", "reculé") & " de " & {txt_pct('ABS(_e)')} & " en " & _n & " ans.",
    _e <= 0, "L'emploi privé a reculé de " & {txt_pct('ABS(_e)')} & " en " & _n & " ans, quand il progressait de " & {txt_pct('_ef')} & " en France.",
    "L'emploi privé a progressé de " & {txt_pct('_e')} & " en " & _n & " ans, "
        & SWITCH(TRUE(), _r >= 2.5, "plus de deux fois plus vite qu'en France", _r >= 1.7, "presque deux fois plus vite qu'en France",
                 _r >= 1.2, "plus vite qu'en France", _r >= 0.8, "au même rythme qu'en France", "moins vite qu'en France") & ".")''',
  None, "Phrase « À retenir » de la page « Emploi ».")

# --------------------------------------------------------------------------------------------------- climat, risques
m(D_CL, 'Part des DPE F ou G', f"DIVIDE({ind('dpe_fg')}, {ind('dpe_total')})", F_PCT1,
  "DPE d'étiquette F ou G / ensemble des DPE de logements existants réalisés (pas un décompte du parc).")
m(D_CL, 'Part des DPE F ou G (France)', france('[Part des DPE F ou G]'), F_PCT1, "Même part pour la France.")
m(D_CL, 'Reconnaissances catastrophes naturelles', ind('catnat_total'), F_VOL, "Arrêtés de catastrophe naturelle sur dix ans (GASPAR).")
m(D_CL, 'Reconnaissances sécheresse', ind('catnat_secheresse'), F_VOL, "Reconnaissances pour sécheresse (retrait-gonflement des argiles) sur dix ans.")
m(D_CL, 'Reconnaissances inondation', ind('catnat_inondation'), F_VOL, "Reconnaissances pour inondation sur dix ans.")
m(D_CL, 'Communes trait de côte', ind('communes_trait_de_cote'), F_VOL, "Communes inscrites sur la liste nationale du recul du trait de côte.")
m(D_CL, 'Reconnaissances sécheresse par commune', 'DIVIDE([Reconnaissances sécheresse], [Nombre de communes])', F_DEC2,
  "Reconnaissances sécheresse / nombre de communes du territoire (pour comparer des territoires de taille différente).")
m(D_CL, 'Couleur sécheresse', '''
VAR _x = [Reconnaissances sécheresse par commune]
RETURN SWITCH(TRUE(), ISBLANK(_x), "#D9DADB", _x = 0, "#FFF4CC", _x < 0.75, "#FFE08A", _x < 1.5, "#FFC400", "#FF3E65")''', None,
  "Couleur de la carte des reconnaissances sécheresse : aucune, moins de 0,75 par commune, moins de 1,5, au-delà.")
m(D_CL, 'Zone climatique principale', f'''
VAR _t = CALCULATETABLE(
    ADDCOLUMNS(VALUES(Repartitions[modalite]), "@n", CALCULATE(SUM(Repartitions[valeur]))),
    Repartitions[repartition] = "zones_climatiques")
VAR _top = TOPN(1, FILTER(_t, [@n] > 0), [@n], DESC)
RETURN IF({UN}, MAXX(_top, Repartitions[modalite]))''', None, "Zone climatique réglementaire qui compte le plus de communes.")
m(D_CL, 'Zone climatique (texte)', f'''
VAR _z = [Zone climatique principale]
VAR _n = CALCULATE(SUM(Repartitions[valeur]), KEEPFILTERS(Repartitions[repartition] = "zones_climatiques"), KEEPFILTERS(Repartitions[modalite] = _z))
VAR _tot = [Nombre de communes]
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _de = SWITCH(_niv, "France", " de France", "Région", " de la région", "Département", " du département", "Zone d'emploi", " de la zone d'emploi", " de l'EPCI")
RETURN IF({UN}, IF(ISBLANK(_z), "Outre-mer : pas de zone climatique réglementaire",
    "zone réglementaire RE2020 de " & IF(_n = _tot, "toutes les communes" & _de, {txt_nombre('_n')} & " communes sur " & {txt_nombre('_tot')})))''',
  None, "Texte sous la zone climatique.")
m(D_CL, 'Couleur étiquette DPE', '''
SWITCH(SELECTEDVALUE(Repartitions[modalite]),
    "A", "#5E8A1E", "B", "#97C33D", "C", "#C5E08F", "D", "#FFC400", "E", "#FF9F43", "F", "#FF6B85", "G", "#FF3E65", "#A9ABAF")''', None,
  "Couleur de chaque étiquette énergie (barres du territoire) ; la France reste en gris.")
m(D_CL, 'Maximum axe DPE', '''
VAR _m = CALCULATE(
    MAXX(VALUES(Repartitions[modalite]), MAX(MAX([Part répartition], [Part répartition (France)]), [Part répartition (parent)] + 0)),
    KEEPFILTERS(Repartitions[repartition] = "dpe"))
RETURN IF(NOT ISBLANK(_m), _m * 1.15)''', F_PCT,
  "Haut commun des deux axes du graphique des étiquettes énergie (colonnes du territoire, points de la France), "
  "pour que les deux séries se lisent sur la même échelle.")

# ------------------------------------------------------------------------------- cartes des pages Emploi et Climat
# Les cartes partent de Carte_territoires (sans relation) : le choix du panneau ne les filtre pas, il fixe seulement le niveau
# montré (« Niveau carte »), et chaque valeur est relue dans Territoires pour l'identifiant de la ligne de la carte.
D_CARTE = '7 Emploi\\Cartes (Emploi et Climat)'


def sur_carte(expr):
    return (f'VAR _id = SELECTEDVALUE(Carte_territoires[id])\n'
            f'RETURN IF(NOT ISBLANK(_id), CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{_id}}, Territoires[id])))')


m(D_CARTE, 'Niveau carte', '[Niveau de la carte]', None,
  "Niveau des cartes des pages Emploi et Climat : celui de la carte en couches (voir « Niveau de la carte »).")
m(D_CARTE, 'Sur la carte', '[Sur la carte (Où)]', F_ENT,
  "1 si le territoire de la ligne est sur la carte en couches : filtre de visuel (« est 1 ») des cartes Emploi et Climat.")
m(D_CARTE, 'Territoire (carte)', 'SELECTEDVALUE(Carte_territoires[nom])', None, "Nom du territoire survolé sur la carte.")
for nom, base, fmt in [('Couleur évolution emploi (carte)', '[Couleur évolution emploi]', None),
                       ('Salariés du privé (carte)', '[Salariés du privé]', F_VOL),
                       ('Évolution des salariés du privé (carte)', '[Évolution des salariés du privé]', F_PCT),
                       ('Couleur sécheresse (carte)', '[Couleur sécheresse]', None),
                       ('Reconnaissances sécheresse (carte)', '[Reconnaissances sécheresse]', F_VOL),
                       ('Reconnaissances sécheresse par commune (carte)', '[Reconnaissances sécheresse par commune]', F_DEC2)]:
    m(D_CARTE, nom, sur_carte(base), fmt, f"{base[1:-1]} du territoire de la ligne de la carte (Carte_territoires).")
m(D_CL, 'Catastrophes (texte)', f'''
VAR _s = [Reconnaissances sécheresse]
VAR _i = [Reconnaissances inondation]
RETURN IF({UN}, "reconnaissances " & {mil('indicateurs', 'catnat_total')} & ", dont " & {txt_nombre('_s + 0')} & " pour sécheresse et " & {txt_nombre('_i + 0')} & " pour inondation")''',
  None, "Texte sous les catastrophes naturelles.")
m(D_CL, 'DPE (texte)', f'''
VAR _f = [Part des DPE F ou G (France)]
RETURN "des DPE de logements existants " & {mil('indicateurs', 'dpe_fg')} & IF(SELECTEDVALUE(Territoires[niveau]) <> "France", " (France " & {txt_pct('_f', 1)} & ")")''',
  None, "Texte sous la part des logements F ou G.")
m(D_CL, 'À retenir (Climat)', f'''
VAR _p = [Part des DPE F ou G]
VAR _pf = [Part des DPE F ou G (France)]
VAR _r = DIVIDE(_p, _pf)
VAR _s = [Reconnaissances sécheresse]
VAR _mil = {mil('indicateurs', 'catnat_secheresse')}
VAR _ans = VALUE(RIGHT(_mil, 4)) - VALUE(LEFT(_mil, 4)) + 1
VAR _debut = SWITCH(TRUE(), _r < 0.4, "Bien moins de", _r < 0.6, "Deux fois moins de", _r < 0.9, "Moins de", _r <= 1.1, "Autant de",
    _r < 1.5, "Plus de", _r < 2.5, "Deux fois plus de", "Bien plus de")
RETURN SWITCH(TRUE(),
    NOT {UN} || ISBLANK(_p), BLANK(),
    SELECTEDVALUE(Territoires[niveau]) = "France",
        {txt_pct('_p', 1)} & " des DPE sont F ou G ; " & {txt_nombre('_s + 0')} & " reconnaissances sécheresse en " & _ans & " ans.",
    _debut & " logements F ou G qu'en France"
        & IF(_s > 0, IF(_r < 0.9, ", mais ", ", et ") & {txt_nombre('_s')} & " reconnaissance" & IF(_s > 1, "s") & " sécheresse en " & _ans & " ans.",
             ", et aucune reconnaissance sécheresse en " & _ans & " ans."))''', None, "Phrase « À retenir » de la page « Climat, risques ».")

# ----------------------------------------------------------------------------------------------------------- contrôle
CONTROLES = [  # (ordre, libellé, attendu, expression de la valeur obtenue)
    (1, 'Besoin en construction France 2020-2030', 340804,
     f'ROUND({france("CALCULATE(SUM(Besoins_periode[besoin_construction]), Besoins_periode[periode] = \"2020-2030\"" + SCEN_HAUT + ")")}, 0)'),
    (2, 'Besoin en construction France 2030-2040', 335354,
     f'ROUND({france("CALCULATE(SUM(Besoins_periode[besoin_construction]), Besoins_periode[periode] = \"2030-2040\"" + SCEN_HAUT + ")")}, 0)'),
    (3, 'Besoin en construction France 2040-2050', 179622,
     f'ROUND({france("CALCULATE(SUM(Besoins_periode[besoin_construction]), Besoins_periode[periode] = \"2040-2050\"" + SCEN_HAUT + ")")}, 0)'),
    (4, 'Construction actuelle France (à la centaine)', 278500, f'ROUND({france("SUM(Indicateurs[construction_actuelle])")}, -2)'),
    (5, 'Couverture France 2030-2040 (%)', 83,
     'ROUND(CALCULATE([Couverture], REMOVEFILTERS(Territoires), TREATAS({"FR"}, Territoires[id]), Periode[Periode] = "2030-2040") * 100, 0)'),
    (6, 'Manque France 2030-2040 (par an)', 56855,
     'ROUND(CALCULATE([_Manque brut], REMOVEFILTERS(Territoires), TREATAS({"FR"}, Territoires[id]), Periode[Periode] = "2030-2040"), 0)'),
]
for k, lib in [(1, 'couverts'), (2, 'couverts avec les vacants'), (3, 'non couverts')]:
    CONTROLES.append((6 + k, f'Départements {lib} 2030-2040', {1: 33, 2: 9, 3: 58}[k], f'''
CALCULATE(
    COUNTROWS(FILTER(CALCULATETABLE(VALUES(Territoires[id]), Territoires[niveau] = "Département"), [Classe] == {k})),
    REMOVEFILTERS(Territoires), Periode[Periode] = "2030-2040") + 0'''))
CONTROLES.append((10, 'Mayotte hors champ (1 = oui)', 1,
                  'IF(ISBLANK(CALCULATE([Classe], REMOVEFILTERS(Territoires), TREATAS({"DEP-976"}, Territoires[id]), Periode[Periode] = "2030-2040")), 1, 0)'))
CONTROLES.append((11, 'Territoires où la règle de classe diffère de la base', 0, '''
CALCULATE(
    COUNTROWS(FILTER(VALUES(Territoires[id]),
        VAR _k = [Classe]
        VAR _pub = CALCULATE(MAX(Indicateurs[classe_2030_2040]))
        RETURN NOT (_k == _pub))),
    REMOVEFILTERS(Territoires), Periode[Periode] = "2030-2040") + 0'''))

# restitution v4 (décembre 2026) : chiffres 2020-2030 de la maquette v4 (Gironde, Nouvelle-Aquitaine, France)
def _sur(id_, expr, periode='2020-2030'):
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{"{id_}"}}, Territoires[id]), Periode[Periode] = "{periode}")'


CONTROLES += [
    (12, 'Besoin Gironde 2020-2030 (à la dizaine)', 16380,
     'ROUND(' + _sur('DEP-33', 'CALCULATE(SUM(Besoins_periode[besoin_construction]), Besoins_periode[periode] = "2020-2030"' + SCEN_HAUT + ')') + ', -1)'),
    (13, 'Construction actuelle Gironde (à la dizaine)', 8720, 'ROUND(' + _sur('DEP-33', 'SUM(Indicateurs[construction_actuelle])') + ', -1)'),
    (14, 'Couverture Gironde 2020-2030 (%)', 53, 'ROUND(' + _sur('DEP-33', '[Couverture]') + ' * 100, 0)'),
    (15, 'Manque Gironde 2020-2030 (à la dizaine)', 7650, 'ROUND(' + _sur('DEP-33', '[_Manque brut]') + ', -1)'),
    (16, 'Couverture Nouvelle-Aquitaine 2020-2030 (%)', 72, 'ROUND(' + _sur('REG-75', '[Couverture]') + ' * 100, 0)'),
    (17, 'Couverture France 2020-2030 (%)', 82, 'ROUND(' + _sur('FR', '[Couverture]') + ' * 100, 0)'),
    (18, 'Besoin pour 1 000 ménages Gironde 2020-2030 (x 10)', 204, 'ROUND(' + _sur('DEP-33', '[Besoin pour 1 000 ménages]') + ' * 10, 0)'),
    (19, 'Besoin pour 1 000 ménages Nouvelle-Aquitaine 2020-2030 (x 10)', 134,
     'ROUND(' + _sur('REG-75', '[Besoin pour 1 000 ménages]') + ' * 10, 0)'),
    (20, 'Besoin pour 1 000 ménages France 2020-2030 (x 10)', 109, 'ROUND(' + _sur('FR', '[Besoin pour 1 000 ménages]') + ' * 10, 0)'),
    (21, 'Classe France 2020-2030 (3 = non couvert)', 3, _sur('FR', '[Classe]')),
    (22, 'Manque France 2020-2030 (par an, à la centaine)', 62300, 'ROUND(' + _sur('FR', '[_Manque brut]') + ', -2)'),
    (23, 'Vacants remis sur le marché France 2020-2030 (à la dizaine)', 9740,
     'ROUND(' + _sur('FR', 'CALCULATE(SUM(Besoins_periode[vacants_mobilises]), Besoins_periode[periode] = "2020-2030"' + SCEN_HAUT + ')') + ', -1)'),
    # forme (corrections du 1er décembre 2026) : mises en chantier 2022-2024 par type, valeurs calculées à part dans les fichiers
    (24, 'Part de maisons dans les mises en chantier 2022-2024, Gironde (‰)', 420,
     'ROUND(' + _sur('DEP-33', 'DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + '
                               'SUM(Indicateurs[commences_collectif_3ans]))') + ' * 1000, 0)'),
    (25, 'Besoin en maisons Gironde 2020-2030 (EPCI pondérés par le besoin, à la dizaine)', 7140, _sur('DEP-33', '[Besoin maisons]')),
]

# ------------------------------------------------------------------------------------------ restitution v4 (décembre 2026)
import mesures_v4  # noqa: E402  (ajoute ses mesures à MESURES ; doit rester à la fin du fichier)
from mesures_v4 import PRODUITS, TAILLES_LOG, COMPOSANTES_TABLEAU, PARAMETRES  # noqa: E402
import mesures_v5  # noqa: E402,F401  (restitution v5 : remplace et ajoute des mesures, des paramètres et des contrôles)
import mesures_v7  # noqa: E402,F401  (restitution v7 : PSLA et BRS, rythme unique, forme, publics, tailles, code couleur)
mesures_v7._libelles_courts()  # noqa: E402  (v7, V4 : « Voisins », « Découpage », « Manque / an » dans toutes les mesures)


# contrôles : écrits en dernier, après les ajouts des modules v4 et v5
for ordre, lib, attendu, expr in CONTROLES:
    m(D_CT, f'Contrôle {ordre:02d} écart', f'({expr.strip()}) - {attendu}', F_ENT,
      f"{lib} : valeur obtenue moins valeur attendue ({attendu}). Écart attendu : 0.")
m(D_CT, 'Contrôle obtenu', 'SWITCH(SELECTEDVALUE(Controles[Ordre]),\n' + ',\n'.join(
    f'    {o}, {e.strip()}' for o, _, _, e in CONTROLES) + ')', '#,0', "Valeur obtenue du contrôle de la ligne (table Controles).")
m(D_CT, 'Contrôle écart', 'VAR _o = [Contrôle obtenu]\nRETURN IF(NOT ISBLANK(_o), _o - SELECTEDVALUE(Controles[Attendu]))', '#,0',
  "Écart entre la valeur obtenue et la valeur attendue (0 si tout va bien).")
m(D_CT, 'Contrôle (bilan)', 'VAR _e = ' + ' + '.join(f'ABS([Contrôle {o:02d} écart])' for o, *_ in CONTROLES) + '''
RETURN IF(_e = 0, "Tous les chiffres de contrôle sont retrouvés (écart 0).", "Écart sur au moins un chiffre de contrôle : voir le tableau.")''',
  None, "Bilan des contrôles : tous les écarts doivent valoir 0.")
