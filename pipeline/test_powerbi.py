# -*- coding: utf-8 -*-
"""Tests des fichiers Power BI (docs/data/powerbi) sur les chiffres de contrôle France et les règles de la base.

Usage : python pipeline/test_powerbi.py   (après powerbi.py ou run_all.py ; fonctionne aussi avec pytest).
Les chiffres de contrôle sont ceux de la base publiée le 4 novembre 2026 : ils changeront si le SDES publie une nouvelle étude
ou si Sitadel révise la construction 2023-2025. Mettre alors à jour CONTROLE ci-dessous (et les mesures « Contrôle » du rapport)."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import powerbi

P = powerbi.SORTIE
CONTROLE = {'besoin_2020_2030': 340804, 'besoin_2030_2040': 335354, 'besoin_2040_2050': 179622,
            'construction_actuelle': 278500, 'couverture_2030_2040_pct': 83, 'manque_2030_2040': 56855,
            'departements_par_classe': {1: 33, 2: 9, 3: 58}}


def lire(nom):
    return pd.read_csv(P / f'{nom}.csv.gz', sep=';', dtype={'id': str, 'code': str, 'id_parent': str})


# En-tête de besoins_periode publié sur main avant l'ajout des scénarios : le modèle Power BI publié le lit par nom de colonne
# et additionne sans filtre de scénario, il doit rester identique (scénario haut seul)
ENTETE_BESOINS_PERIODE = ['id', 'periode', 'besoin_construction', 'besoin_avant_vacants', 'menages', 'fluidite',
                          'residences_secondaires', 'renouvellement', 'mal_logement', 'vacants_mobilises']


def besoins_haut():
    """besoins_periode : scénario haut seul (scénario de la CERC AURA, sur lequel portent les contrôles)."""
    b = lire('besoins_periode')
    assert 'scenario' not in b.columns
    return b


def test_fichiers_presents():
    for n in ['territoires', 'indicateurs', 'besoins_periode', 'besoins_periode_scenarios', 'series', 'repartitions', 'meta',
              'correspondance', 'communes']:
        assert (P / f'{n}.csv.gz').exists(), n


def test_besoin_france_par_decennie():
    b = besoins_haut().set_index(['id', 'periode']).besoin_construction
    assert round(b['FR', '2020-2030']) == CONTROLE['besoin_2020_2030']
    assert round(b['FR', '2030-2040']) == CONTROLE['besoin_2030_2040']
    assert round(b['FR', '2040-2050']) == CONTROLE['besoin_2040_2050']


def test_construction_couverture_manque_france():
    i = lire('indicateurs').set_index('id')
    b = besoins_haut().set_index(['id', 'periode']).besoin_construction
    cons = i.loc['FR', 'construction_actuelle']
    assert round(cons, -2) == CONTROLE['construction_actuelle']
    assert round(cons / b['FR', '2030-2040'] * 100) == CONTROLE['couverture_2030_2040_pct']
    assert round(b['FR', '2030-2040'] - cons) == CONTROLE['manque_2030_2040']
    assert round(i.loc['FR', 'manque_2030_2040']) == CONTROLE['manque_2030_2040']


def test_departements_par_classe_mayotte_hors_champ():
    t = lire('territoires'); i = lire('indicateurs').merge(t[['id', 'niveau', 'code']], on='id')
    d = i[i.niveau == 'Département']
    assert d.classe_2030_2040.value_counts().to_dict() == CONTROLE['departements_par_classe']
    may = d[d.code == '976']
    assert may.classe_2030_2040.isna().all() and may.construction_actuelle.isna().all()   # hors champ : vide
    bp = lire('besoins_periode')
    assert bp[bp.id == 'DEP-976'].besoin_construction.isna().all()      # vide, jamais 0


def test_regle_de_classe_par_periode():
    """La règle du rapport (1 si construction >= besoin avant vacants, 2 si >= besoin, sinon 3) redonne bes_classe_3040."""
    i = lire('indicateurs').set_index('id')
    b = besoins_haut(); b = b[b.periode == '2030-2040'].set_index('id').loc[i.index]
    cl = powerbi.classe(i.construction_actuelle, b.besoin_avant_vacants, b.besoin_construction)
    pub = i.classe_2030_2040.astype(float)
    assert ((cl == pub) | (cl.isna() & pub.isna())).all()
    assert len(i) == 1680


def test_territoires_et_parents():
    t = lire('territoires')
    assert t.id.is_unique
    assert t.niveau.value_counts().to_dict() == {'EPCI': 1254, "Zone d'emploi": 306, 'Département': 101, 'Région': 18, 'France': 1}
    autres = t[t.niveau != 'France']
    assert autres.id_parent.notna().all() and autres.id_parent.isin(set(t.id)).all()
    par = t.set_index('id')
    assert par.loc['DEP-33', 'id_parent'] == 'REG-75' and par.loc['REG-75', 'id_parent'] == 'FR'
    assert par.loc['EPCI-243300316', 'id_parent'] == 'DEP-33'
    assert par.loc['ZE-7505', 'id_parent'] == 'REG-75'
    assert par.loc['FR', 'nb_communes'] == 34875
    assert t[t.niveau == 'Département'].nb_communes.sum() == 34875
    # un nom par territoire dans chaque niveau (le panneau du rapport choisit par le nom)
    assert not t.duplicated(['niveau', 'nom']).any()
    assert par.loc['ZE-0205', 'nom'] != par.loc['ZE-0404', 'nom']
    assert par.loc['DEP-75', 'nom'] == 'Paris'
    # départements de chaque EPCI : la Métropole du Grand Paris compte notamment pour Paris, les Hauts-de-Seine et la Seine-Saint-Denis,
    # qui n'ont aucun EPCI dont ils sont le département principal ; tout département est touché par au moins un EPCI
    epci = t[t.niveau == 'EPCI']
    assert epci.departements.notna().all() and t[t.niveau != 'EPCI'].departements.isna().all()
    assert par.loc['EPCI-200054781', 'departements'] == '|DEP-75|DEP-91|DEP-92|DEP-93|DEP-94|DEP-95|'   # Paray-Vieille-Poste, Argenteuil
    assert par.loc['EPCI-243300316', 'departements'] == '|DEP-33|'
    assert all(epci.departements.str.contains('|' + d + '|', regex=False).any()
               for d in t[t.niveau == 'Département'].id)
    for nom in ['indicateurs', 'besoins_periode', 'besoins_periode_scenarios', 'series', 'repartitions']:
        assert lire(nom).id.isin(set(t.id)).all(), nom


def test_noms_stables_sans_annee():
    cols = lire('indicateurs').columns
    for c in cols:
        assert not re.search(r'_(19|20)\d\d$', c) or re.search(r'_(19|20)\d\d_(19|20)\d\d$', c), c
    c = lire('correspondance')
    assert not c.duplicated(['fichier', 'nom_stable', 'element']).any()
    ind = c[c.fichier == 'indicateurs'].set_index('nom_stable').colonne_source
    assert ind['menages'] == 'menc_2023' and ind['menages_debut'] == 'menc_2012'
    assert ind['prix_m2_maison'] == 'dvf_prix_m2_maisons_2025' and ind['salaries_prives_debut'] == 'urssaf_salaries_2015'


def test_repartitions_parts():
    r = lire('repartitions')
    g = r[(r.id == 'DEP-33') & (r.repartition == 'composition_menages')].set_index('modalite').valeur
    parts = (g / g.sum() * 100).round()
    assert parts['Personne seule'] == 40 and parts['Couple sans enfant'] == 25 and parts['Couple avec enfants'] == 23
    s = r[(r.id == 'FR') & (r.repartition == 'statut_occupation')].valeur.sum()
    i = lire('indicateurs').set_index('id')
    assert abs(s - i.loc['FR', 'residences_principales']) < 1


def test_modalites_triables():
    r = lire('repartitions')
    assert (r.groupby('modalite').ordre.nunique() == 1).all()
    s = lire('series')
    m = s[(s.id == 'DEP-33') & (s.serie == 'menages')].set_index('annee').valeur
    assert round(m[2012]) == 668201 and round(m[2023]) == 801446


def test_indicateurs_v4():
    """Indicateurs ajoutés pour la restitution v4 (décembre 2026) : noms stables, colonnes source, valeurs de la maquette."""
    ind = lire('correspondance')
    ind = ind[ind.fichier == 'indicateurs'].set_index('nom_stable').colonne_source
    attendu = {'logements_sociaux_mis_en_service': 'rpls_mises_service_2025', 'logements_sociaux_etudiants': 'rpls_etudiants_2025',
               'logements_sociaux_1_piece': 'rpls_t1_2025', 'logements_sociaux_2_pieces': 'rpls_t2_2025',
               'communes_sru_soumises': 'sru_soumise_2026', 'communes_sru_deficitaires': 'sru_deficitaire_2025',
               'communes_sru_carencees': 'sru_carencee_2023_2025', 'menages_pcs_cadres': 'menc_pcs_cadres_2023',
               'menages_pcs_retraites': 'menc_pcs_retraites_2023'}
    for nom, col in attendu.items():
        assert ind[nom] == col, nom
    i = lire('indicateurs').set_index('id')
    g = i.loc['DEP-33']
    assert round(g.logements_sociaux_mis_en_service, -1) == 2990 and round(g.logements_sociaux_etudiants, -2) == 5600
    assert round((g.logements_sociaux_1_piece + g.logements_sociaux_2_pieces) / g.logements_sociaux * 100) == 29
    bm = i[(i.index.str.startswith('EPCI-')) & (lire('territoires').set_index('id').nom.reindex(i.index) == 'Bordeaux Métropole')].iloc[0]
    assert bm.communes_sru_soumises == 25 and bm.communes_sru_deficitaires == 14
    r = lire('repartitions')
    c = r[(r.id == 'DEP-33') & (r.repartition == 'csp')].set_index('modalite').valeur
    parts = (c / c.sum() * 100).round()
    assert len(c) == 8 and parts['Retraités'] == 28 and parts['Cadres'] == 15 and parts['Professions intermédiaires'] == 17
    # indicateurs de la v4 renseignés au niveau EPCI (Bordeaux Métropole)
    for nom in ['autorises_maisons_3ans', 'autorises_3ans', 'foyers_rfr_20k_30k', 'foyers_rfr_detailles', 'prix_m2_appartement',
                'communes_a', 'profil_etudiant', 'menages_2_personnes', 'menages_1_personne', 'catnat_total',
                'communes_trait_de_cote', 'dpe_total']:
        assert pd.notna(bm[nom]), nom


def test_mises_en_chantier_par_type():
    """Forme des logements (restitution v4, décembre 2026) : mises en chantier 2022-2024 par type, pas les autorisations."""
    corr = lire('correspondance')
    corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    for nom, types in [('commences_maisons_3ans', ('indiv_pur', 'indiv_groupe')), ('commences_collectif_3ans', ('collectif', 'residence'))]:
        attendu = ' + '.join(f'sit_commences_{t}_{a}' for a in (2022, 2023, 2024) for t in types)
        assert corr.loc[nom, 'colonne_source'] == attendu and corr.loc[nom, 'millesime'] == '2022-2024', nom
    i = lire('indicateurs').set_index('id')
    m, c = i.commences_maisons_3ans, i.commences_collectif_3ans
    print(f'       mises en chantier 2022-2024 : France {m.FR:.0f} maisons, {c.FR:.0f} collectif ({m.FR / (m.FR + c.FR):.1%} de maisons) ; '
          f'Gironde {m["DEP-33"]:.0f} maisons, {c["DEP-33"]:.0f} collectif ({m["DEP-33"] / (m["DEP-33"] + c["DEP-33"]):.1%} de maisons)')
    assert (m.FR, c.FR) == (313168, 483087) and (m['DEP-33'], c['DEP-33']) == (10089, 13936)
    # les deux types redonnent le total des mises en chantier de chaque année, à tous les niveaux ; aucun EPCI vide
    s = lire('series')
    tot = s[(s.serie == 'commences') & s.annee.between(2022, 2024)].groupby('id').valeur.sum()
    assert ((m + c).reindex(tot.index) - tot).abs().max() < 1e-6
    assert m[i.index.str.startswith('EPCI-')].notna().all() and c[i.index.str.startswith('EPCI-')].notna().all()


def test_communes():
    """Fichier communes (carte des communes d'un EPCI, page Où) et contours docs/geo/communes.topojson."""
    import json
    co = lire('communes')
    t = lire('territoires').set_index('id')
    assert list(co.columns) == ['id', 'nom', 'id_epci', 'id_departement', 'id_region', 'menages', 'evolution_menages', 'prix_m2']
    assert co.id.is_unique and co.id.str.startswith('COM-').all()
    assert len(co) == t.loc['FR', 'nb_communes'] == 34875        # toutes les communes du COG 2026, Mayotte comprise
    assert co.id_epci.isin(set(t.index[t.niveau == 'EPCI'])).all()
    assert co.id_departement.isin(set(t.index[t.niveau == 'Département'])).all()
    b = co.set_index('id').loc['COM-33063']
    assert b.id_epci == 'EPCI-243300316' and round(b.menages, -3) == 149000 and abs(b.evolution_menages - 0.01095) < 1e-4
    assert pd.notna(b.prix_m2)
    # valeurs absentes restent vides (Mayotte : pas de ménages au recensement ; Alsace-Moselle : pas de DVF)
    assert co[co.id_departement == 'DEP-976'].menages.isna().all() and co[co.id_departement == 'DEP-67'].prix_m2.isna().all()
    # ménages de l'EPCI = somme de ses communes
    s = co.groupby('id_epci').menages.sum(min_count=1)
    i = lire('indicateurs').set_index('id').menages
    assert (s - i.reindex(s.index)).abs().max() < 1
    topo = json.loads((powerbi.RACINE / 'docs' / 'geo' / 'communes.topojson').read_text(encoding='utf-8'))
    ids = {g['properties']['id'] for g in topo['objects']['communes']['geometries']}
    assert ids == set(co.id)


def test_valeurs_absentes_restent_vides():
    i = lire('indicateurs').set_index('id')
    assert pd.isna(i.loc['DEP-67', 'prix_m2_maison'])          # DVF absent en Alsace-Moselle
    assert pd.isna(i.loc['DEP-976', 'population']) or i.loc['DEP-976', 'population'] != 0


def test_scenarios_sdes():
    """Scénarios de population du SDES (lot B, P2-002) : besoins_periode_scenarios a une ligne par territoire, période et
    scénario ; le scénario haut garde les valeurs d'avant (contrôles France) ; central et bas ont les mêmes colonnes et périodes."""
    b = lire('besoins_periode_scenarios')
    assert list(b.columns[:3]) == ['id', 'periode', 'scenario']
    assert b.groupby(['scenario', 'periode']).size().to_dict() == {(s, p): 1680 for s in ('bas', 'central', 'haut')
                                                                   for p in ('2020-2030', '2030-2040', '2040-2050')}
    assert not b.duplicated(['id', 'periode', 'scenario']).any()
    # le scénario haut redonne exactement les colonnes de la base d'origine (bes_<composante>_<décennie>)
    corr = lire('correspondance'); corr = corr[corr.fichier == 'besoins_periode_scenarios'].set_index(['nom_stable', 'element']).colonne_source
    assert corr['besoin_construction', '2030-2040 haut'] == 'bes_besoin_construction_3040'
    assert corr['besoin_construction', '2030-2040 central'] == 'bes_besoin_construction_central_3040'
    assert corr['menages', '2020-2030 bas'] == 'bes_menages_bas_2030'
    v = b.set_index(['id', 'periode', 'scenario'])
    bc = v.besoin_construction
    for p in ('2020-2030', '2030-2040', '2040-2050'):
        print(f"       besoin en construction {p} : France haut {bc['FR', p, 'haut']:.0f}, central {bc['FR', p, 'central']:.0f}, "
              f"bas {bc['FR', p, 'bas']:.0f} ; Gironde haut {bc['DEP-33', p, 'haut']:.0f}, central {bc['DEP-33', p, 'central']:.0f}, "
              f"bas {bc['DEP-33', p, 'bas']:.0f}")
    # ménages : chiffres de l'étude du SDES (scénario central 208 000 / 139 000 / 55 000 par an ; bas 2030-2040 : 92 000)
    m = v.menages
    assert (round(m['FR', '2020-2030', 'central'], -3), round(m['FR', '2030-2040', 'central'], -3), round(m['FR', '2040-2050', 'central'], -3)) == (207000, 139000, 55000)
    assert round(m['FR', '2030-2040', 'bas'], -3) == 92000 and round(m['FR', '2030-2040', 'haut'], -3) == 192000
    # ordre des scénarios et mal-logement identique dans les trois scénarios
    for p in ('2020-2030', '2030-2040', '2040-2050'):
        assert bc['FR', p, 'bas'] < bc['FR', p, 'central'] < bc['FR', p, 'haut']
    ml = v.mal_logement.unstack('scenario')
    assert ((ml.haut - ml.central).abs().max() < 0.5) and ((ml.haut - ml.bas).abs().max() < 0.5)
    # Mayotte : vide dans tous les scénarios, jamais 0
    assert b[b.id == 'DEP-976'].drop(columns=['id', 'periode', 'scenario']).isna().all().all()
    # somme des composantes = besoin en construction, dans chaque scénario
    comp = v.menages + v.fluidite + v.residences_secondaires + v.renouvellement + v.mal_logement - v.vacants_mobilises
    assert (comp - bc).abs().max() < 1


def test_besoins_periode_compatible():
    """besoins_periode garde le format publié sur main (scénario haut seul, sans colonne scenario, mêmes colonnes dans le même
    ordre, une ligne par territoire et période) et redonne exactement les lignes « haut » de besoins_periode_scenarios."""
    b, s = lire('besoins_periode'), lire('besoins_periode_scenarios')
    assert list(b.columns) == ENTETE_BESOINS_PERIODE
    assert list(s.columns) == ENTETE_BESOINS_PERIODE[:2] + ['scenario'] + ENTETE_BESOINS_PERIODE[2:]
    assert len(b) == 3 * 1680 and not b.duplicated(['id', 'periode']).any()
    assert list(b.periode.unique()) == ['2020-2030', '2030-2040', '2040-2050']
    h = s[s.scenario == 'haut'].drop(columns='scenario').reset_index(drop=True)
    pd.testing.assert_frame_equal(b, h)
    # fichiers bruts : les lignes de besoins_periode sont les lignes « haut » du fichier des scénarios, sans la colonne
    import gzip
    brut = gzip.open(P / 'besoins_periode.csv.gz', 'rt', encoding='utf-8').read().splitlines()
    brut_s = gzip.open(P / 'besoins_periode_scenarios.csv.gz', 'rt', encoding='utf-8').read().splitlines()
    haut = [';'.join(l.split(';')[:2] + l.split(';')[3:]) for l in brut_s[1:] if l.split(';')[2] == 'haut']
    assert brut[0] == ';'.join(ENTETE_BESOINS_PERIODE) and brut[1:] == haut
    # correspondance : besoins_periode comme sur main (élément = période, colonnes sans suffixe de scénario)
    corr = lire('correspondance')
    c = corr[corr.fichier == 'besoins_periode'].set_index(['nom_stable', 'element']).colonne_source
    assert len(c) == 3 * 8 and c['besoin_construction', '2030-2040'] == 'bes_besoin_construction_3040'
    assert c['vacants_mobilises', '2020-2030'] == 'bes_vacants_mobilises_2030'
    assert (corr.fichier == 'besoins_periode_scenarios').sum() == 3 * 3 * 8


def test_menages_2012_taille_age():
    """Recensement 2012 par taille et âge de la personne de référence (lot B, tableau MEN4) : mêmes tranches qu'en 2023."""
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    attendu = {'menages_debut_1_personne': 'mnoc_1pers_2012', 'menages_debut_4_personnes': 'mnoc_4pers_2012',
               'menages_debut_6_personnes_plus': 'mnoc_6pers_p_2012', 'menages_debut_taille_5_plus': 'mnoc_5pers_p_2012',
               'menages_taille_5_plus': 'mnoc_5pers_2023 + mnoc_6pers_p_2023', 'menages_debut_age_15_24': 'mnoc_age_15_24_2012',
               'menages_debut_age_80_plus': 'mnoc_age_80p_2012'}
    for nom, col in attendu.items():
        assert corr.loc[nom, 'colonne_source'] == col, nom
    assert (corr.loc[[n for n in corr.index if n.startswith('menages_debut_')], 'millesime'] == '2012').all()
    i = lire('indicateurs').set_index('id')
    tailles = ['1_personne', '2_personnes', '3_personnes', '4_personnes', 'taille_5_plus']
    ages = ['age_15_24', 'age_25_39', 'age_40_54', 'age_55_64', 'age_65_79', 'age_80_plus']
    for t in ['FR', 'DEP-33']:
        g = i.loc[t]
        print(f'       ménages 2012 -> 2023 ({t}) : ' + ', '.join(f'{n} {g["menages_debut_" + n]:.0f} -> {g["menages_" + n]:.0f}'
                                                         for n in tailles + ages))
    # les tranches de 2012 redonnent le total des ménages 2012 (menc_2012), à tous les niveaux
    for liste in (tailles, ages):
        s = i[[f'menages_debut_{n}' for n in liste]].sum(axis=1, min_count=1)
        assert (s - i.menages_debut).abs().max() < 1
    # valeurs arrondies à la décimale dans le fichier : écart toléré inférieur à 1
    assert ((i.menages_debut_5_personnes + i.menages_debut_6_personnes_plus - i.menages_debut_taille_5_plus).abs().max() < 1)
    assert round(i.loc['DEP-33', 'menages_debut']) == 668201
    # Mayotte : pas de recensement 2012 dans la base, vide et jamais 0 ; EPCI et zones d'emploi renseignés
    assert i.loc['DEP-976', [f'menages_debut_{n}' for n in tailles + ages]].isna().all()
    t = lire('territoires').set_index('id')
    epci = t.index[(t.niveau == 'EPCI') & ~t.departements.fillna('').str.contains('|DEP-976|', regex=False)]
    assert i.loc[epci, 'menages_debut_age_80_plus'].notna().all()
    assert i.loc[i.index.str.startswith('ZE-'), 'menages_debut_1_personne'].notna().sum() >= 300


def test_ecln():
    """Logements neufs vendus aux particuliers (ECLN, lot B) : quatre derniers trimestres, département et au-dessus seulement."""
    noms = {'ecln_mises_en_vente': 'mev', 'ecln_reservations': 'resa', 'ecln_encours': 'encours',
            'ecln_delai_ecoulement': 'delai', 'ecln_prix_m2_collectif': 'prix_m2_coll', 'ecln_prix_maison': 'prix_maison'}
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    for nom, k in noms.items():
        assert corr.loc[nom, 'colonne_source'] == f'ecln_{k}_2025t4_2026t3', nom
        assert corr.loc[nom, 'millesime'] == '2025-T4 à 2026-T3', nom
    i = lire('indicateurs').set_index('id')
    for t in ['FR', 'DEP-33']:
        print(f'       ECLN 2025-T4 à 2026-T3 ({t}) : ' + ', '.join(f'{n} {i.loc[t, n]:.1f}' for n in noms))
    assert round(i.loc['DEP-33', 'ecln_reservations']) == 2158 and round(i.loc['DEP-33', 'ecln_mises_en_vente']) == 2048
    assert round(i.loc['FR', 'ecln_reservations']) == 65343 and round(i.loc['REG-75', 'ecln_reservations']) == 4953
    # France = somme des départements ; délai recalculé à partir des nombres à chaque niveau, jamais une moyenne de délais
    dep = i[i.index.str.startswith('DEP-')]
    assert round(dep.ecln_reservations.sum()) == round(i.loc['FR', 'ecln_reservations'])
    d = i[i.ecln_reservations >= 100]    # valeurs arrondies à la décimale : écart négligeable au-delà de 100 réservations
    assert ((d.ecln_encours / (d.ecln_reservations / 12) - d.ecln_delai_ecoulement).abs() < 0.1).all()
    # vide (jamais 0) sous le département et dans les DOM
    sous = i.index.str.startswith('ZE-') | i.index.str.startswith('EPCI-')
    assert i.loc[sous, list(noms)].isna().all().all()
    assert i.loc[[f'DEP-{c}' for c in ('971', '972', '973', '974', '976')], list(noms)].isna().all().all()
    assert dep.ecln_reservations.notna().sum() >= 90


def test_demande_logement_social():
    """Demande de logement social (SNE, lot B) : EPCI et au-dessus ; région = somme des départements ; zones d'emploi vides."""
    noms = {'demandes_logement_social': 'sne_demandes_2025', 'attributions_logement_social': 'sne_attributions_2025'}
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    for nom, col in noms.items():
        assert corr.loc[nom, 'colonne_source'] == col and corr.loc[nom, 'millesime'] == '2025', nom
    i = lire('indicateurs').set_index('id')
    for t in ['FR', 'DEP-33', 'EPCI-243300316']:
        print(f'       demande de logement social 2025 ({t}) : ' + ', '.join(f'{n} {i.loc[t, n]:.0f}' for n in noms))
    assert round(i.loc['FR', 'demandes_logement_social']) == 2889536 and round(i.loc['FR', 'attributions_logement_social']) == 398716
    assert round(i.loc['DEP-33', 'demandes_logement_social']) == 74174 and round(i.loc['DEP-33', 'attributions_logement_social']) == 9505
    assert round(i.loc['EPCI-243300316', 'demandes_logement_social']) == 53293      # Bordeaux Métropole
    t = lire('territoires').set_index('id')
    dep = t[t.niveau == 'Département']
    for r in ['REG-75', 'REG-11']:
        s = i.loc[dep.index[dep.id_parent == r], 'demandes_logement_social'].sum()
        assert abs(s - i.loc[r, 'demandes_logement_social']) < 1, r
    assert i.loc[dep.index, 'demandes_logement_social'].notna().all()
    assert i.loc[i.index.str.startswith('ZE-'), list(noms)].isna().all().all()
    epci = i.loc[i.index.str.startswith('EPCI-'), 'demandes_logement_social']
    assert epci.notna().sum() >= 1150 and (epci.dropna() > 0).all()


def test_eptb():
    """Terrains à bâtir et maisons (EPTB 2025, lot B) : région et France ; France = moyenne pondérée qui redonne le chiffre publié."""
    noms = {'eptb_prix_terrain': 'eptb_prix_terrain_2025', 'eptb_surface_terrain': 'eptb_surface_terrain_2025',
            'eptb_prix_maison': 'eptb_prix_maison_2025'}
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    for nom, col in noms.items():
        assert corr.loc[nom, 'colonne_source'] == col and corr.loc[nom, 'millesime'] == '2025', nom
    i = lire('indicateurs').set_index('id')
    for t in ['FR', 'REG-75', 'DEP-33']:
        print(f'       EPTB 2025 ({t}) : ' + ', '.join(f'{n} {i.loc[t, n]:.0f}' for n in noms))
    assert round(i.loc['FR', 'eptb_prix_terrain'], -2) == 93400 and round(i.loc['FR', 'eptb_prix_maison'], -2) == 222100
    assert round(i.loc['FR', 'eptb_surface_terrain']) == 882
    assert round(i.loc['REG-75', 'eptb_prix_terrain']) == 82880 and round(i.loc['REG-75', 'eptb_surface_terrain']) == 1117
    # vide sous la région, et pour les régions d'outre-mer (diffusées ensemble seulement)
    sous = ~(i.index.str.startswith('REG-') | (i.index == 'FR'))
    assert i.loc[sous, list(noms)].isna().all().all()
    assert i.loc[['REG-01', 'REG-02', 'REG-03', 'REG-04', 'REG-06'], list(noms)].isna().all().all()
    assert i.loc[i.index.str.startswith('REG-'), 'eptb_prix_terrain'].notna().sum() == 13


def test_argiles():
    """Retrait-gonflement des argiles (carte 2026, lot B) : parts de surface recalculées à chaque niveau (somme / somme)."""
    noms = {'argiles_part_moyenne_forte': 'argiles_part_moyen_fort_2026', 'argiles_part_forte': 'argiles_part_fort_2026'}
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    for nom, col in noms.items():
        assert corr.loc[nom, 'colonne_source'] == col and corr.loc[nom, 'millesime'] == '2026', nom
    i = lire('indicateurs').set_index('id')
    for t in ['FR', 'DEP-33', 'EPCI-243300316']:
        print(f'       argiles 2026 ({t}) : ' + ', '.join(f'{n} {i.loc[t, n]:.1f} %' for n in noms))
    # part du département = somme des surfaces exposées / somme des surfaces de ses communes (base publiée)
    b = pd.read_parquet(powerbi.PUB / 'risques_energie.parquet', columns=['niveau', 'code', 'argiles_moyen_fort_ha', 'argiles_surface_ha'],
                        filters=[('niveau', 'in', ['Commune', 'Département'])])
    com = b[b.niveau == 'Commune'].merge(pd.read_parquet(powerbi.PUB / 'territoires.parquet', columns=['niveau', 'code', 'dep'],
                                                         filters=[('niveau', '==', 'Commune')]), on=['niveau', 'code'])
    g = com[com.dep == '33']
    assert abs(g.argiles_moyen_fort_ha.sum() / g.argiles_surface_ha.sum() * 100 - i.loc['DEP-33', 'argiles_part_moyenne_forte']) < 0.01
    v = i[list(noms)]
    assert ((v.dropna() >= 0) & (v.dropna() <= 100)).all().all()
    x = v.dropna()
    assert (x.argiles_part_forte <= x.argiles_part_moyenne_forte + 0.01).all()
    # Paris et DOM : vides, jamais 0
    assert i.loc[['DEP-75', 'DEP-971', 'DEP-972', 'DEP-973', 'DEP-974', 'DEP-976'], list(noms)].isna().all().all()
    assert i.loc[i.index.str.startswith('EPCI-'), 'argiles_part_moyenne_forte'].notna().sum() >= 1200


def test_conso_espaces():
    """Consommation d'espaces pour l'habitat (Cerema, lot B) : somme des communes ; m² par logement = rapport des deux sommes."""
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    assert corr.loc['conso_espaces_habitat_ha', 'colonne_source'] == 'conso_habitat_2011_2023'
    assert corr.loc['conso_espaces_habitat_ha', 'millesime'] == '2011-2023'
    f = corr.loc['conso_espaces_m2_par_logement']
    assert f.colonne_source.startswith('conso_habitat_m2_2012_2023 / sit_commences_2012 + ') and f.millesime == '2012-2023'
    assert f.unite == 'm² par logement commencé'
    i = lire('indicateurs').set_index('id')
    noms = ['conso_espaces_habitat_ha', 'conso_espaces_m2_par_logement']
    for t in ['FR', 'DEP-33', 'EPCI-243300316']:
        print(f'       consommation d\'espaces habitat ({t}) : ' + ', '.join(f'{n} {i.loc[t, n]:.1f}' for n in noms))
    assert abs(i.loc['FR', 'conso_espaces_habitat_ha'] - 189060.1) < 0.5 and abs(i.loc['DEP-33', 'conso_espaces_habitat_ha'] - 5676.5) < 0.5
    # rapport recalculé sur les nombres du territoire : m² 2012-2023 / logements commencés 2012-2023
    b = pd.read_parquet(powerbi.PUB / 'construction.parquet', filters=[('niveau', '==', 'Département'), ('code', '==', '33')],
                        columns=['conso_habitat_m2_2012_2023'] + [f'sit_commences_{a}' for a in range(2012, 2024)])
    attendu = b.conso_habitat_m2_2012_2023.iloc[0] / b.drop(columns='conso_habitat_m2_2012_2023').iloc[0].sum()
    assert abs(attendu - i.loc['DEP-33', 'conso_espaces_m2_par_logement']) < 0.01
    # Mayotte : pas de donnée, vide et jamais 0
    assert i.loc['DEP-976', noms].isna().all()
    t = lire('territoires').set_index('id')
    epci = t.index[(t.niveau == 'EPCI') & ~t.departements.fillna('').str.contains('|DEP-976|', regex=False)]
    assert i.loc[epci, noms].notna().all().all()


def test_ptz():
    """Prêts à taux zéro 2021 sous des noms stables (lot B) : sommes des communes publiées, vides et jamais 0 sans commune publiée."""
    noms = {'ptz_nb': 'ptz_nb_2021', 'ptz_neuf': 'ptz_neuf_2021', 'ptz_ancien': 'ptz_ancien_2021'}
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    for nom, col in noms.items():
        assert corr.loc[nom, 'colonne_source'] == col and corr.loc[nom, 'millesime'] == '2021', nom
    i = lire('indicateurs').set_index('id')
    for t in ['FR', 'DEP-33', 'EPCI-243300316']:
        print(f'       PTZ 2021 ({t}) : ' + ', '.join(f'{n} {i.loc[t, n]:.0f}' for n in noms))
    b = pd.read_parquet(powerbi.PUB / 'marche.parquet', filters=[('niveau', '==', 'France')], columns=list(noms.values()))
    for nom, col in noms.items():
        assert round(i.loc['FR', nom]) == round(b[col].iloc[0]), nom
    # neuf et ancien publiés par groupes séparés : leur somme ne dépasse pas le total publié
    v = i[list(noms)].dropna()
    assert (v.ptz_neuf <= v.ptz_nb + 1e-6).all() and (v.ptz_ancien <= v.ptz_nb + 1e-6).all()
    assert (i[list(noms)].stack() != 0).all()


def test_indicateurs_v7():
    """Indicateurs de la restitution v7 (décembre 2026) : emménagés récents par type et taille, habitants par nombre de pièces,
    arrivées dans le logement par âge, logements par zone ABC, maisons individuelles pures commencées, mises en service de
    logements sociaux sur trois ans."""
    corr = lire('correspondance'); corr = corr[corr.fichier == 'indicateurs'].set_index('nom_stable')
    pieces = ['p1', 'p2', 'p3', 'p4', 'p5p']
    attendu = {**{f'emm2_{t}{k}': f'lcar_emm2_{t}{k}_2023' for t in ('maison_', 'appart_', '') for k in pieces},
               **{f'rp_{k}': f'log_rp_pieces_{k[1:]}_2023' for k in pieces},
               **{f'rp_pers_{k}': f'lcar_pers_{k}_2023' for k in pieces},
               **{f'mob_{a}': f'migd_autre_log_{a}_2023' for a in ('15_24', '25_39', '40_54', '55_64', '65_79', '80p')},
               **{f'logements_zone_{z}': f'abc_logements_{z}_2026' for z in ('abis', 'a', 'b1', 'b2', 'c')},
               'commences_indiv_pur_3ans': ' + '.join(f'sit_commences_indiv_pur_{a}' for a in (2022, 2023, 2024)),
               'logements_sociaux_mis_en_service_3ans': 'rpls_mises_service_moy_2022_2024'}
    for nom, col in attendu.items():
        assert corr.loc[nom, 'colonne_source'] == col, nom
        assert corr.loc[nom, 'definition'], nom
    i = lire('indicateurs').set_index('id')
    emm = {t: i[[f'emm2_{t}{k}' for k in pieces]] for t in ('maison_', 'appart_', '')}
    for t in ['FR', 'DEP-33']:
        g = i.loc[t]
        m3 = sum(g[f'emm2_maison_{k}'] for k in pieces[2:]); a3 = sum(g[f'emm2_{k}'] for k in pieces[2:])
        print(f'       emménagés depuis moins de 2 ans ({t}) : ' + ', '.join(f'{k} {g["emm2_" + k]:.0f} (maisons {g["emm2_maison_" + k]:.0f}, '
              f'appartements {g["emm2_appart_" + k]:.0f})' for k in pieces) + f' ; part des maisons en 3 pièces ou plus {m3 / a3:.1%}')
        print(f'       personnes par logement ({t}) : ' + ', '.join(f'{k} {g["rp_pers_" + k] / g["rp_" + k]:.2f}' for k in pieces)
              + ' ; arrivés dans leur logement en un an : ' + ', '.join(f'{a} {g["mob_" + a]:.0f}' for a in ('15_24', '25_39', '40_54', '55_64', '65_79', '80p')))
        print(f'       logements par zone ABC ({t}) : ' + ', '.join(f'{z} {g["logements_zone_" + z]:.0f}' for z in ('abis', 'a', 'b1', 'b2', 'c'))
              + f' ; individuel pur commencé 2022-2024 {g.commences_indiv_pur_3ans:.0f} ; logements sociaux mis en service par an 2022-2024 '
              f'{g.logements_sociaux_mis_en_service_3ans:.1f}')
    # maisons + appartements <= tous types (autres logements en plus), à tous les niveaux (valeurs arrondies au dixième)
    for k in pieces:
        x = i[[f'emm2_maison_{k}', f'emm2_appart_{k}', f'emm2_{k}']].dropna()
        assert len(x) >= 1670 and ((x.iloc[:, 0] + x.iloc[:, 1]) <= x.iloc[:, 2] + 0.5).all(), k
    # tous types par pièces : leur somme redonne les emménagés depuis moins de 2 ans du dossier complet (écart d'arrondi)
    b = pd.read_parquet(powerbi.PUB / 'logement.parquet', filters=[('niveau', '==', 'France')], columns=['log_rp_emm_lt2_2023', 'log_2023'])
    assert abs(emm[''].loc['FR'].sum() / b.log_rp_emm_lt2_2023.iloc[0] - 1) < 1e-4
    # habitants : un peu moins que la population des ménages (ménages de 6 personnes ou plus comptés pour 6) ; écart plus fort là
    # où les grands ménages sont fréquents (Guyane : jusqu'à 15 %) ; tableaux différents, d'où une légère marge au-dessus de 1
    pers = i[[f'rp_pers_{k}' for k in pieces]].sum(axis=1, min_count=1)
    r = (pers / i.population_menages).dropna()
    assert ((r <= 1.005) & (r > 0.8)).all() and abs(r['FR'] - 0.9964) < 0.001
    moy = i.loc['FR', [f'rp_pers_{k}' for k in pieces]].values / i.loc['FR', [f'rp_{k}' for k in pieces]].values
    assert (np.diff(moy) > 0).all() and 1.1 < moy[0] < 1.2
    # logements par zone : la somme des zones redonne les logements du recensement (Mayotte : vide, jamais 0)
    z = i[[f'logements_zone_{x}' for x in ('abis', 'a', 'b1', 'b2', 'c')]].sum(axis=1, min_count=1)
    ok = i.logements.notna() & z.notna()
    assert ((z[ok] - i.logements[ok]).abs() <= 1).all() and abs(z['FR'] - b.log_2023.iloc[0]) < 1
    assert i.loc['DEP-976', [f'logements_zone_{x}' for x in ('abis', 'a', 'b1', 'b2', 'c')]].isna().all()
    assert i.loc['DEP-976', ['emm2_p1', 'rp_pers_p1', 'mob_15_24']].isna().all()
    # arrivés dans leur logement en un an, 15-24 ans = autre logement de la même commune + autre commune (dossier complet)
    m = pd.read_parquet(powerbi.PUB / 'population.parquet', filters=[('niveau', '==', 'France')],
                        columns=['migr_age_15_24_ante_meme_com_2023', 'migr_age_15_24_ante_autre_com_2023']).iloc[0].sum()
    assert abs(m - i.loc['FR', 'mob_15_24']) < 1
    # individuel pur <= maisons (individuel pur + groupé) ; mises en service : moyenne des trois années
    assert (i.commences_indiv_pur_3ans.dropna() <= i.commences_maisons_3ans.reindex(i.commences_indiv_pur_3ans.dropna().index) + 1e-6).all()
    c = pd.read_parquet(powerbi.PUB / 'logement.parquet', filters=[('niveau', '==', 'Département'), ('code', '==', '33')],
                        columns=['rpls_mises_service_en_2022', 'rpls_mises_service_en_2023', 'rpls_mises_service_2025'])
    assert abs(c.iloc[0].sum() / 3 - i.loc['DEP-33', 'logements_sociaux_mis_en_service_3ans']) < 0.1
    # renseignés pour tous les EPCI hors Mayotte
    t = lire('territoires').set_index('id')
    epci = t.index[(t.niveau == 'EPCI') & ~t.departements.fillna('').str.contains('|DEP-976|', regex=False)]
    assert i.loc[epci, list(attendu)].notna().all().all()


def test_commences_estimes():
    """Rythme actuel (restitution v7) : série commences_estimes = mises en chantier annuelles de la série départementale estimée du
    SDES, réparties sous le département comme la construction actuelle ; sa moyenne 2023-2025 redonne construction_actuelle."""
    s = lire('series')
    e = s[s.serie == 'commences_estimes'].pivot(index='id', columns='annee', values='valeur')
    assert list(e.columns) == list(range(2012, 2026))
    g = e.loc['DEP-33']
    print('       mises en chantier estimées, Gironde : ' + ', '.join(f'{a} {v:.0f}' for a, v in g.items())
          + f' ; France 2023-2025 : ' + ', '.join(f'{a} {e.loc["FR", a]:.0f}' for a in (2023, 2024, 2025)))
    i = lire('indicateurs').set_index('id')
    moy = e[[2023, 2024, 2025]].mean(axis=1)
    ca = i.construction_actuelle.reindex(moy.index)
    assert round(moy['DEP-33'], -1) == 8720 and round(moy['FR'], -2) == CONTROLE['construction_actuelle']
    assert ((moy - ca).dropna().abs() < 0.2).all() and ca.notna().sum() >= len(moy) - 5
    # France = somme des départements (sans Mayotte, absente de la série estimée : aucune ligne, jamais 0)
    dep = e[e.index.str.startswith('DEP-')]
    assert 'DEP-976' not in e.index and len(dep) == 100
    assert ((dep.sum() - e.loc['FR']).abs() < 1).all()
    t = lire('territoires').set_index('id')
    epci = t.index[(t.niveau == 'EPCI') & ~t.departements.fillna('').str.contains('|DEP-976|', regex=False)]
    assert e.reindex(epci)[2025].notna().all()
    # la série brute des communes (commences) ne change pas
    c = s[s.serie == 'commences']
    assert sorted(c.annee.unique()) == list(range(2012, 2025))


def test_garde_fou_colonne_absente():
    ancien = list(powerbi.INDICATEURS)
    powerbi.INDICATEURS.append(('colonne_inventee', 'menc_2099', 'menages', '2099', 'Test'))
    try:
        powerbi.construire()
        assert False, 'le garde-fou aurait dû arrêter le programme'
    except powerbi.ErreurPowerBI as e:
        assert 'menc_2099' in str(e)
    finally:
        powerbi.INDICATEURS[:] = ancien


if __name__ == '__main__':
    ok = 0
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith('test_') and callable(f)]
    for n, f in tests:
        try:
            f(); ok += 1; print('ok    ', n)
        except AssertionError as e:
            print('ÉCHEC ', n, e)
        except Exception as e:
            print('ERREUR', n, type(e).__name__, e)
    print(f'{ok}/{len(tests)} tests réussis')
    sys.exit(0 if ok == len(tests) else 1)
