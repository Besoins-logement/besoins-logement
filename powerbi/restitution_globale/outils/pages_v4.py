# -*- coding: utf-8 -*-
"""Pages de la restitution v4 (maquette validée le 1er décembre 2026 : rapport/maquette/v4, dix images 1920 x 1080).

Dix pages : En synthèse, Aujourd'hui, Demain, Où, Pour qui, Logements, Revenus, Emploi, Climat, Méthode (plus la page masquée
Contrôle). Les positions reprennent les images de la maquette. Les blocs sans équivalent natif sont des images SVG calculées
par des mesures (mesures_v4.py, dossier « Images ») ; leurs tailles viennent de mesures_v4.TAILLES.
Les pictogrammes (onglets, titres de blocs, tuiles) sont des fichiers SVG écrits dans les ressources du rapport
(ecrire_pictogrammes), à partir des tracés de la maquette (svg_dax.ICO)."""
import mesures  # noqa: F401  (doit être importé avant mesures_v4)
from mesures_v4 import TAILLES
from svg_dax import ICO, PALE, VERT, GRIS, GRIS_CL, GRIS_TXT, JAUNE, ROSE, FOND, VERT_FONCE
import rapport as R
import mesures_v5 as V5
from rapport import (Page, texte, cadre, texte_mesure, bouton, segment, image_mesure, carte_chiffre, colonne, mesure, proj, lit,
                     props, couleur, couleur_fx, conteneur, ressource, par_serie, axe_texte, filtre_visuel, filtre_mesure,
                     graphique_series, filtres_repartition, barres_decennies, operateur, carte, cartes_du_niveau, legende, note,
                     page_json, W, TOOLTIPS_CARTE)

GRIS_NOTE = '#7A7D82'

# (nom technique, onglet, pictogramme, panneau, question de la page, sources)
SCEN_SRC = 'scénario choisi (haut par défaut)' if V5.B.SCENARIOS else 'scénario haut'   # lot B1
SRC_B = ('Sources : base « Besoins en logement » (Procivis, Licence ouverte), d’après SDES, besoins en logements 2030-2050 (juin 2025), '
         + SCEN_SRC + ' ; Sitadel (SDES). Chiffres arrondis à la dizaine.')
PAGES = [
    ('en_synthese', 'En synthèse', 'cible', True,
     'En synthèse : que faut-il construire, combien, pour qui et où ? Besoin actuel 2020-2030',
     SRC_B.replace(' Chiffres arrondis à la dizaine.', '') + ' DGFiP, Insee, RPLS, SRU, DVF, ANIL, ANCOLS.'),
    ('ou', 'Où', 'carte', True, 'Où le besoin actuel est-il couvert ?', SRC_B + ' Contours : IGN, Admin Express.'),
    ('aujourdhui', 'Aujourd’hui', 'horloge', True, 'Le besoin actuel est-il couvert par les logements réellement construits ?', SRC_B),
    ('production', 'Production', 'briques', True, 'Que construit-on, produit par produit, face au besoin ?',
     'Sources : base « Besoins en logement » (Procivis, Licence ouverte) ; SDES : RPLS (mises en service 2022-2024), ECLN, Sitadel, '
     'EPTB ; SNE, demande de logement social ; Cerema, consommation d’espaces. Chiffres arrondis à la dizaine.'),
    ('demain', 'Demain', 'tendance', True, 'Si le rythme actuel se maintient, le besoin sera-t-il couvert en 2030-2040 et en 2040-2050 ?', SRC_B),
    ('pour_qui', 'Pour qui', 'menages', True, 'Combien de ménages faut-il loger, et lesquels ?',
     'Sources : Insee, recensements de la population 2012, 2017 et 2023 ; SDES, besoins en logements 2030-2050 (juin 2025), ' + SCEN_SRC + '.'),
    ('emmenages', 'Emménagés', 'personne', True, 'Qui emménage, et dans quels logements ?',
     'Sources : Insee, recensement de la population 2023 : habitants qui ont changé de logement dans l’année (MIG1), logements des '
     'ménages emménagés depuis moins de deux ans, catégorie socioprofessionnelle de la personne de référence.'),
    ('profils', 'Profils', 'calques', True, 'Quels profils, quels métiers, quelles situations ?',
     'Sources : Insee, recensement de la population et Filosofi ; profils de ménages de la base « Besoins en logement ».'),
    ('logements', 'Logements', 'immeuble', True, 'Quels logements, à quel prix, face à quels ménages ?',
     'Sources : Insee, recensement ; SDES, Sitadel ; DGFiP, DVF ; ANIL, carte des loyers ; LOVAC ; zonages ABC et zones tendues.'),
] + ([('marches', 'Marchés', 'cle', True, 'Que coûte le neuf, combien s’en vend-il, et quelle pression sur le foncier et le logement social ?',
        'Sources : ' + ' ; '.join(s_ for k_, s_ in [('neuf', 'SDES, ECLN'), ('maison', 'SDES, EPTB'), ('social', 'SNE, demande de logement social'),
                                                   ('foncier', 'Cerema, consommation d’espaces'), ('ptz', 'SGFGAS, prêts à taux zéro')]
                                if k_ in [b_[0] for b_ in V5.MARCHES]) + ' ; DGFiP, DVF ; SDES, Sitadel.')] if V5.MARCHES else []) + [
    ('revenus', 'Revenus', 'euro', True, 'Les ménages peuvent-ils se loger, et sous quels plafonds ?',
     'Sources : Insee, Filosofi ; DGFiP, impôt sur le revenu par commune (IRCOM) ; DGFiP, DVF ; ANCOLS, Panorama du logement social ; '
     'plafonds de ressources 2026.'),
    ('emploi', 'Emploi', 'emploi', True, 'Le territoire attire-t-il des habitants et des emplois ?',
     'Sources : Urssaf, emploi salarié privé au 31 décembre ; Insee, recensements et populations historiques ; ANCT, Territoires d’industrie.'),
    ('climat', 'Climat', 'feuille', True, 'Où et comment construire face au climat et à la rénovation ?',
     'Sources : ADEME, DPE ; Insee, recensement ; CCR et ministère de l’Intérieur, arrêtés CatNat ; liste des communes exposées au recul '
     'du trait de côte ; RE2020' + (' ; BRGM, retrait-gonflement des argiles (Géorisques).' if V5.ARGILES else '.')),
    ('methode', 'Méthode', 'livre', False, 'D’où viennent les chiffres et comment les lire ?',
     'Rapport réalisé par la Procivis à partir de données publiques. Licence ouverte 2.0. Contact : équipe data de la Procivis.'),
    ('parametres', 'Hypothèses', 'regle', False, 'Quelles hypothèses chiffrées, quelles données, quels mots ?',
     'Rapport réalisé par la Procivis à partir de données publiques. Licence ouverte 2.0. Contact : équipe data de la Procivis.'),
]

# v6 : pages en chapitres (le besoin et sa couverture, où, pour qui, que construire et à quel prix, contexte, méthode)
ORDRE_V6 = ['en_synthese', 'aujourdhui', 'production', 'demain', 'ou', 'pour_qui', 'emmenages', 'profils', 'logements', 'revenus', 'marches', 'emploi', 'climat',
            'methode', 'parametres']
PAGES = sorted(PAGES, key=lambda p_: ORDRE_V6.index(p_[0]))

# ------------------------------------------------------------------------------------------- pictogrammes (ressources)


def _svg_icone(nom, taille, coul, fond=None, cercle=None, icone=None):
    """Fichier SVG : pictogramme seul (fond None) ou centré dans un rond de couleur."""
    t = icone or taille * 0.5
    k = t / 24
    off = (taille - t) / 2
    g = (f'<g transform="translate({off:.1f},{off:.1f}) scale({k:.3f})" fill="none" stroke="{coul}" stroke-width="{2.2 / k * 0.45 / k * k:.2f}" '
         f'stroke-linecap="round" stroke-linejoin="round">{ICO[nom]}</g>')
    rond = f'<circle cx="{taille / 2}" cy="{taille / 2}" r="{taille / 2}" fill="{fond}"/>' if fond else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 {taille} {taille}">{rond}{g}</svg>'


def _legende_degrade(gauche, droite, couleurs, largeur=472, titre=None):
    x0 = 12 + (len(titre) * 7.6 + 12 if titre else 0) + len(gauche) * 7.4
    x1 = largeur - len(droite) * 7.4 - 12
    stops = ''.join(f'<stop offset="{i / (len(couleurs) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(couleurs))
    t = (f'<text x="{x0 - 8:.0f}" y="16" font-size="14" fill="{GRIS}" text-anchor="end">{gauche}</text>' if gauche else '')
    if titre:
        t = f'<text x="0" y="16" font-size="14" fill="{GRIS}">{titre}</text>' + t
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="22" viewBox="0 0 {largeur} 22" font-family="Arial">'
            f'<defs><linearGradient id="g">{stops}</linearGradient></defs>{t}'
            f'<rect x="{x0:.0f}" y="6" width="{x1 - x0:.0f}" height="10" rx="5" fill="url(#g)"/>'
            f'<text x="{largeur}" y="16" font-size="14" fill="{GRIS}" text-anchor="end">{droite}</text></svg>')


LEGENDES = {
    'v4_legende_classes.svg': (
        '<svg xmlns="http://www.w3.org/2000/svg" width="472" height="22" viewBox="0 0 472 22" font-family="Arial">'
        f'<circle cx="7" cy="11" r="7" fill="{VERT}"/><text x="19" y="16" font-size="13" fill="{GRIS}">couvert</text>'
        f'<circle cx="84" cy="11" r="7" fill="{JAUNE}"/><text x="96" y="16" font-size="13" fill="{GRIS}">avec les vacants</text>'
        f'<circle cx="213" cy="11" r="7" fill="{ROSE}"/><text x="225" y="16" font-size="13" fill="{GRIS}">non couvert</text>'
        f'<circle cx="320" cy="11" r="7" fill="#FFA3B5"/><text x="332" y="16" font-size="13" fill="{GRIS}">presque couvert</text>'
        '</svg>'),
    'v4_legende_seules.svg': _legende_degrade('25 %', '50 % des ménages', ('#EEF6E0', '#97C33D', '#4E7A12'), largeur=450),   # v7 : dégradés en vert (charte)
    'v4_legende_niveau_vie.svg': _legende_degrade('22 000 €', '31 000 €', ('#EEF6E0', '#97C33D', '#4E7A12'), largeur=466),
}


# v7 (V1) : code couleur unique, rappelé dans le panneau de gauche
def _code_couleur():
    # palette de la v6 (demande de l'équipe projet) : territoire en vert, parent en gris foncé, France en gris clair
    lignes = [('barre', '#97C33D', 'Territoire choisi'), ('barre', '#515459', 'Parent (région, département)'), ('barre', '#C9CBCE', 'France'),
              ('barre', '#4E7A12', 'Plus grande valeur du territoire'), ('rond', VERT, 'Couvert'), ('rond', JAUNE, 'Couvert avec les vacants'),
              ('rond', '#FFA3B5', 'Presque couvert (90 % et plus)'), ('rond', ROSE, 'Non couvert'),
              ('duo', '', 'Catégories (forme, produit…)')]
    out = ''
    for i, (forme, c, t) in enumerate(lignes):
        y = 14 + i * 26
        if forme == 'barre':
            out += f'<rect x="0" y="{y - 6}" width="22" height="12" rx="3" fill="{c}"/>'
        elif forme == 'rond':
            out += f'<circle cx="11" cy="{y}" r="7" fill="{c}"/>'
        else:
            out += f'<rect x="0" y="{y - 6}" width="10" height="12" rx="2" fill="#97C33D"/><rect x="12" y="{y - 6}" width="10" height="12" rx="2" fill="#A9ABAF"/>'
        out += f'<text x="32" y="{y + 5}" font-size="13" fill="{GRIS}">{t}</text>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="260" height="246" viewBox="0 0 260 246" font-family="Arial">' + out + '</svg>')


LEGENDES['v7_code_couleur.svg'] = _code_couleur()

def ecrire_pictogrammes(reg):
    """Écrit les pictogrammes v4 dans les ressources du rapport ; renvoie la liste des fichiers."""
    fichiers = {}
    for nom in ICO:
        # v7 (V1) : pictogrammes gris ; les noms « _vert » sont gardés pour ne pas renommer les ressources
        fichiers[f'v4_onglet_{nom}_vert.svg'] = _svg_icone(nom, 20, '#7A7C80', icone=20)
        fichiers[f'v4_onglet_{nom}_blanc.svg'] = _svg_icone(nom, 20, '#FFFFFF', icone=20)
        fichiers[f'v4_pastille_{nom}.svg'] = _svg_icone(nom, 36, GRIS, '#EEEFF0', icone=18)
        fichiers[f'v4_kpi_{nom}.svg'] = _svg_icone(nom, 56, GRIS, '#EEEFF0', icone=26)
        fichiers[f'v4_tuile_{nom}.svg'] = _svg_icone(nom, 32, '#7A7C80', '#FFFFFF', icone=16)
    fichiers['v4_tuile_cible_gris.svg'] = _svg_icone('cible', 32, GRIS, '#FFFFFF', icone=16)
    fichiers['v4_repere_badge.svg'] = _svg_icone('repere', 34, '#FFFFFF', VERT, icone=18)
    fichiers.update(LEGENDES)
    for f, contenu in fichiers.items():
        (reg / f).write_text(contenu, encoding='utf-8', newline='\n')
    return sorted(fichiers)


def topo_combine(fichiers=('regions', 'departements', 'zones_emploi', 'epci')):
    """Un seul TopoJSON avec les contours de plusieurs niveaux (objet « territoires ») : une seule carte Shape Map par page au lieu
    de quatre superposées (la carte vide du dessus captait la souris : ni info-bulle ni clic sur celle du dessous). Seuls les
    territoires qui ont des données sont dessinés (couleurs par défaut masquées), donc seul le niveau voulu apparaît."""
    import json
    topos = [json.loads((R.GEO / f'{f}.topojson').read_text(encoding='utf-8')) for f in fichiers]
    absolus = []   # arcs en coordonnées réelles
    for t in topos:
        (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']
        arcs = []
        for a in t['arcs']:
            x = y = 0
            pts = []
            for dx, dy in a:
                x += dx; y += dy
                pts.append((x * sx + tx, y * sy + ty))
            arcs.append(pts)
        absolus.append(arcs)
    sx = min(t['transform']['scale'][0] for t in topos)
    sy = min(t['transform']['scale'][1] for t in topos)
    tx = min(p[0] for arcs in absolus for a in arcs for p in a)
    ty = min(p[1] for arcs in absolus for a in arcs for p in a)
    arcs_out, geoms = [], []

    def decaler(x, off):
        if isinstance(x, list):
            return [decaler(e, off) for e in x]
        return x + off if x >= 0 else ~(~x + off)
    for t, arcs in zip(topos, absolus):
        off = len(arcs_out)
        for a in arcs:
            q = [(round((x - tx) / sx), round((y - ty) / sy)) for x, y in a]
            arcs_out.append([list(q[0])] + [[q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]] for i in range(1, len(q))])
        for o in t['objects'].values():
            for g in o['geometries']:
                g = dict(g)
                if 'arcs' in g:
                    g['arcs'] = decaler(g['arcs'], off)
                geoms.append(g)
    return {'type': 'Topology', 'transform': {'scale': [sx, sy], 'translate': [tx, ty]},
            'objects': {'territoires': {'type': 'GeometryCollection', 'geometries': geoms}}, 'arcs': arcs_out}


def ecrire_carte_combinee(reg, communes=False):
    """Contours combinés : tous les niveaux (carte_territoires.json, 1,2 Mo) ou, pour la seule page Où, avec les communes
    (carte_territoires_communes.json, environ 7,5 Mo : les communes ne pèsent que sur cette page)."""
    import json
    nom = 'carte_territoires_communes.json' if communes else 'carte_territoires.json'
    fichiers = ('regions', 'departements', 'zones_emploi', 'epci') + (('communes',) if communes else ())
    (reg / nom).write_text(json.dumps(topo_combine(fichiers), ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    return {'name': nom, 'path': nom, 'type': 'ShapeMap'}


TOOLTIPS_CARTE_V4 = [('Territoire (carte)', 'Territoire'), ('Conclusion (carte)', 'Conclusion'), ('Besoin (carte)', 'Besoin par an'),
                     ('Construction actuelle (carte)', 'Construction actuelle'), ('Couverture (carte)', 'Couverture'),
                     ('Manque (carte)', 'Manque par an'), ('Besoin pour 1 000 ménages (carte)', 'Pour 1 000 ménages'),
                     ('Couverture au rythme 2013-2022 (carte)', 'Couverture au rythme 2013-2022')]


def carte_unique(mesure_couleur='Couleur carte', tooltips=TOOLTIPS_CARTE, table='Territoires', zoom=False, fichier='territoires'):
    """Shape Map sur les contours de tous les niveaux (carte_territoires.json) ; le niveau vient des filtres du visuel.
    zoom : boutons + et − et molette (page Où)."""
    v = carte(None, fichier, mesure_couleur, tooltips, table)
    if zoom:
        v['objects']['zoom'] = props(autoZoom=lit(True), selectionZoom=lit(False), manualZoom=lit(True))
    return v


def image(fichier):
    return {'visualType': 'image', 'objects': {'general': props(imageUrl=ressource(fichier)), 'imageScaling': props(imageScalingType=lit('Fit'))},
            'visualContainerObjects': conteneur(None)}


def img_mesure(p, nom, x, y, cle_taille, nom_mesure):
    w, h = TAILLES[cle_taille]
    p.ajouter(nom, x, y, w, h, image_mesure(nom_mesure))


# ------------------------------------------------------------------------------------------------- cadre commun


def entete(p, page_active):
    p.ajouter('entete_fond', 0, 0, W, 96, cadre('#FFFFFF', 0))
    p.ajouter('entete_logo', 36, 12, 200, 72, image('logo_procivis.png'))
    p.ajouter('entete_trait', 264, 22, 2, 52, cadre('#E6E7E9', 0))
    p.ajouter('entete_titre', 290, 14, 900, 40, texte([[('Besoins en logement en France', 21, True, GRIS)]]))
    p.ajouter('entete_sous_titre', 294, 54, 1000, 26, texte_mesure('Sous-titre en-tête', 13, False, GRIS_NOTE))
    # v7 (V5) : pastille foncée, nom en blanc, scénario ; pages de référence sur Méthode et Hypothèses
    img_mesure(p, 'entete_badge', 1206, 21, 'badge', 'Image badge référence' if page_active in ('methode', 'parametres') else 'Image badge')
    p.ajouter('entete_bas', 0, 153, W, 1, cadre('#E3E4E6', 0))
    # onglets en quatre groupes : synthèse | aujourd'hui, demain, où | pour qui … climat | annexes (plus petits, à droite)
    groupes = [['en_synthese'], ['aujourdhui', 'production', 'demain', 'ou'], [p_[0] for p_ in PAGES if p_[0] not in
               ('en_synthese', 'aujourdhui', 'production', 'demain', 'ou', 'methode', 'parametres')], ['methode', 'parametres']]
    ecart, saut, lib_annexe = 4, 10, 62   # v7 : moins d'espace entre groupes, pour l'onglet actif en gras
    n_pr = sum(len(g) for g in groupes[:3])
    larg = (1872 - lib_annexe - ecart * (n_pr + 2 - 4) - saut * 3) / (n_pr + 2 * 0.96)   # v7 : 15 onglets
    noms = {p_[0]: p_ for p_ in PAGES}
    x = 24.0
    for k_, g in enumerate(groupes):
        if k_ == 3:
            p.ajouter('onglets_annexes', round(x), 112, lib_annexe - 6, 26, texte([[('Annexes', 10, False, GRIS_NOTE)]], align='right'))
            x += lib_annexe
        for nom in g:
            if nom not in noms:
                continue
            _n, onglet, ico, *_r = noms[nom]
            actif = nom == page_active
            w_ = larg * (0.96 if k_ == 3 else 1)
            p.ajouter(f'onglet_{nom}', round(x), 106 if k_ < 3 else 110, round(w_), 38 if k_ < 3 else 32,
                      bouton(onglet, 'PageNavigation', nom, actif, f'v4_onglet_{ico}_{"blanc" if actif else "vert"}.svg',
                             taille=11))   # v7 : onglet actif en vert de la charte (l'équipe projet : le gris foncé ne plaît pas)
            x += w_ + ecart
        x += saut - ecart


def panneau(p):
    p.ajouter('panneau_fond', 24, 172, 290, 860, cadre('#FFFFFF', 16))
    p.ajouter('panneau_titre_niveau', 40, 194, 260, 26, R.puce('Niveau', 11))
    # v7 (V5) : niveaux en pastilles sur deux lignes (sans barre de défilement), territoire en liste déroulante avec recherche
    p.ajouter('segment_niveau', 40, 222, 260, 84, segment('Territoires', 'niveau', 'Niveau', defaut='France', horizontal=True, taille=11))
    p.ajouter('panneau_titre_territoire', 40, 318, 260, 26, R.puce('Territoire', 11))
    sc = V5.B.SCENARIOS   # lot B1 : segment « Scénario » sous la liste
    p.ajouter('segment_territoire', 40, 346, 260, 40, segment('Territoires', 'nom', 'Territoire', defaut='France', recherche=True, mode='Dropdown'))
    p.ajouter('effacer', 40, 396, 260, 28, bouton('Effacer les sélections', 'ClearAllSlicers', taille=11, coul=GRIS, contour=True,
                                              fond='#FFFFFF', forme='pill'))
    y = 440
    p.ajouter('panneau_trait', 44, y, 250, 1, cadre('#E6E7E9', 0))
    if sc:
        p.ajouter('panneau_titre_scenario', 40, y + 12, 260, 26, R.puce('Scénario de population (SDES)', 11))
        p.ajouter('segment_scenario', 40, y + 40, 260, 32, segment('Scénario', 'Scenario', 'Scenario', defaut='Haut', horizontal=True, taille=11))
        y += 84
    p.ajouter('panneau_note', 40, y + 8, 260, 64,
              texte([[('Le niveau et le territoire choisis valent pour toutes les pages. '
                       + ('Scénario haut par défaut, comme la CERC.' if sc else ''), 10, False, GRIS_NOTE)]]))
    p.ajouter('panneau_trait2', 44, y + 84, 250, 1, cadre('#E6E7E9', 0))
    p.ajouter('panneau_titre_couleurs', 40, y + 96, 260, 26, R.puce('Code couleur', 11))
    p.ajouter('panneau_couleurs', 40, y + 126, 260, 246, image('v7_code_couleur.svg'))


def bloc(p, nom, x, y, w, h, titre=None, icone='info', unite=None, titre_mesure=None, fond='#FFFFFF', deux_lignes=False):
    """Cartouche blanc à coins arrondis, pastille du pictogramme et titre (texte ou mesure), unité à droite ; deux_lignes : titre
    long sur deux lignes, en 12 pt."""
    p.ajouter(f'{nom}_fond', x, y, w, h, cadre(fond, 16))
    p.ajouter(f'{nom}_pastille', x + 22, y + 16, 36, 36, image(f'v4_pastille_{icone}.svg'))
    lt = w - 88 - (200 if unite else 0)
    if titre_mesure and deux_lignes:
        p.ajouter(f'{nom}_titre', x + 70, y + 10, lt, 44, texte_mesure(titre_mesure, 12, True, GRIS))
    elif titre_mesure:
        p.ajouter(f'{nom}_titre', x + 70, y + 20, lt, 28, texte_mesure(titre_mesure, 13, True, GRIS))
    elif deux_lignes:
        p.ajouter(f'{nom}_titre', x + 70, y + 10, lt, 44, texte([[(titre, 12, True, GRIS)]]))
    else:
        p.ajouter(f'{nom}_titre', x + 70, y + 18, lt, 32, texte([[(titre, 13, True, GRIS)]]))
    if unite:
        p.ajouter(f'{nom}_unite', x + w - 222, y + 20, 200, 28, texte([[(unite, 11, False, GRIS_TXT)]], align='right'))


def phrase(p, nom, x, y, w, nom_mesure, h=46, trait=True):
    if trait:
        p.ajouter(f'{nom}_trait', x, y - 8, w, 1, cadre('#EEEFF0', 0))
    p.ajouter(nom, x, y, w, h, texte_mesure(nom_mesure, 13, False, GRIS, vertical='top'))


def note_bas(p, nom, x, y, w, txt, h=26):
    p.ajouter(nom, x, y, w, h, note(txt))


# ---------------------------------------------------------------------------------------------------- 1. En synthèse


def en_synthese(p):
    # bandeau des quatre chiffres (v5 : la couverture au rythme 2013-2022 sous le taux)
    # v6 : retour à la maquette v4 (un chiffre, un libellé ; la fourchette des scénarios et le rythme 2013-2022 sont sur les pages
    # Demain et Aujourd'hui ; la production actuelle est dans la phrase de chaque bloc)
    p.ajouter('kpi_fond', 334, 218, 1562, 104, cadre('#FFFFFF', 16))
    img_mesure(p, 'kpi_image', 334, 218, 'kpi', 'Image chiffres clés')
    # quatre blocs « que construire » (v6 : positions de la maquette v4 ; « réhabiliter d'abord » est dans le titre de la page)
    y1, y2, hb = 338, 693, 339
    bloc(p, 'produits', 334, y1, 507, hb, 'Quels produits ?', 'cle', 'logements par an')
    img_mesure(p, 'produits_image', 356, y1 + 54, 'produits', 'Image produits')
    phrase(p, 'produits_phrase', 356, y1 + 280, 463, 'Phrase produits', 52, trait=False)
    bloc(p, 'publics', 857, y1, 507, hb, 'Pour quels publics ?', 'menages', 'logements par an' + ('' if V5.RP2012_AGE else ', indicatif'))
    img_mesure(p, 'publics_image', 879, y1 + 56, 'publics', 'Image publics')
    phrase(p, 'publics_phrase', 879, y1 + 280, 463, 'Phrase publics', 52, trait=False)
    bloc(p, 'taille', 334, y2, 507, hb, 'Quelle taille ?', 'regle', 'logements par an')
    # v7 (M4) : T1, T2, T3, T4, T5 et plus, sans chevauchement, en image (personnes par logement sous chaque barre)
    if 'tailles7' in TAILLES:   # données v7 (emménagés récents) ; sans elles, bloc vide
        img_mesure(p, 'taille_image', 356, y2 + 54, 'tailles7', 'Image tailles')
    phrase(p, 'taille_phrase', 356, y2 + 280, 463, 'Phrase taille', 52, trait=False)
    bloc(p, 'forme', 857, y2, 507, hb, 'Collectif ou maisons ?', 'immeuble', 'logements par an')
    img_mesure(p, 'forme_image', 879, y2 + 54, 'forme', 'Image forme')
    phrase(p, 'forme_phrase', 879, y2 + 280, 463, 'Phrase forme', 52, trait=False)
    # où construire en priorité : même carte et mêmes pastilles que la page Où (v5, A7)
    bloc(p, 'priorite', 1381, y1, 515, 698, 'Où construire en priorité ?', 'repere')
    p.ajouter('priorite_vue', 1397, y1 + 52, 190, 30, segment('Vue carte', 'Vue', 'vue_carte', defaut='Voisins', horizontal=True, taille=11))
    p.ajouter('priorite_tri', 1597, y1 + 52, 283, 30, segment('Tri carte', 'Tri', 'tri_carte', defaut='Manque / an', horizontal=True, taille=11))
    # v7 (V3) : les EPCI de la liste, numérotés 1 à 4 comme elle, territoire choisi cerné (Deneb)
    p.ajouter('priorite_carte', 1397, y1 + 86, 483, 290, carte_deneb('Couleur classe (carte)', INFOS_CLASSE, contours=False, numeros=True),
              filtres=[filtre_mesure('priorite_perimetre', 'Dans le périmètre (EPCI)', 1)])
    p.ajouter('priorite_legende', 1403, y1 + 382, 472, 22, image('v4_legende_classes.svg'))
    img_mesure(p, 'priorite_liste', 1403, y1 + 412, 'priorites', 'Image priorités')
    p.ajouter('priorite_note', 1403, y1 + 658, 472, 36, texte_mesure('Note priorités', 10, False, GRIS_NOTE, vertical='top'))


# ---------------------------------------------------------------------------------------------------- 2. Aujourd'hui


def aujourdhui(p):
    p.ajouter('conclusion_fond', 334, 218, 1562, 90, cadre('#FFFFFF', 16))
    p.ajouter('conclusion_pictogramme', 358, 234, 58, 58, image_mesure('Pictogramme classe'))
    p.ajouter('conclusion_titre', 436, 228, 1440, 34, texte_mesure('Conclusion (titre)', 16, True, GRIS))
    p.ajouter('conclusion_phrase', 436, 264, 1440, 40, texte_mesure('Conclusion (phrase)', 13, False, GRIS, vertical='top'))
    bloc(p, 'compare', 334, 324, 773, 441, titre_mesure='Titre comparé', icone='jauge')
    p.ajouter('compare_t1', 356, 378, 500, 26, texte([[('Part du besoin couverte', 13, True, GRIS)]]))
    p.ajouter('compare_rythme', 600, 378, 485, 26, texte_mesure('Couverture 2013-2022 (texte)', 12, True, GRIS_NOTE, 'right'))
    img_mesure(p, 'compare_jauges', 356, 404, 'jauges', 'Image jauges')
    p.ajouter('compare_t2', 356, 622, 500, 26, texte([[('Besoin par an pour 1 000 ménages', 13, True, GRIS)]]))
    img_mesure(p, 'compare_b1000', 356, 652, 'b1000', 'Image besoin 1 000 ménages')
    bloc(p, 'chantier', 1123, 324, 773, 441, 'Mises en chantier par an, face au besoin', 'briques')
    p.ajouter('chantier_image', 1145, 372, 729, 300, image_mesure('Image mises en chantier'))
    p.ajouter('chantier_note', 1145, 682, 729, 70, texte_mesure('Note mises en chantier', 11, False, GRIS_NOTE, vertical='top'))
    # d'où vient le besoin : sept tuiles reliées par + + + + − =
    bloc(p, 'equation', 334, 781, 1562, 251, titre_mesure='Titre décomposition', icone='calques')
    comp = [('Croissance des ménages (arrondi)', 'Ménages en plus', 'Plus de ménages, souvent plus petits'),
            ('Fluidité du parc (arrondi)', 'Fluidité', 'Logements libres pour déménager'),
            ('Résidences secondaires (besoin) (arrondi)', 'Résidences secondaires', 'Nouvelles résidences secondaires'),
            ('Renouvellement du parc (arrondi)', 'Renouvellement', 'Logements démolis ou transformés'),
            ('Résorption du mal-logement (arrondi)', 'Mal-logement', 'Ménages sans logement autonome'),
            ('Vacants remis sur le marché (arrondi)', 'Vacants remis', 'Vacance ramenée à 5 % du parc'),
            ('Besoin (arrondi)', 'Besoin', 'logements à construire')]
    pas, larg, y = 225.67, 164, 840
    for i, (m_, titre, expl) in enumerate(comp):
        x = round(356 + i * pas)
        dernier = i == len(comp) - 1
        coul = '#FFFFFF' if dernier else GRIS
        p.ajouter(f'eq_{i}_fond', x, y, larg, 130, cadre(GRIS if dernier else FOND, 14))
        p.ajouter(f'eq_{i}_valeur', x, y + 10, larg, 40, carte_chiffre(m_, 21, coul))
        p.ajouter(f'eq_{i}_titre', x + 4, y + 52, larg - 8, 36, texte([[(titre, 11, True, coul)]], align='center'))
        p.ajouter(f'eq_{i}_texte', x + 6, y + 88, larg - 12, 38,
                  texte([[(expl, 10, False, '#E0E1E3' if dernier else GRIS_NOTE)]], align='center'))
        if not dernier:
            sym = '−' if i == 4 else ('=' if i == 5 else '+')
            p.ajouter(f'eq_op_{i}', round(x + larg + (pas - larg) / 2 - 21), y + 44, 42, 42, operateur(sym))
    p.ajouter('eq_note', 356, 980, 1518, 44, texte_mesure('Note décomposition', 11, False, GRIS_NOTE, vertical='top'))


# ---------------------------------------------------------------------------------------------------------- 3. Demain


def demain(p):
    p.ajouter('info_fond', 334, 218, 1562, 64, cadre('#FFFFFF', 16))
    p.ajouter('info_icone', 356, 232, 36, 36, image('v4_pastille_info.svg'))
    p.ajouter('info_texte', 408, 230, 1470, 40, texte_mesure('Info projection', 13, False, GRIS))
    bloc(p, 'decennies', 334, 298, 660, 420, 'Le besoin par décennie face au rythme actuel, logements par an', 'tendance')
    # v7 (V7, page Demain) : image : barres grises, pastille de la classe sous chaque décennie, rythmes étiquetés au bout des lignes
    img_mesure(p, 'decennies_image', 356, 348, 'decennies7', 'Image décennies')
    bloc(p, 'cartes', 1010, 298, 886, 420, 'Départements couverts si le rythme actuel se maintient', 'carte')
    for j, (p_, x) in enumerate([('2030-2040', 1030), ('2040-2050', 1466)]):
        p.ajouter(f'cartes_titre_{j}', x, 354, 410, 26, texte([[(p_, 13, True, GRIS)]], align='center'))
        p.ajouter(f'cartes_carte_{j}', x, 382, 410, 262,
                  carte_deneb(f'Couleur classe {p_} (carte)', [('Territoire (carte)', 'Département', None)]),
                  filtres=[filtre_visuel(f'cartes_dep_{j}', 'Carte_territoires', 'niveau', ['Département'])])
        w, h = TAILLES['decompte_' + p_.replace('20', '', 1).replace('-20', '')]
        p.ajouter(f'cartes_decompte_{j}', x + 55, 648, w, h, image_mesure(f'Image décompte {p_}'))
    p.ajouter('cartes_legende', 1032, 686, 840, 26, legende([('couvert', VERT), ('couvert avec les vacants', JAUNE), ('non couvert', ROSE),
                                                           ('Mayotte, hors champ', GRIS_CL)], par_ligne=4))
    bloc(p, 'composantes', 334, 734, 1562, 298, 'De quoi est fait le besoin ? Logements par an', 'calques')
    # v7 (V4) : image (total en gras sous un filet, colonnes rapprochées, pas de flèche de tri), arrondis qui bouclent (M6)
    img_mesure(p, 'composantes_image', 356, 788, 'composantes', 'Image composantes')


# ------------------------------------------------------------------------------------------------------------- 4. Où


def ou(p):
    bloc(p, 'carte', 334, 218, 804, 814, titre_mesure='Titre carte (Où)', icone='carte')
    # v5 (A7) : deux vues (pastilles, synchronisées avec la page En synthèse), ligne de position, ligne du clic
    p.ajouter('carte_vue', 356, 264, 320, 30, segment('Vue carte', 'Vue', 'vue_carte', defaut='Voisins', horizontal=True, taille=11))
    # v7 (V4) : ligne de position sur deux lignes, sans coupure
    p.ajouter('carte_position', 356, 296, 760, 40, texte_mesure('Ligne de position', 11, True, GRIS, vertical='top'))
    p.ajouter('carte_clic', 356, 336, 760, 22, texte_mesure('Info clic (Où)', 10, False, GRIS_NOTE))
    p.ajouter('carte_territoires', 346, 362, 780, 570,
              carte_unique('Couleur Où (carte)', TOOLTIPS_CARTE_V4 + [('Ménages (commune)', 'Ménages 2023'),
                           ('Évolution des ménages (commune)', 'Évolution annuelle des ménages 2012-2023'),
                           ('Prix médian m² maison (commune)', 'Prix médian au m², maisons (DVF)')],
                           'Carte_territoires', zoom=True, fichier='territoires_communes'),
              filtres=[filtre_mesure('carte_niveau_choisi', 'Carte Où (communes)', 1)])
    # v7 (V3) : carte Deneb par-dessus (vide quand un EPCI est montré en communes) : zones d'emploi en tirets, départements et
    # régions, territoire choisi cerné
    p.ajouter('carte_deneb', 346, 362, 780, 570, carte_deneb('Couleur Où (carte)', INFOS_CLASSE, ze=True),
              filtres=[filtre_mesure('carte_deneb_choisi', 'Carte Où (Deneb)', 1)])
    img_mesure(p, 'carte_legende', 356, 942, 'legende_ou', 'Image légende Où')
    p.ajouter('carte_note', 356, 974, 760, 50, texte_mesure('Note carte (Où)', 10, False, GRIS_NOTE, vertical='top'))
    bloc(p, 'decompte', 1154, 218, 742, 258, 'Combien de territoires sont couverts ? 2020-2030', 'jauge')
    img_mesure(p, 'decompte_image', 1176, 272, 'decompte_ou', 'Image décompte Où')
    note_bas(p, 'decompte_note', 1176, 432, 698, 'Dans le parent du territoire choisi ; en petit, la France. Mayotte, hors champ, n’est pas comptée.')
    bloc(p, 'classement', 1154, 492, 742, 540, titre_mesure='Titre classement', icone='moins')
    p.ajouter('classement_tri', 1176, 546, 320, 28, segment('Tri carte', 'Tri', 'tri_carte', defaut='Manque par an', horizontal=True, taille=10))
    img_mesure(p, 'classement_image', 1176, 580, 'classement', 'Image classement')
    p.ajouter('classement_note', 1176, 996, 698, 34, texte_mesure('Note classement', 10, False, GRIS_NOTE, vertical='top'))


# -------------------------------------------------------------------------------------------------------- 5. Pour qui


def pour_qui(p):
    # v5 (A9) : « Combien de ménages ? » vient de la page Emploi ; ménages en plus par âge et par taille ; pyramide 2012-2023
    # v6 : en haut, combien de ménages (série), qui sont-ils (composition) et leur âge ; en bas, sur toute la largeur, combien en plus
    bloc(p, 'menages', 334, 218, 510, 400, 'Combien de ménages ?', 'maison')
    an = colonne('Series', 'annee')
    m_m = 'Ménages (série)'
    p.ajouter('menages_colonnes', 346, 272, 486, 280, {
        'visualType': 'clusteredColumnChart',
        'query': {'queryState': {'Category': {'projections': [proj(an)]}, 'Y': {'projections': [proj(mesure(m_m), 'Ménages')]}},
                  'sortDefinition': {'sort': [{'field': an, 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {'dataPoint': [{'properties': {'fill': couleur_fx('Couleur année ménages')},
                                   'selector': {'data': [{'dataViewWildcard': {'matchingOption': 1}}]}}],
                    'labels': props(show=lit(True), fontSize=lit(13), bold=lit(True), color=couleur(GRIS), fontFamily=lit('Arial'),
                                    labelDisplayUnits=lit(1), labelPosition=lit('OutsideEnd')),
                    'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False), start=lit(0)),
                    'categoryAxis': axe_texte(show=lit(True), axisType=lit('Categorical'), gridlineShow=lit(False), fontSize=lit(13)),
                    'legend': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)},
        filtres=[filtre_visuel('serie_menages', 'Series', 'serie', ['menages'])])
    p.ajouter('menages_note', 356, 560, 466, 50, texte_mesure('Note ménages', 10, False, GRIS_NOTE, vertical='top'))
    bloc(p, 'menages_plus', 334, 634, 1562, 398, 'Combien de ménages en plus, et qui sont-ils ?', 'tendance')
    img_mesure(p, 'menages_plus_image', 356, 688, 'menages_plus', 'Image ménages en plus')
    note_bas(p, 'menages_plus_note', 356, 994, 1518, 'En vert : le groupe qui augmente le plus. Ménages attendus : composante « croissance des '
                                                    'ménages » du besoin (SDES, ' + SCEN_SRC + ').', 30)
    bloc(p, 'composition', 860, 218, 510, 400, titre_mesure='Titre composition', icone='fiche')
    img_mesure(p, 'composition_image', 882, 276, 'composition', 'Image composition')
    note_bas(p, 'composition_note', 882, 568, 466, 'Part de chaque type de ménage ; en vert foncé : le type le plus fréquent.')
    bloc(p, 'age', 1386, 218, 510, 400, 'Âge de la personne de référence', 'horloge')
    img_mesure(p, 'age_image', 1408, 272, 'pyramide', 'Image pyramide')
    note_bas(p, 'age_note', 1408, 578, 466, 'Part des ménages par âge : ' + ('2012 en gris, 2023 en vert.' if V5.RP2012_AGE else
                                                                           'territoire en vert, France en gris.'))


def profils(p):
    # v5 (A9) : la suite de Pour qui ; la pauvreté vient de la page Revenus
    # v7 : profils triés, une ligne de définition par profil, sur toute la hauteur ; la CSP passe à la page Emménagés (motif V2)
    bloc(p, 'profils', 334, 218, 900, 814, titre_mesure='Titre profils', icone='calques')
    img_mesure(p, 'profils_image', 356, 272, 'profils7', 'Image profils')
    note_bas(p, 'profils_note', 356, 980, 856, 'Nombre de ménages (recensement 2023). Un ménage peut relever de plusieurs profils ; '
                                              'en vert, le plus nombreux.', 40)
    bloc(p, 'seules', 1250, 218, 646, 400, 'Où vivent les personnes seules ?', 'carte')
    p.ajouter('seules_carte', 1262, 268, 622, 300,
              carte_deneb('Couleur personnes seules (carte)', [('Territoire (carte)', 'EPCI', None), ('Part personnes seules (carte)', 'Personnes seules', '.0%')],
                          contours=False, noms=True),
              filtres=[filtre_visuel('seules_epci', 'Carte_territoires', 'niveau', ['EPCI']), filtre_mesure('seules_perimetre', 'Dans le périmètre (EPCI)', 1)])
    p.ajouter('seules_legende', 1338, 580, 470, 22, image('v4_legende_seules.svg'))
    bloc(p, 'pauvrete', 1250, 634, 646, 398, 'Qui vit sous le seuil de pauvreté ?', 'menages')
    img_mesure(p, 'pauvrete_image', 1272, 692, 'pauvrete', 'Image pauvreté')


# ------------------------------------------------------------------------------------------- v7 : Production, Emménagés


def production(p):
    # M5 : besoin et production par produit, sources homogènes ligne par ligne ; M3 : production par forme et foncier (ZAN)
    bloc(p, 'prod', 334, 218, 1562, 430, 'Besoin et production, par produit', 'briques', 'logements par an')
    img_mesure(p, 'prod_image', 356, 272, 'production', 'Image production par produit')
    note_bas(p, 'prod_note', 356, 598, 1518, 'Les lignes ne s’additionnent pas : chaque production a sa source. Social : livraisons des '
                                             'bailleurs (RPLS), faute de source ouverte des agréments par territoire. Production / besoin : '
                                             'vert si couvert, rose clair à 90 % ou plus, rose en dessous.', 44)
    bloc(p, 'forme_prod', 334, 664, 773, 368, 'Collectif ou maisons : besoin et mises en chantier', 'immeuble', 'logements par an')
    img_mesure(p, 'forme_prod_image', 356, 718, 'forme_prod', 'Image production par forme')
    phrase(p, 'forme_prod_phrase', 356, 936, 729, 'Phrase forme production', 64, trait=True)
    if 'zan' in TAILLES:
        bloc(p, 'zan', 1123, 664, 773, 368, 'Foncier : zéro artificialisation nette (ZAN)', 'carte', 'hectares par an')
        img_mesure(p, 'zan_image', 1145, 718, 'zan', 'Image foncier ZAN')
        phrase(p, 'zan_phrase', 1145, 936, 729, 'Phrase ZAN', 64, trait=True)


def emmenages(p):
    # M4 : l'âge de ceux qui bougent (et non le vieillissement sur place) et les logements où ils emménagent ; CSP au motif V2
    if 'emm_age' in TAILLES:
        bloc(p, 'emm_age', 334, 218, 773, 400, 'Qui emménage ? Âge des habitants qui ont changé de logement dans l’année', 'personne')
        img_mesure(p, 'emm_age_image', 356, 272, 'emm_age', 'Image emménagés âge')
        note_bas(p, 'emm_age_note', 356, 578, 729, 'Habitants de 15 ans ou plus vivant dans un autre logement un an avant ; part de '
                                                   'chaque âge. C’est la clé des publics du besoin.', 34)
    if 'emm_log' in TAILLES:
        bloc(p, 'emm_log', 1123, 218, 773, 400, 'Dans quels logements emménagent-ils ?', 'maison')
        img_mesure(p, 'emm_log_image', 1145, 272, 'emm_log', 'Image emménagés logements')
        note_bas(p, 'emm_log_note', 1145, 578, 729, 'Ménages arrivés depuis moins de deux ans, par nombre de pièces. C’est la clé des '
                                                    'tailles et de la forme du besoin.', 34)
    bloc(p, 'csp', 334, 634, 1562, 398, 'Catégorie socioprofessionnelle de la personne de référence', 'emploi')
    img_mesure(p, 'csp_image', 356, 688, 'csp7', 'Image CSP')
    note_bas(p, 'csp_note', 356, 994, 1518, 'Part des ménages selon la catégorie de la personne de référence ; artisans : artisans, '
                                            'commerçants et chefs d’entreprise. En vert foncé : la catégorie la plus fréquente du territoire.', 30)


# ------------------------------------------------------------------------------------------------------- 6. Logements


def logements(p):
    bloc(p, 'taille', 334, 218, 510, 398, 'Le parc face aux ménages : taille', 'regle')
    p.ajouter('taille_graphique', 346, 274, 486, 250,
              graphique_series(colonne('Repartitions', 'modalite'), [('menages_taille', GRIS_CL), ('rp_pieces', VERT)], horizontal=False,
                               serie_col=('Repartitions', 'repartition'), nom_mesure='Part répartition'),
              filtres=[filtre_visuel('rep_taille', 'Repartitions', 'repartition', ['menages_taille', 'rp_pieces'])])
    p.ajouter('taille_note', 356, 530, 466, 40, texte_mesure('Note taille (texte)', 10, False, GRIS_NOTE, vertical='top'))
    p.ajouter('taille_legende', 356, 578, 470, 26, legende([('ménages de N personnes, %', GRIS_CL), ('logements de N pièces, %', VERT)]))
    bloc(p, 'maisons', 860, 218, 510, 398, 'Maison ou appartement ?', 'maison')
    img_mesure(p, 'maisons_image', 882, 274, 'maisons', 'Image maisons')
    bloc(p, 'occupation', 1386, 218, 510, 398, 'Comment les logements sont-ils occupés ?', 'menages')
    img_mesure(p, 'occupation_image', 1408, 274, 'occupation', 'Image occupation')
    bloc(p, 'prix', 334, 632, 510, 400, 'Prix médian au m² des ventes (DVF)', 'euro')
    m_a, m_m = 'Prix appartements (série)', 'Prix maisons (série)'
    an = colonne('Series', 'annee')
    p.ajouter('prix_courbe', 346, 688, 486, 256, {
        'visualType': 'lineChart',
        'query': {'queryState': {'Category': {'projections': [proj(an)]},
                                 'Y': {'projections': [proj(mesure(m_m), 'Maisons'), proj(mesure(m_a), 'Appartements')]}},
                  'sortDefinition': {'sort': [{'field': an, 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [par_serie(m_m, fill=couleur(VERT)), par_serie(m_a, fill=couleur(GRIS))],
            'lineStyles': [{'properties': {'lineChartType': lit('linear'), 'strokeWidth': lit(3), 'showMarker': lit(True), 'markerShape': lit('circle'),
                                           'markerSize': lit(4)}}],
            # v7 (V7, page 7) : axe depuis 0, pour ne pas grossir les écarts
            'valueAxis': axe_texte(show=lit(True), labelDisplayUnits=lit(1), gridlineShow=lit(True), gridlineColor=couleur('#E6E7E8'), start=lit(0)),
            'categoryAxis': axe_texte(show=lit(True), axisType=lit('Categorical'), gridlineShow=lit(False)),
            'legend': props(show=lit(False)), 'labels': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)},
        filtres=[filtre_visuel('series_prix', 'Series', 'serie', ['prix_m2_maisons', 'prix_m2_appartements'])])
    p.ajouter('prix_legende', 356, 950, 466, 26, legende([('Maisons', VERT), ('Appartements', GRIS)]))
    p.ajouter('prix_note', 356, 990, 466, 30, texte_mesure('Note prix France', 10, False, GRIS_NOTE))
    bloc(p, 'statut', 860, 632, 510, 400, 'Qui occupe les logements ?', 'cle')
    img_mesure(p, 'statut_image', 882, 686, 'statut', 'Image statut')
    p.ajouter('statut_note', 882, 990, 466, 30, texte_mesure('Note statut France', 10, False, GRIS_NOTE))
    bloc(p, 'loyers', 1386, 632, 510, 400, 'Loyers, vacance et tension du marché', 'carte')
    img_mesure(p, 'loyers_image', 1408, 688, 'loyers', 'Image loyers')
    p.ajouter('loyers_note', 1408, 980, 466, 40, texte_mesure('Zonage ABC (texte)', 10, False, GRIS_NOTE, vertical='top'))


# --------------------------------------------------------------------------------------------------------- 7. Revenus


def marches(p):
    # lot B : un bloc large (marché du neuf), puis des blocs de 510 px ; chaque bloc : image (466 x 304) et note
    places = [(1386, 218, 510, 400), (334, 634, 510, 398), (860, 634, 510, 398), (1386, 634, 510, 398)]
    for nom, titre, ico, cle, mes, note_ in V5.MARCHES:
        if nom == 'neuf':
            bloc(p, nom, 334, 218, 1036, 400, titre, ico)
            img_mesure(p, f'{nom}_image', 356, 272, cle, mes)
            continue
        x, y, w, h = places.pop(0)
        # v7 (M6) : la maison en diffus n'est publiée que par région, le titre le dit ; titres longs sur deux lignes
        if nom == 'maison' and 'eptb_prix_maison' in V5.COLS_IND:
            bloc(p, nom, x, y, w, h, icone=ico, titre_mesure='Titre maison neuve', deux_lignes=True)
        else:
            bloc(p, nom, x, y, w, h, titre, ico, deux_lignes=len(titre) > 40)
        img_mesure(p, f'{nom}_image', x + 22, y + 54, cle, mes)


def revenus(p):
    # v5 (A8) : « Peut-on acheter un 70 m² neuf ? » remplace les années de niveau de vie ; « Sous quels plafonds ? » ; la pauvreté
    # passe à la page Profils
    bloc(p, 'niveau_vie', 334, 218, 510, 400, 'Niveau de vie médian par EPCI (intercommunalité)', 'carte')
    p.ajouter('niveau_vie_carte', 346, 266, 486, 276,
              carte_deneb('Couleur niveau de vie (carte)', [('Territoire (carte)', 'EPCI', None), ('Niveau de vie (carte)', 'Niveau de vie médian', ',.0f')],
                          contours=False),
              filtres=[filtre_visuel('nv_epci', 'Carte_territoires', 'niveau', ['EPCI']), filtre_mesure('nv_perimetre', 'Dans le périmètre (EPCI)', 1)])
    p.ajouter('niveau_vie_legende', 356, 550, 466, 22, image('v4_legende_niveau_vie.svg'))
    p.ajouter('niveau_vie_note', 356, 580, 466, 26, texte_mesure('Note niveau de vie', 10, False, GRIS_NOTE))
    bloc(p, 'plafonds', 860, 218, 510, 400, 'Sous quels plafonds ?', 'barres')
    img_mesure(p, 'plafonds_image', 882, 272, 'plafonds', 'Image plafonds')
    note_bas(p, 'plafonds_note', 882, 578, 466, 'Tranches de niveau de vie (Filosofi) et plafonds du logement social.', 30)
    bloc(p, 'acheter', 1386, 218, 510, 400, 'Peut-on acheter un 70 m² neuf ?', 'cle')
    img_mesure(p, 'acheter_image', 1408, 272, 'acheter_neuf', 'Image acheter neuf')
    p.ajouter('acheter_note', 1408, 540, 466, 76, texte_mesure('Note acheter neuf', 10, False, GRIS_NOTE, vertical='top'))
    bloc(p, 'rfr', 334, 634, 773, 398, titre_mesure='Titre revenu fiscal', icone='barres')
    # territoire (vert), parent (gris foncé, vide pour une région ou la France), France (gris clair) ; valeurs du territoire seules
    rfr = graphique_series(colonne('Repartitions', 'modalite'), [('Part répartition', 'Territoire', VERT), ('Part répartition (parent)', 'Parent', GRIS),
                                                                 ('Part répartition (France)', 'France', GRIS_CL)], horizontal=False)
    rfr['objects']['labels'] += [par_serie('Part répartition (parent)', showSeries=lit(False)), par_serie('Part répartition (France)', showSeries=lit(False))]
    p.ajouter('rfr_graphique', 346, 688, 749, 290, rfr, filtres=filtres_repartition('revenu_fiscal'))
    p.ajouter('rfr_legende', 356, 990, 700, 26, legende([('Territoire choisi', VERT), ('Territoire parent', GRIS), ('France', GRIS_CL)]))
    bloc(p, 'ecarts', 1123, 634, 773, 398, titre_mesure='Titre écarts de niveau de vie', icone='regle')
    img_mesure(p, 'ecarts_image', 1145, 690, 'ecarts', 'Image écarts niveau de vie')
    note_bas(p, 'ecarts_note', 1145, 976, 729, 'Trait : des 10 % les plus modestes (D1) aux 10 % les plus aisés (D9) ; point : médiane.', 40)


# ---------------------------------------------------------------------------------------------------------- 8. Emploi


def emploi(p):
    # v5 (A9) : « Combien de ménages ? » part à la page Pour qui ; l'industrie et les nouveaux arrivants s'élargissent
    bloc(p, 'population', 334, 218, 510, 400, titre_mesure='Titre population', icone='menages')
    m_p = 'Population (série)'
    an = colonne('Series', 'annee')
    p.ajouter('population_courbe', 346, 272, 486, 270, {
        'visualType': 'lineChart',
        # v7 (V7, page 10) : la dernière valeur étiquetée (série d'un seul point), axe des années à partir de 1968 (pas de 1960 vide)
        'query': {'queryState': {'Category': {'projections': [proj(an)]}, 'Y': {'projections': [proj(mesure(m_p), 'Population'),
                                                                                                 proj(mesure('Population (dernière)'), 'Dernière')]}},
                  'sortDefinition': {'sort': [{'field': an, 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {'dataPoint': [par_serie(m_p, fill=couleur(VERT)), par_serie('Population (dernière)', fill=couleur(VERT))],
                    'lineStyles': [{'properties': {'lineChartType': lit('linear'), 'strokeWidth': lit(3), 'showMarker': lit(True),
                                                   'markerShape': lit('circle'), 'markerSize': lit(4)}},
                                   par_serie('Population (dernière)', showMarker=lit(True), markerSize=lit(6))],
                    'valueAxis': axe_texte(show=lit(True), gridlineShow=lit(True), gridlineColor=couleur('#E6E7E8')),
                    'categoryAxis': axe_texte(show=lit(True), axisType=lit('Scalar'), gridlineShow=lit(False), start=lit(1968)),
                    'legend': props(show=lit(False)),
                    'labels': [{'properties': {'show': lit(True), 'fontSize': lit(11), 'bold': lit(True), 'color': couleur(GRIS), 'fontFamily': lit('Arial'),
                                               'labelDisplayUnits': lit(1), 'labelPrecision': lit(0), 'labelPosition': lit('Above')}},
                               par_serie(m_p, showSeries=lit(False))]},
        'visualContainerObjects': conteneur(None)},
        filtres=[filtre_visuel('serie_population', 'Series', 'serie', ['population'])])
    p.ajouter('population_note', 356, 552, 466, 56, texte_mesure('Note population', 10, False, GRIS_NOTE, vertical='top'))
    bloc(p, 'industrie', 860, 218, 1036, 400, 'L’industrie', 'briques')
    img_mesure(p, 'industrie_image', 882, 272, 'industrie', 'Image industrie')
    note_bas(p, 'industrie_note', 882, 584, 992, 'Salariés du privé (Urssaf), évolution sur dix ans ; communes du programme Territoires d’industrie (ANCT).')
    bloc(p, 'emploi_carte', 334, 634, 510, 398, titre_mesure='Titre emploi', icone='emploi', deux_lignes=True)
    p.ajouter('carte_emploi', 346, 688, 486, 262,
              carte_deneb('Couleur évolution emploi (carte)', [('Territoire (carte)', 'Territoire', None), ('Salariés du privé (carte)', 'Salariés du privé', ',.0f'),
                                                               ('Évolution des salariés du privé (carte)', 'Évolution', '+.0%')]),
              filtres=[filtre_mesure('emploi_sur_carte', 'Sur la carte', 1)])
    p.ajouter('emploi_carte_legende', 356, 956, 466, 24, legende([('2 % ou moins', '#EEF6E0'), ('2 à 12 %', '#C5DF92'), ('12 à 25 %', '#97C33D'),
                                                                 ('25 % et plus', '#4E7A12')], par_ligne=4))
    p.ajouter('emploi_carte_note', 356, 988, 466, 30, texte_mesure('Note emploi', 10, False, GRIS_NOTE))
    bloc(p, 'arrivants', 860, 634, 1036, 398, 'Les nouveaux arrivants', 'repere')
    img_mesure(p, 'arrivants_image', 882, 690, 'arrivants', 'Image arrivants')
    note_bas(p, 'arrivants_note', 882, 998, 992, 'Habitants qui vivaient dans une autre commune un an avant le recensement ; comparés au parent et à la France.')


# ---------------------------------------------------------------------------------------------------------- 9. Climat


def climat(p):
    # v5 : trois rangées ; « Passoires et location » (A10) et « Sols argileux » (lot B6)
    bloc(p, 'dpe', 334, 218, 859, 400, titre_mesure='Titre DPE', icone='feuille')
    modalite = colonne('Repartitions', 'modalite')
    m_t, m_p, m_f = 'Part répartition', 'Part répartition (parent)', 'Part répartition (France)'
    p.ajouter('dpe_graphique', 346, 270, 835, 274, {
        'visualType': 'lineClusteredColumnComboChart',
        'query': {'queryState': {'Category': {'projections': [proj(modalite)]}, 'Y': {'projections': [proj(mesure(m_t), 'Territoire')]},
                                 'Y2': {'projections': [proj(mesure(m_f), 'France')]}},
                  'sortDefinition': {'sort': [{'field': modalite, 'direction': 'Ascending'}], 'isDefaultSort': True}},
        'objects': {
            'dataPoint': [{'properties': {'fill': couleur_fx('Couleur étiquette DPE')}, 'selector': {'data': [{'dataViewWildcard': {'matchingOption': 1}}]}},
                          par_serie(m_f, fill=couleur(GRIS_CL))],
            'lineStyles': [{'properties': {'showMarker': lit(True), 'lineChartType': lit('linear')}},
                           par_serie(m_f, lineStyle=lit('dotted'), strokeWidth=lit(1), showMarker=lit(True), markerSize=lit(7), markerColor=couleur(GRIS_CL))],
            'labels': [{'properties': {'show': lit(True), 'fontSize': lit(11), 'bold': lit(True), 'color': couleur(GRIS), 'fontFamily': lit('Arial'),
                                       'labelPrecision': lit(0), 'labelPosition': lit('OutsideEnd')}}, par_serie(m_f, showSeries=lit(False))],
            'valueAxis': props(show=lit(False), showAxisTitle=lit(False), gridlineShow=lit(False), start=lit(0), secShow=lit(False), secStart=lit(0),
                               end=R.fx('Maximum axe DPE'), secEnd=R.fx('Maximum axe DPE'), alignZeros=lit(True)),
            'categoryAxis': axe_texte(show=lit(True), gridlineShow=lit(False), fontSize=lit(13), bold=lit(True)),
            'legend': props(show=lit(False))},
        'visualContainerObjects': conteneur(None)},
        filtres=filtres_repartition('dpe'))
    p.ajouter('dpe_legende', 356, 550, 800, 26, legende([('Territoire choisi : couleurs officielles du DPE', '#52B153'),
                                                         ('France (points gris clair)', GRIS_CL)]))
    p.ajouter('dpe_note', 356, 580, 815, 30, texte_mesure('Note DPE', 10, False, GRIS_NOTE))
    bloc(p, 'secheresse', 1209, 218, 687, 400, titre_mesure='Titre sécheresse', icone='carte', deux_lignes=True)
    p.ajouter('carte_secheresse', 1221, 268, 663, 300,
              carte_deneb('Couleur sécheresse (carte)', [('Territoire (carte)', 'Territoire', None), ('Reconnaissances sécheresse (carte)', 'Reconnaissances sécheresse', ',.0f'),
                                                         ('Reconnaissances sécheresse par commune (carte)', 'Par commune', '.2f')]),
              filtres=[filtre_mesure('secheresse_sur_carte', 'Sur la carte', 1)])
    p.ajouter('secheresse_legende', 1231, 576, 640, 26, legende([('aucune', '#F3E9DC'), ('moins de 0,75 par commune', '#DCC29C'), ('moins de 1,5', '#B08850'),
                                                                ('1,5 et plus', '#6E4F24')], par_ligne=4))
    bloc(p, 'passoires', 334, 634, 859, 214, 'Passoires et location', 'cle')
    img_mesure(p, 'passoires_image', 356, 686, 'passoires', 'Image passoires')
    bloc(p, 'catastrophes', 334, 864, 859, 168, 'Catastrophes naturelles reconnues sur dix ans', 'info')
    p.ajouter('catastrophes_note', 873, 884, 300, 28, texte_mesure('Note catastrophes', 10, False, GRIS_NOTE, 'right'))
    img_mesure(p, 'catastrophes_image', 356, 918, 'catastrophes', 'Image catastrophes')
    if V5.ARGILES:
        bloc(p, 'argiles', 1209, 634, 687, 214, 'Sols argileux : retrait-gonflement', 'maison')
        img_mesure(p, 'argiles_image', 1231, 686, 'argiles', 'Image argiles')
        bloc(p, 'littoral', 1209, 864, 687, 168, 'Littoral et réglementation environnementale (RE2020)', 'vague')
        img_mesure(p, 'littoral_image', 1231, 918, 'littoral', 'Image littoral')
    else:
        bloc(p, 'littoral', 1209, 634, 687, 398, 'Littoral et réglementation environnementale (RE2020)', 'vague')
        img_mesure(p, 'littoral_image', 1231, 780, 'littoral', 'Image littoral')


# v7 : nombre de lignes d'un paragraphe en Arial (largeurs AFM en 1/1000 em ; gras ≈ + 7 %), coupé aux espaces : sert à répartir
# des sections à espacements égaux et à équilibrer des colonnes sans couper de texte
_ARIAL = dict(zip(' !"#$%&\'()*+,-./0123456789:;<=>?@', [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278]
                  + [556] * 10 + [278, 278, 584, 584, 584, 556, 1015]))
_ARIAL.update(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722,
                                                 667, 611, 722, 667, 944, 667, 667, 611]))
_ARIAL.update(zip('abcdefghijklmnopqrstuvwxyz', [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333,
                                                 500, 278, 556, 500, 722, 500, 500, 500]))
_ARIAL.update({'’': 222, '«': 556, '»': 556, '–': 556, '—': 1000, '×': 584, '÷': 584, '€': 556, '²': 333, '\u202f': 200, '\u00a0': 278,
               '→': 1000, '…': 1000, '[': 278, ']': 278, '·': 278})


def _larg_mot(mot, pt, gras=False):
    import unicodedata
    em = pt * 4 / 3
    w = sum(_ARIAL.get(c, _ARIAL.get(unicodedata.normalize('NFD', c)[0], 556)) for c in mot)
    return w * em / 1000 * (1.07 if gras else 1)


def nb_lignes(morceaux, larg, pt):
    """morceaux : [(texte, gras)] d'un paragraphe ; larg en px (marge intérieure du visuel retirée) ; renvoie le nombre de lignes."""
    mots = []
    for t_, g in morceaux:
        for k, mt in enumerate(t_.split(' ')):
            mots.append((mt, g, k > 0 or (mots and t_.startswith(' '))))
    lignes, x, esp = 1, 0, _larg_mot(' ', pt)
    for mt, g, _sep in mots:
        w = _larg_mot(mt, pt, g)
        if x and x + esp + w > larg:
            lignes, x = lignes + 1, w
        else:
            x = x + (esp if x else 0) + w
    return lignes


# --------------------------------------------------------------------------------------------------------- 10. Méthode


# textes de la page Méthode (v7, V7 page 12 : M1 à M6 en français simple ; les valeurs citées sont celles par défaut de la table
# Parametres, listées sur la page Hypothèses ; textes courts pour garder 12 pt et des espacements égaux)
# formule du besoin (décomposition de la page Aujourd'hui, sans chiffres) : terme, ce qu'il compte, clé de répartition aux communes
FORMULE7 = [('Ménages en plus', 'plus de ménages, souvent plus petits', 'clé : résidences principales'),
            ('Fluidité', 'logements libres pour déménager', 'clé : résidences principales'),
            ('Résidences secondaires', 'nouvelles résidences secondaires', 'clé : résidences secondaires'),
            ('Renouvellement', 'logements démolis ou transformés', 'clé : besoin lié aux ménages'),
            ('Mal-logement', 'ménages sans logement autonome', 'clé : résidences principales'),
            ('Vacants remis', 'vacance ramenée à 5 % du parc', 'clé : logements vacants'),
            ('Besoin', 'logements à construire par an', 'communes additionnées')]
METHODE_BESOIN = [
    ('Le besoin',
     'Méthode du SDES (juin 2025) avec les hypothèses de la CERC Auvergne-Rhône-Alpes : scénario haut par défaut (fourchette bas, '
     'central, haut affichée) ; mal-logement de 2021 résorbé de 2027 à 2042 ; vacance ramenée à 5 % ; renouvellement renforcé (ZAN).'),
    ('Un seul rythme actuel',
     'Mises en chantier estimées, moyenne 2023-2025 (SDES, en date réelle) : cette série corrige les ouvertures de chantier déclarées '
     'en retard, qui font paraître les dernières années plus basses. Même série pour les barres et le rythme 2013-2022.'),
    ('Trois classes',
     'Couvert si le rythme actuel atteint le besoin avant vacants ; couvert avec les vacants s’il atteint le besoin une fois les '
     'vacants remis sur le marché ; sinon non couvert (« presque » dès 90 %).'),
    ('Réhabiliter d’abord',
     'Si le territoire est couvert, ou si ses logements vacants depuis plus de deux ans dépassent 5 fois le besoin annuel : '
     '« Priorité : remettre en état et remobiliser le parc ».'),
    ('Limites',
     'Un scénario, pas une prévision, sans les emplois industriels annoncés ; Mayotte hors champ ; à l’EPCI, des ordres de grandeur. '
     'Arrondis à la dizaine par le plus fort reste : les sommes bouclent.')]
METHODE_SYNTHESE = [
    ('Par niveau de vie',
     'Mal-logement : social, compté en PLAI. Résidences secondaires : libre et haut de gamme. Le reste selon les niveaux de vie du '
     'territoire (Filosofi : D1, médiane, D9), seuils calés pour qu’en France 24 % des ménages soient sous le plafond PLAI, 54 % '
     'sous PLUS, 70 % sous PLS (ANCOLS). Région et France : somme des départements.'),
    ('Solvabilité',
     '70 m² et 2,5 % de frais ; crédit sur 25 ans à 3,3 %, 10 % d’apport, 35 % d’effort ; niveau de vie = revenu ÷ 1,6. Libre : '
     'appartement neuf (ECLN). PSLA : prix plafond de la zone ABC majoritaire, sans dépasser le libre neuf ramené à la TVA de '
     '5,5 %. BRS : libre neuf − 35 % (terrain gardé par l’organisme).'),
    ('Accession aidée : PSLA ou BRS',
     'Entre les plafonds PLUS et PSLA (plafond PLS × 1,28), un ménage qui peut payer le prix BRS mais pas celui du libre va en PSLA '
     's’il peut payer le prix PSLA, sinon en BRS ; les autres, sous le plafond PLS, en intermédiaire (PLS, LLI), et au-dessus, '
     'faute de mieux, en BRS. Au-dessus du plafond PSLA : libre ; haut de gamme au-delà de 2 fois le seuil du libre. Pas '
     'd’accession aidée dans 44 des 97 départements aux revenus publiés : le libre neuf y est accessible sous le plafond PLUS.'),
    ('Face à la production',
     'Social : mises en service RPLS, moyenne 2022-2024 (pas de source ouverte des agréments par territoire). PSLA, BRS : non '
     'mesurés. Libre en promotion : réservations ECLN face au libre en collectif. Maisons en diffus : individuel pur commencé (Sitadel).')]
METHODE_FORME = [
    ('Taille',
     'Cinq tailles sans chevauchement, T1 à T5 et plus, selon le nombre de pièces des logements des ménages emménagés depuis moins '
     'de deux ans (recensement 2023) ; mal-logement : 70 % en T1-T2.'),
    ('Forme',
     'T1-T2 en collectif ; T3 et plus selon la part de maisons chez ces mêmes emménagés (la demande), et non plus les mises en chantier. '
     'Foncier : maisons du besoin × terrain moyen (EPTB) face à la moitié de la consommation d’espaces 2011-2023 (ZAN).'),
    ('Publics',
     'Besoin hors mal-logement et hors résidences secondaires, selon l’âge des personnes qui ont changé de logement dans l’année '
     '(recensement 2023, qui ne croise pas l’ancienneté avec l’âge de la personne de référence). Les deux autres à part.'),
    ('Passoires',
     'Locataires du privé × part des DPE F et G, calée sur l’ONRE (13,8 % du parc locatif privé, 1er janvier 2025). G : interdits '
     'pour les nouveaux baux et les renouvellements depuis 2025 ; F en 2028, E en 2034.'),
    ('Cartes et rangs',
     '« Parmi ses voisins » : les territoires du même niveau du parent ; « Son découpage » : le niveau inférieur. Rang selon le manque '
     'pour 1 000 ménages ; tri au choix.')]
LEXIQUE_V4 = R.LEXIQUE + [
    ('PLAI', 'logement social pour les ménages les plus modestes (prêt locatif aidé d’intégration).'),
    ('PLUS', 'logement social courant (prêt locatif à usage social).'),
    ('PLS', 'logement à loyer entre le social et le privé (prêt locatif social).'),
    ('LLI', 'logement locatif intermédiaire, pour les classes moyennes en zone tendue.'),
    ('PSLA', 'location puis achat à prix plafonné (prêt social location-accession).'),
    ('BRS', 'achat du logement sans le terrain, à prix réduit (bail réel solidaire).'),
    ('ANCOLS', 'Agence nationale de contrôle du logement social.'),
    ('DOC', 'déclaration d’ouverture de chantier : date de mise en chantier.'),
    ('DAACT', 'déclaration attestant l’achèvement des travaux.')]


def methode(p):
    """v7 (V7, page 12) : la formule du besoin en tête (tuiles de la page Aujourd'hui, sans chiffres, clé de répartition des zones
    d'emploi aux communes sous chaque terme), puis trois colonnes en 12 pt ; sections réparties à espacements égaux, traits fins."""
    import math
    bloc(p, 'formule', 24, 218, 1872, 158, 'La formule du besoin : calculée par le SDES par zone d’emploi, répartie entre les communes '
                                           '(clé sous chaque terme), puis additionnée pour l’EPCI, le département, la région', 'calques')
    pas, larg, y = 266, 214, 270
    x0 = 24 + (1872 - (6 * pas + larg)) / 2
    for i, (titre, expl, cle) in enumerate(FORMULE7):
        x = round(x0 + i * pas)
        dernier = i == len(FORMULE7) - 1
        coul = '#FFFFFF' if dernier else GRIS
        p.ajouter(f'formule_{i}_fond', x, y, larg, 96, cadre(GRIS if dernier else FOND, 14))
        p.ajouter(f'formule_{i}_titre', x + 4, y + 4, larg - 8, 28, texte([[(titre, 13, True, coul)]], align='center'))
        p.ajouter(f'formule_{i}_texte', x + 8, y + 30, larg - 16, 40, texte([[(expl, 10, False, '#E0E1E3' if dernier else GRIS)]],
                                                                            align='center'))
        p.ajouter(f'formule_{i}_cle', x + 8, y + 70, larg - 16, 22, texte([[(cle, 10, True, '#C5DF92' if dernier else '#4E7A12')]],
                                                                          align='center'))
        if not dernier:
            sym = '−' if i == 4 else ('=' if i == 5 else '+')
            p.ajouter(f'formule_op_{i}', round(x + larg + (pas - larg) / 2 - 21), y + 26, 42, 42, operateur(sym))
    lw = (1872 - 32) / 3
    for k_, (nom, titre, ico, sections) in enumerate([('calcul', 'Le besoin et sa couverture', 'livre', METHODE_BESOIN),
                                                      ('synthese', 'Que construire : produits et solvabilité', 'cible', METHODE_SYNTHESE),
                                                      ('forme', 'Taille, forme, publics et cartes', 'regle', METHODE_FORME)]):
        x = round(24 + k_ * (lw + 16))
        bloc(p, nom, x, 392, round(lw), 640, titre, ico, unite='sigles : page Hypothèses' if k_ == 0 else None)
        larg = round(lw) - 44
        # hauteur mesurée : titre 12 pt gras (24 px) + lignes du texte (12 pt : 20 px), marge intérieure du visuel retirée
        hauteurs = [30 + 20 * nb_lignes([(corps, False)], larg - 12, 12) for _, corps in sections]
        haut, bas = 452, 1020
        ecart = (bas - haut - sum(hauteurs)) / (len(sections) - 1)
        assert ecart >= 8, (nom, ecart)
        _ = math
        y = haut
        for k, ((t_, corps), h) in enumerate(zip(sections, hauteurs)):
            p.ajouter(f'{nom}_{k}', x + 22, round(y), larg, h, texte([[(t_, 12, True, GRIS)], [(corps, 12, False, GRIS)]]))
            y += h + ecart
            if k < len(sections) - 1:
                p.ajouter(f'{nom}_{k}_trait', x + 22, round(y - ecart / 2), larg, 1, cadre('#E6E7E9', 0))


# v7 (V6) : lexique complet, par ordre alphabétique, en deux colonnes ; définitions d'une ou deux lignes
LEXIQUE_V7 = sorted([
    ('ANCOLS', 'agence de contrôle du logement social.'),
    ('Besoin pour 1 000 ménages', 'pour comparer des territoires de taille différente.'),
    ('CERC', 'cellule économique régionale de la construction.'),
    ('BRS', 'bail réel solidaire : achat du logement sans le terrain, à prix réduit.'),
    ('CA, CC', 'communauté d’agglomération, communauté de communes : des EPCI.'),
    ('CatNat', 'arrêté de catastrophe naturelle (ici : sécheresse).'),
    ('Couvert avec les vacants', 'le besoin n’est atteint qu’avec la remise sur le marché des logements vacants.'),
    ('D1, D9', '10 % des ménages ont un niveau de vie sous D1, 10 % au-dessus de D9.'),
    ('DAACT', 'déclaration attestant l’achèvement des travaux.'),
    ('DOC', 'déclaration d’ouverture de chantier.'),
    ('DVF', 'prix des ventes de logements (DGFiP).'),
    ('ECLN', 'enquête sur la commercialisation des logements neufs (programmes de 5 logements et plus).'),
    ('EPCI', 'intercommunalité : métropole, communauté urbaine, d’agglomération ou de communes.'),
    ('EPTB', 'enquête sur le prix des terrains à bâtir (SDES).'),
    ('Filosofi', 'revenus et pauvreté des ménages (Insee).'),
    ('Fluidité', 'logements libres quelques mois, nécessaires pour déménager.'),
    ('LLI', 'logement locatif intermédiaire, pour les classes moyennes en zone tendue.'),
    ('LOVAC', 'fichier des logements vacants (DGFiP, Cerema).'),
    ('Mal-logement', 'sans logement autonome, en logement de 25 m² ou moins, ou très dégradé (SDES, 2021).'),
    ('Niveau de vie', 'revenu disponible ÷ unités de consommation (UC : 1 pour le premier adulte, 0,5 par personne de 14 ans '
                      'ou plus, 0,3 par enfant).'),
    ('Personne de référence', 'la personne qui sert à classer le ménage (âge, catégorie socioprofessionnelle).'),
    ('PLAI', 'logement très social, pour les plus modestes (prêt locatif aidé d’intégration).'),
    ('PLS', 'loyer entre le social et le privé (prêt locatif social).'),
    ('PLUS', 'logement social courant (prêt locatif à usage social).'),
    ('PSLA', 'location puis achat à prix plafonné (prêt social location-accession).'),
    ('PTZ', 'prêt à taux zéro pour un premier achat.'),
    ('RE2020', 'réglementation environnementale des logements neufs ; zones climatiques H1 à H3.'),
    ('RPLS', 'répertoire des logements des bailleurs sociaux (SDES).'),
    ('SDES', 'service statistique du ministère chargé du logement.'),
    ('Secundo-accédant', 'propriétaire qui revend pour racheter.'),
    ('Sitadel', 'permis de construire et mises en chantier (SDES).'),
    ('SRU', 'loi qui impose 20 ou 25 % de logements sociaux à certaines communes.'),
    ('Taux de couverture', 'construction actuelle divisée par le besoin.'),
    ('ZAN', 'zéro artificialisation nette en 2050 ; d’ici 2031, consommation d’espaces divisée par deux.'),
    ('Zonage ABC', 'tension du marché, de Abis (la plus tendue) à C ; il fixe plafonds et aides.')],
    key=lambda t: t[0].lower().replace('é', 'e'))


def parametres(p):
    """Paramètres (table Parametres, lue en direct : une valeur changée s'affiche ici) ; données et sources ; lexique (v7 : complet,
    deux colonnes)."""
    bloc(p, 'parametres', 24, 218, 912, 814, 'Hypothèses chiffrées : valeur utilisée (table Parametres, modifiable)', 'regle')
    # v7 (V4) : liste en image, sans flèche de tri ; les valeurs restent lues dans la table Parametres
    img_mesure(p, 'parametres_image', 40, 270, 'parametres7', 'Image paramètres')
    note_bas(p, 'parametres_note', 46, 980, 868, 'Changer une valeur : table Parametres du modèle, dans Power BI Desktop, puis actualiser. '
                                                 'Les textes de la page Méthode citent les valeurs par défaut.', 40)
    xr, wr = 952, 944
    bloc(p, 'donnees', xr, 218, wr, 184, 'Les données et leurs sources', 'livre')
    lien = {'value': R.URL_BASE.replace('https://', ''), 'url': R.URL_BASE,
            'textStyle': {'fontFamily': 'Arial', 'fontSize': '12pt', 'color': '#4E7A12', 'fontWeight': 'bold'}}
    sources = ('Sources : SDES (besoins en logements 2030-2050, juin 2025 ; Sitadel ; ECLN ; EPTB ; RPLS ; ONRE), Insee (recensement, '
               'Filosofi), DGFiP (DVF, LOVAC), ANIL (loyers), SNE, Cerema, CNAF, Urssaf, ADEME (DPE), CatNat, ANCT, ANCOLS.')
    corps = texte([[('Chaque chiffre du rapport vient de la base publique « Besoins en logement », de la France à la commune, '
                     'mise à jour chaque mois par un robot. Explorer, filtrer, exporter en Excel :', 12, False, GRIS)],
                   [('LIEN', 12, True, '#4E7A12')], [(sources, 11, False, GRIS_TXT)]])
    corps['objects']['general'][0]['properties']['paragraphs'][1]['textRuns'] = [lien]
    p.ajouter('donnees_texte', xr + 22, 266, wr - 44, 128, corps)
    bloc(p, 'lexique', xr, 418, wr, 614, 'Lexique : les sigles et les mots du rapport', 'livre')
    lc = (wr - 44 - 24) // 2
    # colonnes équilibrées en nombre de lignes (11 pt), pas en nombre de termes
    nl = [nb_lignes([(terme, True), (' : ' + d, False)], lc - 12, 11) for terme, d in LEXIQUE_V7]
    moitie = min(range(1, len(nl)), key=lambda k: abs(sum(nl[:k]) - sum(nl[k:])))
    assert max(sum(nl[:moitie]), sum(nl[moitie:])) * 18.5 <= 540, nl
    for c, lot in enumerate((LEXIQUE_V7[:moitie], LEXIQUE_V7[moitie:])):
        p.ajouter(f'lexique_texte_{c}', xr + 22 + c * (lc + 24), 474, lc, 548,
                  texte([[(terme, 11, True, GRIS), (' : ' + d, 11, False, GRIS)] for terme, d in lot]))


# ------------------------------------------------------------------------------------- essai Deneb (page masquée)
DENEB = 'deneb7E15AEF80B9E4D4F8E12924291ECE89A'   # visuel certifié de l'AppSource (déclaré dans report.json, publicCustomVisuals)


def _topo(fichier, garder=('id',)):
    """TopoJSON de docs/geo, propriétés réduites à l'identifiant (le nom vient des données)."""
    import json
    t = json.loads((R.GEO / f'{fichier}.topojson').read_text(encoding='utf-8'))
    for o in t['objects'].values():
        for g in o['geometries']:
            g['properties'] = {k: v for k, v in g.get('properties', {}).items() if k in garder}
    return t


def deneb(spec, champs):
    """Visuel Deneb (Vega-Lite) : champs = [(champ, nom dans la spécification)] ; clic = sélection (filtre la page), info-bulles."""
    import json
    return {'visualType': DENEB,
            'query': {'queryState': {'dataset': {'projections': [proj(c, n) for c, n in champs]}}},
            'objects': {'vega': [{'properties': {
                'jsonSpec': lit(json.dumps(spec, ensure_ascii=False, separators=(',', ':'))),
                'jsonConfig': lit(json.dumps({'view': {'stroke': 'transparent'}, 'font': 'Arial'})),
                'provider': lit('vegaLite'), 'renderMode': lit('svg'), 'enableTooltips': lit(True), 'enableContextMenu': lit(True),
                'enableSelection': lit(True), 'selectionMode': lit('simple'), 'enableHighlight': lit(False)}}]},
            'visualContainerObjects': conteneur(None), 'drillFilterOtherVisuals': True}


def spec_carte_classes():
    """Départements colorés par classe 2030-2040, contours des régions, territoire choisi en trait épais, clic pour sélectionner."""
    geo = {'lookup': 'id', 'from': {'data': {'values': _topo('departements'), 'format': {'type': 'topojson', 'feature': 'departements'}},
                                    'key': 'properties.id'}, 'as': 'geo'}
    return {
        '$schema': 'https://vega.github.io/schema/vega-lite/v5.json',
        'data': {'name': 'dataset'}, 'width': 'container', 'height': 'container', 'padding': 0,
        'projection': {'type': 'mercator'},
        'layer': [
            {'transform': [geo], 'mark': {'type': 'geoshape', 'stroke': '#FFFFFF', 'strokeWidth': 0.6, 'cursor': 'pointer'},
             'encoding': {'shape': {'field': 'geo', 'type': 'geojson'}, 'color': {'field': 'couleur', 'type': 'nominal', 'scale': None},
                          'opacity': {'condition': {'test': "datum.__selected__ == 'off'", 'value': 0.35}, 'value': 1},
                          'tooltip': [{'field': 'nom', 'title': 'Département'}]}},
            {'data': {'values': _topo('regions'), 'format': {'type': 'topojson', 'mesh': 'regions'}},
             'mark': {'type': 'geoshape', 'filled': False, 'stroke': GRIS, 'strokeWidth': 1.2}},
            {'transform': [{'filter': 'datum.choisi == 1'}, geo],
             'mark': {'type': 'geoshape', 'filled': False, 'stroke': GRIS, 'strokeWidth': 3.5},
             'encoding': {'shape': {'field': 'geo', 'type': 'geojson'}}}]}


def spec_carte_couches():
    """Carte en couches de la page Où en Vega-Lite (essai du point 7) : territoires de la carte (régions, départements, zones
    d'emploi, EPCI) colorés par classe, contours des départements et des régions par-dessus, clic = sélection (filtre la page)."""
    geo = {'lookup': 'id', 'from': {'data': {'values': topo_combine(), 'format': {'type': 'topojson', 'feature': 'territoires'}},
                                    'key': 'properties.id'}, 'as': 'geo'}
    return {
        '$schema': 'https://vega.github.io/schema/vega-lite/v5.json',
        'data': {'name': 'dataset'}, 'width': 'container', 'height': 'container', 'padding': 0,
        'projection': {'type': 'mercator'},
        'layer': [
            {'transform': [geo, {'filter': 'isValid(datum.geo)'}],
             'mark': {'type': 'geoshape', 'stroke': '#FFFFFF', 'strokeWidth': 0.4, 'cursor': 'pointer'},
             'encoding': {'shape': {'field': 'geo', 'type': 'geojson'}, 'color': {'field': 'couleur', 'type': 'nominal', 'scale': None},
                          'opacity': {'condition': {'test': "datum.__selected__ == 'off'", 'value': 0.35}, 'value': 1},
                          'tooltip': [{'field': 'nom', 'title': 'Territoire'}, {'field': 'besoin', 'title': 'Besoin par an', 'format': ',.0f'},
                                      {'field': 'couverture', 'title': 'Couverture', 'format': '.0%'}]}},
            {'data': {'values': _topo('departements'), 'format': {'type': 'topojson', 'mesh': 'departements'}},
             # fill « none » : sans lui, Vega-Lite remplit les contours en « transparent », ce qui capte les clics à la place des territoires
             'mark': {'type': 'geoshape', 'filled': False, 'fill': 'none', 'stroke': GRIS, 'strokeWidth': 0.6, 'strokeOpacity': 0.6}},
            {'data': {'values': _topo('regions'), 'format': {'type': 'topojson', 'mesh': 'regions'}},
             'mark': {'type': 'geoshape', 'filled': False, 'fill': 'none', 'stroke': GRIS, 'strokeWidth': 1.4}}]}


# ------------------------------------------------------------------- v7 (V3) : cartes Deneb, territoire choisi cerné partout
_TOPO7 = []


def topo7():
    """Contours combinés (régions, départements, zones d'emploi, EPCI), avec le centre de chaque territoire (lon, lat : centre de
    gravité de son plus grand polygone) pour poser les numéros ; calculé une fois."""
    if _TOPO7:
        return _TOPO7[0]
    t = topo_combine()
    (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']
    arcs = []
    for a in t['arcs']:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def anneau(idx):
        pts = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += a if not pts else a[1:]
        return pts

    def centre(pts):
        s = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            c = x0 * y1 - x1 * y0
            s += c
            cx += (x0 + x1) * c
            cy += (y0 + y1) * c
        if abs(s) < 1e-12:
            return abs(s), sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        return abs(s) / 2, cx / (3 * s), cy / (3 * s)
    for g in t['objects']['territoires']['geometries']:
        polys = g.get('arcs') or []
        if g.get('type') == 'Polygon':
            polys = [polys]
        meilleurs = [centre(anneau(p[0])) for p in polys if p]
        if meilleurs:
            _a, lon, lat = max(meilleurs)
            g['properties'] = {**g.get('properties', {}), 'lon': round(lon, 4), 'lat': round(lat, 4)}
    _TOPO7.append(t)
    return t


def spec_carte_v7(infos, ze=False, contours=True, numeros=False, noms=False):
    """Carte Vega-Lite (Deneb) des lignes de Carte_territoires : couleur donnée par la mesure (champ « couleur »), info-bulles (champ,
    titre, format), contours en surimpression (zones d'emploi en tirets si ze, départements et régions si contours), territoire choisi
    cerné d'un trait épais (champ « idc »), numéros 1 à 4 (champ « rang ») si numeros. Sans contours, la carte se cadre sur ses lignes."""
    import json
    t = topo7()
    # la topologie est écrite une seule fois (jeu nommé « topo », chaîne JSON lue comme TopoJSON) : 1,8 Mo au lieu de 2,9
    feat = {'name': 'topo', 'format': {'type': 'topojson', 'feature': 'territoires'}}
    geo = {'lookup': 'id', 'from': {'data': feat, 'key': 'properties.id'}, 'as': 'geo'}
    couches = [{'transform': [geo, {'filter': 'isValid(datum.geo)'}],
                'mark': {'type': 'geoshape', 'stroke': '#FFFFFF', 'strokeWidth': 0.5, 'cursor': 'pointer'},
                'encoding': {'shape': {'field': 'geo', 'type': 'geojson'}, 'color': {'field': 'couleur', 'type': 'nominal', 'scale': None},
                             'opacity': {'condition': {'test': "datum.__selected__ == 'off'", 'value': 0.35}, 'value': 1},
                             'tooltip': [{'field': c, 'title': ti, **({'format': f} if f else {})} for c, ti, f in infos]}}]
    maille = {'filled': False, 'fill': 'none', 'type': 'geoshape'}
    if ze:
        couches.append({'data': {'values': _topo('zones_emploi'), 'format': {'type': 'topojson', 'mesh': 'zones_emploi'}},
                        'mark': {**maille, 'stroke': '#3A3C40', 'strokeWidth': 0.7, 'strokeDash': [3, 2], 'strokeOpacity': 0.75}})
    if contours:
        couches += [{'data': {'values': _topo('departements'), 'format': {'type': 'topojson', 'mesh': 'departements'}},
                     'mark': {**maille, 'stroke': GRIS, 'strokeWidth': 0.8, 'strokeOpacity': 0.8}},
                    {'data': {'values': _topo('regions'), 'format': {'type': 'topojson', 'mesh': 'regions'}},
                     'mark': {**maille, 'stroke': GRIS, 'strokeWidth': 1.5}}]
    couches.append({'transform': [{'window': [{'op': 'row_number', 'as': 'rn'}]}, {'filter': 'datum.rn == 1'},
                                  {'lookup': 'idc', 'from': {'data': feat, 'key': 'properties.id'}, 'as': 'geo'}, {'filter': 'isValid(datum.geo)'}],
                    'mark': {**maille, 'stroke': '#1F2023', 'strokeWidth': 3.2},
                    'encoding': {'shape': {'field': 'geo', 'type': 'geojson'}}})
    if numeros:
        pos = {'longitude': {'field': 'geo.properties.lon', 'type': 'quantitative'}, 'latitude': {'field': 'geo.properties.lat', 'type': 'quantitative'}}
        filtre = [{'filter': 'datum.rang > 0'}, geo, {'filter': 'isValid(datum.geo)'}]
        couches += [{'transform': filtre, 'mark': {'type': 'circle', 'size': 420, 'opacity': 1, 'fill': GRIS, 'stroke': '#FFFFFF', 'strokeWidth': 1.5},
                     'encoding': pos},
                    {'transform': filtre, 'mark': {'type': 'text', 'fontSize': 13, 'fontWeight': 'bold', 'fill': '#FFFFFF', 'align': 'center',
                                                   'baseline': 'middle'},
                     'encoding': {**pos, 'text': {'field': 'rang', 'type': 'nominal'}}}]
    if noms:
        # v7 (V7, page 6) : les 4 territoires les plus peuplés (champ « taille ») nommés sur la carte, halo blanc ; rang calculé par Deneb
        pos = {'longitude': {'field': 'geo.properties.lon', 'type': 'quantitative'}, 'latitude': {'field': 'geo.properties.lat', 'type': 'quantitative'}}
        nom_ = infos[0][0]
        filtre = [{'window': [{'op': 'row_number', 'as': 'rk'}], 'sort': [{'field': 'taille', 'order': 'descending'}]}, {'filter': 'datum.rk <= 4'},
                  geo, {'filter': 'isValid(datum.geo)'},
                  {'calculate': f"length(datum['{nom_}']) > 24 ? slice(datum['{nom_}'], 0, 23) + '…' : datum['{nom_}']", 'as': 'nomc'}]
        texte_ = {'type': 'text', 'fontSize': 12, 'fontWeight': 'bold', 'align': 'center', 'baseline': 'middle', 'font': 'Arial'}
        couches += [{'transform': filtre, 'mark': {**texte_, 'stroke': '#FFFFFF', 'strokeWidth': 3.5, 'strokeJoin': 'round'},
                     'encoding': {**pos, 'text': {'field': 'nomc', 'type': 'nominal'}}},
                    {'transform': filtre, 'mark': {**texte_, 'fill': GRIS}, 'encoding': {**pos, 'text': {'field': 'nomc', 'type': 'nominal'}}}]
    return {'$schema': 'https://vega.github.io/schema/vega-lite/v5.json', 'data': {'name': 'dataset'}, 'width': 'container',
            'height': 'container', 'padding': 4, 'projection': {'type': 'mercator'}, 'layer': couches,
            'datasets': {'topo': json.dumps(t, separators=(',', ':'))}}


def carte_deneb(mesure_couleur, infos, ze=False, contours=True, numeros=False, noms=False):
    """Visuel Deneb d'une carte de Carte_territoires ; infos : [(mesure, titre, format Vega ou None)] pour les info-bulles."""
    champs = [(colonne('Carte_territoires', 'id'), 'id'), (mesure(mesure_couleur), 'couleur'), (mesure('Id choisi (carte)'), 'idc')]
    champs += [(mesure(mm), ti) for mm, ti, _f in infos]
    if numeros:
        champs.append((mesure('Rang priorité (carte)'), 'rang'))
    if noms:
        champs.append((mesure('Ménages (carte)'), 'taille'))
    return deneb(spec_carte_v7([(ti, ti, f) for _m, ti, f in infos], ze, contours, numeros, noms), champs)


INFOS_CLASSE = [('Territoire (carte)', 'Territoire', None), ('Conclusion (carte)', 'Conclusion', None),
                ('Besoin (carte)', 'Besoin par an', ',.0f'), ('Couverture (carte)', 'Couverture', '.0%'), ('Manque (carte)', 'Manque par an', ',.0f')]


def page_essai_deneb():
    """Essai du point 7 (carte cliquable) : même carte en couches que la page Où, en Deneb, avec ce qu'un clic filtre."""
    p = Page('essai_deneb')
    p.ajouter('titre', 24, 20, 1872, 70, texte([[('Essai Deneb (page masquée) : carte de la page Où cliquable', 21, True, GRIS)],
                                                [('Choisir un territoire à droite. À vérifier : la carte s’affiche (et en combien de secondes), '
                                                  'l’info-bulle au survol, un clic sur un territoire change les chiffres à droite.', 11, False, GRIS_NOTE)]]))
    p.ajouter('carte_fond', 24, 110, 1100, 920, cadre('#FFFFFF', 16))
    p.ajouter('carte_deneb', 44, 130, 1060, 880,
              deneb(spec_carte_couches(), [(colonne('Carte_territoires', 'id'), 'id'), (colonne('Carte_territoires', 'nom'), 'nom'),
                                           (mesure('Couleur classe (carte)'), 'couleur'), (mesure('Besoin (carte)'), 'besoin'),
                                           (mesure('Couverture (carte)'), 'couverture')]),
              filtres=[filtre_mesure('deneb_sur_carte', 'Sur la carte (Où)', 1)])
    p.ajouter('choix_fond', 1140, 110, 756, 300, cadre('#FFFFFF', 16))
    p.ajouter('choix_libelle', 1162, 124, 700, 28, texte([[('Territoire cliqué sur la carte (vide sans clic)', 13, True, GRIS)]]))
    p.ajouter('choix_nom', 1162, 156, 700, 60, carte_chiffre('Territoire (carte)', 21))
    p.ajouter('choix_besoin_lib', 1162, 226, 330, 26, texte([[('Besoin par an', 11, False, GRIS_NOTE)]]))
    p.ajouter('choix_besoin', 1162, 250, 330, 60, carte_chiffre('Besoin (carte)', 21))
    p.ajouter('choix_couv_lib', 1500, 226, 330, 26, texte([[('Couverture', 11, False, GRIS_NOTE)]]))
    p.ajouter('choix_couv', 1500, 250, 330, 60, carte_chiffre('Couverture (carte)', 21))
    p.ajouter('panneau_fond', 1140, 430, 756, 600, cadre('#FFFFFF', 16))
    p.ajouter('segment_niveau', 1162, 450, 712, 140, segment('Territoires', 'niveau', 'Niveau', defaut='France'))
    p.ajouter('segment_territoire', 1162, 600, 712, 410, segment('Territoires', 'nom', 'Territoire', recherche=True))
    inter = [{'source': 'segment_territoire', 'target': 'segment_niveau', 'type': 'NoFilter'}]
    return page_json('essai_deneb', 'Essai Deneb', cachee=True, interactions=inter), p


CONSTRUCTEURS = {'en_synthese': en_synthese, 'aujourdhui': aujourdhui, 'production': production, 'emmenages': emmenages,
                 'demain': demain, 'ou': ou, 'pour_qui': pour_qui,
                 'profils': profils, 'logements': logements, 'marches': marches, 'revenus': revenus, 'emploi': emploi, 'climat': climat, 'methode': methode,
                 'parametres': parametres}


def construire_page(nom, onglet, ico, avec_panneau, question, sources):
    p = Page(nom)
    entete(p, nom)
    x0 = 334 if avec_panneau else 24
    if avec_panneau:
        panneau(p)
    if nom in V5.TITRES_PAGES:   # v6 : le titre répond à la question pour le territoire choisi (la question sans territoire)
        p.ajouter('question', x0, 168, W - 24 - x0, 44, texte_mesure(V5.TITRES_PAGES[nom], 21, True, GRIS))
    else:
        p.ajouter('question', x0, 168, W - 24 - x0, 44, texte([[(question, 21, True, GRIS)]]))
    CONSTRUCTEURS[nom](p)
    p.ajouter('sources', x0, 1040, W - 24 - x0, 36, texte([[(sources, 10, False, '#8A8C90')]]))
    interactions = [{'source': 'segment_territoire', 'target': 'segment_niveau', 'type': 'NoFilter'}] if avec_panneau else []
    if avec_panneau:   # le niveau filtre seulement la liste des territoires, pas les visuels (sinon, sans territoire choisi, tout est vide)
        interactions += [{'source': 'segment_niveau', 'target': v['name'], 'type': 'NoFilter'}
                         for v in p.visuels if v['name'] not in ('segment_niveau', 'segment_territoire')]
    # un clic sur une carte la met en évidence sans filtrer le reste de la page (sinon, croisé avec le territoire du panneau,
    # il viderait les autres visuels) ; l'info-bulle donne les chiffres du territoire survolé
    # sauf page Où : le clic y filtre la ligne d'information et le classement (choix de l'équipe projet, 2 décembre 2026)
    cartes = [v['name'] for v in p.visuels if v['visual']['visualType'] in ('shapeMap', DENEB)]
    filtres_clic = {'carte_clic', 'classement_image'} if nom == 'ou' else set()
    interactions += [{'source': c, 'target': v['name'], 'type': 'NoFilter'} for c in cartes for v in p.visuels
                     if v['name'] != c and v['name'] not in filtres_clic]
    return page_json(nom, onglet, interactions=interactions), p


def pages():
    return [construire_page(*pg) for pg in PAGES] + [page_essai_deneb()]
