# -*- coding: utf-8 -*-
"""Génère le projet Power BI (format PBIP, modèle en TMDL, rapport en PBIR) de la restitution globale.

    python outils/generer_pbip.py             (depuis powerbi/restitution_globale ; refuse d'écraser un projet existant)
    python outils/generer_pbip.py --rapport   (refait seulement le rapport, Desktop fermé ; modèle et données gardés)
    python outils/generer_pbip.py --forcer    (régénère tout : modifications faites dans Desktop perdues, actualiser ensuite)
    python outils/generer_pbip.py --forcer --local   (essai avant publication : requêtes sur les fichiers locaux de
                                              docs/data/powerbi ; régénérer sans --local une fois la base publiée)

Le rapport se modifie dans outils/rapport.py puis --rapport (pas dans Desktop : ce serait perdu à la génération suivante).
Lit les en-têtes des fichiers de besoins-logement/docs/data/powerbi (produits par pipeline/powerbi.py) pour typer les colonnes.
Les requêtes Power Query lisent les fichiers publiés sur GitHub Pages, à une adresse écrite en clair."""
import csv, gzip, json, os, re, shutil, sys, uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesures as M
import rapport

ICI = Path(__file__).resolve().parent
PROJET = ICI.parent
RACINE = PROJET.parents[1]
# données : dans le dépôt GitHub (powerbi/restitution_globale -> docs/data/powerbi), sinon à côté du dépôt ; essai : BESOINS_DONNEES
DONNEES = Path(os.environ.get('BESOINS_DONNEES') or next((d for d in (RACINE / 'docs' / 'data' / 'powerbi', RACINE / 'besoins-logement' / 'docs' / 'data' / 'powerbi')
                                                          if d.exists()), RACINE / 'docs' / 'data' / 'powerbi'))
NOM = 'restitution_globale'
ADRESSE = 'https://besoins-logement.github.io/besoins-logement/data/powerbi/'
SM = PROJET / f'{NOM}.SemanticModel'
NS = uuid.UUID('6f1c2d9e-3b5a-4c71-9a0e-8d2f4b6c1e37')


def guid(*cles):
    return str(uuid.uuid5(NS, '|'.join(cles)))


def q(nom):
    """Nom d'objet TMDL : entre apostrophes s'il contient autre chose que lettres, chiffres, soulignés."""
    return nom if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', nom) else "'" + nom.replace("'", "''") + "'"


def bloc(texte, n):
    """Indente un texte de plusieurs lignes de n tabulations."""
    return '\n'.join(('\t' * n + l) if l.strip() else '' for l in texte.split('\n'))


def doc(desc, n):
    return ''.join('\t' * n + '/// ' + l + '\n' for l in desc.split('\n')) if desc else ''


# ------------------------------------------------------------------------------------------------- tables importées
# fichier -> (table, {colonne: type M}) ; type par défaut : nombre décimal
TEXTE, ENTIER, NOMBRE, DATE = 'type text', 'Int64.Type', 'type number', 'type date'
# v7 : le besoin par scénario est publié dans besoins_periode_scenarios (besoins_periode : scénario haut seul, pour le modèle v4)
FICHIER_BP = 'besoins_periode_scenarios' if (DONNEES / 'besoins_periode_scenarios.csv.gz').exists() else 'besoins_periode'
TYPES = {
    'territoires': ('Territoires', {'ordre_niveau': ENTIER, 'nb_communes': ENTIER}, TEXTE),
    'indicateurs': ('Indicateurs', {'id': TEXTE, 'conclusion_2030_2040': TEXTE, 'classe_2030_2040': ENTIER}, NOMBRE),
    FICHIER_BP: ('Besoins_periode', {'id': TEXTE, 'periode': TEXTE, 'scenario': TEXTE}, NOMBRE),
    'series': ('Series', {'id': TEXTE, 'serie': TEXTE, 'annee': ENTIER}, NOMBRE),
    'repartitions': ('Repartitions', {'id': TEXTE, 'repartition': TEXTE, 'modalite': TEXTE, 'ordre': ENTIER, 'affiche': ENTIER}, NOMBRE),
    'meta': ('Meta', {'date': DATE}, TEXTE),
    'correspondance': ('Correspondance', {}, TEXTE),
    'communes': ('Communes', {'menages': NOMBRE, 'evolution_menages': NOMBRE, 'prix_m2': NOMBRE}, TEXTE),
}
TOM = {TEXTE: 'string', ENTIER: 'int64', NOMBRE: 'double', DATE: 'dateTime'}
DESCRIPTIONS = {
    'Territoires': "Un territoire par ligne (France, régions, départements, zones d'emploi, EPCI) : hiérarchie et territoire parent de comparaison.",
    'Indicateurs': "Indicateurs du rapport sous des noms stables (sans année) ; millésimes et définitions dans Correspondance.",
    'Besoins_periode': "Besoin en construction et ses composantes, par territoire, par décennie et par scénario du SDES (toujours filtrer "
                       "le scénario : mesure « Scénario choisi », haut par défaut).",
    'Series': "Séries annuelles : logements commencés et autorisés, prix au m², population, ménages.",
    'Repartitions': "Répartitions pour les barres empilées ou groupées (composition des ménages, âge, taille, pièces, occupation, statut, DPE, revenus, profils, zonages).",
    'Meta': "Date de mise à jour de la base et millésime de chaque source.",
    'Correspondance': "Nom stable, colonne de la base, millésime, libellés, définition et source de chaque indicateur (info-bulles et libellés).",
    'Communes': "Communes de la carte de la page Où (quand un EPCI est choisi) : ménages, évolution annuelle des ménages 2012-2023, "
                "prix médian au m² des maisons (DVF). Table sans relation ; le besoin n'est pas calculé à la commune.",
}
CACHEES = {'Indicateurs': 'toutes', 'Besoins_periode': {'id', 'besoin_construction', 'besoin_avant_vacants', 'menages', 'fluidite',
           'residences_secondaires', 'renouvellement', 'mal_logement', 'vacants_mobilises'},
           'Series': {'id', 'valeur'}, 'Repartitions': {'id', 'valeur', 'affiche'}, 'Communes': 'toutes'}
TRI = {('Territoires', 'niveau'): 'ordre_niveau', ('Repartitions', 'modalite'): 'ordre'}


def entetes(fichier):
    with gzip.open(DONNEES / f'{fichier}.csv.gz', 'rt', encoding='utf-8') as f:
        return next(csv.reader(f, delimiter=';'))


LOCAL = '--local' in sys.argv   # essai avant publication : fichiers locaux au lieu de GitHub Pages


def requete_m(fichier, cols):
    url = f'{ADRESSE}{fichier}.csv.gz'
    acces = f'File.Contents("{DONNEES / f"{fichier}.csv.gz"}")' if LOCAL else f'Web.Contents("{url}")'
    types = ', '.join(f'{{"{c}", {t}}}' for c, t in cols)
    return (f'let\n'
            f'    Source = Csv.Document(Binary.Decompress({acces}, Compression.GZip),[Delimiter = ";", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),\n'
            f'    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),\n'
            f'    Types = Table.TransformColumnTypes(Entetes, {{{types}}}, "en-US")\n'
            f'in\n'
            f'    Types')


def table_importee(fichier):
    table, special, defaut = TYPES[fichier]
    cols = [(c, special.get(c, defaut)) for c in entetes(fichier)]
    cachees = CACHEES.get(table, set())
    t = doc(DESCRIPTIONS[table], 0) + f'table {q(table)}\n\tlineageTag: {guid(table)}\n\n'
    for c, ty in cols:
        t += f'\tcolumn {q(c)}\n\t\tdataType: {TOM[ty]}\n'
        if ty == NOMBRE: t += '\t\tformatString: #,0.##\n'
        if ty == ENTIER: t += '\t\tformatString: 0\n'
        if ty == DATE: t += '\t\tformatString: d mmmm yyyy\n'
        if cachees == 'toutes' or c in cachees: t += '\t\tisHidden\n'
        t += f'\t\tlineageTag: {guid(table, c)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n'
        if (table, c) in TRI: t += f'\t\tsortByColumn: {TRI[(table, c)]}\n'
        t += '\n\t\tannotation SummarizationSetBy = Automatic\n\n'
    t += f'\tpartition {q(table)} = m\n\t\tmode: import\n\t\tsource =\n{bloc(requete_m(fichier, cols), 4)}\n\n'
    t += '\tannotation PBI_ResultType = Table\n'
    return table, t


# ----------------------------------------------------------------------------------------------- tables calculées
def table_calculee(nom, desc, colonnes, expr, cachee=False, calcul=None, tri=None):
    """colonnes : [(nom, type TOM, format, caché)] ; calcul : [(nom, type, expression DAX)] colonnes calculées."""
    t = doc(desc, 0) + f'table {q(nom)}\n\tlineageTag: {guid(nom)}\n\n'
    for c, ty, fmt, cache in colonnes:
        t += f'\tcolumn {q(c)}\n\t\tdataType: {ty}\n'
        if fmt: t += f'\t\tformatString: {fmt}\n'
        if cache or cachee: t += '\t\tisHidden\n'
        t += f'\t\tlineageTag: {guid(nom, c)}\n\t\tsummarizeBy: none\n\t\tisNameInferred\n\t\tsourceColumn: [{c}]\n'
        if tri and c in tri: t += f'\t\tsortByColumn: {q(tri[c])}\n'
        t += '\n\t\tannotation SummarizationSetBy = Automatic\n\n'
    for c, ty, e in calcul or []:
        t += f'\tcolumn {q(c)} =\n{bloc(e, 3)}\n\t\tdataType: {ty}\n\t\tlineageTag: {guid(nom, c)}\n\t\tsummarizeBy: none\n'
        if tri and c in tri: t += f'\t\tsortByColumn: {q(tri[c])}\n'
        t += '\n\t\tannotation SummarizationSetBy = Automatic\n\n'
    t += f'\tpartition {q(nom)} = calculated\n\t\tmode: import\n\t\tsource =\n{bloc(expr, 4)}\n\n'
    t += '\tannotation PBI_Id = ' + guid(nom, 'pbi').replace('-', '') + '\n'
    return nom, t


def parametre_de_champ(nom, desc, lignes):
    """Paramètre de champ (même structure que ceux créés par Power BI Desktop) : lignes = [(libellé, mesure)]."""
    t = doc(desc, 0) + f'table {q(nom)}\n\tlineageTag: {guid(nom)}\n\n'
    t += (f'\tcolumn {q(nom)}\n\t\tdataType: string\n\t\tlineageTag: {guid(nom, "v1")}\n\t\tsummarizeBy: none\n\t\tsourceColumn: [Value1]\n'
          f'\t\tsortByColumn: {q(nom + " Ordre")}\n\n\t\trelatedColumnDetails\n\t\t\tgroupByColumn: {q(nom + " Champs")}\n\n'
          f'\t\tannotation SummarizationSetBy = Automatic\n\n')
    t += (f'\tcolumn {q(nom + " Champs")}\n\t\tdataType: string\n\t\tisHidden\n\t\tlineageTag: {guid(nom, "v2")}\n\t\tsummarizeBy: none\n'
          f'\t\tsourceColumn: [Value2]\n\t\tsortByColumn: {q(nom + " Ordre")}\n\n'
          f'\t\textendedProperty ParameterMetadata =\n\t\t\t\t{{\n\t\t\t\t  "version": 3,\n\t\t\t\t  "kind": 2\n\t\t\t\t}}\n\n'
          f'\t\tannotation SummarizationSetBy = Automatic\n\n')
    t += (f'\tcolumn {q(nom + " Ordre")}\n\t\tdataType: int64\n\t\tformatString: 0\n\t\tisHidden\n\t\tlineageTag: {guid(nom, "v3")}\n'
          f'\t\tsummarizeBy: none\n\t\tsourceColumn: [Value3]\n\n\t\tannotation SummarizationSetBy = Automatic\n\n')
    corps = ',\n'.join(f'    ("{lib}", NAMEOF(\'Mesures\'[{mes}]), {i})' for i, (lib, mes) in enumerate(lignes))
    t += f'\tpartition {q(nom)} = calculated\n\t\tmode: import\n\t\tsource =\n{bloc("{" + chr(10) + corps + chr(10) + "}", 4)}\n\n'
    t += '\tannotation PBI_Id = ' + guid(nom, 'pbi').replace('-', '') + '\n'
    return nom, t


FICHE = [  # (ordre, clé, libellé avec millésimes)
    (1, 'population', '"Population " & {population}'),
    (2, 'evo_population', '"Évolution de la population par an (" & {population_debut} & "-" & {population} & ")"'),
    (3, 'evo_menages', '"Évolution des ménages par an (" & {menages_debut} & "-" & {menages} & ")"'),
    (4, 'taille_menages', '"Personnes par ménage (" & {menages} & ")"'),
    (5, 'part_maisons', '"Part des maisons dans les logements (" & {logements} & ")"'),
    (6, 'part_vacants', '"Part des logements vacants (" & {logements} & ")"'),
    (7, 'part_rs', '"Part des résidences secondaires (" & {logements} & ")"'),
    (8, 'prix_maison', '"Prix médian au m² d\'une maison (" & {prix_m2_maison} & ")"'),
    (9, 'prix_appartement', '"Prix médian au m² d\'un appartement (" & {prix_m2_appartement} & ")"'),
    (10, 'loyer_appartement', '"Loyer d\'annonce au m² d\'un appartement (" & {loyer_m2_appartement} & ")"'),
    (11, 'niveau_vie', '"Niveau de vie médian (" & {niveau_vie_median} & ")"'),
    (12, 'pauvrete', '"Taux de pauvreté (" & {taux_pauvrete} & ")"'),
]


def tables_calculees():
    out = []
    out.append(table_calculee('Periode', "Décennie choisie (segment « Période ») ; 2030-2040 par défaut. Table sans relation.",
                              [('Periode', 'string', None, False), ('Ordre', 'int64', '0', True), ('Libelle court', 'string', None, False)],
                              'DATATABLE("Periode", STRING, "Ordre", INTEGER, "Libelle court", STRING,\n'
                              '    {{"2020-2030", 1, "2020-30"}, {"2030-2040", 2, "2030-40"}, {"2040-2050", 3, "2040-50"}})',
                              tri={'Periode': 'Ordre', 'Libelle court': 'Ordre'}))
    out.append(table_calculee('Type_besoin', "Besoin par an ou cumulé sur 10 ans (segment « Besoin »). Table sans relation.",
                              [('Type de besoin', 'string', None, False), ('Facteur', 'int64', '0', True), ('Ordre', 'int64', '0', True)],
                              'DATATABLE("Type de besoin", STRING, "Facteur", INTEGER, "Ordre", INTEGER,\n'
                              '    {{"Par an", 1, 1}, {"Cumulé sur 10 ans", 10, 2}})', tri={'Type de besoin': 'Ordre'}))
    out.append(table_calculee('Niveau', "Niveaux géographiques ; sert au niveau affiché de la page « Où » (signets). Table sans relation.",
                              [('Niveau', 'string', None, False), ('Ordre', 'int64', '0', True), ('Pluriel', 'string', None, True),
                               ('Afficher', 'string', None, False), ('Feminin', 'int64', '0', True)],
                              'DATATABLE("Niveau", STRING, "Ordre", INTEGER, "Pluriel", STRING, "Afficher", STRING, "Feminin", INTEGER, {\n'
                              '    {"France", 1, "France", "France", 1},\n    {"Région", 2, "régions", "Régions", 1},\n'
                              '    {"Département", 3, "départements", "Départements", 0},\n'
                              '    {"Zone d\'emploi", 4, "zones d\'emploi", "Zones d\'emploi", 1},\n    {"EPCI", 5, "EPCI", "EPCI", 0}})',
                              tri={'Niveau': 'Ordre', 'Afficher': 'Ordre'}))
    out.append(table_calculee('Comparaison', "Lignes des comparaisons : 1 territoire choisi, 2 territoire parent, 3 France. Table sans relation.",
                              [('Ordre', 'int64', '0', False), ('Ligne', 'string', None, False)],
                              'DATATABLE("Ordre", INTEGER, "Ligne", STRING, {{1, "Territoire"}, {2, "Parent"}, {3, "France"}})',
                              tri={'Ligne': 'Ordre'}))
    lib = 'SWITCH(Fiche_indicateurs[Cle],\n' + ',\n'.join(
        f'    "{c}", ' + re.sub(r'\{(\w+)\}', lambda x: M.mil('indicateurs', x.group(1)), e) for _, c, e in FICHE) + ')'
    out.append(table_calculee('Fiche_indicateurs', "Les douze indicateurs du tableau comparé de la fiche territoire ; libellés avec millésime lus dans Correspondance.",
                              [('Ordre', 'int64', '0', True), ('Cle', 'string', None, True)],
                              'DATATABLE("Ordre", INTEGER, "Cle", STRING, {\n' + ',\n'.join(f'    {{{o}, "{c}"}}' for o, c, _ in FICHE) + '})',
                              calcul=[('Indicateur', 'string', lib)], tri={'Indicateur': 'Ordre'}))
    out.append(table_calculee('Controles', "Chiffres de contrôle de la base (France) et valeur attendue ; page masquée « Contrôle ».",
                              [('Ordre', 'int64', '0', False), ('Controle', 'string', None, False), ('Attendu', 'int64', '#,0', False)],
                              'DATATABLE("Ordre", INTEGER, "Controle", STRING, "Attendu", INTEGER, {\n'
                              + ',\n'.join(f'    {{{o}, "{l}", {a}}}' for o, l, a, _ in M.CONTROLES) + '})',
                              tri={'Controle': 'Ordre'}))
    out.append(table_calculee('Carte_territoires',
                              "Territoires des cartes et des listes (priorités, classements) : copie sans relation de Territoires (hors "
                              "France), pour montrer tous les territoires d'un périmètre quel que soit le territoire choisi dans le panneau ; "
                              "plus les communes (niveau « Commune », carte de la page Où). epci_dep : nombre d'EPCI dont le département "
                              "du territoire est le département principal (calculé une fois, lu par les mesures des cartes).",
                              [('id', 'string', None, False), ('niveau', 'string', None, False), ('nom', 'string', None, False),
                               ('id_region', 'string', None, False), ('id_departement', 'string', None, False),
                               ('nom_departement', 'string', None, False), ('departements', 'string', None, True),
                               ('id_epci', 'string', None, True), ('epci_dep', 'int64', '0', True)],
                              'UNION(\n'
                              '    SELECTCOLUMNS(FILTER(Territoires, Territoires[niveau] <> "France"),\n'
                              '        "id", Territoires[id], "niveau", Territoires[niveau], "nom", Territoires[nom],\n'
                              '        "id_region", Territoires[id_region], "id_departement", Territoires[id_departement],\n'
                              '        "nom_departement", Territoires[nom_departement], "departements", Territoires[departements], "id_epci", "",\n'
                              '        "epci_dep", VAR _d = Territoires[id_departement] RETURN\n'
                              '            COUNTROWS(FILTER(ALL(Territoires), Territoires[niveau] = "EPCI" && Territoires[id_departement] = _d)) + 0),\n'
                              '    SELECTCOLUMNS(Communes,\n'
                              '        "id", Communes[id], "niveau", "Commune", "nom", Communes[nom],\n'
                              '        "id_region", Communes[id_region], "id_departement", Communes[id_departement],\n'
                              '        "nom_departement", LOOKUPVALUE(Territoires[nom], Territoires[id], Communes[id_departement]),\n'
                              '        "departements", "", "id_epci", Communes[id_epci], "epci_dep", 0))'))
    # restitution v4 : tables de libellés des graphiques et paramètres modifiables
    out.append(table_calculee('Produits', "Les cinq produits de « Quels produits ? » (page En synthèse), dans l'ordre du graphique.",
                              [('Ordre', 'int64', '0', True), ('Produit', 'string', None, False), ('Detail', 'string', None, False)],
                              'DATATABLE("Ordre", INTEGER, "Produit", STRING, "Detail", STRING, {\n'
                              + ',\n'.join(f'    {{{i}, "{p}", "{d}"}}' for i, (p, d, _, _) in enumerate(M.PRODUITS, 1)) + '})',
                              tri={'Produit': 'Ordre'}))
    out.append(table_calculee('Tailles', "Tailles de logement de « Quelle taille ? » (page En synthèse) et taille de ménage associée.",
                              [('Ordre', 'int64', '0', True), ('Taille', 'string', None, False), ('Menage', 'string', None, False)],
                              'DATATABLE("Ordre", INTEGER, "Taille", STRING, "Menage", STRING, {\n'
                              + ',\n'.join(f'    {{{i}, "{t}", "{mn}"}}' for i, (t, mn, _) in enumerate(M.TAILLES_LOG, 1)) + '})',
                              tri={'Taille': 'Ordre'}))
    out.append(table_calculee('Composantes', "Lignes du tableau « De quoi est fait le besoin ? » (page Demain).",
                              [('Ordre', 'int64', '0', True), ('Composante', 'string', None, False), ('Cle', 'string', None, True)],
                              'DATATABLE("Ordre", INTEGER, "Composante", STRING, "Cle", STRING, {\n'
                              + ',\n'.join(f'    {{{i}, "{l}", "{c}"}}' for i, (l, c) in enumerate(M.COMPOSANTES_TABLEAU, 1)) + '})',
                              tri={'Composante': 'Ordre'}))
    # v5 (A11) : ordre et unité pour la page Paramètres ; « Valeur affichée » suit la valeur si on la change
    unites = getattr(M, 'UNITES_PARAMETRES', {})
    out.append(table_calculee('Parametres', "Paramètres modifiables : plafonds de ressources 2026, prix PSLA, calage et solvabilité de la "
                              "restitution v5 (changer la valeur ici, pas dans les mesures ; la page Paramètres les liste).",
                              [('Ordre', 'int64', '0', True), ('Cle', 'string', None, False), ('Libelle', 'string', None, False),
                               ('Valeur', 'double', '#,0.###', False), ('Unite', 'string', None, True)],
                              'DATATABLE("Ordre", INTEGER, "Cle", STRING, "Libelle", STRING, "Valeur", DOUBLE, "Unite", STRING, {\n'
                              + ',\n'.join(f'    {{{i}, "{c}", "{l}", {v}, "{unites.get(c, "")}"}}' for i, (c, l, v) in enumerate(M.PARAMETRES, 1)) + '})',
                              # v7 (V4) : « 90 % » et « 2 », pas « 90, % » ni « 2, » (pas de virgule finale pour un entier)
                              calcul=[('Valeur affichée', 'string',
                                       'VAR _v = Parametres[Valeur] VAR _p = _v * 100 '
                                       'RETURN SWITCH(Parametres[Unite], "%", IF(ROUND(_p, 1) = INT(_p), FORMAT(_p, "0", "fr-FR"), FORMAT(_p, "0.0", "fr-FR")) & " %", '
                                       '"€", FORMAT(_v, "#,0", "fr-FR") & " €", "€/m²", FORMAT(_v, "#,0", "fr-FR") & " €/m²", '
                                       '"ans", FORMAT(_v, "0", "fr-FR") & " ans", "année", FORMAT(_v, "0"), '
                                       'IF(ROUND(_v, 3) = INT(_v), FORMAT(_v, "#,0", "fr-FR"), FORMAT(_v, "#,0.0##", "fr-FR")))')],
                              tri={'Libelle': 'Ordre'}))
    # v7b (21 décembre 2026) : parts par département (produits de la région et de la France = somme des départements)
    for nom_, desc_, cols_, expr_ in getattr(M, 'TABLES_CALCULEES_V7', []):
        out.append(table_calculee(nom_, desc_, cols_, expr_, cachee=True))
    # restitution v5 (lot B1) : scénario de population du SDES, segment du panneau (table sans relation ; haut par défaut)
    if getattr(M, 'SCENARIOS', False):
        out.append(table_calculee('Scénario', "Scénario de population du SDES (segment « Scénario » du panneau) ; haut par défaut, comme la CERC. "
                                  "Table sans relation : les mesures filtrent Besoins_periode par la mesure « Scénario choisi ».",
                                  [('Ordre', 'int64', '0', True), ('Scenario', 'string', None, False), ('Cle', 'string', None, True)],
                                  'DATATABLE("Ordre", INTEGER, "Scenario", STRING, "Cle", STRING, {{1, "Haut", "haut"}, {2, "Central", "central"}, '
                                  '{3, "Bas", "bas"}})', tri={'Scenario': 'Ordre'}))
    # restitution v5 (A7) : pastilles des cartes (tables sans relation)
    out.append(table_calculee('Vue carte', "Vue des cartes des pages Où et En synthèse : le territoire parmi ses voisins (par défaut) ou découpé.",
                              [('Ordre', 'int64', '0', True), ('Vue', 'string', None, False)],
                              'DATATABLE("Ordre", INTEGER, "Vue", STRING, {{1, "Voisins"}, {2, "Découpage"}})', tri={'Vue': 'Ordre'}))
    out.append(table_calculee('Tri carte', "Tri du classement de la page Où et de la liste « Où construire en priorité ? ».",
                              [('Ordre', 'int64', '0', True), ('Tri', 'string', None, False)],
                              'DATATABLE("Ordre", INTEGER, "Tri", STRING, {{1, "Manque / an"}, {2, "Pour 1 000 ménages"}})',
                              tri={'Tri': 'Ordre'}))
    out.append(parametre_de_champ('Indicateur carte', "Paramètre de champ : indicateur qui colore les cartes (« Colorer selon »).",
                                  [('Conclusion', 'Classe'), ('Couverture', 'Couverture'), ('Besoin pour 1 000 ménages', 'Besoin pour 1 000 ménages'),
                                   ('Manque par an', 'Manque')]))
    out.append(parametre_de_champ('Tri classement', "Paramètre de champ : indicateur qui trie le classement de la page « Où » (manque par an par défaut).",
                                  [('Manque par an', 'Manque'), ('Besoin pour 1 000 ménages', 'Besoin pour 1 000 ménages'), ('Couverture', 'Couverture'),
                                   ('Besoin', 'Besoin')]))
    return out


def table_mesures():
    t = doc("Toutes les mesures du rapport, rangées par page dans des dossiers d'affichage.", 0)
    t += f'table Mesures\n\tlineageTag: {guid("Mesures")}\n\n'
    for dossier, nom, expr, fmt, desc in M.MESURES:
        t += doc(desc, 1)
        if '\n' in expr:
            t += f'\tmeasure {q(nom)} =\n{bloc(expr, 3)}\n'
        else:
            t += f'\tmeasure {q(nom)} = {expr}\n'
        if fmt: t += f'\t\tformatString: {fmt}\n'
        t += f'\t\tdisplayFolder: {dossier}\n\t\tlineageTag: {guid("Mesures", nom)}\n'
        if nom == 'Pictogramme classe': t += '\t\tdataCategory: ImageUrl\n'
        t += '\n'
    t += (f'\tcolumn Colonne\n\t\tdataType: int64\n\t\tformatString: 0\n\t\tisHidden\n\t\tlineageTag: {guid("Mesures", "colonne")}\n'
          f'\t\tsummarizeBy: none\n\t\tisNameInferred\n\t\tsourceColumn: [Colonne]\n\n\t\tannotation SummarizationSetBy = Automatic\n\n')
    t += '\tpartition Mesures = calculated\n\t\tmode: import\n\t\tsource = ROW("Colonne", 0)\n\n'
    t += '\tannotation PBI_Id = ' + guid('Mesures', 'pbi').replace('-', '') + '\n'
    return 'Mesures', t


def ecrire_modele():
    d = SM / 'definition'
    (d / 'tables').mkdir(parents=True, exist_ok=True)
    tables = [table_importee(f) for f in TYPES] + tables_calculees() + [table_mesures()]
    for nom, txt in tables:
        (d / 'tables' / f'{nom}.tmdl').write_text(txt, encoding='utf-8', newline='\n')
    ordre = ['Adresse_base'] + [TYPES[f][0] for f in TYPES]
    (d / 'database.tmdl').write_text('database\n\tcompatibilityLevel: 1600\n\n', encoding='utf-8', newline='\n')
    mod = ('model Model\n\tculture: fr-FR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n'
           '\tsourceQueryCulture: fr-FR\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n'
           f'annotation PBI_QueryOrder = {json.dumps(ordre, ensure_ascii=False)}\n\n'
           'annotation __PBI_TimeIntelligenceEnabled = 0\n\n'
           'annotation PBI_ProTooling = ["DevMode"]\n\n')
    mod += ''.join(f'ref table {q(n)}\n' for n, _ in tables)
    (d / 'model.tmdl').write_text(mod, encoding='utf-8', newline='\n')
    exp = (doc("Adresse des fichiers du rapport sur GitHub Pages. Documentation seulement : les requêtes gardent l'adresse écrite en clair, "
               "sinon l'actualisation planifiée échoue dans le service Power BI.", 0)
           + f'expression Adresse_base = "{ADRESSE}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n'
           f'\tlineageTag: {guid("Adresse_base")}\n\n\tannotation PBI_ResultType = Text\n')
    (d / 'expressions.tmdl').write_text(exp, encoding='utf-8', newline='\n')
    rel = ''
    for t in ['Indicateurs', 'Besoins_periode', 'Series', 'Repartitions']:
        rel += f'relationship {guid("rel", t)}\n\tfromColumn: {t}.id\n\ttoColumn: Territoires.id\n\n'
    (d / 'relationships.tmdl').write_text(rel, encoding='utf-8', newline='\n')
    (SM / 'definition.pbism').write_text(json.dumps({
        '$schema': 'https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json',
        'version': '4.0', 'settings': {}}, indent=2), encoding='utf-8', newline='\n')
    (SM / '.platform').write_text(json.dumps({
        '$schema': 'https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json',
        'metadata': {'type': 'SemanticModel', 'displayName': NOM}, 'config': {'version': '2.0', 'logicalId': guid('sm')}}, indent=2),
        encoding='utf-8', newline='\n')
    return [n for n, _ in tables]


def desktop_ouvert():
    import subprocess
    r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq PBIDesktop.exe', '/NH'], capture_output=True, text=True)
    return 'pbidesktop' in r.stdout.lower()


def refaire_rapport():
    """Refait seulement le rapport (pages, visuels, thème, contours, miniatures) ; le modèle et ses données en cache restent."""
    if desktop_ouvert():
        sys.exit('Power BI Desktop est ouvert : le fermer d’abord (il réécrirait l’ancien rapport en enregistrant).')
    rap = PROJET / f'{NOM}.Report'
    copie = PROJET.parent / f'{NOM}.Report.avant'
    if copie.exists(): shutil.rmtree(copie)
    if rap.exists(): shutil.copytree(rap, copie); shutil.rmtree(rap)
    n = rapport.ecrire(PROJET, NOM)
    print(f'Rapport refait : {n} visuels ; version précédente copiée dans {copie}')


def main():
    if '--rapport' in sys.argv:
        return refaire_rapport()
    forcer = '--forcer' in sys.argv
    if (SM.exists() or (PROJET / f'{NOM}.Report').exists()) and not forcer:
        sys.exit(f'Le projet existe déjà dans {PROJET} : relancer avec --forcer pour tout régénérer (les modifications faites dans Desktop seront perdues).')
    for p in [SM, PROJET / f'{NOM}.Report']:
        if p.exists(): shutil.rmtree(p)
    tables = ecrire_modele()
    rapport.ecrire(PROJET, NOM)
    (PROJET / f'{NOM}.pbip').write_text(json.dumps({
        '$schema': 'https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json',
        'version': '1.0', 'artifacts': [{'report': {'path': f'{NOM}.Report'}}], 'settings': {'enableAutoRecovery': True}}, indent=2),
        encoding='utf-8', newline='\n')
    (PROJET / '.gitignore').write_text('**/.pbi/localSettings.json\n**/.pbi/cache.abf\n', encoding='utf-8', newline='\n')
    print(f'{len(tables)} tables, {len(M.MESURES)} mesures ; projet écrit dans {PROJET}')


if __name__ == '__main__':
    main()
