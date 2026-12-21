# -*- coding: utf-8 -*-
"""Parc locatif social par commune (RPLS, SDES) : nombre de logements des bailleurs sociaux, mises en service récentes, type, taille, financement et étiquette énergie.

Mises en service sur trois ans : les logements mis en service une année N sont comptés dans le répertoire au 1er janvier N+1
(année de première mise en location = N), comme dans les publications du SDES. L'année 2024 vient du RPLS au 1er janvier 2025
(fichiers par département) ; 2022 et 2023 viennent des RPLS au 1er janvier 2023 et 2024 (un fichier national par année,
filtré sur l'année de première mise en location). La moyenne annuelle 2022-2024 est additive (somme des communes)."""
import time, urllib.request
from pathlib import Path
import pandas as pd
import geo

MILLESIME = '2025-01'          # RPLS au 1er janvier 2025
AN = '2025'
RID = 'f3c2f2cb-8fb1-40fd-8733-964247744c9a'
COLONNES = 'DEPCOM,TYPECONST_CODE,NBPIECE,FINAN_CODE,LOCAT,DPEENERGIE'
URL = ('https://data.statistiques.developpement-durable.gouv.fr/dido/api/v1/datafiles/' + RID +
       '/csv?millesime={m}&withColumnName=true&withColumnDescription=false&withColumnUnit=false&columns={c}&DEP_CODE=eq:{d}')
# Mises en service des années précédentes : année de mise en service -> millésime du RPLS au 1er janvier suivant. Dans ces
# millésimes, la commune s'appelle DEPCOM_CODE (DEPCOM depuis 2025).
MES_ANCIENNES = {'2022': '2023-01', '2023': '2024-01'}
URL_MES = ('https://data.statistiques.developpement-durable.gouv.fr/dido/api/v1/datafiles/' + RID +
           '/csv?millesime={m}&withColumnName=true&withColumnDescription=false&withColumnUnit=false&columns=DEPCOM_CODE,LOCAT&LOCAT=eq:{a}')

SOURCE = {'ref': 'B2-rpls',
          'nom': 'Répertoire des logements locatifs des bailleurs sociaux (RPLS), données détaillées au logement agrégées à la commune',
          'producteur': 'SDES (ministère chargé du logement)',
          'url': 'https://www.data.gouv.fr/datasets/donnees-detaillees-au-logement-du-repertoire-des-logements-locatifs-des-bailleurs-sociaux-rpls',
          'telechargement': URL.format(m=MILLESIME, c=COLONNES, d='<departement>') + ' ; mises en service 2022 et 2023 : '
                            + URL_MES.format(m='<2023-01 ou 2024-01>', a='<2022 ou 2023>'),
          'millesime': 'RPLS au 1er janvier 2025 ; mises en service 2022 et 2023 : RPLS au 1er janvier 2023 et 2024',
          'licence': 'Licence ouverte 2.0'}

# Regroupement des codes de financement initial (FINAN_CODE) du RPLS
FINAN = {'tres_social': ['10', '11'],                 # PLA d'intégration, PLA très social, PLA insertion, LLTS (PLAI et assimilés)
         'social': ['12', '13'],                      # PLA ordinaire, PLUS, LLS dans les DOM
         'avant1977': ['50', '51', '52', '53', '54', '55', '99'],   # financements HLM antérieurs à la réforme de 1977
         'pls': ['14', '15'],                         # PLS, PPLS, PCLS, PLA CFF
         'intermediaire': ['16', '17'],               # PLI, PCL
         'autre': ['49']}                             # autre financement après 1977


def _get(url, dest, essais=8):
    for k in range(essais):
        try:
            with urllib.request.urlopen(url, timeout=600) as r:
                data = r.read()
            tmp = dest.with_suffix('.part')
            tmp.write_bytes(data)
            tmp.replace(dest)
            return dest
        except Exception:
            if k == essais - 1:
                raise
            time.sleep(5 * (k + 1))


def telecharger(cache: Path):
    """Un fichier CSV par département (export DiDo filtré, colonnes utiles seulement)."""
    d = cache / 'rpls' / MILLESIME
    d.mkdir(parents=True, exist_ok=True)
    deps = pd.read_csv(geo.fichier('insee/v_departement_2026.csv'), dtype=str).DEP.tolist()
    for dep in deps:
        p = d / f'rpls_{dep}.csv'
        if not p.exists():
            _get(URL.format(m=MILLESIME, c=COLONNES, d=dep), p)
    return [d / f'rpls_{dep}.csv' for dep in deps]


def mises_en_service(cache: Path, annee: str) -> pd.Series:
    """Logements mis en service l'année donnée, par commune 2026 : RPLS au 1er janvier suivant, logements dont l'année de
    première mise en location est cette année (un fichier national filtré, téléchargé une seule fois)."""
    m = MES_ANCIENNES[annee]
    d = cache / 'rpls' / 'mises_en_service'
    d.mkdir(parents=True, exist_ok=True)
    p = d / f'rpls_{m}_locat_{annee}.csv'
    if not p.exists():
        _get(URL_MES.format(m=m, a=annee), p)
    x = pd.read_csv(p, sep=';', dtype=str)
    com = 'DEPCOM_CODE' if 'DEPCOM_CODE' in x.columns else 'DEPCOM'
    if com not in x.columns or 'LOCAT' not in x.columns or len(x) < 10000:
        raise ValueError(f'RPLS {m} : fichier des mises en service {annee} inattendu ({list(x.columns)}, {len(x)} lignes)')
    if (x.LOCAT.str[:4] != annee).any():
        raise ValueError(f'RPLS {m} : années de première mise en location autres que {annee} dans le fichier filtré')
    x['CODGEO'] = geo.vers_cog2026(x[com]).values
    perdus = x.CODGEO.isna().sum()
    if perdus > 0.001 * len(x):
        raise ValueError(f'RPLS {m} : {perdus} logements sans commune 2026')
    return x.dropna(subset=['CODGEO']).groupby('CODGEO').size()


def charger(cache: Path) -> list:
    fichiers = telecharger(cache)
    lg = pd.concat([pd.read_csv(f, sep=';', dtype=str) for f in fichiers], ignore_index=True)
    lg['CODGEO'] = geo.vers_cog2026(lg.DEPCOM).values
    lg = lg.dropna(subset=['CODGEO'])
    an_prec = str(int(AN) - 1)
    fin = lg.FINAN_CODE.fillna('').str.strip()
    nbp = pd.to_numeric(lg.NBPIECE, errors='coerce')
    dpe = lg.DPEENERGIE.fillna('').str.strip().str.upper()
    tc = lg.TYPECONST_CODE.fillna('').str.strip().str.upper()
    p = 'rpls_'
    v = pd.DataFrame({'CODGEO': lg.CODGEO})
    v[f'{p}logements_{AN}'] = 1
    v[f'{p}mises_service_{AN}'] = (lg.LOCAT.fillna('').str[:4] == an_prec).astype(int)
    v[f'{p}collectifs_{AN}'] = (tc == 'C').astype(int)
    v[f'{p}individuels_{AN}'] = (tc == 'I').astype(int)
    v[f'{p}etudiants_{AN}'] = (tc == 'E').astype(int)
    v[f'{p}t1_{AN}'] = (nbp == 1).astype(int)
    v[f'{p}t2_{AN}'] = (nbp == 2).astype(int)
    v[f'{p}t3_{AN}'] = (nbp == 3).astype(int)
    v[f'{p}t4_{AN}'] = (nbp == 4).astype(int)
    v[f'{p}t5plus_{AN}'] = (nbp >= 5).astype(int)
    for k, codes in FINAN.items():
        v[f'{p}fin_{k}_{AN}'] = fin.isin(codes).astype(int)
    v[f'{p}dpe_connu_{AN}'] = dpe.isin(list('ABCDEFG')).astype(int)
    v[f'{p}dpe_fg_{AN}'] = dpe.isin(['F', 'G']).astype(int)
    df = v.groupby('CODGEO', as_index=False).sum()
    # communes sans logement social : 0 (le répertoire est exhaustif)
    ref = geo.referentiel()[['CODGEO']]
    df = ref.merge(df, on='CODGEO', how='left')
    for a in MES_ANCIENNES:
        df[f'{p}mises_service_en_{a}'] = df.CODGEO.map(mises_en_service(cache, a))
    cols = [c for c in df.columns if c != 'CODGEO']
    df[cols] = df[cols].fillna(0).astype('int64')
    ans_mes = sorted(MES_ANCIENNES) + [an_prec]
    moy = f'{p}mises_service_moy_{ans_mes[0]}_{ans_mes[-1]}'
    df[moy] = (df[[f'{p}mises_service_en_{a}' for a in MES_ANCIENNES]].sum(axis=1) + df[f'{p}mises_service_{AN}']) / len(ans_mes)
    df[f'{p}part_mises_service_{AN}'] = df[f'{p}mises_service_{AN}'] / df[f'{p}logements_{AN}'].where(df[f'{p}logements_{AN}'] > 0) * 100
    df[f'{p}part_dpe_fg_{AN}'] = df[f'{p}dpe_fg_{AN}'] / df[f'{p}dpe_connu_{AN}'].where(df[f'{p}dpe_connu_{AN}'] > 0) * 100

    def ind(col, lib, defi, unite='logements', agr='somme', **kw):
        d = {'col': col, 'libelle': lib, 'unite': unite, 'definition': defi, 'agregation': agr, 'annee': AN}
        d.update(kw)
        return d
    dat = 'au 1er janvier ' + AN
    base = ("Logements locatifs des bailleurs sociaux (organismes HLM, SEM et autres bailleurs tenus de déclarer au RPLS) "
            "présents dans le répertoire " + dat + ", hors logements non conventionnés des SEM.")
    fin_lib = {'tres_social': ('financés en PLAI ou équivalent', "financement initial PLA d'intégration, PLA très social, PLA insertion ou LLTS (codes 10 et 11), soit le logement très social"),
               'social': ('financés en PLUS ou PLA ordinaire', 'financement initial PLA ordinaire, PLUS ou LLS dans les DOM (codes 12 et 13), soit le logement social standard'),
               'avant1977': ('financés avant 1977 (HLM ordinaires et assimilés)', 'financement initial HLM antérieur à la réforme de 1977 (codes 50 à 55 et 99)'),
               'pls': ('financés en PLS', 'financement initial PLS, PPLS, PCLS ou PLA CFF (codes 14 et 15)'),
               'intermediaire': ('financés en PLI ou PCL (intermédiaire)', 'financement initial PLI ou PCL (codes 16 et 17)'),
               'autre': ('ayant un autre financement initial', 'financement initial est un autre financement postérieur à 1977 (code 49)')}
    inds = [
        ind(f'{p}logements_{AN}', f'Logements locatifs sociaux {dat}', 'Nombre de logements. ' + base),
        ind(f'{p}mises_service_{AN}', f'Logements sociaux mis en service en {an_prec}',
            f'Nombre de logements du parc social {dat} dont la première mise en location date de {an_prec} (constructions neuves et acquisitions mises en location pour la première fois).'),
        ind(f'{p}part_mises_service_{AN}', f'Part des logements sociaux mis en service en {an_prec}', f'Logements mis en service en {an_prec} rapportés au parc social {dat}.',
            unite='%', agr='ratio', num=f'{p}mises_service_{AN}', den=f'{p}logements_{AN}', facteur=100),
    ]
    for a, m in MES_ANCIENNES.items():
        suiv = str(int(a) + 1)
        inds.append(ind(f'{p}mises_service_en_{a}', f'Logements sociaux mis en service en {a}',
                        f'Nombre de logements du parc social au 1er janvier {suiv} dont la première mise en location date de {a} '
                        f'(constructions neuves et acquisitions mises en location pour la première fois), RPLS au 1er janvier {suiv}. '
                        'Communes sans mise en service : 0.', annee=a))
    inds += [
        ind(moy, f'Logements sociaux mis en service par an, moyenne {ans_mes[0]}-{ans_mes[-1]}',
            f'Moyenne annuelle des logements sociaux mis en service de {ans_mes[0]} à {ans_mes[-1]} : somme des mises en service '
            f'de chaque année divisée par {len(ans_mes)}. Les mises en service d\'une année N sont comptées dans le RPLS au '
            '1er janvier N+1 (logements dont la première mise en location date de N) : RPLS au 1er janvier 2023, 2024 et 2025. '
            'Valeur décimale à la commune ; additive (la somme des communes donne la moyenne du territoire).',
            unite='logements par an', annee=f'{ans_mes[0]}-{ans_mes[-1]}'),
        ind(f'{p}collectifs_{AN}', f'Logements sociaux en immeuble collectif {dat}', 'Nombre de logements du parc social situés dans un immeuble collectif.'),
        ind(f'{p}individuels_{AN}', f'Logements sociaux individuels {dat}', 'Nombre de logements du parc social de type maison individuelle.'),
        ind(f'{p}etudiants_{AN}', f'Logements sociaux étudiants {dat}', 'Nombre de logements du parc social classés en logement étudiant.'),
        ind(f'{p}t1_{AN}', f'Logements sociaux de 1 pièce {dat}', 'Nombre de logements du parc social comptant 1 pièce principale.'),
        ind(f'{p}t2_{AN}', f'Logements sociaux de 2 pièces {dat}', 'Nombre de logements du parc social comptant 2 pièces principales.'),
        ind(f'{p}t3_{AN}', f'Logements sociaux de 3 pièces {dat}', 'Nombre de logements du parc social comptant 3 pièces principales.'),
        ind(f'{p}t4_{AN}', f'Logements sociaux de 4 pièces {dat}', 'Nombre de logements du parc social comptant 4 pièces principales.'),
        ind(f'{p}t5plus_{AN}', f'Logements sociaux de 5 pièces ou plus {dat}', 'Nombre de logements du parc social comptant 5 pièces principales ou plus.'),
    ]
    for k, (lib, defi) in fin_lib.items():
        inds.append(ind(f'{p}fin_{k}_{AN}', f'Logements sociaux {lib} {dat}', f'Nombre de logements du parc social dont le {defi}.'))
    inds += [
        ind(f'{p}dpe_connu_{AN}', f'Logements sociaux avec une étiquette énergie connue {dat}', 'Nombre de logements du parc social dont la classe de consommation d\'énergie du DPE (A à G) est renseignée.'),
        ind(f'{p}dpe_fg_{AN}', f'Logements sociaux classés F ou G {dat}', 'Nombre de logements du parc social dont la classe de consommation d\'énergie du DPE est F ou G.'),
        ind(f'{p}part_dpe_fg_{AN}', f'Part des logements sociaux classés F ou G {dat}', 'Logements classés F ou G rapportés aux logements dont l\'étiquette énergie est connue.',
            unite='%', agr='ratio', num=f'{p}dpe_fg_{AN}', den=f'{p}dpe_connu_{AN}', facteur=100),
    ]
    return [{'theme': 'logement', 'data': df, 'indicateurs': inds}]
