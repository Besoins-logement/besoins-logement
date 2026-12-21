# -*- coding: utf-8 -*-
"""Mesures de la restitution v4 (maquette validée le 1er décembre 2026, rapport/maquette/v4).

Les calculs reprennent generer_maquette_v4.py (produits, forme, taille, publics, priorités, années pour acheter...).
Beaucoup de blocs de la maquette n'ont pas d'équivalent natif dans Power BI (grilles de pictogrammes, jauges, listes à
icônes, bulles) : ils sont dessinés par des mesures qui renvoient une image SVG (dossier « Images »), affichées par un
visuel Image. Chaque image est dessinée à la taille exacte de son visuel (TAILLES ci-dessous, reprises par rapport.py).
Importé à la fin de mesures.py (les mesures s'ajoutent à MESURES)."""
import mesures as B
from svg_dax import (S, uri, n, fr, fr10, fr100, pct, ouvre, picto, pastille, texte, degrade, lit,
                     VERT, GRIS, FOND, PALE, GRIS_CL, GRIS_TXT, GRIS_NOTE, ROSE, JAUNE, VERT_FONCE, VERT_MOYEN, VERT_PALE, NNBSP)

m, ind, UN, france, parent, mil = B.m, B.ind, B.UN, B.france, B.parent, B.mil
F_VOL, F_PCT, F_DEC1, F_ENT = B.F_VOL, B.F_PCT, B.F_DEC1, B.F_ENT

D_HD = '0 En-tête'
D_SY = '1 En synthèse'
D_AU = '2 Aujourd\'hui'
D_DE = '3 Demain'
D_OU = '4 Où (v4)'
D_PQ = '5 Pour qui (v4)'
D_LG = '6 Logements'
D_RV = '7 Revenus (v4)'
D_EM = '8 Emploi (v4)'
D_CL = '9 Climat (v4)'
D_IMG = 'Images'
D_CARTE = '7 Emploi\\Cartes (Emploi et Climat)'

# taille (largeur, hauteur) de chaque image SVG, en pixels du canevas 1920 x 1080 ; rapport.py place les visuels à ces tailles
TAILLES = {
    'badge': (470, 50), 'produits': (463, 210), 'publics': (463, 206), 'forme': (463, 196), 'priorites': (472, 240),
    'degrade_couverture': (472, 22), 'jauges': (717, 210), 'b1000': (717, 94), 'decennies': (580, 26),
    'decompte_3040': (300, 30), 'decompte_4050': (300, 30), 'legende_ou': (740, 26), 'decompte_ou': (698, 150),
    'classement': (698, 440), 'composition': (466, 262), 'pyramide': (466, 300), 'profils': (856, 300), 'csp': (856, 290),
    'maisons': (466, 250), 'occupation': (466, 290), 'statut': (466, 300), 'loyers': (466, 280), 'pauvrete': (602, 290),
    'acheter': (466, 300), 'ecarts': (729, 270), 'industrie': (992, 300), 'arrivants': (992, 300), 'catastrophes': (815, 100),
    'littoral': (643, 100),
}

# ------------------------------------------------------------------------------------------------ tables de libellés
PRODUITS = [  # (produit, sous-titre, tranches de revenu fiscal de référence, couleur)
    ('Social', 'PLAI, PLUS', ('foyers_rfr_0_10k', 'foyers_rfr_10k_12k', 'foyers_rfr_12k_15k', 'foyers_rfr_15k_20k'), VERT_FONCE),
    ('Intermédiaire', 'PLS, LLI', ('foyers_rfr_20k_30k',), VERT),
    ('Accession aidée', 'PSLA, BRS', ('foyers_rfr_30k_50k',), VERT_MOYEN),
    ('Libre', '', ('foyers_rfr_50k_100k',), GRIS_CL),
    ('Haut de gamme', '', ('foyers_rfr_100k_plus',), '#E6E7E9'),
]
TAILLES_LOG = [  # (taille de logement, ménage associé, colonnes d'Indicateurs)
    ('T1-T2', '1 personne', ('menages_1_personne',)),
    ('T2-T3', '2 personnes', ('menages_2_personnes',)),
    ('T3-T4', '3 ou 4', ('menages_3_personnes', 'menages_4_personnes')),
    ('T5', '5 et plus', ('menages_5_personnes', 'menages_6_personnes_plus')),
]
COMPOSANTES_TABLEAU = [('Croissance des ménages', 'menages'), ('Fluidité du parc', 'fluidite'),
                       ('Résidences secondaires', 'residences_secondaires'), ('Renouvellement du parc', 'renouvellement'),
                       ('Résorption du mal-logement', 'mal_logement'), ('Vacants remis sur le marché', 'vacants_mobilises'),
                       ('Besoin en construction', 'besoin_construction')]
PARAMETRES = [('plafond_plai', 'Plafond de ressources PLAI 2026 (personne seule, zone B1)', 12870),
              ('plafond_plus', 'Plafond de ressources PLUS 2026', 23403),
              ('plafond_pls', 'Plafond de ressources PLS 2026', 30424),
              ('plafond_psla_b1', 'Plafond de ressources PSLA 2026, zone B1', 38844),
              ('prix_psla_abis', 'Prix PSLA hors taxe au m², zone Abis', 5837), ('prix_psla_a', 'Prix PSLA hors taxe au m², zone A', 4423),
              ('prix_psla_b1', 'Prix PSLA hors taxe au m², zone B1', 3524), ('prix_psla_b2', 'Prix PSLA hors taxe au m², zone B2', 3269),
              ('prix_psla_c', 'Prix PSLA hors taxe au m², zone C', 2857),
              ('seuil_presque_couvert', 'Couverture à partir de laquelle un territoire non couvert est dit « presque couvert »', 0.9)]
# noms attendus par generer_pbip.py
TAILLES_TABLE = TAILLES_LOG


def para(cle):
    return f'LOOKUPVALUE(Parametres[Valeur], Parametres[Cle], "{cle}")'


def somme_ind(cols):
    return ' + '.join(f'SUM(Indicateurs[{c}])' for c in cols)


def sur(id_expr, expr):
    """Valeur d'une expression pour un autre territoire (identifiant DAX), sans le filtre du panneau."""
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{{id_expr}}}, Territoires[id]))'


def court(nom_expr):
    """Nom d'EPCI raccourci (CA, CC, CU)."""
    e = nom_expr
    for long_, abr in [("Communauté d'agglomération", 'CA'), ('Communauté d’agglomération', 'CA'),
                       ('Communauté de communes', 'CC'), ('Communauté urbaine', 'CU')]:
        e = f'SUBSTITUTE({e}, "{long_}", "{abr}")'
    return e


# variables communes : niveau, identifiant, département et région du territoire choisi
CHOIX = (f'VAR _niv = SELECTEDVALUE(Territoires[niveau])\nVAR _id = SELECTEDVALUE(Territoires[id])\n'
         f'VAR _dep = SELECTEDVALUE(Territoires[id_departement])\nVAR _reg = SELECTEDVALUE(Territoires[id_region])\n'
         # EPCI dont le département choisi est le département principal (aucun pour Paris, les Hauts-de-Seine, la Seine-Saint-Denis)
         # (colonne calculée une fois dans Carte_territoires : la compter à chaque ligne de carte serait trop lent avec les communes)
         f'VAR _propres = LOOKUPVALUE(Carte_territoires[epci_dep], Carte_territoires[id], _id) + 0')


def perimetre(table='Carte_territoires', une_ligne=False):
    """Condition (DAX, contexte de ligne de la table, ou filtre d'une seule ligne si une_ligne) : le territoire de la ligne est dans
    le périmètre du territoire choisi (France : tout ; région : la région ; département, zone d'emploi, EPCI : le département, ou,
    si aucun EPCI n'y a son siège, les EPCI qui y ont des communes : la Métropole du Grand Paris pour Paris, 92 et 93)."""
    c = (lambda n: f'SELECTEDVALUE({table}[{n}])') if une_ligne else (lambda n: f'{table}[{n}]')
    return (f'SWITCH(_niv, "France", TRUE(), "Région", {c("id_region")} = _reg, '
            f'IF(_propres > 0, {c("id_departement")} = _dep, CONTAINSSTRING({c("departements")}, "|" & _dep & "|")))')


# comparaison au territoire parent (corrections du 1er décembre 2026, point 5) : territoire (vert), parent (gris foncé),
# France (gris clair) ; pour une région, le parent est la France (pas répétée) ; pour la France, pas de comparaison
AVEC_PARENT = 'SELECTEDVALUE(Territoires[niveau]) IN {"Département", "Zone d\'emploi", "EPCI"}'
PAS_FRANCE = 'SELECTEDVALUE(Territoires[niveau]) <> "France"'


def par(expr):
    """Valeur pour le territoire parent, sans variable (utilisable au milieu d'autres mesures)."""
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{SELECTEDVALUE(Territoires[id_parent])}}, Territoires[id]))'


def nom_parent(maxi=None):
    e = 'SELECTEDVALUE(Territoires[nom_parent])'
    return e if not maxi else f'IF(LEN({e}) > {maxi}, LEFT({e}, {maxi - 1}) & "…", {e})'


def ref_txt(fmt, expr, sep=' · ', maxi=None):
    """Texte DAX des références : « Nouvelle-Aquitaine 38 % · France 39 % » ; France seule pour une région ; vide pour la France.
    fmt : fonction qui met une expression DAX numérique en texte."""
    return (f'IF(SELECTEDVALUE(Territoires[niveau]) = "France", "", '
            f'IF({AVEC_PARENT}, {nom_parent(maxi)} & " " & {fmt(par(expr))} & "{sep}") & "France " & {fmt(france(expr))})')


def signe(fmt):
    """Format avec signe + devant les valeurs positives."""
    return lambda x: f'IF({x} >= 0, "+", "") & {fmt(x)}'


def EUROS(x):
    return f'{fr(x)} & "{NNBSP}€"'


def ANNEES(x):
    return f'{fr(x, 1)} & " années"'


def PCT1(x):
    return pct(x, 1)


def PCT2(x):
    return pct(x, 2)


CROIS_POP = ('(DIVIDE(SUM(Indicateurs[population]), SUM(Indicateurs[population_debut]))) ^ '
             '(1 / (VALUE(' + mil('indicateurs', 'population') + ') - VALUE(' + mil('indicateurs', 'population_debut') + '))) - 1')


# forme (corrections du 1er décembre 2026, point 1) : part de maisons dans les mises en chantier 2022-2024 (maisons : individuel
# pur et groupé ; collectif : collectif et résidences), et non plus dans les autorisations
PART_MAISONS_MEC = ('DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), '
                    'SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))')


# carte « en couches » (demande de la direction, décembre 2026) : le lieu choisi découpé au niveau inférieur, pas toute la France.
# France : ses régions ; région : ses départements ; département : ses EPCI (s'il en a plusieurs) ; sinon (Paris, petite
# couronne), zone d'emploi ou EPCI, qui ne s'emboîtent pas : leurs voisins, le choisi en couleur vive.
# v5 (A7) : deux vues choisies par des pastilles (table « Vue carte ») : « Parmi ses voisins » (par défaut : le territoire choisi au
# milieu des territoires du même niveau de son parent, une région parmi les régions) et « Son découpage » (la vue v4 ci-dessus).
VUE = 'VAR _vue = SELECTEDVALUE(\'Vue carte\'[Vue], "Parmi ses voisins")\n'
MODE = (VUE + 'VAR _mode = SWITCH(TRUE(), NOT ' + UN + ' || _niv = "France", "FR", _niv = "Région", IF(_vue = "Son découpage", "REG", "REGV"), '
        '_niv = "Département" && _propres > 1 && _vue = "Son découpage", "DEP", _niv = "Département", "DEPV", _niv = "Zone d\'emploi", "ZE", '
        '_propres > 1, "EPCI", "EPCIV")')
ENFANTS = '_mode IN {"FR", "REG", "DEP"}'   # découpage du lieu choisi (tout en couleur vive), sinon voisins


def dans_carte(table='Carte_territoires', une_ligne=False):
    """Condition DAX (après CHOIX et MODE) : le territoire de la ligne est sur la carte en couches."""
    c = (lambda k: f'SELECTEDVALUE({table}[{k}])') if une_ligne else (lambda k: f'{table}[{k}]')
    return (f'SWITCH(_mode, "FR", {c("niveau")} = "Région", "REGV", {c("niveau")} = "Région", '
            f'"REG", {c("niveau")} = "Département" && {c("id_region")} = _id, '
            f'"DEP", {c("niveau")} = "EPCI" && {c("id_departement")} = _dep, '
            f'"DEPV", {c("niveau")} = "Département" && {c("id_region")} = _reg, '
            f'"ZE", {c("niveau")} = "Zone d\'emploi" && {c("id_region")} = _reg, '
            f'"EPCI", {c("niveau")} = "EPCI" && {c("id_departement")} = _dep, '
            f'{c("niveau")} = "EPCI" && {c("id_region")} = _reg)')


def autour_carte(table='Carte_territoires', une_ligne=False):
    """Condition DAX (après CHOIX et MODE) : le territoire de la ligne est le contexte des couches (l'équipe projet et la direction, décembre
    2026 : toute la France visible, les couches emboîtées) : les autres régions de la France, et, pour un département ou un EPCI
    qui a ses EPCI, les autres départements de sa région. Les territoires découpés sont remplacés par leurs parties."""
    c = (lambda k: f'SELECTEDVALUE({table}[{k}])') if une_ligne else (lambda k: f'{table}[{k}]')
    return (f'NOT (_mode IN {{"FR", "REGV"}}) && ({c("niveau")} = "Région" && {c("id")} <> _reg '
            f'|| _mode IN {{"DEP", "EPCI"}} && {c("niveau")} = "Département" && {c("id_region")} = _reg && {c("id")} <> _dep)')


# =========================================================================================================== en-tête
m(D_HD, 'Badge nom', f'''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
RETURN IF(NOT {UN}, "Aucun territoire", IF(_niv = "France", "France entière", SELECTEDVALUE(Territoires[nom])))''', None,
  "Nom du territoire choisi, pour le badge « Vous regardez » ; « Aucun territoire » si aucun n'est choisi.")
m(D_HD, 'Badge détail', f'''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _reg = SELECTEDVALUE(Territoires[nom_region])
RETURN IF(NOT {UN}, "choisissez-en un dans la liste", IF(_niv = "France", "", 
    _niv & IF(_niv IN {{"Département", "Zone d'emploi", "EPCI"}} && NOT ISBLANK(_reg), " · " & _reg)))''', None,
  "Niveau et région du territoire choisi, pour le badge « Vous regardez ».")
m(D_HD, 'Sous-titre en-tête', '"Que construire, combien, où et pour qui · données au " & [Date de mise à jour] & ", actualisées chaque mois"',
  None, "Sous-titre de l'en-tête avec la date de la base.")
W, H = TAILLES['badge']
# largeur estimée du texte (px) : « Vous regardez » et les espaces 126, nom en gras 8,6 par caractère, détail 6,2 ; place : 400.
# Trop long : nom d'EPCI raccourci, puis détail réduit au niveau, puis nom coupé avec « … ».
BADGE_VARS = ('VAR _n0 = ' + court('[Badge nom]') + '\nVAR _det = [Badge détail]\n'
              'VAR _d = IF(126 + LEN(_n0) * 8.6 + LEN(_det) * 6.2 > 400, SELECTEDVALUE(Territoires[niveau]), _det)\n'
              'VAR _place = INT((400 - 126 - LEN(_d) * 6.2) / 8.6)\n'
              'VAR _nom = IF(LEN(_n0) > _place, LEFT(_n0, _place - 1) & "…", _n0)')
m(D_IMG, 'Image badge', uri(BADGE_VARS, S(
    ouvre(W, H) + f"<rect x='0' y='0' width='{W}' height='{H}' rx='25' fill='{PALE}'/>"
    + pastille('repere', 27, 25, 17, '#FFFFFF', VERT, 18)
    + f"<text x='56' y='31'><tspan font-size='14' fill='{GRIS_NOTE}'>Vous regardez</tspan>"
    + f"<tspan dx='12' font-size='17' font-weight='700' fill='{GRIS}'>⟦_nom⟧</tspan>"
    + f"<tspan dx='12' font-size='14' fill='{GRIS_NOTE}'>⟦_d⟧</tspan></text></svg>")), None,
  "Badge « Vous regardez » de l'en-tête (image SVG).")

# ======================================================================================================= en synthèse
m(D_SY, 'Logements manquants', 'VAR _m = [Manque]\nRETURN IF(NOT ISBLANK(_m), MAX(_m, 0))', F_VOL,
  "Logements manquants par an pour la période choisie (0 si la construction dépasse le besoin).")
for k, (prod, det, cols, coul) in enumerate(PRODUITS, 1):
    m(D_SY, f'Part produit {k}', f'IF({UN}, DIVIDE({somme_ind(["foyers_rfr_" + c.split("foyers_rfr_")[1] for c in cols])}, '
                                f'SUM(Indicateurs[foyers_rfr_detailles])))', B.F_PCT,
      f"{prod} : part des foyers fiscaux des tranches de revenu fiscal de référence correspondantes (IRCOM).")
    m(D_SY, f'Besoin produit {k}', f'VAR _b = [_Besoin brut]\nRETURN IF(NOT ISBLANK(_b), ROUND(_b * [Part produit {k}], -1))', F_VOL,
      f"Besoin par an en {prod.lower()} : besoin réparti selon les revenus fiscaux des foyers (indicatif).")
m(D_SY, 'Besoin par produit', 'SWITCH(SELECTEDVALUE(Produits[Ordre]),\n' + ',\n'.join(f'    {k}, [Besoin produit {k}]' for k in range(1, 6)) + ')',
  F_VOL, "Besoin par an du produit de la ligne (table Produits).")

# image « Quels produits ? » : anneau et légende
W, H = TAILLES['produits']
cx, cy, r = 95, 105, 76
vars_p = ['VAR _b = [_Besoin brut]'] + [f'VAR _p{k} = [Part produit {k}]' for k in range(1, 6)] + [f'VAR _v{k} = [Besoin produit {k}]' for k in range(1, 6)]
vars_p.append('VAR _tot = _p1 + _p2 + _p3 + _p4 + _p5')
cum = '0'
arcs = ''
for k in range(1, 6):
    vars_p.append(f'VAR _a{k}0 = -PI() / 2 + 2 * PI() * DIVIDE({cum}, _tot)')
    cum = f'{cum} + _p{k}'
    vars_p.append(f'VAR _a{k}1 = -PI() / 2 + 2 * PI() * DIVIDE({cum}, _tot) - 0.012')
    coul = PRODUITS[k - 1][3]
    arcs += (f"⟦IF(_p{k} > 0.002, \"<path d='M\" & {n(f'{cx} + {r} * COS(_a{k}0)')} & \",\" & {n(f'{cy} + {r} * SIN(_a{k}0)')}"
             f" & \" A{r},{r} 0 \" & IF(_a{k}1 - _a{k}0 > PI(), 1, 0) & \" 1 \" & {n(f'{cx} + {r} * COS(_a{k}1)')} & \",\" & "
             f"{n(f'{cy} + {r} * SIN(_a{k}1)')} & \"' fill='none' stroke='{coul}' stroke-width='38'/>\")⟧")
leg, y = '', 22
for k, (prod, det, _, coul) in enumerate(PRODUITS, 1):
    leg += (f"<circle cx='219' cy='{y - 5}' r='7' fill='{coul}'/>" + texte(234, y, prod)
            + texte(W - 2, y, f'⟦{fr10(f"_v{k}")}⟧', 17, True, GRIS, 'end'))
    if det:
        leg += texte(234, y + 18, det, 14, False, GRIS_TXT)
    y += 42 if det else 28
m(D_IMG, 'Image produits', uri('\n'.join(vars_p), S(
    ouvre(W, H) + arcs + texte(cx, cy + 6, f'⟦{fr10("_b")}⟧', 28, True, GRIS, 'middle')
    + texte(cx, cy + 28, 'logements / an', 14, False, GRIS, 'middle') + leg + '</svg>'), 'NOT ISBLANK(_b) && _tot > 0'), None,
  "Image « Quels produits ? » : anneau du besoin par produit et légende avec les volumes par an.")

# image « Pour quels publics ? »
W, H = TAILLES['publics']
PUBLICS = [('horloge', 'Seniors, 75 ans et plus', 'profil_grand_age'), ('emploi', 'Jeunes actifs seuls', 'profil_jeune_seul'),
           ('menages', 'Familles monoparentales', 'profil_monoparental'), ('livre', 'Étudiants', 'profil_etudiant')]
lignes = ''
for i, (ico, lib, col) in enumerate(PUBLICS):
    y0 = 2 + i * 51
    lignes += (pastille(ico, 17, y0 + 22, 17, VERT, PALE, 16) + texte(44, y0 + 19, lib)
               + texte(44, y0 + 38, f'⟦{fr100(f"SUM(Indicateurs[{col}])")}⟧ ménages en ⟦{mil("indicateurs", col)}⟧', 13, False, GRIS_NOTE)
               + texte(W - 2, y0 + 30, f'⟦{fr10(f"_b * DIVIDE(SUM(Indicateurs[{col}]), _men)")}⟧', 22, True, GRIS, 'end')
               + f"<line x1='0' y1='{y0 + 48}' x2='{W}' y2='{y0 + 48}' stroke='#EEEFF0' stroke-width='1'/>")
m(D_IMG, 'Image publics', uri('VAR _b = [_Besoin brut]\nVAR _men = SUM(Indicateurs[menages])', S(ouvre(W, H) + lignes + '</svg>'),
                              f'{UN} && NOT ISBLANK(_b) && _men > 0'), None,
  "Image « Pour quels publics ? » (indicatif) : pour chaque public, besoin par an de la période × part de ce public dans les "
  "ménages, en logements par an ; en petit, le nombre de ménages du public. Un ménage peut relever de plusieurs publics.")

# quelle taille
tot_m = somme_ind([c for _, _, cs in TAILLES_LOG for c in cs])
m(D_SY, 'Besoin par taille', f'''
VAR _b = [_Besoin brut]
VAR _tot = {tot_m}
VAR _o = SELECTEDVALUE(Tailles[Ordre])
VAR _v = SWITCH(_o, {", ".join(f"{k}, {somme_ind(cs)}" for k, (_, _, cs) in enumerate(TAILLES_LOG, 1))})
RETURN IF({UN} && NOT ISBLANK(_b), ROUND(_b * DIVIDE(_v, _tot), -1))''', F_VOL,
  "Besoin par an réparti selon la taille des ménages (T1-T2 : une personne ; T2-T3 : deux ; T3-T4 : trois ou quatre ; T5 : cinq et plus).")
m(D_SY, 'Couleur taille', f'''
VAR _v = [Besoin par taille]
VAR _max = MAXX(ALL(Tailles), [Besoin par taille])
RETURN IF(_v = _max, "{VERT}", "{GRIS_CL}")''', None, "Couleur des colonnes « Quelle taille ? » : la plus grande en vert.")

# collectif ou maisons
m(D_SY, 'Part maisons (besoin)', f'''
{CHOIX}
VAR _propre = DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))
VAR _epci = ADDCOLUMNS(
    FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {perimetre()}),
    "@b", VAR _i = Carte_territoires[id] RETURN {sur('_i', '[_Besoin brut]')},
    "@p", VAR _i = Carte_territoires[id] RETURN {sur('_i', 'DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))')})
VAR _ok = FILTER(_epci, NOT ISBLANK([@p]) && NOT ISBLANK([@b]))
RETURN IF({UN}, IF(_niv IN {{"France", "Région"}} || (_niv = "Département" && _propres > 1),
    DIVIDE(SUMX(_ok, [@b] * [@p]), SUMX(_ok, [@b])), _propre))''', F_PCT,
  "Part de maisons appliquée au besoin : part de maisons dans les mises en chantier 2022-2024 de l'EPCI ; au-dessus de l'EPCI, "
  "moyenne des EPCI du territoire pondérée par leur besoin (zone d'emploi, et département sans EPCI propre ou avec un seul, comme Paris : "
  "ses propres mises en chantier).")
m(D_SY, 'Besoin collectif', 'VAR _b = [_Besoin brut]\nVAR _p = [Part maisons (besoin)]\nRETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_p), ROUND(_b * (1 - _p), -1))',
  F_VOL, "Besoin par an en logements collectifs.")
m(D_SY, 'Besoin maisons', 'VAR _b = [_Besoin brut]\nVAR _p = [Part maisons (besoin)]\nRETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_p), ROUND(_b * _p, -1))',
  F_VOL, "Besoin par an en maisons.")
W, H = TAILLES['forme']
# (décembre 2026 : plus de rangée de dix pictogrammes, à la demande de l'équipe projet ; deux grandes tuiles seulement)


def tuile(x, y, w, h, ico, valeur, ligne1, ligne2='', fond_ico='#FFFFFF', coul_ico=VERT, taille_v=28):
    """Tuile grise : pictogramme dans un rond, valeur, une ou deux lignes de texte (gabarit S)."""
    t = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='{FOND}'/>" + pastille(ico, x + 44, y + h / 2, 27, coul_ico, fond_ico, 24)
    t += texte(x + 86, y + h / 2 - 12, valeur, taille_v, True)
    t += texte(x + 86, y + h / 2 + 12, ligne1, 17)
    if ligne2:
        t += texte(x + 86, y + h / 2 + 32, ligne2, 17 if not ligne2.startswith('~') else 14, False, GRIS if not ligne2.startswith('~') else GRIS_NOTE).replace('>~', '>')
    return t


def grande_tuile(x, ico, part, volume, libelle, vif):
    """Tuile haute : pictogramme, part en grand (en vert pour la forme dominante), volume par an et libellé (gabarit S)."""
    w, y, h = 224, 8, 180
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='{FOND}'/>"
            + pastille(ico, x + 46, y + 56, 30, VERT, '#FFFFFF', 26)
            + f"<text x='{x + 92}' y='{y + 70}' font-size='40' font-weight='700' fill='⟦IF({vif}, \"{VERT}\", \"{GRIS}\")⟧'>{part}</text>"
            + texte(x + 24, y + 128, volume, 22, True)
            + texte(x + 24, y + 156, libelle, 17, False, GRIS_NOTE))


m(D_IMG, 'Image forme', uri('VAR _p = [Part maisons (besoin)]\nVAR _c = [Besoin collectif]\nVAR _mm = [Besoin maisons]', S(
    ouvre(W, H)
    + grande_tuile(0, 'immeuble', f'⟦{pct("1 - _p")}⟧', f'⟦{fr10("_c")}⟧ / an', 'en collectif', '_p < 0.5')
    + grande_tuile(240, 'maison', f'⟦{pct("_p")}⟧', f'⟦{fr10("_mm")}⟧ / an', 'en maisons', '_p >= 0.5') + '</svg>'), 'NOT ISBLANK(_p)'), None,
  "Image « Collectif ou maisons ? » : part du collectif et des maisons dans le besoin (la plus grande en vert) et volumes par an.")

# phrases de contexte des quatre blocs
m(D_SY, 'Phrase produits', f'''
VAR _v = SUM(Indicateurs[logements_sociaux_mis_en_service])
RETURN IF({UN} && NOT ISBLANK(_v), {fr10("_v")} & " logements sociaux livrés en " & {mil("indicateurs", "logements_sociaux_mis_en_service")} & ".")''',
  None, "Phrase sous « Quels produits ? » : logements sociaux mis en service (RPLS).")
m(D_SY, 'Phrase publics', f'''
VAR _l = SUM(Indicateurs[logements_sociaux_etudiants])
VAR _e = SUM(Indicateurs[profil_etudiant])
RETURN IF({UN} && NOT ISBLANK(_e), {fr100("_l")} & " logements sociaux étudiants pour " & {fr100("_e")} & " ménages étudiants.")''',
  None, "Phrase sous « Pour quels publics ? » : logements sociaux étudiants (RPLS) et ménages étudiants.")
m(D_SY, 'Phrase taille', f'''
VAR _t12 = DIVIDE(SUM(Indicateurs[logements_sociaux_1_piece]) + SUM(Indicateurs[logements_sociaux_2_pieces]), SUM(Indicateurs[logements_sociaux]))
VAR _ps = DIVIDE(SUM(Indicateurs[menages_1_personne]), SUM(Indicateurs[menages]))
RETURN IF({UN} && NOT ISBLANK(_t12), "Parc social : " & {pct("_t12")} & " de T1-T2, pour " & {pct("_ps")} & " de personnes seules.")''',
  None, "Phrase sous « Quelle taille ? » : part de T1-T2 dans le parc social et part de personnes seules.")
m(D_SY, 'Phrase forme', f'''
{CHOIX}
VAR _epci = ADDCOLUMNS(
    FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {perimetre()}),
    "@b", VAR _i = Carte_territoires[id] RETURN {sur('_i', '[_Besoin brut]')},
    "@p", VAR _i = Carte_territoires[id] RETURN {sur('_i', 'DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))')})
VAR _top = TOPN(1, FILTER(_epci, NOT ISBLANK([@p])), [@b], DESC)
VAR _nomTop = MAXX(_top, {court('Carte_territoires[nom]')})
VAR _pTop = MAXX(_top, [@p])
VAR _nM = COUNTROWS(FILTER(_epci, [@p] >= 0.5)) + 0
VAR _n = COUNTROWS(FILTER(_epci, NOT ISBLANK([@p]))) + 0
VAR _suite = SWITCH(TRUE(),
    _n <= 1, "",
    _nM = 0, " Aucun des " & _n & " EPCI ne construit surtout des maisons.",
    _nM = 1, " 1 EPCI sur " & _n & " construit surtout des maisons.",
    " " & _nM & " EPCI sur " & _n & " construisent surtout des maisons.")
RETURN IF({UN},
    IF((_niv IN {{"France", "Région"}} || (_niv = "Département" && _propres > 1)) && _n > 0,
        _nomTop & " : " & {pct("1 - _pTop")} & " en collectif." & _suite,
        "Mises en chantier " & {mil("indicateurs", "commences_maisons_3ans")} & " : " & {pct("DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))")} & " de maisons."))''',
  None, "Phrase sous « Collectif ou maisons ? » : l'EPCI au plus fort besoin et le nombre d'EPCI construisant surtout des maisons.")

# où construire en priorité : périmètre, couleurs et rang de la carte, liste des quatre premiers EPCI
m(D_SY, 'Dans le périmètre (EPCI)', f'''
{CHOIX}
RETURN IF(SELECTEDVALUE(Carte_territoires[niveau]) = "EPCI" && {perimetre(une_ligne=True)}, 1, 0)''',
  F_ENT, "1 si l'EPCI de la ligne de carte est dans le périmètre du territoire choisi (France : tous ; région : la région ; "
  "département, zone d'emploi ou EPCI : le département) : filtre « est 1 » des cartes par EPCI.")
m(D_OU, 'Choisi (carte)', '''
VAR _id = SELECTEDVALUE(Carte_territoires[id])
VAR _t = SELECTEDVALUE(Territoires[id])
VAR _d = SELECTEDVALUE(Territoires[id_departement])
RETURN IF(NOT ISBLANK(_id), IF(_id = _t || _id = _d, 1, 0))''', F_ENT,
  "1 pour le territoire choisi dans le panneau (ou son département) sur une carte de Carte_territoires : contour épais (essai Deneb).")
m(D_SY, 'Manque (carte)', '''
VAR _id = SELECTEDVALUE(Carte_territoires[id])
VAR _m = IF(NOT ISBLANK(_id), CALCULATE([_Manque brut], REMOVEFILTERS(Territoires), TREATAS({_id}, Territoires[id])))
RETURN IF(NOT ISBLANK(_m), ROUND(MAX(0, _m), -1))''', F_VOL, "Logements manquants par an du territoire de la ligne de carte (2020-2030).")
m(D_SY, 'Couverture (carte)', B.sur_carte('[Couverture]'), F_PCT, "Couverture du besoin du territoire de la ligne de carte.")
m(D_SY, 'Couleur couverture (carte)', degrade('[Couverture (carte)]', 0.25, 1.0, (ROSE, JAUNE, VERT)), None,
  "Couleur des cartes de couverture : dégradé rose, jaune, vert de 25 % à 100 % (gris clair hors champ).")
m(D_SY, 'Rang priorité (carte)', f'''
{CHOIX}
VAR _i = SELECTEDVALUE(Carte_territoires[id])
VAR _tab = ADDCOLUMNS(FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {perimetre()}),
    "@m", VAR _j = Carte_territoires[id] RETURN {sur('_j', '[_Manque brut]')})
VAR _mi = MAXX(FILTER(_tab, Carte_territoires[id] = _i), [@m])
VAR _r = COUNTROWS(FILTER(_tab, [@m] > _mi)) + 1
RETURN IF(NOT ISBLANK(_mi) && _r <= 4, _r)''', F_ENT, "Rang de l'EPCI parmi les quatre plus forts manques du périmètre (info-bulle de la carte).")

W, H = TAILLES['priorites']
TRI = 'VAR _tri = SELECTEDVALUE(\'Tri carte\'[Tri], "Manque par an")'   # v5 (A7) : pastilles « Trier par »
vars_pr = [CHOIX, TRI,
           f'VAR _tab = ADDCOLUMNS(FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {perimetre()}),\n'
           f'    "@m", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[_Manque brut]")},\n'
           f'    "@i", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[Manque pour 1 000 ménages]")})',
           'VAR _cnt = COUNTROWS(_tab)']
rows_pr = ''
for k in range(1, 5):
    vars_pr += [
        f'VAR _r{k} = TOPN(1, TOPN({k}, _tab, IF(_tri = "Manque par an", [@m], [@i]), DESC, Carte_territoires[id], ASC), '
        f'IF(_tri = "Manque par an", [@m], [@i]), ASC, Carte_territoires[id], DESC)',
        f'VAR _i{k} = MAXX(_r{k}, Carte_territoires[id])',
        f'VAR _n{k} = MAXX(_r{k}, {court("Carte_territoires[nom]")})',
        f'VAR _m{k} = MAXX(_r{k}, [@m])',
        f'VAR _pm{k} = {sur(f"_i{k}", "DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))")}',
        f'VAR _si{k} = {sur(f"_i{k}", "DIVIDE([Part produit 1] + [Part produit 2], 1)")}',
        f'VAR _so{k} = {sur(f"_i{k}", "SUM(Indicateurs[communes_sru_soumises])")}',
        f'VAR _de{k} = {sur(f"_i{k}", "SUM(Indicateurs[communes_sru_deficitaires])")}',
        f'VAR _t{k} = IF(_pm{k} < 0.5, "Collectif", "Maisons") & " · " & IF(ISBLANK(_si{k}), "", {pct(f"_si{k}")} & " social ou interm. · ") & '
        f'IF(_so{k} > 0, "SRU : " & (_de{k} + 0) & " en déficit sur " & _so{k}, "non soumis SRU")',
        f'VAR _g{k} = IF(_i{k} = _id, 700, 400)',
    ]
    y0 = (k - 1) * 59
    rows_pr += (f"⟦IF(_cnt >= {k}, "
                + S(f"<circle cx='14' cy='{y0 + 22}' r='14' fill='{GRIS}'/>" + texte(14, y0 + 27, str(k), 14, True, '#FFFFFF', 'middle')
                    + f"<text x='40' y='{y0 + 21}' font-size='17' font-weight='⟦_g{k}⟧' fill='{GRIS}'>⟦IF(LEN(_n{k}) > 34, LEFT(_n{k}, 33) & \"…\", _n{k})⟧</text>"
                    + f"<text x='{W - 2}' y='{y0 + 21}' font-size='17' fill='{GRIS}' text-anchor='end'><tspan font-weight='700'>⟦{fr10(f'MAX(0, _m{k})')}⟧</tspan> / an</text>"
                    + texte(40, y0 + 42, f'⟦_t{k}⟧', 14, False, GRIS_NOTE)
                    + f"<line x1='0' y1='{y0 + 54}' x2='{W}' y2='{y0 + 54}' stroke='#EEEFF0'/>")
                + ')⟧')
# département sans EPCI propre (Paris, Hauts-de-Seine, Seine-Saint-Denis) : une seule intercommunalité, le besoin n'existe pas
# plus finement ; deux lignes d'explication sous l'EPCI, au lieu d'un bloc à moitié vide
rows_pr += ('⟦IF(_niv = "Département" && _propres = 0, '
            + S(texte(0, 92, 'Ce département n’a pas d’intercommunalité propre : toutes ses', 14, False, GRIS_NOTE)
                + texte(0, 112, 'communes font partie de ⟦_n1⟧, et le besoin', 14, False, GRIS_NOTE)
                + texte(0, 132, 'n’est pas calculé plus finement que l’EPCI.', 14, False, GRIS_NOTE))
            + ')⟧')
m(D_IMG, 'Image priorités', uri('\n'.join(vars_pr), S(ouvre(W, H) + rows_pr + '</svg>'), UN), None,
  "Image « Où construire en priorité ? » : les quatre EPCI du périmètre au plus fort manque par an, avec forme dominante, "
  "part social et intermédiaire, communes SRU en déficit.")

# ======================================================================================================== aujourd'hui
m(D_AU, 'Mis en chantier (série complète)', 'IF(SELECTEDVALUE(Series[annee]) <= 2022, [Logements commencés (série)])', F_VOL,
  "Logements mis en chantier (date réelle) jusqu'en 2022 : courbe pleine.")
m(D_AU, 'Mis en chantier (années incomplètes)', 'IF(SELECTEDVALUE(Series[annee]) >= 2022, [Logements commencés (série)])', F_VOL,
  "Logements mis en chantier 2022-2024 : les dernières années sont encore incomplètes (courbe en pointillés gris).")
m(D_AU, 'Rythme actuel (ligne)', '[Construction actuelle par an]', F_VOL, "Rythme actuel de construction (moyenne 2023-2025), ligne en pointillés.")
m(D_AU, 'Note mises en chantier', f'''
VAR _c = [Construction actuelle par an]
RETURN IF(NOT ISBLANK(_c), "Rythme actuel : " & {fr("_c")} & " par an, estimation " & {mil("indicateurs", "construction_actuelle")}
    & ". Ni les autorisations ni les achèvements (DAACT, souvent non déclarés) ne sont retenus.")''', None, "Note sous la courbe des mises en chantier.")

# jauges et tuiles « comparé à la région et à la France »
m(D_AU, 'Titre comparé', '''SWITCH(SELECTEDVALUE(Territoires[niveau]), "France", "La France", "Région", "Comparé à la France",
    "EPCI", "Comparé au département et à la France", "Comparé à la région et à la France")''', None,
  "Titre du bloc des jauges de la page Aujourd'hui : territoire parent (région ou département) et France.")
W, H = TAILLES['jauges']
vj = [f'VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
      'VAR _c1 = [Couverture]', 'VAR _l1 = SELECTEDVALUE(Territoires[nom])',
      'VAR _c2 = IF(_nb = 3, [Couverture (parent)], [Couverture (France)])', 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")',
      'VAR _c3 = [Couverture (France)]', 'VAR _l3 = "France"']
jauges = ''
for i in range(1, 4):
    vj += [f'VAR _x{i} = {W / 2} + ({i} - 1 - (_nb - 1) / 2) * 239', f'VAR _t{i} = MAX(0, MIN(1, _c{i}))',
           f'VAR _ax{i} = _x{i} + 100 * COS(PI() * (1 - _t{i}))', f'VAR _ay{i} = 128 - 100 * SIN(PI() * (1 - _t{i}))']
    col = VERT if i == 1 else (f'⟦IF(_nb = 3, "{GRIS}", "{GRIS_CL}")⟧' if i == 2 else GRIS_CL)
    jauges += (f"⟦IF(_nb >= {i} && NOT ISBLANK(_c{i}), "
               + S(f"<path d='M⟦{n(f'_x{i} - 100')}⟧,128 A100,100 0 0 1 ⟦{n(f'_x{i} + 100')}⟧,128' fill='none' stroke='#EEEFF0' stroke-width='26' stroke-linecap='round'/>"
                   + f"<path d='M⟦{n(f'_x{i} - 100')}⟧,128 A100,100 0 0 1 ⟦{n(f'_ax{i}')}⟧,⟦{n(f'_ay{i}')}⟧' fill='none' stroke='{col}' stroke-width='26' stroke-linecap='round'/>"
                   + f"<text x='⟦{n(f'_x{i}')}⟧' y='120' font-size='33' font-weight='700' fill='{GRIS}' text-anchor='middle'>⟦{pct(f'_c{i}')}⟧</text>"
                   + f"<text x='⟦{n(f'_x{i}')}⟧' y='180' font-size='17'{' font-weight=' + chr(39) + '700' + chr(39) if i == 1 else ''} fill='{GRIS}' text-anchor='middle'>⟦_l{i}⟧</text>")
               + ')⟧')
m(D_IMG, 'Image jauges', uri('\n'.join(vj), S(ouvre(W, H) + jauges + '</svg>'), f'{UN} && NOT ISBLANK(_c1)'), None,
  "Jauges « Part du besoin couverte » : territoire (vert), parent et France (gris) ; deux jauges pour une région, une pour la France.")
W, H = TAILLES['b1000']
vb = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
      'VAR _v1 = [Besoin pour 1 000 ménages]', 'VAR _l1 = SELECTEDVALUE(Territoires[nom])',
      'VAR _v2 = IF(_nb = 3, [Besoin pour 1 000 ménages (parent)], [Besoin pour 1 000 ménages (France)])',
      'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _v3 = [Besoin pour 1 000 ménages (France)]', 'VAR _l3 = "France"',
      'VAR _w = (717 - (_nb - 1) * 12) / _nb']
tu = ''
for i in range(1, 4):
    vb.append(f'VAR _x{i} = ({i} - 1) * (_w + 12)')
    fond_c, ico_c = (VERT, '#FFFFFF') if i == 1 else ('#FFFFFF', VERT)
    tu += (f"⟦IF(_nb >= {i}, "
           + S(f"<rect x='⟦{n(f'_x{i}')}⟧' y='0' width='⟦{n('_w')}⟧' height='94' rx='14' fill='{FOND}'/>"
               + f"<g transform='translate(⟦{n(f'_x{i}')}⟧,0)'>" + pastille('maison', 40, 47, 26, ico_c, fond_c, 24)
               + texte(80, 46, f'⟦{fr(f"_v{i}", 1)}⟧', 30, True)
               + texte(80, 74, f'⟦IF(LEN(_l{i}) > 18, LEFT(_l{i}, 17) & "…", _l{i})⟧', 17) + '</g>')
           + ')⟧')
m(D_IMG, 'Image besoin 1 000 ménages', uri('\n'.join(vb), S(ouvre(W, H) + tu + '</svg>'), f'{UN} && NOT ISBLANK(_v1)'), None,
  "Tuiles « Besoin par an pour 1 000 ménages » : territoire, parent et France.")

# ============================================================================================================ demain
m(D_DE, 'Info projection', f'''
VAR _c = [Construction actuelle par an]
RETURN "Une projection, pas une prévision. Chaque décennie compare le besoin estimé au rythme actuel de construction ("
    & {fr("_c")} & " mises en chantier par an, " & {mil("indicateurs", "construction_actuelle")} & "), supposé constant."''', None,
  "Bandeau de la page Demain.")
m(D_DE, 'Rythme actuel (texte)', f'VAR _c = [Construction actuelle par an]\nRETURN IF(NOT ISBLANK(_c), "Rythme actuel " & {fr("_c")})', None,
  "Étiquette de la ligne du rythme actuel.")
PER = [('2020-2030', '2020-2030 (actuel)'), ('2030-2040', '2030-2040'), ('2040-2050', '2040-2050')]
COUL_CLASSE = f'SWITCH(_k, 1, "{VERT}", 2, "{JAUNE}", 3, "{ROSE}", "{GRIS_CL}")'
W, H = TAILLES['decennies']
vd, dd = [], ''
for i, (p, _) in enumerate(PER, 1):
    vd += [f'VAR _cv{i} = CALCULATE([Couverture], Periode[Periode] = "{p}")', f'VAR _k{i} = CALCULATE([Classe], Periode[Periode] = "{p}")']
    xc = W * (2 * i - 1) / 6
    dd += (f"<circle cx='{xc - 60:.0f}' cy='13' r='7' fill='⟦SWITCH(_k{i}, 1, \"{VERT}\", 2, \"{JAUNE}\", 3, \"{ROSE}\", \"{GRIS_CL}\")⟧'/>"
           + texte(f'{xc - 48:.0f}', 18, f'couvert à ⟦{pct(f"_cv{i}")}⟧', 14, True))
m(D_IMG, 'Image couverture décennies', uri('\n'.join(vd), S(ouvre(W, H) + dd + '</svg>'), f'{UN} && NOT ISBLANK(_cv1)'), None,
  "Ligne sous les barres de la page Demain : couverture de chaque décennie au rythme actuel, pastille de la classe.")
for p in ('2030-2040', '2040-2050'):
    m(D_DE, f'Couleur classe {p} (carte)', B.sur_carte(f'CALCULATE([Couleur classe], Periode[Periode] = "{p}")'), None,
      f"Couleur de la classe {p} du territoire de la ligne de carte (vert, jaune, rose ; gris clair hors champ).")
    W, H = TAILLES['decompte_' + p.replace('20', '', 1).replace('-20', '')]
    cnt = (f'COUNTROWS(FILTER(CALCULATETABLE(VALUES(Territoires[id]), REMOVEFILTERS(Territoires), Territoires[niveau] = "Département"), '
           f'VAR _i = Territoires[id] RETURN CALCULATE([Classe], REMOVEFILTERS(Territoires), TREATAS({{_i}}, Territoires[id]), '
           f'Periode[Periode] = "{p}") = K)) + 0')
    vd2 = [f'VAR _n{k} = {cnt.replace("= K", f"= {k}")}' for k in (1, 2, 3)]
    sv = ''
    for j, (k, c) in enumerate([(1, VERT), (2, JAUNE), (3, ROSE)]):
        sv += f"<circle cx='{70 + j * 70}' cy='15' r='7' fill='{c}'/>" + texte(82 + j * 70, 21, f'⟦_n{k}⟧', 17, True)
    m(D_IMG, f'Image décompte {p}', uri('\n'.join(vd2), S(ouvre(W, H) + sv + '</svg>')), None,
      f"Nombre de départements par classe en {p}, sous la carte de la page Demain.")
for p in ('2020-2030', '2030-2040', '2040-2050'):
    m(D_DE, f'Composante {p}', f'''
VAR _c = SELECTEDVALUE(Composantes[Cle])
VAR _v = IF({UN}, CALCULATE(SWITCH(_c, {", ".join(f'"{c}", SUM(Besoins_periode[{c}])' for _, c in COMPOSANTES_TABLEAU)}),
    KEEPFILTERS(Besoins_periode[periode] = "{p}"){B.SCEN}))
RETURN IF(NOT ISBLANK(_v), ROUND(IF(_c = "vacants_mobilises", -_v, _v), -1))''', '#,0;"− "#,0;0',
      f"Composante du besoin par an en {p} (vacants remis sur le marché comptés en moins).")

# =============================================================================================================== où
# carte de la page Où : toute la France au niveau choisi dans le panneau (départements pour la France), sur Carte_territoires ;
# le territoire choisi garde sa couleur vive, les autres passent en teinte claire de leur classe
m(D_OU, 'Sur la carte (Où)', f"""
{CHOIX}
{MODE}
RETURN IF({dans_carte(une_ligne=True)} || {autour_carte(une_ligne=True)}, 1, 0)""", F_ENT,
  "1 si le territoire de la ligne de carte est sur la carte en couches : le lieu choisi découpé (régions de la France, départements "
  "d'une région, EPCI d'un département ; voisins d'une zone d'emploi, d'un EPCI ou de Paris) et, autour, le reste de la France "
  "(autres régions, autres départements de la région) : filtre « est 1 » des cartes.")
m(D_OU, 'Niveau de la carte', f"""
{CHOIX}
{MODE}
RETURN SWITCH(_mode, "FR", "Région", "REGV", "Région", "REG", "Département", "DEP", "EPCI", "DEPV", "Département", "ZE", "Zone d'emploi", "EPCI")""", None,
  "Niveau des territoires dessinés par les cartes en couches (Où, En synthèse, Emploi, Climat) et listés par le classement.")
m(D_OU, 'Lieu de la carte', f"""
{CHOIX}
{MODE}
RETURN SWITCH(_mode, "FR", "France", "REGV", "France", "REG", SELECTEDVALUE(Territoires[nom]), "DEP", SELECTEDVALUE(Territoires[nom]),
    "EPCI", SELECTEDVALUE(Territoires[nom_departement]), SELECTEDVALUE(Territoires[nom_region]))""", None,
  "Lieu découpé par la carte en couches : la France, la région ou le département choisi, ou le lieu des voisins.")
m(D_OU, 'Découpage de la carte (texte)', """
VAR _n = [Niveau de la carte]
RETURN [Lieu de la carte] & ", par " & SWITCH(_n, "Région", "région", "Département", "département", "Zone d'emploi", "zone d'emploi", "EPCI")""",
  None, "« Gironde, par EPCI » : lieu et découpage des cartes, pour les titres.")
m(D_OU, 'Couleur classe (carte)', f"""
{CHOIX}
{MODE}
VAR _ligne = SELECTEDVALUE(Carte_territoires[id])
VAR _kk = IF(NOT ISBLANK(_ligne), CALCULATE([Classe], REMOVEFILTERS(Territoires), TREATAS({{_ligne}}, Territoires[id])))
VAR _nl = SELECTEDVALUE(Carte_territoires[niveau])
VAR _teinte = SWITCH(TRUE(), _ligne = _id, -1, {dans_carte(une_ligne=True)}, 0, _nl = "Région", 2, 1)
RETURN SWITCH(_kk,
    1, SWITCH(_teinte, -1, "{VERT_FONCE}", 0, "{VERT}", 1, "{VERT_MOYEN}", "#DCEDBE"),
    2, SWITCH(_teinte, -1, "#C99A00", 0, "{JAUNE}", 1, "#FFD966", "#FFE9A6"),
    3, SWITCH(_teinte, -1, "#D6264F", 0, "{ROSE}", 1, "#FF8BA3", "#FFC2CF"),
    SWITCH(_teinte, -1, "#8A8D92", 0, "{GRIS_CL}", "#E6E7E9"))""", None,
  "Couleur des cartes en couches : classe du territoire (vert, jaune, rose ; gris hors champ) en quatre teintes : la plus foncée "
  "pour le territoire choisi (vue « Parmi ses voisins »), vive pour les territoires de la carte (voisins, ou découpage du lieu "
  "choisi), moyenne pour la couche autour (départements de la région), claire pour le reste de la France.")
for nom_c, expr_c, fmt_c in [('Besoin (carte)', '[Besoin]', F_VOL), ('Construction actuelle (carte)', '[Construction actuelle]', F_VOL),
                             ('Besoin pour 1 000 ménages (carte)', '[Besoin pour 1 000 ménages]', F_DEC1),
                             ('Conclusion (carte)', '[Conclusion]', None)]:
    m(D_OU, nom_c, B.sur_carte(expr_c), fmt_c, f"{expr_c[1:-1]} du territoire survolé sur la carte de la page Où (info-bulle).")

m(D_OU, 'Fil d’Ariane', f'''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _reg = SELECTEDVALUE(Territoires[nom_region])
VAR _dep = SELECTEDVALUE(Territoires[nom_departement])
VAR _nom = SELECTEDVALUE(Territoires[nom])
RETURN IF(NOT {UN} || _niv = "France", "France",
    "France › " & SWITCH(_niv, "Région", _nom, "Département", _reg & " › " & _nom, "Zone d'emploi", _reg & " › " & _nom,
        "EPCI", _reg & " › " & _dep & " › " & _nom & " › communes"))''', None,
  "Fil France › région › département › territoire choisi (› communes pour un EPCI, dont la carte de la page Où montre les communes).")

# communes sur la carte de la page Où (corrections du 1er décembre 2026, point 8) : quand un EPCI est choisi, ses communes remplacent
# l'EPCI, colorées par l'évolution annuelle des ménages 2012-2023 (le besoin n'est pas calculé à la commune)
COMMUNE = 'LOOKUPVALUE(Communes[{c}], Communes[id], SELECTEDVALUE(Carte_territoires[id]))'
m(D_OU, 'Sur la carte (Où, communes)', f"""
{CHOIX}
{MODE}
VAR _nl = SELECTEDVALUE(Carte_territoires[niveau])
VAR _ligne = SELECTEDVALUE(Carte_territoires[id])
RETURN IF(_mode IN {{"EPCI", "EPCIV"}} && _vue = "Son découpage",
    IF(_nl = "Commune", IF(SELECTEDVALUE(Carte_territoires[id_epci]) = _id, 1, 0),
        IF(_ligne <> _id && ({dans_carte(une_ligne=True)} || {autour_carte(une_ligne=True)}), 1, 0)),
    IF(_nl <> "Commune" && ({dans_carte(une_ligne=True)} || {autour_carte(une_ligne=True)}), 1, 0))""", F_ENT,
  "Filtre « est 1 » de la carte de la page Où : la carte en couches ; pour un EPCI choisi, ses communes à la place de l'EPCI.")
m(D_OU, 'Ménages (commune)', COMMUNE.format(c='menages'), F_VOL, "Ménages de la commune survolée (2023).")
m(D_OU, 'Évolution des ménages (commune)', COMMUNE.format(c='evolution_menages'), B.F_PCT2,
  "Évolution annuelle moyenne des ménages de la commune survolée, 2012-2023.")
m(D_OU, 'Prix médian m² maison (commune)', COMMUNE.format(c='prix_m2'), B.F_EUR,
  "Prix médian au m² des maisons vendues dans la commune survolée (DVF, juillet 2021 à juin 2026), s'il est publié.")
m(D_OU, 'Couleur commune (carte)', degrade('[Évolution des ménages (commune)]', -0.01, 0.02, ('#E6E7E9', '#C5E08F', VERT_FONCE)), None,
  "Couleur des communes de la carte de la page Où : évolution annuelle des ménages de −1 % (gris) à +2 % (vert foncé).")
m(D_OU, 'Couleur Où (carte)', 'IF(SELECTEDVALUE(Carte_territoires[niveau]) = "Commune", [Couleur commune (carte)], [Couleur classe (carte)])',
  None, "Couleur de la carte de la page Où : classe du besoin, ou évolution des ménages pour les communes.")
# clic sur la carte de la page Où (point 7, option A choisie par l'équipe projet le 2 décembre 2026) : la Shape Map filtre Carte_territoires
# pour la ligne d'information et le classement ; le choix valable pour toutes les pages reste le panneau
CLIC = 'VAR _clic = IF(ISFILTERED(Carte_territoires[id]) && HASONEVALUE(Carte_territoires[id]), SELECTEDVALUE(Carte_territoires[id]))'


def du_clic(expr):
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{_clic}}, Territoires[id]))'


m(D_OU, 'Info clic (Où)', f"""
{CLIC}
VAR _nom = LOOKUPVALUE(Carte_territoires[nom], Carte_territoires[id], _clic)
VAR _niv = LOOKUPVALUE(Carte_territoires[niveau], Carte_territoires[id], _clic)
VAR _men = LOOKUPVALUE(Communes[menages], Communes[id], _clic)
VAR _evo = LOOKUPVALUE(Communes[evolution_menages], Communes[id], _clic)
VAR _prix = LOOKUPVALUE(Communes[prix_m2], Communes[id], _clic)
VAR _b = {du_clic('[Besoin]')}
VAR _cv = {du_clic('[Couverture]')}
VAR _m = {du_clic('[Logements manquants]')}
VAR _cl = {du_clic('[Couverture au rythme 2013-2022]')}
VAR _k = IF({du_clic('[Presque couvert]')} = 1, "presque couvert",
    SWITCH({du_clic('[Classe]')}, 1, "couvert", 2, "couvert avec les vacants", 3, "non couvert", "hors champ"))
RETURN SWITCH(TRUE(),
    ISBLANK(_clic), "Cliquez sur un territoire de la carte pour lire ses chiffres ici (le panneau choisit le territoire de toutes les pages).",
    _niv = "Commune", _nom & " : " & {fr100('_men')} & " ménages en 2023, " & IF(_evo >= 0, "+", "") & {pct('_evo', 2)}
        & " par an depuis 2012" & IF(NOT ISBLANK(_prix), ", maisons " & {fr('_prix')} & "{NNBSP}€ le m²") & ".",
    ISBLANK(_b), _nom & " : hors champ de l’étude du SDES.",
    _nom & " : " & _k & " · besoin " & {fr10('_b')} & " par an · couvert à " & {pct('_cv')} & " (" & {pct('_cl')}
        & " au rythme 2013-2022) · manque " & {fr10('_m')} & " par an.")""",
  None, "Ligne au-dessus de la carte de la page Où : chiffres du territoire (ou de la commune) cliqué sur la carte.")
m(D_OU, 'Note carte (Où)', f"""
{CHOIX}
{MODE}
RETURN IF(_mode IN {{"EPCI", "EPCIV"}} && _vue = "Son découpage",
    "Communes : évolution annuelle des ménages 2012-2023, de −1 % (gris) à +2 % (vert foncé). Le besoin n’est pas calculé à la commune : "
        & "la carte montre l’évolution des ménages. Autour, les couleurs du besoin.",
    IF(_vue = "Son découpage", "Le lieu choisi découpé, en couleur vive ; sa région en teinte moyenne, le reste de la France en clair.",
        "Le territoire choisi (teinte la plus foncée) parmi ses voisins (couleur vive) ; le reste de la France en clair.")
        & " Rang : du plus fort manque pour 1 000 ménages au plus faible. Survol : chiffres ; + et − : zoom.")""", None,
  "Note sous la carte de la page Où.")


def compte_classe(niveau, k, periode='[Période choisie]'):
    return (f'COUNTROWS(FILTER(CALCULATETABLE(VALUES(Territoires[id]), REMOVEFILTERS(Territoires), Territoires[niveau] = {niveau}), '
            f'VAR _i = Territoires[id] RETURN CALCULATE([Classe], REMOVEFILTERS(Territoires), TREATAS({{_i}}, Territoires[id])) = {k})) + 0')


W, H = TAILLES['legende_ou']
vl = [CHOIX, MODE, f'VAR _carte = FILTER(ALL(Carte_territoires), {dans_carte()})'] + [
    f'VAR _n{k} = COUNTROWS(FILTER(_carte, VAR _i = Carte_territoires[id] RETURN {sur("_i", "[Classe]")} = {k})) + 0' for k in (1, 2, 3)]
lg, x = '', 0
for k, c, lib, w in [(1, VERT, 'couvert', 150), (2, JAUNE, 'couvert avec les vacants', 270), (3, ROSE, 'non couvert', 190), (0, GRIS_CL, 'hors champ', 0)]:
    lg += f"<circle cx='{x + 7}' cy='13' r='7' fill='{c}'/>" + texte(x + 20, 19, lib + (f' (⟦_n{k}⟧)' if k else ''), 14)
    x += w
m(D_IMG, 'Image légende Où', uri('\n'.join(vl), S(ouvre(W, H) + lg + '</svg>')), None,
  "Légende de la carte de la page Où, avec le nombre de territoires du niveau affiché par classe.")

W, H = TAILLES['decompte_ou']
vdo = []
barres = ''
for j, (niv, lib) in enumerate([('"Zone d\'emploi"', 'Zones d’emploi'), ('"Département"', 'Départements')]):
    vdo += [f'VAR _a{j}{k} = {compte_classe(niv, k)}' for k in (1, 2, 3)] + [f'VAR _t{j} = _a{j}1 + _a{j}2 + _a{j}3']
    y0 = j * 78
    vdo += [f'VAR _w{j}1 = {W} * DIVIDE(_a{j}1, _t{j})', f'VAR _w{j}2 = {W} * DIVIDE(_a{j}2, _t{j})', f'VAR _w{j}3 = {W} - _w{j}1 - _w{j}2']
    barres += texte(0, y0 + 20, lib, 17, True)
    barres += (f"<rect x='0' y='{y0 + 30}' width='⟦{n(f'_w{j}1')}⟧' height='34' fill='{VERT}'/>"
               f"<rect x='⟦{n(f'_w{j}1')}⟧' y='{y0 + 30}' width='⟦{n(f'_w{j}2')}⟧' height='34' fill='{JAUNE}'/>"
               f"<rect x='⟦{n(f'_w{j}1 + _w{j}2')}⟧' y='{y0 + 30}' width='⟦{n(f'_w{j}3')}⟧' height='34' fill='{ROSE}'/>"
               f"<text x='⟦{n(f'_w{j}1 / 2')}⟧' y='{y0 + 52}' font-size='14' font-weight='700' fill='#FFFFFF' text-anchor='middle'>⟦_a{j}1⟧</text>"
               f"<text x='⟦{n(f'_w{j}1 + _w{j}2 / 2')}⟧' y='{y0 + 52}' font-size='14' font-weight='700' fill='{GRIS}' text-anchor='middle'>⟦_a{j}2⟧</text>"
               f"<text x='⟦{n(f'_w{j}1 + _w{j}2 + _w{j}3 / 2')}⟧' y='{y0 + 52}' font-size='14' font-weight='700' fill='#FFFFFF' text-anchor='middle'>⟦_a{j}3⟧</text>")
m(D_IMG, 'Image décompte Où', uri('\n'.join(vdo), S(ouvre(W, H) + "<clipPath id='c'><rect x='0' y='0' width='698' height='200' rx='8'/></clipPath>"
                                                  + barres + '</svg>')), None,
  "Barres « Combien de territoires sont couverts ? » : zones d'emploi et départements par classe (période choisie).")
m(D_OU, 'Titre classement', f'''
"Où manque-t-il le plus ? " & [Découpage de la carte (texte)] & ", " & [Période choisie]''',
  None, "Titre du classement de la page Où : les territoires de la carte en couches.")
W, H = TAILLES['classement']
vc = [CHOIX, MODE, CLIC, 'VAR _aff = [Niveau de la carte]',
      f'VAR _tab = ADDCOLUMNS(FILTER(ALL(Carte_territoires), {dans_carte()}),\n'
      f'    "@m", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[_Manque brut]")},\n'
      f'    "@c", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[Couverture]")},\n'
      f'    "@k", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[Classe]")})',
      'VAR _max = MAXX(_tab, [@m])', 'VAR _cnt = COUNTROWS(_tab)']
rc = texte(W - 2, 14, 'manque / an · couverture', 14, False, GRIS_TXT, 'end')
for k in range(1, 9):
    vc += [f'VAR _r{k} = TOPN(1, TOPN({k}, _tab, [@m], DESC, Carte_territoires[id], ASC), [@m], ASC, Carte_territoires[id], DESC)',
           f'VAR _n{k} = MAXX(_r{k}, Carte_territoires[nom])', f'VAR _d{k} = IF(_aff IN {{"Département", "Région"}} || _mode IN {{"DEP", "EPCI"}}, "", MAXX(_r{k}, Carte_territoires[nom_departement]))',
           f'VAR _m{k} = MAXX(_r{k}, [@m])', f'VAR _c{k} = MAXX(_r{k}, [@c])', f'VAR _k{k} = MAXX(_r{k}, [@k])',
           f'VAR _in{k} = IF(NOT ISBLANK(_clic), MAXX(_r{k}, Carte_territoires[id]) = _clic, IF({ENFANTS}, {k} = 1, MAXX(_r{k}, Carte_territoires[id]) = _id))']
    y0 = 24 + (k - 1) * 52
    rc += (f"⟦IF(_cnt >= {k}, "
           + S(f"<text x='0' y='{y0 + 18}' font-size='17' fill='{GRIS}' font-weight='⟦IF(_in{k}, 700, 400)⟧'>⟦IF(LEN(_n{k}) > 24, LEFT(_n{k}, 23) & \"…\", _n{k})⟧</text>"
               + texte(0, y0 + 37, f'⟦_d{k}⟧', 14, False, GRIS_TXT)
               + f"<rect x='225' y='{y0 + 12}' width='{W - 225 - 150}' height='14' rx='7' fill='#F0F1F2'/>"
               + f"<rect x='225' y='{y0 + 12}' width='⟦{n(f'MAX(2, {W - 375} * DIVIDE(MAX(0, _m{k}), _max))')}⟧' height='14' rx='7' fill='⟦IF(_in{k}, \"{VERT}\", \"{GRIS_CL}\")⟧'/>"
               + texte(W - 70, y0 + 25, f'⟦{fr10(f"_m{k}")}⟧', 17, True, GRIS, 'end')
               + f"<text x='{W - 2}' y='{y0 + 25}' font-size='14' font-weight='700' text-anchor='end' fill='⟦SWITCH(_k{k}, 1, \"{VERT}\", 2, \"#C99A00\", 3, \"{ROSE}\", \"{GRIS_TXT}\")⟧'>⟦{pct(f'_c{k}')}⟧</text>"
               + f"<line x1='0' y1='{y0 + 46}' x2='{W}' y2='{y0 + 46}' stroke='#EEEFF0'/>")
           + ')⟧')
m(D_IMG, 'Image classement', uri('\n'.join(vc), S(ouvre(W, H) + rc + '</svg>')), None,
  "Classement « Où manque-t-il le plus ? » : les huit territoires du niveau affiché au plus fort manque par an dans la région du "
  "territoire choisi (France entière sans choix) ; en vert et en gras : ceux du département choisi.")

# ========================================================================================================== pour qui


def part_rep(rep, mod):
    return f'CALCULATE([Part répartition], KEEPFILTERS(Repartitions[repartition] = "{rep}"), KEEPFILTERS(Repartitions[modalite] = "{mod}"))'


W, H = TAILLES['composition']
COMPO = [('Personne seule', 'personne', VERT_FONCE), ('Couple sans enfant', 'couple', VERT), ('Couple avec enfants', 'famille', VERT_MOYEN),
         ('Famille monoparentale', 'mono', VERT_PALE), ('Autres', 'menages', GRIS_CL)]
vco, rco = [], ''
for i, (mod, ico, coul) in enumerate(COMPO, 1):
    vco += [f'VAR _a{i} = {part_rep("composition_menages", mod)}', f'VAR _f{i} = {france(part_rep("composition_menages", mod))}']
    y0 = (i - 1) * 52
    rco += (pastille(ico, 20, y0 + 22, 20, '#FFFFFF', coul, 20) + texte(54, y0 + 19, mod)
            + texte(54, y0 + 39, f'⟦{ref_txt(pct, part_rep("composition_menages", mod))}⟧', 13, False, GRIS_TXT)
            + texte(W - 2, y0 + 33, f'⟦{pct(f"_a{i}")}⟧', 28, True, GRIS, 'end')
            + f"<line x1='0' y1='{y0 + 48}' x2='{W}' y2='{y0 + 48}' stroke='#EEEFF0'/>")
m(D_IMG, 'Image composition', uri('\n'.join(vco), S(ouvre(W, H) + rco + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
  "« Qui sont les ménages ? » : part de chaque type de ménage ; en petit, territoire parent et France.")

W, H = TAILLES['pyramide']
AGES = [('80 et +', '80 ans ou plus'), ('65-79', '65 à 79 ans'), ('55-64', '55 à 64 ans'), ('40-54', '40 à 54 ans'),
        ('25-39', '25 à 39 ans'), ('&lt; 25 ans', 'Moins de 25 ans')]
mid, lab = W / 2, 90
half = mid - lab / 2 - 60
vpy = ['VAR _nom = SELECTEDVALUE(Territoires[nom])']
for i, (_, mod) in enumerate(AGES, 1):
    vpy += [f'VAR _a{i} = {part_rep("age_reference", mod)}', f'VAR _f{i} = {france(part_rep("age_reference", mod))}']
vpy.append('VAR _mx = MAX(MAX(MAX(_a1, _a2), MAX(MAX(_a3, _a4), MAX(_a5, _a6))), MAX(MAX(_f1, _f2), MAX(MAX(_f3, _f4), MAX(_f5, _f6))))')
py = (texte(mid - lab / 2 - 6, 16, '⟦_nom⟧', 14, True, VERT, 'end') + texte(mid + lab / 2 + 6, 16, 'France', 14, True, '#8A8C90'))
for i, (lib, _) in enumerate(AGES, 1):
    y = 30 + (i - 1) * 44
    bh = 34
    py += (f"<rect x='⟦{n(f'{mid - lab / 2} - {half} * DIVIDE(_a{i}, _mx)')}⟧' y='{y}' width='⟦{n(f'{half} * DIVIDE(_a{i}, _mx)')}⟧' height='{bh}' rx='5' fill='{VERT}'/>"
           f"<rect x='{mid + lab / 2}' y='{y}' width='⟦{n(f'{half} * DIVIDE(_f{i}, _mx)')}⟧' height='{bh}' rx='5' fill='{GRIS_CL}'/>"
           + texte(mid, y + bh / 2 + 6, lib, 17, False, GRIS, 'middle')
           + f"<text x='⟦{n(f'{mid - lab / 2} - {half} * DIVIDE(_a{i}, _mx) - 8')}⟧' y='{y + bh / 2 + 5}' font-size='14' font-weight='700' fill='{GRIS}' text-anchor='end'>⟦{pct(f'_a{i}')}⟧</text>"
           f"<text x='⟦{n(f'{mid + lab / 2} + {half} * DIVIDE(_f{i}, _mx) + 8')}⟧' y='{y + bh / 2 + 5}' font-size='14' fill='{GRIS_TXT}'>⟦{pct(f'_f{i}')}⟧</text>")
m(D_IMG, 'Image pyramide', uri('\n'.join(vpy), S(ouvre(W, H) + py + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
  "Âge de la personne de référence : territoire (vert, à gauche) et France (gris, à droite).")

m(D_PQ, 'Part personnes seules (carte)', B.sur_carte('DIVIDE(SUM(Indicateurs[menages_1_personne]), SUM(Indicateurs[menages]))'), F_PCT,
  "Part des ménages d'une personne du territoire de la ligne de carte.")
m(D_PQ, 'Couleur personnes seules (carte)', degrade('[Part personnes seules (carte)]', 0.25, 0.5, ('#EAF3D8', VERT, VERT_FONCE)), None,
  "Couleur de la carte des personnes seules : de 25 % (vert pâle) à 50 % des ménages (vert foncé).")

W, H = TAILLES['profils']
PROF = [('Seniors 60-74 ans', 'profil_senior_60_74'), ('Secundo-accédants', 'profil_secundo_accedant'), ('Grand âge 75 +', 'profil_grand_age'),
        ('Locataires HLM', 'profil_locataire_social'), ('Familles', 'profil_famille_enfants'), ('Jeunes actifs seuls', 'profil_jeune_seul'),
        ('Monoparentales', 'profil_monoparental'), ('Primo-accédants', 'profil_couple_sans_enfant'), ('Étudiants', 'profil_etudiant')]
cw, chh = W / 5, H / 2
rmax = min(cw, chh - 34) / 2 - 4
vpr = ['VAR _t = UNION(' + ', '.join(f'ROW("l", "{l}", "o", {i}, "v", SUM(Indicateurs[{c}]))' for i, (l, c) in enumerate(PROF)) + ')',
       'VAR _mx = MAXX(_t, [v])',
       'VAR _r = ADDCOLUMNS(_t, "@rg", COUNTROWS(FILTER(_t, [v] > EARLIER([v]) || ([v] = EARLIER([v]) && [o] < EARLIER([o])))))',
       f'VAR _b = CONCATENATEX(_r,\n    VAR _rg = [@rg]\n    VAR _cx = {cw} * MOD(_rg, 5) + {cw / 2}\n    VAR _cy = {chh} * INT(_rg / 5) + {(chh - 30) / 2}\n'
       f'    VAR _rr = MAX(14, {rmax} * SQRT(DIVIDE([v], _mx)))\n'
       f'    VAR _col = IF(_rg = 0, "{VERT}", IF(_rg < 3, "{VERT_MOYEN}", "{VERT_PALE}"))\n'
       f'    RETURN "<circle cx=\'" & {n("_cx")} & "\' cy=\'" & {n("_cy")} & "\' r=\'" & {n("_rr")} & "\' fill=\'" & _col & "\'/>"\n'
       f'        & "<text x=\'" & {n("_cx")} & "\' y=\'" & {n("_cy + 6")} & "\' text-anchor=\'middle\' font-size=\'" & IF(_rr > 34, 17, 14) & "\' font-weight=\'700\' fill=\'" & IF(_rg = 0, "#FFFFFF", "{GRIS}") & "\'>" & FORMAT([v] / 1000, "0", "fr-FR") & " k</text>"\n'
       f'        & "<text x=\'" & {n("_cx")} & "\' y=\'" & {n(f"{chh} * INT(_rg / 5) + {chh - 8}")} & "\' text-anchor=\'middle\' font-size=\'14\' fill=\'{GRIS}\'>" & [l] & "</text>", "")']
m(D_IMG, 'Image profils', uri('\n'.join(vpr), S(ouvre(W, H) + '⟦_b⟧</svg>'), f'{UN} && NOT ISBLANK(_mx)'), None,
  "Profils de ménages en bulles proportionnelles (nombre de ménages, en milliers), du plus grand au plus petit.")

W, H = TAILLES['csp']
CSP = [('Agriculteurs', 'feuille'), ('Artisans', 'cle'), ('Cadres', 'emploi'), ('Prof. intermédiaires', 'fiche'),
       ('Employés', 'menages'), ('Ouvriers', 'briques'), ('Retraités', 'horloge'), ('Sans activité', 'personne')]
CSP_MOD = ['Agriculteurs', 'Artisans, commerçants', 'Cadres', 'Professions intermédiaires', 'Employés', 'Ouvriers', 'Retraités', 'Sans activité']
tw, th = (W - 30) / 4, (H - 10) / 2
vcs = [f'VAR _a{i} = {part_rep("csp", mod)}' for i, mod in enumerate(CSP_MOD, 1)] + \
      [f'VAR _f{i} = {france(part_rep("csp", mod))}' for i, mod in enumerate(CSP_MOD, 1)] + \
      ['VAR _mx = MAX(MAX(MAX(_a1, _a2), MAX(_a3, _a4)), MAX(MAX(_a5, _a6), MAX(_a7, _a8)))']
rcs = ''
for i, (lib, ico) in enumerate(CSP, 1):
    x, y = ((i - 1) % 4) * (tw + 10), ((i - 1) // 4) * (th + 10)
    rcs += (f"<rect x='{x:.1f}' y='{y:.1f}' width='{tw:.1f}' height='{th:.1f}' rx='14' fill='{FOND}'/>"
            + f"⟦IF(_a{i} = _mx, {lit(pastille(ico, x + 33, y + 34, 19, '#FFFFFF', VERT, 18))}, {lit(pastille(ico, x + 33, y + 34, 19, VERT, '#FFFFFF', 18))})⟧"
            + texte(f'{x + 62:.1f}', f'{y + 44:.1f}', f'⟦{pct(f"_a{i}")}⟧', 28, True)
            + texte(f'{x + 16:.1f}', f'{y + 84:.1f}', lib, 17)
            + texte(f'{x + 16:.1f}', f'{y + 110:.1f}', f'⟦IF({PAS_FRANCE}, "France " & {pct(f"_f{i}")})⟧', 14, False, GRIS_NOTE))
m(D_IMG, 'Image CSP', uri('\n'.join(vcs), S(ouvre(W, H) + rcs + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
  "Catégorie socioprofessionnelle de la personne de référence : huit tuiles (territoire, France) ; la plus fréquente en vert.")

# ======================================================================================================== logements
W, H = TAILLES['maisons']


def grille10(var_n, y, taille=38, gap=7, vert='maison', gris='immeuble'):
    g = ''
    for i in range(10):
        cxi = taille / 2 + i * (taille + gap)
        g += (f"⟦IF({i} < {var_n}, \"<circle cx='{cxi}' cy='{y + taille / 2}' r='{taille / 2}' fill='{VERT}'/>\" & {lit(picto(vert, cxi - 10, y + taille / 2 - 10, 20, '#FFFFFF'))},"
              f" \"<circle cx='{cxi}' cy='{y + taille / 2}' r='{taille / 2}' fill='{GRIS_CL}'/>\" & {lit(picto(gris, cxi - 10, y + taille / 2 - 10, 20, '#FFFFFF'))})⟧")
    return g


vm = ['VAR _a = DIVIDE(SUM(Indicateurs[rp_maisons]), SUM(Indicateurs[residences_principales]))',
      'VAR _af = ' + france('DIVIDE(SUM(Indicateurs[rp_maisons]), SUM(Indicateurs[residences_principales]))'),
      'VAR _b = DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))',
      'VAR _bf = ' + france('DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))'),
      'VAR _na = ROUND(_a * 10, 0)', 'VAR _nb = ROUND(_b * 10, 0)',
      'VAR _an = ' + mil('indicateurs', 'commences_maisons_3ans')]
sm = (f"<text x='0' y='18' font-size='17' fill='{GRIS}'><tspan font-weight='700'>⟦{pct('_a')}⟧</tspan> des résidences principales sont des maisons</text>"
      + texte(0, 38, '⟦' + ref_txt(pct, 'DIVIDE(SUM(Indicateurs[rp_maisons]), SUM(Indicateurs[residences_principales]))') + '⟧', 14, False, GRIS_TXT) + grille10('_na', 50)
      + f"<text x='0' y='130' font-size='17' fill='{GRIS}'><tspan font-weight='700'>⟦{pct('_b')}⟧</tspan> des mises en chantier ⟦_an⟧ sont des maisons</text>"
      + texte(0, 150, '⟦' + ref_txt(pct, 'DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))') + '⟧', 14, False, GRIS_TXT) + grille10('_nb', 162)
      + texte(0, 238, 'Une icône = 10 % ; maison en vert, appartement en gris.', 14, False, GRIS_TXT))
m(D_IMG, 'Image maisons', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_a)'), None,
  "« Maison ou appartement ? » : part de maisons dans les résidences principales et dans les mises en chantier 2022-2024, en pictogrammes.")

W, H = TAILLES['occupation']
OCC = ['Suroccupés', 'Occupation normale', 'Sous-occupation modérée', 'Sous-occupation forte']
vo = ['VAR _nom = SELECTEDVALUE(Territoires[nom])'] + [f'VAR _a{i} = {part_rep("occupation", mod)}' for i, mod in enumerate(OCC, 1)] + \
     [f'VAR _f{i} = {france(part_rep("occupation", mod))}' for i, mod in enumerate(OCC, 1)] + \
     [f'VAR _p{i} = IF({AVEC_PARENT}, {par(part_rep("occupation", mod))})' for i, mod in enumerate(OCC, 1)] + \
     ['VAR _mx = MAX(MAX(MAX(MAX(_a1, _a2), MAX(_a3, _a4)), MAX(MAX(_f1, _f2), MAX(_f3, _f4))), MAX(MAX(_p1, _p2), MAX(_p3, _p4)))',
      'VAR _np = IF(' + AVEC_PARENT + ', ' + nom_parent(22) + ')']
BW = W - 60
so = (f"<circle cx='6' cy='9' r='6' fill='{VERT}'/>" + texte(16, 14, '⟦_nom⟧', 14, True, GRIS)
      + "⟦IF(NOT ISBLANK(_np), " + lit(f"<circle cx='186' cy='9' r='6' fill='{GRIS}'/><text x='196' y='14' font-size='14' fill='{GRIS}'>")
      + " & _np & " + lit('</text>') + ")⟧"
      + f"<circle cx='{W - 70}' cy='9' r='6' fill='{GRIS_CL}'/>" + texte(W - 60, 14, 'France', 14, False, GRIS))
for i, mod in enumerate(OCC, 1):
    y = 26 + (i - 1) * 64
    # valeurs du parent et de la France en petit sur la ligne du libellé (aux bouts des barres, elles se chevauchaient)
    so += (texte(0, y + 18, mod) + texte(W - 2, y + 18, f'⟦{pct(f"_a{i}")}⟧', 17, True, GRIS, 'end')
           + texte(W - 58, y + 17, f'⟦IF(NOT ISBLANK(_p{i}), {pct(f"_p{i}")} & " · ") & {pct(f"_f{i}")}⟧', 13, False, GRIS_TXT, 'end')
           + f"<rect x='0' y='{y + 25}' width='⟦{n(f'{W} * DIVIDE(_a{i}, _mx)')}⟧' height='10' rx='5' fill='{VERT}'/>"
           + f"⟦IF(NOT ISBLANK(_p{i}), " + lit(f"<rect x='0' y='{y + 38}' width='") + f" & {n(f'{W} * DIVIDE(_p{i}, _mx)')} & "
           + lit(f"' height='6' rx='3' fill='{GRIS}'/>") + ")⟧"
           + f"<rect x='0' y='{y + 47}' width='⟦{n(f'{W} * DIVIDE(_f{i}, _mx)')}⟧' height='6' rx='3' fill='{GRIS_CL}'/>")
m(D_IMG, 'Image occupation', uri('\n'.join(vo), S(ouvre(W, H) + so + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
  "« Comment les logements sont-ils occupés ? » : barres du territoire (vert), du parent (gris foncé) et de la France (gris clair).")
m(D_LG, 'Note prix France', f'''
VAR _a = {france("[Prix médian m2 appartement]")}
VAR _m = {france("[Prix médian m2 maison]")}
VAR _pa = IF({AVEC_PARENT}, {par("[Prix médian m2 appartement]")})
VAR _pm = IF({AVEC_PARENT}, {par("[Prix médian m2 maison]")})
RETURN IF({PAS_FRANCE}, {mil("indicateurs", "prix_m2_appartement")} & ", "
    & IF(NOT ISBLANK(_pa) || NOT ISBLANK(_pm), {nom_parent()} & " : appartement " & {fr("_pa")} & "{NNBSP}€, maison " & {fr("_pm")} & "{NNBSP}€ ; ")
    & "France : appartement " & {fr("_a")} & "{NNBSP}€, maison " & {fr("_m")} & "{NNBSP}€.")''',
  None, "Note sous les prix au m² : prix médians du territoire parent et de la France.")

W, H = TAILLES['statut']
STAT = [('Propriétaires', VERT_FONCE), ('Locataires du privé', VERT), ('Locataires HLM', VERT_MOYEN), ('Logés gratuitement', GRIS_CL)]
cxs, cys, rs = W / 2, 92, 68
vs = [f'VAR _p{i} = {part_rep("statut_occupation", mod)}' for i, (mod, _) in enumerate(STAT, 1)] + ['VAR _tot = _p1 + _p2 + _p3 + _p4']
arcs_s, cum = '', '0'
for i, (mod, coul) in enumerate(STAT, 1):
    vs.append(f'VAR _s{i}0 = -PI() / 2 + 2 * PI() * DIVIDE({cum}, _tot)')
    cum = f'{cum} + _p{i}'
    vs.append(f'VAR _s{i}1 = -PI() / 2 + 2 * PI() * DIVIDE({cum}, _tot) - 0.012')
    arcs_s += (f"⟦IF(_p{i} > 0.002, \"<path d='M\" & {n(f'{cxs} + {rs} * COS(_s{i}0)')} & \",\" & {n(f'{cys} + {rs} * SIN(_s{i}0)')}"
               f" & \" A{rs},{rs} 0 \" & IF(_s{i}1 - _s{i}0 > PI(), 1, 0) & \" 1 \" & {n(f'{cxs} + {rs} * COS(_s{i}1)')} & \",\" & "
               f"{n(f'{cys} + {rs} * SIN(_s{i}1)')} & \"' fill='none' stroke='{coul}' stroke-width='34'/>\")⟧")
legs = ''
for i, (mod, coul) in enumerate(STAT, 1):
    x, y = ((i - 1) % 2) * 244, 222 + ((i - 1) // 2) * 32
    legs += (f"<circle cx='{x + 7}' cy='{y - 6}' r='7' fill='{coul}'/>" + texte(x + 22, y, mod)
             + texte(x + 222, y, f'⟦{pct(f"_p{i}")}⟧', 17, True, GRIS, 'end'))
m(D_IMG, 'Image statut', uri('\n'.join(vs), S(ouvre(W, H) + arcs_s + texte(cxs, cys + 6, f'⟦{pct("_p1")}⟧', 28, True, GRIS, 'middle')
                                             + texte(cxs, cys + 28, 'propriétaires', 14, False, GRIS, 'middle') + legs + '</svg>'),
                     f'{UN} && _tot > 0'), None, "« Qui occupe les logements ? » : anneau des statuts d'occupation et légende.")
m(D_LG, 'Note statut France', f'''
IF({PAS_FRANCE},
    IF({AVEC_PARENT}, {nom_parent()} & " : propriétaires " & {pct(par(part_rep("statut_occupation", "Propriétaires")))} & ", locataires du privé "
        & {pct(par(part_rep("statut_occupation", "Locataires du privé")))} & ", HLM " & {pct(par(part_rep("statut_occupation", "Locataires HLM")))} & ". ")
    & "France : propriétaires " & {pct(france(part_rep("statut_occupation", "Propriétaires")))} & ", locataires du privé "
    & {pct(france(part_rep("statut_occupation", "Locataires du privé")))} & ", HLM " & {pct(france(part_rep("statut_occupation", "Locataires HLM")))} & ".")''',
  None, "Note sous les statuts d'occupation : parts du territoire parent et de la France.")

W, H = TAILLES['loyers']
vlo = ['VAR _l = SUM(Indicateurs[loyer_m2_appartement])', 'VAR _lf = ' + france('SUM(Indicateurs[loyer_m2_appartement])'),
       'VAR _zt = SUM(Indicateurs[communes_zone_tendue]) + 0', 'VAR _nc = [Nombre de communes]',
       'VAR _v = DIVIDE(SUM(Indicateurs[logements_vacants]), SUM(Indicateurs[logements]))',
       'VAR _vf = ' + france('DIVIDE(SUM(Indicateurs[logements_vacants]), SUM(Indicateurs[logements]))'),
       'VAR _lv = SUM(Indicateurs[vacants_longue_duree])']
# v6 : quatre lignes (pictogramme, libellé, valeur à droite), comme « Pour quels publics ? » ; référence : la France seule


def ligne_loyers(i, ico, val, lib, sous):
    y0 = i * 70
    return (pastille(ico, 22, y0 + 32, 20, VERT, PALE, 18) + texte(56, y0 + 28, lib, 17) + texte(56, y0 + 50, sous, 14, False, GRIS_NOTE)
            + texte(W, y0 + 40, val, 28, True, GRIS, 'end')
            + (f"<line x1='0' y1='{y0 + 68}' x2='{W}' y2='{y0 + 68}' stroke='#EEEFF0' stroke-width='1'/>" if i < 3 else ''))


slo = (ligne_loyers(0, 'cle', f'⟦{fr("_l", 1)}⟧{NNBSP}€', 'loyer au m², appartements',
                    f'⟦IF({PAS_FRANCE}, "France " & {fr("_lf", 1)} & "{NNBSP}€", "carte des loyers")⟧')
       + ligne_loyers(1, 'carte', f'⟦{fr("_zt")}⟧', 'communes en zone tendue', 'sur ⟦' + fr('_nc') + '⟧ communes')
       + ligne_loyers(2, 'immeuble', f'⟦{pct("_v", 1)}⟧', 'de logements vacants', f'⟦IF({PAS_FRANCE}, "France " & {pct("_vf", 1)}, "tous logements")⟧')
       + ligne_loyers(3, 'horloge', f'⟦{fr100("_lv")}⟧', 'vacants depuis plus de 2 ans', 'parc privé'))
m(D_IMG, 'Image loyers', uri('\n'.join(vlo), S(ouvre(W, H) + slo + '</svg>'), UN), None,
  "« Loyers, vacance et tension du marché » : loyer au m², communes en zone tendue, vacance, vacants de plus de 2 ans.")

# ========================================================================================================== revenus
m(D_RV, 'Part répartition (parent)', f'IF({AVEC_PARENT}, {par("[Part répartition]")})', F_PCT,
  "Part de la modalité pour le territoire parent (vide pour une région, dont le parent est la France, et pour la France).")
m(D_RV, 'Niveau de vie (carte)', B.sur_carte('[Niveau de vie médian]'), B.F_EUR, "Niveau de vie médian du territoire de la ligne de carte.")
m(D_RV, 'Couleur niveau de vie (carte)', degrade('[Niveau de vie (carte)]', 22000, 31000, ('#EAF3D8', VERT, VERT_FONCE)), None,
  "Couleur de la carte du niveau de vie : de 22 000 € (vert pâle) à 31 000 € (vert foncé).")
m(D_RV, 'Note niveau de vie', f'''
VAR _v = [Niveau de vie médian]
VAR _f = [Niveau de vie médian (France)]
RETURN IF(NOT ISBLANK(_v), SELECTEDVALUE(Territoires[nom]) & " : " & {fr("_v")} & "{NNBSP}€ par an"
    & IF({PAS_FRANCE}, " (" & {ref_txt(EUROS, "[Niveau de vie médian]", ", ")} & ")") & ".")''', None,
  "Note sous la carte du niveau de vie : territoire, parent et France.")

W, H = TAILLES['pauvrete']
vpa = ['VAR _t = SUM(Indicateurs[taux_pauvrete])', 'VAR _tf = ' + france('SUM(Indicateurs[taux_pauvrete])'), 'VAR _k = ROUND(_t, 0)',
       'VAR _al = SUM(Indicateurs[foyers_aide_logement])', 'VAR _pa = [Part des allocataires aidés au logement]']
gp = ''
for i in range(100):
    x, y = (i % 10) * 24, (i // 10) * 24
    gp += (f"⟦IF({i} < _k, \"<circle cx='{x + 10}' cy='{y + 10}' r='10' fill='{GRIS}'/>\", \"<circle cx='{x + 10}' cy='{y + 10}' r='10' fill='#E6E7E9'/>\")⟧"
           + picto('personne', x + 4, y + 4, 12, '#FFFFFF', 2.6))
spa = (gp + texte(300, 120, '⟦' + fr('_t') + '⟧', 44, True) + texte(300, 146, 'habitants sur 100', 17)
       + texte(300, 172, f'⟦IF({PAS_FRANCE}, "France " & {fr("_tf")} & " sur 100")⟧', 14, False, GRIS_NOTE)
       + picto('maison', 0, 262, 18, VERT)
       + f"<text x='24' y='277' font-size='17' fill='{GRIS}'><tspan font-weight='700'>⟦{fr100('_al')}⟧</tspan> foyers aidés au logement, ⟦{pct('_pa')}⟧ des allocataires</text>")
m(D_IMG, 'Image pauvreté', uri('\n'.join(vpa), S(ouvre(W, H) + spa + '</svg>'), f'{UN} && NOT ISBLANK(_t)'), None,
  "« Qui vit sous le seuil de pauvreté ? » : grille de 100 habitants, taux de pauvreté et foyers aidés au logement.")

W, H = TAILLES['acheter']
vac = ['VAR _e = [Effort pour acheter (indicatif)]', 'VAR _ef = [Effort pour acheter (France)]',
       'VAR _lo = SUM(Indicateurs[niveau_vie_locataires])', 'VAR _pr = SUM(Indicateurs[niveau_vie_proprietaires])']
sac = (pastille('immeuble', 29, 36, 29, '#FFFFFF', VERT, 26) + texte(76, 30, f'⟦{fr("_e", 1)}⟧ années', 28, True)
       + texte(76, 54, 'de niveau de vie médian', 17) + texte(76, 76, 'pour un appartement de 70 m²', 17)
       + texte(76, 98, '⟦' + ref_txt(ANNEES, '[Effort pour acheter (indicatif)]', maxi=18) + '⟧', 14, False, GRIS_TXT)
       + texte(0, 140, 'Niveau de vie médian, par an', 17, True)
       + f"<rect x='0' y='156' width='{(W - 12) / 2:.0f}' height='90' rx='14' fill='{FOND}'/>" + pastille('cle', 44, 201, 27, VERT, '#FFFFFF', 22)
       + texte(86, 196, f'⟦{fr("_lo")}⟧{NNBSP}€', 28, True) + texte(86, 222, 'locataires', 17)
       + f"<rect x='{(W - 12) / 2 + 12:.0f}' y='156' width='{(W - 12) / 2:.0f}' height='90' rx='14' fill='{FOND}'/>"
       + pastille('maison', (W - 12) / 2 + 56, 201, 27, VERT, '#FFFFFF', 22)
       + texte(f'{(W - 12) / 2 + 98:.0f}', 196, f'⟦{fr("_pr")}⟧{NNBSP}€', 28, True) + texte(f'{(W - 12) / 2 + 98:.0f}', 222, 'propriétaires', 17))
m(D_IMG, 'Image années pour acheter', uri('\n'.join(vac), S(ouvre(W, H) + sac + '</svg>'), f'{UN} && NOT ISBLANK(_e)'), None,
  "« Combien d'années pour acheter ? » (indicatif) et niveau de vie médian des locataires et des propriétaires.")

W, H = TAILLES['ecarts']
ve = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
      'VAR _l1 = SELECTEDVALUE(Territoires[nom])', 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"']
for nom in ('Niveau de vie D1', 'Niveau de vie médian', 'Niveau de vie D9'):
    m(D_RV, f'{nom} (parent)', B.parent(f'[{nom}]'), B.F_EUR, f"{nom} du territoire parent.")
    if nom != 'Niveau de vie médian':
        m(D_RV, f'{nom} (France)', france(f'[{nom}]'), B.F_EUR, f"{nom} de la France.")
for col, nom in [('d', 'Niveau de vie D1'), ('m', 'Niveau de vie médian'), ('n', 'Niveau de vie D9')]:
    ve += [f'VAR _{col}1 = [{nom}]', f'VAR _{col}2 = IF(_nb = 3, [{nom} (parent)], [{nom} (France)])', f'VAR _{col}3 = [{nom} (France)]']
ve += ['VAR _hi = MAX(50000, CEILING(MAX(MAX(_n1, _n2), _n3) / 10000, 1) * 10000)', 'VAR _lo = 10000']
X0, X1 = 160, W - 40
se = ''
for i in range(1, 4):
    y = 50 + (i - 1) * 70
    col = VERT if i == 1 else (f'⟦IF(_nb = 3, "{GRIS}", "{GRIS_CL}")⟧' if i == 2 else GRIS_CL)
    xf = lambda v: f'{X0} + ({X1} - {X0}) * DIVIDE({v} - _lo, _hi - _lo)'
    se += (f"⟦IF(_nb >= {i} && NOT ISBLANK(_m{i}), "
           + S(texte(150, y + 5, f'⟦_l{i}⟧', 14, i == 1, GRIS, 'end')
               + f"<line x1='⟦{n(xf(f'_d{i}'))}⟧' y1='{y}' x2='⟦{n(xf(f'_n{i}'))}⟧' y2='{y}' stroke='{col}' stroke-width='10' stroke-linecap='round'/>"
               + f"<circle cx='⟦{n(xf(f'_m{i}'))}⟧' cy='{y}' r='8' fill='{GRIS}'/>"
               + (''.join(f"<text x='⟦{n(xf(v))}⟧' y='{y - 14}' font-size='14' font-weight='700' fill='{GRIS}' text-anchor='middle'>⟦{fr(v)}⟧{NNBSP}€</text>"
                          for v in (f'_d{i}', f'_m{i}', f'_n{i}')) if i == 1 else ''))
           + ')⟧')
G1, G2 = 'Choisissez une région, un département ou un EPCI', 'pour le comparer à son parent et à la France.'
se += f"⟦IF(_nb = 1, {S(texte(X0, 136, G1, 13, False, GRIS_TXT) + texte(X0, 156, G2, 13, False, GRIS_TXT))})⟧"   # v7 : France, pas de parent
for k in range(5):
    se += f"⟦\"<text x='\" & {n(f'{X0} + ({X1} - {X0}) * {k} / 4')} & \"' y='258' font-size='14' fill='#8A8C90' text-anchor='middle'>\" & FORMAT((_lo + (_hi - _lo) * {k} / 4) / 1000, \"0\", \"fr-FR\") & \" k€</text>\"⟧"
m(D_IMG, 'Image écarts niveau de vie', uri('\n'.join(ve), S(ouvre(W, H) + se + '</svg>'), f'{UN} && NOT ISBLANK(_m1)'), None,
  "Écarts de niveau de vie : trait de D1 à D9, point à la médiane ; territoire, parent et France.")

# =========================================================================================================== emploi
m(D_EM, 'Couleur année ménages', f'IF(SELECTEDVALUE(Series[annee]) = CALCULATE(MAX(Series[annee]), ALL(Series[annee]), KEEPFILTERS(Series[serie] = "menages")), "{VERT}", "{GRIS_CL}")',
  None, "Couleur des colonnes « Combien de ménages ? » : la dernière année en vert.")
m(D_EM, 'Note population', f'''
VAR _p = [Population]
VAR _a = SUM(Indicateurs[population])
VAR _d = SUM(Indicateurs[population_debut])
VAR _n = VALUE({mil("indicateurs", "population")}) - VALUE({mil("indicateurs", "population_debut")})
VAR _g = (DIVIDE(_a, _d)) ^ (1 / _n) - 1
VAR _gf = {france('(DIVIDE(SUM(Indicateurs[population]), SUM(Indicateurs[population_debut]))) ^ (1 / _n) - 1')}
RETURN IF(NOT ISBLANK(_p), {fr("_p")} & " habitants en " & {mil("indicateurs", "population")} & ", " & IF(_g >= 0, "+", "") & {pct("_g", 2)}
    & " par an depuis " & {mil("indicateurs", "population_debut")} & IF({PAS_FRANCE}, " (" & {ref_txt(signe(PCT2), CROIS_POP, ", ")} & ")") & ".")''',
  None, "Note sous la courbe de population : population et évolution annuelle moyenne.")
m(D_EM, 'Note ménages', f'''
VAR _e = [Évolution des ménages]
VAR _ef = [Évolution des ménages (France)]
RETURN IF(NOT ISBLANK(_e), IF(_e >= 0, "+", "") & {pct("_e")} & " en " & [Années évolution ménages] & " ans"
    & IF({PAS_FRANCE}, " (" & {ref_txt(signe(pct), "[Évolution des ménages]", ", ")} & ")")
    & " ; " & {fr("[Personnes par ménage]", 2)} & " personnes par ménage.")''', None, "Note sous les colonnes « Combien de ménages ? ».")
m(D_EM, 'Note emploi', f'''
VAR _s = [Salariés du privé]
VAR _e = [Évolution des salariés du privé]
VAR _ef = [Évolution des salariés du privé (France)]
RETURN IF(NOT ISBLANK(_s), SELECTEDVALUE(Territoires[nom]) & " : " & {fr100("_s")} & " salariés, " & IF(_e >= 0, "+", "") & {pct("_e")}
    & IF({PAS_FRANCE}, " (" & {ref_txt(signe(pct), "[Évolution des salariés du privé]", ", ")} & ")") & ".")''',
  None, "Note sous la carte de l'emploi salarié privé : territoire, parent et France.")


def barres3(prefixe, mesure, titre, y0, larg=729):
    """Trois barres comparées (territoire, parent, France), gabarit et variables ; larg : largeur de l'image."""
    v = [f'VAR _{prefixe}1 = [{mesure}]', f'VAR _{prefixe}2 = IF(_nb = 3, [{mesure} (parent)], [{mesure} (France)])',
         f'VAR _{prefixe}3 = [{mesure} (France)]', f'VAR _{prefixe}x = MAX(MAX(_{prefixe}1, _{prefixe}2), _{prefixe}3)']
    s = texte(0, y0, titre, 14, True)
    for i in range(1, 4):
        y = y0 + 12 + (i - 1) * 51
        coul = VERT if i == 1 else (f'⟦IF(_nb = 3, "{GRIS}", "{GRIS_CL}")⟧' if i == 2 else GRIS_CL)
        s += (f"⟦IF(_nb >= {i}, "
              + S(texte(0, y + 18, f'⟦_l{i}⟧', 17) + texte(larg, y + 18, f'⟦{pct(f"_{prefixe}{i}", 1)}⟧', 17, True, GRIS, 'end')
                  + f"<rect x='0' y='{y + 26}' width='{larg}' height='13' rx='6.5' fill='#F0F1F2'/>"
                  + f"<rect x='0' y='{y + 26}' width='⟦{n(f'{larg} * DIVIDE(_{prefixe}{i}, _{prefixe}x)')}⟧' height='13' rx='6.5' fill='{coul}'/>")
              + ')⟧')
    return v, s


m(D_EM, 'Part industrie (parent)', B.parent('[Part industrie]'), B.F_PCT1, "Part de l'industrie dans l'emploi privé du territoire parent.")
m(D_EM, 'Part des nouveaux arrivants (parent)', B.parent('[Part des nouveaux arrivants]'), B.F_PCT1, "Part des nouveaux arrivants du territoire parent.")
W, H = TAILLES['industrie']
v3, s3 = barres3('i', 'Part industrie', 'Part de l’industrie dans l’emploi privé', 140, W)
vin = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
       'VAR _l1 = SELECTEDVALUE(Territoires[nom])', 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"',
       'VAR _s = [Salariés industrie]', 'VAR _e = [Évolution des salariés industrie]', 'VAR _ti = [Communes Territoires industrie]'] + v3
tw3 = (W - 14) / 2
sin_ = (f"<rect x='0' y='0' width='{tw3:.1f}' height='108' rx='14' fill='{FOND}'/>" + pastille('briques', 46, 54, 27, VERT, '#FFFFFF', 22)
        + texte(88, 42, f'⟦{fr100("_s")}⟧', 28, True) + texte(88, 66, 'salariés de l’industrie', 17)
        + texte(88, 88, f'⟦IF(_e >= 0, "+", "") & {pct("_e")}⟧ en 10 ans', 14, False, GRIS_NOTE)
        + f"<rect x='{tw3 + 14:.1f}' y='0' width='{tw3:.1f}' height='108' rx='14' fill='{FOND}'/>" + pastille('carte', tw3 + 60, 54, 27, VERT, '#FFFFFF', 22)
        + texte(f'{tw3 + 102:.1f}', 42, f'⟦{fr("_ti")}⟧', 28, True) + texte(f'{tw3 + 102:.1f}', 66, 'communes en Territoires', 17)
        + texte(f'{tw3 + 102:.1f}', 86, 'd’industrie', 17) + s3)
m(D_IMG, 'Image industrie', uri('\n'.join(vin), S(ouvre(W, H) + sin_ + '</svg>'), f'{UN} && NOT ISBLANK(_i1)'), None,
  "« L'industrie » : salariés de l'industrie, communes en Territoires d'industrie, part de l'industrie comparée.")
W, H = TAILLES['arrivants']
v3, s3 = barres3('a', 'Part des nouveaux arrivants', 'Part des habitants arrivés d’une autre commune', 140, W)
var_ = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
        'VAR _l1 = SELECTEDVALUE(Territoires[nom])', 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"'] + v3
sar = (f"<rect x='0' y='0' width='{W}' height='108' rx='14' fill='{FOND}'/>" + pastille('repere', 46, 54, 27, VERT, '#FFFFFF', 22)
       + texte(88, 42, f'⟦{pct("_a1", 1)}⟧', 28, True) + texte(88, 66, 'des habitants vivaient dans une autre commune un an avant', 17)
       + texte(88, 88, 'recensement ⟦' + mil('indicateurs', 'arrivants') + '⟧', 14, False, GRIS_NOTE) + s3)
m(D_IMG, 'Image arrivants', uri('\n'.join(var_), S(ouvre(W, H) + sar + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
  "« Les nouveaux arrivants » : part des habitants arrivés d'une autre commune, comparée au parent et à la France.")

# =========================================================================================================== climat
m(D_CL, 'Note DPE', f'''
VAR _p = [Part des DPE F ou G]
VAR _f = [Part des DPE F ou G (France)]
RETURN IF(NOT ISBLANK(_p), {pct("_p", 1)} & " de logements F ou G" & IF({PAS_FRANCE}, " (France " & {pct("_f", 1)} & ")")
    & ". Les DPE ne couvrent pas tout le parc : lecture en tendance.")''', None, "Note sous les étiquettes énergie.")
W, H = TAILLES['catastrophes']
vca = ['VAR _s = SUM(Indicateurs[catnat_secheresse]) + 0', 'VAR _i = SUM(Indicateurs[catnat_inondation]) + 0',
       'VAR _t = SUM(Indicateurs[catnat_total]) + 0', 'VAR _a = _t - _s - _i']
tw4 = (W - 28) / 3
sca = ''
for j, (ico, var, lib) in enumerate([('soleil', '_s', 'sécheresse'), ('goutte', '_i', 'inondation'), ('info', '_a', 'autres')]):
    x = j * (tw4 + 14)
    sca += (f"<rect x='{x:.1f}' y='0' width='{tw4:.1f}' height='{H}' rx='14' fill='{FOND}'/>" + pastille(ico, x + 46, H / 2, 27, VERT, '#FFFFFF', 22)
            + texte(f'{x + 88:.1f}', H / 2 - 4, f'⟦{fr(var)}⟧', 28, True) + texte(f'{x + 88:.1f}', H / 2 + 22, lib, 17))
m(D_IMG, 'Image catastrophes', uri('\n'.join(vca), S(ouvre(W, H) + sca + '</svg>'), UN), None,
  "Catastrophes naturelles reconnues sur dix ans : sécheresse, inondation, autres.")
m(D_CL, 'Note catastrophes', f'VAR _t = SUM(Indicateurs[catnat_total])\nRETURN IF({UN}, {fr("_t + 0")} & " reconnaissances au total (arrêtés CatNat).")', None,
  "Note sous les catastrophes naturelles.")
W, H = TAILLES['littoral']
vli = ['VAR _c = [Communes trait de côte] + 0', 'VAR _z = [Zone climatique principale]']
tw5 = (W - 14) / 2
sli = (f"<rect x='0' y='0' width='{tw5:.1f}' height='{H}' rx='14' fill='{FOND}'/>" + pastille('vague', 46, H / 2, 27, VERT, '#FFFFFF', 22)
       + texte(88, H / 2 - 16, '⟦_c⟧', 28, True) + texte(88, H / 2 + 10, 'communes face au recul', 17) + texte(88, H / 2 + 30, 'du trait de côte', 17)
       + f"<rect x='{tw5 + 14:.1f}' y='0' width='{tw5:.1f}' height='{H}' rx='14' fill='{FOND}'/>" + pastille('thermo', tw5 + 60, H / 2, 27, VERT, '#FFFFFF', 22)
       + texte(f'{tw5 + 102:.1f}', H / 2 - 4, '⟦_z⟧', 28, True) + texte(f'{tw5 + 102:.1f}', H / 2 + 22, 'zone climatique RE2020', 17))
m(D_IMG, 'Image littoral', uri('\n'.join(vli), S(ouvre(W, H) + sli + '</svg>'), UN), None,
  "« Littoral et réglementation » : communes face au recul du trait de côte et zone climatique RE2020.")
