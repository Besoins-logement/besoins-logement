# -*- coding: utf-8 -*-
"""Consommation d'espaces naturels, agricoles et forestiers (ENAF) pour l'habitat, par commune (Cerema, fichiers fonciers,
portail national de l'artificialisation, fichier communal publié sur data.gouv.fr).

Le fichier donne, pour chaque commune, chaque année (date_mesure au 1er janvier de l'année N : consommation de l'année N,
du 1er janvier N au 1er janvier N+1) et chaque destination (habitat, activité, mixte, route, fer, inconnu), la surface
consommée en hectares. Seule la destination « Habitat » est reprise (la destination « Mixte », habitat et activité, n'est pas
ajoutée). Deux cumuls, additifs (somme des communes à chaque niveau) :
- conso_habitat_<a>_<b> : hectares consommés pour l'habitat de l'année a à l'année b (a = 2011, b = dernière année publiée) ;
- conso_habitat_m2_<c>_<b> : la même consommation en m², sur les années où la base a aussi les logements commencés (Sitadel,
  à partir de 2012) : powerbi.py en tire les m² consommés par logement commencé, recalculés à chaque niveau (somme / somme).
Communes ramenées au COG 2026 (fusions additionnées). Garde-fou : colonne absente ou destination Habitat absente -> erreur."""
import time, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
import geo

URL = ('https://static.data.gouv.fr/resources/consommation-despaces-naturels-agricoles-et-forestiers/20261126-125748/'
       'consommation-d-espaces-naturels-agricoles-et-forestiers-commune.csv')
SOURCE = {'ref': 'P2-005',
          'nom': "Consommation d'espaces naturels, agricoles et forestiers par commune (fichiers fonciers)",
          'producteur': 'Cerema, portail national de l\'artificialisation',
          'url': 'https://www.data.gouv.fr/datasets/consommation-despaces-naturels-agricoles-et-forestiers',
          'telechargement': URL,
          'millesime': 'fichier du 26 novembre 2026 (consommation des années 2009 à 2023)',
          'licence': 'Licence ouverte 2.0'}
COLONNES = ['date_mesure', 'geocode_commune', 'secteur_enaf', 'valeur']
DEBUT = 2011           # début du cumul en hectares (période de référence de la loi Climat et résilience)
DEBUT_SITADEL = 2012   # première année des logements commencés dans la base (module sitadel)


def _get(url, dst):
    dst = Path(dst)
    if dst.exists(): return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + '.part')
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=900) as r, open(tmp, 'wb') as f:
                while True:
                    bloc = r.read(1 << 20)
                    if not bloc: break
                    f.write(bloc)
            tmp.replace(dst); return dst
        except Exception:
            if k == 4: raise
            time.sleep(10 * (k + 1))


def charger(cache: Path) -> list:
    f = _get(URL, Path(cache) / 'conso_espaces' / 'conso_enaf_communes_20261126.csv')
    entete = pd.read_csv(f, nrows=0).columns
    manque = [c for c in COLONNES if c not in entete]
    if manque:
        raise RuntimeError(f'Consommation d\'espaces : colonne(s) {manque} absente(s)')
    d = pd.read_csv(f, usecols=COLONNES, dtype={'geocode_commune': str, 'secteur_enaf': str, 'date_mesure': str})
    if 'Habitat' not in set(d.secteur_enaf.unique()):
        raise RuntimeError('Consommation d\'espaces : destination « Habitat » absente')
    d = d[d.secteur_enaf == 'Habitat']
    d['annee'] = d.date_mesure.str[:4].astype(int)
    d['valeur'] = pd.to_numeric(d.valeur, errors='coerce')
    fin = int(d.annee.max())
    if fin < DEBUT_SITADEL or d.annee.min() > DEBUT:
        raise RuntimeError(f'Consommation d\'espaces : années inattendues ({d.annee.min()}-{fin})')
    # une commune doit avoir toutes les années de la période (sinon le cumul serait faux)
    n = d[d.annee >= DEBUT].groupby('geocode_commune').annee.nunique()
    if (n < fin - DEBUT + 1).any():
        raise RuntimeError(f'Consommation d\'espaces : années manquantes pour {list(n[n < fin - DEBUT + 1].index[:10])}')
    d['CODGEO'] = geo.vers_cog2026(d.geocode_commune).values
    d = d.dropna(subset=['CODGEO'])
    ha = f'conso_habitat_{DEBUT}_{fin}'
    m2 = f'conso_habitat_m2_{DEBUT_SITADEL}_{fin}'
    t = pd.DataFrame({
        ha: d[d.annee >= DEBUT].groupby('CODGEO').valeur.sum(min_count=1),
        m2: d[d.annee >= DEBUT_SITADEL].groupby('CODGEO').valeur.sum(min_count=1) * 10000})
    data = pd.DataFrame({'CODGEO': geo.referentiel().CODGEO.to_numpy()}).merge(t, left_on='CODGEO', right_index=True, how='left')
    S = (" Destination « Habitat » seulement (la destination « Mixte », habitat et activité, n'est pas comptée). Source : Cerema, "
         "fichiers fonciers (portail national de l'artificialisation). Commune absente du fichier (Mayotte, îles de Sein et "
         "Molène, communes rétablies depuis la géographie du fichier) : vide.")
    inds = [
        {'col': ha, 'libelle': f'Espaces naturels, agricoles et forestiers consommés pour l\'habitat, {DEBUT}-{fin}', 'unite': 'hectares',
         'definition': f'Surface d\'espaces naturels, agricoles et forestiers consommée pour l\'habitat, cumul des années {DEBUT} '
                       f'à {fin} (du 1er janvier {DEBUT} au 1er janvier {fin + 1}).' + S,
         'agregation': 'somme', 'annee': f'{DEBUT}-{fin}'},
        {'col': m2, 'libelle': f'Espaces consommés pour l\'habitat, {DEBUT_SITADEL}-{fin} (m²)', 'unite': 'm²',
         'definition': f'Même consommation pour l\'habitat, en m², cumul des années {DEBUT_SITADEL} à {fin} : années où la base '
                       f'compte aussi les logements commencés (Sitadel), pour calculer les m² consommés par logement commencé '
                       f'(somme des m² / somme des logements commencés {DEBUT_SITADEL}-{fin}, à chaque niveau).' + S,
         'agregation': 'somme', 'annee': f'{DEBUT_SITADEL}-{fin}'},
    ]
    return [{'theme': 'construction', 'data': data, 'indicateurs': inds}]
