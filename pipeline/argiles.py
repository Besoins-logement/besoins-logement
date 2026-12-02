# -*- coding: utf-8 -*-
"""Exposition au retrait-gonflement des argiles (carte BRGM version 2026) : surface de chaque commune en exposition moyenne
ou forte. Lancé à la main, une fois (à la prochaine révision de la carte), comme contours.py :

    python pipeline/argiles.py

Produit pipeline/donnees/argiles_communes.csv, petit tableau lu par le module sources/retrait_argiles.py (le robot ne
télécharge pas la carte : environ 620 Mo de polygones).

Source : Géorisques, « Retrait-gonflement des argiles, version 2026 » (Licence ouverte), un fichier Shapefile en Lambert 93
par département métropolitain (https://files.georisques.fr/argiles/2025/AleaRG_2025_<département>_L93.zip ; champ niveau :
2 exposition moyenne, 3 exposition forte). Les archives vont dans cache/argiles/ et sont lues sans être décompressées.
Communes : contours 2026 de l'IGN généralisés à 50 m (ceux de contours.py), projetés en Lambert 93 ; la surface de la commune
est celle de ce contour. Pour chaque commune : surface en exposition moyenne et en exposition forte = surface de
l'intersection des polygones de la carte avec le contour de la commune. Un département sans fichier (Paris : la carte
couvre la France métropolitaine hors Paris) et les DOM (hors carte) n'ont pas de ligne : leurs communes restent vides.
Nécessite shapely, pyogrio et pyproj (pip install shapely pyogrio pyproj)."""
import gzip, json, sys, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np, pandas as pd
import pyogrio, pyproj, shapely
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo, contours

URL = 'https://files.georisques.fr/argiles/2025/AleaRG_2025_{dep}_L93.zip'
CACHE = geo.CACHE / 'argiles'
SORTIE = Path(__file__).resolve().parent / 'donnees' / 'argiles_communes.csv'
NIVEAUX = {2: 'moyen', 3: 'fort'}


def archive(dep):
    """Archive du département (None si Géorisques n'en publie pas)."""
    f = CACHE / f'AleaRG_2025_{dep}_L93.zip'
    if f.exists():
        return f
    CACHE.mkdir(parents=True, exist_ok=True)
    for k in range(4):
        try:
            with urllib.request.urlopen(URL.format(dep=dep), timeout=600) as r:
                f.with_suffix('.part').write_bytes(r.read())
            f.with_suffix('.part').replace(f)
            return f
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if k == 3: raise
        except Exception:
            if k == 3: raise
        time.sleep(10 * (k + 1))


def communes_l93():
    """Contours des communes métropolitaines 2026, en Lambert 93 : (codes, départements, géométries)."""
    with gzip.open(contours.telecharger(), 'rt', encoding='utf-8') as fh:
        gj = json.load(fh)
    ref = geo.referentiel().set_index('CODGEO').DEP
    tr = pyproj.Transformer.from_crs('EPSG:4326', 'EPSG:2154', always_xy=True)
    codes, geoms = [], []
    for f in gj['features']:
        c = str(f['properties'].get('code', ''))
        if c in ref.index and not ref[c].startswith('97'):
            codes.append(c); geoms.append(shapely.from_geojson(json.dumps(f['geometry'])))
    geoms = shapely.transform(np.array(geoms), lambda xy: np.column_stack(tr.transform(xy[:, 0], xy[:, 1])))
    deps = ref.loc[codes].to_numpy()
    manquantes = sorted(set(ref.index[~ref.str.startswith('97')]) - set(codes))
    if manquantes:
        raise SystemExit(f'communes métropolitaines sans contour : {manquantes[:20]}')
    return np.array(codes), deps, shapely.make_valid(geoms)


def surfaces_departement(f, geoms):
    """Surface (m²) d'exposition moyenne et forte dans chaque commune (géométries geoms) d'un département."""
    meta, _, wkb, champs = pyogrio.raw.read(f'zip://{f}')
    if 'niveau' not in list(meta['fields']):
        raise SystemExit(f'{f.name} : champ « niveau » absent ({list(meta["fields"])})')
    niveau = pd.to_numeric(pd.Series(champs[list(meta['fields']).index('niveau')]), errors='coerce').to_numpy()
    alea = shapely.make_valid(shapely.from_wkb(wkb))
    out = np.zeros((len(geoms), len(NIVEAUX)))
    arbre = shapely.STRtree(alea)
    ic, ia = arbre.query(geoms, predicate='intersects')
    if len(ic):
        aire = shapely.area(shapely.intersection(geoms[ic], alea[ia]))
        for j, n in enumerate(NIVEAUX):
            m = niveau[ia] == n
            np.add.at(out[:, j], ic[m], aire[m])
    inconnus = sorted(set(np.unique(niveau[~np.isnan(niveau)])) - set(NIVEAUX) - {1})
    if inconnus:
        raise SystemExit(f'{f.name} : niveaux inattendus {inconnus}')
    return out


def main():
    codes, deps, geoms = communes_l93()
    lignes, sans = [], []
    for dep in sorted(set(deps)):
        f = archive(dep)
        if f is None:
            sans.append(dep); continue
        m = deps == dep
        s = surfaces_departement(f, geoms[m])
        lignes.append(pd.DataFrame({'CODGEO': codes[m], 'surface_ha': shapely.area(geoms[m]) / 1e4,
                                    'moyen_ha': s[:, 0] / 1e4, 'fort_ha': s[:, 1] / 1e4}))
        print(dep, f'{s.sum() / shapely.area(geoms[m]).sum():.1%} en exposition moyenne ou forte', flush=True)
    d = pd.concat(lignes, ignore_index=True)
    # l'intersection d'un contour généralisé peut dépasser de très peu la surface du contour : plafonner
    d['moyen_ha'] = np.minimum(d.moyen_ha, d.surface_ha)
    d['fort_ha'] = np.minimum(d.fort_ha, d.surface_ha - d.moyen_ha)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    d.round({'surface_ha': 1, 'moyen_ha': 1, 'fort_ha': 1}).to_csv(SORTIE, index=False, encoding='utf-8', lineterminator='\n')
    print(f'départements sans fichier : {sans} ; {len(d)} communes ; écrit : {SORTIE}')


if __name__ == '__main__':
    main()
