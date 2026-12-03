# -*- coding: utf-8 -*-
"""Emménagés récents et peuplement selon la taille du logement (recensement 2023 ; Insee, Melodi, jeu
DS_RP_TD_LOGEMENT_CARACT_PRINC, tableaux détaillés PRINC5 et PRINC3).

Résidences principales dont le ménage a emménagé depuis moins de 2 ans, par nombre de pièces (1, 2, 3, 4, 5 ou plus),
pour les maisons, les appartements et tous les types de logement (autres logements compris) ; nombre d'habitants des
résidences principales par nombre de pièces. Toutes ces colonnes sont des effectifs additifs (somme des communes).

Calculs (cellules du tableau additionnées par commune, communes ramenées au COG 2026) : 5 pièces ou plus = 5 pièces +
6 pièces ou plus ; habitants = somme, sur les tailles de ménage (1 à 5 personnes, 6 ou plus), du nombre de résidences
principales multiplié par le nombre de personnes, les ménages de 6 personnes ou plus comptant pour 6 (le tableau ne
donne pas leur taille exacte) : le total est un peu sous-estimé (66,44 millions d'habitants contre 66,68 millions pour la
population des ménages en France, soit 0,4 % de moins). Les résidences principales par nombre de pièces du même tableau sont
identiques à celles du dossier complet (log_rp_pieces_*_2023, module rp_logement) : elles ne sont pas reprises.
Mayotte : pas de recensement, vide. Valeurs pondérées de l'Insee (décimales).
"""
from pathlib import Path
import pandas as pd
import geo
from sources import _melodi_commun as mc

DS = 'DS_RP_TD_LOGEMENT_CARACT_PRINC'
TITRE = ('Logements et résidences principales selon leurs caractéristiques, données détaillées (LOG1, PRINC2, PRINC3, '
         'PRINC5 et PRINC27)')
SOURCE = {'ref': 'E6-11',
          'nom': "Recensement de la population 2023 : logements et résidences principales selon leurs caractéristiques, "
                 "données détaillées (tableaux PRINC3 et PRINC5 utilisés)",
          'producteur': 'Insee',
          'url': f'https://catalogue-donnees.insee.fr/fr/catalogue/recherche/{DS}',
          'telechargement': f'https://api.insee.fr/melodi/file/{DS}/{DS}_2023_CSV_FR',
          'millesime': 'Recensement 2023 (enquêtes 2021 à 2025), jeu modifié le 28 juillet 2026',
          'licence': 'Licence ouverte 2.0'}

AN = '2023'
RP = {'RP_MEASURE': ['DWELLINGS'], 'OCS': ['DW_MAIN']}           # résidences principales
# (clé, codes NOR, libellé, définition, colonne des résidences principales de même taille dans rp_logement)
PIECES = [('p1', ['R1'], "d'une pièce", '1 pièce', 'log_rp_pieces_1_2023'),
          ('p2', ['R2'], 'de 2 pièces', '2 pièces', 'log_rp_pieces_2_2023'),
          ('p3', ['R3'], 'de 3 pièces', '3 pièces', 'log_rp_pieces_3_2023'),
          ('p4', ['R4'], 'de 4 pièces', '4 pièces', 'log_rp_pieces_4_2023'),
          ('p5p', ['R5', 'R_GE6'], 'de 5 pièces ou plus', '5 pièces ou plus (5 pièces et 6 pièces ou plus)', 'log_rp_pieces_5p_2023')]
TYPES = [('maison_', ['1'], 'maisons', 'de type maison'), ('appart_', ['2'], 'appartements', 'de type appartement'),
         ('', None, 'tous logements', "de tout type (maisons, appartements et autres logements : logements-foyers, chambres d'hôtel, "
                                  "habitations de fortune)")]
TAILLES = {'P1': 1, 'P2': 2, 'P3': 3, 'P4': 4, 'P5': 5, 'P_GE6': 6}
PIECE = ("Pièces d'habitation au sens du recensement : séjour, salle à manger, chambres, et cuisine seulement si elle fait plus "
         "de 12 m² ; l'entrée, les couloirs et la salle de bains ne comptent pas.")


def _somme(cache, sel, poids=None):
    s = mc.somme_cellules(DS, cache, sel, annee=AN, poids=poids)
    if s is None:
        raise RuntimeError(f'{DS} : fichier Melodi non disponible (téléchargement en cours par un autre processus ?)')
    return s


def charger(cache: Path) -> list:
    ref = geo.referentiel().CODGEO.to_numpy()
    data = pd.DataFrame({'CODGEO': ref})
    inds = []
    src = f' Recensement de la population {AN}. Source : Insee, {mc.propre(TITRE)}.'
    for tk, tdw, tlib, tdef in TYPES:
        for pk, nor, plib, pdef, _ in PIECES:
            col = f'lcar_emm2_{tk}{pk}_{AN}'
            sel = {**RP, 'L_STAY': ['Y_LT2'], 'NOR': nor, **({'TDW': tdw} if tdw else {})}
            data[col] = _somme(cache, sel).reindex(ref).to_numpy()
            inds.append({'col': col, 'libelle': f'Emménagés depuis moins de 2 ans, {tlib} {plib} ({AN})', 'unite': 'logements',
                         'definition': (f"Nombre de résidences principales {tdef}, de {pdef}, dont le ménage a emménagé depuis "
                                        "moins de 2 ans (ménages arrivés récemment dans leur logement : un logement, un ménage). "
                                        + PIECE + src),
                         'agregation': 'somme', 'annee': AN})
    for pk, nor, plib, pdef, col_rp in PIECES:
        col = f'lcar_pers_{pk}_{AN}'
        sel = {**RP, 'NOR': nor, 'NOC': list(TAILLES)}
        data[col] = _somme(cache, sel, poids={'NOC': TAILLES}).reindex(ref).to_numpy()
        inds.append({'col': col, 'libelle': f'Habitants des résidences principales {plib} ({AN})', 'unite': 'habitants',
                     'definition': (f"Nombre de personnes vivant dans les résidences principales de {pdef} : somme, sur les tailles "
                                    "de ménage, du nombre de résidences principales multiplié par le nombre de personnes du ménage. "
                                    "Les ménages de 6 personnes ou plus comptent pour 6 personnes (taille exacte non diffusée dans "
                                    "le tableau), ce qui sous-estime un peu le total (0,4 % de moins que la population des ménages "
                                    f"en France). Divisé par le nombre de résidences principales de même taille (colonne {col_rp}), "
                                    "donne le nombre moyen de personnes par logement selon le nombre de pièces. " + PIECE + src),
                     'agregation': 'somme', 'annee': AN})
    mc.lire.cache_clear()          # libère la mémoire (gros jeu) avant les modules suivants
    return [{'theme': 'logement', 'data': data, 'indicateurs': inds}]
