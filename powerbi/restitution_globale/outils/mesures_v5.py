# -*- coding: utf-8 -*-
"""Mesures de la restitution v5 (2 décembre 2026, prompt_claude_code_v5_analyse.md) : relier le besoin aux revenus, aux prix
et à la production actuelle.

Remplace des mesures de mesures.py et mesures_v4.py (remplacer : même nom, même place) et en ajoute. Importé à la fin de
mesures_v4.py. Chaque hypothèse chiffrée est dans la table Parametres (PARAMETRES_V5), pour que la direction puisse la changer.

Lot A1 (produits) : le besoin est réparti par composante (besoins_periode) :
- mal-logement : 100 % social, compté en PLAI ;
- résidences secondaires : libre et haut de gamme, selon la part locale des ménages solvables ;
- croissance des ménages + fluidité + renouvellement − vacants remis : selon la distribution locale des niveaux de vie
  (Filosofi : D1, médiane, D9 ; log-normale par morceaux), coupée par des seuils calés sur la France (ANCOLS : 25 % des
  ménages sous le plafond PLAI, 54 % sous PLUS, 70 % sous PLS) et par le seuil de solvabilité d'un 70 m² neuf."""
import csv
import gzip
from pathlib import Path

import mesures as B
import mesures_v4 as V
from svg_dax import (S, uri, n, fr, fr10, fr100, pct, ouvre, picto, pastille, texte, VERT, GRIS, FOND, PALE, GRIS_CL, GRIS_TXT,
                     GRIS_NOTE, ROSE, JAUNE, VERT_FONCE, VERT_MOYEN, NNBSP)

UN, france, mil = B.UN, B.france, B.mil
F_VOL, F_PCT = B.F_VOL, B.F_PCT
para, sur, par, AVEC_PARENT, PAS_FRANCE, nom_parent = V.para, V.sur, V.par, V.AVEC_PARENT, V.PAS_FRANCE, V.nom_parent
D_SY, D_AU, D_DE, D_OU, D_PQ, D_LG, D_RV, D_CL, D_IMG = V.D_SY, V.D_AU, V.D_DE, V.D_OU, V.D_PQ, V.D_LG, V.D_RV, V.D_CL, V.D_IMG
D_V5 = '1 En synthèse\\Calculs v5'
GRIS_FONCE = GRIS

# colonnes publiées (les mesures qui attendent une source du lot B ne s'écrivent que si la colonne existe)
DONNEES = B.DONNEES
with gzip.open(DONNEES / 'indicateurs.csv.gz', 'rt', encoding='utf-8') as _f:
    COLS_IND = set(next(csv.reader(_f, delimiter=';')))


def remplacer(dossier, nom, expr, fmt=None, desc=''):
    """Remplace une mesure existante (même nom) ou l'ajoute."""
    for i, t in enumerate(B.MESURES):
        if t[1] == nom:
            B.MESURES[i] = (dossier, nom, expr.strip(), fmt, desc)
            return
    B.MESURES.append((dossier, nom, expr.strip(), fmt, desc))


m = remplacer

PARAMETRES_V5 = [
    ('part_menages_sous_plai', 'Part des ménages sous le plafond PLAI en France (ANCOLS, Panorama du logement social) : calage', 0.25),
    ('part_menages_sous_plus', 'Part des ménages sous le plafond PLUS en France (ANCOLS) : calage', 0.54),
    ('part_menages_sous_pls', 'Part des ménages sous le plafond PLS en France (ANCOLS) : calage', 0.70),
    ('multiplicateur_idf', 'Île-de-France : seuils multipliés par le rapport des plafonds Île-de-France / autres régions', 1.15),
    ('coef_neuf_ancien', 'Prix du neuf / prix de l’ancien (appartements DVF), là où l’ECLN manque (DOM)', 1.25),
    ('frais_acquisition', 'Frais d’acquisition dans le neuf, part du prix', 0.025),
    ('apport', 'Apport personnel, part du coût', 0.10),
    ('taux_credit', 'Taux du crédit immobilier, annuel', 0.033),
    ('duree_credit', 'Durée du crédit, en années', 25),
    ('taux_effort', 'Taux d’effort maximal', 0.35),
    ('uc_acheteur', 'Unités de consommation d’un ménage acheteur', 1.6),
    ('multiple_haut_de_gamme', 'Haut de gamme : au-dessus de N fois le seuil d’entrée du libre', 2),
    ('uc_par_personne_sup', 'Unités de consommation par personne au-delà de la première (moyenne adultes 0,5 et enfants 0,3)', 0.4),
    ('part_t1t2_mal_logement', 'Part de T1-T2 dans le besoin lié au mal-logement', 0.7),
    ('part_collectif_t1t2', 'Part de collectif dans les T1-T2', 1),
    ('part_seuls_menages_sup', 'Part des personnes seules dans les ménages supplémentaires (SDES 2020-2050), sans recensement 2012', 0.95),
    ('rythme_long_debut', 'Rythme de construction de long terme : première année', 2013),
    ('rythme_long_fin', 'Rythme de construction de long terme : dernière année', 2022),
    ('multiple_vacants_rehabiliter', 'Réhabiliter d’abord : vacants de longue durée au moins N fois le besoin annuel', 5),
    ('seuil_argiles_forte', 'Argiles : part de la surface en exposition forte à partir de laquelle « Collectif ou maisons ? » le signale', 0.2),
]
V.PARAMETRES.extend(PARAMETRES_V5)
# unités d'affichage de la page Paramètres (generer_pbip.py : colonne « Valeur affichée »)
B.UNITES_PARAMETRES = {
    'plafond_plai': '€', 'plafond_plus': '€', 'plafond_pls': '€', 'plafond_psla_b1': '€', 'prix_psla_abis': '€/m²', 'prix_psla_a': '€/m²',
    'prix_psla_b1': '€/m²', 'prix_psla_b2': '€/m²', 'prix_psla_c': '€/m²', 'seuil_presque_couvert': '%', 'part_menages_sous_plai': '%',
    'part_menages_sous_plus': '%', 'part_menages_sous_pls': '%', 'frais_acquisition': '%', 'apport': '%', 'taux_credit': '%',
    'duree_credit': 'ans', 'taux_effort': '%', 'part_t1t2_mal_logement': '%', 'part_collectif_t1t2': '%', 'part_seuls_menages_sup': '%',
    'rythme_long_debut': 'année', 'rythme_long_fin': 'année', 'seuil_argiles_forte': '%'}

# ------------------------------------------------------------------------------------------------------ briques DAX
PER = 'VAR _per = [Période choisie]'
# filtre du scénario du SDES (lot B : colonne « scenario » de besoins_periode) ; vide tant que la colonne n'existe pas
SCEN = B.SCEN


def comp(col):
    """Composante du besoin de la période choisie (après PER)."""
    return f'CALCULATE(SUM(Besoins_periode[{col}]), KEEPFILTERS(Besoins_periode[periode] = _per){SCEN})'


def _sigma(id_var, col):
    """σ de la distribution d'un autre territoire (identifiant DAX), vide si D1 ou D9 manque."""
    num, den = ('niveau_vie_median', col) if col == 'niveau_vie_d1' else (col, 'niveau_vie_median')
    return (f'CALCULATE(VAR _a = SUM(Indicateurs[{num}]) VAR _z = SUM(Indicateurs[{den}]) RETURN IF(_a > 0 && _z > 0, LN(_a / _z) / 1.2816), '
            f'REMOVEFILTERS(Territoires), TREATAS({{{id_var}}}, Territoires[id]))')


def _sur_id(id_var, expr):
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{{id_var}}}, Territoires[id]))'


# lot B3 : prix du neuf de l'ECLN quand la colonne existe
ECLN = 'ecln_prix_m2_collectif' in COLS_IND
if ECLN:
    PRIX_NEUF = f'''VAR _eT = SUM(Indicateurs[ecln_prix_m2_collectif])
VAR _eD = {_sur_id("_idD", "SUM(Indicateurs[ecln_prix_m2_collectif])")}
VAR _dD = {_sur_id("_idD", "SUM(Indicateurs[prix_m2_appartement])")}
VAR _pxN = SWITCH(TRUE(), _eT > 0, _eT, _eD > 0 && _dD > 0 && _pxL > 0, _pxL * _eD / _dD, _eD > 0, _eD, _px * {para("coef_neuf_ancien")})'''
else:
    PRIX_NEUF = f'VAR _pxN = _px * {para("coef_neuf_ancien")}'

# seuils de niveau de vie (France calée sur l'ANCOLS), distribution locale, seuil de solvabilité d'un 70 m² neuf
REV = f'''VAR _idT = SELECTEDVALUE(Territoires[id])
VAR _idR = SELECTEDVALUE(Territoires[id_region])
VAR _idD = SELECTEDVALUE(Territoires[id_departement])
VAR _mult = IF(_idT = "REG-11" || _idR = "REG-11", {para("multiplicateur_idf")}, 1)
VAR _medF = {france("SUM(Indicateurs[niveau_vie_median])")}
VAR _s1F = LN(_medF / {france("SUM(Indicateurs[niveau_vie_d1])")}) / 1.2816
VAR _s9F = LN({france("SUM(Indicateurs[niveau_vie_d9])")} / _medF) / 1.2816
VAR _zA = NORM.S.INV({para("part_menages_sous_plai")})
VAR _zU = NORM.S.INV({para("part_menages_sous_plus")})
VAR _zS = NORM.S.INV({para("part_menages_sous_pls")})
VAR _tA = _medF * EXP(IF(_zA < 0, _s1F, _s9F) * _zA) * _mult
VAR _tU = _medF * EXP(IF(_zU < 0, _s1F, _s9F) * _zU) * _mult
VAR _tS = _medF * EXP(IF(_zS < 0, _s1F, _s9F) * _zS) * _mult
VAR _med = SUM(Indicateurs[niveau_vie_median])
VAR _d1 = SUM(Indicateurs[niveau_vie_d1])
VAR _d9 = SUM(Indicateurs[niveau_vie_d9])
VAR _s1 = COALESCE(IF(_d1 > 0 && _med > 0, LN(_med / _d1) / 1.2816), {_sigma("_idD", "niveau_vie_d1")}, {_sigma("_idR", "niveau_vie_d1")}, _s1F)
VAR _s9 = COALESCE(IF(_d9 > 0 && _med > 0, LN(_d9 / _med) / 1.2816), {_sigma("_idD", "niveau_vie_d9")}, {_sigma("_idR", "niveau_vie_d9")}, _s9F)
VAR _pxL = SUM(Indicateurs[prix_m2_appartement])
VAR _px = COALESCE(IF(_pxL > 0, _pxL), {_sur_id("_idD", "SUM(Indicateurs[prix_m2_appartement])")},
    {_sur_id("_idR", "SUM(Indicateurs[prix_m2_appartement])")}, {france("SUM(Indicateurs[prix_m2_appartement])")})
{PRIX_NEUF}
VAR _cout = _pxN * [Surface de référence] * (1 + {para("frais_acquisition")})
VAR _ti = {para("taux_credit")} / 12
VAR _mens = _cout * (1 - {para("apport")}) * _ti / (1 - POWER(1 + _ti, -12 * {para("duree_credit")}))
VAR _revN = _mens * 12 / {para("taux_effort")}
VAR _S = _revN / {para("uc_acheteur")}
VAR _Sx = MAX(_S, _tS)
VAR _H = {para("multiple_haut_de_gamme")} * _Sx'''


def cum(t):
    """Part des ménages sous un niveau de vie (après REV)."""
    return f'IF(_med > 0 && {t} > 0, NORM.S.DIST(LN({t} / _med) / IF({t} < _med, _s1, _s9), TRUE))'


CUMS = (f'VAR _cA = {cum("_tA")}\nVAR _cU = {cum("_tU")}\nVAR _cS = {cum("_tS")}\nVAR _cX = {cum("_Sx")}\nVAR _cH = {cum("_H")}\n'
        f'VAR _cN = {cum("_S")}')
OK_REV = f'{UN} && _med > 0'

# =========================================================================================== A1. produits par composante
PRODUITS_CALC = f'''{REV}
{CUMS}
{PER}
VAR _ml = {comp("mal_logement")}
VAR _rs = {comp("residences_secondaires")}
VAR _re = {comp("menages")} + {comp("fluidite")} + {comp("renouvellement")} - {comp("vacants_mobilises")}
VAR _b = _ml + _rs + _re
VAR _sol = 1 - _cX
VAR _q1 = _re * _cU + _ml
VAR _qA = _re * _cA + _ml
VAR _q2 = _re * (_cS - _cU)
VAR _q3 = _re * (_cX - _cS)
VAR _q4 = _re * (_cH - _cX) + _rs * DIVIDE(_cH - _cX, _sol)
VAR _q5 = _re * (1 - _cH) + _rs * DIVIDE(1 - _cH, _sol)
VAR _k = DIVIDE(_b, MAX(_q1, 0) + MAX(_q2, 0) + MAX(_q3, 0) + MAX(_q4, 0) + MAX(_q5, 0))'''
NOMS_PROD = ['social', 'intermédiaire', 'accession aidée', 'libre', 'haut de gamme']
for k in range(1, 6):
    m(D_V5, f'_Produit {k} (brut)', f'{PRODUITS_CALC}\nRETURN IF({OK_REV} && _b > 0, MAX(_q{k}, 0) * _k)', F_VOL,
      f"Besoin par an en {NOMS_PROD[k - 1]}, non arrondi : composantes du besoin réparties selon les revenus (voir Méthode).")
m(D_V5, '_Produit PLAI (brut)', f'{PRODUITS_CALC}\nRETURN IF({OK_REV} && _b > 0, MIN(MAX(_qA, 0), MAX(_q1, 0)) * _k)', F_VOL,
  "Besoin par an en PLAI (dans le social), non arrondi : mal-logement et ménages sous le seuil PLAI.")
for k, (prod, *_r) in enumerate(V.PRODUITS, 1):
    m(D_SY, f'Part produit {k}', f'DIVIDE([_Produit {k} (brut)], [_Besoin brut])', F_PCT,
      f"{prod} : part du besoin par an (composantes du besoin réparties selon les revenus et la solvabilité, voir Méthode).")
    m(D_SY, f'Besoin produit {k}', f'VAR _v = [_Produit {k} (brut)]\nRETURN IF(NOT ISBLANK(_v), ROUND(_v, -1))', F_VOL,
      f"Besoin par an en {prod.lower()}, arrondi à la dizaine.")
m(D_SY, 'Besoin PLAI', 'VAR _v = [_Produit PLAI (brut)]\nRETURN IF(NOT ISBLANK(_v), ROUND(_v, -1))', F_VOL,
  "Besoin par an en PLAI (compris dans le social), arrondi à la dizaine.")

# parts de ménages et solvabilité (pages Revenus et Solvabilité)
for nom, ret, fmt, desc in [
        ('Part des ménages sous PLAI', '_cA', F_PCT, "Part des ménages sous le seuil PLAI (niveau de vie calé sur l'ANCOLS)."),
        ('Part des ménages sous PLUS', '_cU', F_PCT, "Part des ménages sous le seuil PLUS (social)."),
        ('Part des ménages sous PLS', '_cS', F_PCT, "Part des ménages sous le seuil PLS (social et intermédiaire)."),
        ('Part des ménages pouvant acheter', '1 - _cN', F_PCT,
         "Part des ménages dont le revenu permet d'acheter un 70 m² neuf (apport, crédit et taux d'effort de la table Parametres)."),
        ('Seuil PLAI (niveau de vie)', '_tA', B.F_EUR, "Niveau de vie annuel sous lequel un ménage est compté sous le plafond PLAI."),
        ('Seuil PLUS (niveau de vie)', '_tU', B.F_EUR, "Niveau de vie annuel sous lequel un ménage est compté sous le plafond PLUS."),
        ('Seuil PLS (niveau de vie)', '_tS', B.F_EUR, "Niveau de vie annuel sous lequel un ménage est compté sous le plafond PLS."),
        ('Prix d’un 70 m² neuf', '_cout', B.F_EUR, "Prix d'un appartement neuf de 70 m², frais d'acquisition compris : prix moyen du neuf (ECLN) au "
                                                "département et au-dessus, prix DVF local × rapport neuf / ancien du département à l'EPCI et à la "
                                                "zone d'emploi, DVF × coefficient neuf / ancien sans ECLN (DOM)."),
        ('Revenu nécessaire pour acheter', '_revN', B.F_EUR, "Revenu annuel du ménage nécessaire pour acheter un 70 m² neuf."),
        ('Niveau de vie nécessaire pour acheter', '_S', B.F_EUR, "Revenu nécessaire divisé par les unités de consommation d'un ménage acheteur."),
        ('Accession aidée utile', 'IF(_S > _tS, 1, 0)', B.F_ENT,
         "1 si le seuil de solvabilité dépasse le seuil PLS (des ménages au-dessus du PLS ne peuvent pas acheter : accession aidée), sinon 0.")]:
    garde = OK_REV if nom.startswith('Part') or nom.startswith('Accession') else UN
    m(D_V5 if nom.startswith('Seuil') or nom.startswith('Niveau') else D_RV, nom, f'{REV}\n{CUMS}\nRETURN IF({garde}, {ret})', fmt, desc)
m(D_RV, 'Revenu médian des ménages', f'''
VAR _med = SUM(Indicateurs[niveau_vie_median])
VAR _t = DIVIDE(SUM(Indicateurs[population_menages]), SUM(Indicateurs[menages]))
RETURN IF({UN} && _med > 0 && _t > 0, _med * (1 + {para("uc_par_personne_sup")} * (_t - 1)))''', B.F_EUR,
  "Revenu disponible médian des ménages : niveau de vie médian × unités de consommation moyennes, estimées depuis la taille moyenne "
  "des ménages (1 + 0,4 par personne au-delà de la première, paramètre).")

# image « Quels produits ? » : anneau et légende, avec le PLAI et le libellé de l'intermédiaire selon le zonage
W, H = V.TAILLES['produits']
cx, cy, r = 95, 105, 76
vars_p = ['VAR _b = [_Besoin brut]'] + [f'VAR _p{k} = [Part produit {k}]' for k in range(1, 6)] + [f'VAR _v{k} = [Besoin produit {k}]' for k in range(1, 6)]
vars_p += ['VAR _tot = _p1 + _p2 + _p3 + _p4 + _p5', 'VAR _plai = [Besoin PLAI]',
           'VAR _lli = SUM(Indicateurs[communes_abis]) + SUM(Indicateurs[communes_a]) + SUM(Indicateurs[communes_b1]) > 0',
           'VAR _acc = [Accession aidée utile]',
           # lot B8 : PTZ neufs émis (dernière année publiée), communes publiées seulement
           ('VAR _ptz = SUM(Indicateurs[ptz_neuf])' if 'ptz_neuf' in COLS_IND else 'VAR _ptz = BLANK()'),
           f'VAR _mptz = {mil("indicateurs", "ptz_neuf")}' if 'ptz_neuf' in COLS_IND else 'VAR _mptz = ""']
cum_ = '0'
arcs = ''
for k in range(1, 6):
    vars_p.append(f'VAR _a{k}0 = -PI() / 2 + 2 * PI() * DIVIDE({cum_}, _tot)')
    cum_ = f'{cum_} + _p{k}'
    vars_p.append(f'VAR _a{k}1 = -PI() / 2 + 2 * PI() * DIVIDE({cum_}, _tot) - 0.012')
    coul = V.PRODUITS[k - 1][3]
    arcs += (f"⟦IF(_p{k} > 0.002, \"<path d='M\" & {n(f'{cx} + {r} * COS(_a{k}0)')} & \",\" & {n(f'{cy} + {r} * SIN(_a{k}0)')}"
             f" & \" A{r},{r} 0 \" & IF(_a{k}1 - _a{k}0 > PI(), 1, 0) & \" 1 \" & {n(f'{cx} + {r} * COS(_a{k}1)')} & \",\" & "
             f"{n(f'{cy} + {r} * SIN(_a{k}1)')} & \"' fill='none' stroke='{coul}' stroke-width='38'/>\")⟧")
DETS = {1: f'PLAI, PLUS · dont ⟦{fr10("_plai")}⟧ PLAI', 2: '⟦IF(_lli, "PLS, LLI", "PLS (pas de LLI ici)")⟧',
        3: '⟦IF(_acc = 1, "PSLA, BRS", "sans objet ici") & IF(_ptz > 0, " · " & ' + fr10('_ptz') + ' & " PTZ neufs (" & _mptz & ")", '
           'IF(_acc = 1, ", PTZ", " (voir Méthode)"))⟧'}
leg, y = '', 22
for k, (prod, _d, _c, coul) in enumerate(V.PRODUITS, 1):
    val = f'⟦{fr10(f"_v{k}")}⟧' if k != 3 else f'⟦IF(_acc = 1, {fr10("_v3")}, "—")⟧'
    leg += f"<circle cx='219' cy='{y - 5}' r='7' fill='{coul}'/>" + texte(234, y, prod) + texte(W - 2, y, val, 17, True, GRIS, 'end')
    if k in DETS:
        leg += texte(234, y + 18, DETS[k], 13, False, GRIS_TXT)
    y += 40 if k in DETS else 28
m(D_IMG, 'Image produits', uri('\n'.join(vars_p), S(
    ouvre(W, H) + arcs + texte(cx, cy + 6, f'⟦{fr10("_b")}⟧', 28, True, GRIS, 'middle')
    + texte(cx, cy + 28, 'logements / an', 14, False, GRIS, 'middle') + leg + '</svg>'), 'NOT ISBLANK(_b) && _tot > 0'), None,
  "Image « Quels produits ? » : anneau du besoin par produit et légende (volumes par an ; PLAI compris dans le social ; « PLS » seul "
  "hors zones Abis, A et B1 ; accession aidée sans objet si un ménage au-dessus du plafond PLS peut déjà acheter un 70 m² neuf).")

# ============================================================================== A2. besoin face à la production actuelle
m(D_SY, 'Phrase produits', f'''
VAR _v = SUM(Indicateurs[logements_sociaux_mis_en_service])
VAR _s = [_Produit 1 (brut)]
VAR _e = _s - _v
RETURN IF({UN} && NOT ISBLANK(_v) && NOT ISBLANK(_s),
    "On livre " & {fr10("_v")} & " logements sociaux par an (" & {mil("indicateurs", "logements_sociaux_mis_en_service")}
    & ") pour un besoin de " & {fr10("_s")} & IF(_e > 0, " : il en manque " & {fr10("_e")} & " par an.", " : le besoin social est couvert."))''',
  None, "Phrase sous « Quels produits ? » : logements sociaux mis en service (RPLS) face au besoin en logements sociaux.")
MEC = '(SUM(Indicateurs[commences_maisons_3ans]) / 3)'
MEC_C = '(SUM(Indicateurs[commences_collectif_3ans]) / 3)'
m(D_SY, 'Mises en chantier de maisons par an', f'IF({UN}, {MEC})', F_VOL, "Maisons mises en chantier par an, moyenne 2022-2024.")
m(D_SY, 'Mises en chantier en collectif par an', f'IF({UN}, {MEC_C})', F_VOL, "Logements collectifs mis en chantier par an, moyenne 2022-2024.")
m(D_SY, 'Phrase forme', f'''
VAR _mm = {MEC}
VAR _mc = {MEC_C}
VAR _bm = [Besoin maisons]
VAR _bc = [Besoin collectif]
RETURN IF({UN} && NOT ISBLANK(_bm) && _mm + _mc > 0,
    "On commence " & {fr10("_mm")} & " maisons par an (" & {mil("indicateurs", "commences_maisons_3ans")} & ") pour un besoin de "
    & {fr10("_bm")} & ", et " & {fr10("_mc")} & " logements collectifs pour " & {fr10("_bc")} & ".")''', None,
  "Phrase sous « Collectif ou maisons ? » : mises en chantier par an 2022-2024 de chaque forme, face au besoin de cette forme.")

# ======================================================================================== A3. taille et forme du besoin
TAILLE_COLS = [('menages_1_personne',), ('menages_2_personnes',), ('menages_3_personnes', 'menages_4_personnes'),
               ('menages_5_personnes', 'menages_6_personnes_plus')]
RP2012_TAILLE = all(('menages_debut_' + c[len('menages_'):]) in COLS_IND for cs in TAILLE_COLS for c in cs)


def _act(k):
    return V.somme_ind(TAILLE_COLS[k - 1])


def _act12(k):
    return ' + '.join(f'SUM(Indicateurs[menages_debut_{c[len("menages_"):]}])' for c in TAILLE_COLS[k - 1])


if RP2012_TAILLE:
    # lot B : ménages supplémentaires 2012-2023 par taille ; tranches en baisse mises à 0, puis renormalisées
    SUP = '\n'.join(f'VAR _d{k} = MAX(({_act(k)}) - ({_act12(k)}), 0)' for k in range(1, 5)) + '\nVAR _dt = _d1 + _d2 + _d3 + _d4\n' + \
        '\n'.join(f'VAR _u{k} = IF(_dt > 0, _d{k} / _dt, {"_ps" if k == 1 else ("1 - _ps" if k == 2 else "0")})' for k in range(1, 5))
else:
    SUP = 'VAR _u1 = _ps\nVAR _u2 = 1 - _ps\nVAR _u3 = 0\nVAR _u4 = 0'
TAILLES_CALC = f'''{PER}
VAR _cr = {comp("menages")}
VAR _ml = {comp("mal_logement")}
VAR _au = {comp("fluidite")} + {comp("renouvellement")} + {comp("residences_secondaires")} - {comp("vacants_mobilises")}
VAR _b = _cr + _ml + _au
''' + '\n'.join(f'VAR _a{k} = {_act(k)}' for k in range(1, 5)) + f'''
VAR _at = _a1 + _a2 + _a3 + _a4
VAR _r234 = _a2 + _a3 + _a4
VAR _ps = {para("part_seuls_menages_sup")}
VAR _pm = {para("part_t1t2_mal_logement")}
{SUP}
VAR _v1 = _cr * _u1 + _au * DIVIDE(_a1, _at) + _ml * _pm
VAR _v2 = _cr * _u2 + _au * DIVIDE(_a2, _at) + _ml * (1 - _pm) * DIVIDE(_a2, _r234)
VAR _v3 = _cr * _u3 + _au * DIVIDE(_a3, _at) + _ml * (1 - _pm) * DIVIDE(_a3, _r234)
VAR _v4 = _cr * _u4 + _au * DIVIDE(_a4, _at) + _ml * (1 - _pm) * DIVIDE(_a4, _r234)
VAR _k = DIVIDE(_b, MAX(_v1, 0) + MAX(_v2, 0) + MAX(_v3, 0) + MAX(_v4, 0))'''
for k, (t, mn, _c) in enumerate(V.TAILLES_LOG, 1):
    m(D_V5, f'_Taille {k} (brut)', f'{TAILLES_CALC}\nRETURN IF({UN} && _b > 0 && _at > 0, MAX(_v{k}, 0) * _k)', F_VOL,
      f"Besoin par an en {t}, non arrondi (ménages supplémentaires, ménages actuels et mal-logement, voir Méthode).")
m(D_SY, 'Besoin par taille', '''
VAR _o = SELECTEDVALUE(Tailles[Ordre])
VAR _v = SWITCH(_o, 1, [_Taille 1 (brut)], 2, [_Taille 2 (brut)], 3, [_Taille 3 (brut)], 4, [_Taille 4 (brut)])
RETURN IF(NOT ISBLANK(_v), ROUND(_v, -1))''', F_VOL,
  "Besoin par an par taille de logement : croissance des ménages selon la taille des ménages supplémentaires, fluidité, "
  "renouvellement, résidences secondaires et vacants selon les ménages actuels, mal-logement surtout en T1-T2 (paramètre).")
m(D_V5, 'Part T1-T2 (besoin)', 'DIVIDE([_Taille 1 (brut)], [_Besoin brut])', F_PCT, "Part des T1-T2 dans le besoin par an.")
m(D_V5, '_Part maisons propre', f'''
VAR _p = {V.PART_MAISONS_MEC}
VAR _s = [Part T1-T2 (besoin)]
RETURN IF(NOT ISBLANK(_p) && NOT ISBLANK(_s), _s * (1 - {para("part_collectif_t1t2")}) + (1 - _s) * _p)''', F_PCT,
  "Part de maisons du besoin du territoire, avec ses propres mises en chantier : T1-T2 en collectif (paramètre), T3 et plus "
  "selon la part de maisons dans les mises en chantier 2022-2024.")
m(D_SY, 'Part maisons (besoin)', f'''
{V.CHOIX}
VAR _epci = ADDCOLUMNS(
    FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {V.perimetre()}),
    "@p", VAR _i = Carte_territoires[id] RETURN {sur('_i', '[_Part maisons propre]')})
VAR _ok = ADDCOLUMNS(FILTER(_epci, NOT ISBLANK([@p])), "@b", VAR _i = Carte_territoires[id] RETURN {sur('_i', '[_Besoin brut]')})
RETURN IF({UN}, IF(_niv IN {{"France", "Région"}} || (_niv = "Département" && _propres > 1),
    DIVIDE(SUMX(_ok, [@b] * [@p]), SUMX(FILTER(_ok, NOT ISBLANK([@b])), [@b])), [_Part maisons propre]))''', F_PCT,
  "Part de maisons dans le besoin : T1-T2 en collectif, T3 et plus selon la part de maisons dans les mises en chantier 2022-2024 de "
  "l'EPCI ; au-dessus de l'EPCI, moyenne des EPCI pondérée par leur besoin (zone d'emploi, département sans EPCI propre ou avec un "
  "seul : ses propres mises en chantier).")

# ======================================================================================= A4. publics sans double compte
AGE_COLS = [('menages_age_15_24', 'menages_age_25_39'), ('menages_age_40_54', 'menages_age_55_64'), ('menages_age_65_79',),
            ('menages_age_80_plus',)]
PUBLICS_V5 = [('horloge', 'Ménages de moins de 40 ans'), ('menages', 'Ménages de 40 à 64 ans'), ('maison', 'Ménages de 65 à 79 ans'),
              ('personne', 'Ménages de 80 ans et plus'), ('info', 'Ménages sans logement autonome')]
RP2012_AGE = all(('menages_debut_' + c[len('menages_'):]) in COLS_IND for cs in AGE_COLS for c in cs)
if RP2012_AGE:
    AGE_PART = ('\n'.join(f'VAR _g{k} = MAX(({V.somme_ind(cs)}) - ('
                          + ' + '.join(f'SUM(Indicateurs[menages_debut_{c[len("menages_"):]}])' for c in cs) + '), 0)'
                          for k, cs in enumerate(AGE_COLS, 1)))
else:
    AGE_PART = '\n'.join(f'VAR _g{k} = {V.somme_ind(cs)}' for k, cs in enumerate(AGE_COLS, 1))
PUBLICS_CALC = f'''{PER}
VAR _b = [_Besoin brut]
VAR _ml = MIN(MAX({comp("mal_logement")}, 0), MAX(_b, 0))
VAR _r = MAX(_b - _ml, 0)
{AGE_PART}
VAR _gt = _g1 + _g2 + _g3 + _g4'''
for k in range(1, 6):
    ret = '_ml' if k == 5 else f'_r * DIVIDE(_g{k}, _gt)'
    m(D_V5, f'_Public {k} (brut)', f'{PUBLICS_CALC}\nRETURN IF({UN} && _b > 0 && _gt > 0, {ret})', F_VOL,
      f"Besoin par an pour le public « {PUBLICS_V5[k - 1][1]} », non arrondi (groupes qui s'excluent : la somme est le besoin).")
W, H = V.TAILLES['publics']
lignes = ''
for i, (ico, lib) in enumerate(PUBLICS_V5):
    y0 = 1 + i * 41
    lignes += (pastille(ico, 16, y0 + 19, 15, VERT if i < 4 else '#FFFFFF', PALE if i < 4 else GRIS, 14) + texte(40, y0 + 25, lib, 16)
               + texte(W - 2, y0 + 26, f'⟦{fr10(f"_p{i + 1}")}⟧', 20, True, GRIS, 'end')
               + f"<line x1='0' y1='{y0 + 39}' x2='{W}' y2='{y0 + 39}' stroke='#EEEFF0' stroke-width='1'/>")
m(D_IMG, 'Image publics', uri('\n'.join(f'VAR _p{k} = [_Public {k} (brut)]' for k in range(1, 6)), S(ouvre(W, H) + lignes + '</svg>'),
                              f'{UN} && NOT ISBLANK(_p1)'), None,
  "Image « Pour quels publics ? » : besoin par an hors mal-logement réparti selon l'âge de la personne de référence des ménages "
  + ("supplémentaires 2012-2023" if RP2012_AGE else "actuels (indicatif, en attendant le recensement 2012)")
  + ", et ménages sans logement autonome (mal-logement). Les groupes s'excluent : leur somme est le besoin.")

# ========================================================================================== A5. deux rythmes de construction
m(D_AU, 'Rythme 2013-2022 (brut)', f'''
VAR _d = {para("rythme_long_debut")}
VAR _f = {para("rythme_long_fin")}
VAR _v = CALCULATE(SUM(Series[valeur]), KEEPFILTERS(Series[serie] = "commences"), KEEPFILTERS(Series[annee] >= _d && Series[annee] <= _f))
VAR _n = CALCULATE(DISTINCTCOUNT(Series[annee]), KEEPFILTERS(Series[serie] = "commences"), KEEPFILTERS(Series[annee] >= _d && Series[annee] <= _f))
RETURN IF({UN} && _n > 0, DIVIDE(_v, _n))''', F_VOL,
  "Mises en chantier par an, moyenne 2013-2022 (années du paramètre), non arrondie : rythme de long terme, hors années de crise.")
m(D_AU, 'Rythme 2013-2022 par an', 'VAR _v = [Rythme 2013-2022 (brut)]\nRETURN IF(NOT ISBLANK(_v), ROUND(_v, [Arrondi besoins]))', F_VOL,
  "Mises en chantier par an, moyenne 2013-2022, arrondies.")
m(D_AU, 'Rythme 2013-2022 (ligne)', '[Rythme 2013-2022 par an]', F_VOL,
  "Ligne en pointillés gris clair du rythme 2013-2022.")
m(D_AU, 'Couverture au rythme 2013-2022', 'DIVIDE([Rythme 2013-2022 (brut)], [_Besoin brut])', F_PCT,
  "Couverture du besoin si l'on construisait au rythme moyen 2013-2022 (les classes restent calculées au rythme actuel).")
m(D_SY, 'Libellé couverture (synthèse)', f'''
VAR _c = [Couverture au rythme 2013-2022]
RETURN IF(NOT ISBLANK(_c), {pct("_c")} & " au rythme 2013-2022")''', None,
  "Seconde ligne du chiffre de couverture du bandeau de la page En synthèse : couverture au rythme 2013-2022.")
m(D_AU, 'Couverture 2013-2022 (texte)', f'''
VAR _c = [Couverture au rythme 2013-2022]
VAR _r = [Rythme 2013-2022 par an]
RETURN IF(NOT ISBLANK(_c), "Au rythme 2013-2022 (" & {fr("_r")} & " par an) : " & {pct("_c")})''', None,
  "Repère à côté des jauges de la page Aujourd'hui : couverture au rythme moyen 2013-2022.")
m(D_DE, 'Rythme 2013-2022 (texte)', f'VAR _c = [Rythme 2013-2022 par an]\nRETURN IF(NOT ISBLANK(_c), "Rythme 2013-2022 " & {fr("_c")})', None,
  "Étiquette de la seconde ligne de la page Demain.")
m(D_OU, 'Couverture au rythme 2013-2022 (carte)', B.sur_carte('[Couverture au rythme 2013-2022]'), F_PCT,
  "Couverture au rythme 2013-2022 du territoire de la ligne de carte (info-bulle).")

# =================================================================================== A6. réhabiliter d'abord
m(D_SY, 'Réhabiliter d’abord', f'''
VAR _b = [_Besoin brut]
VAR _v = SUM(Indicateurs[vacants_longue_duree])
RETURN IF({UN} && NOT ISBLANK(_b), IF([Classe] = 1 || (NOT ISBLANK(_v) && _v >= {para("multiple_vacants_rehabiliter")} * _b), 1, 0))''', B.F_ENT,
  "1 si le territoire est couvert (classe 1) ou si ses logements vacants depuis plus de deux ans atteignent 5 fois le besoin annuel "
  "(paramètre) : la page En synthèse affiche « Priorité : remettre en état et remobiliser le parc ».")
V.TAILLES['bandeau'] = (1562, 44)
W, H = V.TAILLES['bandeau']
vb = ['VAR _r = [Réhabiliter d’abord]', 'VAR _lv = SUM(Indicateurs[vacants_longue_duree])',
      'VAR _fg = DIVIDE(SUM(Indicateurs[dpe_fg]), SUM(Indicateurs[dpe_total]))', 'VAR _b = [_Besoin brut]',
      'VAR _ls = SUM(Indicateurs[logements_sociaux_mis_en_service])', 'VAR _bs = [_Produit 1 (brut)]',
      f'VAR _mm = {MEC}', f'VAR _mc = {MEC_C}', 'VAR _bm = [Besoin maisons]', 'VAR _bc = [Besoin collectif]',
      # lot B3 : ventes de logements neufs (ECLN) du territoire lui-même (département et au-dessus ; rien en dessous, pour ne pas
      # comparer les ventes d'un département au besoin d'un EPCI)
      ('VAR _vn = SUM(Indicateurs[ecln_reservations])' if ECLN else 'VAR _vn = BLANK()'), 'VAR _bl = [_Produit 4 (brut)] + [_Produit 5 (brut)]']
rehab = (f"<rect x='0' y='0' width='{W}' height='{H}' rx='14' fill='#FFF6D6'/>" + pastille('briques', 24, H / 2, 15, GRIS, '#FFFFFF', 16)
         + f"<text x='50' y='28' font-size='15' fill='{GRIS}'><tspan font-weight='700'>Priorité : remettre en état et remobiliser le parc.</tspan>"
         + f"<tspan dx='10'>⟦{fr100('_lv')}⟧ logements vacants depuis plus de deux ans · ⟦{pct('_fg')}⟧ des DPE en F ou G · "
         + f"besoin de construction restant : ⟦{fr10('MAX(_b, 0)')}⟧ par an. Les quatre blocs ci-dessous restent des ordres de grandeur.</tspan></text>")
prod = (f"<rect x='0' y='0' width='{W}' height='{H}' rx='14' fill='#FFFFFF'/>" + pastille('briques', 24, H / 2, 15, VERT, PALE, 16)
        + f"<text x='50' y='28' font-size='14' fill='{GRIS}'><tspan font-weight='700'>Ce qui se construit déjà, par an :</tspan>"
        + f"<tspan dx='8'>⟦IF(NOT ISBLANK(_ls), {fr10('_ls')} & \" logements sociaux livrés (besoin \" & {fr10('_bs')} & \") · \")⟧"
        + f"⟦{fr10('_mm')}⟧ maisons (besoin ⟦{fr10('_bm')}⟧) et ⟦{fr10('_mc')}⟧ collectifs (besoin ⟦{fr10('_bc')}⟧) commencés · "
        + f"⟦IF(_vn > 0, {fr10('_vn')} & \" ventes de neuf (besoin libre et haut de gamme \" & {fr10('_bl')} & \").\", "
        + "\"libre et accession : non mesuré à ce niveau.\")⟧</tspan></text>")
m(D_IMG, 'Image bandeau synthèse', uri('\n'.join(vb), S(ouvre(W, H) + f'⟦IF(_r = 1, {S(rehab)}, {S(prod)})⟧' + '</svg>'),
                                       f'{UN} && NOT ISBLANK(_b)'), None,
  "Bandeau de la page En synthèse : « Priorité : remettre en état et remobiliser le parc » quand la règle « réhabiliter d'abord » "
  "s'applique, sinon la production actuelle face au besoin (social, maisons, collectif ; ventes de logements neufs ECLN face au libre et "
  "au haut de gamme, département et au-dessus).")


# ================================================================================================= contrôles v5 (lot A)
_s = B._sur
B.CONTROLES[:] = [c for c in B.CONTROLES if c[0] != 25]
B.CONTROLES += [
    (25, 'Besoin en maisons Gironde 2020-2030 (T1-T2 en collectif, EPCI pondérés par le besoin, à la dizaine)', 3250 if RP2012_TAILLE else 1430, _s('DEP-33', '[Besoin maisons]')),
    (26, 'Part des ménages sous le seuil PLAI, France (%, calage ANCOLS)', 25, 'ROUND(' + _s('FR', '[Part des ménages sous PLAI]') + ' * 100, 0)'),
    (27, 'Part des ménages sous le seuil PLUS, France (%, calage ANCOLS)', 54, 'ROUND(' + _s('FR', '[Part des ménages sous PLUS]') + ' * 100, 0)'),
    (28, 'Part des ménages sous le seuil PLS, France (%, calage ANCOLS)', 70, 'ROUND(' + _s('FR', '[Part des ménages sous PLS]') + ' * 100, 0)'),
]
for o, (id_, nom) in enumerate([('FR', 'France'), ('DEP-33', 'Gironde')]):
    B.CONTROLES += [
        (29 + 4 * o, f'Somme des produits moins besoin, {nom} (logements par an)', 0,
         'ROUND(' + _s(id_, ' + '.join(f'[_Produit {k} (brut)]' for k in range(1, 6)) + ' - [_Besoin brut]') + ', 0)'),
        (30 + 4 * o, f'Somme des tailles moins besoin, {nom}', 0,
         'ROUND(' + _s(id_, ' + '.join(f'[_Taille {k} (brut)]' for k in range(1, 5)) + ' - [_Besoin brut]') + ', 0)'),
        (31 + 4 * o, f'Somme des publics moins besoin, {nom}', 0,
         'ROUND(' + _s(id_, ' + '.join(f'[_Public {k} (brut)]' for k in range(1, 6)) + ' - [_Besoin brut]') + ', 0)'),
        (32 + 4 * o, f'Maisons + collectif moins besoin, {nom} (non arrondis)', 0,
         'ROUND(' + _s(id_, '[_Besoin brut] * [Part maisons (besoin)] + [_Besoin brut] * (1 - [Part maisons (besoin)]) - [_Besoin brut]') + ', 0)'),
    ]
B.CONTROLES += [
    (37, 'Besoin social Gironde 2020-2030 (à la dizaine)', 7990, _s('DEP-33', '[Besoin produit 1]')),
    (38, 'Besoin PLAI Gironde 2020-2030 (à la dizaine)', 4040, _s('DEP-33', '[Besoin PLAI]')),
    (39, 'Besoin en T1-T2 Gironde 2020-2030 (à la dizaine)', 9480 if RP2012_TAILLE else 13340, 'ROUND(' + _s('DEP-33', '[_Taille 1 (brut)]') + ', -1)'),
    (40, 'Couverture France au rythme 2013-2022 (%)', 99, 'ROUND(' + _s('FR', '[Couverture au rythme 2013-2022]') + ' * 100, 0)'),
    (41, 'Creuse : réhabiliter d’abord (1 = oui)', 1, _s('DEP-23', '[Réhabiliter d’abord]')),
]


# ================================================================================= A7. carte et comparaison au parent
m(D_OU, 'Manque pour 1 000 ménages', f'''
VAR _m = [_Manque brut]
VAR _men = SUM(Indicateurs[menages])
RETURN IF({UN} && _men > 0 && NOT ISBLANK(_m), _m / _men * 1000)''', B.F_DEC1,
  "Manque par an (besoin moins construction actuelle) pour 1 000 ménages : compare l'intensité du manque entre territoires de taille "
  "différente (négatif : excédent).")
# territoires du même niveau dans le parent du territoire choisi (régions pour une région ou la France ; départements et zones
# d'emploi de la région ; EPCI du département, ou de la région pour un département sans EPCI propre)
SIB = ('FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = IF(_niv = "France", "Région", _niv) && SWITCH(_niv, "France", TRUE(), '
       '"Région", TRUE(), "Département", Carte_territoires[id_region] = _reg, "Zone d\'emploi", Carte_territoires[id_region] = _reg, '
       '"EPCI", IF(_propres > 1, Carte_territoires[id_departement] = _dep, Carte_territoires[id_region] = _reg), FALSE()))')
NOM_PARENT_SIB = ('VAR _np = SWITCH(_niv, "EPCI", IF(_propres > 1, SELECTEDVALUE(Territoires[nom_departement]), SELECTEDVALUE(Territoires[nom_region])), '
                  '"Département", SELECTEDVALUE(Territoires[nom_region]), "Zone d\'emploi", SELECTEDVALUE(Territoires[nom_region]), "")\n'
                  'VAR _de = IF(LEFT(_np, 1) IN {"A", "E", "I", "O", "U", "Î", "É", "Y", "H"}, "d’", "de ")\n'
                  'VAR _plur = SWITCH(_niv, "France", "régions", "Région", "régions", "Département", "départements", "Zone d\'emploi", "zones d’emploi", "EPCI")')
m(D_OU, 'Ligne de position', f'''
{V.CHOIX}
{NOM_PARENT_SIB}
VAR _cv = [Couverture]
VAR _nom = SELECTEDVALUE(Territoires[nom])
VAR _ok = FILTER(ADDCOLUMNS({SIB}, "@i", VAR _j = Carte_territoires[id] RETURN {sur('_j', '[Manque pour 1 000 ménages]')}), NOT ISBLANK([@i]))
VAR _mi = [Manque pour 1 000 ménages]
VAR _rang = COUNTROWS(FILTER(_ok, [@i] > _mi)) + 1
VAR _nb = COUNTROWS(_ok)
VAR _cl = [Couverture au rythme 2013-2022]
VAR _ref = IF(_niv = "Région", "France " & {pct(france("[Couverture]"))},
    LOWER(SELECTEDVALUE(Territoires[niveau_parent])) & " " & {pct(par("[Couverture]"))} & ", France " & {pct(france("[Couverture]"))})
RETURN SWITCH(TRUE(),
    NOT {UN}, BLANK(),
    ISBLANK(_cv), _nom & " : hors champ de l’étude du SDES.",
    _niv = "France", "France : besoin couvert à " & {pct("_cv")} & " au rythme actuel, " & {pct("_cl")} & " au rythme 2013-2022.",
    _nom & " : couvert à " & {pct("_cv")} & IF(_nb > 1 && NOT ISBLANK(_mi), " · " & _rang & IF(_rang = 1, "er", "e") & " sur " & _nb & " " & _plur
        & IF(_niv <> "Région", " " & _de & _np)) & " (" & _ref & ")")''', None,
  "Ligne de position au-dessus de la carte de la page Où : couverture du territoire, rang parmi les territoires du même niveau de son "
  "parent (du plus fort manque pour 1 000 ménages au plus faible), couverture du parent et de la France.")

# « Combien de territoires sont couverts ? » : dans le parent du territoire choisi, la France en petit
W, H = V.TAILLES['decompte_ou']
FR_NIV = ('FILTER(ALL(Carte_territoires), IF(_niv = "Région", Carte_territoires[niveau] = "Département" && Carte_territoires[id_region] = _id, '
          'Carte_territoires[niveau] = IF(_niv = "France", "Département", _niv)))')
vdo = [V.CHOIX, NOM_PARENT_SIB, f'VAR _t0 = {SIB}', f'VAR _t1 = {FR_NIV}',
       'VAR _l0 = SWITCH(_niv, "France", "Régions", "Région", "Régions de France", UPPER(LEFT(_plur, 1)) & MID(_plur, 2, 50) & " " & _de & _np)',
       'VAR _l1 = IF(_niv = "Région", "Ses départements", IF(_niv = "France", "Départements", UPPER(LEFT(_plur, 1)) & MID(_plur, 2, 50)) & ", France entière")']
barres = ''
for j, (y0, hb, ft) in enumerate([(0, 26, 14), (86, 26, 14)]):   # v7 (V3) : mêmes hauteurs pour le parent et la France
    vdo += [f'VAR _a{j}{k} = COUNTROWS(FILTER(_t{j}, VAR _i = Carte_territoires[id] RETURN {sur("_i", "[Classe]")} = {k})) + 0' for k in (1, 2, 3)]
    vdo += [f'VAR _s{j} = _a{j}1 + _a{j}2 + _a{j}3', f'VAR _w{j}1 = {W} * DIVIDE(_a{j}1, _s{j})', f'VAR _w{j}2 = {W} * DIVIDE(_a{j}2, _s{j})',
            f'VAR _w{j}3 = {W} - _w{j}1 - _w{j}2']
    barres += texte(0, y0 + (19 if j == 0 else 16), f'⟦_l{j}⟧' + (' (référence)' if j else ''), 17 if j == 0 else 14, j == 0,
                    GRIS if j == 0 else GRIS_TXT)
    yb = y0 + (30 if j == 0 else 24)
    for q, (cq, ct) in enumerate([(VERT, '#FFFFFF'), (JAUNE, GRIS), (ROSE, '#FFFFFF')], 1):
        x_ = ' + '.join(f'_w{j}{r}' for r in range(1, q)) or '0'
        barres += (f"<rect x='⟦{n(x_)}⟧' y='{yb}' width='⟦{n(f'_w{j}{q}')}⟧' height='{hb}' fill='{cq}'/>"
                   f"⟦IF(_a{j}{q} > 0, \"<text x='\" & {n(f'{x_} + _w{j}{q} / 2')} & \"' y='{yb + hb / 2 + ft / 2 - 1:.0f}' font-size='{ft}' "
                   f"font-weight='700' fill='{ct}' text-anchor='middle'>\" & _a{j}{q} & \"</text>\")⟧")
m(D_IMG, 'Image décompte Où', uri('\n'.join(vdo), S(ouvre(W, H) + barres + '</svg>'), UN), None,
  "Barres « Combien de territoires sont couverts ? » : territoires du même niveau dans le parent du territoire choisi (départements de "
  "la région, EPCI du département...), puis, en petit, le même niveau pour la France entière (départements de la région pour une région).")

# classement : territoires de la carte, triés par manque par an ou pour 1 000 ménages (pastilles), ligne du parent en référence ;
# territoire choisi ou cliqué en gris foncé et en gras, plus grande valeur en vert
V.TAILLES['classement'] = (698, 420)
W, H = V.TAILLES['classement']
vc = [V.CHOIX, V.MODE, V.CLIC, V.TRI, 'VAR _aff = [Niveau de la carte]',
      f'VAR _tab = ADDCOLUMNS(FILTER(ALL(Carte_territoires), {V.dans_carte()}),\n'
      f'    "@m", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[_Manque brut]")},\n'
      f'    "@i", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[Manque pour 1 000 ménages]")},\n'
      f'    "@c", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[Couverture]")},\n'
      f'    "@k", VAR _j = Carte_territoires[id] RETURN {sur("_j", "[Classe]")})',
      'VAR _t2 = ADDCOLUMNS(FILTER(_tab, NOT ISBLANK([@m])), "@v", IF(_tri = "Manque par an", [@m], [@i]))',
      'VAR _max = MAXX(_t2, [@v])', 'VAR _cnt = COUNTROWS(_t2)',
      'VAR _cible = IF(NOT ISBLANK(_clic), _clic, _id)',
      'VAR _vc = MAXX(FILTER(_t2, Carte_territoires[id] = _cible), [@v])',
      'VAR _rc = IF(NOT ISBLANK(_vc), COUNTROWS(FILTER(_t2, [@v] > _vc)) + 1)',
      'VAR _ref = IF(' + V.ENFANTS + ', _id, SELECTEDVALUE(Territoires[id_parent]))',
      'VAR _refn = IF(_ref = "FR", "France", LOOKUPVALUE(Territoires[nom], Territoires[id], _ref))',
      f'VAR _refm = {V.sur("_ref", "[_Manque brut]")}', f'VAR _refi = {V.sur("_ref", "[Manque pour 1 000 ménages]")}',
      f'VAR _refc = {V.sur("_ref", "[Couverture]")}']


def FMT(v):
    return f'IF(_tri = "Manque par an", {fr10(v)}, {fr(v, 1)})'


rc = texte(W - 2, 14, '⟦IF(_tri = "Manque par an", "manque par an", "manque pour 1 000 ménages")⟧ · couverture', 14, False, GRIS_TXT, 'end')
NL = 7
for k in range(1, NL + 1):
    # la dernière ligne montre le territoire choisi ou cliqué s'il n'est pas dans les premiers
    rk = f'IF(_rc > {NL}, _rc, {k})' if k == NL else str(k)
    vc += [f'VAR _q{k} = {rk}',
           f'VAR _r{k} = TOPN(1, TOPN(_q{k}, _t2, [@v], DESC, Carte_territoires[id], ASC), [@v], ASC, Carte_territoires[id], DESC)',
           f'VAR _n{k} = MAXX(_r{k}, {V.court("Carte_territoires[nom]")})',
           f'VAR _d{k} = IF(_aff IN {{"Département", "Région"}} || _mode IN {{"DEP", "EPCI"}}, "", MAXX(_r{k}, Carte_territoires[nom_departement]))',
           f'VAR _v{k} = MAXX(_r{k}, [@v])', f'VAR _c{k} = MAXX(_r{k}, [@c])', f'VAR _k{k} = MAXX(_r{k}, [@k])',
           f'VAR _in{k} = MAXX(_r{k}, Carte_territoires[id]) = _cible']
    y0 = 24 + (k - 1) * 50
    rc += (f"⟦IF(_cnt >= {k}, "
           + S(texte(0, y0 + 18, f'⟦_q{k}⟧', 13, False, GRIS_TXT)
               + f"<text x='26' y='{y0 + 18}' font-size='16' fill='{GRIS}' font-weight='⟦IF(_in{k}, 700, 400)⟧'>"
                 f"⟦IF(LEN(_n{k}) > 24, LEFT(_n{k}, 23) & \"…\", _n{k})⟧</text>"
               + texte(26, y0 + 36, f'⟦_d{k}⟧', 13, False, GRIS_TXT)
               + f"<rect x='250' y='{y0 + 10}' width='{W - 250 - 170}' height='14' rx='7' fill='#F0F1F2'/>"
               + f"<rect x='250' y='{y0 + 10}' width='⟦{n(f'MAX(2, {W - 420} * DIVIDE(MAX(0, _v{k}), _max))')}⟧' height='14' rx='7' "
                 f"fill='⟦IF(_in{k}, \"{GRIS}\", IF(_q{k} = 1, \"{VERT}\", \"{GRIS_CL}\"))⟧'/>"
               + texte(W - 76, y0 + 23, f'⟦{FMT(f"_v{k}")}⟧', 16, True, GRIS, 'end')
               + f"<text x='{W - 2}' y='{y0 + 23}' font-size='14' font-weight='700' text-anchor='end' "
                 f"fill='⟦SWITCH(_k{k}, 1, \"{VERT_FONCE}\", 2, \"#C99A00\", 3, IF(_c{k} >= {para("seuil_presque_couvert")}, \"#F2849C\", \"#D6264F\"), \"{GRIS_TXT}\")⟧'>⟦{pct(f'_c{k}')}⟧</text>"
               + f"<line x1='0' y1='{y0 + 44}' x2='{W}' y2='{y0 + 44}' stroke='#EEEFF0'/>")
           + ')⟧')
yr = 24 + NL * 50 + 6
rc += (f"⟦IF(NOT ISBLANK(_refc), "
       + S(f"<rect x='0' y='{yr}' width='{W}' height='34' rx='10' fill='{FOND}'/>"
           + texte(12, yr + 22, '⟦"Référence : " & _refn⟧', 15, True, GRIS)
           + texte(W - 76, yr + 22, '⟦' + FMT('IF(_tri = "Manque par an", _refm, _refi)') + '⟧', 15, True, GRIS, 'end')
           + texte(W - 12, yr + 22, f'⟦{pct("_refc")}⟧', 14, True, GRIS, 'end'))
       + ')⟧')
m(D_IMG, 'Image classement', uri('\n'.join(vc), S(ouvre(W, H) + rc + '</svg>')), None,
  "Classement « Où manque-t-il le plus ? » : territoires de la carte triés par manque par an ou pour 1 000 ménages (pastilles « Trier "
  "par ») ; le territoire choisi ou cliqué en gras et en gris foncé (sur la dernière ligne avec son rang s'il n'est pas dans les "
  "premiers), la plus grande valeur en vert ; en bas, la ligne du parent (ou du lieu découpé) en référence.")


# ================================================================================== A8. revenus : capacité d'achat
V.TAILLES['acheter_neuf'] = (466, 300)
W, H = V.TAILLES['acheter_neuf']
va = ['VAR _p = [Part des ménages pouvant acheter]', 'VAR _px = [Prix d’un 70 m² neuf]', 'VAR _rn = [Revenu nécessaire pour acheter]',
      'VAR _rm = [Revenu médian des ménages]', 'VAR _lo = SUM(Indicateurs[niveau_vie_locataires])',
      'VAR _pr = SUM(Indicateurs[niveau_vie_proprietaires])']
tw = (W - 12) / 2
sa = (pastille('cle', 29, 34, 29, '#FFFFFF', VERT, 26) + texte(76, 32, f'⟦{pct("_p")}⟧', 30, True)
      + texte(76, 56, 'des ménages peuvent acheter un 70 m² neuf', 16)
      + texte(76, 78, '⟦' + V.ref_txt(pct, '[Part des ménages pouvant acheter]') + '⟧', 13, False, GRIS_TXT)
      + f"<rect x='0' y='96' width='{tw:.0f}' height='86' rx='14' fill='{FOND}'/>"
      + texte(16, 128, f'⟦{fr100("_px")}⟧{NNBSP}€', 22, True) + texte(16, 150, 'prix d’un 70 m² neuf', 14)
      + texte(16, 170, 'frais d’acquisition compris', 12, False, GRIS_TXT)
      + f"<rect x='{tw + 12:.0f}' y='96' width='{tw:.0f}' height='86' rx='14' fill='{FOND}'/>"
      + texte(f'{tw + 28:.0f}', 128, f'⟦{fr100("_rn")}⟧{NNBSP}€', 22, True) + texte(f'{tw + 28:.0f}', 150, 'revenu nécessaire par an', 14)
      + texte(f'{tw + 28:.0f}', 170, f'revenu médian : ⟦{fr100("_rm")}⟧{NNBSP}€', 12, False, GRIS_TXT)
      + texte(0, 210, 'Niveau de vie médian, par an', 15, True)
      + f"<rect x='0' y='222' width='{tw:.0f}' height='76' rx='14' fill='{FOND}'/>" + pastille('cle', 38, 260, 22, VERT, '#FFFFFF', 18)
      + texte(72, 258, f'⟦{fr("_lo")}⟧{NNBSP}€', 22, True) + texte(72, 280, 'locataires', 14)
      + f"<rect x='{tw + 12:.0f}' y='222' width='{tw:.0f}' height='76' rx='14' fill='{FOND}'/>"
      + pastille('maison', tw + 50, 260, 22, VERT, '#FFFFFF', 18)
      + texte(f'{tw + 84:.0f}', 258, f'⟦{fr("_pr")}⟧{NNBSP}€', 22, True) + texte(f'{tw + 84:.0f}', 280, 'propriétaires', 14))
m(D_IMG, 'Image acheter neuf', uri('\n'.join(va), S(ouvre(W, H) + sa + '</svg>'), f'{UN} && NOT ISBLANK(_p)'), None,
  "« Peut-on acheter un 70 m² neuf ? » : part des ménages dont le revenu suffit (comparée au parent et à la France), prix d'un 70 m² "
  "neuf, revenu annuel nécessaire et revenu médian des ménages ; niveau de vie médian des locataires et des propriétaires.")

# « Sous quels plafonds ? » : parts de ménages sous PLAI, PLUS, PLS et au-dessus (territoire, parent, France)
V.TAILLES['plafonds'] = (466, 300)
W, H = V.TAILLES['plafonds']
# v7 (V6) : légende qui explique les sigles (sous le plafond PLAI : très social ; PLAI à PLUS : social ; PLUS à PLS : intermédiaire)
PLAF = [('très social (PLAI)', VERT_FONCE, '#FFFFFF'), ('social (PLUS)', VERT, '#FFFFFF'), ('intermédiaire (PLS)', VERT_MOYEN, GRIS),
        ('au-dessus', GRIS_CL, GRIS)]
_XLEG = [0, 124, 222, 350]
vp = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
      'VAR _l1 = SELECTEDVALUE(Territoires[nom])', 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"']
for i in (1, 2, 3):
    for c, nm in (('a', 'PLAI'), ('u', 'PLUS'), ('s', 'PLS')):
        e = f'[Part des ménages sous {nm}]'
        expr = e if i == 1 else (f'IF(_nb = 3, {par(e)}, {france(e)})' if i == 2 else france(e))
        vp.append(f'VAR _{c}{i} = {expr}')
    vp += [f'VAR _x{i}1 = _a{i}', f'VAR _x{i}2 = _u{i} - _a{i}', f'VAR _x{i}3 = _s{i} - _u{i}', f'VAR _x{i}4 = 1 - _s{i}']
X0, BW = 0, W
sp = ''
for q, (lib, c, _t) in enumerate(PLAF):
    sp += f"<circle cx='{_XLEG[q] + 7}' cy='12' r='7' fill='{c}'/>" + texte(_XLEG[q] + 19, 17, lib, 12, False, GRIS)
for i in (1, 2, 3):
    y = 52 + (i - 1) * 62
    seg = texte(0, y - 6, f'⟦_l{i}⟧', 14, i == 1, GRIS)
    for q, (lib, c, ct) in enumerate(PLAF, 1):
        x_ = ' + '.join(f'_x{i}{r}' for r in range(1, q)) or '0'
        seg += (f"<rect x='⟦{n(f'{X0} + {BW} * ({x_})')}⟧' y='{y}' width='⟦{n(f'{BW} * MAX(0, _x{i}{q})')}⟧' height='34' fill='{c}'/>"
                f"⟦IF(_x{i}{q} >= 0.07, \"<text x='\" & {n(f'{X0} + {BW} * ({x_} + _x{i}{q} / 2)')} & \"' y='{y + 23}' font-size='14' "
                f"font-weight='700' fill='{ct}' text-anchor='middle'>\" & {pct(f'_x{i}{q}')} & \"</text>\")⟧")
    sp += f"⟦IF(_nb >= {i} && NOT ISBLANK(_a{i}), {S(seg)})⟧"
G1, G2 = 'Choisissez une région, un département ou un EPCI', 'pour le comparer à son parent et à la France.'
sp += f"⟦IF(_nb = 1, {S(texte(0, 130, G1, 13, False, GRIS_TXT) + texte(0, 150, G2, 13, False, GRIS_TXT))})⟧"   # v7 : France, pas de parent
sp += (texte(0, 246, f'Sous le plafond PLUS : ⟦{pct("_u1")}⟧ des ménages', 16, True)
       + texte(0, 270, f'Sous le plafond PLS : ⟦{pct("_s1")}⟧ · sous le PLAI : ⟦{pct("_a1")}⟧', 14, False, GRIS)
       + texte(0, 292, f'Seuils calés sur la France (ANCOLS : ⟦{pct(para("part_menages_sous_plai"))}⟧, ⟦{pct(para("part_menages_sous_plus"))}⟧, '
                      f'⟦{pct(para("part_menages_sous_pls"))}⟧)', 12, False, GRIS_TXT))
m(D_IMG, 'Image plafonds', uri('\n'.join(vp), S(ouvre(W, H) + sp + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
  "« Sous quels plafonds ? » : part des ménages sous les plafonds PLAI, PLUS, PLS et au-dessus, pour le territoire, son parent et la "
  "France (niveaux de vie Filosofi ; seuils calés sur la France d'après l'ANCOLS).")


# ================================================================================== A10. passoires et location
V.TAILLES['passoires'] = (815, 160)
W, H = V.TAILLES['passoires']
LOC = '(SUM(Indicateurs[rp_locataires_prive_vide]) + SUM(Indicateurs[rp_locataires_meuble]))'
m(D_CL, 'Locations privées F ou G (ordre de grandeur)', f'''
VAR _p = DIVIDE(SUM(Indicateurs[dpe_fg]), SUM(Indicateurs[dpe_total]))
RETURN IF({UN} && NOT ISBLANK(_p), {LOC} * _p)''', F_VOL,
  "Logements loués vides ou meublés dans le privé (recensement) × part des DPE en F ou G du territoire : ordre de grandeur des "
  "locations privées concernées par l'interdiction de louer les passoires.")
vpa = ['VAR _loc = ' + LOC, 'VAR _t = SUM(Indicateurs[dpe_total])', 'VAR _g = DIVIDE(SUM(Indicateurs[dpe_g]), _t)',
       'VAR _f = DIVIDE(SUM(Indicateurs[dpe_f]), _t)', 'VAR _e = DIVIDE(SUM(Indicateurs[dpe_e]), _t)', 'VAR _fg = _g + _f']
spa = (pastille('cle', 30, 40, 30, '#FFFFFF', GRIS, 26) + texte(78, 38, f'≈ ⟦{fr100("_loc * _fg")}⟧', 30, True)
       + texte(78, 62, 'logements loués dans le privé', 16) + texte(78, 82, f'probablement en F ou G (⟦{pct("_fg")}⟧ des DPE)', 16)
       + texte(0, 128, 'Cette offre locative peut sortir du marché ou exiger des travaux.', 15, True, GRIS)
       + texte(0, 150, f'Locataires du privé (⟦{fr100("_loc")}⟧) × part des DPE de chaque étiquette : un ordre de grandeur.', 13, False, GRIS_TXT))
for q, (et, an, var, coul) in enumerate([('G', 'depuis 2025', '_g', '#D6264F'), ('F', 'en 2028', '_f', ROSE),
                                         ('E', 'en 2034', '_e', JAUNE)]):
    x = 430 + q * 130
    spa += (f"<rect x='{x}' y='0' width='120' height='104' rx='14' fill='{FOND}'/>"
            + f"<rect x='{x + 12}' y='12' width='30' height='30' rx='6' fill='{coul}'/>" + texte(x + 27, 33, et, 18, True, '#FFFFFF', 'middle')
            + texte(x + 50, 26, 'interdits', 12, False, GRIS_TXT) + texte(x + 50, 41, an, 13, True, GRIS)
            + texte(x + 12, 72, f'⟦{fr100(f"_loc * {var}")}⟧', 20, True) + texte(x + 12, 92, 'locations', 12, False, GRIS_TXT))
m(D_IMG, 'Image passoires', uri('\n'.join(vpa), S(ouvre(W, H) + spa + '</svg>'), f'{UN} && _t > 0 && _loc > 0'), None,
  "« Passoires et location » : locations privées probablement en F ou G (locataires du privé × part des DPE F et G), calendrier "
  "des interdictions de louer (G depuis 2025, F en 2028, E en 2034).")


# ================================================================================== A9. page Pour qui : ménages en plus
# « Combien de ménages en plus, et qui sont-ils ? » : accroissement 2012-2023 (total, par an), croissance attendue 2020-2030
# (composante « ménages » du besoin, SDES), et accroissement par âge de la personne de référence et par taille (recensement
# 2012, lot B ; sans lui : ménages de 2023 par groupe, en attendant).
V.TAILLES['menages_plus'] = (1518, 300)
PW, PG = 494, 18  # v6 : trois panneaux égaux
BS = PW - 48  # longueur utile des barres
W, H = V.TAILLES['menages_plus']
AGE_LIB = ['moins de 40 ans', '40 à 64 ans', '65 à 79 ans', '80 ans et plus']
TAILLE_LIB = ['1 personne', '2 personnes', '3 ou 4 personnes', '5 personnes et plus']


def _somme12(cols):
    return ' + '.join(f'SUM(Indicateurs[menages_debut_{c[len("menages_"):]}])' for c in cols)


vmp = ['VAR _m23 = SUM(Indicateurs[menages])', 'VAR _m12 = SUM(Indicateurs[menages_debut])', 'VAR _d = _m23 - _m12',
       f'VAR _n = VALUE({mil("indicateurs", "menages")}) - VALUE({mil("indicateurs", "menages_debut")})',
       f'VAR _cr = CALCULATE(SUM(Besoins_periode[menages]), KEEPFILTERS(Besoins_periode[periode] = "2020-2030"){SCEN})']
for k, cs in enumerate(AGE_COLS, 1):
    vmp.append(f'VAR _a{k} = ({V.somme_ind(cs)})' + (f' - ({_somme12(cs)})' if RP2012_AGE else ''))
for k, cs in enumerate(TAILLE_COLS, 1):
    vmp.append(f'VAR _t{k} = ({V.somme_ind(cs)})' + (f' - ({_somme12(cs)})' if RP2012_TAILLE else ''))
for g in ('a', 't'):
    vmp += [f'VAR _{g}mx = MAX(MAX(_{g}1, _{g}2), MAX(_{g}3, _{g}4))', f'VAR _{g}mn = MIN(MIN(_{g}1, _{g}2), MIN(_{g}3, _{g}4))',
            f'VAR _{g}sp = MAX(_{g}mx, 0) + MAX(-_{g}mn, 0)', f'VAR _{g}z = 24 + {BS} * DIVIDE(MAX(-_{g}mn, 0), _{g}sp)']


def signe10(x):
    return f'IF({x} >= 0, "+{NNBSP}", "−{NNBSP}") & {fr10(f"ABS({x})")}'


# v6 : panneau de synthèse, puis par âge et par taille ; libellés 17, valeurs 17 en gras, barres de 18
smp = (f"<rect x='0' y='0' width='{PW}' height='{H}' rx='14' fill='{FOND}'/>" + pastille('menages', 54, 60, 30, VERT, '#FFFFFF', 24)
       + texte(100, 62, f'⟦{signe10("_d")}⟧', 44, True)
       + texte(100, 90, f'ménages de ⟦{mil("indicateurs", "menages_debut")}⟧ à ⟦{mil("indicateurs", "menages")}⟧', 17)
       + texte(100, 112, f'⟦{fr10("_m12")}⟧ puis ⟦{fr10("_m23")}⟧ (recensements)', 14, False, GRIS_NOTE)
       + f"<line x1='24' y1='140' x2='{PW - 24}' y2='140' stroke='#E3E4E6'/>"
       + texte(24, 190, f'⟦{signe10("DIVIDE(_d, _n)")}⟧', 28, True) + texte(24, 216, 'par an, observés', 14, False, GRIS_NOTE)
       + texte(24, 236, 'de 2012 à 2023', 14, False, GRIS_NOTE)
       + texte(PW / 2 + 12, 190, f'⟦IF(ISBLANK(_cr), "—", {signe10("_cr")})⟧', 28, True)
       + texte(PW / 2 + 12, 216, 'par an, attendus', 14, False, GRIS_NOTE) + texte(PW / 2 + 12, 236, 'de 2020 à 2030 (besoin)', 14, False, GRIS_NOTE)
       + f"<line x1='{PW / 2}' y1='162' x2='{PW / 2}' y2='244' stroke='#E3E4E6'/>")
for j, (g, titre, libs, evol) in enumerate([('a', 'Par âge de la personne de référence', AGE_LIB, RP2012_AGE),
                                            ('t', 'Par taille du ménage', TAILLE_LIB, RP2012_TAILLE)], 1):
    x0 = j * (PW + PG)
    rows = (f"<rect x='{x0}' y='0' width='{PW}' height='{H}' rx='14' fill='{FOND}'/>" + texte(x0 + 24, 34, titre, 17, True)
            + texte(x0 + 24, 56, 'ménages en plus de 2012 à 2023' if evol else 'ménages en 2023 (évolution : recensement 2012 à venir)',
                    14, False, GRIS_NOTE)
)
    for k, lib in enumerate(libs, 1):
        y = 76 + (k - 1) * 54
        v = f'_{g}{k}'
        larg = f'{BS} * DIVIDE(ABS({v}), _{g}sp)'
        coul = f'⟦IF({v} = _{g}mx && {v} > 0, "{VERT}", IF({v} < 0, "#A9ABAF", "#C9CBCE"))⟧'
        rows += (texte(x0 + 24, y + 16, lib, 17) + texte(x0 + PW - 24, y + 16, f'⟦{signe10(v) if evol else fr10(v)}⟧', 17, True, GRIS, 'end')
                 + f"<rect x='⟦{n(f'{x0} + IF({v} >= 0, _{g}z, _{g}z - {larg})')}⟧' y='{y + 24}' width='⟦{n(larg)}⟧' height='18' rx='4' fill='{coul}'/>"
                 + f"⟦IF(_{g}mn < 0, \"<line x1='\" & {n(f'{x0} + _{g}z')} & \"' y1='{y + 20}' x2='\" & {n(f'{x0} + _{g}z')} & \"' y2='{y + 46}' stroke='{GRIS}' stroke-width='1'/>\")⟧")
    smp += rows
VMP = '\n'.join(vmp)
m(D_IMG, 'Image ménages en plus', uri(VMP, S(ouvre(W, H) + smp + '</svg>'), f'{UN} && _m12 > 0 && NOT ISBLANK(_m23)'), None,
  "« Combien de ménages en plus, et qui sont-ils ? » : ménages supplémentaires de 2012 à 2023 (recensements), par an, croissance "
  "attendue des ménages 2020-2030 (composante du besoin, SDES), et accroissement par âge de la personne de référence et par taille "
  + ("(recensement 2012)." if RP2012_AGE else "(en attendant le recensement 2012 : ménages de 2023)."))

# pyramide : 2012 contre 2023 (recensement 2012 par âge, lot B) ; sans lui, la pyramide v4 (territoire et France) reste
if RP2012_AGE:
    W, H = V.TAILLES['pyramide']
    # v6 : les quatre tranches des publics et des ménages en plus (moins de 40 ans, 40-64, 65-79, 80 et plus)
    BANDES = [('80 et +', ('80_plus',)), ('65-79', ('65_79',)), ('40-64', ('40_54', '55_64')), ('&lt; 40 ans', ('15_24', '25_39'))]
    mid, lab = W / 2, 110
    half = mid - lab / 2 - 60
    _s23 = lambda bs: ' + '.join(f'SUM(Indicateurs[menages_age_{b}])' for b in bs)
    _s12 = lambda bs: ' + '.join(f'SUM(Indicateurs[menages_debut_age_{b}])' for b in bs)
    vpy = ['VAR _t23 = ' + ' + '.join(_s23(bs) for _, bs in BANDES), 'VAR _t12 = ' + ' + '.join(_s12(bs) for _, bs in BANDES)]
    for i, (_, bs) in enumerate(BANDES, 1):
        vpy += [f'VAR _a{i} = DIVIDE({_s23(bs)}, _t23)', f'VAR _f{i} = DIVIDE({_s12(bs)}, _t12)']
    vpy.append('VAR _mx = MAX(MAX(MAX(_a1, _a2), MAX(_a3, _a4)), MAX(MAX(_f1, _f2), MAX(_f3, _f4)))')
    py = (texte(mid - lab / 2 - 6, 16, f'⟦{mil("indicateurs", "menages_debut")}⟧', 14, True, '#8A8C90', 'end')
          + texte(mid + lab / 2 + 6, 16, f'⟦{mil("indicateurs", "menages")}⟧', 14, True, VERT))
    for i, (lib, _) in enumerate(BANDES, 1):
        y, bh = 32 + (i - 1) * 66, 48
        py += (f"<rect x='⟦{n(f'{mid - lab / 2} - {half} * DIVIDE(_f{i}, _mx)')}⟧' y='{y}' width='⟦{n(f'{half} * DIVIDE(_f{i}, _mx)')}⟧' height='{bh}' rx='5' fill='{GRIS_CL}'/>"
               f"<rect x='{mid + lab / 2}' y='{y}' width='⟦{n(f'{half} * DIVIDE(_a{i}, _mx)')}⟧' height='{bh}' rx='5' fill='{VERT}'/>"
               + texte(mid, y + bh / 2 + 6, lib, 17, False, GRIS, 'middle')
               + f"<text x='⟦{n(f'{mid - lab / 2} - {half} * DIVIDE(_f{i}, _mx) - 8')}⟧' y='{y + bh / 2 + 5}' font-size='14' fill='{GRIS_TXT}' text-anchor='end'>⟦{pct(f'_f{i}')}⟧</text>"
               f"<text x='⟦{n(f'{mid + lab / 2} + {half} * DIVIDE(_a{i}, _mx) + 8')}⟧' y='{y + bh / 2 + 5}' font-size='14' font-weight='700' fill='{GRIS}'>⟦{pct(f'_a{i}')}⟧</text>")
    m(D_IMG, 'Image pyramide', uri('\n'.join(vpy), S(ouvre(W, H) + py + '</svg>'), f'{UN} && _t12 > 0 && _t23 > 0'), None,
      "Âge de la personne de référence des ménages : 2012 (gris, à gauche) et 2023 (vert, à droite), en part des ménages.")

# v6 : 1 quand ni le territoire ni son département n'ont de prix ECLN (aucune vente d'appartement neuf : 14 départements de
# métropole et les DOM) ; le prix du neuf est alors l'ancien (DVF) × coef_neuf_ancien, ce que dit la note du bloc
m(D_RV, '_Prix neuf estimé sur l’ancien', (f'''
VAR _idD = SELECTEDVALUE(Territoires[id_departement])
VAR _eT = SUM(Indicateurs[ecln_prix_m2_collectif])
VAR _eD = {_sur_id("_idD", "SUM(Indicateurs[ecln_prix_m2_collectif])")}
RETURN IF({UN}, IF(_eT > 0 || _eD > 0, 0, 1))''' if ECLN else f'IF({UN}, 1)'), None,
  "1 quand le prix du neuf est estimé sur l'ancien (DVF × coefficient neuf / ancien) faute de vente ECLN dans le territoire et son "
  "département.")

# page Solvabilité : rappel des hypothèses du crédit, lues dans Parametres
m(D_RV, 'Note acheter neuf', f'''
"Crédit sur " & {para("duree_credit")} & " ans à " & FORMAT({para("taux_credit")} * 100, "0.0#", "fr-FR") & "{NNBSP}%, apport "
    & FORMAT({para("apport")} * 100, "0", "fr-FR") & "{NNBSP}%, taux d’effort " & FORMAT({para("taux_effort")} * 100, "0", "fr-FR")
    & "{NNBSP}% ; prix du neuf : " & IF([_Prix neuf estimé sur l’ancien] = 1,
        "aucune vente de neuf ici : ancien (DVF) × " & FORMAT({para("coef_neuf_ancien")}, "0.00", "fr-FR") & ", sans doute trop bas.",
        "ECLN, appartements neufs (voir Méthode).")''', None,
  "Note sous « Peut-on acheter un 70 m² neuf ? » : hypothèses du crédit (table Parametres).")

# ======================================================================================== lot B1. fourchette des scénarios
if B.SCENARIOS:
    _bs = 'CALCULATE(SUM(Besoins_periode[besoin_construction]), KEEPFILTERS(Besoins_periode[periode] = _p), Besoins_periode[scenario] = "{}")'
    m(D_SY, 'Fourchette besoin (texte)', f'''
VAR _p = [Période choisie]
VAR _f = [Facteur besoin]
VAR _h = {_bs.format("haut")}
VAR _c = {_bs.format("central")}
VAR _b = {_bs.format("bas")}
VAR _mn = MIN(MIN(_h, _c), _b)
VAR _mx = MAX(MAX(_h, _c), _b)
RETURN IF({UN} && NOT ISBLANK(_h) && NOT ISBLANK(_b), "entre " & {fr10("_mn * _f")} & " et " & {fr10("_mx * _f")} & " selon le scénario")''', None,
      "Fourchette du besoin de la période choisie selon le scénario de population du SDES (bas, central, haut), sous le besoin de la "
      "page En synthèse.")

# ======================================================================================== lot B : page Marchés
def repli(cols, niveaux=('_idT', '_idD', '_idR', '"FR"')):
    """Variables DAX : _s = identifiant du premier territoire (lui-même, son département, sa région, la France) où la première
    colonne a une valeur ; _ns = son nom ; _rep = 1 si ce n'est pas le territoire choisi."""
    c = cols[0]
    v = ['VAR _idT = SELECTEDVALUE(Territoires[id])', 'VAR _idD = SELECTEDVALUE(Territoires[id_departement])',
         'VAR _idR = SELECTEDVALUE(Territoires[id_region])']
    tests = ', '.join(f'NOT ISBLANK({_sur_id(i, f"SUM(Indicateurs[{c}])")}), {i}' for i in niveaux)
    v += [f'VAR _s = SWITCH(TRUE(), {tests})', 'VAR _ns = LOOKUPVALUE(Territoires[nom], Territoires[id], _s)', 'VAR _rep = IF(_s <> _idT, 1, 0)']
    v += [f'VAR _{k} = {_sur_id("_s", f"SUM(Indicateurs[{k}])")}' for k in cols]
    return v


def mention(x, y, w, texte_si_repli, taille=12):
    """Ligne grise : chiffres d'un autre territoire (département ou région) faute de donnée au niveau choisi."""
    return texte(x, y, f'⟦IF(_rep = 1, "{texte_si_repli} " & _ns & ".", "")⟧', taille, False, GRIS_TXT)


MARCHES = []   # (bloc, titre, pictogramme, clé de taille, mesure image, note)
if ECLN:
    V.TAILLES['marche_neuf'] = (992, 300)
    W, H = V.TAILLES['marche_neuf']
    cols = ['ecln_reservations', 'ecln_mises_en_vente', 'ecln_encours', 'ecln_delai_ecoulement', 'ecln_prix_m2_collectif', 'ecln_prix_maison',
            'prix_m2_appartement']
    vm = repli(cols, ('_idT', '_idD', '_idR')) + [
        f'VAR _lib = {_sur_id("_s", "[_Produit 4 (brut)] + [_Produit 5 (brut)]")}',
        'VAR _mx = MAX(_ecln_reservations, _lib)', f'VAR _mil = {mil("indicateurs", "ecln_reservations")}']
    tw = (W - 28) / 3
    sm = ''
    tuiles = [('cle', '⟦' + fr10('_ecln_reservations') + '⟧', 'logements neufs réservés en un an', f'mis en vente : ⟦{fr10("_ecln_mises_en_vente")}⟧'),
              ('horloge', '⟦' + fr('_ecln_delai_ecoulement', 0) + '⟧ mois', 'pour vendre les logements en stock', f'en stock : ⟦{fr10("_ecln_encours")}⟧'),
              ('euro', '⟦' + fr100('_ecln_prix_m2_collectif') + f'⟧{NNBSP}€/m²', 'appartement neuf, prix moyen',
               f'⟦IF(_ecln_prix_maison > 0, "maison neuve : " & {fr100("_ecln_prix_maison")} & "{NNBSP}€", "")⟧')]
    for j, (ico, val, lib, sous) in enumerate(tuiles):
        x = j * (tw + 14)
        sm += (f"<rect x='{x:.1f}' y='0' width='{tw:.1f}' height='118' rx='14' fill='{FOND}'/>" + pastille(ico, x + 44, 52, 26, VERT, '#FFFFFF', 22)
               + texte(f'{x + 84:.1f}', 46, val, 26, True) + texte(f'{x + 84:.1f}', 70, lib, 14) + texte(f'{x + 84:.1f}', 92, sous, 13, False, GRIS_TXT))
    BW2 = W - 330
    sm += texte(0, 152, 'Ventes de logements neufs face au besoin en libre et haut de gamme, par an', 15, True)
    for k_, (lib, var) in enumerate([('réservations (promotion)', '_ecln_reservations'), ('besoin libre et haut de gamme', '_lib')]):
        coul = f'⟦IF({var} = _mx, "{VERT}", "{GRIS_CL}")⟧'   # vert : la plus grande valeur
        y = 170 + k_ * 50
        sm += (texte(0, y + 22, lib, 14) + f"<rect x='230' y='{y + 5}' width='{BW2}' height='24' rx='6' fill='#F0F1F2'/>"
               + f"<rect x='230' y='{y + 5}' width='⟦{n(f'{BW2} * DIVIDE({var}, _mx)')}⟧' height='24' rx='6' fill='{coul}'/>"
               + texte(W, y + 22, f'⟦{fr10(var)}⟧', 15, True, GRIS, 'end'))
    sm += texte(0, 292, f'Prix au m² : neuf ⟦{fr100("_ecln_prix_m2_collectif")}⟧{NNBSP}€, ancien (DVF, médiane) ⟦{fr100("_prix_m2_appartement")}⟧{NNBSP}€'
                f' · ⟦_mil⟧, quatre derniers trimestres.⟦IF(_rep = 1, " Pas de chiffre sous le département : ceux de " & _ns & ".", "")⟧', 13, False, GRIS)
    m(D_IMG, 'Image marché du neuf', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_ecln_reservations)'), None,
      "« Marché du neuf » (ECLN, quatre derniers trimestres) : réservations, mises en vente, stock et délai d'écoulement, prix moyens ; "
      "réservations face au besoin en libre et haut de gamme. Département et au-dessus : pour un EPCI ou une zone d'emploi, le département.")
    MARCHES.append(('neuf', 'Combien de logements neufs se vendent ?', 'cle', 'marche_neuf', 'Image marché du neuf',
                    'Enquête ECLN (SDES) : ventes aux particuliers des programmes de cinq logements ou plus ; métropole seulement.'))

if 'eptb_prix_maison' in COLS_IND:
    V.TAILLES['maison_neuve'] = (466, 300)
    W, H = V.TAILLES['maison_neuve']
    vm = repli(['eptb_prix_maison', 'eptb_prix_terrain', 'eptb_surface_terrain']) + [
        f'VAR _fM = {france("SUM(Indicateurs[eptb_prix_maison])")}', f'VAR _fT = {france("SUM(Indicateurs[eptb_prix_terrain])")}',
        f'VAR _mil = {mil("indicateurs", "eptb_prix_maison")}', 'VAR _mx = MAX(MAX(_eptb_prix_maison, _fM), 1)']
    tw = (W - 12) / 2
    sm = (f"<rect x='0' y='0' width='{tw:.0f}' height='112' rx='14' fill='{FOND}'/>" + pastille('maison', 36, 40, 22, VERT, '#FFFFFF', 18)
          + texte(68, 46, f'⟦{fr100("_eptb_prix_maison")}⟧{NNBSP}€', 22, True) + texte(16, 80, 'maison construite', 14)
          + texte(16, 100, 'prix moyen, hors terrain', 12, False, GRIS_TXT)
          + f"<rect x='{tw + 12:.0f}' y='0' width='{tw:.0f}' height='112' rx='14' fill='{FOND}'/>" + pastille('carte', tw + 48, 40, 22, VERT, '#FFFFFF', 18)
          + texte(f'{tw + 80:.0f}', 46, f'⟦{fr100("_eptb_prix_terrain")}⟧{NNBSP}€', 22, True) + texte(f'{tw + 28:.0f}', 80, 'terrain à bâtir', 14)
          + texte(f'{tw + 28:.0f}', 100, f'⟦{fr10("_eptb_surface_terrain")}⟧{NNBSP}m² en moyenne', 12, False, GRIS_TXT)
          + texte(0, 146, 'Comparé à la France', 15, True))
    for k_, (lib, a, f_) in enumerate([('maison', '_eptb_prix_maison', '_fM'), ('terrain', '_eptb_prix_terrain', '_fT')]):
        y = 160 + k_ * 50
        sm += (texte(0, y + 16, f'{lib} : ⟦_ns⟧', 13) + texte(W, y + 16, f'⟦{fr100(a)}⟧{NNBSP}€ · France ⟦{fr100(f_)}⟧{NNBSP}€', 13, True, GRIS, 'end')
               + f"<rect x='0' y='{y + 24}' width='⟦{n(f'{W} * DIVIDE({a}, MAX({a}, {f_}))')}⟧' height='10' rx='5' fill='⟦IF({a} >= {f_}, \"{VERT}\", \"{GRIS}\")⟧'/>"
               + f"<rect x='0' y='{y + 36}' width='⟦{n(f'{W} * DIVIDE({f_}, MAX({a}, {f_}))')}⟧' height='6' rx='3' fill='⟦IF({f_} > {a}, \"{VERT}\", \"{GRIS_CL}\")⟧'/>")
    sm += texte(0, 278, f'Enquête ⟦_mil⟧ : terrains achetés et maisons construites par des particuliers.', 12, False, GRIS_TXT) + \
        mention(0, 296, W, 'Publié par région seulement : chiffres de', 12)
    m(D_IMG, 'Image maison neuve', uri('\n'.join(vm), S(ouvre(W, H + 4) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_eptb_prix_maison)'), None,
      "« Que coûte une maison neuve ? » (EPTB) : prix moyen de la maison et du terrain, surface du terrain, comparés à la France ; "
      "publié par région : pour un département, une zone d'emploi ou un EPCI, la région.")
    V.TAILLES['maison_neuve'] = (466, 304)
    MARCHES.append(('maison', 'Que coûte une maison neuve ?', 'maison', 'maison_neuve', 'Image maison neuve',
                    'Coût total terrain et maison non publié ; il ne se déduit pas des moyennes.'))

if 'demandes_logement_social' in COLS_IND:
    V.TAILLES['demande_sociale'] = (466, 300)
    W, H = V.TAILLES['demande_sociale']
    vm = repli(['demandes_logement_social', 'attributions_logement_social'], ('_idT', '_idD', '_idR')) + [
        'VAR _r = DIVIDE(_demandes_logement_social, _attributions_logement_social)',
        'VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = IF(_rep = 1, 2, SWITCH(_niv, "France", 1, "Région", 2, 3))',
        'VAR _l1 = ' + V.court('_ns'), 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"',
        'VAR _ratio = DIVIDE(SUM(Indicateurs[demandes_logement_social]), SUM(Indicateurs[attributions_logement_social]))',
        f'VAR _r1 = _r', f'VAR _r2 = IF(_nb = 3, {par("DIVIDE(SUM(Indicateurs[demandes_logement_social]), SUM(Indicateurs[attributions_logement_social]))")}, '
                         f'{france("DIVIDE(SUM(Indicateurs[demandes_logement_social]), SUM(Indicateurs[attributions_logement_social]))")})',
        f'VAR _r3 = {france("DIVIDE(SUM(Indicateurs[demandes_logement_social]), SUM(Indicateurs[attributions_logement_social]))")}',
        'VAR _rx = MAX(MAX(_r1, _r2), _r3)', 'VAR _bs = [_Produit 1 (brut)]', f'VAR _mil = {mil("indicateurs", "demandes_logement_social")}']
    tw = (W - 12) / 2
    sm = (f"<rect x='0' y='0' width='{tw:.0f}' height='100' rx='14' fill='{FOND}'/>" + pastille('menages', 36, 38, 22, VERT, '#FFFFFF', 18)
          + texte(68, 44, f'⟦{fr10("_demandes_logement_social")}⟧', 22, True) + texte(16, 76, 'demandes en cours', 14)
          + texte(16, 92, 'au 31 décembre ⟦_mil⟧', 12, False, GRIS_TXT)
          + f"<rect x='{tw + 12:.0f}' y='0' width='{tw:.0f}' height='100' rx='14' fill='{FOND}'/>" + pastille('cle', tw + 48, 38, 22, VERT, '#FFFFFF', 18)
          + texte(f'{tw + 80:.0f}', 44, f'⟦{fr10("_attributions_logement_social")}⟧', 22, True) + texte(f'{tw + 28:.0f}', 76, 'attributions', 14)
          + texte(f'{tw + 28:.0f}', 92, 'dans l’année', 12, False, GRIS_TXT)
          + texte(0, 132, 'Demandes pour une attribution', 15, True))
    for i in (1, 2, 3):
        y = 142 + (i - 1) * 40
        coul = f'⟦IF(_r{i} = _rx, "{VERT}", "{GRIS if i == 1 else GRIS_CL}")⟧'   # vert : la plus grande valeur
        sm += (f"⟦IF(_nb >= {i}, " + S(texte(0, y + 16, f'⟦_l{i}⟧', 13, i == 1) + texte(W, y + 16, f'⟦{fr(f"_r{i}", 1)}⟧', 14, True, GRIS, 'end')
                                         + f"<rect x='0' y='{y + 22}' width='{W}' height='10' rx='5' fill='#F0F1F2'/>"
                                         + f"<rect x='0' y='{y + 22}' width='⟦{n(f'{W} * DIVIDE(_r{i}, _rx)')}⟧' height='10' rx='5' fill='{coul}'/>") + ')⟧')
    sm += (texte(0, 284, f'Besoin en logements sociaux : ⟦{fr10("_bs")}⟧ par an (page En synthèse).', 12, False, GRIS)
           + mention(0, 300, W, 'Pas publié à ce niveau : chiffres de', 12))
    m(D_IMG, 'Image demande sociale', uri('\n'.join(vm), S(ouvre(W, H + 4) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_demandes_logement_social)'), None,
      "« Pression sur le logement social » (SNE) : demandes en cours, attributions de l'année, demandes pour une attribution comparées "
      "au parent et à la France, et besoin en logements sociaux.")
    V.TAILLES['demande_sociale'] = (466, 304)
    MARCHES.append(('social', 'Pression sur le logement social', 'menages', 'demande_sociale', 'Image demande sociale',
                    'SNE : demande comptée dans la commune demandée en premier choix.'))
    # phrase du bloc « Quels produits ? » (page En synthèse) : la demande en cours
    m(D_SY, 'Phrase produits', f'''
VAR _v = SUM(Indicateurs[logements_sociaux_mis_en_service])
VAR _s = [_Produit 1 (brut)]
VAR _e = _s - _v
VAR _d = SUM(Indicateurs[demandes_logement_social])
VAR _a = SUM(Indicateurs[attributions_logement_social])
VAR _dm = IF(_d > 0 && _a > 0, {fr100("_d")} & " demandes, " & {fr("DIVIDE(_d, _a)", 1)} & " par attribution.")
RETURN IF({UN} && NOT ISBLANK(_v) && NOT ISBLANK(_s),
    IF(ISBLANK(_dm),
        "On livre " & {fr10("_v")} & " logements sociaux par an pour un besoin de " & {fr10("_s")}
            & IF(_e > 0, " : il en manque " & {fr10("_e")} & ".", " : le besoin social est couvert."),
        "On livre " & {fr10("_v")} & " logements sociaux par an" & IF(_e > 0, ", il en faut " & {fr10("_s")}, " : besoin couvert")
            & " ; " & _dm))''',
      None, "Phrase sous « Quels produits ? » : logements sociaux mis en service (RPLS) face au besoin social ; demandes de logement social "
      "en cours et demandes par attribution (SNE).")

# ======================================================================================== lot B6 : argiles
ARGILES = 'argiles_part_moyenne_forte' in COLS_IND
if ARGILES:
    V.TAILLES['argiles'] = (643, 150)
    W, H = V.TAILLES['argiles']
    va = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
          'VAR _l1 = ' + V.court('SELECTEDVALUE(Territoires[nom])'), 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"',
          'VAR _f = DIVIDE(SUM(Indicateurs[argiles_part_forte]), 100)', 'VAR _a1 = DIVIDE(SUM(Indicateurs[argiles_part_moyenne_forte]), 100)',
          f'VAR _a2 = IF(_nb = 3, {par("DIVIDE(SUM(Indicateurs[argiles_part_moyenne_forte]), 100)")}, {france("DIVIDE(SUM(Indicateurs[argiles_part_moyenne_forte]), 100)")})',
          f'VAR _a3 = {france("DIVIDE(SUM(Indicateurs[argiles_part_moyenne_forte]), 100)")}', 'VAR _ax = MAX(MAX(_a1, _a2), _a3)']
    sa = (f"<rect x='0' y='0' width='290' height='{H}' rx='14' fill='{FOND}'/>" + pastille('maison', 44, 48, 26, VERT, '#FFFFFF', 22)
          + texte(84, 54, f'⟦{pct("_a1")}⟧', 28, True) + texte(16, 96, 'de la surface en exposition', 15) + texte(16, 116, 'moyenne ou forte', 15)
          + texte(16, 138, f'dont ⟦{pct("_f")}⟧ en exposition forte', 13, False, GRIS_TXT)
          + texte(306, 16, 'Exposition moyenne ou forte, part de la surface', 13, True))
    for i in (1, 2, 3):
        y = 24 + (i - 1) * 42
        coul = f'⟦IF(_a{i} = _ax, "{VERT}", "{GRIS if i == 1 else GRIS_CL}")⟧'   # vert : la plus grande valeur
        sa += (f"⟦IF(_nb >= {i}, " + S(texte(306, y + 16, f'⟦_l{i}⟧', 13, i == 1) + texte(W, y + 16, f'⟦{pct(f"_a{i}")}⟧', 14, True, GRIS, 'end')
                                         + f"<rect x='306' y='{y + 22}' width='{W - 306}' height='10' rx='5' fill='#F0F1F2'/>"
                                         + f"<rect x='306' y='{y + 22}' width='⟦{n(f'{W - 306} * DIVIDE(_a{i}, _ax)')}⟧' height='10' rx='5' fill='{coul}'/>") + ')⟧')
    m(D_IMG, 'Image argiles', uri('\n'.join(va), S(ouvre(W, H) + sa + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
      "« Sols argileux » : part de la surface en exposition moyenne ou forte au retrait-gonflement des argiles (carte 2026), dont "
      "forte ; comparée au parent et à la France. Vide pour Paris et les DOM (pas de carte).")
    m(D_SY, 'Phrase forme', f"""
VAR _mm = {MEC}
VAR _mc = {MEC_C}
VAR _bm = [Besoin maisons]
VAR _bc = [Besoin collectif]
VAR _f = DIVIDE(SUM(Indicateurs[argiles_part_forte]), 100)
RETURN IF({UN} && NOT ISBLANK(_bm) && _mm + _mc > 0,
    IF(_f >= {para("seuil_argiles_forte")},
        "On commence " & {fr10("_mm")} & " maisons par an pour un besoin de " & {fr10("_bm")} & " ; argiles : " & {pct("_f")}
            & " de la surface en exposition forte.",
        "On commence " & {fr10("_mm")} & " maisons par an (" & {mil("indicateurs", "commences_maisons_3ans")} & ") pour un besoin de "
            & {fr10("_bm")} & ", et " & {fr10("_mc")} & " logements collectifs pour " & {fr10("_bc")} & "."))""", None,
      "Phrase sous « Collectif ou maisons ? » : mises en chantier par an 2022-2024 de chaque forme, face au besoin de cette forme ; "
      "si l'exposition forte aux argiles dépasse le seuil (paramètre), elle est signalée à la place du collectif.")

# ======================================================================================== lot B5 : foncier
def comparaison(vals, titre, y0, fmt, W):
    """Trois barres : territoire choisi (libellé gras, gris foncé), parent, France ; la plus grande en vert. vals = (_v1, _v2, _v3)."""
    sv = texte(0, y0, titre, 15, True)
    for i in (1, 2, 3):
        y = y0 + 10 + (i - 1) * 40
        coul = f'⟦IF({vals[i - 1]} = _vx, "{VERT}", "{GRIS if i == 1 else GRIS_CL}")⟧'
        sv += (f"⟦IF(_nb >= {i}, " + S(texte(0, y + 16, f'⟦_l{i}⟧', 13, i == 1) + texte(W, y + 16, f'⟦{fmt(vals[i - 1])}⟧', 14, True, GRIS, 'end')
                                         + f"<rect x='0' y='{y + 22}' width='{W}' height='10' rx='5' fill='#F0F1F2'/>"
                                         + f"<rect x='0' y='{y + 22}' width='⟦{n(f'{W} * DIVIDE({vals[i - 1]}, _vx)')}⟧' height='10' rx='5' fill='{coul}'/>") + ')⟧')
    return sv


def tuile(x, w, ico, val, lib, sous):
    return (f"<rect x='{x:.0f}' y='0' width='{w:.0f}' height='100' rx='14' fill='{FOND}'/>" + pastille(ico, x + 36, 38, 22, VERT, '#FFFFFF', 18)
            + texte(f'{x + 68:.0f}', 44, val, 22, True) + texte(f'{x + 16:.0f}', 76, lib, 14) + texte(f'{x + 16:.0f}', 92, sous, 12, False, GRIS_TXT))


TROIS = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
         'VAR _l1 = ' + V.court('SELECTEDVALUE(Territoires[nom])'), 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _l3 = "France"']


def trois(expr):
    """_v1, _v2, _v3 (territoire, parent ou France, France) et _vx (la plus grande)."""
    return TROIS + [f'VAR _v1 = {expr}', f'VAR _v2 = IF(_nb = 3, {par(expr)}, {france(expr)})', f'VAR _v3 = {france(expr)}',
                    'VAR _vx = MAX(MAX(_v1, IF(_nb >= 2, _v2, 0)), IF(_nb >= 3, _v3, 0))']


if 'conso_espaces_habitat_ha' in COLS_IND:
    V.TAILLES['foncier'] = (466, 300)
    W, H = V.TAILLES['foncier']
    vf = trois('SUM(Indicateurs[conso_espaces_m2_par_logement])') + [
        'VAR _ha = SUM(Indicateurs[conso_espaces_habitat_ha])', f'VAR _mil = {mil("indicateurs", "conso_espaces_habitat_ha")}',
        f'VAR _mil2 = {mil("indicateurs", "conso_espaces_m2_par_logement")}',
        'VAR _na = IFERROR(VALUE(RIGHT(_mil, 4)) - VALUE(LEFT(_mil, 4)) + 1, BLANK())']
    tw = (W - 12) / 2
    sf = (tuile(0, tw, 'feuille', f'⟦{fr("_ha", 0)}⟧{NNBSP}ha', 'consommés pour l’habitat', f'⟦_mil⟧ · ⟦{fr("DIVIDE(_ha, _na)", 0)}⟧{NNBSP}ha par an')
          + tuile(tw + 12, tw, 'maison', f'⟦{fr("_v1", 0)}⟧{NNBSP}m²', 'par logement commencé', '⟦_mil2⟧, espaces consommés')
          + comparaison(('_v1', '_v2', '_v3'), 'Espace consommé par logement commencé', 132, lambda v: fr(v, 0) + f' & "{NNBSP}m²"', W)
          + texte(0, 290, 'Objectif ZAN : consommation 2021-2031 divisée par deux par rapport à 2011-2021.', 12, False, GRIS_TXT))
    m(D_IMG, 'Image foncier', uri('\n'.join(vf), S(ouvre(W, H + 4) + sf + '</svg>'), f'{UN} && NOT ISBLANK(_ha)'), None,
      "« Foncier » (Cerema) : espaces naturels, agricoles et forestiers consommés pour l'habitat (cumul), et m² consommés par logement "
      "commencé, comparés au parent et à la France.")
    V.TAILLES['foncier'] = (466, 304)
    MARCHES.append(('foncier', 'Combien d’espace consomme l’habitat ?', 'feuille', 'foncier', 'Image foncier',
                    'Cerema, fichiers fonciers : destination habitat seule, sans le mixte.'))

# ======================================================================================== lot B8 : prêts à taux zéro
if 'ptz_nb' in COLS_IND:
    V.TAILLES['ptz'] = (466, 300)
    W, H = V.TAILLES['ptz']
    vp = repli(['ptz_nb', 'ptz_neuf', 'ptz_ancien'], ('_idT', '_idD', '_idR')) + [
        f'VAR _acc = {_sur_id("_s", "[_Produit 3 (brut)]")}', f'VAR _mil = {mil("indicateurs", "ptz_nb")}',
        'VAR _px = MAX(_ptz_neuf, _acc)']
    tw = (W - 12) / 2
    sp = (tuile(0, tw, 'euro', f'⟦{fr10("_ptz_nb")}⟧', 'prêts à taux zéro', 'émis en ⟦_mil⟧, au moins')
          + tuile(tw + 12, tw, 'cle', f'⟦{fr10("_ptz_neuf")}⟧', 'pour un logement neuf', f'ancien : ⟦{fr10("_ptz_ancien")}⟧')
          + texte(0, 132, 'PTZ neufs face au besoin en accession aidée', 15, True))
    for k_, (lib, var) in enumerate([('PTZ neufs, ⟦_mil⟧', '_ptz_neuf'), ('besoin en accession aidée, par an', '_acc')]):
        y = 142 + k_ * 44
        sp += (texte(0, y + 16, lib, 13, k_ == 0) + texte(W, y + 16, f'⟦IF({var} > 0, {fr10(var)}, "sans objet ici")⟧', 14, True, GRIS, 'end')
               + f"<rect x='0' y='{y + 22}' width='{W}' height='10' rx='5' fill='#F0F1F2'/>"
               + f"<rect x='0' y='{y + 22}' width='⟦{n(f'{W} * DIVIDE({var}, _px)')}⟧' height='10' rx='5' fill='⟦IF({var} = _px, \"{VERT}\", \"{GRIS_CL}\")⟧'/>")
    sp += (texte(0, 256, 'Communes publiées seulement (11 prêts ou plus) : environ la moitié', 12, False, GRIS_TXT)
           + texte(0, 274, 'des prêts manque, les chiffres sont des minimums.', 12, False, GRIS_TXT)
           + mention(0, 296, W, 'Pas publié à ce niveau : chiffres de', 12))
    m(D_IMG, 'Image PTZ', uri('\n'.join(vp), S(ouvre(W, H + 4) + sp + '</svg>'), f'{UN} && NOT ISBLANK(_ptz_nb)'), None,
      "« Prêts à taux zéro » (SGFGAS) : prêts émis la dernière année publiée, neuf et ancien, face au besoin en accession aidée ; "
      "communes publiées seulement (minimums) ; sinon le département ou la région, signalé.")
    V.TAILLES['ptz'] = (466, 304)
    MARCHES.append(('ptz', 'Prêts à taux zéro et accession aidée', 'euro', 'ptz', 'Image PTZ',
                    'Base PTZ (SGFGAS), 2021 : dernière année publiée ; règles changées depuis.'))

# ================================================================================================= contrôles du lot B
# chiffres lus dans les fichiers publiés (2 décembre 2026) : une source qui change de structure ou de millésime se voit ici
_bp = 'CALCULATE(SUM(Besoins_periode[besoin_construction]), Besoins_periode[periode] = "2020-2030", Besoins_periode[scenario] = "{}")'
_lb = [
    (B.SCENARIOS, 42, 'Besoin France 2020-2030, scénario central', 296817, 'ROUND(' + _s('FR', _bp.format('central')) + ', 0)'),
    (B.SCENARIOS, 43, 'Besoin Gironde 2020-2030, scénario bas', 14021, 'ROUND(' + _s('DEP-33', _bp.format('bas')) + ', 0)'),
    (B.SCENARIOS, 44, 'Lignes de Besoins_periode France 2020-2030 (une par scénario)', 3,
     'CALCULATE(COUNTROWS(Besoins_periode), REMOVEFILTERS(Territoires), TREATAS({"FR"}, Territoires[id]), Besoins_periode[periode] = "2020-2030")'),
    (RP2012_TAILLE, 45, 'Ménages Gironde 2012 (recensement)', 668201, 'ROUND(' + _s('DEP-33', 'SUM(Indicateurs[menages_debut])') + ', 0)'),
    (ECLN, 46, 'Logements neufs réservés Gironde (ECLN, quatre trimestres)', 2158, _s('DEP-33', 'SUM(Indicateurs[ecln_reservations])')),
    ('demandes_logement_social' in COLS_IND, 47, 'Demandes de logement social en cours, France', 2889536,
     _s('FR', 'SUM(Indicateurs[demandes_logement_social])')),
    ('eptb_prix_maison' in COLS_IND, 48, 'Prix moyen d’une maison construite, France (EPTB, €)', 222099,
     'ROUND(' + _s('FR', 'SUM(Indicateurs[eptb_prix_maison])') + ', 0)'),
    (ARGILES, 49, 'Surface en exposition moyenne ou forte aux argiles, Gironde (‰)', 674,
     'ROUND(' + _s('DEP-33', 'SUM(Indicateurs[argiles_part_moyenne_forte])') + ' * 10, 0)'),
    ('conso_espaces_m2_par_logement' in COLS_IND, 50, 'Espace consommé par logement commencé, France (m²)', 428,
     'ROUND(' + _s('FR', 'SUM(Indicateurs[conso_espaces_m2_par_logement])') + ', 0)'),
    ('ptz_neuf' in COLS_IND, 51, 'PTZ neufs émis en 2021, Gironde', 1036, _s('DEP-33', 'SUM(Indicateurs[ptz_neuf])')),
]
B.CONTROLES += [c[1:] for c in _lb if c[0]]


# ======================================================================================== v6 : blocs plus visuels
# Pages Marchés et Climat (retours de l'équipe projet sur la v6, 2-3 décembre 2026) : même modèle dans chaque bloc de Marchés (un grand
# chiffre, son libellé, une ligne de contexte, puis un visuel : barres larges, rangée de pictogrammes) ; comparaison avec la France
# seulement (plus de territoire parent dans les petits blocs). Les mesures ci-dessous remplacent celles du même nom plus haut.
from svg_dax import lit as _lit


def heros(val, lib, ctx, x=0):
    """Grand chiffre (44), libellé (17), ligne de contexte (14)."""
    return texte(x, 42, val, 44, True) + texte(x, 70, lib, 17) + texte(x, 94, ctx, 14, False, GRIS_NOTE)


def barres(rows, y0, W, fmt, pas=46, ep=14, x0=0):
    """Barres horizontales lisibles. rows : (libellé, variable DAX, condition DAX d'affichage ou None, territoire choisi ?) ;
    la plus grande valeur en vert, sinon territoire en gris foncé et France en gris clair."""
    vx = rows[0][1]
    for r_ in rows[1:]:
        vx = f'MAX({vx}, {r_[1]})'
    sv = ''
    for k_, (lib, var, cond, terr) in enumerate(rows):
        y = y0 + k_ * pas
        coul = f'⟦IF({var} >= {vx}, "{VERT}", "{GRIS if terr else GRIS_CL}")⟧'
        frag = (texte(x0, y + 16, lib, 14, terr) + texte(x0 + W, y + 16, f'⟦{fmt(var)}⟧', 17, True, GRIS, 'end')
                + f"<rect x='{x0}' y='{y + 24}' width='{W}' height='{ep}' rx='{ep / 2:g}' fill='#F0F1F2'/>"
                + f"<rect x='{x0}' y='{y + 24}' width='⟦{n(f'{W} * DIVIDE({var}, {vx})')}⟧' height='{ep}' rx='{ep / 2:g}' fill='{coul}'/>")
        sv += f'⟦IF({cond}, {S(frag)})⟧' if cond else frag
    return sv


_NOM_T = V.court('SELECTEDVALUE(Territoires[nom])')

# --------------------------------------------------------------------------------------------- marché du neuf (992 x 300)
if ECLN:
    W, H = V.TAILLES['marche_neuf']
    cols = ['ecln_reservations', 'ecln_mises_en_vente', 'ecln_encours', 'ecln_delai_ecoulement', 'ecln_prix_m2_collectif', 'ecln_prix_maison',
            'prix_m2_appartement']
    vm = repli(cols, ('_idT', '_idD', '_idR')) + [
        f'VAR _lib = {_sur_id("_s", "[_Produit 4 (brut)] + [_Produit 5 (brut)]")}',
        'VAR _mx = MAX(_ecln_reservations, _lib)', f'VAR _mil = {mil("indicateurs", "ecln_reservations")}']
    L = 600
    sm = heros(f'⟦{fr10("_ecln_reservations")}⟧', 'logements neufs vendus en un an (réservations)',
               f'mis en vente : ⟦{fr10("_ecln_mises_en_vente")}⟧, en stock : ⟦{fr10("_ecln_encours")}⟧ · ⟦_mil⟧')
    sm += texte(0, 134, 'Ventes face au besoin en marché libre, par an', 17, True)
    for k_, (lib, var) in enumerate([('ventes de logements neufs', '_ecln_reservations'), ('besoin en libre et haut de gamme', '_lib')]):
        y = 150 + k_ * 66
        coul = f'⟦IF({var} = _mx, "{VERT}", "{GRIS if k_ == 0 else GRIS_CL}")⟧'
        sm += (texte(0, y + 18, lib, 17) + texte(L, y + 20, f'⟦{fr10(var)}⟧', 22, True, GRIS, 'end')
               + f"<rect x='0' y='{y + 28}' width='{L}' height='24' rx='8' fill='#F0F1F2'/>"
               + f"<rect x='0' y='{y + 28}' width='⟦{n(f'{L} * DIVIDE({var}, _mx)')}⟧' height='24' rx='8' fill='{coul}'/>")
    sm += texte(0, 294, '⟦IF(_rep = 1, "Pas de chiffre sous le département : ceux de " & _ns & ".", "")⟧', 12, False, GRIS_TXT)
    X, TW = 640, W - 640
    for y, ico, val, lib, sous in [
            (0, 'horloge', f'⟦{fr("_ecln_delai_ecoulement", 0)}⟧ mois', 'pour vendre le stock', 'délai d’écoulement au rythme des ventes'),
            (156, 'euro', f'⟦{fr100("_ecln_prix_m2_collectif")}⟧{NNBSP}€/m²', f'appartement neuf (ancien : ⟦{fr100("_prix_m2_appartement")}⟧{NNBSP}€)',
             f'⟦IF(_ecln_prix_maison > 0, "maison neuve : " & {fr100("_ecln_prix_maison")} & "{NNBSP}€", "")⟧')]:
        sm += (f"<rect x='{X}' y='{y}' width='{TW}' height='140' rx='14' fill='{FOND}'/>" + pastille(ico, X + 44, y + 46, 26, VERT, '#FFFFFF', 22)
               + texte(X + 84, y + 56, val, 28, True) + texte(X + 20, y + 98, lib, 17) + texte(X + 20, y + 122, sous, 14, False, GRIS_NOTE))
    m(D_IMG, 'Image marché du neuf', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_ecln_reservations)'), None,
      "« Marché du neuf » (ECLN, quatre derniers trimestres) : réservations face au besoin en libre et haut de gamme (barres), mises "
      "en vente, stock, délai d'écoulement, prix moyens. Département et au-dessus : pour un EPCI ou une zone d'emploi, le département.")

# --------------------------------------------------------------------------------------------- maison neuve (466 x 304)
if 'eptb_prix_maison' in COLS_IND:
    W, H = V.TAILLES['maison_neuve']
    vm = repli(['eptb_prix_maison', 'eptb_prix_terrain', 'eptb_surface_terrain']) + [
        f'VAR _fM = {france("SUM(Indicateurs[eptb_prix_maison])")}', f'VAR _fT = {france("SUM(Indicateurs[eptb_prix_terrain])")}',
        f'VAR _mil = {mil("indicateurs", "eptb_prix_maison")}']
    EUR = lambda v: fr100(v) + f' & "{NNBSP}€"'
    pasF = '_s <> "FR"'
    sm = (heros(f'⟦{fr100("_eptb_prix_maison")}⟧{NNBSP}€', 'maison neuve, prix moyen hors terrain',
                f'terrain à bâtir : ⟦{fr100("_eptb_prix_terrain")}⟧{NNBSP}€ pour ⟦{fr10("_eptb_surface_terrain")}⟧{NNBSP}m² en moyenne')
          + barres([('maison, ⟦_ns⟧', '_eptb_prix_maison', None, True), ('maison, France', '_fM', pasF, False)], 112, W, EUR, pas=38, ep=12)
          + barres([('terrain, ⟦_ns⟧', '_eptb_prix_terrain', None, True), ('terrain, France', '_fT', pasF, False)], 196, W, EUR, pas=38, ep=12)
          + texte(0, 294, '⟦IF(_rep = 1, IF(_s = "FR", "Pas de chiffre pour cette région : moyennes de la France, enquête " & _mil & ".", '
                          '"Chiffres de la région " & _ns & ", enquête " & _mil & "."), "Enquête " & _mil & ", maisons construites par des '
                          'particuliers.")⟧', 12, False, GRIS_TXT))
    m(D_IMG, 'Image maison neuve', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_eptb_prix_maison)'), None,
      "« Que coûte une maison neuve ? » (EPTB) : prix moyen de la maison et du terrain, surface du terrain, comparés à la France ; "
      "publié par région : pour un département, une zone d'emploi ou un EPCI, la région.")

# --------------------------------------------------------------------------------------------- demande sociale (466 x 304)
if 'demandes_logement_social' in COLS_IND:
    W, H = V.TAILLES['demande_sociale']
    RS = 'DIVIDE(SUM(Indicateurs[demandes_logement_social]), SUM(Indicateurs[attributions_logement_social]))'
    vm = repli(['demandes_logement_social', 'attributions_logement_social'], ('_idT', '_idD', '_idR')) + [
        'VAR _r = DIVIDE(_demandes_logement_social, _attributions_logement_social)', f'VAR _rf = {france(RS)}',
        'VAR _k = MIN(ROUND(_r, 0), 12)', f'VAR _mil = {mil("indicateurs", "demandes_logement_social")}']
    sm = heros(f'⟦{fr("_r", 1)}⟧', 'demandes de logement social pour une attribution',
               f'⟦{fr10("_demandes_logement_social")}⟧ demandes en cours, ⟦{fr10("_attributions_logement_social")}⟧ attributions (⟦_mil⟧)')
    for i in range(12):   # une demande = un rond ; en vert, celle qui obtient un logement
        cx = 14 + i * 37
        rond = f"<circle cx='{cx}' cy='128' r='14' fill='{VERT if i == 0 else GRIS_CL}'/>" + picto('personne', cx - 8, 120, 16, '#FFFFFF', 2.6)
        sm += f'⟦IF(_k > {i}, {_lit(rond)}, "")⟧'
    sm += (texte(452, 134, '⟦IF(ROUND(_r, 0) > 12, "…", "")⟧', 17, True)
           + texte(0, 168, f'⟦IF(_r >= 1.5, "Sur " & {fr("ROUND(_r, 0)", 0)} & " demandes, une seule obtient un logement dans l’année.", "")⟧',
                   14, False, GRIS_NOTE)
           + barres([('⟦' + V.court('_ns') + '⟧', '_r', None, True), ('France', '_rf', '_s <> "FR"', False)], 186, W, lambda v: fr(v, 1), pas=44)
           + mention(0, 294, W, 'Pas publié à ce niveau : chiffres de', 12))
    m(D_IMG, 'Image demande sociale', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_demandes_logement_social)'), None,
      "« Pression sur le logement social » (SNE) : demandes pour une attribution (un rond par demande, en vert celle qui aboutit), "
      "demandes en cours et attributions de l'année, comparées à la France.")

# --------------------------------------------------------------------------------------------- foncier (466 x 304)
if 'conso_espaces_habitat_ha' in COLS_IND:
    W, H = V.TAILLES['foncier']
    E = 'SUM(Indicateurs[conso_espaces_m2_par_logement])'
    vf = [f'VAR _v1 = {E}', f'VAR _v3 = {france(E)}', 'VAR _idT = SELECTEDVALUE(Territoires[id])',
          'VAR _ha = SUM(Indicateurs[conso_espaces_habitat_ha])', f'VAR _mil = {mil("indicateurs", "conso_espaces_habitat_ha")}',
          f'VAR _mil2 = {mil("indicateurs", "conso_espaces_m2_par_logement")}',
          'VAR _na = IFERROR(VALUE(RIGHT(_mil, 4)) - VALUE(LEFT(_mil, 4)) + 1, BLANK())']
    sf = (heros(f'⟦{fr("_v1", 0)}⟧{NNBSP}m²', 'd’espace consommé par logement commencé',
                f'⟦{fr("_ha", 0)}⟧{NNBSP}ha pris pour l’habitat (⟦_mil⟧), ⟦{fr("DIVIDE(_ha, _na)", 0)}⟧{NNBSP}ha par an')
          + barres([('⟦' + _NOM_T + '⟧', '_v1', None, True), ('France', '_v3', '_idT <> "FR"', False)], 116, W,
                   lambda v: fr(v, 0) + f' & "{NNBSP}m²"')
          + texte(0, 236, 'Objectif ZAN : consommation 2021-2031 divisée par deux', 14, False, GRIS_NOTE)
          + texte(0, 256, 'par rapport à 2011-2021.', 14, False, GRIS_NOTE)
          + texte(0, 294, 'Cerema, fichiers fonciers : m² par logement commencé ⟦_mil2⟧.', 12, False, GRIS_TXT))
    m(D_IMG, 'Image foncier', uri('\n'.join(vf), S(ouvre(W, H) + sf + '</svg>'), f'{UN} && _ha > 0 && _v1 > 0'), None,
      "« Foncier » (Cerema) : m² d'espaces naturels, agricoles et forestiers consommés par logement commencé, comparés à la France, "
      "et surface consommée pour l'habitat.")

# --------------------------------------------------------------------------------------------- prêts à taux zéro (466 x 304)
if 'ptz_nb' in COLS_IND:
    W, H = V.TAILLES['ptz']
    vp = repli(['ptz_nb', 'ptz_neuf', 'ptz_ancien'], ('_idT', '_idD', '_idR')) + [
        f'VAR _acc = {_sur_id("_s", "[_Produit 3 (brut)]")}', f'VAR _mil = {mil("indicateurs", "ptz_nb")}',
        'VAR _pn = DIVIDE(_ptz_neuf, _ptz_neuf + _ptz_ancien)']
    acc = barres([('PTZ neufs, ⟦_mil⟧', '_ptz_neuf', None, True), ('besoin en accession aidée, par an', '_acc', None, False)], 192, W, fr10, pas=44)
    sp = (heros(f'⟦{fr10("_ptz_neuf")}⟧', 'prêts à taux zéro pour un logement neuf en ⟦_mil⟧',
                f'⟦{fr10("(_ptz_ancien + 0)")}⟧ dans l’ancien, ⟦{fr10("_ptz_nb")}⟧ au total, au moins')
          + texte(0, 128, 'Neuf ou ancien', 14, True)
          + f"<rect x='0' y='138' width='{W}' height='22' rx='8' fill='{GRIS_CL}'/>"
          + f"<rect x='0' y='138' width='⟦{n(f'{W} * _pn')}⟧' height='22' rx='8' fill='{VERT}'/>"
          + texte(0, 180, f'neuf ⟦{pct("_pn")}⟧', 14, True) + texte(W, 180, f'ancien ⟦{pct("1 - _pn")}⟧', 14, False, GRIS, 'end')
          + f'⟦IF(_acc > 0, {S(acc)}, {_lit(texte(0, 220, "Besoin en accession aidée : sans objet ici (voir En synthèse).", 14, False, GRIS_NOTE))})⟧'
          + texte(0, 294, '⟦IF(_rep = 1, "Chiffres de " & _ns & " ; communes publiées seulement : des minimums.", "Communes publiées seulement : des minimums.")⟧', 12, False, GRIS_TXT))
    m(D_IMG, 'Image PTZ', uri('\n'.join(vp), S(ouvre(W, H) + sp + '</svg>'), f'{UN} && NOT ISBLANK(_ptz_nb)'), None,
      "« Prêts à taux zéro » (SGFGAS) : prêts émis la dernière année publiée, part du neuf et de l'ancien, face au besoin en accession "
      "aidée ; communes publiées seulement (minimums) ; sinon le département ou la région, signalé.")

# --------------------------------------------------------------------------------------------- passoires (Climat, 815 x 160)
W, H = V.TAILLES['passoires']
X0, TW = 391, 136
spa = (pastille('cle', 30, 40, 30, '#FFFFFF', GRIS, 26) + texte(78, 40, f'≈ ⟦{fr100("_loc * _fg")}⟧', 28, True)
       + texte(78, 66, 'logements loués dans le privé', 17) + texte(78, 88, f'probablement F ou G (⟦{pct("_fg")}⟧ des DPE)', 17)
       + texte(0, 130, 'Cette offre locative peut sortir du marché ou exiger des travaux.', 14, True, GRIS)
       + texte(0, 152, f'Locataires du privé (⟦{fr100("_loc")}⟧) × part des DPE de chaque étiquette : un ordre de grandeur.', 12, False, GRIS_TXT))
for q, (et, an, var, coul) in enumerate([('G', '2025', '_g', '#D6264F'), ('F', '2028', '_f', ROSE), ('E', '2034', '_e', JAUNE)]):
    x = X0 + q * (TW + 8)
    spa += (f"<rect x='{x}' y='0' width='{TW}' height='108' rx='14' fill='{FOND}'/>"
            + f"<rect x='{x + 12}' y='12' width='30' height='30' rx='6' fill='{coul}'/>" + texte(x + 27, 33, et, 17, True, '#FFFFFF', 'middle')
            + texte(x + 52, 24, 'interdits dès', 12, False, GRIS_TXT) + texte(x + 52, 42, an, 17, True, GRIS)
            + texte(x + 12, 76, f'⟦{fr100(f"_loc * {var}")}⟧', 22, True) + texte(x + 12, 96, 'locations', 12, False, GRIS_TXT))
m(D_IMG, 'Image passoires', uri('\n'.join(vpa), S(ouvre(W, H) + spa + '</svg>'), f'{UN} && _t > 0 && _loc > 0'), None,
  "« Passoires et location » : locations privées probablement en F ou G (locataires du privé × part des DPE F et G), calendrier "
  "des interdictions de louer (G dès 2025, F dès 2028, E dès 2034).")

# --------------------------------------------------------------------------------------------- argiles (Climat, 643 x 150)
if ARGILES:
    W, H = V.TAILLES['argiles']
    A = 'DIVIDE(SUM(Indicateurs[argiles_part_moyenne_forte]), 100)'
    va = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', f'VAR _l1 = {_NOM_T}',
          'VAR _f = DIVIDE(SUM(Indicateurs[argiles_part_forte]), 100)', f'VAR _a1 = {A}', f'VAR _a3 = {france(A)}']
    sa = (f"<rect x='0' y='0' width='290' height='{H}' rx='14' fill='{FOND}'/>" + pastille('maison', 44, 48, 26, VERT, '#FFFFFF', 22)
          + texte(84, 56, f'⟦{pct("_a1")}⟧', 28, True) + texte(16, 98, 'de la surface en exposition', 17) + texte(16, 118, 'moyenne ou forte', 17)
          + texte(16, 140, f'dont ⟦{pct("_f")}⟧ en exposition forte', 14, False, GRIS_NOTE)
          + barres([('⟦_l1⟧', '_a1', None, True), ('France', '_a3', '_niv <> "France"', False)], 24, W - 306, pct, pas=58, ep=16, x0=306))
    m(D_IMG, 'Image argiles', uri('\n'.join(va), S(ouvre(W, H) + sa + '</svg>'), f'{UN} && NOT ISBLANK(_a1)'), None,
      "« Sols argileux » : part de la surface en exposition moyenne ou forte au retrait-gonflement des argiles (carte 2026), dont "
      "forte ; comparée à la France. Vide pour Paris et les DOM (pas de carte).")


# ======================================================================================== v6e : Marchés en images
# Retour de l'équipe projet (3 décembre 2026) : « pouquíssimo visual », toujours le même grand chiffre suivi de barres. Chaque bloc a
# maintenant son image : anneau des ventes face au besoin, calendrier des mois pour vendre le stock, immeubles à la hauteur du
# prix, maison et terrain, rangée de demandeurs, carrés à la surface consommée, rangée de maisons neuves et anciennes.
# Les mesures ci-dessous remplacent celles du même nom plus haut.
import math as _math
from svg_dax import VERT_PALE

GRIS_VIDE = '#E6E7E8'
MAISON_D = 'M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z'   # pictogramme « maison », rempli


def anneau(cx, cy, r, ep, part, coul=VERT):
    """Anneau de progression : part (DAX) de 0 à 1, au-delà l'anneau est plein."""
    c = 2 * _math.pi * r
    return (f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='none' stroke='{GRIS_VIDE}' stroke-width='{ep}'/>"
            f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='none' stroke='{coul}' stroke-width='{ep}' "
            f"stroke-dasharray='⟦{n(f'{c:.2f} * MIN(MAX({part}, 0), 1)')}⟧ {c:.2f}' transform='rotate(-90 {cx} {cy})'/>")


def panneau(x, w, h, titre, sous):
    return (f"<rect x='{x}' y='0' width='{w}' height='{h}' rx='14' fill='{FOND}'/>" + texte(x + 20, 34, titre, 17, True)
            + texte(x + 20, 56, sous, 14, False, GRIS_NOTE))


# --------------------------------------------------------------------------------------------- marché du neuf (992 x 300)
if ECLN:
    W, H = V.TAILLES['marche_neuf']
    cols = ['ecln_reservations', 'ecln_mises_en_vente', 'ecln_encours', 'ecln_delai_ecoulement', 'ecln_prix_m2_collectif', 'ecln_prix_maison',
            'prix_m2_appartement']
    vm = repli(cols, ('_idT', '_idD', '_idR')) + [
        f'VAR _lib = {_sur_id("_s", "[_Produit 4 (brut)] + [_Produit 5 (brut)]")}',
        'VAR _cv = DIVIDE(_ecln_reservations, _lib)', 'VAR _dm = ROUND(_ecln_delai_ecoulement, 0)',
        f'VAR _mil = {mil("indicateurs", "ecln_reservations")}',
        'VAR _pa = _prix_m2_appartement', 'VAR _pn = _ecln_prix_m2_collectif', 'VAR _pmx = MAX(_pa, _pn)',
        'VAR _h1 = 120 * DIVIDE(_pa, _pmx)', 'VAR _h2 = 120 * DIVIDE(_pn, _pmx)',
        'VAR _w1 = INT(MAX(_h1 - 14, 0) / 20) * 20', 'VAR _w2 = INT(MAX(_h2 - 14, 0) / 20) * 20', 'VAR _ec = DIVIDE(_pn, _pa) - 1']
    PW_, HP = 320, 272
    # A. ventes face au besoin : l'anneau se remplit à la part du besoin en libre couverte par les ventes
    sm = (panneau(0, PW_, HP, 'Ventes face au besoin', f'logements neufs, ⟦_mil⟧')
          + anneau(80, 160, 52, 18, '_cv')
          + texte(80, 166, f'⟦IF(ISBLANK(_cv), "—", {pct("_cv")})⟧', 22, True, GRIS, 'middle')
          + texte(80, 184, 'du besoin', 12, False, GRIS_TXT, 'middle')
          + f"<circle cx='166' cy='121' r='6' fill='{VERT}'/>" + texte(178, 128, f'⟦{fr10("_ecln_reservations")}⟧', 28, True)
          + texte(160, 150, 'ventes en un an', 14, False, GRIS_NOTE)
          + f"<circle cx='166' cy='189' r='6' fill='{GRIS_VIDE}'/>" + texte(178, 196, f'⟦IF(_lib > 0, {fr10("_lib")}, "—")⟧', 28, True)
          + texte(160, 218, 'besoin par an, libre', 14, False, GRIS_NOTE) + texte(160, 236, 'et haut de gamme', 14, False, GRIS_NOTE))
    # B. stock : un carré par mois d'écoulement, une ligne par an
    xb = PW_ + 16
    sm += (panneau(xb, PW_, HP, 'Le temps de vendre le stock',
                   f'⟦IF(_ecln_encours > 0, "en stock : " & {fr10("_ecln_encours")} & " logements", "aucun logement neuf à vendre")⟧')
           + texte(xb + 20, 100, f'⟦IF(_ecln_encours > 0 && NOT ISBLANK(_dm), {fr("_dm")} & " mois", "pas de stock")⟧', 28, True))
    for i in range(36):
        r_, c_ = divmod(i, 12)
        sm += f"<rect x='{xb + 20 + c_ * 22}' y='{118 + r_ * 24}' width='18' height='18' rx='4' fill='⟦IF(_dm > {i}, \"{VERT}\", \"{GRIS_VIDE}\")⟧'/>"
    sm += (texte(xb + 20, 206, '⟦IF(_dm > 36, "un carré = un mois : plus de trois ans", "un carré = un mois, une ligne = un an")⟧', 12, False, GRIS_TXT)
           + texte(xb + 20, 242, f'mis en vente en un an : ⟦{fr10("_ecln_mises_en_vente")}⟧', 14, False, GRIS_NOTE))
    # C. prix au m² : deux immeubles à la hauteur du prix (motif de fenêtres calé sur le pied des immeubles)
    xc, BASE = 2 * (PW_ + 16), 214
    B1, B2 = 703, 798            # multiples de 19, la largeur du motif
    sm += (panneau(xc, PW_, HP, 'Prix d’un appartement', 'au m², ancien et neuf')
           + f"<defs><pattern id='fen' x='0' y='{(BASE - 6) % 20}' width='19' height='20' patternUnits='userSpaceOnUse'>"
             f"<rect x='5' y='5' width='9' height='10' rx='1' fill='#FFFFFF' fill-opacity='0.8'/></pattern></defs>"
           + f"<line x1='{xc + 16}' y1='{BASE}' x2='{xc + 220}' y2='{BASE}' stroke='{GRIS_CL}' stroke-width='2'/>")
    for bx, h, w_, coul, val, lib, gras in [(B1, '_h1', '_w1', GRIS_CL, '_pa', 'ancien', False), (B2, '_h2', '_w2', VERT, '_pn', 'neuf', True)]:
        bat = (f"<rect x='{bx}' y='⟦{n(f'{BASE} - {h}')}⟧' width='76' height='⟦{n(h)}⟧' rx='3' fill='{coul}'/>"
               f"<rect x='{bx}' y='⟦{n(f'{BASE - 6} - {w_}')}⟧' width='76' height='⟦{n(w_)}⟧' fill='url(#fen)'/>"
               + texte(bx + 38, f'⟦{n(f"{BASE - 8} - {h}")}⟧', f'⟦{fr100(val)}⟧{NNBSP}€', 17, True, GRIS, 'middle'))
        sm += (f'⟦IF({val} > 0, {S(bat)}, {_lit(texte(bx + 38, BASE - 12, "pas de vente", 12, False, GRIS_TXT, "middle"))})⟧'
               + texte(bx + 38, BASE + 20, lib, 14, gras, GRIS, 'middle'))
    sm += (texte(935, 150, f'⟦IF(_pa > 0 && _pn > 0, IF(_ec >= 0, "+", "−") & {pct("ABS(_ec)")}, "")⟧', 22, True, VERT_FONCE, 'middle')
           + texte(935, 170, '⟦IF(_pa > 0 && _pn > 0, "pour le neuf", "")⟧', 12, False, GRIS_TXT, 'middle')
           # v7 (M6) : un seul libellé pour ce prix, distinct de la maison en diffus (EPTB) du bloc voisin
           + texte(xc + 20, 264, '⟦IF(_ecln_prix_maison > 0, "maison neuve en promotion (ECLN)", "")⟧', 12, False, GRIS_TXT)
           + texte(xc + 20, 283, f'⟦IF(_ecln_prix_maison > 0, {fr100("_ecln_prix_maison")} & "{NNBSP}€", "")⟧', 14, True, GRIS)
           + texte(0, 294, '⟦IF(_rep = 1, "Pas de chiffre sous le département : ceux de " & _ns & ". ", "") & "Ventes, stock et prix du neuf : '
                           'ECLN ; prix de l’ancien : DVF."⟧', 12, False, GRIS_TXT))
    m(D_IMG, 'Image marché du neuf', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_ecln_reservations)'), None,
      "« Marché du neuf » (ECLN, quatre derniers trimestres) : anneau des ventes face au besoin en libre et haut de gamme, calendrier "
      "des mois pour vendre le stock, immeubles à la hauteur du prix au m² de l'ancien (DVF) et du neuf. Département et au-dessus : "
      "pour un EPCI ou une zone d'emploi, le département.")

# --------------------------------------------------------------------------------------------- maison neuve (466 x 304)
if 'eptb_prix_maison' in COLS_IND:
    W, H = V.TAILLES['maison_neuve']
    vm = repli(['eptb_prix_maison', 'eptb_prix_terrain', 'eptb_surface_terrain']) + [
        f'VAR _fM = {france("SUM(Indicateurs[eptb_prix_maison])")}', f'VAR _fT = {france("SUM(Indicateurs[eptb_prix_terrain])")}',
        'VAR _tot = _eptb_prix_maison + _eptb_prix_terrain', 'VAR _ftot = _fM + _fT', 'VAR _ec = DIVIDE(_tot, _ftot) - 1',
        f'VAR _mil = {mil("indicateurs", "eptb_prix_maison")}']
    EUR = lambda v: f'⟦{fr100(v)}⟧{NNBSP}€'
    # à gauche, la maison sur son terrain ; à droite, le total et la France
    sm = (f"<path d='M100 12 L198 92 L2 92 Z' fill='{VERT_FONCE}'/>" + f"<rect x='22' y='92' width='156' height='108' fill='{VERT}'/>"
          + texte(100, 132, 'maison', 14, False, '#FFFFFF', 'middle') + texte(100, 162, EUR('_eptb_prix_maison'), 22, True, '#FFFFFF', 'middle')
          + f"<rect x='0' y='200' width='200' height='66' rx='10' fill='{VERT_PALE}'/><rect x='0' y='200' width='200' height='14' fill='{VERT_PALE}'/>"
          + texte(100, 230, 'terrain : ' + EUR('_eptb_prix_terrain'), 17, True, GRIS, 'middle')
          + texte(100, 252, f'⟦{fr10("_eptb_surface_terrain")}⟧{NNBSP}m² en moyenne', 14, False, GRIS_NOTE, 'middle')
          + texte(224, 52, EUR('_tot'), 44, True) + texte(224, 80, 'maison et terrain', 17)
          + texte(224, 102, '⟦IF(_s = "FR", "moyenne de la France", _ns)⟧', 14, False, GRIS_NOTE))
    fr_ = (f"<line x1='224' y1='126' x2='{W}' y2='126' stroke='#E3E4E6'/>" + texte(224, 156, 'France', 14, True)
           + texte(224, 182, EUR('_ftot'), 22, True) + texte(224, 202, f'dont terrain {EUR("_fT")}', 14, False, GRIS_NOTE)
           + texte(224, 240, f'⟦{pct("ABS(_ec)")} & IF(_ec < 0, " moins cher", " plus cher") & " qu’en France"⟧', 14, True, VERT_FONCE))
    sm += (f'⟦IF(_s <> "FR", {S(fr_)}, "")⟧'
           + texte(0, 294, '⟦IF(_rep = 1, IF(_s = "FR", "Pas de chiffre pour cette région : moyennes de la France, enquête " & _mil & ".", '
                           '"Chiffres de la région " & _ns & ", enquête " & _mil & "."), "Enquête " & _mil & ", maisons construites par des '
                           'particuliers.")⟧', 12, False, GRIS_TXT))
    m(D_IMG, 'Image maison neuve', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_eptb_prix_maison)'), None,
      "« Que coûte une maison neuve ? » (EPTB) : prix moyen de la maison et du terrain, surface du terrain, total comparé à la France ; "
      "publié par région : pour un département, une zone d'emploi ou un EPCI, la région.")

# --------------------------------------------------------------------------------------------- demande sociale (466 x 304)
if 'demandes_logement_social' in COLS_IND:
    W, H = V.TAILLES['demande_sociale']
    RS = 'DIVIDE(SUM(Indicateurs[demandes_logement_social]), SUM(Indicateurs[attributions_logement_social]))'
    vm = repli(['demandes_logement_social', 'attributions_logement_social'], ('_idT', '_idD', '_idR')) + [
        'VAR _r = DIVIDE(_demandes_logement_social, _attributions_logement_social)', f'VAR _rf = {france(RS)}',
        'VAR _k = MIN(ROUND(_r, 0), 12)', 'VAR _kf = MIN(ROUND(_rf, 0), 12)', f'VAR _mil = {mil("indicateurs", "demandes_logement_social")}']
    sm = heros(f'⟦{fr("_r", 1)}⟧', 'demandes de logement social pour une attribution',
               f'⟦{fr10("_demandes_logement_social")}⟧ demandes en cours, ⟦{fr10("_attributions_logement_social")}⟧ attributions (⟦_mil⟧)')
    for i in range(12):   # une demande = un demandeur ; en vert, celui qui obtient un logement
        cx = 17 + i * 37
        rond = f"<circle cx='{cx}' cy='134' r='17' fill='{VERT if i == 0 else GRIS_CL}'/>" + picto('personne', cx - 10, 124, 20, '#FFFFFF', 2.6)
        sm += f'⟦IF(_k > {i}, {_lit(rond)}, "")⟧'
    sm += (texte(456, 140, '⟦IF(ROUND(_r, 0) > 12, "…", "")⟧', 17, True)
           + texte(0, 188, f'⟦IF(_r >= 1.5, "Une demande sur " & {fr("ROUND(_r, 0)", 0)} & " aboutit dans l’année.", '
                           '"Presque toutes les demandes aboutissent dans l’année.")⟧', 17, True))
    fr_ = texte(0, 232, f'France : ⟦{fr("_rf", 1)}⟧ demandes pour une attribution', 14, False, GRIS_NOTE)
    for i in range(12):   # la France en petit : un point par demande
        point = f"<circle cx='{7 + i * 18}' cy='252' r='7' fill='{VERT_MOYEN if i == 0 else GRIS_CL}'/>"
        fr_ += f'⟦IF(_kf > {i}, {_lit(point)}, "")⟧'
    sm += f'⟦IF(_s <> "FR", {S(fr_)}, "")⟧' + mention(0, 294, W, 'Pas publié à ce niveau : chiffres de', 12)
    m(D_IMG, 'Image demande sociale', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_demandes_logement_social)'), None,
      "« Pression sur le logement social » (SNE) : demandes pour une attribution (un demandeur par demande, en vert celui qui obtient "
      "un logement), demandes en cours et attributions de l'année, comparées à la France.")

# --------------------------------------------------------------------------------------------- foncier (466 x 304)
if 'conso_espaces_habitat_ha' in COLS_IND:
    W, H = V.TAILLES['foncier']
    E = 'SUM(Indicateurs[conso_espaces_m2_par_logement])'
    BASE = 250
    vf = [f'VAR _v1 = {E}', f'VAR _v3 = {france(E)}', 'VAR _idT = SELECTEDVALUE(Territoires[id])',
          'VAR _ha = SUM(Indicateurs[conso_espaces_habitat_ha])', f'VAR _mil = {mil("indicateurs", "conso_espaces_habitat_ha")}',
          f'VAR _mil2 = {mil("indicateurs", "conso_espaces_m2_par_logement")}',
          'VAR _na = IFERROR(VALUE(RIGHT(_mil, 4)) - VALUE(LEFT(_mil, 4)) + 1, BLANK())',
          f'VAR _nt = {_NOM_T}', 'VAR _mx = IF(_idT <> "FR", MAX(_v1, _v3), _v1)', 'VAR _c1 = 110 * SQRT(DIVIDE(_v1, _mx))', 'VAR _c3 = 110 * SQRT(DIVIDE(_v3, _mx))']
    M2 = lambda v: f'⟦{fr(v, 0)}⟧{NNBSP}m²'
    # carrés à l'échelle de la surface consommée par logement (le côté suit la racine de la surface)
    sf = (heros(M2('_v1'), 'd’espace consommé par logement commencé',
                f'⟦{fr("_ha", 0)}⟧{NNBSP}ha pris pour l’habitat (⟦_mil⟧), ⟦{fr("DIVIDE(_ha, _na)", 0)}⟧{NNBSP}ha par an')
          + f"<rect x='0' y='⟦{n(f'{BASE} - _c1')}⟧' width='⟦{n('_c1')}⟧' height='⟦{n('_c1')}⟧' rx='4' fill='{VERT}'/>"
          + f"⟦IF(_c1 >= 44, \"<path transform='translate(\" & {n('_c1 / 2 - 15')} & \",\" & {n(f'{BASE} - _c1 / 2 - 16')} & \") scale(1.25)' "
            f"d='{MAISON_D}' fill='#FFFFFF'/>\", \"\")⟧"
          + texte(0, f'⟦{n(f"{BASE - 8} - _c1")}⟧', M2('_v1'), 17, True) + texte(0, BASE + 20, '⟦IF(LEN(_nt) > 19, LEFT(_nt, 18) & "…", _nt)⟧', 14, True))
    sq_f = (f"<rect x='160' y='⟦{n(f'{BASE} - _c3')}⟧' width='⟦{n('_c3')}⟧' height='⟦{n('_c3')}⟧' rx='4' fill='{GRIS_CL}'/>"
            + texte(160, f'⟦{n(f"{BASE - 8} - _c3")}⟧', M2('_v3'), 17, True) + texte(160, BASE + 20, 'France', 14))
    sf += (f'⟦IF(_idT <> "FR", {S(sq_f)}, "")⟧'
           + pastille('cible', 318, 146, 18, VERT, PALE, 20) + texte(344, 152, 'Objectif ZAN', 17, True)
           + texte(300, 184, 'consommation 2021-2031', 14) + texte(300, 204, 'divisée par deux', 14)
           + texte(300, 224, 'par rapport à 2011-2021', 14)
           + texte(0, 294, 'Cerema, fichiers fonciers : m² par logement commencé ⟦_mil2⟧.', 12, False, GRIS_TXT))
    m(D_IMG, 'Image foncier', uri('\n'.join(vf), S(ouvre(W, H) + sf + '</svg>'), f'{UN} && _ha > 0 && _v1 > 0'), None,
      "« Foncier » (Cerema) : m² d'espaces naturels, agricoles et forestiers consommés par logement commencé, en carrés à l'échelle "
      "(territoire et France), surface consommée pour l'habitat et objectif ZAN.")

# --------------------------------------------------------------------------------------------- prêts à taux zéro (466 x 304)
if 'ptz_nb' in COLS_IND:
    W, H = V.TAILLES['ptz']
    vp = repli(['ptz_nb', 'ptz_neuf', 'ptz_ancien'], ('_idT', '_idD', '_idR')) + [
        f'VAR _acc = {_sur_id("_s", "[_Produit 3 (brut)]")}', f'VAR _mil = {mil("indicateurs", "ptz_nb")}',
        'VAR _pn = DIVIDE(_ptz_neuf, _ptz_neuf + _ptz_ancien + 0)', 'VAR _k = ROUND(_pn * 10, 0)']
    # dix maisons : en vert, la part des prêts pour du neuf
    sp = heros(f'⟦{fr10("_ptz_neuf")}⟧', 'prêts à taux zéro pour un logement neuf en ⟦_mil⟧',
               f'⟦{fr10("(_ptz_ancien + 0)")}⟧ dans l’ancien, ⟦{fr10("_ptz_nb")}⟧ au total, au moins')
    for i in range(10):
        sp += (f"<path transform='translate({i * 46},{110}) scale(1.6)' d='{MAISON_D}' "
               f"fill='⟦IF(_k > {i}, \"{VERT}\", \"{GRIS_VIDE}\")⟧'/>")
    sp += (texte(0, 182, '⟦IF(_pn >= 1, "Tous les prêts pour du neuf", IF(_k >= 10, "Presque tous pour du neuf", IF(_k <= 0, '
                         '"Presque tous pour de l’ancien", "Sur 10 prêts, " & _k & " pour du neuf")))⟧', 17, True)
           + texte(0, 204, 'en vert : neuf ; en gris : ancien', 12, False, GRIS_TXT)
           + texte(0, 244, f'⟦IF(_acc > 0, "Besoin en accession aidée : " & {fr10("_acc")} & " logements par an.", '
                           '"Besoin en accession aidée : sans objet ici (voir En synthèse).")⟧', 14, False, GRIS_NOTE)
           + texte(0, 294, '⟦IF(_rep = 1, "Chiffres : " & _ns & " ; communes", "Communes") & " publiées seulement : des minimums."⟧', 12, False, GRIS_TXT))
    m(D_IMG, 'Image PTZ', uri('\n'.join(vp), S(ouvre(W, H) + sp + '</svg>'), f'{UN} && NOT ISBLANK(_ptz_nb)'), None,
      "« Prêts à taux zéro » (SGFGAS) : prêts émis la dernière année publiée, sur dix prêts combien pour du neuf (maisons en vert), "
      "besoin en accession aidée ; communes publiées seulement (minimums) ; sinon le département ou la région, signalé.")


# ======================================================================================== v6 : titres de page qui répondent
# Chaque titre donne la conclusion de la page pour le territoire choisi (les chiffres détaillés sont dans les blocs) ; sans
# territoire ou sans donnée, la question de la page. Le titre tient sur une ligne : nom du territoire devant s'il est court
# (26 caractères au plus ; il est aussi dans l'en-tête), sinon la phrase seule, avec une majuscule.
_NOM = 'VAR _t = ' + V.court('SELECTEDVALUE(Territoires[nom])')
TITRES_PAGES = {}


def titre_page(page, nom, question, corps, desc):
    """corps : variables DAX qui finissent par VAR _p = phrase en minuscule (vide si pas de donnée)."""
    TITRES_PAGES[page] = nom
    m(D_SY, nom, f"""{_NOM}
{corps.strip()}
RETURN IF(NOT {UN} || ISBLANK(_p) || _p = "", "{question}",
    IF(LEN(_t) <= 26, _t & " : " & _p, UPPER(LEFT(_p, 1)) & MID(_p, 2, 300)))""", None, desc)


def fraction(x):
    """Part en mots : « la moitié », « les deux tiers »..."""
    return (f'SWITCH(TRUE(), {x} >= 0.9, "presque tout", {x} >= 0.8, "plus des trois quarts", {x} >= 0.7, "les trois quarts", '
            f'{x} >= 0.62, "les deux tiers", {x} >= 0.55, "un peu plus de la moitié", {x} >= 0.45, "la moitié", '
            f'{x} >= 0.36, "un peu plus du tiers", {x} >= 0.3, "le tiers", {x} >= 0.22, "le quart", "moins du quart")')


titre_page('en_synthese', 'Titre page synthèse', 'En synthèse : que faut-il construire, combien, pour qui et où ? Besoin actuel 2020-2030', f"""
VAR _c = [Couverture]
VAR _m = [Logements manquants]
VAR _v = SUM(Indicateurs[vacants_longue_duree])
VAR _e = [_Produit 1 (brut)] - SUM(Indicateurs[logements_sociaux_mis_en_service])
VAR _p = SWITCH(TRUE(),
    ISBLANK(_c), BLANK(),
    [Réhabiliter d’abord] = 1, "priorité à la remise en état du parc"
        & IF(_v > 0, ", " & {fr100("_v")} & " logements vacants depuis plus de deux ans", ""),
    _c >= 1, "la construction couvre le besoin" & IF(_e > 0, ", mais il manque " & {fr10("_e")} & " logements sociaux par an", ""),
    "on construit " & {fraction("_c")} & " du besoin, "
        & IF(_m > 0 && _e >= 0.5 * _m, "il manque surtout du logement social", "il manque " & {fr10("_m")} & " logements par an"))""",
           "Titre de la page En synthèse : part du besoin construite (en mots) et ce qui manque le plus ; « priorité à la remise en état du "
           "parc » quand la règle « réhabiliter d'abord » s'applique. Logement social : besoin moins logements mis en service (RPLS).")
titre_page('aujourdhui', 'Titre page aujourd’hui', 'Le besoin actuel est-il couvert par les logements réellement construits ?', f"""
VAR _c = [Couverture]
VAR _l = [Couverture au rythme 2013-2022]
VAR _p = SWITCH(TRUE(),
    ISBLANK(_c), BLANK(),
    ISBLANK(_l), "la construction actuelle couvre " & {pct("_c")} & " du besoin",
    _c >= 1, "la construction couvre le besoin (" & {pct("_c")} & ")"
        & IF(_l >= 1, ", comme au rythme 2013-2022", ", ce que ne faisait pas le rythme 2013-2022 (" & {pct("_l")} & ")"),
    _l > _c + 0.05, "la construction a ralenti : " & {pct("_c")} & " du besoin couvert, contre " & {pct("_l")} & " au rythme 2013-2022",
    _c > _l + 0.05, "la construction a accéléré : " & {pct("_c")} & " du besoin couvert, contre " & {pct("_l")} & " au rythme 2013-2022",
    "la construction couvre " & {pct("_c")} & " du besoin, comme au rythme 2013-2022")""",
           "Titre de la page Aujourd'hui : couverture du besoin au rythme actuel, comparée au rythme 2013-2022 (ralenti, accéléré, stable "
           "à 5 points près).")
titre_page('demain', 'Titre page demain', 'Si le rythme actuel se maintient, le besoin sera-t-il couvert en 2030-2040 et en 2040-2050 ?', f"""
VAR _c3 = CALCULATE([Couverture], Periode[Periode] = "2030-2040")
VAR _c4 = CALCULATE([Couverture], Periode[Periode] = "2040-2050")
VAR _p = IF(NOT ISBLANK(_c3) && NOT ISBLANK(_c4), IF(_c3 >= 1 && _c4 >= 1, "au rythme actuel, besoin couvert en 2030-2040 comme en 2040-2050",
    "au rythme actuel, besoin couvert "
    & IF(_c3 >= 1, "en totalité", "à " & {pct("_c3")}) & " en 2030-2040 et " & IF(_c4 >= 1, "en totalité", "à " & {pct("_c4")}) & " en 2040-2050"))""",
           "Titre de la page Demain : couverture du besoin des deux décennies suivantes si le rythme actuel se maintient.")
titre_page('pour_qui', 'Titre page pour qui', 'Combien de ménages faut-il loger, et lesquels ?', f"""
VAR _m23 = SUM(Indicateurs[menages])
VAR _m12 = SUM(Indicateurs[menages_debut])
VAR _na = IFERROR(VALUE({mil("indicateurs", "menages")}) - VALUE({mil("indicateurs", "menages_debut")}), 11)
VAR _a = DIVIDE(_m23 - _m12, _na)
VAR _s = DIVIDE(SUM(Indicateurs[menages_1_personne]), _m23)
VAR _p = IF(_m23 > 0 && _m12 > 0, {fr10("ABS(_a)")} & " ménages de " & IF(_a >= 0, "plus", "moins") & " par an depuis "
    & {mil("indicateurs", "menages_debut")} & " ; " & {pct("_s")} & " des ménages vivent seuls")""",
           "Titre de la page Pour qui : ménages en plus (ou en moins) par an entre les deux recensements, part des personnes seules.")
titre_page('revenus', 'Titre page revenus', 'Les ménages peuvent-ils se loger, et sous quels plafonds ?', f"""
VAR _u = [Part des ménages sous PLUS]
VAR _a = [Part des ménages pouvant acheter]
VAR _p = IF(NOT ISBLANK(_u), {pct("_u")} & " des ménages ont droit au logement social"
    & IF(NOT ISBLANK(_a) && [_Prix neuf estimé sur l’ancien] <> 1, ", " & {pct("_a")} & " peuvent acheter un 70 m² neuf", ""))""",
           "Titre de la page Revenus : part des ménages sous le plafond PLUS (droit au logement social) et part qui peut acheter un "
           "70 m² neuf (seulement quand le prix du neuf vient de l'ECLN).")
if MARCHES:
    _dem = 'demandes_logement_social' in COLS_IND
    titre_page('marches', 'Titre page marchés', 'Que coûte le neuf, combien s’en vend-il, et quelle pression sur le foncier et le logement social ?', f"""
VAR _v = {'SUM(Indicateurs[ecln_reservations])' if ECLN else 'BLANK()'}
VAR _b = [_Produit 4 (brut)] + [_Produit 5 (brut)]
VAR _d = {'SUM(Indicateurs[demandes_logement_social])' if _dem else 'BLANK()'}
VAR _a = {'SUM(Indicateurs[attributions_logement_social])' if _dem else 'BLANK()'}
VAR _p = SWITCH(TRUE(),
    _v > 0 && _b > 0, {fr10("_v")} & " logements neufs vendus en un an, pour un besoin de " & {fr10("_b")} & " en marché libre",
    _d > 0 && _a > 0, {fr("DIVIDE(_d, _a)", 1)} & " demandes de logement social pour une attribution")""",
               "Titre de la page Marchés : logements neufs vendus en un an (ECLN, département et au-dessus) face au besoin en libre et "
               "haut de gamme ; à défaut, demandes de logement social pour une attribution (SNE).")
