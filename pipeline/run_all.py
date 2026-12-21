# -*- coding: utf-8 -*-
"""Recalcule toute la base : exécute chaque module de pipeline/sources (sauf ceux dont le nom commence par _),
enregistre ses sorties dans cache/sorties, assemble docs/data, produit les fichiers du rapport Power BI (docs/data/powerbi,
par powerbi.py), puis régénère COLLECTE.md.

Une source en échec est relancée une fois. Garde-fous : le programme s'arrête en erreur (code 1), et le robot ne
publie alors rien, si une source reste en échec, si des indicateurs déjà publiés disparaissent de la base (signe
qu'une source a changé de structure ou de millésime : à vérifier avant publication), si powerbi.py ne trouve pas une
colonne de sa table de correspondance, si une colonne attendue des sources du lot B manque (COLONNES_REQUISES ci-dessous),
ou si un des cinq contours de docs/geo manque (ils sont produits à la main par contours.py, une fois par an). Pour accepter des suppressions
voulues : les lister dans pipeline/catalogue/suppressions_acceptees.csv (indicateur, date, raison), ce que le robot lit
aussi ; sur un poste, la variable d'environnement ACCEPTER_SUPPRESSIONS=1 les accepte toutes.
Sur un poste de travail, une source en échec garde sa dernière sortie valide (cache/sorties). Sur le robot, le cache
est vide à chaque exécution : une source en échec n'a pas de sortie, d'où l'arrêt sans publication.

Usage : python pipeline/run_all.py [module ...]   (sans nom de module : tous les modules)"""
import os, re, sys, json, time, importlib, traceback, datetime
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo, assembler, collecte, powerbi

PUB = geo.RACINE / 'docs' / 'data'
GEO = geo.RACINE / 'docs' / 'geo'
CONTOURS = ['regions', 'departements', 'zones_emploi', 'epci', 'communes']   # docs/geo/<nom>.topojson, faits par contours.py
PAUSE_AVANT_RELANCE = 60          # secondes entre l'échec d'une source et son second essai

# Colonnes que la base doit contenir après l'assemblage (sources du lot B et de la restitution v7, décembre 2026, lues sous des noms stables par
# powerbi.py) : si l'une manque, rien n'est publié. Chaque module s'arrête aussi en erreur si une colonne attendue manque
# dans le fichier de la source.
COLONNES_REQUISES = {
    'besoins_sdes': [f'bes_{k}_{s}_{d}' for s in ('central', 'bas') for d in ('2030', '3040', '4050')
                     for k in ('menages', 'fluidite', 'res_secondaires', 'renouvellement', 'mal_logement', 'vacants_mobilises',
                               'besoin_avant_vacants', 'besoin_construction')],
    'rp_menages_2012': [f'mnoc_{t}_2012' for t in ('1pers', '2pers', '3pers', '4pers', '5pers', '6pers_p', '5pers_p')]
                       + [f'mnoc_age_{a}_2012' for a in ('15_24', '25_39', '40_54', '55_64', '65_79', '80p')],
    'ecln': [f'ecln_{k}_2025t4_2026t3' for k in ('mev', 'resa', 'encours', 'delai', 'prix_m2_coll', 'prix_maison')],
    'demande_hlm': ['sne_demandes_2025', 'sne_attributions_2025'],
    'eptb': ['eptb_prix_terrain_2025', 'eptb_surface_terrain_2025', 'eptb_prix_maison_2025'],
    'retrait_argiles': ['argiles_surface_ha', 'argiles_moyen_fort_ha', 'argiles_fort_ha', 'argiles_part_moyen_fort_2026',
                        'argiles_part_fort_2026'],
    'conso_espaces': ['conso_habitat_2011_2023', 'conso_habitat_m2_2012_2023'] + [f'sit_commences_{a}' for a in range(2012, 2024)],
    'ptz': ['ptz_nb_2021', 'ptz_neuf_2021', 'ptz_ancien_2021'],
    # restitution v7 (décembre 2026)
    'rp_logement_caract': [f'lcar_emm2_{t}{k}_2023' for t in ('maison_', 'appart_', '') for k in ('p1', 'p2', 'p3', 'p4', 'p5p')]
                          + [f'lcar_pers_{k}_2023' for k in ('p1', 'p2', 'p3', 'p4', 'p5p')],
    'rp_migrations_age': [f'migd_autre_log_{a}_2023' for a in ('15_24', '25_39', '40_54', '55_64', '65_79', '80p')],
    'zonage_abc': [f'abc_logements_{z}_2026' for z in ('abis', 'a', 'b1', 'b2', 'c')],
    'rpls': ['rpls_mises_service_en_2022', 'rpls_mises_service_en_2023', 'rpls_mises_service_moy_2022_2024'],
    'sitadel': [f'sit_commences_estimes_{a}' for a in range(2012, 2026)],
}


def executer(nom):
    mod = importlib.import_module(f'sources.{nom}')
    blocs = mod.charger(geo.CACHE)
    out = geo.CACHE / 'sorties'; out.mkdir(parents=True, exist_ok=True)
    ecrits = set()
    for i, b in enumerate(blocs):
        b['data'].to_parquet(out / f'{nom}_{i}.parquet', index=False); ecrits.add(f'{nom}_{i}.parquet')
        for niv, p in b.get('publies', {}).items():
            p.to_parquet(out / f'{nom}_{i}_publie_{niv}.parquet', index=False); ecrits.add(f'{nom}_{i}_publie_{niv}.parquet')
        with open(out / f'{nom}_{i}.json', 'w', encoding='utf-8') as f:
            json.dump({'source': getattr(mod, 'SOURCE', {}), 'theme': b['theme'], 'indicateurs': b['indicateurs']}, f, ensure_ascii=False, indent=1)
        ecrits.add(f'{nom}_{i}.json')
    motif = re.compile(rf'^{re.escape(nom)}_\d+(_publie_\w+)?\.(parquet|json)$')
    for p in out.iterdir():          # restes d'une exécution précédente (bloc ou niveau publié qui n'existe plus)
        if motif.match(p.name) and p.name not in ecrits: p.unlink()
    return len(blocs)


def tenter(nom):
    t = time.time()
    try:
        n = executer(nom)
        return {'module': nom, 'etat': 'ok', 'blocs': n, 'secondes': round(time.time() - t)}
    except Exception as e:
        traceback.print_exc()
        return {'module': nom, 'etat': 'echec', 'erreur': str(e)[:300], 'secondes': round(time.time() - t)}


def colonnes_publiees():
    f = PUB / 'dictionnaire.csv'
    if not f.exists(): return set()
    return set(pd.read_csv(f, usecols=['colonne'], dtype=str, encoding='utf-8-sig').colonne.dropna())


SUPPRESSIONS = Path(__file__).resolve().parent / 'catalogue' / 'suppressions_acceptees.csv'


def suppressions_acceptees():
    """Indicateurs dont la disparition est voulue (source qui ne publie plus une année, par exemple) : listés avec leur date
    et leur raison dans catalogue/suppressions_acceptees.csv, relu dans la demande de fusion. Les autres disparitions
    continuent d'arrêter la publication."""
    if not SUPPRESSIONS.exists(): return set()
    return set(pd.read_csv(SUPPRESSIONS, dtype=str, encoding='utf-8-sig').indicateur.dropna().str.strip())


def colonnes_absentes(publiees):
    """Garde-fou du lot B : colonnes de COLONNES_REQUISES absentes de la base assemblée (« module : colonne »)."""
    return [f'{m} : {c}' for m, cols in COLONNES_REQUISES.items() for c in cols if c not in publiees]


def resume(r):
    """Compte rendu en Markdown : affiché dans l'onglet Actions de GitHub (résumé de l'exécution) et dans le journal."""
    ok = [m for m in r['modules'] if m['etat'] == 'ok']
    l = [f"## Mise à jour de la base : {'nouvelle version prête à publier' if r['publiable'] else 'rien publié'}", '',
         f"{len(ok)} source(s) recalculée(s) sur {len(r['modules'])} ; {r['indicateurs']} indicateurs dans la base.", '']
    if r['echecs']:
        l += [f"**Sources en échec** (la base en ligne reste telle quelle) : {', '.join(r['echecs'])}.", '']
    acceptes = set(r.get('suppressions_acceptees', []))
    bloquants = [s for s in r['indicateurs_supprimes'] if s not in acceptes]
    if bloquants:
        n = len(bloquants)
        l += [f"**{n} indicateur(s) publié(s) disparu(s)** : " + ', '.join(bloquants[:40]) + (' ...' if n > 40 else ''), '',
              "Une source a probablement changé de structure ou de millésime : adapter son script, ou, si la suppression est "
              "voulue, l'ajouter à pipeline/catalogue/suppressions_acceptees.csv (ou relancer avec ACCEPTER_SUPPRESSIONS=1).", '']
    if acceptes:
        l += [f"{len(acceptes)} indicateur(s) retiré(s) volontairement (catalogue/suppressions_acceptees.csv) : "
              + ', '.join(sorted(acceptes)), '']
    if r.get('powerbi', 'ok') != 'ok':
        l += [f"**Fichiers Power BI non produits** : {r['powerbi']}", '']
    if r.get('colonnes_manquantes'):
        l += ["**Colonnes attendues absentes de la base** (une source du lot B a changé de structure ?) : "
              + ', '.join(r['colonnes_manquantes'][:40]), '']
    if r.get('contours_manquants'):
        l += ["**Contours manquants dans docs/geo** : " + ', '.join(r['contours_manquants'])
              + " (les produire avec `python pipeline/contours.py`).", '']
    if r['indicateurs_ajoutes']:
        n = len(r['indicateurs_ajoutes'])
        l += [f"{n} indicateur(s) nouveau(x) : " + ', '.join(r['indicateurs_ajoutes'][:40]) + (' ...' if n > 40 else ''), '']
    l += ['| Source | État | Durée (s) | Erreur |', '|---|---|---|---|']
    for m in r['modules']:
        err = ' '.join(str(m.get('erreur', '')).split()).replace('|', '/')
        l.append(f"| {m['module']} | {'ok' if m['etat'] == 'ok' else 'échec'} | {m['secondes']} | {err} |")
    return '\n'.join(l)


def main():
    dossier = Path(__file__).resolve().parent / 'sources'
    noms = sys.argv[1:] or sorted(p.stem for p in dossier.glob('*.py') if not p.stem.startswith('_'))
    avant = colonnes_publiees()
    bilan = []
    for nom in noms:
        bilan.append(tenter(nom)); print(bilan[-1], flush=True)
    for i, b in enumerate(bilan):
        if b['etat'] != 'ok':
            print(f"second essai de {b['module']} dans {PAUSE_AVANT_RELANCE} s", flush=True)
            time.sleep(PAUSE_AVANT_RELANCE)
            r = tenter(b['module']); r['essais'] = 2; bilan[i] = r; print(r, flush=True)
    assembler.main()
    try:
        powerbi.main(); etat_powerbi = 'ok'
    except Exception as e:
        traceback.print_exc(); etat_powerbi = str(e)[:500]
    contours_manquants = [f'{n}.topojson' for n in CONTOURS if not (GEO / f'{n}.topojson').exists()]
    apres = colonnes_publiees()
    colonnes_manquantes = colonnes_absentes(apres)
    echecs = [b['module'] for b in bilan if b['etat'] != 'ok']
    supprimes = sorted(avant - apres) if avant else []
    ajoutes = sorted(apres - avant) if avant else []
    acceptes = sorted(set(supprimes) & suppressions_acceptees())
    bloquants = [s for s in supprimes if s not in acceptes]
    publiable = (not echecs and etat_powerbi == 'ok' and not contours_manquants and not colonnes_manquantes
                 and (not bloquants or os.environ.get('ACCEPTER_SUPPRESSIONS') == '1'))
    rapport = {'date': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), 'publiable': publiable,
               'modules': bilan, 'echecs': echecs, 'indicateurs': len(apres),
               'indicateurs_ajoutes': ajoutes, 'indicateurs_supprimes': supprimes, 'suppressions_acceptees': acceptes,
               'powerbi': etat_powerbi, 'contours_manquants': contours_manquants, 'colonnes_manquantes': colonnes_manquantes}
    with open(PUB / 'derniere_execution.json', 'w', encoding='utf-8') as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1)
    collecte.main()
    texte = resume(rapport)
    print(texte)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(texte + '\n')
    if not publiable:
        print('ARRÊT : rien ne doit être publié (voir le compte rendu ci-dessus).', flush=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
