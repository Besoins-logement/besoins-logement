# -*- coding: utf-8 -*-
"""Rapport complet au format PBIR : dix pages et une page masquée « Contrôle », chacune avec l'en-tête (logo, titre, date),
les onglets de navigation à pictogramme, le panneau de gauche synchronisé et la ligne « Vous regardez » ; selon la page,
la question, la conclusion ou la phrase « À retenir » (mesures), les visuels de données (cartes, graphiques, tableaux, cartes
Shape Map) et la ligne des sources. Pages construites dans visuels_<page>() d'après les maquettes de rapport/maquette.

Règles PBIR apprises en vérifiant dans Power BI Desktop (novembre 2026, version 2.159) :
- bouton : « show » d'un élément (texte, remplissage, contour, icône) dans une entrée sans sélecteur, le reste dans l'état
  { "id": "default" } (props_etat) ; sinon Power BI garde le bouton vide par défaut ;
- littéraux texte des filtres : apostrophes doublées (Zone d''emploi), sinon le visuel tombe en erreur ;
- Shape Map : contours en ressource « ShapeMap » du rapport, propriété shape.map.geoJson (type packaged), comme un fichier
  chargé à la main ; la carte par adresse (mapUrl) dépend d'un interrupteur interne de Power BI ;
- couleur « fx » par valeur : refusée par Power BI dès que le graphique a deux mesures en valeurs (d'où le graphique combiné
  du DPE) ; une série de ligne masquée (strokeShow=false) perd aussi ses marqueurs ; dans un graphique combiné, la ligne
  garde son propre axe même avec secShow=false : donner aux deux axes les mêmes bornes (end et secEnd en fx) ;
- tableau groupé par nom : les homonymes (Paris département et zone d'emploi) se fondent ; ajouter le code."""
import json, shutil
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
# dans le dépôt GitHub : maquette/ à côté du projet ; sinon le dossier rapport/maquette du poste
MAQUETTE = ICI.parent / 'maquette' if (ICI.parent / 'maquette').exists() else RACINE / 'rapport' / 'maquette'
VERSIONS = {'visual': '2.4.0', 'report': '3.0.0', 'page': '2.0.0'}
SCH = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
THEME_BASE = 'CY26SU10'

VERT, GRIS, FOND, GRIS_CLAIR, BORDURE, BLEU = '#97C33D', '#515459', '#F5F5F5', '#A9ABAF', '#DCDDDE', '#005CCE'
W, H = 1920, 1080

# (nom technique, nom de la page, libellé de l'onglet, pictogramme, panneau, question, mesure « À retenir » ou conclusion, sources)
PAGES = [
    ('accueil', 'Accueil', 'Accueil', 'accueil', None, 'Combien de logements faut-il construire, où, pour qui et quand ?', None,
     'Données publiques de la base « Besoins en logement » (Procivis, Licence ouverte), mises à jour chaque mois : besoins-logement.github.io/besoins-logement'),
    ('combien_quand', 'Combien et quand', 'Combien, quand', 'combien_quand', 'complet',
     'Combien de logements faut-il construire chaque année, et à quel rythme jusqu’en 2050 ?', 'conclusion',
     'Sources : base « Besoins en logement » (Procivis, Licence ouverte), d’après SDES, Besoins en logements à horizon 2030, 2040 et 2050 '
     '(juin 2025), scénario haut, hypothèses de la CERC Auvergne-Rhône-Alpes ; Sitadel (SDES). Chiffres arrondis à la dizaine.'),
    ('ou', 'Où', 'Où', 'ou', 'ou', 'Où le besoin est-il couvert, et où manque-t-il des logements ?', None,
     'Sources : base « Besoins en logement » (Procivis, Licence ouverte), d’après SDES, Besoins en logements à horizon 2030, 2040 et 2050 '
     '(juin 2025), scénario haut, hypothèses de la CERC Auvergne-Rhône-Alpes ; Sitadel (SDES). Chiffres arrondis à la dizaine.'),
    ('fiche_territoire', 'Fiche territoire', 'Fiche territoire', 'fiche_territoire', 'fiche', 'Que faut-il retenir pour mon territoire ?',
     'conclusion_fiche',
     'Sources : base « Besoins en logement » (Procivis, Licence ouverte), d’après SDES (juin 2025, scénario haut, hypothèses de la CERC '
     'Auvergne-Rhône-Alpes) ; Sitadel (SDES) ; Insee (recensement, Filosofi) ; DGFiP (DVF) ; ANIL (carte des loyers). Chiffres arrondis à la dizaine.'),
    ('pour_qui', 'Pour qui', 'Pour qui', 'pour_qui', 'simple', 'Pour quels ménages faut-il construire ?', 'À retenir (Pour qui)',
     'Sources : Insee, recensements de la population ; profils de ménages de la base « Besoins en logement » ; besoin : SDES, scénario haut.'),
    ('quels_logements', 'Quels logements', 'Quels logements', 'quels_logements', 'simple', 'Quels logements, à quel prix, face à quels ménages ?',
     'À retenir (Quels logements)',
     'Sources : Insee, recensement ; SDES, Sitadel ; DGFiP, DVF ; ANIL, carte des loyers ; LOVAC ; zonages ABC et zones tendues.'),
    ('revenus', 'Revenus', 'Revenus', 'revenus', 'simple', 'Les ménages peuvent-ils se loger ?', 'À retenir (Revenus)',
     'Sources : Insee, Filosofi ; DGFiP, impôt sur le revenu par commune (IRCOM) ; CNAF ; DGFiP, DVF.'),
    ('emploi', 'Emploi', 'Emploi', 'emploi', 'simple', 'Le territoire attire-t-il des habitants et des emplois ?', 'À retenir (Emploi)',
     'Sources : Urssaf, emploi salarié privé au 31 décembre ; Insee, recensements et populations historiques ; ANCT, programme Territoires d’industrie.'),
    ('climat_risques', 'Climat et risques', 'Climat, risques', 'climat_risques', 'simple',
     'Où et comment construire face au climat et à la rénovation ?', 'À retenir (Climat)',
     'Sources : ADEME, DPE des logements existants ; CCR et ministère de l’Intérieur, arrêtés CatNat (GASPAR) ; liste des communes exposées '
     'au recul du trait de côte ; zonage climatique RE2020.'),
    ('methode', 'Méthode', 'Méthode', 'methode', None, 'D’où viennent les chiffres et comment les lire ?', None,
     'Rapport réalisé par la Procivis à partir de données publiques. Licence ouverte 2.0. Contact : équipe data de la Procivis.'),
]
SOUS_TITRES = {'accueil': 'Accueil', 'methode': 'Méthode et sources'}


# ------------------------------------------------------------------------------------------------- valeurs PBIR
def lit(v):
    if isinstance(v, bool): s = 'true' if v else 'false'
    elif isinstance(v, (int, float)): s = f'{v}D'
    else: s = "'" + str(v).replace("'", "''") + "'"
    return {'expr': {'Literal': {'Value': s}}}


def couleur(c):
    return {'solid': {'color': lit(c)}}


def ressource(nom):
    return {'expr': {'ResourcePackageItem': {'PackageName': 'RegisteredResources', 'PackageType': 1, 'ItemName': nom}}}


def colonne(table, col):
    return {'Column': {'Expression': {'SourceRef': {'Entity': table}}, 'Property': col}}


def mesure(nom):
    return {'Measure': {'Expression': {'SourceRef': {'Entity': 'Mesures'}}, 'Property': nom}}


def projection(champ):
    t = champ.get('Column') or champ.get('Measure')
    ent, prop = t['Expression']['SourceRef']['Entity'], t['Property']
    return {'field': champ, 'queryRef': f'{ent}.{prop}', 'nativeQueryRef': prop}


def props(**kw):
    return [{'properties': kw}]


def props_etat(show=None, **kw):
    """Propriétés d'un bouton : `show` vaut pour tous les états (entrée sans sélecteur, sinon Power BI l'ignore et garde
    l'affichage par défaut du bouton vide : contour gris, pas de texte) ; le reste vaut pour l'état par défaut."""
    l = [] if show is None else [{'properties': {'show': show}}]
    if kw: l.append({'properties': kw, 'selector': {'id': 'default'}})
    return l


def conteneur(fond=None, rayon=12, bordure=None):
    """Mise en forme du cadre du visuel : fond blanc à coins arrondis, ou transparent ; pas de titre, pas d'ombre."""
    o = {'title': props(show=lit(False)), 'dropShadow': props(show=lit(False)),
         'visualHeader': props(show=lit(False)), 'padding': props(top=lit(0), bottom=lit(0), left=lit(0), right=lit(0))}
    o['background'] = props(show=lit(True), color=couleur(fond), transparency=lit(0)) if fond else props(show=lit(False))
    o['border'] = props(show=lit(bool(bordure)), color=couleur(bordure or BORDURE), radius=lit(rayon), width=lit(1))
    return o


class Page:
    def __init__(self, nom):
        self.nom, self.visuels, self.z = nom, [], 0

    def ajouter(self, nom, x, y, w, h, visuel, cache=False, filtres=None):
        self.z += 1000
        v = {'$schema': SCH + 'visualContainer/2.4.0/schema.json', 'name': nom,
             'position': {'x': x, 'y': y, 'z': self.z, 'width': w, 'height': h, 'tabOrder': self.z}, 'visual': visuel}
        if filtres: v['filterConfig'] = {'filters': filtres}
        if cache: v['isHidden'] = True
        self.visuels.append(v)
        return nom


def texte(paragraphes, fond=None, rayon=12, align=None):
    """paragraphes : [[(texte, taille pt, gras, couleur)], ...] ; align : None (gauche), 'center' ou 'right'."""
    pars = []
    for runs in paragraphes:
        pars.append({'textRuns': [{'value': t, 'textStyle': {'fontFamily': 'Arial', 'fontSize': f'{s}pt', 'color': c,
                                                             **({'fontWeight': 'bold'} if b else {})}} for t, s, b, c in runs],
                     **({'horizontalTextAlignment': align} if align else {})})
    return {'visualType': 'textbox', 'objects': {'general': props(paragraphs=pars)}, 'visualContainerObjects': conteneur(fond, rayon)}


def cadre(fond='#FFFFFF', rayon=12):
    """Rectangle de fond (zone de texte vide sur fond blanc à coins arrondis)."""
    return texte([[('', 11, False, GRIS)]], fond=fond, rayon=rayon)


def texte_mesure(nom_mesure, taille=13, gras=False, coul=GRIS, align='left', fond=None, vertical='middle'):
    """Ligne de texte dynamique : bouton vide dont le texte est la valeur d'une mesure (texte aligné, sans action)."""
    return {'visualType': 'actionButton',
            'objects': {'icon': props_etat(show=lit(False)),
                        'outline': props_etat(show=lit(False)),
                        'fill': props_etat(show=lit(bool(fond)), fillColor=couleur(fond or '#FFFFFF'), transparency=lit(0)),
                        'text': props_etat(show=lit(True), text={'expr': mesure(nom_mesure)}, fontColor=couleur(coul),
                                           fontSize=lit(taille), fontFamily=lit('Arial'), bold=lit(gras),
                                           horizontalAlignment=lit(align), verticalAlignment=lit(vertical),
                                           leftMargin=lit(0), rightMargin=lit(0), topMargin=lit(0), bottomMargin=lit(0))},
            'visualContainerObjects': {**conteneur(None), 'visualLink': props(show=lit(False))}}


def forme_bouton(forme, arrondi=None):
    """Forme d'un bouton : le type de forme pour tous les états, et l'arrondi des coins dans l'état par défaut."""
    d = {'tileShape': lit(forme)}
    if arrondi is not None:
        d.update(roundEdge=lit(arrondi), rectangleRoundedCurve=lit(arrondi))
    return [{'properties': {'tileShape': lit(forme)}}, {'properties': d, 'selector': {'id': 'default'}}]


def bouton(libelle, lien=None, page_cible=None, actif=False, icone=None, taille=13, coul=None, fond=None, contour=True, forme='pill'):
    o = {'shape': forme_bouton(forme, 19 if forme == 'pill' else None),
         'fill': props_etat(show=lit(True), fillColor=couleur(fond or (VERT if actif else '#FFFFFF')), transparency=lit(0)),
         'outline': props_etat(show=lit(contour and not actif), lineColor=couleur(BORDURE), weight=lit(1), transparency=lit(0)),
         'text': props_etat(show=lit(True), text=lit(libelle), fontColor=couleur(coul or ('#FFFFFF' if actif else GRIS)),
                            fontSize=lit(taille), fontFamily=lit('Arial'), bold=lit(actif), horizontalAlignment=lit('center'),
                            verticalAlignment=lit('middle'))}
    if icone:
        o['icon'] = props_etat(show=lit(True), shapeType=lit('custom'),
                               image={'image': {'name': lit(icone), 'url': ressource(icone), 'scaling': lit('Fit')}},
                               placement=lit('left'), iconSize=lit(16), horizontalAlignment=lit('center'), verticalAlignment=lit('middle'))
    else:
        o['icon'] = props_etat(show=lit(False))
    link = {'show': lit(bool(lien))}
    if lien: link['type'] = lit(lien)
    if page_cible: link['navigationSection'] = lit(page_cible)
    return {'visualType': 'actionButton', 'objects': o, 'visualContainerObjects': {**conteneur(None), 'visualLink': props(**link)}}


def filtre_slicer(table, col, valeur):
    return {'filter': {'Version': 2, 'From': [{'Name': 't', 'Entity': table, 'Type': 0}],
                       'Where': [{'Condition': {'In': {'Expressions': [{'Column': {'Expression': {'SourceRef': {'Source': 't'}}, 'Property': col}}],
                                                       'Values': [[{'Literal': {'Value': "'" + valeur.replace("'", "''") + "'"}}]]}}}]}}


def segment(table, col, groupe=None, defaut=None, recherche=False, mode='Basic', unique=True, horizontal=False, taille=11):
    """Segment ; horizontal : pastilles côte à côte (renvoyées à la ligne si la hauteur le permet)."""
    general = {'orientation': lit(1 if horizontal else 0)}
    if recherche: general['selfFilterEnabled'] = lit(True)
    if defaut: general['filter'] = filtre_slicer(table, col, defaut)
    o = {'data': props(mode=lit(mode)), 'general': [{'properties': general}],
         'selection': props(singleSelect=lit(unique), strictSingleSelect=lit(unique), selectAllCheckboxEnabled=lit(False)),
         'header': props(show=lit(False)),
         'items': props(fontColor=couleur(GRIS), textSize=lit(taille), fontFamily=lit('Arial'), background=couleur('#FFFFFF'))}
    v = {'visualType': 'slicer',
         'query': {'queryState': {'Values': {'projections': [{**projection(colonne(table, col)), 'active': True}]}}},
         'objects': o, 'visualContainerObjects': conteneur(None)}
    if groupe: v['syncGroup'] = {'groupName': groupe, 'fieldChanges': True, 'filterChanges': True}
    return v


def puce(titre, taille=11):
    return texte([[('● ', taille, True, VERT), (titre, taille, True, GRIS)]])


# ------------------------------------------------------------------------------------------------- visuels de données
def fx(nom_mesure):
    """Valeur calculée par une mesure (mise en forme conditionnelle « fx »)."""
    return {'expr': mesure(nom_mesure)}


def couleur_fx(nom_mesure):
    return {'solid': {'color': fx(nom_mesure)}}


def proj(champ, nom_affiche=None):
    p = projection(champ)
    if nom_affiche: p['displayName'] = nom_affiche
    return p


def par_serie(nom_mesure, **kw):
    """Réglage propre à une série (mesure) d'un graphique."""
    return {'properties': kw, 'selector': {'metadata': f'Mesures.{nom_mesure}'}}


def litteral_requete(v):
    """Valeur d'un filtre : texte entre apostrophes (doublées à l'intérieur), entier suffixé L."""
    return f'{v}L' if isinstance(v, int) else "'" + v.replace("'", "''") + "'"


def filtre_visuel(nom, table, col, valeurs):
    return {'name': nom, 'field': colonne(table, col), 'type': 'Categorical', 'howCreated': 'User',
            'filter': {'Version': 2, 'From': [{'Name': 'f', 'Entity': table, 'Type': 0}],
                       'Where': [{'Condition': {'In': {'Expressions': [{'Column': {'Expression': {'SourceRef': {'Source': 'f'}}, 'Property': col}}],
                                                       'Values': [[{'Literal': {'Value': litteral_requete(v)}}] for v in valeurs]}}}]}}


def par_valeur(table, col, valeur, **kw):
    """Réglage propre à une valeur de légende (par exemple la couleur de « Personne seule »)."""
    return {'properties': kw, 'selector': {'data': [{'scopeId': {'Comparison': {
        'ComparisonKind': 0, 'Left': {'Column': {'Expression': {'SourceRef': {'Entity': table}}, 'Property': col}},
        'Right': {'Literal': {'Value': litteral_requete(valeur)}}}}}]}}


def barres(categorie, nom_mesure, nom_affiche, horizontal=True, coul=VERT, tri_valeur=False, unites=1, taille_libelles=11):
    """Barres (horizontales) ou colonnes simples d'une seule mesure, valeurs affichées au bout, sans axe des valeurs."""
    tri = ({'field': mesure(nom_mesure), 'direction': 'Descending'} if tri_valeur
           else {'field': categorie, 'direction': 'Ascending'})
    return {'visualType': 'clusteredBarChart' if horizontal else 'clusteredColumnChart',
            'query': {'queryState': {'Category': {'projections': [proj(categorie)]},
                                     'Y': {'projections': [proj(mesure(nom_mesure), nom_affiche)]}},
                      'sortDefinition': {'sort': [tri], 'isDefaultSort': True}},
            'objects': {
                'dataPoint': props(fill=couleur(coul)),
                'labels': props(show=lit(True), fontSize=lit(taille_libelles), bold=lit(True), color=couleur(GRIS), fontFamily=lit('Arial'),
                                labelDisplayUnits=lit(unites), labelPosition=lit('OutsideEnd')),
                'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False), start=lit(0)),
                'categoryAxis': axe_texte(show=lit(True), gridlineShow=lit(False), axisType=lit('Categorical')),
                'legend': props(show=lit(False))},
            'visualContainerObjects': conteneur(None)}


def filtre_mesure(nom, nom_mesure, valeur):
    """Filtre de visuel « la mesure vaut valeur » (mesure entière)."""
    return {'name': nom, 'field': mesure(nom_mesure), 'type': 'Advanced', 'howCreated': 'User',
            'filter': {'Version': 2, 'From': [{'Name': 'm', 'Entity': 'Mesures', 'Type': 0}],
                       'Where': [{'Condition': {'Comparison': {
                           'ComparisonKind': 0,
                           'Left': {'Measure': {'Expression': {'SourceRef': {'Source': 'm'}}, 'Property': nom_mesure}},
                           'Right': {'Literal': {'Value': f'{valeur}L'}}}}}]}}


def axe_texte(**kw):
    return props(**{'fontFamily': lit('Arial'), 'fontSize': lit(11), 'labelColor': couleur(GRIS), 'showAxisTitle': lit(False), **kw})


def carte_chiffre(nom_mesure, taille=20, coul=GRIS):
    """Carte (visuel Carte classique) : la valeur seule, sans libellé, sans unité d'affichage (192 450 et non 192 K)."""
    return {'visualType': 'card',
            'query': {'queryState': {'Values': {'projections': [projection(mesure(nom_mesure))]}}},
            'objects': {'labels': props(fontSize=lit(taille), bold=lit(True), color=couleur(coul), fontFamily=lit('Arial'),
                                        labelDisplayUnits=lit(1)),
                        'categoryLabels': props(show=lit(False))},
            'visualContainerObjects': conteneur(None)}


def image_mesure(nom_mesure):
    """Image dont l'adresse (ici une image SVG en data URI) est calculée par une mesure."""
    return {'visualType': 'image',
            'objects': {'image': props(sourceType=lit('imageUrl'), sourceUrl=fx(nom_mesure), fit=lit('Fit'))},
            'visualContainerObjects': conteneur(None)}


def operateur(symbole):
    """Rond gris foncé avec « + », « − » ou « = » en blanc (équation des composantes du besoin)."""
    return {'visualType': 'actionButton',
            'objects': {'shape': forme_bouton('oval'),
                        'fill': props_etat(show=lit(True), fillColor=couleur(GRIS), transparency=lit(0)),
                        'outline': props_etat(show=lit(False)),
                        'icon': props_etat(show=lit(False)),
                        'text': props_etat(show=lit(True), text=lit(symbole), fontColor=couleur('#FFFFFF'), fontSize=lit(20),
                                           fontFamily=lit('Arial'), bold=lit(True), horizontalAlignment=lit('center'),
                                           verticalAlignment=lit('middle'), leftMargin=lit(0), rightMargin=lit(0),
                                           topMargin=lit(0), bottomMargin=lit(0))},
            'visualContainerObjects': {**conteneur(None), 'visualLink': props(show=lit(False))}}


def titre_dynamique(p, nom, x, y, w, nom_mesure):
    """Titre de cartouche calculé par une mesure, précédé de la pastille verte."""
    p.ajouter(f'{nom}_pastille', x, y, 22, 28, texte([[('●', 13, True, VERT)]]))
    p.ajouter(nom, x + 20, y, w - 20, 28, texte_mesure(nom_mesure, 13, True, GRIS))


COMPOSANTES = [  # (mesure, titre, explication)
    ('Croissance des ménages', 'Croissance des ménages', 'Plus de ménages, souvent plus petits'),
    ('Fluidité du parc', 'Fluidité du parc', 'Logements libres pour déménager'),
    ('Résidences secondaires (besoin)', 'Résidences secondaires', 'Nouvelles résidences secondaires'),
    ('Renouvellement du parc', 'Renouvellement du parc', 'Logements démolis ou transformés à remplacer'),
    ('Résorption du mal-logement', 'Résorption du mal-logement', 'Ménages sans logement autonome, résorbés de 2027 à 2042'),
    ('Vacants remis sur le marché', 'Vacants remis sur le marché', 'Si la vacance est ramenée à 5 % par zone d’emploi'),
    ('Besoin', 'Besoin en construction', None),
]


def barres_decennies():
    """Besoin de chaque décennie (décennie choisie en vert foncé), construction actuelle en pointillés."""
    periode = colonne('Besoins_periode', 'periode')
    return {
        'visualType': 'clusteredColumnChart',
        'query': {'queryState': {'Category': {'projections': [proj(periode)]},
                                 'Y': {'projections': [proj(mesure('Besoin par décennie'), 'Besoin')]}},
                  'sortDefinition': {'sort': [{'field': periode, 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [{'properties': {'fill': couleur_fx('Couleur barre période')},
                           'selector': {'data': [{'dataViewWildcard': {'matchingOption': 1}}]}}],
            'labels': props(show=lit(True), fontSize=lit(13), bold=lit(True), color=couleur(GRIS), fontFamily=lit('Arial'),
                            labelDisplayUnits=lit(1), labelPosition=lit('OutsideEnd')),
            'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False), start=lit(0)),
            'categoryAxis': axe_texte(show=lit(True), gridlineShow=lit(False)),
            'legend': props(show=lit(False)),
            'y1AxisReferenceLine': [{'properties': {'show': lit(True), 'displayName': lit('Construction actuelle'),
                                                    'value': fx('Construction actuelle par an'), 'lineColor': couleur(GRIS),
                                                    'style': lit('dashed'), 'width': lit(2), 'position': lit('front'),
                                                    'dataLabelShow': lit(False)},
                                     'selector': {'id': '0'}},
                                    # v5 (A5) : rythme moyen 2013-2022, pointillés gris clair
                                    {'properties': {'show': lit(True), 'displayName': lit('Rythme 2013-2022'),
                                                    'value': fx('Rythme 2013-2022 par an'), 'lineColor': couleur('#A9ABAF'),
                                                    'style': lit('dotted'), 'width': lit(2), 'position': lit('front'),
                                                    'dataLabelShow': lit(False)},
                                     'selector': {'id': '1'}}]},
        'visualContainerObjects': conteneur(None)}


def visuels_combien_quand(p, x0):
    # pictogramme de la classe, à gauche de la conclusion
    p.ajouter('conclusion_pictogramme', x0 + 24, 256, 58, 58, image_mesure('Pictogramme classe'))

    # besoin par décennie
    p.ajouter('besoin_decennie_fond', x0, 346, 600, 430, cadre('#FFFFFF'))
    p.ajouter('besoin_decennie_titre', x0 + 22, 360, 560, 28, puce('Besoin en construction par an, selon la décennie', 13))
    p.ajouter('besoin_decennie', x0 + 12, 394, 576, 334, barres_decennies())
    p.ajouter('besoin_decennie_note', x0 + 22, 734, 560, 30, texte_mesure('Note construction', 10, False, '#7A7D82'))

    # construction depuis 2012 : mises en chantier, autorisations (pointillés), besoin par an (pointillés verts)
    xl = x0 + 616
    p.ajouter('construction_fond', xl, 346, 946, 430, cadre('#FFFFFF'))
    titre_dynamique(p, 'construction_titre', xl + 22, 360, 900, 'Titre construction')
    m_c, m_a, m_b = 'Logements commencés (série)', 'Logements autorisés (série)', 'Besoin par an (ligne)'
    p.ajouter('construction', xl + 12, 394, 922, 372, {
        'visualType': 'lineChart',
        'query': {'queryState': {'Category': {'projections': [proj(colonne('Series', 'annee'))]},
                                 'Y': {'projections': [proj(mesure(m_c), 'Mis en chantier'), proj(mesure(m_a), 'Autorisés (pointillés)'),
                                                       proj(mesure(m_b), 'Besoin par an')]}},
                  'sortDefinition': {'sort': [{'field': colonne('Series', 'annee'), 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [par_serie(m_c, fill=couleur(GRIS)), par_serie(m_a, fill=couleur(GRIS_CLAIR)), par_serie(m_b, fill=couleur(VERT))],
            'lineStyles': [{'properties': {'lineChartType': lit('linear'), 'strokeWidth': lit(3), 'showMarker': lit(True),
                                           'markerShape': lit('circle'), 'markerSize': lit(5)}},
                           par_serie(m_a, lineStyle=lit('dashed'), strokeWidth=lit(3), showMarker=lit(True)),
                           par_serie(m_b, lineStyle=lit('dashed'), strokeWidth=lit(3), showMarker=lit(False))],
            'valueAxis': axe_texte(show=lit(True), labelDisplayUnits=lit(1000), gridlineShow=lit(True),
                                   gridlineColor=couleur('#E6E7E8')),
            'categoryAxis': axe_texte(show=lit(True), axisType=lit('Scalar'), gridlineShow=lit(False)),
            'legend': props(show=lit(True), position=lit('Bottom'), showTitle=lit(False),
                            fontFamily=lit('Arial'), fontSize=lit(11), labelColor=couleur(GRIS)),
            'labels': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)})
    p.visuels[-1]['filterConfig'] = {'filters': [filtre_visuel('series_construction', 'Series', 'serie', ['commences', 'autorises'])]}

    # d'où vient le besoin : sept composantes reliées par + + + + − =
    p.ajouter('decomposition_fond', x0, 792, 1562, 240, cadre('#FFFFFF'))
    titre_dynamique(p, 'decomposition_titre', x0 + 22, 806, 1000, 'Titre décomposition')
    pas, larg, y = 225.67, 164, 844
    for i, (nom_mesure, titre, explication) in enumerate(COMPOSANTES):
        x = round(x0 + 22 + i * pas)
        dernier = explication is None
        coul = '#FFFFFF' if dernier else GRIS
        p.ajouter(f'composante_{i}_fond', x, y, larg, 168, cadre(GRIS if dernier else FOND, 10))
        p.ajouter(f'composante_{i}_valeur', x, y + 6, larg, 50, carte_chiffre(nom_mesure, 20, coul))
        p.ajouter(f'composante_{i}_titre', x + 6, y + 54, larg - 12, 40, texte([[(titre, 11, True, coul)]], align='center'))
        if dernier:
            p.ajouter(f'composante_{i}_texte', x + 6, y + 96, larg - 12, 40, texte_mesure('Titre besoin par an', 10, False, coul, 'center'))
        else:
            p.ajouter(f'composante_{i}_texte', x + 6, y + 94, larg - 12, 70, texte([[(explication, 10, False, '#7A7D82')]], align='center'))
        if i < len(COMPOSANTES) - 1:
            symbole = '−' if i == 4 else ('=' if i == 5 else '+')
            centre = x + larg + (pas - larg) / 2
            p.ajouter(f'operateur_{i}', round(centre - 21), y + 63, 42, 42, operateur(symbole))


# cartes de la page « Où » : (niveau, fichier de docs/geo, nom technique du visuel)
CARTES = [('Région', 'regions'), ('Département', 'departements'), ("Zone d'emploi", 'zones_emploi'), ('EPCI', 'epci')]
GEO = RACINE / 'docs' / 'geo' if (RACINE / 'docs' / 'geo').exists() else RACINE / 'besoins-logement' / 'docs' / 'geo'
TOOLTIPS_CARTE = [('Territoire', 'Territoire'), ('Conclusion', 'Conclusion'), ('Besoin', 'Besoin'),
                  ('Construction actuelle', 'Construction actuelle'), ('Couverture', 'Couverture'), ('Manque (texte)', 'Manque')]


def carte(niveau, fichier, mesure_couleur='Couleur carte', tooltips=TOOLTIPS_CARTE, table='Territoires'):
    """Shape Map d'un niveau : contours de docs/geo enregistrés dans le rapport (comme un fichier chargé à la main),
    projection de Mercator, couleur de chaque territoire donnée par une mesure. Les quatre cartes d'une page sont
    superposées : seule celle du niveau voulu a des données, les trois autres restent vides (transparentes)."""
    nom_res = f'carte_{fichier}.json'
    return {'visualType': 'shapeMap',
            'query': {'queryState': {'Category': {'projections': [proj(colonne(table, 'id'), 'Territoire')]},
                                     'Tooltips': {'projections': [proj(mesure(m), n) for m, n in tooltips]}}},
            'objects': {
                'shape': props(datasourceType=lit('file_upload'), projectionEnum=lit('mercator'),
                               map={'geoJson': {'type': lit('packaged'), 'name': lit(fichier), 'content': ressource(nom_res)}}),
                'dataPoint': [{'properties': {'fill': couleur_fx(mesure_couleur)},
                               'selector': {'data': [{'dataViewWildcard': {'matchingOption': 1}}]}}],
                'defaultColors': props(defaultShow=lit(False), borderColor=couleur('#FFFFFF'), borderThickness=lit(1)),
                'legend': props(show=lit(False)),
                'zoom': props(autoZoom=lit(True), selectionZoom=lit(False), manualZoom=lit(False))},
            'visualContainerObjects': conteneur(None)}


def visuels_ou(p, x0):
    # carte : choix du niveau (« Afficher ») et de l'indicateur (« Colorer selon »), quatre cartes superposées, légende
    p.ajouter('carte_fond', x0, 240, 760, 792, cadre('#FFFFFF'))
    titre_dynamique(p, 'carte_titre', x0 + 22, 254, 720, 'Titre carte (Où)')
    p.ajouter('afficher_libelle', x0 + 18, 294, 90, 30, texte([[('Afficher', 11, True, GRIS)]]))
    p.ajouter('segment_afficher', x0 + 120, 290, 520, 38,
              segment('Niveau', 'Afficher', defaut='Départements', horizontal=True, taille=10),
              filtres=[filtre_visuel('niveaux_cartes', 'Niveau', 'Niveau', [n for n, _ in CARTES])])
    p.ajouter('colorer_libelle', x0 + 18, 334, 100, 30, texte([[('Colorer selon', 11, True, GRIS)]]))
    p.ajouter('segment_colorer', x0 + 120, 330, 628, 38,
              segment('Indicateur carte', 'Indicateur carte', defaut='Conclusion', horizontal=True, taille=10))
    for niveau, fichier in CARTES:
        p.ajouter(f'carte_{fichier}', x0 + 12, 374, 736, 540, carte(niveau, fichier),
                  filtres=[filtre_visuel(f'niveau_{fichier}', 'Territoires', 'niveau', [niveau]),
                           filtre_mesure(f'affiche_{fichier}', 'Dans le niveau affiché', 1)])
    p.ajouter('carte_legende', x0 + 22, 922, 716, 48, texte_mesure('Légende carte (texte)', 11, False, GRIS))
    p.ajouter('carte_note', x0 + 22, 984, 716, 30, texte([[('Outre-mer en encarts, à l’ouest de la métropole. Survolez un territoire '
                                                            'pour lire ses chiffres.', 10, False, '#7A7D82')]]))

    # combien de territoires sont couverts : une barre 100 % en trois couleurs
    xr, lr = x0 + 776, 786
    p.ajouter('decompte_fond', xr, 240, lr, 172, cadre('#FFFFFF'))
    titre_dynamique(p, 'decompte_titre', xr + 22, 254, lr - 44, 'Titre décompte')
    series = [('Territoires couverts', 'Couverts', VERT), ('Territoires couverts avec les vacants', 'Couverts avec les vacants', '#FFC400'),
              ('Territoires non couverts', 'Non couverts', '#FF3E65')]
    p.ajouter('decompte', xr + 12, 284, lr - 24, 92, {
        'visualType': 'hundredPercentStackedBarChart',
        'query': {'queryState': {'Y': {'projections': [proj(mesure(m), n) for m, n, _ in series]}}},
        'objects': {
            'dataPoint': [par_serie(m, fill=couleur(c)) for m, _, c in series],
            'labels': props(show=lit(True), fontSize=lit(12), bold=lit(True), color=couleur('#FFFFFF'), fontFamily=lit('Arial'),
                            labelDisplayUnits=lit(1), labelPrecision=lit(0)),
            'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False)),
            'categoryAxis': props(show=lit(False), showAxisTitle=lit(False)),
            'legend': props(show=lit(True), position=lit('Bottom'), showTitle=lit(False), fontFamily=lit('Arial'), fontSize=lit(11),
                            labelColor=couleur(GRIS))},
        'visualContainerObjects': conteneur(None)})
    p.ajouter('decompte_note', xr + 22, 376, lr - 44, 26, texte_mesure('Décompte (texte)', 11, False, '#7A7D82'))

    # où manque-t-il le plus : classement du niveau affiché, trié par rang
    p.ajouter('classement_fond', xr, 428, lr, 604, cadre('#FFFFFF'))
    p.ajouter('classement_titre', xr + 22, 442, lr - 44, 28, puce('Où manque-t-il le plus de logements ?', 13))
    # le code sépare les territoires de même nom (Paris département et zone d'emploi, Guyane région et département,
    # deux zones d'emploi « Le Sud ») : sans lui, le tableau les fondrait en une ligne, écartée par le filtre de niveau
    colonnes = [(mesure('Rang'), 'N°'), (colonne('Territoires', 'code'), 'Code'), (colonne('Territoires', 'nom'), 'Territoire'),
                (mesure('Besoin'), 'Besoin / an'),
                (mesure('Construction actuelle'), 'Construit / an'), (mesure('Couverture'), 'Couverture'),
                (mesure('Manque'), 'Manque / an'), (mesure('Besoin pour 1 000 ménages'), 'Pour 1 000 ménages')]
    p.ajouter('classement', xr + 12, 478, lr - 24, 500, {
        'visualType': 'tableEx',
        'query': {'queryState': {'Values': {'projections': [proj(c, n) for c, n in colonnes]}},
                  'sortDefinition': {'sort': [{'field': mesure('Rang'), 'direction': 'Ascending'}]}},
        'objects': {
            'columnHeaders': props(fontFamily=lit('Arial'), fontSize=lit(11), bold=lit(True), fontColor=couleur('#7A7D82'),
                                   wordWrap=lit(True), backColor=couleur('#FFFFFF')),
            'values': [{'properties': {'fontFamily': lit('Arial'), 'fontSize': lit(11), 'fontColorPrimary': couleur(GRIS),
                                       'fontColorSecondary': couleur(GRIS), 'backColorPrimary': couleur('#FFFFFF'),
                                       'backColorSecondary': couleur('#FFFFFF')}},
                       {'properties': {'fontColor': couleur_fx('Couleur classe'), 'bold': lit(True)},
                        'selector': {'data': [{'dataViewWildcard': {'matchingOption': 1}}], 'metadata': 'Mesures.Couverture'}}],
            'columnFormatting': [{'properties': {'dataBars': {'positiveColor': couleur('#FFC2CF'), 'negativeColor': couleur('#C5E08F'),
                                                              'axisColor': couleur('#FFFFFF'), 'reverseDirection': lit(False),
                                                              'hideText': lit(False)}},
                                  'selector': {'metadata': 'Mesures.Manque'}}],
            'columnWidth': [{'properties': {'value': lit(l)}, 'selector': {'metadata': projection(c)['queryRef']}}
                            for (c, _), l in zip(colonnes, [34, 58, 170, 78, 92, 84, 130, 96])],
            'grid': props(gridHorizontal=lit(True), gridHorizontalColor=couleur('#E6E7E8'), gridVertical=lit(False), rowPadding=lit(6)),
            'total': props(totals=lit(False))},
        'visualContainerObjects': conteneur(None)})
    p.visuels[-1]['filterConfig'] = {'filters': [filtre_mesure('classement_niveau', 'Dans le niveau affiché', 1)]}
    p.ajouter('classement_note', xr + 22, 990, lr - 44, 26,
              texte([[('Classement par manque par an décroissant ; il suit le niveau affiché et le filtre de région. '
                       'Mayotte, hors champ, est en fin de liste.', 10, False, '#7A7D82')]]))


def tableau_compare(nom_mesure):
    """Trois lignes sans en-tête : territoire, territoire parent, France (table Comparaison), avec une barre de données.
    La colonne Comparaison[Ordre] ne sert qu'à faire les lignes : elle est réduite à 1 pixel et écrite en blanc."""
    ordre = colonne('Comparaison', 'Ordre')
    blanc = couleur('#FFFFFF')
    return {'visualType': 'tableEx',
            'query': {'queryState': {'Values': {'projections': [proj(ordre, ' '), proj(mesure('Nom comparé'), '  '),
                                                                proj(mesure(nom_mesure), '   ')]}},
                      'sortDefinition': {'sort': [{'field': ordre, 'direction': 'Ascending'}]}},
            'objects': {
                'columnHeaders': props(fontFamily=lit('Arial'), fontSize=lit(6), fontColor=blanc, backColor=blanc, outlineStyle=lit(0)),
                'values': props(fontFamily=lit('Arial'), fontSize=lit(10), fontColorPrimary=couleur(GRIS), fontColorSecondary=couleur(GRIS),
                                backColorPrimary=blanc, backColorSecondary=blanc, outlineStyle=lit(0)),
                'columnWidth': [{'properties': {'value': lit(1)}, 'selector': {'metadata': 'Comparaison.Ordre'}},
                                {'properties': {'value': lit(150)}, 'selector': {'metadata': 'Mesures.Nom comparé'}},
                                {'properties': {'value': lit(170)}, 'selector': {'metadata': f'Mesures.{nom_mesure}'}}],
                'columnFormatting': [{'properties': {'fontColor': blanc}, 'selector': {'metadata': 'Comparaison.Ordre'}},
                                     {'properties': {'dataBars': {'minValue': lit(0), 'positiveColor': couleur(VERT),
                                                                  'negativeColor': couleur('#FF3E65'), 'axisColor': blanc,
                                                                  'reverseDirection': lit(False), 'hideText': lit(False)}},
                                      'selector': {'metadata': f'Mesures.{nom_mesure}'}}],
                'grid': props(gridHorizontal=lit(False), gridVertical=lit(False), rowPadding=lit(1), outlineStyle=lit(0)),
                'total': props(totals=lit(False))},
            'visualContainerObjects': conteneur(None)}


def lien_page(libelle, page):
    return bouton(f'{libelle} →', 'PageNavigation', page, taille=11, coul=BLEU, fond='#FFFFFF', contour=False, forme='rectangle')


def visuels_fiche(p, x0):
    p.ajouter('conclusion_pictogramme', x0 + 24, 256, 58, 58, image_mesure('Pictogramme classe'))

    # quatre cartes : besoin, construction, couverture, besoin pour 1 000 ménages (ces deux-là comparés au parent et à la France)
    w, y = 378, 346
    xs = [round(x0 + i * (w + 16.67)) for i in range(4)]
    for i, x in enumerate(xs):
        p.ajouter(f'carte_{i}_fond', x, y, w, 190, cadre('#FFFFFF'))
    titre_dynamique(p, 'carte_0_titre', xs[0] + 22, y + 14, w - 44, 'Titre besoin par an')
    p.ajouter('carte_0_valeur', xs[0] + 8, y + 46, 230, 60, carte_chiffre('Besoin', 32))
    p.ajouter('carte_0_unite', xs[0] + 22, y + 106, w - 44, 24, texte([[('logements', 11, False, '#7A7D82')]]))
    p.ajouter('carte_0_note', xs[0] + 22, y + 146, w - 44, 30, texte_mesure('Besoin autres périodes (texte)', 10, False, '#7A7D82'))
    p.ajouter('carte_1_titre', xs[1] + 22, y + 14, w - 44, 28, puce('Construction actuelle', 13))
    p.ajouter('carte_1_valeur', xs[1] + 8, y + 46, 230, 60, carte_chiffre('Construction actuelle', 32))
    p.ajouter('carte_1_unite', xs[1] + 22, y + 106, w - 44, 24, texte([[('mises en chantier', 11, False, '#7A7D82')]]))
    p.ajouter('carte_1_note', xs[1] + 22, y + 146, w - 44, 30,
              texte([[('Moyenne des trois dernières années (Sitadel).', 10, False, '#7A7D82')]]))
    for i, titre, m_val, m_comp in [(2, 'Taux de couverture', 'Couverture', 'Couverture comparée'),
                                    (3, 'Besoin pour 1 000 ménages', 'Besoin pour 1 000 ménages', 'Besoin pour 1 000 ménages comparé')]:
        p.ajouter(f'carte_{i}_titre', xs[i] + 22, y + 14, w - 44, 28, puce(titre, 13))
        p.ajouter(f'carte_{i}_valeur', xs[i] + 8, y + 42, 180, 50, carte_chiffre(m_val, 30))
        p.ajouter(f'carte_{i}_comparaison', xs[i] + 12, y + 92, w - 24, 94, tableau_compare(m_comp))

    # besoin par décennie, notes et liens vers les pages thématiques
    yb = 552
    p.ajouter('decennies_fond', x0, yb, 470, 480, cadre('#FFFFFF'))
    p.ajouter('decennies_titre', x0 + 22, yb + 14, 420, 28, puce('Besoin par décennie', 13))
    p.ajouter('decennies', x0 + 12, yb + 48, 446, 262, barres_decennies())
    p.ajouter('decennies_note', x0 + 22, yb + 314, 426, 40, texte_mesure('Note construction', 10, False, '#7A7D82'))
    p.ajouter('decennies_note_mal_logement', x0 + 22, yb + 354, 426, 40, texte_mesure('Note mal-logement (texte)', 10, False, '#7A7D82'))
    liens = [('Pour qui', 'pour_qui', 0, 0, 96), ('Quels logements', 'quels_logements', 100, 0, 146), ('Revenus', 'revenus', 250, 0, 92),
             ('Emploi', 'emploi', 346, 0, 84), ('Climat, risques', 'climat_risques', 0, 32, 136)]
    for libelle, page, dx, dy, lg in liens:
        p.ajouter(f'lien_{page}', x0 + 16 + dx, yb + 404 + dy, lg, 28, lien_page(libelle, page))

    # le territoire comparé à son parent et à la France
    xc, wc = x0 + 486, 1076
    p.ajouter('comparaison_fond', xc, yb, wc, 480, cadre('#FFFFFF'))
    titre_dynamique(p, 'comparaison_titre', xc + 22, yb + 14, wc - 44, 'Titre comparaison')
    cols = [(colonne('Fiche_indicateurs', 'Indicateur'), 'Indicateur'), (mesure('Fiche valeur (territoire)'), 'Territoire'),
            (mesure('Fiche valeur (parent)'), 'Territoire parent'), (mesure('Fiche valeur (France)'), 'France')]
    droite = [{'properties': {'alignment': lit('Right'), 'styleHeader': lit(True), 'styleValues': lit(True)},
               'selector': {'metadata': f'Mesures.{m}'}}
              for m in ('Fiche valeur (territoire)', 'Fiche valeur (parent)', 'Fiche valeur (France)')]
    p.ajouter('comparaison', xc + 12, yb + 48, wc - 24, 384, {
        'visualType': 'tableEx',
        'query': {'queryState': {'Values': {'projections': [proj(c, n) for c, n in cols]}},
                  'sortDefinition': {'sort': [{'field': colonne('Fiche_indicateurs', 'Indicateur'), 'direction': 'Ascending'}]}},
        'objects': {
            'columnHeaders': props(fontFamily=lit('Arial'), fontSize=lit(11), bold=lit(True), fontColor=couleur('#7A7D82'),
                                   backColor=couleur('#FFFFFF')),
            'values': props(fontFamily=lit('Arial'), fontSize=lit(11), fontColorPrimary=couleur(GRIS), fontColorSecondary=couleur(GRIS),
                            backColorPrimary=couleur('#FFFFFF'), backColorSecondary=couleur('#FFFFFF')),
            'columnWidth': [{'properties': {'value': lit(470)}, 'selector': {'metadata': 'Fiche_indicateurs.Indicateur'}},
                            {'properties': {'value': lit(170)}, 'selector': {'metadata': 'Mesures.Fiche valeur (territoire)'}},
                            {'properties': {'value': lit(200)}, 'selector': {'metadata': 'Mesures.Fiche valeur (parent)'}},
                            {'properties': {'value': lit(170)}, 'selector': {'metadata': 'Mesures.Fiche valeur (France)'}}],
            'columnFormatting': droite + [{'properties': {'backColor': couleur('#F1F7E6'), 'styleHeader': lit(True)},
                                           'selector': {'metadata': 'Mesures.Fiche valeur (territoire)'}}],
            'grid': props(gridHorizontal=lit(True), gridHorizontalColor=couleur('#E6E7E8'), gridVertical=lit(False), rowPadding=lit(5)),
            'total': props(totals=lit(False))},
        'visualContainerObjects': conteneur(None)})
    p.ajouter('comparaison_note', xc + 22, yb + 440, wc - 44, 26,
              texte([[('Parts et évolutions recalculées à chaque niveau ; prix et revenus : médianes publiées (pas de moyenne).',
                       10, False, '#7A7D82')]]))


def barres_comparees(repartition, couleurs, nom_mesure='Part répartition comparée'):
    """Barres 100 % horizontales : une barre pour le territoire, une pour la France, une couleur par modalité."""
    modalite = colonne('Repartitions', 'modalite')
    ligne = colonne('Comparaison', 'Ligne')
    return {'visualType': 'hundredPercentStackedBarChart',
            'query': {'queryState': {'Category': {'projections': [proj(ligne, ' ')]},
                                     'Series': {'projections': [proj(modalite)]},
                                     'Y': {'projections': [proj(mesure(nom_mesure), 'Part')]}},
                      'sortDefinition': {'sort': [{'field': ligne, 'direction': 'Ascending'}], 'isDefaultSort': True}},
            'objects': {
                'dataPoint': [par_valeur('Repartitions', 'modalite', m, fill=couleur(c)) for m, c in couleurs],
                'labels': props(show=lit(True), fontSize=lit(10), bold=lit(True), color=couleur('#FFFFFF'), fontFamily=lit('Arial'),
                                labelPrecision=lit(0)),
                'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False)),
                'categoryAxis': axe_texte(show=lit(True), gridlineShow=lit(False)),
                'legend': props(show=lit(False))},
            'visualContainerObjects': conteneur(None)}


def legende(couleurs, par_ligne=3):
    """Légende écrite (pastille de couleur + libellé), sur plusieurs lignes : celle des graphiques coupe les libellés longs."""
    lignes = [couleurs[i:i + par_ligne] for i in range(0, len(couleurs), par_ligne)]
    return texte([[r for m, c in l for r in (('● ', 11, False, c), (m + '     ', 10, False, GRIS))] for l in lignes])


def graphique_series(categorie, series, horizontal=True, serie_col=None, nom_mesure=None, unites=1):
    """Barres ou colonnes groupées.
    series : [(mesure, nom affiché, couleur)] (une série par mesure),
    ou, avec serie_col=(table, colonne) et nom_mesure : [(valeur de la colonne, couleur)] (une série par valeur)."""
    if serie_col:
        qs = {'Category': {'projections': [proj(categorie)]}, 'Series': {'projections': [proj(colonne(*serie_col))]},
              'Y': {'projections': [proj(mesure(nom_mesure), 'Part')]}}
        points = [par_valeur(serie_col[0], serie_col[1], v, fill=couleur(c)) for v, c in series]
    else:
        qs = {'Category': {'projections': [proj(categorie)]}, 'Y': {'projections': [proj(mesure(m), n) for m, n, _ in series]}}
        points = [par_serie(m, fill=couleur(c)) for m, _, c in series]
    return {'visualType': 'clusteredBarChart' if horizontal else 'clusteredColumnChart',
            'query': {'queryState': qs, 'sortDefinition': {'sort': [{'field': categorie, 'direction': 'Ascending'}], 'isDefaultSort': True}},
            'objects': {
                'dataPoint': points,
                'labels': props(show=lit(True), fontSize=lit(10), bold=lit(True), color=couleur(GRIS), fontFamily=lit('Arial'),
                                labelDisplayUnits=lit(unites), labelPrecision=lit(0), labelPosition=lit('OutsideEnd')),
                'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False), start=lit(0)),
                'categoryAxis': axe_texte(show=lit(True), gridlineShow=lit(False), axisType=lit('Categorical')),
                'legend': props(show=lit(False))},
            'visualContainerObjects': conteneur(None)}


def filtres_repartition(repartition, affiche=False):
    f = [filtre_visuel(f'rep_{repartition}', 'Repartitions', 'repartition', [repartition])]
    if affiche: f.append(filtre_visuel(f'aff_{repartition}', 'Repartitions', 'affiche', [1]))
    return f


def visuels_pour_qui(p, x0):
    y, h, w = 272, 340, 510
    xs = [x0, x0 + 526, x0 + 1052]
    for i, x in enumerate(xs):
        p.ajouter(f'cartouche_{i}_fond', x, y, w, h, cadre('#FFFFFF'))

    # combien de ménages : colonnes aux recensements, texte d'évolution
    p.ajouter('menages_titre', xs[0] + 22, y + 14, w - 44, 28, puce('Combien de ménages ?', 13))
    p.ajouter('menages', xs[0] + 12, y + 46, w - 24, 210, barres(colonne('Series', 'annee'), 'Ménages (série)', 'Ménages', horizontal=False,
                                                                 taille_libelles=13),
              filtres=[filtre_visuel('serie_menages', 'Series', 'serie', ['menages'])])
    p.ajouter('menages_texte', xs[0] + 22, y + 262, w - 44, 66, texte_mesure('Texte ménages', 10, False, '#7A7D82'))

    # qui sont les ménages : composition, territoire et France
    titre_dynamique(p, 'composition_titre', xs[1] + 22, y + 14, w - 44, 'Titre composition')
    couleurs = [('Personne seule', GRIS), ('Couple sans enfant', GRIS_CLAIR), ('Couple avec enfants', VERT),
                ('Famille monoparentale', '#C5E08F'), ('Autres', '#D9DADB')]
    p.ajouter('composition', xs[1] + 12, y + 46, w - 24, 190, barres_comparees('composition_menages', couleurs),
              filtres=filtres_repartition('composition_menages') + [filtre_visuel('lignes_composition', 'Comparaison', 'Ligne',
                                                                                    ['Territoire', 'France'])])
    p.ajouter('composition_legende', xs[1] + 22, y + 238, w - 44, 50, legende(couleurs))
    p.ajouter('composition_note', xs[1] + 22, y + 296, w - 44, 30,
              texte([[('Autres : ménages de plusieurs personnes sans famille.', 10, False, '#7A7D82')]]))

    # âge de la personne de référence
    p.ajouter('age_titre', xs[2] + 22, y + 14, w - 44, 28, puce('Âge de la personne de référence', 13))
    p.ajouter('age', xs[2] + 12, y + 46, w - 24, 244, barres(colonne('Repartitions', 'modalite'), 'Part répartition', 'Part'),
              filtres=filtres_repartition('age_reference'))
    p.ajouter('age_note', xs[2] + 22, y + 296, w - 44, 30, texte_mesure('Note âge', 10, False, '#7A7D82'))

    # profils de ménages
    yp = 628
    p.ajouter('profils_fond', x0, yp, 1562, 404, cadre('#FFFFFF'))
    titre_dynamique(p, 'profils_titre', x0 + 22, yp + 14, 1200, 'Titre profils')
    p.ajouter('profils', x0 + 12, yp + 48, 1538, 300,
              barres(colonne('Repartitions', 'modalite'), 'Valeur répartition', 'Ménages', tri_valeur=True),
              filtres=filtres_repartition('profils_menages', affiche=True))
    p.ajouter('profils_note', x0 + 22, yp + 362, 1500, 30,
              texte([[('Un ménage peut relever de plusieurs profils : ne pas additionner. Non affichés ici : seniors en grande maison, '
                       'grand âge seul, salariés en mobilité (comptés en habitants).', 10, False, '#7A7D82')]]))


def note(txt):
    return texte([[(txt, 10, False, '#7A7D82')]])


def cartes_du_niveau(p, prefixe, x, y, w, h, mesure_couleur, tooltips, avec_note=True):
    """Quatre cartes superposées sur Carte_territoires (copie sans relation de Territoires) : le panneau ne les filtre pas,
    la mesure « Sur la carte » garde la carte du niveau du territoire choisi (régions pour la France), les trois autres
    restent vides. Couleurs et info-bulles : mesures « (carte) », relues dans Territoires pour chaque territoire."""
    if avec_note:   # (v4 : le titre dit déjà le niveau de la carte)
        p.ajouter(f'{prefixe}_note', x + 10, y + h + 34, w - 20, 22,
                  note('Carte au niveau du territoire choisi (les régions quand la France est choisie).'))
    for niveau, fichier in CARTES:
        p.ajouter(f'{prefixe}_{fichier}', x, y, w, h, carte(niveau, fichier, mesure_couleur, tooltips, table='Carte_territoires'),
                  filtres=[filtre_visuel(f'{prefixe}_niveau_{fichier}', 'Carte_territoires', 'niveau', [niveau]),
                           filtre_mesure(f'{prefixe}_affiche_{fichier}', 'Sur la carte', 1)])


def cartes_kpi(p, y, cartes):
    """Rangée de quatre cartes : (titre, mesure du chiffre, ('mesure' | 'texte', mesure ou texte du dessous))."""
    w = 378
    xs = [round(334 + i * (w + 16.67)) for i in range(4)]
    for i, (titre, m_val, (genre, sous)) in enumerate(cartes):
        x = xs[i]
        p.ajouter(f'carte_{i}_fond', x, y, w, 172, cadre('#FFFFFF'))
        p.ajouter(f'carte_{i}_titre', x + 22, y + 14, w - 44, 28, puce(titre, 13))
        p.ajouter(f'carte_{i}_valeur', x + 8, y + 44, 260, 60, carte_chiffre(m_val, 32))
        p.ajouter(f'carte_{i}_texte', x + 22, y + 110, w - 44, 50,
                  texte_mesure(sous, 10, False, '#7A7D82', vertical='top') if genre == 'mesure' else note(sous))


def visuels_emploi(p, x0):
    cartes_kpi(p, 272, [('Salariés du privé', 'Salariés du privé', ('mesure', 'Salariés (texte)')),
                        ('Salariés de l’industrie', 'Salariés industrie', ('mesure', 'Industrie (texte)')),
                        ('Nouveaux arrivants', 'Part des nouveaux arrivants', ('mesure', 'Arrivants (texte)')),
                        ('Territoires d’industrie', 'Communes Territoires industrie', ('mesure', 'Territoires industrie (texte)'))])
    yb = 460
    # population depuis 1968
    p.ajouter('population_fond', x0, yb, 926, 572, cadre('#FFFFFF'))
    titre_dynamique(p, 'population_titre', x0 + 22, yb + 14, 880, 'Titre population')
    m_p = 'Population (série)'
    p.ajouter('population', x0 + 12, yb + 50, 902, 470, {
        'visualType': 'lineChart',
        'query': {'queryState': {'Category': {'projections': [proj(colonne('Series', 'annee'))]},
                                 'Y': {'projections': [proj(mesure(m_p), 'Population')]}},
                  'sortDefinition': {'sort': [{'field': colonne('Series', 'annee'), 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [par_serie(m_p, fill=couleur(VERT))],
            'lineStyles': [{'properties': {'lineChartType': lit('linear'), 'strokeWidth': lit(3), 'showMarker': lit(True),
                                           'markerShape': lit('circle'), 'markerSize': lit(5)}}],
            'valueAxis': axe_texte(show=lit(True), gridlineShow=lit(True), gridlineColor=couleur('#E6E7E8')),
            'categoryAxis': axe_texte(show=lit(True), axisType=lit('Scalar'), gridlineShow=lit(False)),
            'legend': props(show=lit(False)),
            'labels': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)},
        filtres=[filtre_visuel('serie_population', 'Series', 'serie', ['population'])])
    p.ajouter('population_note', x0 + 22, yb + 530, 880, 26,
              note('Population sans doubles comptes jusqu’en 1999, population municipale ensuite.'))

    # carte de l'emploi salarié privé, au niveau du territoire choisi
    xc = x0 + 942
    p.ajouter('emploi_carte_fond', xc, yb, 620, 572, cadre('#FFFFFF'))
    titre_dynamique(p, 'emploi_carte_titre', xc + 22, yb + 14, 576, 'Titre emploi')
    cartes_du_niveau(p, 'carte_emploi', xc + 12, yb + 50, 596, 460, 'Couleur évolution emploi (carte)',
                     [('Territoire (carte)', 'Territoire'), ('Salariés du privé (carte)', 'Salariés du privé'),
                      ('Évolution des salariés du privé (carte)', 'Évolution')])
    p.ajouter('emploi_carte_legende', xc + 22, yb + 516, 576, 26,
              legende([('stable ou en baisse', '#E8F3D3'), ('jusqu’à +12 %', '#C5E08F'), ('jusqu’à +25 %', VERT),
                       ('au-delà', '#46661A')], par_ligne=4))


def visuels_climat(p, x0):
    cartes_kpi(p, 272, [('Logements F ou G', 'Part des DPE F ou G', ('mesure', 'DPE (texte)')),
                        ('Catastrophes naturelles', 'Reconnaissances catastrophes naturelles', ('mesure', 'Catastrophes (texte)')),
                        ('Recul du trait de côte', 'Communes trait de côte',
                         ('texte', 'communes inscrites sur la liste nationale du recul du trait de côte')),
                        ('Zone climatique', 'Zone climatique principale', ('mesure', 'Zone climatique (texte)'))])
    yb = 460
    # étiquettes énergie : territoire (couleur de l'étiquette) et France (gris)
    p.ajouter('dpe_fond', x0, yb, 926, 572, cadre('#FFFFFF'))
    titre_dynamique(p, 'dpe_titre', x0 + 22, yb + 14, 880, 'Titre DPE')
    modalite = colonne('Repartitions', 'modalite')
    m_t, m_f = 'Part répartition', 'Part répartition (France)'
    # colonnes du territoire, chacune de la couleur de son étiquette ; France : trait gris sur chaque étiquette (graphique
    # combiné, ligne masquée) car Power BI refuse la couleur par valeur dès qu'un graphique a deux mesures en colonnes
    p.ajouter('dpe', x0 + 12, yb + 50, 902, 400, {
        'visualType': 'lineClusteredColumnComboChart',
        'query': {'queryState': {'Category': {'projections': [proj(modalite)]},
                                 'Y': {'projections': [proj(mesure(m_t), 'Territoire')]},
                                 'Y2': {'projections': [proj(mesure(m_f), 'France')]}},
                  'sortDefinition': {'sort': [{'field': modalite, 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [{'properties': {'fill': couleur_fx('Couleur étiquette DPE')},
                           'selector': {'data': [{'dataViewWildcard': {'matchingOption': 1}}]}},
                          par_serie(m_f, fill=couleur(GRIS))],
            # (une ligne masquée par strokeShow=false emporte ses marqueurs : ligne pointillée fine et trait gris sur chaque étiquette)
            'lineStyles': [{'properties': {'showMarker': lit(True), 'lineChartType': lit('linear')}},
                           par_serie(m_f, lineStyle=lit('dotted'), strokeWidth=lit(1), showMarker=lit(True), markerShape=lit('longDash'),
                                     markerSize=lit(14), markerColor=couleur(GRIS))],
            'labels': [{'properties': {'show': lit(True), 'fontSize': lit(10), 'bold': lit(True), 'color': couleur(GRIS),
                                       'fontFamily': lit('Arial'), 'labelPrecision': lit(0), 'labelPosition': lit('OutsideEnd')}},
                       par_serie(m_f, showSeries=lit(False))],
            # la ligne a son propre axe (secShow=false ne le fusionne pas) : mêmes bornes calculées pour les deux axes
            'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False), start=lit(0), secShow=lit(False),
                               secStart=lit(0), end=fx('Maximum axe DPE'), secEnd=fx('Maximum axe DPE'), alignZeros=lit(True)),
            'categoryAxis': axe_texte(show=lit(True), gridlineShow=lit(False), fontSize=lit(13), bold=lit(True)),
            'legend': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)},
        filtres=filtres_repartition('dpe'))
    p.ajouter('dpe_legende', x0 + 22, yb + 460, 880, 26,
              legende([('Territoire choisi (couleur de l’étiquette)', VERT), ('France (points gris reliés en pointillés)', GRIS)]))
    p.ajouter('dpe_note', x0 + 22, yb + 530, 880, 26, note('Les DPE réalisés ne couvrent pas tout le parc : lecture en tendance.'))

    # carte des reconnaissances sécheresse, au niveau du territoire choisi
    xc = x0 + 942
    p.ajouter('secheresse_fond', xc, yb, 620, 572, cadre('#FFFFFF'))
    titre_dynamique(p, 'secheresse_titre', xc + 22, yb + 14, 576, 'Titre sécheresse')
    cartes_du_niveau(p, 'carte_secheresse', xc + 12, yb + 50, 596, 460, 'Couleur sécheresse (carte)',
                     [('Territoire (carte)', 'Territoire'), ('Reconnaissances sécheresse (carte)', 'Reconnaissances sécheresse'),
                      ('Reconnaissances sécheresse par commune (carte)', 'Par commune')])
    p.ajouter('secheresse_legende', xc + 22, yb + 516, 576, 26,
              legende([('aucune', '#FFF4CC'), ('moins de 0,75 par commune', '#FFE08A'), ('moins de 1,5', '#FFC400'),
                       ('1,5 et plus', '#FF3E65')], par_ligne=4))



# Accueil : une carte par page (miniature, titre, phrase) ; miniatures tirées de la maquette (à remplacer par des captures
# du rapport quand la mise en page est arrêtée : même nom de fichier dans rapport/maquette)
ACCUEIL = [('combien_quand', '02_combien_quand.png', 'Combien, quand',
            'Le besoin par décennie, la construction depuis 2012 et les composantes du besoin.'),
           ('ou', '03_ou.png', 'Où', 'La carte des territoires couverts ou non et le classement des manques.'),
           ('fiche_territoire', '04_fiche_territoire.png', 'Fiche territoire',
            'Les chiffres clés d’un territoire comparés à sa région et à la France.'),
           ('pour_qui', '05_pour_qui.png', 'Pour qui', 'Le nombre de ménages, leur composition, leur âge et les profils.'),
           ('quels_logements', '06_quels_logements.png', 'Quels logements',
            'La taille du parc face aux ménages, maisons, occupation, prix et loyers.'),
           ('revenus', '07_revenus.png', 'Revenus', 'Le niveau de vie, la pauvreté, les aides au logement et l’effort d’achat.'),
           ('emploi', '08_emploi.png', 'Emploi', 'La population depuis 1968, l’emploi privé et l’industrie.'),
           ('climat_risques', '09_climat.png', 'Climat, risques', 'Les étiquettes énergie, les catastrophes naturelles et le littoral.'),
           ('methode', '10_methode.png', 'Méthode', 'Le calcul du besoin, les hypothèses, les sources et le lexique.')]


def miniature(fichier):
    return f'miniature_{Path(fichier).stem}.jpg'


def ecrire_miniatures(reg):
    """Miniatures des pages (660 x 371, JPEG) ; sans Pillow, l'image entière est copiée."""
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for _, f, *_ in ACCUEIL:
        dest = reg / miniature(f)
        if Image:
            with Image.open(MAQUETTE / f) as im:
                # contenu de la page seulement : sans l'en-tête ni le panneau de gauche (la page Méthode n'a pas de panneau)
                boite = (0, 160, 1600, 1060) if 'methode' in f else (320, 160, 1920, 1060)
                im.convert('RGB').crop(boite).resize((660, 371), Image.LANCZOS).save(dest, 'JPEG', quality=88, optimize=True)
        else:
            shutil.copyfile(MAQUETTE / f, dest)
    return [miniature(f) for _, f, *_ in ACCUEIL]


def lien_invisible(page):
    """Bouton transparent posé sur toute une carte de l'accueil : un clic ouvre la page."""
    return {'visualType': 'actionButton',
            'objects': {'fill': props_etat(show=lit(False)), 'outline': props_etat(show=lit(False)), 'icon': props_etat(show=lit(False)),
                        'text': props_etat(show=lit(False))},
            'visualContainerObjects': {**conteneur(None),
                                       'visualLink': props(show=lit(True), type=lit('PageNavigation'), navigationSection=lit(page))}}


def visuels_accueil(p, x0):
    p.ajouter('accueil_intro', x0, 232, 1872, 30,
              texte([[('Neuf pages, une question chacune. Dans chaque page, choisissez un territoire dans le panneau de gauche ; '
                       'survolez un chiffre pour sa définition.', 13, False, GRIS)]]))
    w, h = 613, 241
    for i, (page, fichier, titre, phrase) in enumerate(ACCUEIL):
        x, y = round(x0 + (i % 3) * (w + 16.5)), 276 + (i // 3) * (h + 16)
        p.ajouter(f'accueil_{page}_fond', x, y, w, h, cadre('#FFFFFF'))
        p.ajouter(f'accueil_{page}_image', x + 18, y + 27, 330, 186, {
            'visualType': 'image',
            'objects': {'general': props(imageUrl=ressource(miniature(fichier))), 'imageScaling': props(imageScalingType=lit('Fit'))},
            'visualContainerObjects': conteneur(None, bordure=BORDURE, rayon=4)})
        p.ajouter(f'accueil_{page}_titre', x + 366, y + 62, w - 384, 36, texte([[(titre, 17, True, VERT)]]))
        p.ajouter(f'accueil_{page}_phrase', x + 366, y + 100, w - 384, 110, texte([[(phrase, 13, False, GRIS)]]))
        p.ajouter(f'accueil_{page}_lien', x, y, w, h, lien_invisible(page))


METHODE_BLOCS = [
    ('Le besoin en construction',
     'Méthode du SDES (juin 2025) calculée par zone d’emploi puis répartie aux EPCI et agrégée aux autres niveaux, sans compensation '
     'entre territoires. Besoin = croissance des ménages + fluidité + résidences secondaires + renouvellement + résorption du '
     'mal-logement − vacants remis sur le marché.'),
    ('Les hypothèses retenues',
     'Scénario ménages haut de l’Insee ; mal-logement de 2021 résorbé entre 2027 et 2042 ; vacance ramenée à 5 % par zone d’emploi ; '
     'renouvellement renforcé par la sobriété foncière (ZAN) ; résidences secondaires sans pied-à-terre. Ce sont les hypothèses de la '
     'CERC Auvergne-Rhône-Alpes.'),
    ('La conclusion en trois classes',
     'Couvert si la construction actuelle (mises en chantier des trois dernières années) atteint le besoin ; couvert avec les vacants si '
     'elle atteint le besoin une fois les vacants remis sur le marché ; sinon non couvert.'),
    ('Écarts avec la CERC',
     'Même méthode et mêmes hypothèses, mais pas de besoin lié aux emplois industriels annoncés et des données plus récentes. Les écarts '
     'sont décrits dans le dictionnaire.'),
    ('Limites',
     'Le besoin est un scénario, pas une prévision. Mayotte est hors champ. À l’EPCI et pour les petits territoires, les résultats sont '
     'des ordres de grandeur.')]

SOURCES_PRINCIPALES = ['SDES, besoins en logements 2030-2050 (juin 2025)', 'SDES, Sitadel : permis et mises en chantier',
                       'Insee : recensement, Filosofi, populations historiques', 'DGFiP : DVF, impôt sur le revenu par commune',
                       'ANIL : carte des loyers ; LOVAC ; RPLS', 'Urssaf, CNAF, ADEME (DPE), arrêtés CatNat, ANCT']

LEXIQUE = [('Fluidité', 'logements libres quelques mois, nécessaires pour déménager.'),
           ('Mal-logement', 'personnes sans logement autonome (hébergées, à l’hôtel, sans abri).'),
           ('Taux de couverture', 'construction actuelle divisée par le besoin.'),
           ('Besoin pour 1 000 ménages', 'pour comparer des territoires de taille différente.')]

URL_BASE = 'https://besoins-logement.github.io/besoins-logement'


def visuels_methode(p, x0):
    # comment le besoin est calculé : cinq blocs ouverts
    p.ajouter('calcul_fond', x0, 240, 1142, 792, cadre('#FFFFFF'))
    p.ajouter('calcul_titre', x0 + 22, 254, 1100, 28, puce('Comment le besoin est calculé', 13))
    pars = []
    for titre, corps in METHODE_BLOCS:
        pars += [[(titre, 15, True, GRIS)], [(corps, 14, False, GRIS)], [('', 12, False, GRIS)]]
    p.ajouter('calcul_texte', x0 + 22, 294, 1100, 690, texte(pars))

    # données et mise à jour, avec le lien vers le site de la base
    xr, wr = x0 + 1158, 714
    p.ajouter('donnees_fond', xr, 240, wr, 233, cadre('#FFFFFF'))
    p.ajouter('donnees_titre', xr + 22, 254, wr - 44, 28, puce('Les données et leur mise à jour', 13))
    lien = {'value': URL_BASE.replace('https://', ''), 'url': URL_BASE,
            'textStyle': {'fontFamily': 'Arial', 'fontSize': '13pt', 'color': BLEU, 'fontWeight': 'bold'}}
    corps = texte([[('Chaque chiffre du rapport vient de la base publique « Besoins en logement », de la France à la commune, '
                     'mise à jour chaque mois par un robot.', 13, False, GRIS)], [('', 8, False, GRIS)],
                   [('LIEN', 13, True, BLEU)], [('Explorer, filtrer, exporter ; dictionnaire de chaque indicateur.', 13, False, GRIS)]])
    corps['objects']['general'][0]['properties']['paragraphs'][2]['textRuns'] = [lien]
    p.ajouter('donnees_texte', xr + 22, 290, wr - 44, 170, corps)

    # sources principales
    p.ajouter('sources_fond', xr, 489, wr, 213, cadre('#FFFFFF'))
    p.ajouter('sources_titre', xr + 22, 503, wr - 44, 28, puce('Sources principales', 13))
    p.ajouter('sources_liste', xr + 22, 538, wr - 44, 156, texte([[('•  ' + s, 12, False, GRIS)] for s in SOURCES_PRINCIPALES]))

    # lexique
    p.ajouter('lexique_fond', xr, 718, wr, 314, cadre('#FFFFFF'))
    p.ajouter('lexique_titre', xr + 22, 732, wr - 44, 28, puce('Lexique', 13))
    p.ajouter('lexique_texte', xr + 22, 768, wr - 44, 200,
              texte([[(terme, 12, True, GRIS), (' : ' + d, 12, False, GRIS)] for terme, d in LEXIQUE]))
    p.ajouter('lexique_note', xr + 22, 990, wr - 44, 26, note('Définitions complètes dans le dictionnaire de la base.'))


def visuels_quels_logements(p, x0):
    # le parc face aux ménages : taille des ménages et nombre de pièces
    p.ajouter('taille_fond', x0, 272, 740, 442, cadre('#FFFFFF'))
    p.ajouter('taille_titre', x0 + 22, 286, 696, 28, puce('Le parc face aux ménages : taille', 13))
    series = [('menages_taille', GRIS), ('rp_pieces', VERT)]
    p.ajouter('taille', x0 + 12, 320, 716, 300,
              graphique_series(colonne('Repartitions', 'modalite'), series, horizontal=False,
                               serie_col=('Repartitions', 'repartition'), nom_mesure='Part répartition'),
              filtres=[filtre_visuel('rep_taille', 'Repartitions', 'repartition', ['menages_taille', 'rp_pieces'])])
    p.ajouter('taille_legende', x0 + 22, 624, 696, 26,
              legende([('Ménages de N personnes', GRIS), ('Résidences principales de N pièces', VERT)]))
    p.ajouter('taille_note', x0 + 22, 664, 696, 30, texte_mesure('Note taille (texte)', 10, False, '#7A7D82'))

    # maison ou appartement
    xr, wr = x0 + 756, 806
    p.ajouter('maisons_fond', xr, 272, wr, 202, cadre('#FFFFFF'))
    p.ajouter('maisons_titre', xr + 22, 286, wr - 44, 28, puce('Maison ou appartement ?', 13))
    p.ajouter('maisons_rp', xr + 8, 318, 200, 56, carte_chiffre('Part des maisons (résidences principales)', 32))
    p.ajouter('maisons_rp_texte', xr + 22, 374, 200, 44, note('des résidences principales sont des maisons'))
    p.ajouter('maisons_autorisees', xr + 228, 318, 200, 56, carte_chiffre('Part des maisons autorisées', 32))
    p.ajouter('maisons_autorisees_texte', xr + 242, 374, 300, 44, texte_mesure('Libellé autorisations', 10, False, '#7A7D82'))
    p.ajouter('maisons_france', xr + 22, 430, wr - 44, 26, texte_mesure('Maisons France (texte)', 10, False, '#7A7D82'))

    # comment les logements sont-ils occupés
    p.ajouter('occupation_fond', xr, 490, wr, 224, cadre('#FFFFFF'))
    p.ajouter('occupation_titre', xr + 22, 504, wr - 44, 28, puce('Comment les logements sont-ils occupés ?', 13))
    occ = [('Suroccupés', '#FF3E65'), ('Occupation normale', VERT), ('Sous-occupation modérée', '#C5E08F'), ('Sous-occupation forte', GRIS)]
    p.ajouter('occupation', xr + 12, 536, wr - 24, 140, barres_comparees('occupation', occ),
              filtres=filtres_repartition('occupation') + [filtre_visuel('lignes_occ', 'Comparaison', 'Ligne', ['Territoire', 'France'])])
    p.ajouter('occupation_legende', xr + 22, 680, wr - 44, 26, legende(occ, par_ligne=4))

    # prix médian au m²
    yb = 730
    p.ajouter('prix_fond', x0, yb, 690, 302, cadre('#FFFFFF'))
    p.ajouter('prix_titre', x0 + 22, yb + 14, 646, 28, puce('Prix médian au m² (DVF)', 13))
    m_a, m_m = 'Prix appartements (série)', 'Prix maisons (série)'
    m_af, m_mf = 'Prix appartements France (série)', 'Prix maisons France (série)'
    p.ajouter('prix', x0 + 12, yb + 46, 666, 220, {
        'visualType': 'lineChart',
        'query': {'queryState': {'Category': {'projections': [proj(colonne('Series', 'annee'))]},
                                 'Y': {'projections': [proj(mesure(m_a), 'Appartements'), proj(mesure(m_m), 'Maisons'),
                                                       proj(mesure(m_af), 'France appartements'), proj(mesure(m_mf), 'France maisons')]}},
                  'sortDefinition': {'sort': [{'field': colonne('Series', 'annee'), 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [par_serie(m_a, fill=couleur(GRIS)), par_serie(m_m, fill=couleur(VERT)),
                          par_serie(m_af, fill=couleur(GRIS_CLAIR)), par_serie(m_mf, fill=couleur('#C5E08F'))],
            'lineStyles': [{'properties': {'lineChartType': lit('linear'), 'strokeWidth': lit(3), 'showMarker': lit(True),
                                           'markerShape': lit('circle'), 'markerSize': lit(4)}},
                           par_serie(m_af, lineStyle=lit('dashed')), par_serie(m_mf, lineStyle=lit('dashed'))],
            'valueAxis': axe_texte(show=lit(True), labelDisplayUnits=lit(1), gridlineShow=lit(True), gridlineColor=couleur('#E6E7E8')),
            'categoryAxis': axe_texte(show=lit(True), axisType=lit('Categorical'), gridlineShow=lit(False)),
            'legend': props(show=lit(True), position=lit('Bottom'), showTitle=lit(False), fontFamily=lit('Arial'), fontSize=lit(10),
                            labelColor=couleur(GRIS)),
            'labels': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)},
        filtres=[filtre_visuel('series_prix', 'Series', 'serie', ['prix_m2_maisons', 'prix_m2_appartements'])])
    p.ajouter('prix_note', x0 + 22, yb + 270, 646, 24, note('Pointillés : France.'))

    # qui occupe les logements
    xs = x0 + 706
    p.ajouter('statut_fond', xs, yb, 420, 302, cadre('#FFFFFF'))
    p.ajouter('statut_titre', xs + 22, yb + 14, 376, 28, puce('Qui occupe les logements ?', 13))
    st = [('Propriétaires', VERT), ('Locataires du privé', '#C5E08F'), ('Locataires HLM', GRIS), ('Logés gratuitement', '#D9DADB')]
    p.ajouter('statut', xs + 12, yb + 44, 396, 150, barres_comparees('statut_occupation', st),
              filtres=filtres_repartition('statut_occupation') + [filtre_visuel('lignes_statut', 'Comparaison', 'Ligne', ['Territoire', 'France'])])
    p.ajouter('statut_legende', xs + 22, yb + 198, 376, 50, legende(st, par_ligne=2))
    p.ajouter('statut_note', xs + 22, yb + 266, 376, 26, note('Locataires du privé : logement vide ou meublé.'))

    # loyers et tension du marché
    xl = x0 + 1142
    p.ajouter('loyers_fond', xl, yb, 420, 302, cadre('#FFFFFF'))
    p.ajouter('loyers_titre', xl + 22, yb + 14, 376, 28, puce('Loyers et tension du marché', 13))
    p.ajouter('loyers_texte', xl + 22, yb + 50, 376, 200, texte_mesure('Loyers et tension (texte)', 11, False, GRIS, vertical='top'))
    p.ajouter('loyers_note', xl + 22, yb + 266, 376, 26, note('Zonage ABC : de A (marché le plus tendu) à C.'))


def visuels_revenus(p, x0):
    # quatre cartes
    w, y = 378, 272
    xs = [round(x0 + i * (w + 16.67)) for i in range(4)]
    for i, x in enumerate(xs):
        p.ajouter(f'carte_{i}_fond', x, y, w, 172, cadre('#FFFFFF'))
    cartes = [('Niveau de vie médian', 'Niveau de vie médian', ('mesure', 'Niveau de vie (texte)')),
              ('Niveau de vie des locataires', 'Niveau de vie des locataires', ('texte', 'médiane des ménages locataires (Filosofi)')),
              ('Taux de pauvreté', 'Taux de pauvreté', ('france', 'Taux de pauvreté (France)')),
              ('Aides au logement', 'Foyers aidés au logement', ('mesure', 'Aides au logement (texte)'))]
    for i, (titre, m_val, (genre, sous)) in enumerate(cartes):
        x = xs[i]
        p.ajouter(f'carte_{i}_titre', x + 22, y + 14, w - 44, 28, puce(titre, 13))
        p.ajouter(f'carte_{i}_valeur', x + 8, y + 44, 260, 60, carte_chiffre(m_val, 32))
        if genre == 'mesure':
            p.ajouter(f'carte_{i}_texte', x + 22, y + 110, w - 44, 50, texte_mesure(sous, 10, False, '#7A7D82'))
        elif genre == 'texte':
            p.ajouter(f'carte_{i}_texte', x + 22, y + 110, w - 44, 30, note(sous))
        else:
            p.ajouter(f'carte_{i}_texte', x + 22, y + 118, 70, 26, note('France :'))
            p.ajouter(f'carte_{i}_france', x + 72, y + 108, 110, 40, carte_chiffre(sous, 11, '#7A7D82'))

    # revenu fiscal de référence, territoire et France
    yb = 460
    p.ajouter('revenu_fond', x0, yb, 860, 572, cadre('#FFFFFF'))
    titre_dynamique(p, 'revenu_titre', x0 + 22, yb + 14, 816, 'Titre revenu fiscal')
    series = [('Part répartition', 'Territoire', VERT), ('Part répartition (France)', 'France', GRIS_CLAIR)]
    p.ajouter('revenu', x0 + 12, yb + 48, 836, 430, graphique_series(colonne('Repartitions', 'modalite'), series),
              filtres=filtres_repartition('revenu_fiscal'))
    p.ajouter('revenu_legende', x0 + 22, yb + 484, 816, 26, legende([('Territoire choisi', VERT), ('France', GRIS_CLAIR)]))
    p.ajouter('revenu_note', x0 + 22, yb + 530, 816, 26, note('Part des foyers fiscaux des communes détaillées par tranche de revenu.'))

    # effort d'achat indicatif
    xr, wr = x0 + 876, 686
    p.ajouter('effort_fond', xr, yb, wr, 214, cadre('#FFFFFF'))
    p.ajouter('effort_titre', xr + 22, yb + 14, wr - 44, 28, puce('Effort d’achat indicatif', 13))
    p.ajouter('effort', xr + 22, yb + 48, wr - 44, 52, texte_mesure('Effort pour acheter (texte)', 30, True, GRIS))
    p.ajouter('effort_explication', xr + 22, yb + 104, wr - 44, 40, texte_mesure('Effort pour acheter (explication)', 11, False, GRIS))
    p.ajouter('effort_pastille', xr + 22, yb + 148, 150, 24,
              bouton('Indicateur à valider', None, taille=10, coul=GRIS, fond='#FFC400', contour=False))
    p.ajouter('effort_note', xr + 22, yb + 178, wr - 44, 28,
              note('Calcul simple : prix médian au m² × 70 / niveau de vie médian. Ordre de grandeur, hors crédit et apport.'))

    # écarts de niveau de vie : territoire, parent, France
    ye = yb + 230
    p.ajouter('ecarts_fond', xr, ye, wr, 342, cadre('#FFFFFF'))
    titre_dynamique(p, 'ecarts_titre', xr + 22, ye + 14, wr - 44, 'Titre écarts de niveau de vie')
    ordre = colonne('Comparaison', 'Ordre')
    cols = [(ordre, ' '), (mesure('Nom comparé'), 'Territoire'), (mesure('Niveau de vie D1 comparé'), '10 % les plus modestes sous'),
            (mesure('Niveau de vie médian comparé'), 'Médiane'), (mesure('Niveau de vie D9 comparé'), '10 % les plus aisés au-dessus de')]
    blanc = couleur('#FFFFFF')
    p.ajouter('ecarts', xr + 12, ye + 50, wr - 24, 200, {
        'visualType': 'tableEx',
        'query': {'queryState': {'Values': {'projections': [proj(c, n) for c, n in cols]}},
                  'sortDefinition': {'sort': [{'field': ordre, 'direction': 'Ascending'}]}},
        'objects': {
            'columnHeaders': props(fontFamily=lit('Arial'), fontSize=lit(10), bold=lit(True), fontColor=couleur('#7A7D82'), backColor=blanc,
                                   wordWrap=lit(True)),
            'values': props(fontFamily=lit('Arial'), fontSize=lit(12), fontColorPrimary=couleur(GRIS), fontColorSecondary=couleur(GRIS),
                            backColorPrimary=blanc, backColorSecondary=blanc),
            'columnWidth': [{'properties': {'value': lit(1)}, 'selector': {'metadata': 'Comparaison.Ordre'}},
                            {'properties': {'value': lit(170)}, 'selector': {'metadata': 'Mesures.Nom comparé'}}]
                           + [{'properties': {'value': lit(140)}, 'selector': {'metadata': f'Mesures.{m}'}}
                              for m in ('Niveau de vie D1 comparé', 'Niveau de vie médian comparé', 'Niveau de vie D9 comparé')],
            'columnFormatting': [{'properties': {'fontColor': blanc}, 'selector': {'metadata': 'Comparaison.Ordre'}},
                                 {'properties': {'fontColor': couleur(VERT), 'styleValues': lit(True)},
                                  'selector': {'metadata': 'Mesures.Niveau de vie médian comparé'}}],
            'grid': props(gridHorizontal=lit(True), gridHorizontalColor=couleur('#E6E7E8'), gridVertical=lit(False), rowPadding=lit(8)),
            'total': props(totals=lit(False))},
        'visualContainerObjects': conteneur(None)})
    p.ajouter('ecarts_note', xr + 22, ye + 280, wr - 44, 48,
              note('Niveau de vie annuel par unité de consommation : 10 % des habitants sont sous le premier chiffre (D1), '
                   '10 % au-dessus du dernier (D9).'))


# ------------------------------------------------------------------------------------------------- composants
def entete(p, page_active):
    p.ajouter('entete_fond', 0, 0, W, 96, cadre('#FFFFFF', 0))
    p.ajouter('entete_logo', 36, 12, 200, 72, {'visualType': 'image', 'objects': {
        'general': props(imageUrl=ressource('logo_procivis.png')), 'imageScaling': props(imageScalingType=lit('Fit'))},
        'visualContainerObjects': conteneur(None)})
    p.ajouter('entete_trait', 264, 22, 2, 52, cadre(BORDURE, 0))
    p.ajouter('entete_titre', 290, 14, 900, 70, texte([[('Besoins en logement en France', 21, True, GRIS)],
                                                       [('Combien de logements, où, pour qui, quand : la France à toutes les échelles', 13, False, '#7A7D82')]]))
    p.ajouter('entete_date', 1384, 22, 500, 26, texte_mesure('Données au', 11, True, GRIS, 'right'))
    p.ajouter('entete_rythme', 1384, 48, 500, 22, texte([[('actualisées le 3 de chaque mois', 11, False, '#7A7D82')]]))
    # onglets : un bouton par page, pictogramme vert (blanc sur l'onglet actif)
    x, larg, pas = 36, 176, 185.33
    for i, (nom, _, onglet, icone, *_r) in enumerate(PAGES):
        actif = nom == page_active
        p.ajouter(f'onglet_{nom}', round(x + i * pas), 106, larg, 38,
                  bouton(onglet, 'PageNavigation', nom, actif, f'{icone}_{"blanc" if actif else "vert"}.svg'))


def panneau(p, kind):
    """Panneau de gauche : niveau, territoire (avec recherche), période, besoin ; segments synchronisés entre les pages."""
    p.ajouter('panneau_fond', 24, 172, 290, 860, cadre('#FFFFFF'))
    p.ajouter('panneau_titre_territoire', 40, 190, 260, 26, puce('Territoire'))
    p.ajouter('segment_niveau', 40, 218, 260, 138, segment('Territoires', 'niveau', 'Niveau', defaut='France'))
    voir_liste = kind in ('complet', 'fiche', 'simple')
    bas_liste = {'complet': 650, 'fiche': 760, 'simple': 900}.get(kind, 650)
    p.ajouter('segment_territoire', 40, 360, 260, bas_liste - 360,
              segment('Territoires', 'nom', 'Territoire', recherche=True), cache=not voir_liste)
    y = bas_liste + 10
    voir_periode = kind in ('complet', 'ou', 'fiche')
    voir_besoin = kind in ('complet', 'ou')
    if kind == 'ou':
        y = 360
    if voir_periode:
        p.ajouter('panneau_titre_periode', 40, y, 260, 26, puce('Période')); y += 28
    p.ajouter('segment_periode', 40, y if voir_periode else 1000, 260, 84, segment('Periode', 'Periode', 'Periode', defaut='2030-2040'),
              cache=not voir_periode)
    if voir_periode: y += 92
    if voir_besoin:
        p.ajouter('panneau_titre_besoin', 40, y, 260, 26, puce('Besoin')); y += 28
    p.ajouter('segment_besoin', 40, y if voir_besoin else 1000, 260, 58, segment('Type_besoin', 'Type de besoin', 'Besoin', defaut='Par an'),
              cache=not voir_besoin)
    if voir_besoin: y += 66
    if kind == 'ou':
        p.ajouter('panneau_titre_region', 40, y, 260, 26, puce('Région')); y += 28
        p.ajouter('segment_region', 40, y, 260, 40, segment('Territoires', 'nom_region', 'Region_ou', mode='Dropdown', unique=False)); y += 48
    p.ajouter('effacer', 40, y + 4, 260, 26, bouton('Effacer les sélections', 'ClearAllSlicers', taille=11, coul=BLEU, contour=False,
                                                    fond='#FFFFFF', forme='rectangle'))
    p.ajouter('panneau_note', 40, 940, 260, 80, texte([[('Choisissez un niveau puis un territoire : toutes les pages suivent ce choix. '
                                                         'Survolez un chiffre pour lire sa définition.', 10, False, '#7A7D82')]]))


def page_json(nom, nom_affiche, cachee=False, interactions=None):
    d = {'$schema': SCH + 'page/2.0.0/schema.json', 'name': nom, 'displayName': nom_affiche, 'displayOption': 'FitToPage',
         'height': H, 'width': W,
         'objects': {'background': props(color=couleur(FOND), transparency=lit(0)),
                     'outspace': props(color=couleur(FOND), transparency=lit(0))}}
    if cachee: d['visibility'] = 'HiddenInViewMode'
    if interactions: d['visualInteractions'] = interactions
    return d


def construire_page(nom, nom_affiche, panneau_kind, question, retenir, sources):
    p = Page(nom)
    entete(p, nom)
    x0 = 334 if panneau_kind else 24
    larg = W - 24 - x0
    if panneau_kind:
        panneau(p, panneau_kind)
        p.ajouter('vous_regardez', x0, 168, 1200, 26, texte_mesure('Vous regardez (Où)' if nom == 'ou' else 'Vous regardez', 13, False, '#7A7D82'))
    else:
        p.ajouter('rubrique', x0, 168, 600, 26, texte([[(SOUS_TITRES.get(nom, nom_affiche), 13, True, '#7A7D82')]]))
    p.ajouter('question', x0, 192, larg, 42, texte([[(question, 21, True, GRIS)]]))
    if retenir in ('conclusion', 'conclusion_fiche'):
        p.ajouter('conclusion_fond', x0, 240, larg, 90, cadre('#FFFFFF'))
        p.ajouter('conclusion_titre', x0 + 102, 252, larg - 130, 34, texte_mesure('Conclusion (titre)', 16, True, GRIS))
        p.ajouter('conclusion_phrase', x0 + 102, 286, larg - 130, 32,
                  texte_mesure('Conclusion (phrase)' if retenir == 'conclusion' else 'Conclusion (phrase fiche)', 13, False, GRIS))
    elif retenir:
        p.ajouter('a_retenir_pastille', x0, 236, 78, 22, bouton('À retenir', None, actif=True, taille=10, forme='pill'))
        p.ajouter('a_retenir', x0 + 88, 233, larg - 88, 28, texte_mesure(retenir, 13, False, GRIS))
    if nom == 'combien_quand':
        visuels_combien_quand(p, x0)
    elif nom == 'ou':
        visuels_ou(p, x0)
    elif nom == 'fiche_territoire':
        visuels_fiche(p, x0)
    elif nom == 'pour_qui':
        visuels_pour_qui(p, x0)
    elif nom == 'quels_logements':
        visuels_quels_logements(p, x0)
    elif nom == 'revenus':
        visuels_revenus(p, x0)
    elif nom == 'emploi':
        visuels_emploi(p, x0)
    elif nom == 'accueil':
        visuels_accueil(p, x0)
    elif nom == 'methode':
        visuels_methode(p, x0)
    elif nom == 'climat_risques':
        visuels_climat(p, x0)
    p.ajouter('sources', x0, 1036, larg, 40, texte([[(sources, 10, False, '#7A7D82')]]))
    # le territoire choisi ne réduit pas la liste des niveaux (sinon, après « Gironde », seul « Département » resterait)
    interactions = [{'source': 'segment_territoire', 'target': 'segment_niveau', 'type': 'NoFilter'}] if panneau_kind else []
    if nom == 'ou':   # le territoire choisi dans le panneau ne filtre ni la région, ni « Vous regardez », ni les cartes et tableaux
        # (la phrase du décompte aussi : sous le filtre du territoire choisi, ses comptes de territoires valent 0)
        cibles = (['segment_region', 'vous_regardez', 'decompte', 'decompte_note', 'classement']
                  + [f'carte_{f}' for _, f in CARTES])
        interactions += [{'source': s, 'target': t, 'type': 'NoFilter'}
                        for s in ('segment_niveau', 'segment_territoire') for t in cibles]
    return page_json(nom, nom_affiche, interactions=interactions), p


def page_controle():
    p = Page('controle')
    p.ajouter('titre', 24, 20, 1872, 64, texte([[('Contrôle des chiffres (page masquée)', 21, True, GRIS)],
                                                [('Chaque écart doit valoir 0. Valeurs attendues : base publiée le 4 novembre 2026 '
                                                  '(à mettre à jour avec pipeline/test_powerbi.py si le SDES ou Sitadel changent).', 11, False, '#7A7D82')]]))
    p.ajouter('bilan', 24, 96, 1872, 36, texte_mesure('Contrôle (bilan)', 16, True, GRIS, fond='#FFFFFF'))
    champs = [colonne('Controles', 'Controle'), colonne('Controles', 'Attendu'), mesure('Contrôle obtenu'), mesure('Contrôle écart')]
    p.ajouter('tableau_controles', 24, 150, 1200, 520, {
        'visualType': 'tableEx', 'query': {'queryState': {'Values': {'projections': [projection(c) for c in champs]}}},
        'objects': {'columnHeaders': props(fontFamily=lit('Arial'), fontSize=lit(11), bold=lit(True), fontColor=couleur(GRIS)),
                    'values': props(fontFamily=lit('Arial'), fontSize=lit(11), fontColorPrimary=couleur(GRIS)),
                    'total': props(totals=lit(False))},
        'visualContainerObjects': conteneur('#FFFFFF')})
    return page_json('controle', 'Contrôle', cachee=True), p


# ------------------------------------------------------------------------------------------------- thème
THEME = {
    'name': 'Procivis 2025',
    'dataColors': ['#97C33D', '#515459', '#A9ABAF', '#C5E08F', '#005CCE', '#61D2D1', '#00ACFF', '#FFC400', '#FF3E65'],
    'foreground': GRIS, 'foregroundNeutralSecondary': '#7A7D82', 'foregroundNeutralTertiary': GRIS_CLAIR,
    'background': '#FFFFFF', 'backgroundLight': FOND, 'backgroundNeutral': BORDURE,
    'tableAccent': VERT, 'good': VERT, 'neutral': '#FFC400', 'bad': '#FF3E65',
    'maximum': VERT, 'center': '#FFC400', 'minimum': '#FF3E65', 'null': GRIS_CLAIR,
    'hyperlink': BLEU, 'visitedHyperlink': BLEU,
    'textClasses': {
        'callout': {'fontSize': 33, 'fontFace': 'Arial', 'color': GRIS},
        'largeTitle': {'fontSize': 21, 'fontFace': 'Arial', 'color': GRIS},
        'header': {'fontSize': 13, 'fontFace': 'Arial', 'color': GRIS},
        'title': {'fontSize': 11, 'fontFace': 'Arial', 'color': GRIS},
        'largeLabel': {'fontSize': 13, 'fontFace': 'Arial', 'color': GRIS},
        'largeLightLabel': {'fontSize': 13, 'fontFace': 'Arial', 'color': '#7A7D82'},
        'label': {'fontSize': 11, 'fontFace': 'Arial', 'color': GRIS},
        'semiboldLabel': {'fontSize': 11, 'fontFace': 'Arial', 'color': GRIS},
        'boldLabel': {'fontSize': 11, 'fontFace': 'Arial', 'color': GRIS},
        'lightLabel': {'fontSize': 11, 'fontFace': 'Arial', 'color': '#7A7D82'},
        'smallLabel': {'fontSize': 11, 'fontFace': 'Arial', 'color': GRIS},
        'smallLightLabel': {'fontSize': 11, 'fontFace': 'Arial', 'color': '#7A7D82'},
        'smallDataLabel': {'fontSize': 11, 'fontFace': 'Arial', 'color': GRIS},
    },
    'visualStyles': {
        '*': {'*': {
            'background': [{'show': True, 'color': {'solid': {'color': '#FFFFFF'}}, 'transparency': 0}],
            'border': [{'show': False, 'color': {'solid': {'color': BORDURE}}, 'radius': 12}],
            'dropShadow': [{'show': False}],
            'padding': [{'top': 16, 'bottom': 16, 'left': 22, 'right': 22}],
            'title': [{'show': True, 'fontColor': {'solid': {'color': GRIS}}, 'fontSize': 13, 'bold': True,
                       'fontFamily': 'Arial', 'alignment': 'left'}],
            'subTitle': [{'fontColor': {'solid': {'color': '#7A7D82'}}, 'fontSize': 11, 'fontFamily': 'Arial'}],
            'visualHeader': [{'show': True}],
            'categoryAxis': [{'fontSize': 11, 'fontFamily': 'Arial', 'labelColor': {'solid': {'color': GRIS}}, 'gridlineShow': False}],
            'valueAxis': [{'fontSize': 11, 'fontFamily': 'Arial', 'labelColor': {'solid': {'color': GRIS}},
                           'gridlineColor': {'solid': {'color': '#E6E7E8'}}}],
            'legend': [{'fontSize': 11, 'fontFamily': 'Arial', 'labelColor': {'solid': {'color': GRIS}}, 'position': 'Bottom'}],
            'labels': [{'fontSize': 11, 'fontFamily': 'Arial', 'color': {'solid': {'color': GRIS}}}],
        }},
        'page': {'*': {'background': [{'color': {'solid': {'color': FOND}}, 'transparency': 0}],
                       'outspace': [{'color': {'solid': {'color': FOND}}, 'transparency': 0}]}},
        'card': {'*': {'labels': [{'fontSize': 33, 'fontFamily': 'Arial', 'color': {'solid': {'color': GRIS}}}],
                       'categoryLabels': [{'fontSize': 11, 'fontFamily': 'Arial', 'color': {'solid': {'color': '#7A7D82'}}}]}},
        'tableEx': {'*': {'columnHeaders': [{'fontSize': 11, 'fontFamily': 'Arial', 'fontColor': {'solid': {'color': '#7A7D82'}}}],
                          'values': [{'fontSize': 11, 'fontFamily': 'Arial', 'fontColorPrimary': {'solid': {'color': GRIS}}}],
                          'grid': [{'gridHorizontalColor': {'solid': {'color': '#E6E7E8'}}}]}},
    },
}


def ecrire(projet, nom):
    rap = projet / f'{nom}.Report'
    d = rap / 'definition'
    (d / 'pages').mkdir(parents=True, exist_ok=True)
    reg = rap / 'StaticResources' / 'RegisteredResources'
    reg.mkdir(parents=True, exist_ok=True)
    base = rap / 'StaticResources' / 'SharedResources' / 'BaseThemes'
    base.mkdir(parents=True, exist_ok=True)
    # thème de base livré avec Power BI Desktop (copié depuis l'installation), thème Procivis, logo, pictogrammes
    import subprocess
    # sans Power BI Desktop (poste sans Windows, session en ligne) : copie du thème de base gardée dans outils/
    try:
        src_base = subprocess.run(['powershell', '-NoProfile', '-Command',
                                   '(Get-AppxPackage -Name "Microsoft.MicrosoftPowerBIDesktop").InstallLocation'],
                                  capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        src_base = ''
    fb = Path(src_base) / 'bin' / 'WebView2Resources' / 'minerva' / 'sharedresources' / 'BaseThemes' / f'{THEME_BASE}.json'
    if not (src_base and fb.exists()):
        fb = Path(__file__).resolve().parent / f'theme_base_{THEME_BASE}.json'
    shutil.copyfile(fb, base / f'{THEME_BASE}.json')
    theme_txt = json.dumps(THEME, ensure_ascii=False, indent=2)
    (projet / 'theme_procivis.json').write_text(theme_txt, encoding='utf-8', newline='\n')
    (reg / 'theme_procivis.json').write_text(theme_txt, encoding='utf-8', newline='\n')
    shutil.copyfile(MAQUETTE / 'logo_procivis.png', reg / 'logo_procivis.png')
    import pages_v4   # pages de la restitution v4 (maquette rapport/maquette/v4) ; importé ici, car il importe ce module
    icones = pages_v4.ecrire_pictogrammes(reg)   # pictogrammes des onglets, des titres de blocs et des tuiles
    items = [{'name': 'theme_procivis.json', 'path': 'theme_procivis.json', 'type': 'CustomTheme'},
             {'name': 'logo_procivis.png', 'path': 'logo_procivis.png', 'type': 'Image'}]
    items += [{'name': i, 'path': i, 'type': 'Image'} for i in icones]
    # contours des cartes (TopoJSON de docs/geo, produit par pipeline/contours.py) : cartes d'un seul niveau (EPCI, départements)
    # et carte de tous les niveaux réunis (pages Où, Emploi, Climat)
    for fichier in ('departements', 'epci'):
        shutil.copyfile(GEO / f'{fichier}.topojson', reg / f'carte_{fichier}.json')
        items.append({'name': f'carte_{fichier}.json', 'path': f'carte_{fichier}.json', 'type': 'ShapeMap'})
    items.append(pages_v4.ecrire_carte_combinee(reg))
    items.append(pages_v4.ecrire_carte_combinee(reg, communes=True))   # page Où seulement
    report = {'$schema': SCH + 'report/3.0.0/schema.json',
              'themeCollection': {'baseTheme': {'name': THEME_BASE, 'reportVersionAtImport': VERSIONS, 'type': 'SharedResources'},
                                  'customTheme': {'name': 'theme_procivis.json', 'reportVersionAtImport': VERSIONS, 'type': 'RegisteredResources'}},
              'objects': {'outspacePane': props(expanded=lit(False), visible=lit(True))},
              'publicCustomVisuals': [pages_v4.DENEB],   # Deneb (AppSource, certifié) : page masquée « Essai Deneb »
              'resourcePackages': [{'name': 'SharedResources', 'type': 'SharedResources',
                                    'items': [{'name': THEME_BASE, 'path': f'BaseThemes/{THEME_BASE}.json', 'type': 'BaseTheme'}]},
                                   {'name': 'RegisteredResources', 'type': 'RegisteredResources', 'items': items}],
              'settings': {'useStylableVisualContainerHeader': True, 'exportDataMode': 'AllowSummarized',
                           'defaultDrillFilterOtherVisuals': True, 'allowChangeFilterTypes': True, 'useEnhancedTooltips': True,
                           'useDefaultAggregateDisplayName': True}}
    ecrire_json(d / 'report.json', report)
    ecrire_json(d / 'version.json', {'$schema': SCH + 'versionMetadata/1.0.0/schema.json', 'version': '2.0.0'})
    pages = pages_v4.pages() + [page_controle()]
    ecrire_json(d / 'pages' / 'pages.json', {'$schema': SCH + 'pagesMetadata/1.0.0/schema.json',
                                             'pageOrder': [pj['name'] for pj, _ in pages], 'activePageName': 'en_synthese'})
    for pj, p in pages:
        dp = d / 'pages' / pj['name']
        ecrire_json(dp / 'page.json', pj)
        for v in p.visuels:
            ecrire_json(dp / 'visuals' / v['name'] / 'visual.json', v)
    ecrire_json(rap / 'definition.pbir', {'$schema': 'https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json',
                                         'version': '4.0', 'datasetReference': {'byPath': {'path': f'../{nom}.SemanticModel'}}})
    ecrire_json(rap / '.platform', {'$schema': 'https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json',
                                    'metadata': {'type': 'Report', 'displayName': nom},
                                    'config': {'version': '2.0', 'logicalId': '3b9d8f1e-5c2a-4e7b-9f10-6a4d2c8e1b73'}})
    return sum(len(p.visuels) for _, p in pages)


def ecrire_json(chemin, obj):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8', newline='\n')
