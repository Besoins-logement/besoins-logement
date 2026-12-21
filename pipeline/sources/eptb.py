# -*- coding: utf-8 -*-
"""Prix des terrains à bâtir et des maisons individuelles (enquête EPTB du SDES) : prix moyen et surface moyenne du terrain
acheté, prix moyen de la maison, dernière année publiée, par région et pour la France.

Source : jeu DiDo « Données détaillées du prix des terrains et du bâti » (fichiers 1 et 3, par région). Les DROM n'y sont
diffusés qu'ensemble (« région fictive » XX) : ils comptent dans la France mais n'ont pas de valeur par région.
Départements, zones d'emploi, EPCI et communes : vides (les données départementales n'existent que dans les publications
régionales des DREAL, sans fichier national ; elles ne sont pas reprises ici).
France = moyenne des régions pondérée par le nombre de terrains (prix et surface du terrain) ou de maisons (prix de la
maison), ce qui redonne les chiffres nationaux publiés (95 000 euros pour le terrain et 225 500 euros pour la maison en 2024).
Le coût total du projet (terrain et maison) n'est pas repris : il n'est publié ni par région dans DiDo ni dans un fichier
national par région, et il ne se déduit pas des deux moyennes (les maisons sans achat de terrain y comptent).
Le SDES retire l'ancien millésime DiDo à chaque nouvelle édition (2024-01 retiré le 16 décembre 2026) : le script lit le dernier
millésime publié dans les métadonnées de chaque fichier (MILLESIME_DEFAUT si l'API ne répond pas). Les indicateurs portent l'année
des permis (eptb_prix_maison_<année>) : à chaque nouvelle édition, mettre à jour pipeline/powerbi.py et suppressions_acceptees.csv.
Garde-fou : colonne absente -> erreur."""
import json, time, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
import geo

META = 'https://data.statistiques.developpement-durable.gouv.fr/dido/api/v1/datafiles/{}'
MILLESIME_DEFAUT = '2025-01'
API = 'https://data.statistiques.developpement-durable.gouv.fr/dido/api/v1/datafiles/{rid}/csv?millesime={m}&withColumnName=true&withColumnDescription=false&withColumnUnit=false'
FICHIERS = {'terrains': ('7b0b1184-f92e-4f8a-8a6a-19b4b23d5118', ['ANNEE', 'ZONE_CODE', 'NB_TERRAINS', 'SURFT_MOY', 'PT_MOY']),
            'maisons': ('d23a979d-8a05-4cc5-a434-c8e19ca9259c', ['ANNEE', 'ZONE_CODE', 'NB_MAISONS', 'PM_MOY'])}
SOURCE = {'ref': 'P2-009',
          'nom': 'Enquête sur le prix des terrains à bâtir (EPTB) : terrains achetés et maisons construites par région',
          'producteur': 'SDES',
          'url': 'https://www.statistiques.developpement-durable.gouv.fr/enquete-sur-le-prix-des-terrains-batir-eptb',
          'telechargement': API.format(rid=FICHIERS['terrains'][0], m='<dernier millésime>') + ' ; ' + API.format(rid=FICHIERS['maisons'][0], m='<dernier millésime>'),
          'millesime': 'Dernier millésime DiDo (2025-01 au 21 décembre 2026 : permis délivrés en 2025)',
          'licence': 'Licence ouverte 2.0'}


def _get(url, dst):
    dst = Path(dst)
    if dst.exists(): return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + '.part')
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=600) as r:
                tmp.write_bytes(r.read())
            tmp.replace(dst); return dst
        except Exception:
            if k == 4: raise
            time.sleep(10 * (k + 1))


def millesime(rid):
    """Dernier millésime publié du fichier DiDo ; à défaut (API indisponible), MILLESIME_DEFAUT."""
    for k in range(3):
        try:
            with urllib.request.urlopen(META.format(rid), timeout=60) as r:
                return json.load(r)['millesime']
        except Exception:
            time.sleep(5 * (k + 1))
    return MILLESIME_DEFAUT


def lire(cache, nom):
    rid, cols = FICHIERS[nom]
    m = millesime(rid)
    f = _get(API.format(rid=rid, m=m), Path(cache) / 'eptb' / f'eptb_{nom}_{m}.csv')
    d = pd.read_csv(f, sep=';', dtype={'ANNEE': str, 'ZONE_CODE': str})
    manque = [c for c in cols if c not in d.columns]
    if manque:
        raise RuntimeError(f'EPTB : colonne(s) {manque} absente(s) du fichier des {nom}')
    for c in cols[2:]:
        d[c] = pd.to_numeric(d[c], errors='coerce')
    return d[cols]


def charger(cache: Path) -> list:
    t, m = lire(cache, 'terrains'), lire(cache, 'maisons')
    annee = max(t.ANNEE.max(), m.ANNEE.max())
    if t.ANNEE.max() != m.ANNEE.max():
        raise RuntimeError('EPTB : terrains et maisons de millésimes différents')
    t, m = t[t.ANNEE == annee].set_index('ZONE_CODE'), m[m.ANNEE == annee].set_index('ZONE_CODE')
    regions = set(geo.referentiel().REG.dropna())
    inconnues = sorted(set(t.index) - regions - {'XX'})
    if inconnues:
        raise RuntimeError(f'EPTB : régions inconnues {inconnues}')
    noms = {'prix_terrain': f'eptb_prix_terrain_{annee}', 'surface_terrain': f'eptb_surface_terrain_{annee}',
            'prix_maison': f'eptb_prix_maison_{annee}'}
    reg = pd.DataFrame({'prix_terrain': t.PT_MOY, 'surface_terrain': t.SURFT_MOY}).join(m.PM_MOY.rename('prix_maison'), how='outer')
    reg = reg[reg.index.isin(regions)]

    def moyenne(v, w):
        ok = v.notna() & w.notna()
        return (v[ok] * w[ok]).sum() / w[ok].sum()
    fr = pd.DataFrame({'prix_terrain': [moyenne(t.PT_MOY, t.NB_TERRAINS)], 'surface_terrain': [moyenne(t.SURFT_MOY, t.NB_TERRAINS)],
                       'prix_maison': [moyenne(m.PM_MOY, m.NB_MAISONS)]}, index=['FR'])
    publies = {niv: x.rename(columns=noms).rename_axis('CODE').reset_index() for niv, x in [('REG', reg), ('FRANCE', fr)]}
    data = pd.DataFrame({'CODGEO': geo.referentiel().CODGEO.to_numpy()})
    for c in noms.values():
        data[c] = np.nan
    S = (f" Permis délivrés en {annee} à des particuliers pour une maison individuelle en secteur diffus. Région et France "
         "seulement (France = moyenne des régions pondérée par le nombre de projets ; DROM compris dans la France mais sans "
         "valeur par région). Source : SDES, enquête sur le prix des terrains à bâtir (EPTB).")
    defs = [('prix_terrain', f'Prix moyen d\'un terrain à bâtir acheté ({annee})', 'euros',
             'Prix moyen du terrain acheté pour construire une maison individuelle.'),
            ('surface_terrain', f'Surface moyenne d\'un terrain à bâtir acheté ({annee})', 'm²',
             'Surface moyenne du terrain acheté pour construire une maison individuelle.'),
            ('prix_maison', f'Prix moyen d\'une maison individuelle construite ({annee})', 'euros',
             'Prix moyen de la maison (hors terrain), que le terrain ait été acheté ou non.')]
    inds = [{'col': noms[k], 'libelle': lib, 'unite': u, 'definition': d + S, 'agregation': 'non_additif', 'annee': annee}
            for k, lib, u, d in defs]
    return [{'theme': 'marche', 'data': data, 'indicateurs': inds, 'publies': publies}]
