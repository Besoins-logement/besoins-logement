# -*- coding: utf-8 -*-
"""Marché du logement neuf vendu aux particuliers (enquête ECLN du SDES) : mises en vente, réservations, encours, délai
d'écoulement et prix sur les quatre derniers trimestres publiés, par département (seul niveau diffusé), regroupés par région
et pour la France métropolitaine (l'enquête ne couvre pas les DOM).

Les communes, zones d'emploi, EPCI et territoires d'industrie restent vides : la source n'existe pas sous le département et
un département ne se découpe pas en EPCI ou en zones d'emploi. Calculs, à chaque niveau, à partir des nombres :
- mises en vente et réservations : somme des quatre trimestres (soit une année) ;
- encours : moyenne des quatre fins de trimestre (somme des départements pour une région ou la France) ;
- délai d'écoulement (mois) = encours moyen / (réservations des quatre trimestres / 12), jamais une moyenne de délais ;
- prix moyen au m² des appartements (collectif) et prix moyen d'une maison (individuel) : moyennes des prix trimestriels
  publiés pondérées par les réservations du même type (les trimestres sans réservation ne comptent pas).
Le millésime DiDo est fixé (MILLESIME) : à une nouvelle édition, le changer ici ; les noms de colonnes portent les
trimestres utilisés (garde-fous de run_all.py et de powerbi.py). Garde-fou : colonne ou type de logement absent -> erreur."""
import time, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
import geo

RID = '95e4190c-4d70-403f-9537-5b71fd005b1c'
MILLESIME = '2026-11'
URL = (f'https://data.statistiques.developpement-durable.gouv.fr/dido/api/v1/datafiles/{RID}/csv?millesime={MILLESIME}'
       '&withColumnName=true&withColumnDescription=false&withColumnUnit=false')
SOURCE = {'ref': 'P2-008',
          'nom': 'Enquête sur la commercialisation des logements neufs (ECLN) : ventes aux particuliers, données trimestrielles brutes par département',
          'producteur': 'SDES',
          'url': 'https://www.data.gouv.fr/datasets/donnees-departementales-sur-la-commercialisation-des-logements-neufs',
          'telechargement': URL,
          'millesime': f'Millésime DiDo {MILLESIME} (données jusqu\'au 3e trimestre 2026)',
          'licence': 'Licence ouverte 2.0'}
COLONNES = ['TRIMESTRE', 'DEP_CODE', 'TYPE_LGT', 'MEV', 'RESA', 'STOCK', 'PRIX_M2', 'PRIX_MOY_IND']
TYPES = ['Tous logements', 'Collectif', 'Individuel']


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


def indicateurs_niveau(x, cle):
    """Indicateurs ECLN agrégés selon la clé `cle` (département, région ou France) à partir des lignes trimestrielles x."""
    tous, coll, ind = (x[x.TYPE_LGT == t] for t in TYPES)
    g = lambda d: d.groupby(cle)
    mev, resa = g(tous).MEV.sum(), g(tous).RESA.sum()
    encours = g(tous).STOCK.sum() / 4                       # quatre fins de trimestre par département
    def prix(d, col):
        w = d.RESA.where(d[col].notna() & (d.RESA > 0))
        num = (d[col] * w).groupby(d[cle]).sum(min_count=1)
        den = w.groupby(d[cle]).sum(min_count=1)
        return num / den.where(den > 0)
    out = pd.DataFrame({'mev': mev, 'resa': resa, 'encours': encours})
    out['delai'] = out.encours / (out.resa / 12).where(out.resa > 0)
    out['prix_m2_coll'] = prix(coll, 'PRIX_M2')
    out['prix_maison'] = prix(ind, 'PRIX_MOY_IND')
    return out


def charger(cache: Path) -> list:
    f = _get(URL, Path(cache) / 'ecln' / f'ecln_departements_{MILLESIME}.csv')
    d = pd.read_csv(f, sep=';', dtype={'DEP_CODE': str, 'TRIMESTRE': str})
    manque = [c for c in COLONNES if c not in d.columns]
    if manque or set(TYPES) - set(d.TYPE_LGT.unique()):
        raise RuntimeError(f'ECLN : colonne(s) {manque} ou type(s) de logement {set(TYPES) - set(d.TYPE_LGT.unique())} absents')
    trims = sorted(d.TRIMESTRE.dropna().unique())[-4:]
    x = d[d.TRIMESTRE.isin(trims)].copy()
    for c in ['MEV', 'RESA', 'STOCK', 'PRIX_M2', 'PRIX_MOY_IND']:
        x[c] = pd.to_numeric(x[c], errors='coerce')
    # un département doit avoir ses quatre trimestres (sinon les sommes seraient fausses)
    n = x[x.TYPE_LGT == 'Tous logements'].groupby('DEP_CODE').TRIMESTRE.nunique()
    if (n < 4).any():
        raise RuntimeError(f'ECLN : trimestres manquants pour {list(n[n < 4].index)}')
    dep_reg = geo.referentiel().drop_duplicates('DEP').set_index('DEP').REG
    inconnus = sorted(set(x.DEP_CODE) - set(dep_reg.index))
    if inconnus:
        raise RuntimeError(f'ECLN : départements inconnus {inconnus}')
    x['REG'] = x.DEP_CODE.map(dep_reg); x['FR'] = 'FR'
    periode = f'{trims[0]} à {trims[-1]}'
    suf = f"{trims[0].replace('-', '').lower()}_{trims[-1].replace('-', '').lower()}"    # 2025t4_2026t3
    noms = {'mev': f'ecln_mev_{suf}', 'resa': f'ecln_resa_{suf}', 'encours': f'ecln_encours_{suf}', 'delai': f'ecln_delai_{suf}',
            'prix_m2_coll': f'ecln_prix_m2_coll_{suf}', 'prix_maison': f'ecln_prix_maison_{suf}'}
    publies = {}
    for niv, cle in [('DEP', 'DEP_CODE'), ('REG', 'REG'), ('FRANCE', 'FR')]:
        t = indicateurs_niveau(x, cle).rename(columns=noms)
        publies[niv] = t.rename_axis('CODE').reset_index()
    # aucune valeur à la commune : la source n'existe qu'au département
    data = pd.DataFrame({'CODGEO': geo.referentiel().CODGEO.to_numpy()})
    for c in noms.values():
        data[c] = np.nan
    S = (f" Trimestres {periode}. Département, région et France métropolitaine seulement (pas de donnée pour les DOM, les zones "
         f"d'emploi, les EPCI et les communes). Source : SDES, enquête sur la commercialisation des logements neufs (ECLN), "
         f"programmes de 5 logements ou plus vendus aux particuliers.")
    defs = [
        ('mev', f'Logements neufs mis en vente ({periode})', 'logements',
         'Logements neufs mis en vente aux particuliers, somme des quatre trimestres (une année).'),
        ('resa', f'Logements neufs réservés ({periode})', 'logements',
         'Logements neufs réservés à la vente par des particuliers, somme des quatre trimestres (une année).'),
        ('encours', f'Encours de logements neufs à vendre ({periode})', 'logements',
         'Logements neufs disponibles à la vente en fin de trimestre, moyenne des quatre trimestres.'),
        ('delai', f'Délai d\'écoulement de l\'encours ({periode})', 'mois',
         'Nombre de mois pour vendre l\'encours au rythme des réservations de l\'année : encours moyen / (réservations des '
         'quatre trimestres / 12), recalculé à chaque niveau à partir des nombres.'),
        ('prix_m2_coll', f'Prix moyen au m² d\'un appartement neuf ({periode})', 'euros TTC par m²',
         'Prix moyen TTC au m² des logements collectifs neufs réservés, moyenne des prix trimestriels pondérée par les '
         'réservations de logements collectifs.'),
        ('prix_maison', f'Prix moyen d\'une maison neuve ({periode})', 'euros TTC par maison',
         'Prix moyen TTC des maisons (logements individuels) neuves réservées, moyenne des prix trimestriels pondérée par les '
         'réservations de maisons.'),
    ]
    inds = [{'col': noms[k], 'libelle': lib, 'unite': u, 'definition': defi + S, 'agregation': 'non_additif', 'annee': periode}
            for k, lib, u, defi in defs]
    return [{'theme': 'marche', 'data': data, 'indicateurs': inds, 'publies': publies}]
