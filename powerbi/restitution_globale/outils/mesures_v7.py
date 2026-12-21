# -*- coding: utf-8 -*-
"""Mesures de la restitution v7 (3 décembre 2026, prompt_claude_code_v7.md) : corriger la méthode et le visuel d'un seul tenant.

Importé à la fin de mesures.py, après mesures_v5 : remplace des mesures (même nom, même place) et en ajoute.

M1. Accession aidée : PSLA et BRS deviennent des produits distincts (plafond PSLA/BRS = plafond PLS × 38 844 / 30 424, prix PSLA par
    zone ABC majoritaire, prix BRS = libre neuf × (1 − décote)). Règle d'arbitrage, sur la part du besoin répartie par revenus :
    sous T_PLAI : PLAI ; T_PLAI à T_PLUS : PLUS ; T_PLUS à T_PSLA : solvables au prix BRS mais pas au prix du libre -> accession (PSLA
    si solvables au prix PSLA, sinon BRS) ; les autres sous T_PLS -> intermédiaire ; au-dessus de T_PLS et non solvables en BRS -> BRS
    (par défaut, avec une note) ; au-dessus de T_PLS et solvables dans le libre -> libre ; au-dessus de T_PSLA : libre, haut de gamme
    au-delà de N fois le seuil du libre (convention de revenu)."""
import mesures as B
import mesures_v4 as V
import mesures_v5 as V5
from svg_dax import (S, uri, n, fr, fr10, fr100, pct, ouvre, texte, GRIS, GRIS_CL, GRIS_TXT, GRIS_NOTE, ROSE, JAUNE, VERT, BLEU)
from svg_dax import pastille, VERT_PALE, NNBSP

UN, france, mil = B.UN, B.france, B.mil
F_VOL, F_PCT = B.F_VOL, B.F_PCT
para = V.para
m = V5.remplacer
COLS_IND = V5.COLS_IND
D_SY, D_AU, D_RV, D_IMG, D_V5 = V.D_SY, V.D_AU, V.D_RV, V.D_IMG, V5.D_V5
PER, comp, REV, cum, OK_REV = V5.PER, V5.comp, V5.REV, V5.cum, V5.OK_REV

# ------------------------------------------------------------------------------------------- V1. code couleur unique
# palette de la v6, demandée par l'équipe projet (3 décembre 2026) : territoire en vert, parent en gris foncé, France en gris clair
TERR, PARENT, FRANCE = '#97C33D', '#515459', '#C9CBCE'
COUVERT, VACANTS, NON_COUVERT, PRESQUE = VERT, JAUNE, ROSE, '#FFA3B5'
CAT1, CAT2 = '#97C33D', '#A9ABAF'     # catégories : vert de la charte et gris (palette de la v6)
CAT1_CL, CAT2_CL = '#B9DB7E', '#D5D7DA'  # teintes claires (sous-catégories)

# ------------------------------------------------------------------------------------------------------- paramètres
_LIB = {
    'plafond_plai': 'Plafond de ressources PLAI 2026, personne seule, autres régions (Île-de-France : × multiplicateur ci-dessous)',
    'plafond_plus': 'Plafond de ressources PLUS 2026, personne seule, autres régions',
    'plafond_pls': 'Plafond de ressources PLS 2026, personne seule, autres régions',
    'part_menages_sous_plai': 'Part des ménages sous le plafond PLAI en France (ANCOLS, Panorama du logement social : 24 %) : calage',
}
for i, (cle, lib, val) in enumerate(V.PARAMETRES):
    if cle in _LIB:
        V.PARAMETRES[i] = (cle, _LIB[cle], 0.24 if cle == 'part_menages_sous_plai' else val)
    elif cle == 'plafond_psla_b1':
        V.PARAMETRES[i] = ('plafond_psla_brs', 'Plafond de ressources PSLA et BRS 2026, personne seule (valeur de la zone B1, appliquée '
                           'partout ; Île-de-France : × multiplicateur ; ANIL)', val)
# v7 (V7, page Revenus) : une seule convention d'unités de consommation, celle du ménage acheteur ; l'autre paramètre ne sert plus
V.PARAMETRES[:] = [p_ for p_ in V.PARAMETRES if p_[0] != 'uc_par_personne_sup']
_pos = next(i for i, p in enumerate(V.PARAMETRES) if p[0] == 'prix_psla_c') + 1
V.PARAMETRES[_pos:_pos] = [
    ('tva_psla', 'TVA à taux réduit du PSLA et du BRS', 0.055),
    ('decote_brs', 'BRS : décote du prix sur le libre neuf (hypothèse : le foncier reste à l’organisme de foncier solidaire)', 0.35),
    ('tva_normale', 'TVA à taux normal du libre neuf (prix du PSLA au plus égal au libre ramené hors taxe puis à la TVA réduite)', 0.20),
]
B.UNITES_PARAMETRES.pop('plafond_psla_b1', None)
B.UNITES_PARAMETRES.update({'plafond_psla_brs': '€', 'tva_psla': '%', 'decote_brs': '%', 'tva_normale': '%'})


# ------------------------------------------------------------------------------- plus fort reste (sommes qui bouclent)
def plus_fort_reste(vals, pas=10, total=None, pre='_r'):
    """Variables DAX qui arrondissent les valeurs (expressions DAX, positives) au pas, par la méthode du plus fort reste : la somme des
    valeurs arrondies égale le total arrondi au pas. Renvoie les lignes VAR ; résultat dans {pre}1.. {pre}n."""
    k = len(vals)
    lignes = [f'VAR {pre}v{i} = MAX(0, {v})' for i, v in enumerate(vals, 1)]
    lignes.append(f'VAR {pre}T = ROUND(({total if total else " + ".join(f"{pre}v{i}" for i in range(1, k + 1))}) / {pas}, 0) * {pas}')
    lignes += [f'VAR {pre}f{i} = INT({pre}v{i} / {pas}) * {pas}' for i in range(1, k + 1)]
    lignes += [f'VAR {pre}e{i} = {pre}v{i} - {pre}f{i}' for i in range(1, k + 1)]
    lignes.append(f'VAR {pre}n = ROUND(({pre}T - ({" + ".join(f"{pre}f{i}" for i in range(1, k + 1))})) / {pas}, 0)')
    for i in range(1, k + 1):
        rang = ' + '.join([f'INT({pre}e{j} > {pre}e{i})' for j in range(1, k + 1) if j != i]
                          + [f'INT({pre}e{j} = {pre}e{i})' for j in range(1, i)]) or '0'
        lignes.append(f'VAR {pre}g{i} = {rang}')
        lignes.append(f'VAR {pre}{i} = {pre}f{i} + IF({pre}g{i} < {pre}n, {pas}, 0)')
    return '\n'.join(lignes)


# ======================================================================================== M1. accession aidée : PSLA, BRS
# zone ABC majoritaire des logements du territoire (à défaut, de ses communes)
if 'logements_zone_abis' in COLS_IND:
    ZONES = [f'SUM(Indicateurs[logements_zone_{z}])' for z in ('abis', 'a', 'b1', 'b2', 'c')]
    ZONE_SRC = 'logements'
else:
    ZONES = [f'SUM(Indicateurs[communes_{z}])' for z in ('abis', 'a', 'b1', 'b2', 'c')]
    ZONE_SRC = 'communes'
ZONE = f'''VAR _zoAb = {ZONES[0]}
VAR _zoA = {ZONES[1]}
VAR _zoB1 = {ZONES[2]}
VAR _zoB2 = {ZONES[3]}
VAR _zoC = {ZONES[4]}
VAR _zoMx = MAX(MAX(MAX(_zoAb, _zoA), MAX(_zoB1, _zoB2)), _zoC)
VAR _zone = SWITCH(TRUE(), _zoMx <= 0, "B1", _zoAb = _zoMx, "Abis", _zoA = _zoMx, "A", _zoB1 = _zoMx, "B1", _zoB2 = _zoMx, "B2", "C")
VAR _pxPs = SWITCH(_zone, "Abis", {para("prix_psla_abis")}, "A", {para("prix_psla_a")}, "B1", {para("prix_psla_b1")}, "B2", {para("prix_psla_b2")},
    {para("prix_psla_c")})'''
REV7 = f'''{REV}
VAR _tP = _tS * DIVIDE({para("plafond_psla_brs")}, {para("plafond_pls")})
{ZONE}
VAR _pxPsL = _pxN / (1 + {para("tva_normale")})
VAR _coutPs = MIN(_pxPs, _pxPsL) * (1 + {para("tva_psla")}) * [Surface de référence] * (1 + {para("frais_acquisition")})
VAR _Sps = _S * DIVIDE(_coutPs, _cout)
VAR _Sbr = _S * (1 - {para("decote_brs")})
VAR _coutBr = _cout * (1 - {para("decote_brs")})'''
CUMS7 = '\n'.join([
    f'VAR _cA = {cum("_tA")}', f'VAR _cU = {cum("_tU")}', f'VAR _cS = {cum("_tS")}', f'VAR _cP = {cum("_tP")}', f'VAR _cH = {cum("_H")}',
    f'VAR _cN = {cum("_S")}', f'VAR _cPs = {cum("_Sps")}', f'VAR _cBr = {cum("_Sbr")}',
    # accession : solvables au prix BRS, pas au prix du libre, entre T_PLUS et T_PSLA
    'VAR _aLo = MAX(_tU, _Sbr)', 'VAR _aHi = MIN(_tP, _S)',
    f'VAR _acc1 = IF(_aHi > _aLo, {cum("_aHi")} - {cum("_aLo")}, 0)',
    'VAR _psLo = MAX(_aLo, _Sps)',
    f'VAR _psla = IF(_aHi > _psLo, {cum("_aHi")} - {cum("_psLo")}, 0)',
    # au-dessus de T_PLS, sous T_PSLA, non solvables au prix BRS : BRS par défaut
    'VAR _b2Hi = MIN(_tP, _Sbr)',
    f'VAR _brs2 = IF(_b2Hi > _tS, {cum("_b2Hi")} - _cS, 0)',
    'VAR _brs = _acc1 - _psla + _brs2',
    # intermédiaire : entre T_PLUS et T_PLS, hors accession
    'VAR _ovHi = MIN(_aHi, _tS)',
    f'VAR _ov = IF(_ovHi > _aLo, {cum("_ovHi")} - {cum("_aLo")}, 0)',
    'VAR _int = MAX(_cS - _cU - _ov, 0)',
    # libre sous T_PSLA : au-dessus de T_PLS et solvables au prix du libre
    'VAR _lbLo = MAX(_tS, _S)',
    f'VAR _lib0 = IF(_tP > _lbLo, _cP - {cum("_lbLo")}, 0)'])
PRODUITS_CALC7 = f'''{REV7}
{CUMS7}
{PER}
VAR _ml = {comp("mal_logement")}
VAR _rs = {comp("residences_secondaires")}
VAR _re = {comp("menages")} + {comp("fluidite")} + {comp("renouvellement")} - {comp("vacants_mobilises")}
VAR _b = _ml + _rs + _re
VAR _hs = 1 - _cP
VAR _qA = _re * _cA + _ml
VAR _qU = _re * (_cU - _cA)
VAR _q2 = _re * _int
VAR _qPs = _re * _psla
VAR _qBr = _re * _brs
VAR _q4 = _re * (_lib0 + _cH - _cP) + _rs * DIVIDE(_cH - _cP, _hs)
VAR _q5 = _re * (1 - _cH) + _rs * DIVIDE(1 - _cH, _hs)
VAR _k = DIVIDE(_b, MAX(_qA, 0) + MAX(_qU, 0) + MAX(_q2, 0) + MAX(_qPs, 0) + MAX(_qBr, 0) + MAX(_q4, 0) + MAX(_q5, 0))'''
# sept produits détaillés, dans l'ordre d'affichage ; familles 1 à 5 conservées (table Produits, contrôles, autres pages)
PROD7 = [('PLAI', 'Social PLAI', 'très social', '_qA'), ('PLUS', 'Social PLUS', 'social', '_qU'),
         ('Intermédiaire', 'Intermédiaire', 'PLS, LLI', '_q2'), ('PSLA', 'PSLA', 'location-accession', '_qPs'),
         ('BRS', 'BRS', 'bail réel solidaire', '_qBr'), ('Libre', 'Libre', '', '_q4'), ('Haut de gamme', 'Haut de gamme', '', '_q5')]
FAMILLES = {1: 'MAX(_qA, 0) + MAX(_qU, 0)', 2: 'MAX(_q2, 0)', 3: 'MAX(_qPs, 0) + MAX(_qBr, 0)', 4: 'MAX(_q4, 0)', 5: 'MAX(_q5, 0)'}
# v7b (21 décembre 2026, demande de la direction) : en région et en France, chaque produit est la somme des départements, jamais un calcul
# avec des prix et des revenus nationaux ; ailleurs (département, EPCI, zone d'emploi...), calcul du territoire lui-même
NIV_PAR = '''VAR _nivP = SELECTEDVALUE(Territoires[niveau])
VAR _idP = SELECTEDVALUE(Territoires[id])
VAR _par = HASONEVALUE(Territoires[id]) && _nivP IN {"Région", "France"}'''


def somme_niveau(expr, niveau='Département', dans='_idP', tous='_nivP = "France"'):
    """Somme de expr sur les territoires d'un niveau : ceux de la région {dans}, ou tous si {tous} (tous=None : tous, sans variable)."""
    cond = f'Territoires[niveau] = "{niveau}"' + (f' && ({tous} || Territoires[id_region] = {dans})' if tous else '')
    return (f'SUMX(FILTER(ALL(Territoires[id], Territoires[niveau], Territoires[id_region]), {cond}), VAR _x = Territoires[id] RETURN '
            f'CALCULATE({expr}, REMOVEFILTERS(Territoires), Territoires[id] = _x))')


# parts de chaque département (revenus et prix du département), calculées une fois à l'actualisation, avec les composantes du besoin
# par période et scénario : la région et la France en font la somme sans refaire le calcul des revenus (rapide)
PARTS = [('sA', '_cA'), ('sU', '_cU - _cA'), ('sI', '_int'), ('sPs', '_psla'), ('sBr', '_brs'), ('sL', '_lib0 + _cH - _cP'),
         ('sH', '1 - _cH'), ('rL', 'DIVIDE(_cH - _cP, 1 - _cP)'), ('rH', 'DIVIDE(1 - _cH, 1 - _cP)')]
_SC = 'scenario' if B.SCEN else None
_COMPS = [('ml', '[mal_logement]'), ('rs', '[residences_secondaires]'),
          ('re', '[menages]) + SUM(Besoins_periode[fluidite]) + SUM(Besoins_periode[renouvellement]) - SUM(Besoins_periode[vacants_mobilises]')]
TABLE_PARTS = ('Parts_departements',
               "Parts du besoin par produit de chaque département (revenus et prix du département, règle d'arbitrage v7) et composantes "
               "du besoin par période et scénario ; calculée à l'actualisation. Sert aux produits de la région et de la France (somme des "
               "départements).",
               [('id_dep', 'string', None, True), ('id_reg', 'string', None, True), ('ok', 'int64', '0', True)]
               + [(c, 'double', None, True) for c, _e in PARTS]
               + [('periode', 'string', None, True)] + ([('scenario', 'string', None, True)] if _SC else [])
               + [(c, 'double', None, True) for c, _e in _COMPS],
               'VAR _parts = GENERATE(\n'
               '    SELECTCOLUMNS(FILTER(ALL(Territoires), Territoires[niveau] = "Département"), "id_dep", Territoires[id], "id_reg", Territoires[id_region]),\n'
               '    VAR _x = [id_dep]\n    RETURN CALCULATETABLE(\n'
               + f'{REV7}\n{CUMS7}\nRETURN ROW("ok", IF(_med > 0, 1, 0), '
               + ', '.join(f'"{c}", {e}' for c, e in PARTS) + '),\n'
               '        REMOVEFILTERS(Territoires), Territoires[id] = _x))\n'
               + ('VAR _ps = SUMMARIZE(Besoins_periode, Besoins_periode[periode], Besoins_periode[scenario])\n' if _SC else
                  'VAR _ps = SUMMARIZE(Besoins_periode, Besoins_periode[periode])\n')
               + 'RETURN SELECTCOLUMNS(GENERATE(_parts, VAR _x = [id_dep] RETURN ADDCOLUMNS(_ps, '
               + ', '.join(f'"{c}", CALCULATE(SUM(Besoins_periode{e}), REMOVEFILTERS(Territoires), Territoires[id] = _x)' for c, e in _COMPS)
               + ')),\n    "id_dep", [id_dep], "id_reg", [id_reg], "ok", [ok], '
               + ', '.join(f'"{c}", [{c}]' for c, _e in PARTS)
               + ', "periode", Besoins_periode[periode]' + (', "scenario", Besoins_periode[scenario]' if _SC else '')
               + ', ' + ', '.join(f'"{c}", [{c}]' for c, _e in _COMPS) + ')')
B.TABLES_CALCULEES_V7 = [TABLE_PARTS]
_QP = {'PLAI': '_re * _sA + _ml', 'PLUS': '_re * _sU', 'Intermédiaire': '_re * _sI', 'PSLA': '_re * _sPs', 'BRS': '_re * _sBr',
       'Libre': '_re * _sL + _rs * _rL', 'Haut de gamme': '_re * _sH + _rs * _rH'}
_QV = '\n'.join(f'    VAR _q{i} = {e}' for i, e in enumerate(_QP.values(), 1))
_QS = ' + '.join(f'MAX(_q{i}, 0)' for i in range(1, 8))


def somme_parts(cle, f=None):
    """Somme du produit cle sur les lignes de Parts_departements (par défaut : période et scénario choisis, départements du territoire)."""
    i = list(_QP).index(cle) + 1
    f = f or ('Parts_departements[ok] = 1 && Parts_departements[periode] = _perP'
              + (' && Parts_departements[scenario] = _scP' if _SC else '') + ' && (_nivP = "France" || Parts_departements[id_reg] = _idP)')
    return (f'SUMX(FILTER(Parts_departements, {f}),\n'
            + '\n'.join(f'    VAR _{c} = Parts_departements[{c}]' for c, _e in PARTS + _COMPS)
            + f'\n    VAR _b = _ml + _rs + _re\n{_QV}\n    RETURN IF(_b > 0, MAX(_q{i}, 0) * DIVIDE(_b, {_QS})))')


for cle, _lib, _d, q in PROD7:
    m(D_V5, f'_Produit {cle} (local)', f'{PRODUITS_CALC7}\nRETURN IF({OK_REV} && _b > 0, MAX({q}, 0) * _k)', F_VOL,
      f"Besoin par an en {_lib}, non arrondi, calculé avec les revenus et les prix du territoire lui-même (règle d'arbitrage v7).")
    m(D_V5, f'_Produit {cle} (brut)', f'{NIV_PAR}\nVAR _perP = [Période choisie]\nVAR _scP = [Scénario choisi]\n'
      f'RETURN IF(_par, {somme_parts(cle)}, [_Produit {cle} (local)])', F_VOL,
      f"Besoin par an en {_lib}, non arrondi (règle d'arbitrage v7, voir Méthode). Région et France : somme des départements "
      "(Guadeloupe, Martinique et Guyane, sans revenus publiés, n'y sont pas réparties).")
_FAM_B = {1: ('PLAI', 'PLUS'), 2: ('Intermédiaire',), 3: ('PSLA', 'BRS'), 4: ('Libre',), 5: ('Haut de gamme',)}
for k, cles in _FAM_B.items():
    m(D_V5, f'_Produit {k} (brut)', ' + '.join(f'[_Produit {c} (brut)]' for c in cles), F_VOL,
      f"Besoin par an en {V5.NOMS_PROD[k - 1]}, non arrondi : somme des produits détaillés (règle d'arbitrage v7, voir Méthode ; "
      "région et France : somme des départements).")

# arrondis : plus fort reste sur les sept produits, familles = sommes des produits arrondis
_VALS7 = [f'[_Produit {c} (brut)]' for c, *_x in PROD7]
ARR7 = f'''{PER}
VAR _b = {comp("mal_logement")} + {comp("residences_secondaires")} + {comp("menages")} + {comp("fluidite")} + {comp("renouvellement")} - {comp("vacants_mobilises")}
VAR _med = SUM(Indicateurs[niveau_vie_median])
{NIV_PAR}
{plus_fort_reste(_VALS7, total="IF(_par, " + " + ".join(f"_rv{i}" for i in range(1, 8)) + ", _b)")}
VAR _nr = IF(_par, ROUND(_b / 10, 0) * 10 - (_r1 + _r2 + _r3 + _r4 + _r5 + _r6 + _r7))'''
_FAM_R = {1: '_r1 + _r2', 2: '_r3', 3: '_r4 + _r5', 4: '_r6', 5: '_r7'}
for k, prod in enumerate([p[0] for p in V.PRODUITS], 1):
    m(D_SY, f'Besoin produit {k}', f'{ARR7}\nRETURN IF({OK_REV} && _b > 0, {_FAM_R[k]})', F_VOL,
      f"Besoin par an en {prod.lower()}, arrondi à la dizaine (plus fort reste : les produits bouclent sur le besoin arrondi).")
for i, (cle, lib, _d, _q) in enumerate(PROD7, 1):
    m(D_SY, f'Besoin {cle}', f'{ARR7}\nRETURN IF({OK_REV} && _b > 0, _r{i})', F_VOL,
      f"Besoin par an en {lib}, arrondi à la dizaine (plus fort reste : les sept produits bouclent sur le besoin arrondi).")

# seuils, prix et solvabilité
for nom, ret, fmt, desc in [
        ('Seuil PSLA (niveau de vie)', '_tP', B.F_EUR, "Niveau de vie annuel sous lequel un ménage est compté sous le plafond PSLA/BRS "
                                                        "(seuil PLS × plafond PSLA / plafond PLS)."),
        ('Zone ABC du territoire', '_zone', None, f"Zone ABC majoritaire des {ZONE_SRC} du territoire (prix plafond du PSLA)."),
        ('Prix d’un 70 m² PSLA', '_coutPs', B.F_EUR, "Prix plafond PSLA hors taxe de la zone, au plus le prix du libre neuf ramené hors "
                                                     "taxe, × (1 + TVA réduite) × 70 m², frais d'acquisition compris : un PSLA ne coûte "
                                                     "pas plus cher que le libre."),
        ('Prix d’un 70 m² BRS', '_coutBr', B.F_EUR, "Prix d'un 70 m² neuf libre × (1 − décote BRS), frais compris (hypothèse de décote : table Parametres)."),
        ('Niveau de vie nécessaire PSLA', '_Sps', B.F_EUR, "Niveau de vie nécessaire pour acheter un 70 m² en PSLA (mêmes crédit, apport et taux d'effort)."),
        ('Niveau de vie nécessaire BRS', '_Sbr', B.F_EUR, "Niveau de vie nécessaire pour acheter un 70 m² en BRS."),
        ('Part des ménages pouvant acheter en PSLA', '1 - _cPs', F_PCT, "Part des ménages dont le revenu permet d'acheter un 70 m² en PSLA."),
        ('Part des ménages pouvant acheter en BRS', '1 - _cBr', F_PCT, "Part des ménages dont le revenu permet d'acheter un 70 m² en BRS."),
        ('Part des ménages sous PSLA', '_cP', F_PCT, "Part des ménages sous le seuil PSLA/BRS."),
        ('Accession aidée utile', 'IF(_acc1 + _brs2 > 0.0005, 1, 0)', B.F_ENT,
         "1 si des ménages vont en accession aidée (PSLA ou BRS) selon la règle d'arbitrage v7, sinon 0."),
        ('Part accession aidée BRS par défaut', 'DIVIDE(_brs2, _acc1 + _brs2)', F_PCT,
         "Part de l'accession aidée comptée en BRS par défaut : ménages au-dessus du plafond PLS, sous le plafond PSLA, qui ne peuvent "
         "pas acheter au prix BRS.")]:
    garde = OK_REV if not nom.startswith('Prix') and not nom.startswith('Zone') else UN
    m(D_V5 if not nom.startswith('Part') and not nom.startswith('Accession') else D_RV, nom,
      f'{REV7}\n{CUMS7}\nRETURN IF({garde}, {ret})', fmt, desc)

# image « Quels produits ? » : anneau à sept produits (palette de la v6 : du vert foncé, le très social, au vert pâle ; libre en gris) et légende
W, H = V.TAILLES['produits']
COUL7 = ['#4E7A12', '#6E9B22', '#97C33D', '#B9DB7E', '#DCEDBE', '#C9CBCE', '#E6E7E9']
cx, cy, r = 92, 105, 74
vars_p = [ARR7]
vars_p += [f'VAR _p{i} = _r{i}' for i in range(1, 8)]
vars_p += ['VAR _tot = _p1 + _p2 + _p3 + _p4 + _p5 + _p6 + _p7',
           'VAR _lli = SUM(Indicateurs[communes_abis]) + SUM(Indicateurs[communes_a]) + SUM(Indicateurs[communes_b1]) > 0']
cum_, arcs = '0', ''
for i in range(1, 8):
    vars_p.append(f'VAR _a{i}0 = -PI() / 2 + 2 * PI() * DIVIDE({cum_}, _tot)')
    cum_ = f'{cum_} + _p{i}'
    vars_p.append(f'VAR _a{i}1 = -PI() / 2 + 2 * PI() * DIVIDE({cum_}, _tot) - 0.012')
    arcs += (f"⟦IF(DIVIDE(_p{i}, _tot) > 0.002, \"<path d='M\" & {n(f'{cx} + {r} * COS(_a{i}0)')} & \",\" & {n(f'{cy} + {r} * SIN(_a{i}0)')}"
             f" & \" A{r},{r} 0 \" & IF(_a{i}1 - _a{i}0 > PI(), 1, 0) & \" 1 \" & {n(f'{cx} + {r} * COS(_a{i}1)')} & \",\" & "
             f"{n(f'{cy} + {r} * SIN(_a{i}1)')} & \"' fill='none' stroke='{COUL7[i - 1]}' stroke-width='36'/>\")⟧")
DET7 = {3: '⟦IF(_lli, "PLS, LLI", "PLS")⟧', 5: 'bail réel solidaire'}   # v7 : plus d'astérisque sans renvoi ; cas expliqué sur la page Méthode
leg, y = '', 20
for i, (cle, lib, det, _q) in enumerate(PROD7, 1):
    d = DET7.get(i, det)
    leg += (f"<circle cx='206' cy='{y - 5}' r='6' fill='{COUL7[i - 1]}'/>"
            + f"<text x='218' y='{y}'><tspan font-size='14' fill='{GRIS}'>{lib}</tspan>"
            + (f"<tspan dx='6' font-size='12' fill='{GRIS_TXT}'>{d}</tspan>" if d else '') + '</text>'
            + texte(W - 2, y, f'⟦{fr10(f"_r{i}")}⟧', 14, True, GRIS, 'end'))
    y += 27
m(D_IMG, 'Image produits', uri('\n'.join(vars_p), S(
    ouvre(W, H) + arcs + texte(cx, cy + 6, f'⟦{fr10("_r1 + _r2 + _r3 + _r4 + _r5 + _r6 + _r7")}⟧', 22, True, GRIS, 'middle')
    + texte(cx, cy + 26, 'logements / an', 12, False, GRIS, 'middle') + leg
    + f"⟦IF(_nr >= 10, {S(texte(0, 208, f'+ ⟦{fr10('_nr')}⟧ non répartis : Antilles et Guyane, revenus non publiés.', 11, False, GRIS_TXT))})⟧"
    + '</svg>'), 'NOT ISBLANK(_b) && _tot > 0 && _med > 0',
    absent_txt='"Revenus non publiés (Filosofi) : pas de détail par produit."'), None,
  "Image « Quels produits ? » : anneau du besoin par produit (sept produits, arrondis qui bouclent) et légende ; « PLS » seul hors "
  "zones Abis, A et B1. Région et France : somme des départements ; en France, le besoin de la Guadeloupe, de la Martinique et "
  "de la Guyane (revenus non publiés) est dit sous l'anneau.")

# ================================================================================================ contrôles v7 (M1)
_s = B._sur
B.CONTROLES[:] = [c for c in B.CONTROLES if c[0] not in (26,)]
B.CONTROLES += [
    (26, 'Part des ménages sous le seuil PLAI, France (%, calage ANCOLS 24 %)', 24, 'ROUND(' + _s('FR', '[Part des ménages sous PLAI]') + ' * 100, 0)'),
    (60, 'Accession aidée Gironde 2020-2030 non nulle (1 = oui)', 1, 'IF(' + _s('DEP-33', '[_Produit 3 (brut)]') + ' > 0, 1, 0)'),
    (61, 'Sept produits arrondis moins besoin arrondi, Gironde', 0,
     _s('DEP-33', ' + '.join(f'[Besoin {c}]' for c, *_x in PROD7) + ' - ROUND([_Besoin brut], -1)')),
]
_PER20 = 'Periode[Periode] = "2020-2030"'


_F20 = 'Parts_departements[periode] = "2020-2030"' + (' && Parts_departements[scenario] = "haut"' if _SC else '')


def _ecart_somme(niveau):
    return 'ROUND(' + ' + '.join(
        f'ABS({_s("FR", f"[_Produit {c} (brut)]")} - CALCULATE({somme_niveau(f"[_Produit {c} (brut)]", niveau, tous=None)}, {_PER20}))'
        for c, *_x in PROD7) + ', 0)'


B.CONTROLES[:] = [c for c in B.CONTROLES if c[0] not in (29,)]
B.CONTROLES += [
    (29, 'Produits France moins somme des régions (sept produits, écarts absolus)', 0, _ecart_somme('Région')),
    (62, 'Produits France moins somme des départements (sept produits, écarts absolus)', 0,
     'ROUND(' + ' + '.join(f'ABS({_s("FR", f"[_Produit {c} (brut)]")} - {somme_parts(c, "Parts_departements[ok] = 1 && " + _F20)})'
                           for c, *_x in PROD7) + ', 0)'),
    (70, 'Parts de la Gironde (table calculée) moins calcul direct (sept produits, écarts absolus)', 0,
     'ROUND(' + ' + '.join(f'ABS({somme_parts(c, "Parts_departements[ok] = 1 && Parts_departements[id_dep] = " + chr(34) + "DEP-33" + chr(34) + " && " + _F20)}'
                           f' - {_s("DEP-33", f"[_Produit {c} (local)]")})' for c, *_x in PROD7) + ', 0)'),
    (68, 'Sept produits arrondis moins somme arrondie des produits, France', 0,
     _s('FR', ' + '.join(f'[Besoin {c}]' for c, *_x in PROD7) + ' - ROUND(' + ' + '.join(f'[_Produit {c} (brut)]' for c, *_x in PROD7)
        + ', -1)')),
    (69, 'Produits France + besoin des départements sans revenus publiés moins besoin France (à la dizaine)', 0,
     'ROUND((' + _s('FR', ' + '.join(f'[_Produit {c} (brut)]' for c, *_x in PROD7) + ' - [_Besoin brut]')
     + f' + SUMX(FILTER(Parts_departements, {_F20} && (Parts_departements[ok] = 0 || Parts_departements[ml] + Parts_departements[rs] '
     '+ Parts_departements[re] <= 0)), Parts_departements[ml] + Parts_departements[rs] + Parts_departements[re])) / 10, 0)'),
]


# ============================================================================================== M2. un seul rythme actuel
import gzip as _gz
import csv as _csv
with _gz.open(B.DONNEES / 'series.csv.gz', 'rt', encoding='utf-8') as _f:
    SERIES = {r['serie'] for r in _csv.DictReader(_f, delimiter=';')}
ESTIMEE = 'commences_estimes' in SERIES
SERIE_MEC = 'commences_estimes' if ESTIMEE else 'commences'
NOM_RYTHME = 'mises en chantier estimées, moyenne 2023-2025'
CORRECTION = ("Série estimée du SDES en date réelle : elle corrige les ouvertures de chantier déclarées en retard, "
              "qui font paraître les dernières années plus basses qu'elles ne sont.")
m(B.D_CQC, '_Construction brute', B.ind('construction_actuelle'), F_VOL,
  f"Rythme actuel : {NOM_RYTHME} (SDES), non arrondi. {CORRECTION}")
m(B.D_CQ, 'Construction actuelle', B.arrondi('[_Construction brute] * [Facteur besoin]', '[Arrondi besoins]'), F_VOL,
  f"Rythme actuel : {NOM_RYTHME} (SDES), multipliées par 10 en cumulé. France sans Mayotte. {CORRECTION}")
m(B.D_CQ, 'Construction actuelle par an', B.arrondi('[_Construction brute]', '[Arrondi besoins]'), F_VOL,
  f"Rythme actuel par an : {NOM_RYTHME}.")
m(D_AU, 'Rythme actuel (ligne)', '[Construction actuelle par an]', F_VOL, f"Rythme actuel ({NOM_RYTHME}).")
m(V.D_DE, 'Rythme actuel (texte)', f'VAR _c = [Construction actuelle par an]\nRETURN IF(NOT ISBLANK(_c), "Rythme actuel " & {fr("_c")})', None,
  f"Étiquette de la ligne du rythme actuel ({NOM_RYTHME}).")
m(D_AU, 'Rythme 2013-2022 (brut)', f'''
VAR _d = {para("rythme_long_debut")}
VAR _f = {para("rythme_long_fin")}
VAR _v = CALCULATE(SUM(Series[valeur]), KEEPFILTERS(Series[serie] = "{SERIE_MEC}"), KEEPFILTERS(Series[annee] >= _d && Series[annee] <= _f))
VAR _n = CALCULATE(DISTINCTCOUNT(Series[annee]), KEEPFILTERS(Series[serie] = "{SERIE_MEC}"), KEEPFILTERS(Series[annee] >= _d && Series[annee] <= _f))
RETURN IF({UN} && _n > 0, DIVIDE(_v, _n))''', F_VOL,
  "Mises en chantier par an, moyenne 2013-2022 (années du paramètre), même série que les barres de la page Aujourd'hui, non arrondie : "
  "rythme de long terme, avant la crise de la construction.")
m(B.D_CQ, 'Conclusion (phrase)', f'''
VAR _f = [Facteur besoin]
VAR _b = [Besoin]
VAR _c = [Construction actuelle]
VAR _m = [Manque]
VAR _cv = [Couverture]
RETURN IF(NOT ISBLANK(_b) && NOT ISBLANK(_c),
    IF([Presque couvert] = 1 && _f = 1, "Il manque " & {B.txt_nombre('_m')} & " logements par an, même avec les vacants remis sur le marché. ")
    & "Il faudrait " & {B.txt_nombre('_b')} & IF(_f = 10, " logements ", " logements par an ") & [Libellé période] & " ; "
    & IF(_f = 10, "les mises en chantier estimées (" & {B.txt_nombre('_c')} & " en 10 ans) en couvrent ",
                  "les mises en chantier estimées (" & {B.txt_nombre('_c')} & " par an, moyenne 2023-2025) en couvrent ")
    & {B.txt_pct('_cv')}
    & IF([Presque couvert] = 1 && _f = 1, ".",
        " : " & IF(_m >= 0, "il en manque " & {B.txt_nombre('_m')}, "la construction dépasse le besoin de " & {B.txt_nombre('-_m')})
        & IF(_f = 10, ".", " par an.")))''', None,
  "Phrase sous la conclusion : besoin, rythme actuel (mises en chantier estimées, moyenne 2023-2025), couverture et manque.")
m(D_AU, 'Note mises en chantier', f'''
VAR _c = [Construction actuelle par an]
RETURN IF(NOT ISBLANK(_c), "Rythme actuel : " & {fr("_c")} & " mises en chantier estimées par an, moyenne 2023-2025 (SDES). "
    & "{CORRECTION if ESTIMEE else "Barres claires : années 2023 et suivantes, provisoires (déclarations tardives) ; la moyenne 2023-2025 vient de la série estimée du SDES, qui les corrige."} "
    & "Ni les autorisations ni les achèvements (DAACT, souvent non déclarés) ne sont retenus.")''', None,
  "Note sous le graphique des mises en chantier : une seule série, la correction des années récentes.")

# graphique « mises en chantier par an » en image : barres par année, besoin, rythme actuel sur 2023-2025, rythme 2013-2022, étiquetés
TAILLE_MEC = (729, 300)
W, H = TAILLE_MEC
AN0, AN1 = 2012, 2025
X0, X1, YB, YH = 52, 552, 262, 34          # zone de tracé : x de 52 à 596, axe à y = 262, haut à 34
_pasx = (X1 - X0) / (AN1 - AN0 + 1)
_v = [f'VAR _y{a} = CALCULATE(SUM(Series[valeur]), KEEPFILTERS(Series[serie] = "{SERIE_MEC}"), KEEPFILTERS(Series[annee] = {a}))'
      for a in range(AN0, AN1 + 1)]
_v += ['VAR _b = [_Besoin brut]', 'VAR _c = [_Construction brute]', 'VAR _l = [Rythme 2013-2022 (brut)]', 'VAR _k = [Classe]',
       'VAR _pc = [Presque couvert]',
       f'VAR _mx0 = MAX(MAX(MAX({", ".join(f"_y{a}" for a in range(AN0, AN0 + 2))}), MAX(_b, _c)), _l)']
_mx = '_mx0'
for a in range(AN0 + 2, AN1 + 1):
    _v.append(f'VAR _mx{a} = MAX({_mx}, _y{a})')
    _mx = f'_mx{a}'
_v += [f'VAR _mx = {_mx} * 1.08', 'VAR _p10 = POWER(10, INT(LOG10(_mx / 4)))',
       'VAR _st = SWITCH(TRUE(), _mx / _p10 <= 5, _p10, _mx / (2 * _p10) <= 5, 2 * _p10, _mx / (5 * _p10) <= 5, 5 * _p10, 10 * _p10)',
       f'VAR _kc = IF(_pc = 1, "{PRESQUE}", SWITCH(_k, 1, "{COUVERT}", 2, "{VACANTS}", 3, "{NON_COUVERT}", "{GRIS_CL}"))']


def _yy(expr):
    return f'{YB} - ({expr}) / _mx * {YB - YH}'


_svg = ouvre(W, H)
for g in range(1, 6):   # lignes de repère
    _svg += (f"⟦IF({g} * _st <= _mx, \"<line x1='{X0}' x2='{X1}' y1='\" & {n(_yy(f'{g} * _st'))} & \"' y2='\" & {n(_yy(f'{g} * _st'))} "
             f"& \"' stroke='#E6E7E8' stroke-width='1'/>\" & \"<text x='{X0 - 6}' y='\" & {n(_yy(f'{g} * _st') + ' + 4')} & \"' font-size='12' "
             f"text-anchor='end' fill='{GRIS_TXT}' font-family='Arial'>\" & FORMAT({g} * _st, \"#,0\", \"fr-FR\") & \"</text>\")⟧")
_svg += f"<line x1='{X0}' x2='{X1}' y1='{YB}' y2='{YB}' stroke='#A9ABAF' stroke-width='1'/>"
for i, a in enumerate(range(AN0, AN1 + 1)):
    xb = X0 + i * _pasx + (_pasx - 26) / 2
    prov = (not ESTIMEE) and a >= 2023
    coul = FRANCE if prov else '#8C8F94'
    _svg += (f"⟦IF(_y{a} > 0, \"<rect x='{xb:.1f}' y='\" & {n(_yy(f'_y{a}'))} & \"' width='26' height='\" & {n(f'(_y{a}) / _mx * {YB - YH}')} "
             f"& \"' fill='{coul}' rx='2'/>\")⟧")
    _svg += texte(xb + 13, YB + 17, str(a) if a % 2 == 0 or a == AN1 else '', 12, False, GRIS_TXT, 'middle') if (a % 2 == 0 or a == AN1) else ''
if not ESTIMEE:
    xp = X0 + (2023 - AN0) * _pasx
    _svg += texte(xp + 1.5 * _pasx, YB + 34, 'provisoire', 12, False, GRIS_TXT, 'middle')
# rythme 2013-2022 : pointillés de 2013 jusqu'au bout de l'axe (repère), étiqueté à droite avec le besoin et le rythme actuel
xl0 = X0 + (2013 - AN0) * _pasx + 4
_svg += (f"⟦IF(_l > 0, \"<line x1='{xl0:.1f}' x2='{X1}' y1='\" & {n(_yy('_l'))} & \"' y2='\" & {n(_yy('_l'))} & \"' stroke='{GRIS}' "
         f"stroke-width='2' stroke-dasharray='2 4'/>\")⟧")
# rythme actuel : 2023-2025, couleur de la classe
xr0, xr1 = X0 + (2023 - AN0) * _pasx + 2, X1
_svg += (f"⟦IF(_c > 0, \"<line x1='{xr0:.1f}' x2='{xr1:.1f}' y1='\" & {n(_yy('_c'))} & \"' y2='\" & {n(_yy('_c'))} & \"' stroke='\" & _kc & \"' "
         f"stroke-width='4' stroke-linecap='round'/>\")⟧")
# besoin : tirets sur toute la largeur
_svg += (f"⟦IF(_b > 0, \"<line x1='{X0}' x2='{X1}' y1='\" & {n(_yy('_b'))} & \"' y2='\" & {n(_yy('_b'))} & \"' stroke='{GRIS}' stroke-width='2.5' "
         f"stroke-dasharray='8 5'/>\")⟧")
# étiquettes à droite (écartées si trop proches)
# trois étiquettes (besoin, rythme actuel, rythme 2013-2022) : triées de haut en bas, 34 px au moins entre deux
_v += [f'VAR _yb = {_yy("_b")}', f'VAR _yc = {_yy("_c")}', f'VAR _yl = IF(_l > 0, {_yy("_l")}, {YB})',
       'VAR _s0 = MIN(MIN(_yb, _yc), _yl)', 'VAR _s2 = MAX(MAX(_yb, _yc), _yl)', 'VAR _s1 = _yb + _yc + _yl - _s0 - _s2',
       'VAR _p0 = MAX(_s0, 16)', 'VAR _p1 = MAX(_s1, _p0 + 34)', 'VAR _p2 = MAX(_s2, _p1 + 34)',
       'VAR _rb = INT(_yc < _yb) + INT(_yl < _yb)', 'VAR _rc = INT(_yb <= _yc) + INT(_yl < _yc)', 'VAR _rl = INT(_yb <= _yl) + INT(_yc <= _yl)',
       'VAR _ybl = SWITCH(_rb, 0, _p0, 1, _p1, _p2)', 'VAR _ycl = SWITCH(_rc, 0, _p0, 1, _p1, _p2)', 'VAR _yll = SWITCH(_rl, 0, _p0, 1, _p1, _p2)']
_svg += (f"⟦IF(_b > 0, \"<text x='{X1 + 10}' y='\" & {n('_ybl - 2')} & \"' font-size='14' font-weight='700' fill='{GRIS}' font-family='Arial'>"
         f"Besoin \" & FORMAT(ROUND(_b, -1), \"#,0\", \"fr-FR\") & \"</text><text x='{X1 + 10}' y='\" & {n('_ybl + 14')} & \"' font-size='12' fill='{GRIS_TXT}' "
         f"font-family='Arial'>par an, \" & [Période choisie] & \"</text>\")⟧")
_svg += (f"⟦IF(_c > 0, \"<text x='{X1 + 10}' y='\" & {n('_ycl - 2')} & \"' font-size='14' font-weight='700' fill='{GRIS}' font-family='Arial'>"
         f"Rythme actuel \" & FORMAT(ROUND(_c, -1), \"#,0\", \"fr-FR\") & \"</text><text x='{X1 + 10}' y='\" & {n('_ycl + 14')} & \"' font-size='12' "
         f"fill='{GRIS_TXT}' font-family='Arial'>moyenne 2023-2025</text>\")⟧")
_svg += (f"⟦IF(_l > 0, \"<text x='{X1 + 10}' y='\" & {n('_yll - 2')} & \"' font-size='14' font-weight='700' fill='{GRIS}' font-family='Arial'>"
         f"Rythme 2013-2022</text><text x='{X1 + 10}' y='\" & {n('_yll + 14')} & \"' font-size='12' fill='{GRIS_TXT}' font-family='Arial'>\" "
         f"& FORMAT(ROUND(_l, -1), \"#,0\", \"fr-FR\") & \" par an</text>\")⟧")
m(D_IMG, 'Image mises en chantier', uri('\n'.join(_v), S(_svg + '</svg>'), 'NOT ISBLANK(_c) || NOT ISBLANK(_b)'), None,
  f"Graphique de la page Aujourd'hui : mises en chantier par an ({'série estimée du SDES' if ESTIMEE else 'série observée, 2023 et après provisoires'}), "
  "besoin par an (tirets), rythme actuel sur 2023-2025 (couleur de la classe), rythme 2013-2022 (pointillés), étiquetés directement.")


# ============================== V5. en-tête : « Vous regardez » en pastille vert pâle, pictogramme vert (palette de la v6, demande de l'équipe projet)
V.TAILLES['badge'] = (690, 54)
W, H = V.TAILLES['badge']
SCEN_TXT = '" · scénario " & [Scénario choisi]' if B.SCENARIOS else '""'
# largeur estimée : « Vous regardez » 112, nom en gras 12,4 par caractère, détail et scénario 7,6 ; place : 650
BADGE7 = ('VAR _n0 = ' + V.court('[Badge nom]') + '\nVAR _det0 = [Badge détail]\n'
          f'VAR _sc = IF({UN}, {SCEN_TXT}, "")\n'
          'VAR _det = IF(LEN(_det0) > 0, " · " & _det0, "")\n'
          'VAR _d = IF(130 + LEN(_n0) * 12.4 + (LEN(_det) + LEN(_sc)) * 7.6 > 650, IF(LEN(SELECTEDVALUE(Territoires[niveau])) > 0 && '
          'SELECTEDVALUE(Territoires[niveau]) <> "France", " · " & SELECTEDVALUE(Territoires[niveau]), ""), _det)\n'
          'VAR _place = INT((650 - 130 - (LEN(_d) + LEN(_sc)) * 7.6) / 12.4)\n'
          'VAR _nom = IF(LEN(_n0) > _place, LEFT(_n0, _place - 1) & "…", _n0)')
m(V.D_HD, 'Badge nom', f'''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
RETURN IF(NOT {UN}, "Choisissez un territoire", IF(_niv = "France", "France entière", SELECTEDVALUE(Territoires[nom])))''', None,
  "Nom du territoire choisi, pour la pastille « Vous regardez » ; « Choisissez un territoire » si aucun n'est choisi.")
m(V.D_HD, 'Badge détail', f'''
VAR _niv = SELECTEDVALUE(Territoires[niveau])
VAR _reg = SELECTEDVALUE(Territoires[nom_region])
RETURN IF(NOT {UN}, "dans la liste à gauche", IF(_niv = "France", "",
    _niv & IF(_niv IN {{"Département", "Zone d'emploi", "EPCI"}} && NOT ISBLANK(_reg), " · " & _reg)))''', None,
  "Niveau et région du territoire choisi, pour la pastille « Vous regardez ».")
m(D_IMG, 'Image badge', uri(BADGE7, S(
    ouvre(W, H) + f"<rect x='0' y='0' width='{W}' height='{H}' rx='27' fill='#EEF6E0'/>" + V5.pastille('repere', 28, 27, 17, '#FFFFFF', VERT, 20)
    + f"<text x='56' y='35'><tspan font-size='14' fill='{GRIS_NOTE}'>Vous regardez</tspan>"
    + f"<tspan dx='12' font-size='22' font-weight='700' fill='{GRIS}'>⟦_nom⟧</tspan>"
    + f"<tspan dx='4' font-size='14' fill='{GRIS_NOTE}'>⟦_d & _sc⟧</tspan></text></svg>")), None,
  "Pastille « Vous regardez » de l'en-tête (palette de la v6) : vert pâle, pictogramme vert, territoire en gris foncé, niveau, région et scénario.")
m(D_IMG, 'Image badge référence', '"data:image/svg+xml;utf8," & SUBSTITUTE(' + S(
    ouvre(W, H) + f"<rect x='0' y='0' width='{W}' height='{H}' rx='27' fill='#EEF6E0'/>" + V5.pastille('livre', 28, 27, 17, '#FFFFFF', VERT, 20)
    + f"<text x='56' y='35'><tspan font-size='17' font-weight='700' fill='{GRIS}'>Pages de référence</tspan>"
    + f"<tspan dx='10' font-size='14' fill='{GRIS_NOTE}'>valables pour tous les territoires</tspan></text></svg>") + ', "#", "%23")', None,
  "Pastille de l'en-tête des pages Méthode et Hypothèses : pages de référence, valables pour tous les territoires.")

# =========================================================================== M6. fourchette des scénarios (bas, central, haut)
if B.SCENARIOS:
    for sc in ('bas', 'central', 'haut'):
        m(B.D_CQC, f'_Besoin brut ({sc})', f'''
VAR _p = [Période choisie]
RETURN IF({UN}, CALCULATE(SUM(Besoins_periode[besoin_construction]), KEEPFILTERS(Besoins_periode[periode] = _p),
    KEEPFILTERS(Besoins_periode[scenario] = "{sc}")))''', F_VOL, f"Besoin en construction par an de la période choisie, scénario {sc} du SDES, non arrondi.")
    FOURCHETTE = '''VAR _bb = [_Besoin brut (bas)]
VAR _bc = [_Besoin brut (central)]
VAR _bh = [_Besoin brut (haut)]
VAR _bmin = MIN(MIN(_bb, _bc), _bh)
VAR _bmax = MAX(MAX(_bb, _bc), _bh)
VAR _cons = [_Construction brute]'''
    m(D_SY, 'Fourchette besoin (texte)', f'''{FOURCHETTE}
VAR _f = [Facteur besoin]
RETURN IF(NOT ISBLANK(_bb) && NOT ISBLANK(_bh), "de " & {fr10("_bmin * _f")} & " à " & {fr10("_bmax * _f")} & " selon le scénario")''', None,
      "Fourchette du besoin selon le scénario de population du SDES (bas, central, haut), sous le chiffre du besoin.")
    m(D_SY, 'Fourchette couverture (texte)', f'''{FOURCHETTE}
RETURN IF(NOT ISBLANK(_bb) && NOT ISBLANK(_bh) && _bmin > 0, "entre " & {pct("DIVIDE(_cons, _bmax)")} & " et " & {pct("DIVIDE(_cons, _bmin)")}
    & " selon le scénario")''', None, "Fourchette de la couverture selon le scénario de population du SDES.")
else:
    m(D_SY, 'Fourchette besoin (texte)', '""', None, "Sans scénarios : vide.")
    m(D_SY, 'Fourchette couverture (texte)', '""', None, "Sans scénarios : vide.")

# ============================================================== V5. bande des chiffres clés de la page En synthèse (image)
V.TAILLES['kpi'] = (1562, 104)
W, H = V.TAILLES['kpi']
COUL_CLASSE7 = f'IF(_pc = 1, "{PRESQUE}", SWITCH(_k, 1, "{COUVERT}", 2, "{VACANTS}", 3, "{NON_COUVERT}", "{GRIS_CL}"))'
vk = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _b = [Besoin]', 'VAR _c = [Construction actuelle]', 'VAR _cv = [Couverture]',
      'VAR _m = [Logements manquants]', 'VAR _k = [Classe]', 'VAR _pc = [Presque couvert]', f'VAR _kc = {COUL_CLASSE7}',
      'VAR _fb = [Fourchette besoin (texte)]', 'VAR _fc = [Fourchette couverture (texte)]',
      'VAR _cp = [Couverture (parent)]', 'VAR _cf = [Couverture (France)]', 'VAR _np = [Territoire parent]',
      'VAR _cmp = SWITCH(_niv, "France", _fc, "Région", "France " & ' + pct('_cf') + ', '
      'IF(LEN(_np) > 22, LEFT(_np, 21) & "…", _np) & " " & ' + pct('_cp') + ' & " · France " & ' + pct('_cf') + ')',
      'VAR _fa = IF([Facteur besoin] = 10, "en 10 ans", "par an")']
ROUGE_MANQUE = '#C8102E'   # logements manquants de la page En synthèse en rouge profond (demande du 21 décembre 2026) ; ailleurs, « non couvert » reste rose
lw = W / 4
kp = ''
for i in range(1, 4):
    kp += f"<line x1='{i * lw:.0f}' x2='{i * lw:.0f}' y1='16' y2='88' stroke='#E6E7E9' stroke-width='1'/>"
cols = [("⟦" + fr10('_b') + "⟧", 'logements à construire ⟦_fa⟧', '⟦_fb⟧', GRIS, 33),
        ("⟦" + fr10('_c') + "⟧", 'mises en chantier estimées ⟦_fa⟧', 'moyenne 2023-2025 (SDES)', GRIS, 33),
        ("⟦" + pct('_cv') + "⟧", 'du besoin couvert', '⟦_cmp⟧', GRIS, 33),
        ("⟦" + fr10('_m') + "⟧", '⟦IF(_m > 0, "logements manquants " & _fa, "logement manquant : besoin couvert")⟧', '', ROUGE_MANQUE, 40)]
for i, (val, lib, sous, coul, t) in enumerate(cols):
    x = i * lw + 28
    c = f"⟦IF(_m > 0, \"{ROUGE_MANQUE}\", \"{GRIS}\")⟧" if i == 3 else coul
    kp += (f"<text x='{x:.0f}' y='{48 if t < 40 else 52}' font-size='{t}' font-weight='700' fill='{c}'>{val}</text>"
           + (f"<circle cx='⟦{n(f'{x:.0f} + LEN({pct(chr(95) + chr(99) + chr(118))}) * 19 + 16')}⟧' cy='36' r='9' fill='⟦_kc⟧'/>" if i == 2 else '')
           + texte(x, 74, lib, 14, i == 3, GRIS if i != 3 else f"⟦IF(_m > 0, \"{ROUGE_MANQUE}\", \"{GRIS}\")⟧")
           + (texte(x, 94, sous, 12, False, GRIS_TXT) if sous else ''))
m(D_IMG, 'Image chiffres clés', uri('\n'.join(vk), S(ouvre(W, H) + kp + '</svg>'), 'NOT ISBLANK(_b)'), None,
  "Bande des chiffres clés de la page En synthèse : besoin (fourchette des scénarios), rythme actuel, couverture (pastille de la "
  "classe ; parent et France), logements manquants en rouge profond, un cran plus grand.")

# ================================================================== V1. jauges de la page Aujourd'hui : couleur de la classe
W, H = V.TAILLES['jauges']
vj = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
      'VAR _c1 = [Couverture]', 'VAR _l1 = SELECTEDVALUE(Territoires[nom])', 'VAR _k = [Classe]', 'VAR _pc = [Presque couvert]',
      f'VAR _kc = {COUL_CLASSE7}',
      'VAR _c2 = IF(_nb = 3, [Couverture (parent)], [Couverture (France)])', 'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")',
      'VAR _c3 = [Couverture (France)]', 'VAR _l3 = "France"', 'VAR _fc = [Fourchette couverture (texte)]']
jauges = ''
for i in range(1, 4):
    vj += [f'VAR _x{i} = {W / 2} + ({i} - 1 - (_nb - 1) / 2) * 239', f'VAR _t{i} = MAX(0, MIN(1, _c{i}))',
           f'VAR _ax{i} = _x{i} + 100 * COS(PI() * (1 - _t{i}))', f'VAR _ay{i} = 124 - 100 * SIN(PI() * (1 - _t{i}))']
    col = '⟦_kc⟧' if i == 1 else (f'⟦IF(_nb = 3, "{PARENT}", "{FRANCE}")⟧' if i == 2 else FRANCE)
    lab = (f"<text x='⟦{n(f'_x{i}')}⟧' y='176' font-size='17' font-weight='700' fill='{GRIS}' text-anchor='middle'>⟦IF(LEN(_l1) > 24, LEFT(_l1, 23) & \"…\", _l1)⟧</text>"
           f"<text x='⟦{n(f'_x{i}')}⟧' y='198' font-size='12' fill='{GRIS_TXT}' text-anchor='middle'>⟦_fc⟧</text>" if i == 1 else
           f"<text x='⟦{n(f'_x{i}')}⟧' y='176' font-size='17' fill='{GRIS}' text-anchor='middle'>⟦IF(LEN(_l{i}) > 24, LEFT(_l{i}, 23) & \"…\", _l{i})⟧</text>")
    jauges += (f"⟦IF(_nb >= {i} && NOT ISBLANK(_c{i}), "
               + S(f"<path d='M⟦{n(f'_x{i} - 100')}⟧,124 A100,100 0 0 1 ⟦{n(f'_x{i} + 100')}⟧,124' fill='none' stroke='#EEEFF0' stroke-width='26' stroke-linecap='round'/>"
                   + f"<path d='M⟦{n(f'_x{i} - 100')}⟧,124 A100,100 0 0 1 ⟦{n(f'_ax{i}')}⟧,⟦{n(f'_ay{i}')}⟧' fill='none' stroke='{col}' stroke-width='26' stroke-linecap='round'/>"
                   + f"<text x='⟦{n(f'_x{i}')}⟧' y='116' font-size='33' font-weight='700' fill='{GRIS}' text-anchor='middle'>⟦{pct(f'_c{i}')}⟧</text>"
                   + lab)
               + ')⟧')
m(D_IMG, 'Image jauges', uri('\n'.join(vj), S(ouvre(W, H) + jauges + '</svg>'), f'{UN} && NOT ISBLANK(_c1)'), None,
  "Jauges « Part du besoin couverte » : arc du territoire à la couleur de sa classe (rose, rose clair si presque couvert, jaune, "
  "vert), parent en gris moyen, France en gris clair ; fourchette des scénarios sous le territoire.")
W, H = V.TAILLES['b1000']
vb = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
      'VAR _v1 = [Besoin pour 1 000 ménages]', 'VAR _l1 = SELECTEDVALUE(Territoires[nom])',
      'VAR _v2 = IF(_nb = 3, [Besoin pour 1 000 ménages (parent)], [Besoin pour 1 000 ménages (France)])',
      'VAR _l2 = IF(_nb = 3, [Territoire parent], "France")', 'VAR _v3 = [Besoin pour 1 000 ménages (France)]', 'VAR _l3 = "France"',
      'VAR _w = (717 - (_nb - 1) * 12) / _nb']
tu = ''
for i in range(1, 4):
    vb.append(f'VAR _x{i} = ({i} - 1) * (_w + 12)')
    fond_c = TERR if i == 1 else (f'⟦IF(_nb = 3, "{PARENT}", "{FRANCE}")⟧' if i == 2 else FRANCE)
    tu += (f"⟦IF(_nb >= {i}, "
           + S(f"<rect x='⟦{n(f'_x{i}')}⟧' y='0' width='⟦{n('_w')}⟧' height='94' rx='14' fill='{V.FOND}'/>"
               + f"<g transform='translate(⟦{n(f'_x{i}')}⟧,0)'><rect x='0' y='0' width='8' height='94' rx='4' fill='{fond_c}'/>"
               + texte(28, 46, f'⟦{fr(f"_v{i}", 1)}⟧', 28, True)
               + texte(28, 74, f'⟦IF(LEN(_l{i}) > 20, LEFT(_l{i}, 19) & "…", _l{i})⟧', 17, i == 1) + '</g>')
           + ')⟧')
m(D_IMG, 'Image besoin 1 000 ménages', uri('\n'.join(vb), S(ouvre(W, H) + tu + '</svg>'), f'{UN} && NOT ISBLANK(_v1)'), None,
  "Tuiles « Besoin par an pour 1 000 ménages » : territoire (liseré gris foncé, nom en gras), parent (gris moyen) et France (gris clair).")

# =================================================== M6. décomposition du besoin : arrondis qui bouclent (plus fort reste)
COMPO = [('Croissance des ménages', 'menages'), ('Fluidité du parc', 'fluidite'), ('Résidences secondaires (besoin)', 'residences_secondaires'),
         ('Renouvellement du parc', 'renouvellement'), ('Résorption du mal-logement', 'mal_logement')]
_cv = [f'{PER}', 'VAR _f = [Facteur besoin]'] + [f'VAR _x{i} = {comp(c)} * _f' for i, (_n, c) in enumerate(COMPO, 1)]
_cv += [f'VAR _vac = ROUND({comp("vacants_mobilises")} * _f, -1)', 'VAR _bes = ROUND([_Besoin brut] * _f, -1)']
DECOMP = '\n'.join(_cv) + '\n' + plus_fort_reste([f'_x{i}' for i in range(1, 6)], total='_bes + _vac', pre='_d')
for i, (nom, _c) in enumerate(COMPO, 1):
    m(B.D_CQ, f'{nom} (arrondi)', f'{DECOMP}\nRETURN IF({UN} && NOT ISBLANK(_x{i}), _d{i})', F_VOL,
      f"{nom} : composante arrondie à la dizaine par la méthode du plus fort reste, pour que la décomposition boucle sur le besoin.")
m(B.D_CQ, 'Vacants remis sur le marché (arrondi)', f'{DECOMP}\nRETURN IF({UN}, _vac)', F_VOL, "Vacants remis sur le marché, arrondis à la dizaine.")
m(B.D_CQ, 'Besoin (arrondi)', f'{DECOMP}\nRETURN IF({UN} && NOT ISBLANK([_Besoin brut]), _bes)', F_VOL, "Besoin arrondi à la dizaine.")
B.CONTROLES += [
    (63, 'Décomposition arrondie moins besoin arrondi, Gironde', 0,
     _s('DEP-33', ' + '.join(f'[{nm} (arrondi)]' for nm, _c in COMPO) + ' - [Vacants remis sur le marché (arrondi)] - [Besoin (arrondi)]')),
    (64, 'Décomposition arrondie moins besoin arrondi, France', 0,
     _s('FR', ' + '.join(f'[{nm} (arrondi)]' for nm, _c in COMPO) + ' - [Vacants remis sur le marché (arrondi)] - [Besoin (arrondi)]')),
]

# ============================================================== M6. stock de mal-logement, vacants (base du SDES, LOVAC)
m(D_AU, 'Note décomposition', f'''
VAR _st = SUM(Indicateurs[stock_mal_logement])
VAR _lv = SUM(Indicateurs[vacants_longue_duree])
RETURN IF({UN}, IF(_st > 0, "Mal-logement : " & {fr10("_st")} & " ménages sans logement autonome aujourd’hui, résorption prévue de 2027 à 2042 dans le calcul. ")
    & "Vacants remis : ceux qui ramènent la vacance à 5 % du parc, sur la base du recensement (SDES)"
    & IF(_lv > 0, " ; potentiel LOVAC : " & {fr10("_lv")} & " logements vacants depuis plus de deux ans.", "."))''', None,
  "Note sous la décomposition du besoin : stock de mal-logement et calendrier de résorption, base des vacants remis (SDES) et "
  "potentiel LOVAC (vacants de plus de deux ans).")


# ========================================================== V4. pastilles des cartes : libellés courts sur une ligne (≥ 11 pt)
# (tables « Vue carte » et « Tri carte » de generer_pbip.py : « Voisins », « Découpage », « Manque / an », « Pour 1 000 ménages »)
def _libelles_courts():
    for i, (dos, nom, expr, fmt, desc) in enumerate(B.MESURES):
        e = (expr.replace('"Parmi ses voisins"', '"Voisins"').replace('"Son découpage"', '"Découpage"')
             .replace('"Manque par an"', '"Manque / an"'))
        d = desc.replace('« Parmi ses voisins »', '« Voisins »').replace('« Son découpage »', '« Découpage »')
        if e != expr or d != desc:
            B.MESURES[i] = (dos, nom, e, fmt, d)


# ================================================================== M4. tailles : T1, T2, T3, T4, T5 et plus, sans chevauchement
EMM = 'emm2_p1' in COLS_IND and 'emm2_maison_p3' in COLS_IND
PIECES = ['p1', 'p2', 'p3', 'p4', 'p5p']
NOMS_T = ['T1', 'T2', 'T3', 'T4', 'T5 et plus']
if EMM:
    DIST_T = '\n'.join(f'VAR _e{k} = SUM(Indicateurs[emm2_{p}])' for k, p in enumerate(PIECES, 1)) + '\n' + \
             '\n'.join(f'VAR _o{k} = SUM(Indicateurs[rp_{p}])' for k, p in enumerate(PIECES, 1)) + '''
VAR _et = _e1 + _e2 + _e3 + _e4 + _e5
VAR _ot = _o1 + _o2 + _o3 + _o4 + _o5
''' + '\n'.join(f'VAR _d{k} = IF(_et > 0, DIVIDE(_e{k}, _et), DIVIDE(_o{k}, _ot))' for k in range(1, 6))
    TAILLES7 = f'''{PER}
VAR _ml = {comp("mal_logement")}
VAR _re = {comp("menages")} + {comp("fluidite")} + {comp("renouvellement")} + {comp("residences_secondaires")} - {comp("vacants_mobilises")}
VAR _b = _ml + _re
VAR _pm = {para("part_t1t2_mal_logement")}
{DIST_T}
VAR _w1 = _re * _d1 + _ml * _pm * DIVIDE(_d1, _d1 + _d2)
VAR _w2 = _re * _d2 + _ml * _pm * DIVIDE(_d2, _d1 + _d2)
VAR _w3 = _re * _d3 + _ml * (1 - _pm) * DIVIDE(_d3, _d3 + _d4 + _d5)
VAR _w4 = _re * _d4 + _ml * (1 - _pm) * DIVIDE(_d4, _d3 + _d4 + _d5)
VAR _w5 = _re * _d5 + _ml * (1 - _pm) * DIVIDE(_d5, _d3 + _d4 + _d5)
VAR _kt = DIVIDE(_b, MAX(_w1, 0) + MAX(_w2, 0) + MAX(_w3, 0) + MAX(_w4, 0) + MAX(_w5, 0))'''
    OK_T = f'{UN} && _b > 0 && _d1 + _d2 + _d3 + _d4 + _d5 > 0'
    for k, nom in enumerate(NOMS_T, 1):
        m(D_V5, f'_Besoin {nom} (brut)', f'{TAILLES7}\nRETURN IF({OK_T}, MAX(_w{k}, 0) * _kt)', F_VOL,
          f"Besoin par an en {nom}, non arrondi : besoin hors mal-logement selon le nombre de pièces des logements des ménages emménagés "
          "depuis moins de deux ans (recensement 2023) ; mal-logement surtout en T1-T2 (paramètre).")
    ARR_T = f'{TAILLES7}\n' + plus_fort_reste([f'MAX(_w{k}, 0) * _kt' for k in range(1, 6)], total='_b', pre='_t')
    for k, nom in enumerate(NOMS_T, 1):
        m(D_SY, f'Besoin {nom}', f'{ARR_T}\nRETURN IF({OK_T}, _t{k})', F_VOL,
          f"Besoin par an en {nom}, arrondi à la dizaine (plus fort reste : les cinq tailles bouclent sur le besoin arrondi).")
    # anciennes mesures (contrôles, part T1-T2) : T1-T2, T3, T4, T5 et plus, sans chevauchement
    for k, expr in enumerate(['[_Besoin T1 (brut)] + [_Besoin T2 (brut)]', '[_Besoin T3 (brut)]', '[_Besoin T4 (brut)]',
                              '[_Besoin T5 et plus (brut)]'], 1):
        m(D_V5, f'_Taille {k} (brut)', expr, F_VOL, "Besoin par an par taille (v7 : T1-T2, T3, T4, T5 et plus, sans chevauchement).")
    m(D_SY, 'Besoin par taille', '''
VAR _o = SELECTEDVALUE(Tailles[Ordre])
VAR _v = SWITCH(_o, 1, [_Taille 1 (brut)], 2, [_Taille 2 (brut)], 3, [_Taille 3 (brut)], 4, [_Taille 4 (brut)])
RETURN IF(NOT ISBLANK(_v), ROUND(_v, -1))''', F_VOL, "Besoin par an par taille de logement (T1-T2, T3, T4, T5 et plus).")
    # image « Quelle taille ? » : cinq barres, personnes par logement de cette taille sous chaque barre
    V.TAILLES['tailles7'] = (463, 226)
    W, H = V.TAILLES['tailles7']
    vt = [ARR_T] + [f'VAR _pp{k} = DIVIDE(SUM(Indicateurs[rp_pers_{p}]), SUM(Indicateurs[rp_{p}]))' for k, p in enumerate(PIECES, 1)]
    vt += ['VAR _mx = MAX(MAX(MAX(_t1, _t2), MAX(_t3, _t4)), _t5)']
    bw, gap = 66, (W - 5 * 66) / 4
    st = ''
    for k, nom in enumerate(NOMS_T, 1):
        x = (k - 1) * (bw + gap)
        st += (f"<rect x='{x:.1f}' y='⟦{n(f'150 - 118 * DIVIDE(_t{k}, _mx)')}⟧' width='{bw}' height='⟦{n(f'118 * DIVIDE(_t{k}, _mx)')}⟧' rx='4' "
               f"fill='⟦IF(_t{k} = _mx, \"{VERT}\", \"{GRIS_CL}\")⟧'/>"
               + f"<text x='{x + bw / 2:.1f}' y='⟦{n(f'142 - 118 * DIVIDE(_t{k}, _mx)')}⟧' font-size='14' font-weight='700' fill='{GRIS}' "
                 f"text-anchor='middle'>⟦{fr10(f'_t{k}')}⟧</text>"
               + texte(x + bw / 2, 174, nom.replace(' et plus', '+'), 14, True, GRIS, 'middle')
               + texte(x + bw / 2, 194, f'⟦{fr(f"_pp{k}", 1)}⟧ pers.', 12, False, GRIS_TXT, 'middle'))
    st += texte(0, 218, 'Sous chaque barre : personnes par logement de cette taille aujourd’hui (moyenne).', 12, False, GRIS_TXT)
    m(D_IMG, 'Image tailles', uri('\n'.join(vt), S(ouvre(W, H) + st + '</svg>'), f'{OK_T}'), None,
      "Image « Quelle taille ? » : besoin par an en T1, T2, T3, T4, T5 et plus (selon les logements des ménages emménagés depuis moins "
      "de deux ans) ; sous chaque barre, le nombre moyen de personnes par logement de cette taille (recensement 2023).")
    m(D_SY, 'Phrase taille', f'''
VAR _e12 = SUM(Indicateurs[emm2_p1]) + SUM(Indicateurs[emm2_p2])
VAR _et = {" + ".join(f"SUM(Indicateurs[emm2_{p}])" for p in PIECES)}
VAR _b12 = [_Besoin T1 (brut)] + [_Besoin T2 (brut)]
RETURN IF({UN} && _et > 0, "Emménagés depuis moins de deux ans : " & {pct("DIVIDE(_e12, _et)")} & " en T1-T2 ; besoin : "
    & {pct("DIVIDE(_b12, [_Besoin brut])")} & ", mal-logement compris.")''', None,
      "Phrase sous « Quelle taille ? » : part des T1-T2 chez les emménagés récents et dans le besoin.")

# ============================================================= M3. forme : tirée de la demande (emménagés récents), plus circulaire
if EMM:
    PART_M_T3 = ('DIVIDE(' + ' + '.join(f'SUM(Indicateurs[emm2_maison_{p}])' for p in PIECES[2:]) + ', '
                 + ' + '.join(f'SUM(Indicateurs[emm2_maison_{p}]) + SUM(Indicateurs[emm2_appart_{p}])' for p in PIECES[2:]) + ')')
    m(D_V5, 'Part maisons T3 et plus (emménagés)', f'''
VAR _p = {PART_M_T3}
VAR _r = DIVIDE(SUM(Indicateurs[rp_maisons]), SUM(Indicateurs[residences_principales]))
RETURN IF({UN}, COALESCE(_p, _r))''', F_PCT,
      "Part de maisons parmi les logements de 3 pièces et plus des ménages emménagés depuis moins de deux ans (recensement 2023) ; "
      "à défaut, part des maisons dans les résidences principales.")
    m(D_V5, 'Part T1-T2 (besoin)', 'DIVIDE([_Taille 1 (brut)], [_Besoin brut])', F_PCT, "Part des T1-T2 dans le besoin par an.")
    m(D_V5, '_Part maisons propre', f'''
VAR _p = [Part maisons T3 et plus (emménagés)]
VAR _s = [Part T1-T2 (besoin)]
RETURN IF(NOT ISBLANK(_p) && NOT ISBLANK(_s), _s * (1 - {para("part_collectif_t1t2")}) + (1 - _s) * _p)''', F_PCT,
      "Part de maisons du besoin : T1-T2 en collectif (paramètre), T3 et plus selon la part de maisons chez les ménages emménagés "
      "depuis moins de deux ans (la demande), et non plus selon les mises en chantier.")
    m(D_SY, 'Part maisons (besoin)', '[_Part maisons propre]', F_PCT,
      "Part de maisons dans le besoin : T1-T2 en collectif, T3 et plus selon la part de maisons chez les ménages emménagés depuis moins "
      "de deux ans du territoire (recensement 2023).")
# production par forme : même total que le rythme actuel, parts 2022-2024 par type
MEC7 = f'(SUM(Indicateurs[construction_actuelle]) * {V.PART_MAISONS_MEC})'
MEC7_C = f'(SUM(Indicateurs[construction_actuelle]) * (1 - {V.PART_MAISONS_MEC}))'
m(D_SY, 'Mises en chantier de maisons par an', f'IF({UN}, {MEC7})', F_VOL,
  "Maisons mises en chantier par an : rythme actuel (mises en chantier estimées, moyenne 2023-2025) × part des maisons dans les "
  "mises en chantier 2022-2024.")
m(D_SY, 'Mises en chantier en collectif par an', f'IF({UN}, {MEC7_C})', F_VOL,
  "Logements collectifs mis en chantier par an : rythme actuel × part du collectif dans les mises en chantier 2022-2024.")
# contrôle foncier (ZAN) : maisons du besoin × terrain moyen (EPTB, région) face à la moitié du rythme 2011-2023 de l'habitat (Cerema)
ZAN = 'eptb_surface_terrain' in COLS_IND and 'conso_espaces_habitat_ha' in COLS_IND
if ZAN:
    m(D_SY, 'Foncier des maisons du besoin (ha par an)', f'''
VAR _idR = SELECTEDVALUE(Territoires[id_region])
VAR _t = COALESCE(IF(SUM(Indicateurs[eptb_surface_terrain]) > 0, SUM(Indicateurs[eptb_surface_terrain])),
    CALCULATE(SUM(Indicateurs[eptb_surface_terrain]), REMOVEFILTERS(Territoires), TREATAS({{_idR}}, Territoires[id])),
    {france("SUM(Indicateurs[eptb_surface_terrain])")})
VAR _bm = [_Besoin brut] * [Part maisons (besoin)]
RETURN IF({UN} && _t > 0 && NOT ISBLANK(_bm), _bm * _t / 10000)''', B.F_DEC1,
      "Surface consommée par an si les maisons du besoin étaient construites sur le terrain moyen des maisons en diffus (EPTB, région ; "
      "ordre de grandeur : l'individuel groupé consomme moins).")
    m(D_SY, 'Objectif ZAN habitat (ha par an)', f'IF({UN}, SUM(Indicateurs[conso_espaces_habitat_ha]) / 13 / 2)', B.F_DEC1,
      "Repère ZAN : moitié de la consommation d'espaces annuelle moyenne pour l'habitat 2011-2023 (Cerema, fichiers fonciers).")

# image « Collectif ou maisons ? » : deux tuiles en vert foncé et vert (catégories), besoin et production de chaque forme
W, H = V.TAILLES['forme']
vf = ['VAR _p = [Part maisons (besoin)]', 'VAR _c = [Besoin collectif]', 'VAR _mm = [Besoin maisons]', f'VAR _pc = {MEC7_C}', f'VAR _pm = {MEC7}',
      'VAR _fa = ' + ('DIVIDE(SUM(Indicateurs[argiles_part_forte]), 100)' if V5.ARGILES else 'BLANK()'), f'VAR _sa = {para("seuil_argiles_forte")}']


def _tuile_forme(x, coul, part, vol, lib, prod):
    w, h = 224, H - 26
    return (f"<rect x='{x}' y='0' width='{w}' height='{h}' rx='14' fill='{V.FOND}'/><rect x='{x}' y='0' width='8' height='{h}' rx='4' fill='{coul}'/>"
            + f"<text x='{x + 26}' y='48' font-size='40' font-weight='700' fill='{GRIS}'>{part}</text>"
            + texte(x + 26, 82, f'{vol} / an', 22, True) + texte(x + 26, 104, lib, 14, False, GRIS)
            + f"<line x1='{x + 26}' x2='{x + w - 18}' y1='118' y2='118' stroke='#E2E3E5'/>"
            + texte(x + 26, 140, prod, 14, True, GRIS) + texte(x + 26, 158, 'mises en chantier / an', 12, False, GRIS_TXT))


# v7 (V7, page 1) : signaux courts, pictogramme et texte bref, sur la dernière ligne de l'image
def _signal(icone, y, cond, gras, suite):
    return (f"⟦IF({cond}, " + S(pastille(icone, 11, y - 5, 11, VERT, VERT_PALE, 13)
                                + f"<text x='30' y='{y}' font-size='13' fill='{GRIS}'><tspan font-weight='700'>{gras}</tspan> ⟦{suite}⟧</text>") + ")⟧")


m(D_IMG, 'Image forme', uri('\n'.join(vf), S(
    ouvre(W, H) + _tuile_forme(0, CAT1, f'⟦{pct("1 - _p")}⟧', f'⟦{fr10("_c")}⟧', 'de besoin en collectif', f'⟦{fr10("_pc")}⟧')
    + _tuile_forme(239, CAT2, f'⟦{pct("_p")}⟧', f'⟦{fr10("_mm")}⟧', 'de besoin en maisons', f'⟦{fr10("_pm")}⟧')
    + _signal('maison', H - 3, '_fa >= _sa', 'Argiles :', f'{pct("_fa")} & " de la surface en exposition forte (maisons fragilisées)"')
    + '</svg>'), 'NOT ISBLANK(_p)'), None,
  "Image « Collectif ou maisons ? » : part et volume du besoin de chaque forme (catégories : bleu, turquoise) et mises en chantier "
  "de chaque forme (même total que le rythme actuel).")
m(D_SY, 'Phrase forme', f'''
VAR _bm = [_Besoin brut] * [Part maisons (besoin)]
VAR _bc = [_Besoin brut] - _bm
VAR _pm = {MEC7}
VAR _pc = {MEC7_C}
''' + ('''VAR _fz = [Foncier des maisons du besoin (ha par an)]
VAR _oz = [Objectif ZAN habitat (ha par an)]
''' if ZAN else '''VAR _fz = BLANK()
VAR _oz = BLANK()
''') + f'''RETURN IF({UN} && _bc > 0 && _bm > 0,
    "Collectif couvert à " & {pct("DIVIDE(_pc, _bc)")} & ", maisons à " & {pct("DIVIDE(_pm, _bm)")} & "."
    & IF(_oz > 0 && _fz > _oz, " Les maisons dépasseraient l’objectif ZAN (zéro artificialisation nette).", ""))''', None,
  "Phrase sous « Collectif ou maisons ? » : couverture de chaque forme (mises en chantier face au besoin, sans circularité) ; "
  "renvoi à la page Production si le foncier des maisons du besoin dépasse l'objectif ZAN.")
m(D_SY, 'Phrase produits', f'''
VAR _s = [Besoin social et intermédiaire]
VAR _q = [Production sociale par an]
VAR _a = [Besoin accession aidée]
RETURN IF({UN} && NOT ISBLANK(_s),
    "Social et intermédiaire : " & {fr10("_s")} & " par an" & IF(NOT ISBLANK(_q), " (" & {fr10("_q")} & " mis en service)", "")
    & ". Accession aidée : " & {fr10("_a")} & ". Détail : page Production.")''', None,
  "Phrase sous « Quels produits ? » : besoin en social et intermédiaire face aux mises en service (RPLS, moyenne 3 ans), accession "
  "aidée ; le détail par produit est sur la page Production.")


# ====================================================================== V2. un seul motif de comparaison : trois barres fines
def sur_parent(expr):
    return f'CALCULATE({expr}, REMOVEFILTERS(Territoires), TREATAS({{_idPar}}, Territoires[id]))'


def barres_v2(nom_mesure, dossier, W, H, cats, terr, fmt=None, desc='', lab_w=190, garde=None, notes=None, entete=True, colonnes=1,
              vert=True):
    """Image de comparaison V2 : pour chaque catégorie, trois barres fines étiquetées, dans l'ordre de la légende : territoire (gris
    foncé), parent (gris moyen), France (gris clair) ; deux barres pour une région, une pour la France. vert : la plus grande valeur
    du territoire en vert (V1). terr(i) : expression DAX de la catégorie i pour le territoire filtré (évaluée aussi au parent et en
    France). colonnes : catégories réparties sur plusieurs colonnes (images larges)."""
    fmt = fmt or pct
    k = len(cats)
    v = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
         'VAR _idPar = SELECTEDVALUE(Territoires[id_parent])', 'VAR _nT = SELECTEDVALUE(Territoires[nom])',
         'VAR _nP = [Territoire parent]']
    for i in range(1, k + 1):
        v += [f'VAR _a{i} = {terr(i)}', f'VAR _p{i} = IF(_nb = 3, {sur_parent(terr(i))})', f'VAR _f{i} = IF(_nb >= 2, {france(terr(i))})']
    mx = ', '.join(f'_a{i}, _p{i}, _f{i}' for i in range(1, k + 1))
    v.append('VAR _mx = MAXX({' + mx + '}, [Value])')
    v.append('VAR _ma = MAXX({' + ', '.join(f'_a{i}' for i in range(1, k + 1)) + '}, [Value])')
    y0 = 30 if entete else 4
    svg = ouvre(W, H)
    if entete:
        xp, xf = round(min(250, W * 0.36)), round(W - 64)
        mt, mp = int((xp - 34) / 6.6), int((xf - xp - 30) / 6.6)
        svg += (f"<rect x='0' y='6' width='14' height='10' rx='2' fill='{TERR}'/>"
                f"<text x='20' y='16' font-size='12' font-weight='700' fill='{GRIS}'>⟦IF(LEN(_nT) > {mt}, LEFT(_nT, {mt - 1}) & \"…\", _nT)⟧</text>"
                f"⟦IF(_nb = 3, \"<rect x='{xp}' y='6' width='14' height='10' rx='2' fill='{PARENT}'/><text x='{xp + 20}' y='16' font-size='12' fill='{GRIS}'>\" "
                f"& IF(LEN(_nP) > {mp}, LEFT(_nP, {mp - 1}) & \"…\", _nP) & \"</text>\")⟧"
                f"⟦IF(_nb >= 2, \"<rect x='\" & IF(_nb = 3, {xf}, {xp}) & \"' y='6' width='14' height='10' rx='2' fill='{FRANCE}'/><text x='\" "
                f"& IF(_nb = 3, {xf + 20}, {xp + 20}) & \"' y='16' font-size='12' fill='{GRIS}'>France</text>\")⟧")
    par_col = -(-k // colonnes)
    cw = (W - 40 * (colonnes - 1)) / colonnes
    rh = (H - y0) / par_col
    bw = cw - lab_w - 64
    for i, cat in enumerate(cats, 1):
        x0 = ((i - 1) // par_col) * (cw + 40)
        yc = y0 + ((i - 1) % par_col) * rh + rh / 2
        if notes and notes[i - 1]:
            svg += texte(round(x0), round(yc - 1), cat, 14, False, GRIS) + texte(round(x0), round(yc + 15), notes[i - 1], 12, False, GRIS_TXT)
        else:
            svg += texte(round(x0), round(yc + 5), cat, 14, False, GRIS)
        xb = round(x0 + lab_w)
        for j, (var, coul) in enumerate([(f'_a{i}', TERR), (f'_p{i}', PARENT), (f'_f{i}', FRANCE)]):
            # barres de 9 px tous les 14 px, centrées sur la ligne ; trois (département et en dessous), deux (région), une (France)
            rang = {0: '0', 1: '1', 2: 'IF(_nb = 3, 2, 1)'}[j]
            yb = f'({yc:.1f} - IF(_nb = 3, 18.5, IF(_nb = 2, 11.5, 4.5)) + {rang} * 14)'
            cond = {0: 'TRUE()', 1: '_nb = 3', 2: '_nb >= 2'}[j]
            c = (f"\" & IF({var} = _ma && {k} > 1, \"{V.VERT_FONCE}\", \"{TERR}\") & \"" if j == 0 and vert else coul)
            gras = " font-weight='700'" if j == 0 else ''
            fill_t = GRIS if j == 0 else GRIS_TXT
            svg += (f"⟦IF({cond} && NOT ISBLANK({var}), \"<rect x='{xb}' y='\" & {n(yb)} & \"' width='\" & {n(f'MAX(1, {bw:.0f} * DIVIDE({var}, _mx))')} "
                    f"& \"' height='9' rx='2' fill='{c}'/><text x='\" & {n(f'{xb} + MAX(1, {bw:.0f} * DIVIDE({var}, _mx)) + 6')} & \"' y='\" & {n(yb + ' + 9')} "
                    f"& \"' font-size='12'{gras} fill='{fill_t}'>\" & {fmt(var)} & \"</text>\")⟧")
    m(dossier, nom_mesure, uri(chr(10).join(v), S(svg + '</svg>'), garde or f'{UN} && NOT ISBLANK(_a1)'), None, desc)


# ======================================================== M4. publics : l'âge de ceux qui bougent, pas le vieillissement sur place
MOB = 'mob_15_24' in COLS_IND
PUB7 = [('Moins de 40 ans', ('15_24', '25_39')), ('40 à 64 ans', ('40_54', '55_64')), ('65 à 79 ans', ('65_79',)), ('80 ans et plus', ('80p',))]
if MOB:
    PUB_CALC = f'''{PER}
VAR _ml = {comp("mal_logement")}
VAR _rs = {comp("residences_secondaires")}
VAR _re = {comp("menages")} + {comp("fluidite")} + {comp("renouvellement")} - {comp("vacants_mobilises")}
VAR _b = _ml + _rs + _re
''' + '\n'.join(f'VAR _g{k} = ' + ' + '.join(f'SUM(Indicateurs[mob_{c}])' for c in cs) for k, (_l, cs) in enumerate(PUB7, 1)) + '''
VAR _gt = _g1 + _g2 + _g3 + _g4'''
    _VP = [f'MAX(_re, 0) * DIVIDE(_g{k}, _gt)' for k in range(1, 5)] + ['MAX(_ml, 0)', 'MAX(_rs, 0)']
    ARR_P = PUB_CALC + '\n' + plus_fort_reste(_VP, total='_b', pre='_u')
    OK_P = f'{UN} && _b > 0 && _gt > 0'
    NOMS_P = [l for l, _c in PUB7] + ['Ménages sans logement autonome', 'Résidences secondaires (pas un public local)']
    for k in range(1, 7):
        m(D_V5, f'_Public {k} (brut)', f'{PUB_CALC}\nRETURN IF({OK_P}, {_VP[k - 1]})', F_VOL,
          f"Besoin par an « {NOMS_P[k - 1]} », non arrondi : le besoin hors mal-logement et hors résidences secondaires est réparti selon "
          "l'âge des habitants de 15 ans ou plus qui ont changé de logement dans l'année (recensement 2023) ; groupes qui s'excluent.")
    B.CONTROLES[:] = [c for c in B.CONTROLES if c[0] not in (31, 35)]
    for o, (id_, nom) in ((31, ('FR', 'France')), (35, ('DEP-33', 'Gironde'))):
        B.CONTROLES.append((o, f'Somme des publics moins besoin, {nom}', 0,
                            'ROUND(' + _s(id_, ' + '.join(f'[_Public {k} (brut)]' for k in range(1, 7)) + ' - [_Besoin brut]') + ', 0)'))
    W, H = V.TAILLES['publics']
    PICTO_P = ['horloge', 'menages', 'maison', 'personne', 'info', 'cle']
    lignes = ''
    for i, lib in enumerate(NOMS_P):
        y0 = i * 30
        dernier = i >= 4
        lignes += (texte(0, y0 + 20, ('Âge : ' + lib[0].lower() + lib[1:] if i == 0 else lib) if i < 4 else lib, 14, False, GRIS if not dernier else GRIS_TXT)
                   + texte(W - 2, y0 + 21, f'⟦{fr10(f"_u{i + 1}")}⟧', 17, True, GRIS, 'end')
                   + (f"<line x1='0' y1='{y0 + 28}' x2='{W}' y2='{y0 + 28}' stroke='#EEEFF0' stroke-width='1'/>" if i != 3 else
                      f"<line x1='0' y1='{y0 + 28}' x2='{W}' y2='{y0 + 28}' stroke='#C9CBCE' stroke-width='1'/>"))
    lignes += _signal('livre', H - 4, '_me > 0', 'Étudiants :',
                      f'{fr100("_le")} & " logements sociaux pour " & {fr100("_me")} & " ménages"')
    m(D_IMG, 'Image publics', uri(ARR_P + '\nVAR _le = SUM(Indicateurs[logements_sociaux_etudiants])\nVAR _me = SUM(Indicateurs[profil_etudiant])',
                                  S(ouvre(W, H) + lignes + '</svg>'), OK_P), None,
      "Image « Pour quels publics ? » : besoin par an selon l'âge des habitants qui ont changé de logement dans l'année (recensement "
      "2023), puis, à part, les ménages sans logement autonome et les résidences secondaires (pas un public local). La somme est le besoin.")
    m(D_SY, 'Phrase publics', f'''
VAR _g1 = {" + ".join(f"SUM(Indicateurs[mob_{c}])" for c in PUB7[0][1])}
VAR _gt = {" + ".join(f"SUM(Indicateurs[mob_{c}])" for _l, cs in PUB7 for c in cs)}
RETURN IF({UN} && _gt > 0, {pct("DIVIDE(_g1, _gt)")} & " de ceux qui changent de logement dans l’année ont moins de 40 ans : "
    & "le besoin suit ceux qui bougent.")''', None,
      "Phrase sous « Pour quels publics ? » : part des moins de 40 ans parmi les habitants qui ont changé de logement dans l'année.")

    # ------------------------------------------------------------- bloc « Qui emménage ? » (page Emménagés) : âge et logements
    V.TAILLES['emm_age'] = (729, 300)
    W, H = V.TAILLES['emm_age']
    AGES_MOB = [('15 à 24 ans', '15_24'), ('25 à 39 ans', '25_39'), ('40 à 54 ans', '40_54'), ('55 à 64 ans', '55_64'),
                ('65 à 79 ans', '65_79'), ('80 ans et plus', '80p')]
    TOT_MOB = ' + '.join(f'SUM(Indicateurs[mob_{c}])' for _l, c in AGES_MOB)
    barres_v2('Image emménagés âge', D_IMG, W, H, [l for l, _c in AGES_MOB],
              lambda i: f'DIVIDE(SUM(Indicateurs[mob_{AGES_MOB[i - 1][1]}]), {TOT_MOB})', pct,
              "« Qui emménage ? » : âge des habitants de 15 ans ou plus qui ont changé de logement dans l'année, part de chaque âge ; "
              "territoire, parent et France (recensement 2023).", lab_w=130)
if EMM:
    V.TAILLES['emm_log'] = (729, 300)
    W, H = V.TAILLES['emm_log']
    ve = [f'VAR _m{k} = SUM(Indicateurs[emm2_maison_{p}])' for k, p in enumerate(PIECES, 1)]
    ve += [f'VAR _p{k} = SUM(Indicateurs[emm2_appart_{p}])' for k, p in enumerate(PIECES, 1)]
    ve += [f'VAR _e{k} = SUM(Indicateurs[emm2_{p}])' for k, p in enumerate(PIECES, 1)]
    ve += ['VAR _et = _e1 + _e2 + _e3 + _e4 + _e5', 'VAR _mx = MAX(MAX(MAX(_e1, _e2), MAX(_e3, _e4)), _e5)',
           f'VAR _f{1} = 0', 'VAR _pmT3 = [Part maisons T3 et plus (emménagés)]']
    se = (f"<rect x='0' y='6' width='14' height='10' rx='2' fill='{CAT1}'/>" + texte(20, 16, 'appartements', 12)
          + f"<rect x='130' y='6' width='14' height='10' rx='2' fill='{CAT2}'/>" + texte(150, 16, 'maisons', 12)
          + f"<rect x='240' y='6' width='14' height='10' rx='2' fill='{FRANCE}'/>" + texte(260, 16, 'autres logements', 12))
    lab, bw = 110, W - 110 - 150
    for k, nom in enumerate(NOMS_T, 1):
        y = 34 + (k - 1) * 44
        se += texte(0, y + 21, nom, 14, True)
        se += (f"<rect x='{lab}' y='{y + 6}' width='⟦{n(f'{bw} * DIVIDE(_p{k}, _mx)')}⟧' height='22' fill='{CAT1}'/>"
               f"<rect x='⟦{n(f'{lab} + {bw} * DIVIDE(_p{k}, _mx)')}⟧' y='{y + 6}' width='⟦{n(f'{bw} * DIVIDE(_m{k}, _mx)')}⟧' height='22' fill='{CAT2}'/>"
               f"<rect x='⟦{n(f'{lab} + {bw} * DIVIDE(_p{k} + _m{k}, _mx)')}⟧' y='{y + 6}' width='⟦{n(f'{bw} * DIVIDE(MAX(_e{k} - _p{k} - _m{k}, 0), _mx)')}⟧' height='22' fill='{FRANCE}'/>"
               f"<text x='⟦{n(f'{lab} + {bw} * DIVIDE(_e{k}, _mx) + 8')}⟧' y='{y + 22}' font-size='14' font-weight='700' fill='{GRIS}'>⟦{pct(f'DIVIDE(_e{k}, _et)')}⟧"
               f"<tspan font-weight='400' font-size='12' fill='{GRIS_TXT}' dx='6'>⟦{fr100(f'_e{k}')}⟧</tspan></text>")
    se += texte(0, 286, '⟦"Parmi les 3 pièces et plus : " & ' + pct('_pmT3') + ' & " de maisons (part retenue pour le besoin en T3 et plus)."⟧', 14, True, GRIS)
    m(D_IMG, 'Image emménagés logements', uri('\n'.join(ve), S(ouvre(W, H) + se + '</svg>'), f'{UN} && _et > 0'), None,
      "« Dans quels logements ? » : ménages emménagés depuis moins de deux ans par nombre de pièces (part et nombre), appartements, "
      "maisons et autres logements ; part des maisons parmi les 3 pièces et plus, reprise pour la forme du besoin (recensement 2023).")

# CSP au motif V2 (page Emménagés : « demande 7 » de la direction)
V.TAILLES['csp7'] = (1518, 300)
W, H = V.TAILLES['csp7']
barres_v2('Image CSP', D_IMG, W, H, V.CSP_MOD, lambda i: V.part_rep('csp', V.CSP_MOD[i - 1]), pct,
          "Catégorie socioprofessionnelle de la personne de référence : part des ménages, territoire, parent et France (trois barres "
          "fines) ; la plus fréquente du territoire en vert.", lab_w=210, colonnes=2)


# ============================================== M5. besoin face à la production, par produit (sources homogènes, ligne par ligne)
RPLS3 = 'logements_sociaux_mis_en_service_3ans' in COLS_IND
IPUR = 'commences_indiv_pur_3ans' in COLS_IND
SNE = 'demandes_logement_social' in COLS_IND
ECLN7 = 'ecln_reservations' in COLS_IND
COL_RPLS = 'logements_sociaux_mis_en_service_3ans' if RPLS3 else 'logements_sociaux_mis_en_service'
ANS_RPLS = 'moyenne 2022-2024' if RPLS3 else 'une seule année'
NIV_ECLN = 'SELECTEDVALUE(Territoires[niveau]) IN {"France", "Région", "Département"}'
m(D_SY, 'Besoin social et intermédiaire', '[Besoin PLAI] + [Besoin PLUS] + [Besoin Intermédiaire]', F_VOL,
  "Besoin par an en PLAI, PLUS et intermédiaire (PLS, LLI), arrondi (somme des produits arrondis).")
m(D_SY, 'Besoin accession aidée', '[Besoin PSLA] + [Besoin BRS]', F_VOL, "Besoin par an en PSLA et BRS, arrondi.")
m(D_SY, '_Besoin libre collectif (brut)', '([_Produit 4 (brut)] + [_Produit 5 (brut)]) * (1 - [Part maisons (besoin)])', F_VOL,
  "Besoin par an en libre et haut de gamme, part en collectif (part de maisons du besoin), non arrondi.")
m(D_SY, '_Besoin libre maisons (brut)', '([_Produit 4 (brut)] + [_Produit 5 (brut)]) * [Part maisons (besoin)]', F_VOL,
  "Besoin par an en libre et haut de gamme, part en maisons, non arrondi.")
m(D_SY, 'Production sociale par an', f'IF({UN}, SUM(Indicateurs[{COL_RPLS}]))', F_VOL,
  f"Logements sociaux mis en service par an (RPLS, {ANS_RPLS}) : livraisons des bailleurs sociaux, tous financements (PLAI, PLUS, "
  "PLS, PLI) ; aucune source ouverte ne donne les agréments par EPCI ou par département.")
m(D_SY, 'Production libre en promotion par an', f'IF({UN} && {NIV_ECLN}, SUM(Indicateurs[ecln_reservations]))' if ECLN7 else 'BLANK()', F_VOL,
  "Logements neufs réservés en un an dans les programmes de 5 logements et plus (ECLN, SDES), département et au-dessus.")
m(D_SY, 'Production maisons en diffus par an', f'IF({UN}, SUM(Indicateurs[commences_indiv_pur_3ans]) / 3)' if IPUR else 'BLANK()', F_VOL,
  "Maisons individuelles pures (hors individuel groupé) mises en chantier par an, moyenne 2022-2024 (Sitadel, SDES).")

V.TAILLES['production'] = (1518, 318)
W, H = V.TAILLES['production']
RANG_P = [  # libellé, détail, besoin (DAX), production (DAX ou None), ce qui est compté
    ('Social et intermédiaire', 'très social PLAI, social PLUS, intermédiaire PLS-LLI', '[Besoin social et intermédiaire]', '[Production sociale par an]',
     f'mises en service des bailleurs sociaux (RPLS), {ANS_RPLS}'),
    ('Accession aidée', 'location-accession PSLA, bail réel solidaire BRS', '[Besoin accession aidée]', None, 'production non mesurée par la statistique publique'),
    ('Libre en promotion', 'part en collectif du libre et du haut de gamme', 'ROUND([_Besoin libre collectif (brut)], -1)',
     '[Production libre en promotion par an]', 'réservations de logements neufs, programmes de 5 et plus (ECLN), un an'),
    ('Maisons en diffus', 'part en maisons du libre et du haut de gamme', 'ROUND([_Besoin libre maisons (brut)], -1)',
     '[Production maisons en diffus par an]', 'maisons individuelles pures mises en chantier (Sitadel), moyenne 2022-2024'),
]
vp = []
for i, (_l, _d, b, pr, _s2) in enumerate(RANG_P, 1):
    vp += [f'VAR _b{i} = {b}', f'VAR _q{i} = {pr or "BLANK()"}', f'VAR _c{i} = IF(NOT ISBLANK(_q{i}) && _b{i} > 0, DIVIDE(_q{i}, _b{i}))']
vp += ['VAR _bt = [Besoin (arrondi)]', 'VAR _qt = [Construction actuelle par an]', 'VAR _ct = [Couverture]',
       ('VAR _dem = SUM(Indicateurs[demandes_logement_social])\nVAR _att = SUM(Indicateurs[attributions_logement_social])' if SNE
        else 'VAR _dem = BLANK()\nVAR _att = BLANK()')]
XB, XP, XC, XS = 560, 740, 790, 1020    # bords droits des nombres, barre de couverture, ce qui est compté
sp = (texte(0, 16, 'Produit', 12, False, GRIS_TXT) + texte(XB, 16, 'Besoin par an', 12, False, GRIS_TXT, 'end')
      + texte(XP, 16, 'Production par an', 12, False, GRIS_TXT, 'end') + texte(XC, 16, 'Production / besoin', 12, False, GRIS_TXT)
      + texte(XS, 16, 'Ce qui est compté', 12, False, GRIS_TXT)
      + f"<line x1='0' x2='{W}' y1='26' y2='26' stroke='#C9CBCE'/>")


def _coul_couv(c):
    return f'IF({c} >= 1, "{COUVERT}", IF({c} >= 0.9, "{PRESQUE}", "{NON_COUVERT}"))'


def _barre_couv(y, c, b=None):
    return (f"<rect x='{XC}' y='{y}' width='160' height='12' rx='6' fill='#EEEFF0'/>"
            f"⟦IF(NOT ISBLANK({c}), \"<rect x='{XC}' y='{y}' width='\" & {n(f'MAX(4, 160 * MIN({c}, 1))')} & \"' height='12' rx='6' fill='\" & {_coul_couv(c)} "
            f"& \"'/><text x='{XC + 172}' y='{y + 11}' font-size='14' font-weight='700' fill='{GRIS}'>\" & {pct(c)} & \"</text>\", "
            f"\"<text x='{XC}' y='{y + 11}' font-size='12' fill='{GRIS_TXT}'>\" & "
            + (f'IF(ISBLANK({b}), "besoin non réparti", "non mesurée")' if b else '"non mesurée"') + " & \"</text>\")⟧")


for i, (lib, det, _b, pr, compte) in enumerate(RANG_P, 1):
    y = 30 + (i - 1) * 56
    sp += (texte(0, y + 24, lib, 14, True) + texte(0, y + 42, det, 12, False, GRIS_TXT)
           + texte(XB, y + 32, f'⟦{fr10(f"_b{i}")}⟧', 17, True, GRIS, 'end')
           + (texte(XP, y + 32, f'⟦IF(ISBLANK(_q{i}), "–", {fr10(f"_q{i}")})⟧', 17, True, GRIS, 'end') if pr else
              texte(XP, y + 32, '–', 17, True, GRIS_TXT, 'end'))
           + _barre_couv(y + 21, f'_c{i}', f'_b{i}'))
    if i == 1 and SNE:
        sp += (texte(XS, y + 24, compte, 12, False, GRIS_TXT)
               + texte(XS, y + 42, f'⟦IF(_dem > 0, "demande (SNE) : " & {fr100("_dem")} & " en cours, environ 1 attribution pour " & '
                                   f'{fr("DIVIDE(_dem, _att)")} & " demandes", "")⟧', 12, True, GRIS))
    elif i == 3:
        sp += texte(XS, y + 24, compte, 12, False, GRIS_TXT) + texte(XS, y + 42, '⟦IF(ISBLANK(_q3), "non mesuré sous le département", "")⟧', 12, False, GRIS_TXT)
    else:
        sp += texte(XS, y + 32, compte, 12, False, GRIS_TXT)
    sp += f"<line x1='0' x2='{W}' y1='{y + 54}' y2='{y + 54}' stroke='#EEEFF0'/>"
yt = 30 + 4 * 56
sp += (f"<line x1='0' x2='{W}' y1='{yt}' y2='{yt}' stroke='{GRIS}' stroke-width='1.5'/>"
       + texte(0, yt + 26, 'Ensemble du besoin', 14, True) + texte(0, yt + 44, 'tous produits, résidences secondaires comprises', 12, False, GRIS_TXT)
       + texte(XB, yt + 34, '⟦' + fr10('_bt') + '⟧', 17, True, GRIS, 'end') + texte(XP, yt + 34, '⟦' + fr10('_qt') + '⟧', 17, True, GRIS, 'end')
       + _barre_couv(yt + 23, '_ct')
       + texte(XS, yt + 34, NOM_RYTHME + ' (Sitadel)', 12, False, GRIS_TXT))
m(D_IMG, 'Image production par produit', uri('\n'.join(vp), S(ouvre(W, H) + sp + '</svg>'), f'{UN} && _bt > 0'), None,
  "Tableau « Besoin et production, par produit » : pour chaque produit, besoin par an, production mesurée avec une source homogène "
  "(social : mises en service RPLS ; accession aidée : non mesurée ; libre en promotion : réservations ECLN face à la part collective du "
  "libre ; maisons en diffus : individuel pur mis en chantier face à la part en maisons du libre) et rapport production / besoin en "
  "couleur de classe ; demande de logement social (SNE) à côté du social ; en bas, l'ensemble face au rythme actuel.")

# manque par produit mesuré : sert au titre de la page En synthèse (« il manque X logements par an, surtout Y »)
MANQUES = f'''VAR _gs = IF(NOT ISBLANK([Production sociale par an]), [Besoin social et intermédiaire] - [Production sociale par an])
VAR _gp = IF(NOT ISBLANK([Production libre en promotion par an]), ROUND([_Besoin libre collectif (brut)], -1) - [Production libre en promotion par an])
VAR _gm = IF(NOT ISBLANK([Production maisons en diffus par an]), ROUND([_Besoin libre maisons (brut)], -1) - [Production maisons en diffus par an])
VAR _y = SWITCH(TRUE(),
    _gs > 0 && _gs >= _gp && _gs >= _gm, "du logement social",
    _gp > 0 && _gp >= _gm, "du collectif en promotion",
    _gm > 0, "des maisons", "")'''
V5.titre_page('en_synthese', 'Titre page synthèse', 'En synthèse : que faut-il construire, combien, pour qui et où ? Besoin actuel 2020-2030', f"""
VAR _c = [Couverture]
VAR _m = [Logements manquants]
VAR _v = SUM(Indicateurs[vacants_longue_duree])
{MANQUES}
VAR _p = SWITCH(TRUE(),
    ISBLANK(_c), BLANK(),
    [Réhabiliter d’abord] = 1, "priorité à la remise en état du parc"
        & IF(_v > 0, ", " & {fr100("_v")} & " logements vacants depuis plus de deux ans", ""),
    _c >= 1, "la construction couvre le besoin" & IF(_gs > 0, ", mais il manque " & {fr10("_gs")} & " logements sociaux par an", ""),
    "il manque " & {fr10("_m")} & " logements par an" & IF(_y <> "", ", surtout " & _y, ""))""",
                "Titre de la page En synthèse : logements manquants par an (besoin moins rythme actuel) et le produit dont le manque est le "
                "plus grand dans le tableau « Besoin et production, par produit » (social, collectif en promotion, maisons) ; « priorité à "
                "la remise en état du parc » quand la règle « réhabiliter d'abord » s'applique.")
V5.titre_page('production', 'Titre page production', 'Que construit-on, produit par produit, face au besoin ?', f"""
VAR _c = [Couverture]
{MANQUES}
VAR _rv = SUM(Indicateurs[niveau_vie_median]) > 0
VAR _p = IF(NOT ISBLANK(_c), IF(NOT _rv, "revenus non publiés par l’Insee, pas de détail par produit ; production totale à "
        & FORMAT(_c, "0 %", "fr-FR"), IF(_y = "", "la production mesurée couvre le besoin de chaque produit",
    "le plus grand manque porte sur " & SWITCH(_y, "du logement social", "le logement social", "du collectif en promotion",
        "le collectif en promotion", "les maisons") & " : " & {fr10("MAX(MAX(_gs, _gp), _gm)")} & " logements par an")))""",
                "Titre de la page Production : produit dont le manque (besoin moins production mesurée) est le plus grand.")
V5.titre_page('revenus', 'Titre page revenus', 'Les ménages peuvent-ils se loger, et sous quels plafonds ?', f"""
VAR _u = [Part des ménages sous PLUS]
VAR _a = [Part des ménages pouvant acheter]
VAR _p = IF(NOT ISBLANK(_u), {pct("_u")} & " des ménages sous les plafonds du logement social"
    & IF(NOT ISBLANK(_a) && [_Prix neuf estimé sur l’ancien] <> 1, ", " & {pct("_a")} & " peuvent acheter un 70 m² neuf", ""))""",
                "Titre de la page Revenus : part estimée des ménages sous le plafond PLUS et part qui peut acheter un 70 m² neuf (seulement "
                "quand le prix du neuf vient de l'ECLN).")

# image « Production par forme » (page Production) : besoin et mises en chantier de chaque forme, en barres
V.TAILLES['forme_prod'] = (729, 200)
W, H = V.TAILLES['forme_prod']
vfp = ['VAR _bm = [_Besoin brut] * [Part maisons (besoin)]', 'VAR _bc = [_Besoin brut] - _bm', f'VAR _pm = {MEC7}', f'VAR _pc = {MEC7_C}',
       'VAR _mx = MAX(MAX(_bm, _bc), MAX(_pm, _pc))']
sfp = (f"<rect x='0' y='4' width='14' height='10' rx='2' fill='{GRIS_CL}'/>" + texte(20, 14, 'besoin par an', 12)
       + f"<rect x='140' y='4' width='14' height='10' rx='2' fill='{VERT}'/>" + texte(160, 14, 'mis en chantier par an', 12))
for k, (lib, b, q, coul) in enumerate([('Collectif', '_bc', '_pc', VERT), ('Maisons', '_bm', '_pm', VERT)]):
    y = 34 + k * 82
    sfp += texte(0, y + 30, lib, 14, True)
    for j, (v_, c_) in enumerate([(b, GRIS_CL), (q, coul)]):
        yy = y + 8 + j * 26
        sfp += (f"<rect x='110' y='{yy}' width='⟦{n(f'MAX(2, 470 * DIVIDE({v_}, _mx))')}⟧' height='20' rx='3' fill='{c_}'/>"
                f"<text x='⟦{n(f'118 + 470 * DIVIDE({v_}, _mx)')}⟧' y='{yy + 16}' font-size='14' font-weight='700' fill='{GRIS}'>⟦{fr10(v_)}⟧</text>")
    sfp += texte(W, y + 30, f'⟦{pct(f"DIVIDE({q}, {b})")}⟧', 17, True, GRIS, 'end') + texte(W, y + 48, 'couvert', 12, False, GRIS_TXT, 'end')
m(D_IMG, 'Image production par forme', uri('\n'.join(vfp), S(ouvre(W, H) + sfp + '</svg>'), f'{UN} && _bc > 0'), None,
  "Production par forme face au besoin par forme : besoin par an en collectif et en maisons (forme tirée des ménages emménagés "
  "récemment) et mises en chantier de chaque forme (rythme actuel × parts 2022-2024).")

if ZAN:
    V.TAILLES['zan'] = (729, 200)
    W, H = V.TAILLES['zan']
    vz = ['VAR _f = [Foncier des maisons du besoin (ha par an)]', 'VAR _o = [Objectif ZAN habitat (ha par an)]',
          'VAR _h = SUM(Indicateurs[conso_espaces_habitat_ha]) / 13', 'VAR _mx = MAX(MAX(_f, _o), _h)']
    sz = ''
    for k, (lib, v_, c_, det) in enumerate([('Maisons du besoin', '_f', '⟦IF(_f > _o, "' + NON_COUVERT + '", "' + TERR + '")⟧',
                                             'terrain moyen d’une maison en diffus (EPTB, région)'),
                                            ('Habitat 2011-2023', '_h', PARENT, 'consommation d’espaces par an (Cerema)'),
                                            ('Repère ZAN', '_o', FRANCE, 'moitié du rythme 2011-2023')]):
        y = 8 + k * 62
        sz += (texte(0, y + 18, lib, 14, True) + texte(0, y + 36, det, 12, False, GRIS_TXT)
               + f"<rect x='330' y='{y + 4}' width='⟦{n(f'MAX(2, 300 * DIVIDE({v_}, _mx))')}⟧' height='22' rx='3' fill='{c_}'/>"
               + f"<text x='⟦{n(f'338 + 300 * DIVIDE({v_}, _mx)')}⟧' y='{y + 21}' font-size='14' font-weight='700' fill='{GRIS}'>"
               + f"⟦{fr(v_)}⟧ ha</text>")
    m(D_IMG, 'Image foncier ZAN', uri('\n'.join(vz), S(ouvre(W, H) + sz + '</svg>'), f'{UN} && _o > 0'), None,
      "Foncier : surface consommée par an si les maisons du besoin étaient construites sur le terrain moyen d'une maison en diffus "
      "(EPTB, région), face à la consommation d'espaces pour l'habitat 2011-2023 par an et au repère ZAN (moitié de ce rythme).")


# ===================================================== V2 : les blocs qui comparaient au parent en petit texte gris (pages 5, 7)
_pr = V.part_rep
barres_v2('Image composition', D_IMG, *V.TAILLES['composition'], [c[0] for c in V.COMPO],
          lambda i: _pr('composition_menages', V.COMPO[i - 1][0]), pct,
          "« Qui sont les ménages ? » : part de chaque type de ménage, territoire, parent et France (trois barres fines).", lab_w=172)
barres_v2('Image occupation', D_IMG, *V.TAILLES['occupation'], V.OCC, lambda i: _pr('occupation', V.OCC[i - 1]), pct,
          "« Comment les logements sont-ils occupés ? » : part des résidences principales, territoire, parent et France, dans l'ordre "
          "de la légende.", lab_w=190)
barres_v2('Image statut', D_IMG, *V.TAILLES['statut'], [s[0] for s in V.STAT], lambda i: _pr('statut_occupation', V.STAT[i - 1][0]), pct,
          "« Qui occupe les logements ? » : part des résidences principales selon le statut d'occupation, territoire, parent et France.",
          lab_w=172)
m(V.D_LG, 'Note statut France', '"Part des résidences principales selon le statut d’occupation (recensement)."', None,
  "Note sous les statuts d'occupation (v7 : le parent et la France sont dans les barres).")
_RPM = 'DIVIDE(SUM(Indicateurs[rp_maisons]), SUM(Indicateurs[residences_principales]))'
_MCM = 'DIVIDE(SUM(Indicateurs[commences_maisons_3ans]), SUM(Indicateurs[commences_maisons_3ans]) + SUM(Indicateurs[commences_collectif_3ans]))'
# v7 (V7, page 7) : trois lignes, le bloc n'a plus de vide en bas ; la troisième dit la forme du besoin (M3, emménagés récents)
V.TAILLES['maisons'] = (466, 336)
barres_v2('Image maisons', D_IMG, *V.TAILLES['maisons'], ['Résidences principales', 'Mises en chantier', 'Besoin estimé'],
          lambda i: {1: _RPM, 2: _MCM, 3: '[Part maisons (besoin)]'}[i], pct,
          "« Maison ou appartement ? » : part de maisons dans les résidences principales, dans les mises en chantier 2022-2024 et dans "
          "le besoin estimé (forme des emménagements récents), territoire, parent et France.", lab_w=190,
          notes=['part de maisons', 'part de maisons, 2022-2024', 'part de maisons, page Production'], vert=False)

# ================================================================ M6 / V7 : profils, une définition par profil, triés par taille
V.TAILLES['profils7'] = (856, 700)
W, H = V.TAILLES['profils7']
PROF7 = [('Jeunes actifs seuls', 'profil_jeune_seul', 'personne seule de 20 à 34 ans'),
         ('Primo-accédants', 'profil_couple_sans_enfant', 'ménage de 2 personnes, référence de 25 à 39 ans'),
         ('Familles', 'profil_famille_enfants', 'ménage de 3 personnes ou plus, référence de 30 à 44 ans'),
         ('Familles monoparentales', 'profil_monoparental', 'parent de 25 à 54 ans'),
         ('Secundo-accédants', 'profil_secundo_accedant', 'propriétaire, référence de 40 à 54 ans : un vivier, pas une demande'),
         ('Seniors 60-74 ans', 'profil_senior_60_74', 'ménage d’1 ou 2 personnes, référence de 60 à 74 ans'),
         ('Grand âge 75 ans et plus', 'profil_grand_age', 'référence de 75 ans ou plus'),
         ('Locataires HLM', 'profil_locataire_social', 'locataire du parc social (HLM)'),
         ('Étudiants', 'profil_etudiant', 'seul ou en colocation, référence de moins de 25 ans')]
RH7 = H / len(PROF7)
MONO_TOT = f'SUM(Indicateurs[menages]) * {_pr("composition_menages", "Famille monoparentale")}'
vpr = [f'VAR _mono = {MONO_TOT}',
       'VAR _t = UNION(' + ', '.join(f'ROW("l", "{l}", "o", {i}, "v", SUM(Indicateurs[{c}]), "d", "{d}")' for i, (l, c, d) in enumerate(PROF7)) + ')',
       'VAR _mx = MAXX(_t, [v])',
       'VAR _r = ADDCOLUMNS(_t, "@rg", COUNTROWS(FILTER(_t, [v] > EARLIER([v]) || ([v] = EARLIER([v]) && [o] < EARLIER([o])))))',
       f'VAR _b = CONCATENATEX(_r,\n    VAR _rg = [@rg]\n    VAR _y = {RH7:.2f} * _rg\n'
       f'    VAR _d = [d] & IF([o] = 3 && _mono > 0, " (tous âges : " & {fr100("_mono")} & ", page Pour qui)", "")\n'
       f'    RETURN "<text x=\'0\' y=\'" & {n("_y + 20")} & "\' font-size=\'14\' font-weight=\'700\' fill=\'{GRIS}\'>" & [l] & "</text>"\n'
       f'        & "<text x=\'0\' y=\'" & {n("_y + 38")} & "\' font-size=\'12\' fill=\'{GRIS_TXT}\'>" & _d & "</text>"\n'
       f'        & "<rect x=\'420\' y=\'" & {n("_y + 12")} & "\' width=\'" & {n("MAX(2, 330 * DIVIDE([v], _mx))")} & "\' height=\'18\' rx=\'3\' fill=\'" '
       f'& IF(_rg = 0, "{VERT}", "{GRIS_CL}") & "\'/>"\n'
       f'        & "<text x=\'" & {n("428 + 330 * DIVIDE([v], _mx)")} & "\' y=\'" & {n("_y + 26")} & "\' font-size=\'14\' font-weight=\'700\' fill=\'{GRIS}\'>" '
       f'& {fr100("[v]")} & "</text>"\n'
       f'        & "<line x1=\'0\' x2=\'{W}\' y1=\'" & {n(f"_y + {RH7 - 4:.1f}")} & "\' y2=\'" & {n(f"_y + {RH7 - 4:.1f}")} & "\' stroke=\'#EEEFF0\'/>", "", [@rg], ASC)']
m(D_IMG, 'Image profils', uri('\n'.join(vpr), S(ouvre(W, H) + '⟦_b⟧</svg>'), f'{UN} && NOT ISBLANK(_mx)'), None,
  "Profils de ménages, triés du plus grand au plus petit (nombre de ménages, recensement 2023), avec une ligne de définition par "
  "profil ; familles monoparentales : le profil (parent de 25 à 54 ans) et le total tous âges de la page Pour qui.")

# ==================================================================================== titres des nouvelles pages et ZAN
if MOB:
    V5.titre_page('emmenages', 'Titre page emménagés', 'Qui emménage, et dans quels logements ?', f"""
VAR _g1 = {" + ".join(f"SUM(Indicateurs[mob_{c}])" for c in PUB7[0][1])}
VAR _gt = {" + ".join(f"SUM(Indicateurs[mob_{c}])" for _l, cs in PUB7 for c in cs)}
VAR _pm = [Part maisons T3 et plus (emménagés)]
VAR _p = IF(_gt > 0, {pct("DIVIDE(_g1, _gt)")} & " de ceux qui déménagent ont moins de 40 ans"
    & IF(NOT ISBLANK(_pm), ", " & {pct("_pm")} & " des T3 et plus sont des maisons", ""))""",
                    "Titre de la page Emménagés : part des moins de 40 ans parmi les habitants qui ont changé de logement dans l'année, "
                    "part des maisons parmi les 3 pièces et plus des ménages emménagés depuis moins de deux ans.")
if ZAN:
    m(D_SY, 'Phrase ZAN', f'''
VAR _f = [Foncier des maisons du besoin (ha par an)]
VAR _o = [Objectif ZAN habitat (ha par an)]
RETURN IF({UN} && _o > 0 && NOT ISBLANK(_f), IF(_f > _o,
    "À ce rythme, les maisons consommeraient " & {fr("_f")} & " ha par an, au-delà de l’objectif ZAN (" & {fr("_o")} & " ha).",
    "Les maisons du besoin consommeraient " & {fr("_f")} & " ha par an, dans l’objectif ZAN (" & {fr("_o")} & " ha).")
    & " Ordre de grandeur : terrain moyen régional d’une maison en diffus ; l’individuel groupé consomme moins.")''', None,
      "Phrase du bloc foncier : surface des maisons du besoin face au repère ZAN (moitié du rythme 2011-2023 de l'habitat).")
m(D_SY, 'Phrase forme production', f'''
VAR _bm = [_Besoin brut] * [Part maisons (besoin)]
VAR _bc = [_Besoin brut] - _bm
RETURN IF({UN} && _bc > 0 && _bm > 0, "Collectif couvert à " & {pct(f"DIVIDE({MEC7_C}, _bc)")} & ", maisons à " & {pct(f"DIVIDE({MEC7}, _bm)")}
    & ". Forme du besoin : T1-T2 en collectif, T3 et plus selon les logements des ménages arrivés depuis moins de deux ans.")''', None,
  "Phrase du bloc production par forme : couverture du collectif et des maisons.")


# ============================================================================= V3. cartes Deneb : territoire cerné, numéros
D_OU = V.D_OU
m(D_OU, 'Id choisi (carte)', 'IF(NOT ISBLANK(SELECTEDVALUE(Carte_territoires[id])), SELECTEDVALUE(Territoires[id]))', None,
  "Identifiant du territoire choisi dans le panneau, sur chaque ligne de carte : les cartes Deneb le cernent d'un trait épais.")
m(D_SY, 'Rang priorité (carte)', f'''
{V.CHOIX}
VAR _tri = SELECTEDVALUE('Tri carte'[Tri], "Manque / an")
VAR _i = SELECTEDVALUE(Carte_territoires[id])
VAR _tab = ADDCOLUMNS(FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {V.perimetre()}),
    "@v", VAR _j = Carte_territoires[id] RETURN IF(_tri = "Manque / an", {V.sur("_j", "[_Manque brut]")}, {V.sur("_j", "[Manque pour 1 000 ménages]")}))
VAR _vi = MAXX(FILTER(_tab, Carte_territoires[id] = _i), [@v])
VAR _r = COUNTROWS(FILTER(_tab, [@v] > _vi || ([@v] = _vi && Carte_territoires[id] < _i))) + 1
RETURN IF(NOT ISBLANK(_vi) && _r <= 4, _r)''', B.F_ENT,
  "Rang de l'EPCI parmi les quatre premiers du périmètre, dans l'ordre du tri choisi (manque par an ou pour 1 000 ménages) : "
  "numéros de la carte de la page En synthèse, les mêmes que la liste.")
m(D_SY, 'Note priorités', f'''
{V.CHOIX}
VAR _n = COUNTROWS(FILTER(ALL(Carte_territoires), Carte_territoires[niveau] = "EPCI" && {V.perimetre()}))
RETURN IF({UN}, IF(_n = 1, "Le seul EPCI (intercommunalité) du lieu", IF(_n <= 4, "Les " & _n & " EPCI (intercommunalités) du lieu",
        "Les 4 premiers des " & _n & " EPCI (intercommunalités) du lieu")) & ", triés comme en haut ; trait épais : "
    & "le territoire ; SRU : quota de logements sociaux.")''', None, "Note sous la liste « Où construire en priorité ? ».")
m(D_OU, 'Carte Où (communes)', f'''
{V.CHOIX}
{V.MODE}
RETURN IF(_mode IN {{"EPCI", "EPCIV"}} && _vue = "Découpage", [Sur la carte (Où, communes)], 0)''', B.F_ENT,
  "Filtre de la carte des communes de la page Où (Shape Map) : seulement quand un EPCI est montré découpé en communes.")
m(D_OU, 'Carte Où (Deneb)', f'''
{V.CHOIX}
{V.MODE}
RETURN IF(_mode IN {{"EPCI", "EPCIV"}} && _vue = "Découpage", 0, [Sur la carte (Où)])''', B.F_ENT,
  "Filtre de la carte Deneb de la page Où (territoires, zones d'emploi et départements en surimpression, territoire choisi cerné) : "
  "tous les cas sauf un EPCI découpé en communes.")


# ==================================================================== V3 / V1 : page Où, classe « presque couvert » sur les cartes
m(B.D_CQ, 'Couleur classe', f'SWITCH([Classe], 1, "{COUVERT}", 2, "{VACANTS}", 3, IF([Presque couvert] = 1, "{PRESQUE}", "{NON_COUVERT}"), "#A9ABAF")', None,
  "Couleur de la classe : vert couvert, jaune couvert avec les vacants, rose clair presque couvert (90 % ou plus), rose non couvert, "
  "gris hors champ.")
m(D_OU, 'Couleur classe (carte)', f"""
{V.CHOIX}
{V.MODE}
VAR _ligne = SELECTEDVALUE(Carte_territoires[id])
VAR _kk = IF(NOT ISBLANK(_ligne), CALCULATE([Classe], REMOVEFILTERS(Territoires), TREATAS({{_ligne}}, Territoires[id])))
VAR _pc = IF(_kk = 3, CALCULATE([Presque couvert], REMOVEFILTERS(Territoires), TREATAS({{_ligne}}, Territoires[id])))
VAR _nl = SELECTEDVALUE(Carte_territoires[niveau])
VAR _teinte = SWITCH(TRUE(), _ligne = _id, -1, {V.dans_carte(une_ligne=True)}, 0, _nl = "Région", 2, 1)
RETURN SWITCH(TRUE(),
    _kk = 1, SWITCH(_teinte, -1, "{V.VERT_FONCE}", 0, "{COUVERT}", 1, "{V.VERT_MOYEN}", "#DCEDBE"),
    _kk = 2, SWITCH(_teinte, -1, "#C99A00", 0, "{VACANTS}", 1, "#FFD966", "#FFE9A6"),
    _kk = 3 && _pc = 1, SWITCH(_teinte, -1, "#E8738C", 0, "{PRESQUE}", 1, "#FFC2CF", "#FFDDE4"),
    _kk = 3, SWITCH(_teinte, -1, "#D6264F", 0, "{NON_COUVERT}", 1, "#FF8BA3", "#FFC2CF"),
    SWITCH(_teinte, -1, "#8A8D92", 0, "{GRIS_CL}", "#E6E7E9"))""", None,
  "Couleur des cartes en couches : classe du territoire (vert, jaune, rose clair si presque couvert, rose ; gris hors champ) en "
  "quatre teintes : la plus foncée pour le territoire choisi, vive pour les territoires de la carte, moyenne pour la couche autour, "
  "claire pour le reste de la France.")
W, H = V.TAILLES['legende_ou']
vl = [V.CHOIX, V.MODE, f'VAR _carte = FILTER(ALL(Carte_territoires), {V.dans_carte()})',
      f'VAR _t = ADDCOLUMNS(_carte, "@k", VAR _i = Carte_territoires[id] RETURN {V.sur("_i", "[Classe]")}, '
      f'"@p", VAR _i = Carte_territoires[id] RETURN {V.sur("_i", "[Presque couvert]")})',
      'VAR _n1 = COUNTROWS(FILTER(_t, [@k] = 1)) + 0', 'VAR _n2 = COUNTROWS(FILTER(_t, [@k] = 2)) + 0',
      'VAR _n4 = COUNTROWS(FILTER(_t, [@k] = 3 && [@p] = 1)) + 0', 'VAR _n3 = COUNTROWS(FILTER(_t, [@k] = 3)) + 0 - _n4']
lg, x = '', 0
for k, c, lib, w in [(1, COUVERT, 'couvert', 118), (2, VACANTS, 'avec les vacants', 168), (4, PRESQUE, 'presque couvert', 168),
                     (3, NON_COUVERT, 'non couvert', 150), (0, GRIS_CL, 'hors champ', 0)]:
    lg += f"<circle cx='{x + 7}' cy='13' r='7' fill='{c}'/>" + texte(x + 20, 19, lib + (f' (⟦_n{k}⟧)' if k else ''), 14)
    x += w
m(D_IMG, 'Image légende Où', uri('\n'.join(vl), S(ouvre(W, H) + lg + '</svg>')), None,
  "Légende de la carte de la page Où, avec le nombre de territoires de chaque classe (presque couvert : 90 % ou plus).")

m(D_OU, 'Ligne de position', f'''
{V.CHOIX}
{V5.NOM_PARENT_SIB}
VAR _cv = [Couverture]
VAR _nom = SELECTEDVALUE(Territoires[nom])
VAR _ok = FILTER(ADDCOLUMNS({V5.SIB}, "@i", VAR _j = Carte_territoires[id] RETURN {V.sur('_j', '[Manque pour 1 000 ménages]')}), NOT ISBLANK([@i]))
VAR _mi = [Manque pour 1 000 ménages]
VAR _rang = COUNTROWS(FILTER(_ok, [@i] > _mi)) + 1
VAR _nb = COUNTROWS(_ok)
VAR _cl = [Couverture au rythme 2013-2022]
VAR _ref = IF(_niv = "Région", "France " & {pct(france("[Couverture]"))},
    LOWER(SELECTEDVALUE(Territoires[niveau_parent])) & " " & {pct(B.parent("[Couverture]"))} & ", France " & {pct(france("[Couverture]"))})
VAR _pos = IF(_rang = 1, "plus fort manque", IF(_rang = _nb, "plus faible manque", _rang & "e plus fort manque"))
RETURN SWITCH(TRUE(),
    NOT {UN}, BLANK(),
    ISBLANK(_cv), _nom & " : hors champ de l’étude du SDES.",
    _niv = "France", "France : besoin couvert à " & {pct("_cv")} & " au rythme actuel, " & {pct("_cl")} & " au rythme 2013-2022.",
    _nom & " : couvert à " & {pct("_cv")} & " (" & _ref & ")"
        & IF(_nb > 1 && NOT ISBLANK(_mi), " · " & _pos & " des " & _nb & " " & _plur & IF(_niv <> "Région", " " & _de & _np) & ", pour 1 000 ménages"))''',
  None, "Ligne de position de la page Où : couverture du territoire, du parent et de la France, puis sa place parmi les territoires du "
        "même niveau de son parent (« plus fort manque des 12 départements », pour 1 000 ménages).")
V5.titre_page('ou', 'Titre page où', 'Où le besoin actuel est-il couvert ?', f'''
{V.CHOIX}
{V5.NOM_PARENT_SIB}
VAR _ok = FILTER(ADDCOLUMNS({V5.SIB}, "@i", VAR _j = Carte_territoires[id] RETURN {V.sur('_j', '[Manque pour 1 000 ménages]')},
    "@k", VAR _j = Carte_territoires[id] RETURN {V.sur('_j', '[Classe]')}), NOT ISBLANK([@i]))
VAR _mi = [Manque pour 1 000 ménages]
VAR _rang = COUNTROWS(FILTER(_ok, [@i] > _mi)) + 1
VAR _nb = COUNTROWS(_ok)
VAR _nc = COUNTROWS(FILTER(_ok, [@k] = 3))
VAR _p = SWITCH(TRUE(),
    _niv = "France" || _niv = "Région", _nc & " " & _plur & " sur " & _nb & " ne sont pas couvertes au rythme actuel",
    _nb > 1 && NOT ISBLANK(_mi), IF(_rang = 1, "plus fort manque", IF(_rang = _nb, "plus faible manque", _rang & "e plus fort manque"))
        & " des " & _nb & " " & _plur & " " & _de & _np & " (pour 1 000 ménages)", BLANK())''',
                "Titre de la page Où : place du territoire parmi ceux du même niveau de son parent (manque pour 1 000 ménages) ; pour la "
                "France et une région, nombre de régions non couvertes.")
m(D_OU, 'Note classement', f'''
{V.CHOIX}
VAR _som = SUMX({V5.SIB}, VAR _j = Carte_territoires[id] RETURN MAX(0, {V.sur("_j", "[_Manque brut]")}))
VAR _ref = {B.parent("[_Manque brut]")}
RETURN "Du plus fort manque au plus faible ; barre foncée : territoire choisi ou cliqué ; verte : plus forte valeur ; rose clair : "
    & "couvert à 90 % ou plus."
    & IF(NOT ISBLANK(_ref) && _som > _ref + 5, " Les territoires couverts compensent en partie : la somme des manques dépasse la référence.", "")''', None,
  "Note sous le classement de la page Où : légende des barres ; si la somme des manques des territoires du même niveau dépasse celui "
  "du parent, les territoires couverts compensent en partie.")


# ====================================== V1 : DPE aux couleurs officielles, sécheresse en une seule teinte, classes de l'emploi
DPE_OFF = {'A': '#009C6D', 'B': '#52B153', 'C': '#78BD76', 'D': '#F4E70F', 'E': '#F0B50F', 'F': '#EB8235', 'G': '#D7221F'}
m(B.D_CL, 'Couleur étiquette DPE', 'SWITCH(SELECTEDVALUE(Repartitions[modalite]), '
  + ', '.join(f'"{k}", "{c}"' for k, c in DPE_OFF.items()) + ', "#A9ABAF")', None,
  "Couleur de chaque étiquette énergie : couleurs officielles du DPE (arrêté du 31 mars 2021), sans lien avec le code couleur du rapport.")
SECHE = ['#F3E9DC', '#DCC29C', '#B08850', '#6E4F24']
m(B.D_CL, 'Couleur sécheresse', f'''
VAR _x = [Reconnaissances sécheresse par commune]
RETURN SWITCH(TRUE(), ISBLANK(_x), "#E6E7E9", _x = 0, "{SECHE[0]}", _x < 0.75, "{SECHE[1]}", _x < 1.5, "{SECHE[2]}", "{SECHE[3]}")''', None,
  "Couleur de la carte des reconnaissances sécheresse, en une seule teinte (brun) pour ne pas se confondre avec le code couleur de la "
  "couverture : aucune, moins de 0,75 par commune, moins de 1,5, 1,5 et plus.")
m(B.D_TXT, 'Titre emploi', f'''
"Évolution de l’emploi salarié privé " & {B.mil('indicateurs', 'salaries_prives_debut')} & "-" & {B.mil('indicateurs', 'salaries_prives')} & " : "
    & [Découpage de la carte (texte)]''', None, "Titre de la carte de la page Emploi : ce qui est coloré (évolution en %) et le découpage.")


# V1 : dégradés des cartes continues en vert de la charte (demande de l'équipe projet : palettes de vert, pas de bleu)
BLEUS = ('#EEF6E0', '#97C33D', '#4E7A12')   # nom gardé ; verts de la charte
m(V.D_PQ, 'Couleur personnes seules (carte)', V.degrade('[Part personnes seules (carte)]', 0.25, 0.5, BLEUS), None,
  "Couleur de la carte des personnes seules : de 25 % (bleu pâle) à 50 % des ménages (bleu).")
m(D_RV, 'Couleur niveau de vie (carte)', V.degrade('[Niveau de vie (carte)]', 22000, 31000, BLEUS), None,
  "Couleur de la carte du niveau de vie : de 22 000 € (bleu pâle) à 31 000 € (bleu).")
m(B.D_EM, 'Couleur évolution emploi', '''
VAR _e = [Évolution des salariés du privé]
RETURN SWITCH(TRUE(), ISBLANK(_e), "#E6E7E9", _e <= 0.02, "#EEF6E0", _e < 0.12, "#C5DF92", _e < 0.25, "#97C33D", "#4E7A12")''', None,
  "Couleur de la carte de l'évolution de l'emploi, en vert : 2 % ou moins, 2 à 12 %, 12 à 25 %, 25 % et plus.")


# ================================================= M6. page Marchés : maison en diffus, demande sociale, PTZ avant les réformes
def retoucher(nom, paires):
    """Remplace des morceaux de texte dans l'expression d'une mesure existante (chaque morceau doit s'y trouver)."""
    for i, (dos, nm, e, fmt, desc) in enumerate(B.MESURES):
        if nm == nom:
            for a, b in paires:
                assert a in e, (nom, a)
                e = e.replace(a, b)
            B.MESURES[i] = (dos, nm, e, fmt, desc)
            return
    raise KeyError(nom)


if 'demandes_logement_social' in COLS_IND:
    # « Une demande sur 8 aboutit dans l'année » compare un stock (demandes en cours) à un flux (attributions de l'année)
    retoucher('Image demande sociale', [('"Une demande sur " & ', '"Environ 1 attribution pour " & '),
                                        ('" aboutit dans l’année."', '" demandes en cours."'),
                                        ('"Presque toutes les demandes aboutissent dans l’année."',
                                         '"Presque autant d’attributions que de demandes."')])

_MARCHES7 = {
    'maison': ('Que coûte une maison neuve ?', 'Enquête sur le prix des terrains à bâtir (EPTB, SDES) : maisons construites par des particuliers '
               '(en diffus), publiée par région.'),
    'ptz': ('Prêts à taux zéro (PTZ) en 2021, avant les réformes 2024-2025', 'Base PTZ (SGFGAS), 2021 : dernière année publiée, avant les réformes de '
            '2024 et 2025 (zones et logements éligibles).'),
}
for _i, (_b, _t, _ico, _cle, _mes, _note) in enumerate(V5.MARCHES):
    if _b in _MARCHES7:
        V5.MARCHES[_i] = (_b, _MARCHES7[_b][0], _ico, _cle, _mes, _MARCHES7[_b][1])

if 'eptb_prix_maison' in COLS_IND:
    from svg_dax import NNBSP, VERT_FONCE, VERT_PALE, FOND
    _rep_m = V5.repli(['eptb_prix_maison', 'eptb_prix_terrain', 'eptb_surface_terrain'])
    # titre du bloc : la maison en diffus n'est publiée que par région (EPTB) ; on le dit dans le titre
    m(B.D_TXT, 'Titre maison neuve', '\n'.join(_rep_m) + '''
RETURN SWITCH(TRUE(), ISBLANK(_idT) || ISBLANK(_s), "Que coûte une maison neuve ?",
    _rep = 1 && _s = "FR", "Pas de donnée régionale : la France",
    _rep = 1, "En " & _ns & " : pas de donnée départementale",
    "Que coûte une maison neuve ?")''', None,
      "Titre du bloc maison de la page Marchés : l'enquête EPTB n'est publiée que par région ; sous la région, le titre le dit.")
    W, H = V.TAILLES['maison_neuve']
    vm = _rep_m + [
        f'VAR _fM = {france("SUM(Indicateurs[eptb_prix_maison])")}', f'VAR _fT = {france("SUM(Indicateurs[eptb_prix_terrain])")}',
        'VAR _tot = _eptb_prix_maison + _eptb_prix_terrain', 'VAR _ftot = _fM + _fT', 'VAR _ec = DIVIDE(_tot, _ftot) - 1',
        f'VAR _mil = {mil("indicateurs", "eptb_prix_maison")}']
    EUR = lambda v: f'⟦{fr100(v)}⟧{NNBSP}€'
    # à gauche, la maison sur son terrain ; à droite, le total (moins grand qu'en v6) sous un seul libellé, puis la France
    sm = (f"<path d='M100 12 L198 92 L2 92 Z' fill='{VERT_FONCE}'/>" + f"<rect x='22' y='92' width='156' height='108' fill='{VERT}'/>"
          + texte(100, 132, 'maison', 14, False, '#FFFFFF', 'middle') + texte(100, 162, EUR('_eptb_prix_maison'), 20, True, '#FFFFFF', 'middle')
          + f"<rect x='0' y='200' width='200' height='66' rx='10' fill='{VERT_PALE}'/><rect x='0' y='200' width='200' height='14' fill='{VERT_PALE}'/>"
          + texte(100, 230, 'terrain : ' + EUR('_eptb_prix_terrain'), 16, True, GRIS, 'middle')
          + texte(100, 252, f'⟦{fr10("_eptb_surface_terrain")}⟧{NNBSP}m² en moyenne', 13, False, GRIS_NOTE, 'middle')
          + texte(224, 40, EUR('_tot'), 30, True) + texte(224, 64, 'maison en diffus,', 14)
          + texte(224, 82, '⟦"terrain compris (EPTB, " & IF(_s = "FR", "France", "région") & ")"⟧', 14)
          + texte(224, 104, '⟦IF(_s = "FR", "moyenne de la France", _ns)⟧', 13, False, GRIS_NOTE))
    fr_ = (f"<line x1='224' y1='124' x2='{W}' y2='124' stroke='#E3E4E6'/>" + texte(224, 152, 'France', 13, True)
           + texte(224, 178, EUR('_ftot'), 20, True) + texte(224, 198, f'dont terrain {EUR("_fT")}', 13, False, GRIS_NOTE)
           + texte(224, 236, f'⟦{pct("ABS(_ec)")} & IF(_ec < 0, " moins cher", " plus cher") & " qu’en France"⟧', 14, True, VERT_FONCE))
    sm += (f'⟦IF(_s <> "FR", {S(fr_)}, "")⟧'
           + texte(0, 294, '⟦"Enquête " & _mil & " : maisons construites par des particuliers, hors promotion."⟧', 12, False, GRIS_TXT))
    m(D_IMG, 'Image maison neuve', uri('\n'.join(vm), S(ouvre(W, H) + sm + '</svg>'), f'{UN} && NOT ISBLANK(_eptb_prix_maison)'), None,
      "« Que coûte une maison neuve ? » (EPTB) : maison en diffus, terrain compris, prix moyen de la maison et du terrain, surface du "
      "terrain, total comparé à la France ; publié par région (le titre du bloc le dit sous la région).")


# ================================================== M6. passoires : F et G calées sur l'ONRE (13,8 % du parc locatif privé, 2025)
V.PARAMETRES.append(('part_fg_onre', 'Part des logements F ou G dans le parc locatif privé en France au 1er janvier 2025 (ONRE, SDES) : '
                                     'calage de la base des DPE', 0.138))
B.UNITES_PARAMETRES['part_fg_onre'] = '%'
# la base des DPE (diagnostics faits à la vente ou à la location) ne représente pas le parc loué : F et G sont multipliées par le
# rapport ONRE / base DPE de la France ; E n'a pas de repère publié, elle reste celle de la base des DPE
_FG_FR = france('DIVIDE(SUM(Indicateurs[dpe_f]) + SUM(Indicateurs[dpe_g]), SUM(Indicateurs[dpe_total]))')
_CAL = f'''VAR _k = DIVIDE({para("part_fg_onre")}, {_FG_FR})'''
m(V.D_CL, 'Locations privées F ou G (ordre de grandeur)', f'''
{_CAL}
VAR _p = DIVIDE(SUM(Indicateurs[dpe_f]) + SUM(Indicateurs[dpe_g]), SUM(Indicateurs[dpe_total])) * _k
RETURN IF({UN} && NOT ISBLANK(_p), {V5.LOC} * _p)''', F_VOL,
  "Logements loués vides ou meublés dans le privé (recensement) × part des DPE en F ou G du territoire, calée sur l'ONRE (13,8 % du "
  "parc locatif privé de la France en F ou G au 1er janvier 2025, paramètre) par le rapport ONRE / base des DPE de la France : "
  "ordre de grandeur des locations privées concernées par l'interdiction de louer les passoires.")
W, H = V.TAILLES['passoires']      # 815 x 160
from svg_dax import pastille, FOND, NNBSP
vpa = ['VAR _loc = ' + V5.LOC, 'VAR _t = SUM(Indicateurs[dpe_total])', _CAL, 'VAR _g = DIVIDE(SUM(Indicateurs[dpe_g]), _t) * _k',
       'VAR _f = DIVIDE(SUM(Indicateurs[dpe_f]), _t) * _k', 'VAR _e = DIVIDE(SUM(Indicateurs[dpe_e]), _t)', 'VAR _fg = _g + _f']
X0, TW = 391, 136
# même style que les autres blocs : panneau gris clair, pastille blanche, pictogramme vert
spa = (f"<rect x='0' y='0' width='{X0 - 12}' height='108' rx='14' fill='{FOND}'/>" + pastille('cle', 40, 46, 24, VERT, '#FFFFFF', 22)
       + texte(76, 40, f'≈ ⟦{fr100("_loc * _fg")}⟧', 28, True)
       + texte(76, 64, 'logements loués dans le privé', 15) + texte(76, 84, f'probablement F ou G (⟦{pct("_fg")}⟧)', 15)
       + texte(0, 132, 'G : interdits pour les nouveaux baux et les renouvellements depuis 2025 ; F en 2028, E en 2034.', 14, True, GRIS)
       + texte(0, 153, f'Locataires du privé (⟦{fr100("_loc")}⟧) × part des DPE F et G, calée sur l’observatoire de la rénovation '
                       f'énergétique (ONRE, 13,8{NNBSP}% en France, 2025).', 12, False, GRIS_TXT))
for q, (et, an, var, coul) in enumerate([('G', 'depuis 2025', '_g', DPE_OFF['G']), ('F', 'en 2028', '_f', DPE_OFF['F']), ('E', 'en 2034', '_e', DPE_OFF['E'])]):
    x = X0 + q * (TW + 8)
    spa += (f"<rect x='{x}' y='0' width='{TW}' height='108' rx='14' fill='{FOND}'/>"
            + f"<rect x='{x + 12}' y='12' width='30' height='30' rx='6' fill='{coul}'/>" + texte(x + 27, 33, et, 17, True, '#FFFFFF', 'middle')
            + texte(x + 52, 24, 'interdits', 12, False, GRIS_TXT) + texte(x + 52, 42, an, 15, True, GRIS)
            + texte(x + 12, 76, f'⟦{fr100(f"_loc * {var}")}⟧', 22, True) + texte(x + 12, 96, 'locations', 12, False, GRIS_TXT))
m(D_IMG, 'Image passoires', uri('\n'.join(vpa), S(ouvre(W, H) + spa + '</svg>'), f'{UN} && _t > 0 && _loc > 0'), None,
  "« Passoires et location » : locations privées probablement en F ou G (locataires du privé × part des DPE F et G, calée sur l'ONRE "
  "par le rapport ONRE / base des DPE de la France), calendrier des interdictions de louer (G pour les nouveaux baux et les "
  "renouvellements depuis 2025, F en 2028, E en 2034 ; E non calée).")


# ======================================================== V5. titres-conclusions : Profils, Logements, Emploi, Climat
_NOMS_PROF = ['les jeunes actifs seuls', 'les primo-accédants', 'les familles', 'les familles monoparentales', None, 'les seniors de 60 à 74 ans',
              'les ménages de 75 ans et plus', 'les locataires HLM', 'les étudiants']   # secundo-accédants : un vivier, pas un profil à loger
_PV = [(nm, col) for (lib, col, d_), nm in zip(PROF7, _NOMS_PROF) if nm and col in COLS_IND]
if _PV:
    V5.titre_page('profils', 'Titre page profils', 'Quels profils, quels métiers, quelles situations ?', '\n'.join(
        [f'VAR _v{i} = SUM(Indicateurs[{col}])' for i, (nm, col) in enumerate(_PV, 1)]
        + [f'VAR _mx = MAX({", ".join(f"_v{i}" for i in range(1, len(_PV) + 1))})' if len(_PV) == 2 else
           'VAR _mx = ' + ' '.join('MAX(' for _ in range(len(_PV) - 1)) + '_v1' + ''.join(f', _v{i})' for i in range(2, len(_PV) + 1)),
           'VAR _nm = SWITCH(TRUE(), ' + ', '.join(f'_v{i} = _mx, "{nm}"' for i, (nm, col) in enumerate(_PV, 1)) + ', "")',
           'VAR _tp = DIVIDE(SUM(Indicateurs[taux_pauvrete]), 100)',
           f'VAR _p = IF(_mx > 0, _nm & ", premier profil (" & {fr100("_mx")} & " ménages)" & IF(_tp > 0, " ; " & {pct("_tp")} & " de pauvreté", ""))']),
        "Titre de la page Profils : le profil le plus nombreux (hors secundo-accédants, un vivier) et le taux de pauvreté.")

V5.titre_page('logements', 'Titre page logements', 'Quels logements, à quel prix, face à quels ménages ?', f"""
VAR _rpm = {_RPM}
VAR _mcm = {_MCM}
VAR _p = IF(_rpm > 0, {pct("_rpm")} & " de maisons dans le parc" & IF(_mcm > 0, ", " & {pct("_mcm")} & " dans les mises en chantier", ""))""",
    "Titre de la page Logements : part des maisons dans les résidences principales et dans les mises en chantier (trois ans).")

V5.titre_page('emploi', 'Titre page emploi', 'Le territoire attire-t-il des habitants et des emplois ?', f"""
VAR _e = [Évolution des salariés du privé]
VAR _ef = [Évolution des salariés du privé (France)]
VAR _a0 = {B.mil('indicateurs', 'salaries_prives_debut')}
VAR _a1 = {B.mil('indicateurs', 'salaries_prives')}
VAR _p = IF(NOT ISBLANK(_e), IF(_e >= 0, "+", "−") & {pct("ABS(_e)")} & " d’emplois salariés privés de " & _a0 & " à " & _a1
    & IF(SELECTEDVALUE(Territoires[id]) <> "FR" && NOT ISBLANK(_ef), " (France " & IF(_ef >= 0, "+", "−") & {pct("ABS(_ef)")} & ")", ""))""",
    "Titre de la page Emploi : évolution de l'emploi salarié privé sur la période, comparée à la France.")

_ARG = 'DIVIDE(SUM(Indicateurs[argiles_part_moyenne_forte]), 100)' if V5.ARGILES else 'BLANK()'
V5.titre_page('climat', 'Titre page climat', 'Où et comment construire face au climat et à la rénovation ?', f"""
VAR _a = {_ARG}
VAR _l = [Locations privées F ou G (ordre de grandeur)]
VAR _p = IF(_a > 0 || _l > 0, IF(_a > 0, {pct("_a")} & " du territoire exposé aux argiles" & IF(_l > 0, ", ", ""), "")
    & IF(_l > 0, {fr100("_l")} & " passoires louées", ""))""",
    "Titre de la page Climat : part de la surface exposée (moyennement ou fortement) au retrait-gonflement des argiles et ordre de "
    "grandeur des locations privées en F ou G (calées sur l'ONRE).")


# ================================================ M5 / V7 (page 9) : Marchés, ventes face au collectif libre, blocs sans vide en bas
if V5.ECLN:
    # les ventes ECLN (promotion de 5 logements et plus) se comparent à la part collective du besoin libre, pas aux maisons en diffus
    retoucher('Image marché du neuf', [('CALCULATE([_Produit 4 (brut)] + [_Produit 5 (brut)], ', 'CALCULATE([_Besoin libre collectif (brut)], '),
                                       ('besoin par an, libre', 'besoin par an, libre'), ('>et haut de gamme<', '>en immeuble collectif<')])
try:
    retoucher('Titre page marchés', [('VAR _b = [_Produit 4 (brut)] + [_Produit 5 (brut)]', 'VAR _b = [_Besoin libre collectif (brut)]'),
                                     ('" en marché libre"', '" en collectif libre"')])
except KeyError:
    pass
if 'demandes_logement_social' in COLS_IND:
    retoucher('Image demande sociale', [('"Pas publié à ce niveau : chiffres de " & _ns & ".", "")',
                                         '"Pas publié à ce niveau : chiffres de " & _ns & ". ", "") & "Demandes en cours et attributions de '
                                         'l’année (SNE, " & _mil & ")."')])


def etirer(nom, cle, dh, pieds=(294,), autres=()):
    """Allonge une image de dh px vers le bas (le bloc n'a plus de vide en bas) : la ligne de source descend d'autant."""
    W_, H_ = V.TAILLES[cle]
    retoucher(nom, [(f"width='{W_}' height='{H_}' viewBox='0 0 {W_} {H_}'", f"width='{W_}' height='{H_ + dh}' viewBox='0 0 {W_} {H_ + dh}'")]
              + [(f"y='{y}' font-size='12'", f"y='{y + dh}' font-size='12'") for y in pieds] + list(autres))
    return (W_, H_ + dh)


_ET = {}
if V5.ECLN:
    _ET['marche_neuf'] = etirer('Image marché du neuf', 'marche_neuf', 32, autres=[("height='272'", "height='300'")])
for _nom, _cle, _col in [('Image maison neuve', 'maison_neuve', 'eptb_prix_maison'), ('Image demande sociale', 'demande_sociale', 'demandes_logement_social'),
                         ('Image foncier', 'foncier', 'conso_espaces_habitat_ha'), ('Image PTZ', 'ptz', 'ptz_nb')]:
    if _col in COLS_IND:
        _ET[_cle] = etirer(_nom, _cle, 28 if _cle == 'maison_neuve' else 26)
V.TAILLES.update(_ET)


# ======================================================= V7 (page 11) : littoral, une ligne qui explique la zone climatique (H2c)
W, H = V.TAILLES['littoral']      # 643 x 100
from svg_dax import pastille, FOND
_ZONES = [('H1a', 'froide : nord, Île-de-France'), ('H1b', 'froide : nord-est, montagne'), ('H1c', 'froide : centre-est, Alpes'),
          ('H2a', 'tempérée : Bretagne, Manche'), ('H2b', 'tempérée : façade atlantique'), ('H2c', 'tempérée : sud-ouest, étés chauds'),
          ('H2d', 'tempérée : sud-est, étés chauds'), ('H3', 'méditerranéenne : étés très chauds')]
vli = ['VAR _c = [Communes trait de côte] + 0', 'VAR _z = [Zone climatique principale]',
       'VAR _x = SWITCH(_z, ' + ', '.join(f'"{z}", "{d}"' for z, d in _ZONES) + ', "")']
tw5 = (W - 14) / 2
sli = (f"<rect x='0' y='0' width='{tw5:.1f}' height='{H}' rx='14' fill='{FOND}'/>" + pastille('vague', 46, H / 2, 27, VERT, '#FFFFFF', 22)
       + texte(88, H / 2 - 16, '⟦_c⟧', 28, True) + texte(88, H / 2 + 10, 'communes face au recul', 17) + texte(88, H / 2 + 30, 'du trait de côte', 17)
       + f"<rect x='{tw5 + 14:.1f}' y='0' width='{tw5:.1f}' height='{H}' rx='14' fill='{FOND}'/>" + pastille('thermo', tw5 + 60, H / 2, 27, VERT, '#FFFFFF', 22)
       + texte(f'{tw5 + 102:.1f}', H / 2 - 14, '⟦IF(ISBLANK(_z), "—", _z)⟧', 28, True)
       + texte(f'{tw5 + 102:.1f}', H / 2 + 10, 'zone climatique de la RE2020', 15)
       + texte(f'{tw5 + 102:.1f}', H / 2 + 30, '⟦IF(ISBLANK(_z), "pas de zone en outre-mer", "zone " & _x)⟧', 12, False, GRIS_NOTE))
m(D_IMG, 'Image littoral', uri('\n'.join(vli), S(ouvre(W, H) + sli + '</svg>'), UN), None,
  "« Littoral et réglementation » : communes face au recul du trait de côte et zone climatique de la RE2020 (réglementation "
  "environnementale des bâtiments neufs), avec une ligne qui la décrit (H1 froide, H2 tempérée, H3 méditerranéenne ; la lettre "
  "précise la région climatique).")


# ====================================================== V7 (page 6) : pauvreté, un pictogramme et la valeur, trois barres fines
from svg_dax import pastille, FOND, NNBSP
V.TAILLES['pauvrete'] = (602, 318)
W, H = V.TAILLES['pauvrete']
_TP = 'DIVIDE(SUM(Indicateurs[taux_pauvrete]), 100)'
vpv = ['VAR _niv = SELECTEDVALUE(Territoires[niveau])', 'VAR _nb = SWITCH(_niv, "France", 1, "Région", 2, 3)',
       'VAR _idPar = SELECTEDVALUE(Territoires[id_parent])', 'VAR _nT = ' + V.court('SELECTEDVALUE(Territoires[nom])'),
       'VAR _nP = [Territoire parent]', f'VAR _t = {_TP}', f'VAR _tp = IF(_nb = 3, {sur_parent(_TP)})', f'VAR _tf = IF(_nb >= 2, {france(_TP)})',
       'VAR _mx = MAX(MAX(_t, _tp + 0), _tf + 0)', 'VAR _al = SUM(Indicateurs[foyers_aide_logement])',
       'VAR _pa = [Part des allocataires aidés au logement]', f'VAR _mil = {mil("indicateurs", "taux_pauvrete")}']
BX, BW = 196, 330
spv = (f"<rect x='0' y='0' width='{W}' height='112' rx='14' fill='{FOND}'/>" + pastille('menages', 52, 56, 30, VERT, '#FFFFFF', 28)
       + texte(102, 50, f'⟦{pct("_t")}⟧', 40, True) + texte(102, 76, 'des habitants vivent sous le seuil de pauvreté', 16)
       + texte(102, 96, 'moins de 60 % du niveau de vie médian de la France (Filosofi ⟦_mil⟧)', 12, False, GRIS_TXT))
for j, (nom_, val, coul, cond) in enumerate([('_nT', '_t', TERR, None), ('_nP', '_tp', PARENT, '_nb = 3'), ('"France"', '_tf', FRANCE, '_nb >= 2')]):
    y = 138 + j * 34
    ligne = (texte(0, y + 10, f'⟦IF(LEN({nom_}) > 24, LEFT({nom_}, 23) & "…", {nom_})⟧', 14, j == 0, GRIS)
             + f"<rect x='{BX}' y='{y}' width='⟦{n(f'{BW} * DIVIDE({val}, _mx)')}⟧' height='12' rx='3' fill='{coul}'/>"
             + texte(f"⟦{n(f'{BX + 8} + {BW} * DIVIDE({val}, _mx)')}⟧", y + 11, f'⟦{pct(val)}⟧', 13, j == 0, GRIS))
    spv += f'⟦IF({cond}, {S(ligne)}, "")⟧' if cond else ligne
spv += (f"<line x1='0' y1='250' x2='{W}' y2='250' stroke='#E3E4E6'/>" + pastille('maison', 14, 280, 14, VERT, '#FFFFFF', 16)
        + f"<text x='36' y='286' font-size='16' fill='{GRIS}'><tspan font-weight='700'>⟦{fr100('_al')}⟧</tspan> foyers aidés au logement, "
          f"⟦{pct('_pa')}⟧ des allocataires</text>"
        + texte(0, 312, 'Aides personnelles au logement (APL, ALF, ALS) : CAF.', 12, False, GRIS_TXT))
m(D_IMG, 'Image pauvreté', uri('\n'.join(vpv), S(ouvre(W, H) + spv + '</svg>'), f'{UN} && NOT ISBLANK(_t)'), None,
  "« Qui vit sous le seuil de pauvreté ? » : un pictogramme et le taux de pauvreté (Filosofi), trois barres fines territoire, "
  "parent et France (V2), foyers aidés au logement.")
m(D_SY, 'Ménages (carte)', B.sur_carte('SUM(Indicateurs[menages])'), F_VOL,
  "Ménages du territoire de la ligne de carte : la carte des personnes seules nomme les quatre territoires qui en comptent le plus.")
m(B.D_EM, 'Population (dernière)', """
VAR _a = SELECTEDVALUE(Series[annee])
VAR _mx = MAXX(FILTER(ALLSELECTED(Series[annee]), NOT ISBLANK([Population (série)])), Series[annee])
RETURN IF(_a = _mx, [Population (série)])""", F_VOL,
  "Population de la dernière année de la série seulement : point étiqueté au bout de la courbe de la page Emploi.")


# ======================================== V4 (page 3) : tableau des composantes en image (total en gras sous un filet, colonnes
# rapprochées, pas de flèche de tri) ; M6 : par période, les composantes arrondies bouclent sur le besoin (plus fort reste)
V.TAILLES['composantes'] = (1518, 232)
W, H = V.TAILLES['composantes']
_PERS = ('2020-2030', '2030-2040', '2040-2050')
_POS = [c for c in V.COMPOSANTES_TABLEAU if c[1] not in ('vacants_mobilises', 'besoin_construction')]
_EXPL = {'menages': 'ménages en plus (scénario de population du SDES)', 'fluidite': 'logements libres pour que les ménages déménagent',
         'residences_secondaires': 'résidences secondaires en plus', 'renouvellement': 'logements démolis ou changés d’usage, à remplacer',
         'mal_logement': 'ménages mal logés relogés, résorption de 2027 à 2042', 'vacants_mobilises': 'logements vacants remis sur le marché, en moins'}
_vc = []
for j, p_ in enumerate(_PERS, 1):
    sp = lambda c: f'CALCULATE(SUM(Besoins_periode[{c}]), KEEPFILTERS(Besoins_periode[periode] = "{p_}"){B.SCEN})'
    _vc += [f'VAR _t{j} = ROUND({sp("besoin_construction")}, -1)', f'VAR _v{j} = ROUND({sp("vacants_mobilises")}, -1)']
    _vc += [f'VAR _y{j}_{i} = {sp(c)}' for i, (_l, c) in enumerate(_POS, 1)]
    _vc.append(plus_fort_reste([f'_y{j}_{i}' for i in range(1, len(_POS) + 1)], total=f'_t{j} + _v{j}', pre=f'_q{j}_'))
XL, XV = 0, [700, 880, 1060]       # libellés ; bord droit des trois colonnes de valeurs
XE = 1120                          # explication de chaque ligne
RH = 27
sc = (texte(XL, 18, 'Logements par an', 13, True, GRIS_NOTE)
      + ''.join(texte(x, 18, p_, 13, True, GRIS_NOTE, 'end') for x, p_ in zip(XV, _PERS))
      + f"<line x1='0' y1='28' x2='{W}' y2='28' stroke='#E3E4E6'/>")
lignes = [(lib, c) for lib, c in V.COMPOSANTES_TABLEAU if c != 'besoin_construction']
for i, (lib, c) in enumerate(lignes):
    y = 28 + RH * (i + 1) - 8
    sc += texte(XL, y, lib, 14, False, GRIS)
    for j, x in enumerate(XV, 1):
        if c == 'vacants_mobilises':
            val = f'⟦IF(_v{j} > 0, "− " & {fr(f"_v{j}", 0)}, "0")⟧'
        else:
            val = f'⟦{fr(f"_q{j}_{_POS.index((lib, c)) + 1}", 0)}⟧'
        sc += texte(x, y, val, 14, False, GRIS, 'end')
    sc += texte(XE, y, _EXPL.get(c, ''), 12, False, GRIS_TXT)
yt = 28 + RH * (len(lignes) + 1) - 4
sc += (f"<line x1='0' y1='{yt - 20}' x2='{XV[-1]}' y2='{yt - 20}' stroke='{GRIS}' stroke-width='1.5'/>"
       + texte(XL, yt, 'Besoin en construction', 15, True, GRIS)
       + ''.join(texte(x, yt, f'⟦{fr(f"_t{j}", 0)}⟧', 15, True, GRIS, 'end') for j, x in enumerate(XV, 1))
       + texte(XE, yt, 'total, arrondi à la dizaine : les lignes bouclent', 12, False, GRIS_TXT))
m(D_IMG, 'Image composantes', uri('\n'.join(_vc), S(ouvre(W, H) + sc + '</svg>'), f'{UN} && NOT ISBLANK(_t1)'), None,
  "« De quoi est fait le besoin ? » : composantes du besoin par an pour les trois périodes, arrondies à la dizaine par la méthode "
  "du plus fort reste (elles bouclent sur le besoin), vacants remis sur le marché en moins, total en gras sous un filet.")


# ================================== V4 (page 13) : hypothèses chiffrées en image (pas de flèche de tri), valeurs lues dans Parametres
V.TAILLES['parametres7'] = (880, 700)   # v7 (V6) : plus étroit, pour laisser au lexique deux colonnes
W, H = V.TAILLES['parametres7']
_RHP = (H - 30) / len(V.PARAMETRES)
sp7 = (texte(0, 16, 'Paramètre', 11, True, GRIS_NOTE) + texte(W, 16, 'Valeur', 11, True, GRIS_NOTE, 'end')
       + f"<line x1='0' y1='24' x2='{W}' y2='24' stroke='#E3E4E6'/>")
for i, (cle, lib, _v) in enumerate(V.PARAMETRES):
    y = 24 + _RHP * (i + 1)
    lib_ = lib.replace('&', 'et').replace('<', '‹').replace('"', '«')
    sp7 += (texte(0, f'{y - 6:.1f}', lib_, 12, False, GRIS)
            + texte(W, f'{y - 6:.1f}', f'⟦LOOKUPVALUE(Parametres[Valeur affichée], Parametres[Cle], "{cle}")⟧', 13, True, GRIS, 'end')
            + f"<line x1='0' y1='{y:.1f}' x2='{W}' y2='{y:.1f}' stroke='#EEEFF0'/>")
m(D_IMG, 'Image paramètres', uri('VAR _x = 1', S(ouvre(W, H) + sp7 + '</svg>')), None,
  "Page Hypothèses : liste des paramètres (libellé et valeur affichée, lue dans la table Parametres : une valeur changée s'affiche "
  "ici), sans flèche de tri.")


# ================================================== page Contrôle : anciens contrôles mis à jour (méthode v7), rythme unique
# valeurs attendues recalculées hors DAX (Python, fichiers Power BI v7) : maisons 5 170, T1-T2 7 170, France 112 % au rythme
# 2013-2022 de la série estimée (99 % avec la série observée) ; PLAI 3 910 après le calage ANCOLS à 24 %
_s = B._sur
_MOY_2325 = ('DIVIDE(CALCULATE(SUM(Series[valeur]), KEEPFILTERS(Series[serie] = "' + SERIE_MEC + '"), '
             'KEEPFILTERS(Series[annee] >= 2023 && Series[annee] <= 2025)), '
             'CALCULATE(DISTINCTCOUNT(Series[annee]), KEEPFILTERS(Series[serie] = "' + SERIE_MEC + '"), '
             'KEEPFILTERS(Series[annee] >= 2023 && Series[annee] <= 2025)))')
if EMM and ESTIMEE:
    B.CONTROLES[:] = [c for c in B.CONTROLES if c[0] not in (25, 38, 39, 40)]
    B.CONTROLES += [
        (25, 'Besoin en maisons Gironde 2020-2030 (T1-T2 en collectif, T3 et plus selon les emménagés récents, à la dizaine)', 5170,
         _s('DEP-33', '[Besoin maisons]')),
        (38, 'Besoin PLAI Gironde 2020-2030 (calage ANCOLS 24 %, à la dizaine)', 3910, _s('DEP-33', '[Besoin PLAI]')),
        (39, 'Besoin en T1-T2 Gironde 2020-2030 (selon les emménagés récents, à la dizaine)', 7170,
         'ROUND(' + _s('DEP-33', '[_Taille 1 (brut)]') + ', -1)'),
        (40, 'Couverture France au rythme 2013-2022 (%, série estimée)', 112,
         'ROUND(' + _s('FR', '[Couverture au rythme 2013-2022]') + ' * 100, 0)'),
    ]
if ESTIMEE:
    B.CONTROLES += [
        (65, 'Rythme unique : rythme actuel moins moyenne 2023-2025 des barres, Gironde', 0,
         'ROUND(' + _s('DEP-33', f'[_Construction brute] - {_MOY_2325}') + ', 0)'),
        (66, 'Rythme unique : rythme actuel moins moyenne 2023-2025 des barres, France', 0,
         'ROUND(' + _s('FR', f'[_Construction brute] - {_MOY_2325}') + ', 0)'),
        (67, 'Rythme 2013-2022 Gironde (série estimée, à la dizaine)', 14800, 'ROUND(' + _s('DEP-33', '[Rythme 2013-2022 (brut)]') + ', -1)'),
    ]


# ================================== V7 (page Demain) : besoin par décennie en image : barres grises, pastille de la classe sous chaque
# décennie, rythme actuel et rythme 2013-2022 en lignes étiquetées au bout (étiquettes écartées si elles se touchent)
V.TAILLES['decennies7'] = (616, 352)
W, H = V.TAILLES['decennies7']
X0, X1, YB, YH = 8, 470, 288, 30
_PERS = ['2020-2030', '2030-2040', '2040-2050']
_vd = []
for i, p_ in enumerate(_PERS, 1):
    _vd += [f'VAR _b{i} = CALCULATE([_Besoin brut], Periode[Periode] = "{p_}")', f'VAR _cv{i} = CALCULATE([Couverture], Periode[Periode] = "{p_}")',
            f'VAR _k{i} = CALCULATE([Classe], Periode[Periode] = "{p_}")', f'VAR _pc{i} = CALCULATE([Presque couvert], Periode[Periode] = "{p_}")']
_vd += ['VAR _c = [_Construction brute]', 'VAR _l = [Rythme 2013-2022 (brut)]',
        'VAR _mx = MAX(MAX(MAX(_b1, _b2), MAX(_b3, _c)), _l) * 1.12']


def _yd(expr):
    return f'{YB} - ({expr}) / _mx * {YB - YH}'


_pas = (X1 - X0) / 3
_sd = ouvre(W, H) + f"<line x1='{X0}' x2='{X1}' y1='{YB}' y2='{YB}' stroke='#A9ABAF' stroke-width='1'/>"
for i, p_ in enumerate(_PERS, 1):
    xb = X0 + (i - 1) * _pas + (_pas - 96) / 2
    xc = xb + 48
    _sd += (f"⟦IF(_b{i} > 0, \"<rect x='{xb:.1f}' y='\" & {n(_yd(f'_b{i}'))} & \"' width='96' height='\" & {n(f'_b{i} / _mx * {YB - YH}')} "
            f"& \"' rx='4' fill='{FRANCE}'/><text x='{xc:.1f}' y='\" & {n(_yd(f'_b{i}') + ' - 8')} & \"' font-size='15' font-weight='700' "
            f"fill='{GRIS}' text-anchor='middle' font-family='Arial'>\" & FORMAT(ROUND(_b{i}, -1), \"#,0\", \"fr-FR\") & \"</text>\")⟧"
            + texte(xc, YB + 20, p_, 13, True, GRIS, 'middle')
            + f"<circle cx='{xc - 56:.1f}' cy='{YB + 43}' r='7' fill='⟦IF(_pc{i} = 1, \"{PRESQUE}\", SWITCH(_k{i}, 1, \"{COUVERT}\", 2, "
              f"\"{VACANTS}\", 3, \"{NON_COUVERT}\", \"{GRIS_CL}\"))⟧'/>"
            + texte(xc - 44, YB + 48, f'couvert à ⟦{pct(f"_cv{i}")}⟧', 13, True, GRIS))
# lignes : rythme 2013-2022 (pointillés), rythme actuel (trait plein)
_sd += (f"⟦IF(_l > 0, \"<line x1='{X0}' x2='{X1}' y1='\" & {n(_yd('_l'))} & \"' y2='\" & {n(_yd('_l'))} & \"' stroke='{GRIS}' "
        f"stroke-width='2' stroke-dasharray='2 4'/>\")⟧")
_sd += (f"⟦IF(_c > 0, \"<line x1='{X0}' x2='{X1}' y1='\" & {n(_yd('_c'))} & \"' y2='\" & {n(_yd('_c'))} & \"' stroke='{GRIS}' "
        f"stroke-width='3'/>\")⟧")
_vd += [f'VAR _yc = {_yd("_c")}', f'VAR _yl = {_yd("_l")}',
        'VAR _ycl = IF(ABS(_yc - _yl) < 36, IF(_yc <= _yl, _yl - 36, _yl + 36), _yc)']
_sd += (f"⟦IF(_c > 0, \"<text x='{X1 + 10}' y='\" & {n('_ycl - 2')} & \"' font-size='13' font-weight='700' fill='{GRIS}' font-family='Arial'>"
        f"Rythme actuel</text><text x='{X1 + 10}' y='\" & {n('_ycl + 14')} & \"' font-size='12' fill='{GRIS_TXT}' font-family='Arial'>\" "
        f"& FORMAT(ROUND(_c, -1), \"#,0\", \"fr-FR\") & \" par an</text>\")⟧")
_sd += (f"⟦IF(_l > 0, \"<text x='{X1 + 10}' y='\" & {n('_yl - 2')} & \"' font-size='13' font-weight='700' fill='{GRIS}' font-family='Arial'>"
        f"Rythme 2013-2022</text><text x='{X1 + 10}' y='\" & {n('_yl + 14')} & \"' font-size='12' fill='{GRIS_TXT}' font-family='Arial'>\" "
        f"& FORMAT(ROUND(_l, -1), \"#,0\", \"fr-FR\") & \" par an</text>\")⟧")
m(D_IMG, 'Image décennies', uri('\n'.join(_vd), S(_sd + '</svg>'), f'{UN} && NOT ISBLANK(_b1)'), None,
  "Page Demain : besoin par an de chaque décennie (barres grises, valeur au-dessus), pastille de la classe et couverture sous chaque "
  "décennie, rythme actuel (trait plein) et rythme 2013-2022 (pointillés) étiquetés au bout de leur ligne.")


# ================================== V7 (page Revenus) : un seul cadre « revenu nécessaire face au revenu médian », une seule convention
# d'unités de consommation (UC) : celle du calcul de la solvabilité (M1), un ménage acheteur compte uc_acheteur UC
m(D_RV, 'Revenu médian des ménages', f"""
VAR _med = SUM(Indicateurs[niveau_vie_median])
RETURN IF({UN} && _med > 0, _med * {para("uc_acheteur")})""", B.F_EUR,
  "Revenu disponible médian d'un ménage de la taille d'un ménage acheteur : niveau de vie médian × unités de consommation d'un ménage "
  "acheteur (paramètre, 1,6), la même convention que le revenu nécessaire pour acheter.")
V.TAILLES['acheter_neuf'] = (466, 264)
W, H = V.TAILLES['acheter_neuf']
_va = ['VAR _p = [Part des ménages pouvant acheter]', 'VAR _px = [Prix d’un 70 m² neuf]', 'VAR _rn = [Revenu nécessaire pour acheter]',
       'VAR _rm = [Revenu médian des ménages]', 'VAR _lo = SUM(Indicateurs[niveau_vie_locataires])',
       'VAR _pr = SUM(Indicateurs[niveau_vie_proprietaires])']
_tw = (W - 12) / 2
_sa = (pastille('cle', 29, 34, 29, '#FFFFFF', VERT, 26) + texte(76, 32, f'⟦{pct("_p")}⟧', 30, True)
       + texte(76, 56, 'des ménages peuvent acheter un 70 m² neuf', 16)
       + texte(76, 78, '⟦' + V.ref_txt(pct, '[Part des ménages pouvant acheter]') + '⟧', 13, False, GRIS_TXT)
       # un seul cadre : revenu nécessaire face au revenu médian
       + f"<rect x='0' y='88' width='{W}' height='76' rx='14' fill='{V.FOND}'/>"
       + texte(18, 120, f'⟦{fr100("_rn")}⟧{NNBSP}€', 22, True) + texte(18, 142, 'revenu nécessaire par an', 13)
       + texte(W / 2, 120, 'face à', 13, False, GRIS_TXT, 'middle')
       + texte(W - 18, 120, f'⟦{fr100("_rm")}⟧{NNBSP}€', 22, True, GRIS, 'end') + texte(W - 18, 142, 'revenu médian des ménages', 13, False, GRIS, 'end')
       + texte(18, 158, f'pour un 70 m² neuf à ⟦{fr100("_px")}⟧{NNBSP}€, frais d’acquisition compris', 11, False, GRIS_TXT)
       + texte(0, 190, 'Niveau de vie médian, par an (revenu par unité de consommation)', 14, True)
       + f"<rect x='0' y='200' width='{_tw:.0f}' height='62' rx='14' fill='{V.FOND}'/>"
       + texte(18, 228, f'⟦{fr("_lo")}⟧{NNBSP}€', 22, True) + texte(18, 250, 'locataires', 13)
       + f"<rect x='{_tw + 12:.0f}' y='200' width='{_tw:.0f}' height='62' rx='14' fill='{V.FOND}'/>"
       + texte(f'{_tw + 30:.0f}', 228, f'⟦{fr("_pr")}⟧{NNBSP}€', 22, True) + texte(f'{_tw + 30:.0f}', 250, 'propriétaires', 13))
m(D_IMG, 'Image acheter neuf', uri('\n'.join(_va), S(ouvre(W, H) + _sa + '</svg>'), f'{UN} && NOT ISBLANK(_p)'), None,
  "« Peut-on acheter un 70 m² neuf ? » : part des ménages dont le revenu suffit (comparée au parent et à la France) ; un seul cadre : "
  "revenu nécessaire face au revenu médian (même convention d'unités de consommation) ; niveau de vie médian des locataires et des "
  "propriétaires.")
m(D_RV, 'Note acheter neuf', f"""
"Unités de consommation (UC) : 1 pour le premier adulte, 0,5 par autre personne de 14 ans ou plus, 0,3 par enfant ; "
    & "ménage acheteur : " & FORMAT({para("uc_acheteur")}, "0.0", "fr-FR") & " UC. Crédit sur "
    & {para("duree_credit")} & " ans à " & FORMAT({para("taux_credit")} * 100, "0.0#", "fr-FR") & "{NNBSP}%, apport "
    & FORMAT({para("apport")} * 100, "0", "fr-FR") & "{NNBSP}%, taux d’effort " & FORMAT({para("taux_effort")} * 100, "0", "fr-FR")
    & "{NNBSP}% ; prix : " & IF([_Prix neuf estimé sur l’ancien] = 1,
        "ancien (DVF) × " & FORMAT({para("coef_neuf_ancien")}, "0.00", "fr-FR") & ", faute de ventes de neuf (sans doute trop bas).",
        "promotion immobilière (ECLN).")""", None,
  "Note sous « Peut-on acheter un 70 m² neuf ? » : unités de consommation (une seule convention) et hypothèses du crédit (table Parametres).")


# v7 (recette du 21 décembre 2026) : titre de la carte Où sur une seule ligne, même avec un long nom d'EPCI
m(B.D_TXT, 'Titre carte (Où)', '''
VAR _t = "Le besoin actuel est-il couvert ? " & [Découpage de la carte (texte)] & ", " & [Période choisie]
VAR _c = IF(SELECTEDVALUE(Territoires[niveau]) = "EPCI" && HASONEVALUE(Territoires[id]), " ; communes de " & SELECTEDVALUE(Territoires[nom]))
RETURN IF(LEN(_t & _c) <= 78, _t & _c, _t)''', None,
  "Titre de la carte de la page « Où » : lieu et découpage de la carte ; « communes de » l'EPCI seulement si le titre tient sur une ligne.")
