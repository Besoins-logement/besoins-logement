# -*- coding: utf-8 -*-
"""Demande de logement social (système national d'enregistrement, SNE) : demandes en cours en fin d'année et attributions de
l'année, par EPCI et par département, regroupées par région et pour la France.

Le portail statistique du SNE ne diffuse pas de fichier national : le tableau pipeline/donnees/demande_logement_social.csv
est produit à la main, une fois par an, par python pipeline/sne.py (27 archives régionales, rapport « Évolution du stock des
demandes par EPCI », toutes demandes, mutations comprises). Ce module ne télécharge rien.

Règles :
- département : ligne du département dans le rapport ; région : somme de ses départements ; France : ligne France du rapport
  (égale à la somme des départements, vérifiée) ;
- EPCI : somme de ses parties par département (un EPCI à cheval sur deux départements a deux lignes ; les établissements
  publics territoriaux du Grand Paris sont additionnés sous la Métropole du Grand Paris). L'EPCI reste vide s'il lui manque
  une partie (département où il a des communes sans ligne dans le rapport), si une partie est secrète (cellule vide) ou si
  son nom n'a pas été retrouvé (EPCI fusionné ou renommé depuis) : jamais 0 ;
- communes et zones d'emploi : vides (le rapport utilisé ne descend pas à la commune ; une zone d'emploi ne se reconstitue
  pas à partir des EPCI).
La demande est localisée dans la commune demandée en premier choix ; les attributions sont les radiations pour attribution
d'un logement social pendant l'année. Garde-fou : colonne absente, département inconnu ou total France différent de la somme
des départements -> erreur."""
import re
from pathlib import Path
import numpy as np, pandas as pd
import geo

FICHIER = Path(__file__).resolve().parents[1] / 'donnees' / 'demande_logement_social.csv'
SOURCE = {'ref': 'P2-108, E6-47',
          'nom': "Demande de logement social : évolution du stock des demandes par EPCI (système national d'enregistrement)",
          'producteur': 'Ministère chargé du logement et GIP SNE',
          'url': 'https://www.data.logement.gouv.fr/statistiques/',
          'telechargement': 'collecte à la main par pipeline/sne.py (pipeline/donnees/demande_logement_social.csv)',
          'millesime': 'année 2025 (données du 27 mars 2026)',
          'licence': 'non précisée (portail public, sans compte)'}
COLONNES = ['niveau', 'code', 'dep', 'periode', 'donnees_du', 'demandes_fin', 'attributions']
MESURES = {'demandes_fin': 'demandes', 'attributions': 'attributions'}


def somme_stricte(x, cle):
    """Somme par clé qui reste vide dès qu'une valeur est vide (secret statistique)."""
    return x.groupby(cle)[list(MESURES)].agg(lambda s: s.sum() if s.notna().all() else np.nan)


def charger(cache: Path) -> list:
    d = pd.read_csv(FICHIER, dtype={'code': str, 'dep': str})
    manque = [c for c in COLONNES if c not in d.columns]
    if manque:
        raise RuntimeError(f'SNE : colonne(s) {manque} absente(s) de {FICHIER.name} (relancer pipeline/sne.py)')
    periodes = d.periode.dropna().unique()
    annee = re.findall(r'\d{4}', periodes[0]) if len(periodes) == 1 else []
    if len(annee) != 2 or annee[0] != annee[1]:
        raise RuntimeError(f'SNE : période inattendue {list(periodes)} (une année civile attendue)')
    annee = annee[0]
    ref = geo.referentiel()
    dep_reg = ref.drop_duplicates('DEP').set_index('DEP').REG
    dep = d[d.niveau == 'DEP'].set_index('code')[list(MESURES)]
    inconnus = sorted(set(dep.index) - set(dep_reg.index))
    if inconnus or dep.index.duplicated().any():
        raise RuntimeError(f'SNE : départements inconnus ou en double {inconnus}')
    fr = d[d.niveau == 'FRANCE'][list(MESURES)]
    if len(fr) != 1 or abs(fr.demandes_fin.iloc[0] - dep.demandes_fin.sum()) > 0.5:
        raise RuntimeError('SNE : le total France ne correspond pas à la somme des départements')
    reg = somme_stricte(dep.assign(REG=dep.index.map(dep_reg)), 'REG')
    # EPCI : publié seulement si toutes ses parties départementales sont présentes
    e = d[(d.niveau == 'EPCI') & d.code.notna()]
    epci = somme_stricte(e, 'code')
    parties = ref[ref.EPCI.notna()].groupby('EPCI').DEP.agg(set)
    presentes = e.groupby('code').dep.agg(set)
    complets = [k for k in epci.index if k in parties.index and parties[k] <= presentes[k]]
    epci = epci.loc[complets]
    noms = {k: f'sne_{v}_{annee}' for k, v in MESURES.items()}
    publies = {}
    for niv, t in [('DEP', dep), ('REG', reg), ('EPCI', epci), ('FRANCE', fr.set_axis(['FR']))]:
        publies[niv] = t.rename(columns=noms).rename_axis('CODE').reset_index()
    data = pd.DataFrame({'CODGEO': ref.CODGEO.to_numpy()})
    for c in noms.values():
        data[c] = np.nan
    S = (f" Année {annee} (données du {d.donnees_du.dropna().iloc[0]}). EPCI, département, région et France ; vide pour les "
         "communes et les zones d'emploi, et pour un EPCI dont une partie manque ou est secrète. Source : système national "
         "d'enregistrement de la demande de logement social (SNE), rapport « Évolution du stock des demandes par EPCI », "
         "toutes demandes, mutations comprises.")
    inds = [
        {'col': noms['demandes_fin'], 'libelle': f'Demandes de logement social en cours au 31 décembre {annee}', 'unite': 'demandes',
         'definition': "Demandes de logement social actives en fin d'année, localisées dans la commune demandée en premier choix "
                       "(mutations de locataires du parc social comprises)." + S,
         'agregation': 'non_additif', 'annee': annee},
        {'col': noms['attributions'], 'libelle': f'Attributions de logements sociaux en {annee}', 'unite': 'attributions',
         'definition': "Demandes radiées pendant l'année pour attribution d'un logement social (demandes satisfaites), "
                       "mutations comprises." + S,
         'agregation': 'non_additif', 'annee': annee},
    ]
    return [{'theme': 'logement', 'data': data, 'indicateurs': inds, 'publies': publies}]
