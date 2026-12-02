# -*- coding: utf-8 -*-
"""Exposition au retrait-gonflement des argiles (carte BRGM version 2026) : part de la surface en exposition moyenne ou
forte, et en exposition forte, par commune et pour chaque territoire.

La carte (environ 620 Mo de polygones) n'est pas téléchargée par le robot : le tableau pipeline/donnees/argiles_communes.csv
est produit à la main par python pipeline/argiles.py (surface de la commune et surfaces en exposition moyenne et forte, en
hectares). Les parts sont recalculées à chaque niveau à partir des surfaces (somme / somme), jamais en moyenne de parts.
Communes sans ligne (Paris, sans fichier sur Géorisques, et DOM, hors carte) : vides. Garde-fou : colonne absente ou commune
hors COG 2026 -> erreur."""
from pathlib import Path
import pandas as pd
import geo

FICHIER = Path(__file__).resolve().parents[1] / 'donnees' / 'argiles_communes.csv'
SOURCE = {'ref': 'P2-063',
          'nom': 'Retrait-gonflement des argiles : carte d\'exposition, version 2026',
          'producteur': 'BRGM, diffusé par Géorisques',
          'url': 'https://www.georisques.gouv.fr/donnees/bases-de-donnees/retrait-gonflement-des-argiles-version-2026',
          'telechargement': 'https://files.georisques.fr/argiles/2025/AleaRG_2025_<département>_L93.zip (traité par pipeline/argiles.py)',
          'millesime': 'version 2026 (actualisation de janvier 2026, applicable depuis le 1er juillet 2026)',
          'licence': 'Licence ouverte 2.0'}
COLONNES = ['CODGEO', 'surface_ha', 'moyen_ha', 'fort_ha']


def charger(cache: Path) -> list:
    d = pd.read_csv(FICHIER, dtype={'CODGEO': str})
    manque = [c for c in COLONNES if c not in d.columns]
    if manque:
        raise RuntimeError(f'Argiles : colonne(s) {manque} absente(s) de {FICHIER.name} (relancer pipeline/argiles.py)')
    ref = geo.referentiel()
    hors = sorted(set(d.CODGEO) - set(ref.CODGEO))
    if hors or d.CODGEO.duplicated().any():
        raise RuntimeError(f'Argiles : communes hors COG 2026 ou en double {hors[:10]}')
    d = d.rename(columns={'surface_ha': 'argiles_surface_ha', 'moyen_ha': 'argiles_moyen_ha', 'fort_ha': 'argiles_fort_ha'})
    d['argiles_moyen_fort_ha'] = d.argiles_moyen_ha + d.argiles_fort_ha
    d['argiles_part_moyen_fort_2026'] = d.argiles_moyen_fort_ha / d.argiles_surface_ha * 100
    d['argiles_part_fort_2026'] = d.argiles_fort_ha / d.argiles_surface_ha * 100
    data = pd.DataFrame({'CODGEO': ref.CODGEO.to_numpy()}).merge(d, on='CODGEO', how='left')
    S = (" Carte d'exposition au retrait-gonflement des argiles du BRGM, version 2026 (Géorisques). Surfaces calculées sur les "
         "contours des communes 2026 de l'IGN généralisés à 50 m. Paris et les DOM : vides (pas de carte).")
    inds = [
        {'col': 'argiles_surface_ha', 'libelle': 'Surface couverte par la carte des argiles', 'unite': 'hectares',
         'definition': 'Surface des communes couvertes par la carte d\'exposition (dénominateur des parts).' + S,
         'agregation': 'somme', 'annee': '2026'},
        {'col': 'argiles_moyen_ha', 'libelle': 'Surface en exposition moyenne aux argiles', 'unite': 'hectares',
         'definition': 'Surface en exposition moyenne au retrait-gonflement des argiles.' + S, 'agregation': 'somme', 'annee': '2026'},
        {'col': 'argiles_fort_ha', 'libelle': 'Surface en exposition forte aux argiles', 'unite': 'hectares',
         'definition': 'Surface en exposition forte au retrait-gonflement des argiles.' + S, 'agregation': 'somme', 'annee': '2026'},
        {'col': 'argiles_moyen_fort_ha', 'libelle': 'Surface en exposition moyenne ou forte aux argiles', 'unite': 'hectares',
         'definition': 'Surface en exposition moyenne ou forte au retrait-gonflement des argiles.' + S, 'agregation': 'somme',
         'annee': '2026'},
        {'col': 'argiles_part_moyen_fort_2026', 'libelle': 'Part de la surface en exposition moyenne ou forte aux argiles (2026)',
         'unite': '%', 'definition': 'Surface en exposition moyenne ou forte / surface couverte par la carte, en %, recalculée à '
                                      'chaque niveau à partir des surfaces.' + S,
         'agregation': 'ratio', 'num': 'argiles_moyen_fort_ha', 'den': 'argiles_surface_ha', 'facteur': 100, 'annee': '2026'},
        {'col': 'argiles_part_fort_2026', 'libelle': 'Part de la surface en exposition forte aux argiles (2026)', 'unite': '%',
         'definition': 'Surface en exposition forte / surface couverte par la carte, en %, recalculée à chaque niveau à partir '
                       'des surfaces.' + S,
         'agregation': 'ratio', 'num': 'argiles_fort_ha', 'den': 'argiles_surface_ha', 'facteur': 100, 'annee': '2026'},
    ]
    return [{'theme': 'risques_energie', 'data': data, 'indicateurs': inds}]
