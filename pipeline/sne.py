# -*- coding: utf-8 -*-
"""Demande de logement social (système national d'enregistrement, SNE) : collecte à la main, une fois par an, comme les
contours (python pipeline/sne.py). Produit pipeline/donnees/demande_logement_social.csv, petit tableau lu par le module
sources/demande_hlm.py (le robot ne télécharge rien sur ce portail).

Pourquoi à la main : le portail statistique du SNE (https://www.data.logement.gouv.fr/statistiques/) ne diffuse pas de fichier
national ; il faut, pour chacune des 27 anciennes régions, lancer une recherche dans un formulaire, cocher les rapports et
télécharger une archive. Aucun compte n'est demandé. Le rapport utilisé est « Tab01-01_E - Évolution du stock des demandes par
EPCI » de la dernière année, toutes demandes (mutations comprises) : demandes en cours en début et en fin d'année, nouvelles
demandes, radiations dont radiations pour attribution d'un logement, par département et par EPCI (EPCI désignés par leur nom).

Le tableau produit garde une ligne par département et une ligne par EPCI et département (un EPCI à cheval sur deux
départements a deux lignes) ; les codes sont retrouvés par le nom (départements du COG 2026 ; EPCI ayant des communes dans le
département, référentiel EPCI 2026 de l'Insee). Les noms non retrouvés sont listés à l'écran et gardés sans code.
Les archives téléchargées vont dans cache/sne/ ; elles sont lues en mémoire, jamais décompressées sur le disque."""
import io, re, sys, time, difflib, unicodedata, zipfile, urllib.request, urllib.parse, http.cookiejar
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo

BASE = 'https://www.data.logement.gouv.fr/statistiques/'
SORTIE = Path(__file__).resolve().parent / 'donnees' / 'demande_logement_social.csv'
CACHE = geo.CACHE / 'sne'
REGIONS = {15: 'Alsace', 20: 'Aquitaine', 24: 'Auvergne', 11: 'Basse-Normandie', 12: 'Bourgogne', 18: 'Bretagne', 10: 'Centre',
           7: 'Champagne-Ardenne', 27: 'Corse', 16: 'Franche-Comté', 1: 'Guadeloupe', 3: 'Guyane', 9: 'Haute-Normandie',
           6: 'Ile-de-France', 25: 'Languedoc-Roussillon', 22: 'Limousin', 14: 'Lorraine', 2: 'Martinique', 5: 'Mayotte',
           21: 'Midi-Pyrénées', 13: 'Nord-Pas-de-Calais', 17: 'Pays de la Loire', 8: 'Picardie', 19: 'Poitou-Charentes',
           26: "Provence-Alpes-Côte d'Azur", 4: 'Réunion', 23: 'Rhône-Alpes'}
RAPPORT = 'Tab01-01_E - Evolution du stock des demandes par EPCI'
COLS = {'Demandes en cours début période': 'demandes_debut', 'Nouvelles Demandes': 'nouvelles_demandes',
        'dont Radiation attribution': 'attributions', 'Demandes en cours fin période': 'demandes_fin'}


def session():
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    op.addheaders = [('User-Agent', 'Mozilla/5.0 (collecte de la base publique Besoins en logement)')]
    return op


def lire(op, url, data=None, essais=4):
    for k in range(essais):
        try:
            corps = urllib.parse.urlencode(data, doseq=True).encode() if data is not None else None
            with op.open(url, corps, timeout=600) as r:
                return r.read(), r.headers.get('Content-Type', '')
        except Exception:
            if k == essais - 1: raise
            time.sleep(10 * (k + 1))


def archive_region(code, nom):
    """Archive zip de tous les rapports « évolution du stock » d'une ancienne région (téléchargée une fois)."""
    f = CACHE / f'region_{code:02d}.zip'
    if f.exists():
        return f.read_bytes()
    op = session()
    html = lire(op, BASE + 'index.action')[0].decode('utf-8', 'replace')
    action = re.search(r'action="(/statistiques/resultat\.action[^"]*)"', html).group(1)
    lire(op, 'https://www.data.logement.gouv.fr' + action,
         {'selsRegion': str(code), '__multiselect_selsRegion': '', 'selsMutation': '1', 'selsformatRapport': '1',
          'selsRapport': '1', '__multiselect_selsRapport': ''})
    sel = lire(op, BASE + 'selectionalldata.action')[0].decode('utf-8', 'replace')
    valeurs = re.findall(r'name="selectRapports" value="(\d+)" checked="checked"', sel)
    if not valeurs:
        raise RuntimeError(f'SNE : aucun rapport pour la région {nom}')
    data = {'selectRapports': valeurs, '__checkbox_selectRapports': valeurs}
    contenu, typ = lire(op, BASE + 'envoyer.action', data)
    if not contenu.startswith(b'PK'):
        raise RuntimeError(f'SNE : pas d\'archive pour la région {nom} ({typ})')
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_bytes(contenu)
    time.sleep(2)
    return contenu


def rapport_toutes_demandes(contenu, nom):
    """Rapport de la dernière année, toutes demandes (dossier « mutation+hors-mutation »), lu en mémoire."""
    with zipfile.ZipFile(io.BytesIO(contenu)) as z:
        noms = [n for n in z.namelist() if '/mutation+hors-mutation/' in n and RAPPORT in n and re.search(r'-(\d{4})\.xlsx$', n)]
        if not noms:
            raise RuntimeError(f'SNE : rapport « toutes demandes » absent pour {nom}')
        dernier = max(noms, key=lambda n: re.search(r'-(\d{4})\.xlsx$', n).group(1))
        return pd.read_excel(io.BytesIO(z.read(dernier)), header=None, engine='openpyxl'), dernier


# Établissements publics territoriaux de la Métropole du Grand Paris : le SNE les présente comme des EPCI, le COG retient la
# Métropole du Grand Paris (un seul EPCI, sur Paris, les Hauts-de-Seine, la Seine-Saint-Denis, le Val-de-Marne et quelques
# communes de l'Essonne et du Val-d'Oise) : leurs lignes sont additionnées sous ce code.
GRAND_PARIS, EPT = '200054781', {
    'Paris', 'Boucle Nord de Seine', 'Grand Paris Seine Ouest', 'Paris Ouest La Défense', 'Vallée Sud-Grand Paris', 'Est Ensemble',
    'Grand Paris Grand Est', "Paris Terres d'Envol", 'Plaine Commune', 'Grand-Orly Seine Bièvre', 'Grand Paris Sud Est Avenir',
    'Paris Est Marne et Bois'}
PROCHE = 0.85     # ressemblance minimale de deux noms (difflib) quand le nom exact n'est pas retrouvé


def normaliser(s):
    """Nom sans accents, sans forme juridique (communauté de communes, agglomération...), sans sigle entre parenthèses."""
    s = re.sub(r'\(.*?\)', ' ', str(s).replace('’', "'").replace('œ', 'oe').replace('Œ', 'Oe'))
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\bst\b', 'saint', re.sub(r'\b2\b', 'deux', s))
    s = re.sub(r"\b(cc|ca|cu|communaute|communes|urbaine|agglomeration|metropole|interco|territoriale"
               r"|de|du|des|la|le|les|l|d|et|en|sur)\b", ' ', s)
    return re.sub(r'[^a-z0-9]', '', s)


def code_epci(dep, nom, cles):
    """Code de l'EPCI d'après son nom, parmi les EPCI qui ont des communes dans le département (cles : {(dep, clé): code} ;
    une clé partagée par deux EPCI du département vaut None). Nom exact d'abord, sinon nom très proche et sans rival."""
    if nom in EPT:
        return GRAND_PARIS, 'Grand Paris'
    k = normaliser(nom)
    if (dep, k) in cles:
        return cles[(dep, k)], 'exact'
    scores = sorted(((difflib.SequenceMatcher(None, k, c).ratio(), code) for (d, c), code in cles.items() if d == dep and code),
                    reverse=True)
    if scores and scores[0][0] >= PROCHE and (len(scores) == 1 or scores[1][0] < scores[0][0] - 0.05):
        return scores[0][1], f'proche ({scores[0][0]:.2f})'
    return None, None


def lignes_rapport(t, region):
    """Lignes « nombre de demandes » du rapport, avec leur niveau (lu sur la ligne de pourcentage qui suit)."""
    texte = ' '.join(str(v) for v in t.iloc[:6].values.ravel() if pd.notna(v))
    periode = re.search(r'de début (\w+ \d{4}) à fin (\w+ \d{4})', texte)
    date = re.search(r'Données du (\d\d/\d\d/\d\d)', texte)
    entete = {str(v).strip(): j for j, v in t.iloc[6].items() if pd.notna(v)}
    manque = [c for c in COLS if c not in entete]
    if manque or not periode:
        raise RuntimeError(f'SNE : structure du rapport changée pour {region} ({manque})')
    niveaux = {'% France': 'REG', '% Région': 'DEP', '% EPCI': 'EPCI'}
    out, dep = [], None
    for i in range(7, len(t)):
        if str(t.iat[i, 3]).strip() != 'nombre de demandes':
            continue
        nom = str(t.iat[i, 2]).strip()
        suivant = str(t.iat[i + 1, 3]).strip() if i + 1 < len(t) else ''
        niv = 'FRANCE' if nom == 'France' else niveaux.get(suivant)
        if niv is None:
            raise RuntimeError(f'SNE : niveau inconnu pour la ligne {nom} ({region})')
        if niv == 'DEP': dep = nom
        ligne = {'niveau': niv, 'nom_source': nom, 'departement_source': dep if niv in ('DEP', 'EPCI') else None,
                 'region_sne': region, 'periode': f'{periode.group(1)} - {periode.group(2)}',
                 'donnees_du': date.group(1) if date else ''}
        for c, k in COLS.items():
            v = pd.to_numeric(str(t.iat[i, entete[c]]).replace(' ', '').replace(',', '.'), errors='coerce')
            ligne[k] = v
        out.append(ligne)
    return out


def main():
    lignes = []
    for code, nom in REGIONS.items():
        contenu = archive_region(code, nom)
        t, fichier = rapport_toutes_demandes(contenu, nom)
        lignes += lignes_rapport(t, nom)
        print(nom, Path(fichier).name, flush=True)
    d = pd.DataFrame(lignes)
    # une seule ligne France (identique dans chaque rapport) ; les régions anciennes ne servent pas (géographie d'avant 2016)
    fr = d[d.niveau == 'FRANCE'].drop_duplicates(subset=list(COLS.values()))
    if len(fr) != 1:
        raise RuntimeError('SNE : totaux France différents selon les régions (rapports de dates différentes ?)')
    d = pd.concat([fr, d[d.niveau.isin(['DEP', 'EPCI'])]], ignore_index=True)
    # codes : départements par leur nom (COG 2026), EPCI par leur nom parmi ceux qui ont des communes dans le département
    _, libdep = geo.libelles_niveaux()
    dep_code = {normaliser(v): k for k, v in libdep.items()}
    d['dep'] = d.departement_source.map(lambda x: dep_code.get(normaliser(x)) if isinstance(x, str) else None)
    ref = geo.referentiel()
    cand = ref.dropna(subset=['EPCI']).drop_duplicates(['DEP', 'EPCI'])[['DEP', 'EPCI', 'LIBEPCI']]
    cand['cle'] = cand.LIBEPCI.map(normaliser)
    idx = {}
    for r in cand.itertuples():
        idx[(r.DEP, r.cle)] = None if (r.DEP, r.cle) in idx and idx[(r.DEP, r.cle)] != r.EPCI else r.EPCI
    d['code'], d['appariement'] = None, None
    m = d.niveau == 'DEP'; d.loc[m, 'code'] = d.loc[m, 'dep']
    m = d.niveau == 'EPCI'
    res = [code_epci(dp, n, idx) for dp, n in zip(d.loc[m, 'dep'], d.loc[m, 'nom_source'])]
    d.loc[m, 'code'] = [c for c, _ in res]; d.loc[m, 'appariement'] = [a for _, a in res]
    d.loc[d.niveau == 'FRANCE', 'code'] = 'FR'
    lib = cand.drop_duplicates('EPCI').set_index('EPCI').LIBEPCI
    for r in d[d.appariement.fillna('').str.startswith('proche')].itertuples():
        print(f'    nom proche : {r.dep} « {r.nom_source} » -> {r.code} {lib[r.code]} {r.appariement}')
    sans = d[d.code.isna() & ~d.nom_source.isin(['Autres', 'Commune sans epci'])]
    print(f"{int((d.niveau == 'DEP').sum())} départements, {int((d.niveau == 'EPCI').sum())} lignes d'EPCI, "
          f"{len(sans)} nom(s) d'EPCI sans code (EPCI fusionné ou renommé depuis : laissé vide) :", flush=True)
    for r in sans.itertuples():
        print('   ', r.niveau, r.dep, r.nom_source, r.demandes_fin)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    cols = ['niveau', 'code', 'dep', 'nom_source', 'departement_source', 'appariement', 'periode', 'donnees_du'] + list(COLS.values())
    d[cols].to_csv(SORTIE, index=False, encoding='utf-8', lineterminator='\n')
    print('écrit :', SORTIE)


if __name__ == '__main__':
    main()
