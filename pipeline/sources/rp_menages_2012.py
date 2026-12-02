# -*- coding: utf-8 -*-
"""Ménages en 2012 par taille et par âge de la personne de référence (recensement 2012, Insee, tableau détaillé MEN4),
pour comparer avec 2023 : accroissement des ménages 2012-2023 par taille et par âge.

Fichier : base des tableaux détaillés « Ménages et familles en 2012 », tableau MEN4 « Ménages par taille du ménage, sexe et
âge de la personne de référence », format texte (communes et arrondissements municipaux, géographie au 1er janvier 2014,
France hors Mayotte). Les arrondissements de Paris, Lyon et Marseille (NIVGEO = ARM) sont écartés : les villes entières sont
déjà dans les lignes des communes (NIVGEO = COM). Codes ramenés aux communes 2026 par geo.vers_cog2026, effectifs additionnés.
Les tranches d'âge reprennent celles de la répartition « âge de la personne de référence » de 2023 (moins de 25 ans, 25-39,
40-54, 55-64, 65-79, 80 ans ou plus). Mayotte : vide (pas de recensement 2012 dans cette base).
Garde-fou : colonne ou modalité attendue absente du fichier -> erreur."""
import time, urllib.request, zipfile
from pathlib import Path
import pandas as pd
import geo

URL = 'https://www.insee.fr/fr/statistiques/fichier/2046630/BTT_TD_MEN4_2012.zip'
SOURCE = {'ref': 'B2-rp2012',
          'nom': 'Recensement de la population 2012 : ménages par taille, sexe et âge de la personne de référence (tableau détaillé MEN4)',
          'producteur': 'Insee',
          'url': 'https://www.insee.fr/fr/statistiques/2046630?sommaire=2117715',
          'telechargement': URL,
          'millesime': 'Recensement 2012 (enquêtes 2010 à 2014), géographie au 1er janvier 2014, publié le 25 juin 2015',
          'licence': 'Licence ouverte 2.0'}
COLONNES = ['NIVGEO', 'CODGEO', 'AGEQ20_80', 'NPERC', 'NB']
TAILLES = {'1': ('1pers', "d'une personne"), '2': ('2pers', 'de 2 personnes'), '3': ('3pers', 'de 3 personnes'),
           '4': ('4pers', 'de 4 personnes'), '5': ('5pers', 'de 5 personnes'), '6': ('6pers_p', 'de 6 personnes ou plus')}
# tranches d'âge quinquennales du fichier (âge révolu au 1er janvier, début de tranche) -> tranches de la base
AGES = {'15_24': (['000', '020'], 'moins de 25 ans'), '25_39': (['025', '030', '035'], 'de 25 à 39 ans'),
        '40_54': (['040', '045', '050'], 'de 40 à 54 ans'), '55_64': (['055', '060'], 'de 55 à 64 ans'),
        '65_79': (['065', '070', '075'], 'de 65 à 79 ans'), '80p': (['080'], '80 ans ou plus')}
NOTE = (" Recensement de la population 2012, tableau détaillé MEN4 (Insee), communes ramenées à la géographie 2026. "
        "Un ménage regroupe les occupants d'une résidence principale.")


def _get(url, dst):
    dst = Path(dst)
    if dst.exists(): return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + '.part')
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=900) as r:
                tmp.write_bytes(r.read())
            tmp.replace(dst); return dst
        except Exception:
            if k == 4: raise
            time.sleep(10 * (k + 1))


def charger(cache: Path) -> list:
    z = _get(URL, Path(cache) / 'insee_rp2012' / 'BTT_TD_MEN4_2012.zip')
    with zipfile.ZipFile(z) as zf:
        n = [i for i in zf.namelist() if i.lower().endswith('.txt')][0]
        entete = zf.open(n).readline().decode('latin-1').strip().split(';')
        manque = [c for c in COLONNES if c not in entete]
        if manque:
            raise RuntimeError(f'MEN4 2012 : colonne(s) absente(s) {manque}')
        d = pd.read_csv(zf.open(n), sep=';', dtype=str, encoding='latin-1', usecols=COLONNES)
    inconnus = (set(sum((a for a, _ in AGES.values()), [])) ^ set(d.AGEQ20_80.unique())) | (set(TAILLES) ^ set(d.NPERC.unique()))
    if inconnus:
        raise RuntimeError(f'MEN4 2012 : modalités inattendues ou absentes {sorted(inconnus)}')
    d = d[d.NIVGEO == 'COM']                                   # arrondissements écartés (double compte)
    d['NB'] = pd.to_numeric(d.NB.str.replace(',', '.'), errors='raise')
    d['CODGEO'] = geo.vers_cog2026(d.CODGEO).values
    if d.CODGEO.isna().any():
        raise RuntimeError(f'MEN4 2012 : {int(d.CODGEO.isna().sum())} lignes de communes sans code 2026')
    out = pd.DataFrame({'CODGEO': geo.referentiel().CODGEO.to_numpy()})
    inds = []
    taille = d.pivot_table(index='CODGEO', columns='NPERC', values='NB', aggfunc='sum')
    for k, (nom, lib) in TAILLES.items():
        out[f'mnoc_{nom}_2012'] = out.CODGEO.map(taille[k])
        inds.append({'col': f'mnoc_{nom}_2012', 'libelle': f'Ménages {lib} (2012)', 'unite': 'ménages', 'agregation': 'somme',
                     'annee': '2012', 'definition': f'Nombre de ménages {lib}.' + NOTE})
    out['mnoc_5pers_p_2012'] = out.mnoc_5pers_2012 + out.mnoc_6pers_p_2012
    inds.append({'col': 'mnoc_5pers_p_2012', 'libelle': 'Ménages de 5 personnes ou plus (2012)', 'unite': 'ménages',
                 'agregation': 'somme', 'annee': '2012', 'definition': 'Nombre de ménages de 5 personnes ou plus.' + NOTE})
    age = d.pivot_table(index='CODGEO', columns='AGEQ20_80', values='NB', aggfunc='sum')
    for k, (tranches, lib) in AGES.items():
        out[f'mnoc_age_{k}_2012'] = out.CODGEO.map(age[tranches].sum(axis=1, min_count=1))
        inds.append({'col': f'mnoc_age_{k}_2012', 'libelle': f'Ménages dont la personne de référence a {lib} (2012)',
                     'unite': 'ménages', 'agregation': 'somme', 'annee': '2012',
                     'definition': f'Nombre de ménages dont la personne de référence a {lib} au 1er janvier.' + NOTE})
    return [{'theme': 'menages', 'data': out, 'indicateurs': inds}]
