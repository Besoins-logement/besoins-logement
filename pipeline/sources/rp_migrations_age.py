# -*- coding: utf-8 -*-
"""Habitants arrivés dans leur logement au cours de l'année, par tranche d'âge (recensement 2023 ; Insee, Melodi, jeu
DS_RP_TD_MIGRES_PRINC, tableau détaillé MIG1 : population d'un an ou plus selon le lieu de résidence un an auparavant,
l'âge, le sexe et la nationalité).

Pour six tranches d'âge de 15 ans ou plus (15-24, 25-39, 40-54, 55-64, 65-79, 80 ans ou plus) : population de la tranche,
habitants qui vivaient dans un autre logement un an auparavant (population de la tranche moins les habitants qui vivaient
dans le même logement, code 11 « Dans le même logement » du lieu de résidence antérieure), et leur part (ratio recalculé
à chaque niveau). Les déménagements comptés vont de l'autre logement de la même commune à l'arrivée de l'étranger.
Communes ramenées au COG 2026 ; Mayotte : pas de recensement, vide. Valeurs pondérées de l'Insee (décimales).
"""
from pathlib import Path
import pandas as pd
import geo
from sources import _melodi_commun as mc

DS = 'DS_RP_TD_MIGRES_PRINC'
TITRE = "Migrations résidentielles selon l'âge et la nationalité, données détaillées (MIG1)"
SOURCE = {'ref': 'E6-14',
          'nom': "Recensement de la population 2023 : migrations résidentielles selon l'âge et la nationalité, données détaillées "
                 "(tableau MIG1)",
          'producteur': 'Insee',
          'url': f'https://catalogue-donnees.insee.fr/fr/catalogue/recherche/{DS}',
          'telechargement': f'https://api.insee.fr/melodi/file/{DS}/{DS}_2023_CSV_FR',
          'millesime': 'Recensement 2023 (enquêtes 2021 à 2025), jeu modifié le 25 juin 2026',
          'licence': 'Licence ouverte 2.0'}

AN = '2023'
MEME_LOGEMENT = '11'          # PREV_RES_AREA : « Dans le même logement » (métadonnées du jeu)
AGES = [('15_24', 'Y15T24', 'de 15 à 24 ans'), ('25_39', 'Y25T39', 'de 25 à 39 ans'), ('40_54', 'Y40T54', 'de 40 à 54 ans'),
        ('55_64', 'Y55T64', 'de 55 à 64 ans'), ('65_79', 'Y65T79', 'de 65 à 79 ans'), ('80p', 'Y_GE80', 'de 80 ans ou plus')]


def _somme(cache, sel, poids=None):
    s = mc.somme_cellules(DS, cache, sel, annee=AN, poids=poids)
    if s is None:
        raise RuntimeError(f'{DS} : fichier Melodi non disponible (téléchargement en cours par un autre processus ?)')
    return s


def charger(cache: Path) -> list:
    lu = mc.lire(DS, str(cache), ('COM',), None)
    if lu is None:
        raise RuntimeError(f'{DS} : fichier Melodi non disponible (téléchargement en cours par un autre processus ?)')
    meta = lu[1]
    lib = meta[(meta.COD_VAR == 'PREV_RES_AREA') & (meta.COD_MOD == MEME_LOGEMENT)].LIB_MOD
    if len(lib) != 1 or 'même logement' not in mc.propre(lib.iloc[0]).lower():
        raise ValueError(f'{DS} : le code {MEME_LOGEMENT} du lieu de résidence antérieure ne désigne plus le même logement')
    ref = geo.referentiel().CODGEO.to_numpy()
    data = pd.DataFrame({'CODGEO': ref})
    inds = []
    src = f' Recensement de la population {AN}. Source : Insee, {mc.propre(TITRE)}.'
    for k, code, txt in AGES:
        pop, mob, part = f'migd_pop_{k}_{AN}', f'migd_autre_log_{k}_{AN}', f'migd_part_autre_log_{k}_{AN}'
        data[pop] = _somme(cache, {'AGE': [code]}).reindex(ref).to_numpy()
        data[mob] = _somme(cache, {'AGE': [code], 'PREV_RES_AREA': ['_T', MEME_LOGEMENT]},
                           poids={'PREV_RES_AREA': {'_T': 1, MEME_LOGEMENT: -1}}).reindex(ref).to_numpy()
        data[part] = data[mob] / data[pop].where(data[pop] > 0) * 100
        inds += [
            {'col': pop, 'libelle': f'Habitants {txt} ({AN})', 'unite': 'habitants',
             'definition': f'Nombre d\'habitants {txt} (tableau des migrations résidentielles).' + src,
             'agregation': 'somme', 'annee': AN},
            {'col': mob, 'libelle': f'Habitants {txt} qui vivaient dans un autre logement un an avant ({AN})', 'unite': 'habitants',
             'definition': (f"Nombre d'habitants {txt} qui ne vivaient pas dans le même logement un an auparavant : ils ont emménagé "
                            "dans leur logement actuel au cours de l'année (depuis un autre logement de la même commune, une autre "
                            "commune, un autre département ou une autre région, l'outre-mer ou l'étranger). Calcul : habitants de la "
                            "tranche moins ceux qui vivaient dans le même logement un an avant." + src),
             'agregation': 'somme', 'annee': AN},
            {'col': part, 'libelle': f'Part des habitants {txt} arrivés dans leur logement en un an ({AN})', 'unite': '%',
             'definition': (f"Habitants {txt} qui vivaient dans un autre logement un an auparavant, pour 100 habitants de la "
                            "tranche d'âge." + src),
             'agregation': 'ratio', 'num': mob, 'den': pop, 'facteur': 100, 'annee': AN},
        ]
    mc.lire.cache_clear()          # libère la mémoire (gros jeu) avant les modules suivants
    return [{'theme': 'population', 'data': data, 'indicateurs': inds}]
