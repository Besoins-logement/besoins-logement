# -*- coding: utf-8 -*-
"""Aides pour écrire en Python des mesures DAX qui renvoient une image SVG (restitution v4).

Une image SVG est une chaîne DAX ; la mesure renvoie « data:image/svg+xml;utf8,<svg ...> » (catégorie URL d'image), affichée
par un visuel Image. Dans l'URL, « % » devient %25 et « # » devient %23 (fait une seule fois, dans uri()).
Gabarits : texte SVG avec des expressions DAX entre ⟦ et ⟧, par exemple S("<text x='10'>⟦FORMAT([Besoin], \"#,0\")⟧</text>").
Attributs SVG entre apostrophes simples (les guillemets doubles sont ceux des chaînes DAX).
Les pictogrammes (ICO) sont les tracés de la maquette v4 (rapport/maquette/v4/generer_maquette_v4.py), en 24 x 24."""
import re

VERT, GRIS, FOND, PALE = '#97C33D', '#515459', '#F5F5F5', '#EEF6E0'
GRIS_CL, GRIS_TXT, GRIS_NOTE = '#C9CBCE', '#7A7C80', '#5F6267'
ROSE, JAUNE, BLEU = '#FF3E65', '#FFC400', '#005CCE'
VERT_FONCE, VERT_MOYEN, VERT_PALE = '#4E7A12', '#B9DB7E', '#DCEDBE'
NNBSP = ' '
POLICE = "font-family='Arial, Helvetica, sans-serif'"

ICO = {
    'maison': '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    'briques': '<path d="M3 6h18v13H3z M3 12.5h18 M9 6v6.5 M15 12.5V19"/>',
    'jauge': '<path d="M4 17a8 8 0 1 1 16 0 M12 17l4-5 M4 17h16"/>',
    'repere': '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    'barres': '<path d="M3 20h18 M6 20v-8 M11 20V5 M16 20v-6"/>',
    'carte': '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z M9 4v14 M15 6v14"/>',
    'fiche': '<path d="M6 3h9l4 4v14H6z M14 3v5h5 M9 12h7 M9 16h5"/>',
    'menages': '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.3"/>'
               '<path d="M16 14.2c2.9.3 5 2.6 5 5.8"/>',
    'immeuble': '<path d="M4 21V4h10v17 M14 9h6v12 M2 21h20 M7 8h2 M7 12h2 M7 16h2 M17 13h1 M17 17h1"/>',
    'euro': '<path d="M17 6.5a7 7 0 1 0 0 11 M4 10h9 M4 14h9"/>',
    'emploi': '<path d="M3 8h18v12H3z M8 8V5h8v3 M3 13h18"/>',
    'feuille': '<path d="M5 19C5 10 11 5 20 5c0 9-5 15-14 14 M5 19l7-7"/>',
    'livre': '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z M4 21V5 M19 19v2H6"/>',
    'cible': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    'horloge': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    'tendance': '<path d="M3 17l6-6 4 4 8-8 M15 7h6v6"/>',
    'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v6 M12 7.5v.5"/>',
    'loupe': '<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/>',
    'cle': '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9 M16 7l3 3 M14 9l2 2"/>',
    'moins': '<circle cx="12" cy="12" r="9"/><path d="M8 12h8"/>',
    'regle': '<path d="M3 17L17 3l4 4L7 21z M7 13l2 2 M10 10l2 2 M13 7l2 2"/>',
    'soleil': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2 M12 20v2 M4.9 4.9l1.4 1.4 M17.7 17.7l1.4 1.4 M2 12h2 M20 12h2 '
              'M4.9 19.1l1.4-1.4 M17.7 6.3l1.4-1.4"/>',
    'goutte': '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/>',
    'vague': '<path d="M2 13c2-2 4-2 6 0s4 2 6 0 4-2 6 0 M2 18c2-2 4-2 6 0s4 2 6 0 4-2 6 0 M12 3v6"/>',
    'thermo': '<path d="M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z"/>',
    'personne': '<circle cx="12" cy="7" r="3.5"/><path d="M5 21c0-4 3-7 7-7s7 3 7 7"/>',
    'couple': '<circle cx="8" cy="7" r="3"/><circle cx="16" cy="7" r="3"/><path d="M2 20c0-3.5 2.7-6.5 6-6.5s6 3 6 6.5 '
              'M10 20c0-3.5 2.7-6.5 6-6.5s6 3 6 6.5"/>',
    'famille': '<circle cx="6.5" cy="6" r="2.5"/><circle cx="17.5" cy="6" r="2.5"/><circle cx="12" cy="12" r="2"/>'
               '<path d="M2.5 20c0-4 1.8-7.5 4-7.5s4 3.5 4 7.5 M13.5 20c0-4 1.8-7.5 4-7.5s4 3.5 4 7.5 M10 20c0-2 .9-4 2-4s2 2 2 4"/>',
    'mono': '<circle cx="9" cy="6" r="3"/><circle cx="17.5" cy="11" r="2"/><path d="M3 20c0-4 2.7-7.5 6-7.5s6 3.5 6 7.5 '
            'M14.5 20c0-2.5 1.3-4.5 3-4.5s3 2 3 4.5"/>',
    'calques': '<path d="M12 3l9 5-9 5-9-5z M3 13l9 5 9-5"/>',
}


def lit(s):
    """Chaîne DAX littérale."""
    return '"' + s.replace('"', '""') + '"'


# v6 : six tailles de texte seulement dans les images (12 notes et texte gris, 14 texte, 17 libellés forts, 22 chiffres des
# tuiles, 28 grands chiffres ; au-delà de 30, inchangé)
def _taille(m):
    t, reste = float(m.group(1)), m.group(2) or ''
    gris = "fill='" + GRIS_TXT + "'" in reste or "fill='#8A8C90'" in reste
    if t > 30:
        v = t
    elif t > 25:
        v = 28
    elif t > 19:
        v = 22
    elif t > 15.5:
        v = 17
    elif t > 12.5 and not gris:
        v = 14
    else:
        v = 12
    return f"font-size='{v:g}'{reste}"


def echelle(gabarit):
    return re.sub(r"font-size='(\d+(?:\.\d+)?)'((?: font-weight='700')? fill='[^']*')?", _taille, gabarit)


def S(gabarit):
    """Gabarit SVG avec expressions DAX entre ⟦ ⟧ -> expression DAX (concaténation)."""
    gabarit = echelle(gabarit)
    parts = re.split(r'⟦(.*?)⟧', gabarit, flags=re.S)
    out = []
    for i, p in enumerate(parts):
        if i % 2 == 0:
            if p:
                out.append(lit(p))
        else:
            out.append('(' + p + ')')
    return ' & '.join(out) if out else '""'


def uri(corps_vars, svg_expr, garde='TRUE()', absent_txt=None):
    """Corps de mesure : variables DAX, puis l'image SVG en URL de données. Si la garde est fausse alors qu'un seul territoire est
    choisi (donnée absente de la source : Filosofi dans les DOM, DVF en Alsace-Moselle, Mayotte hors champ), une phrase grise
    à la même taille que l'image, pour que le bloc ne paraisse pas cassé ; vide sinon."""
    t = re.search(r"width='(\d+)' height='(\d+)'", svg_expr)
    w, h = (int(t.group(1)), int(t.group(2))) if t else (400, 40)
    absent = (f"\"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' {POLICE}>"
              f"<text x='{w / 2:.0f}' y='{h / 2 + 5:.0f}' font-size='14' fill='{GRIS_TXT}' text-anchor='middle'>\" & "
              'IF(SELECTEDVALUE(Territoires[id]) IN {"DEP-976", "REG-06"}, "Mayotte est hors champ de l’étude du SDES.", '
              + (absent_txt or '"Donnée non publiée pour ce territoire."') + ') & "</text></svg>"')
    # aucun territoire choisi (après « Effacer les sélections ») : invitation à choisir, au lieu d'un cadre vide
    choisir = (f"\"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' {POLICE}>"
               f"<text x='{w / 2:.0f}' y='{h / 2 + 5:.0f}' font-size='14' fill='{GRIS_TXT}' text-anchor='middle'>"
               "Choisissez un territoire dans la liste à gauche.</text></svg>\"")
    return (f'{corps_vars}\nVAR _svg = IF({garde}, {svg_expr}, IF(HASONEVALUE(Territoires[id]), {absent}, {choisir}))\n'
            f'RETURN IF(NOT ISBLANK(_svg), "data:image/svg+xml;utf8," & SUBSTITUTE(SUBSTITUTE(_svg, "%", "%25"), "#", "%23"))')


def n(x, dec=1):
    """Nombre DAX -> texte avec point décimal (coordonnées SVG)."""
    return f'FORMAT({x}, "0.{"0" * dec}", "en-US")'


def fr(x, dec=0):
    return f'FORMAT({x}, "#,0{"." + "0" * dec if dec else ""}", "fr-FR")'


def fr10(x):
    return f'FORMAT(ROUND({x}, -1), "#,0", "fr-FR")'


def fr100(x):
    return f'FORMAT(ROUND({x}, -2), "#,0", "fr-FR")'


def pct(x, dec=0):
    return f'FORMAT(({x}) * 100, "{"0." + "0" * dec if dec else "0"}", "fr-FR") & "{NNBSP}%"'


def ouvre(w, h):
    return f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}' {POLICE}>"


def picto(nom, x, y, taille, coul, epaisseur=2.2):
    """Pictogramme (trait) en position fixe ; coul : couleur littérale ou ⟦expression⟧."""
    k = taille / 24
    return (f"<g transform='translate({x:.1f},{y:.1f}) scale({k:.3f})' fill='none' stroke='{coul}' stroke-width='{epaisseur / k * 0.45:.2f}' "
            f"stroke-linecap='round' stroke-linejoin='round'>{ICO[nom]}</g>")


def pastille(nom, cx, cy, r, coul_icone, fond, taille=None):
    """Rond de couleur avec un pictogramme centré."""
    t = taille or r * 1.1
    return f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='{r:.1f}' fill='{fond}'/>" + picto(nom, cx - t / 2, cy - t / 2, t, coul_icone)


def texte(x, y, contenu, taille=17, gras=False, coul=GRIS, ancre='start'):
    g = " font-weight='700'" if gras else ''
    return f"<text x='{x}' y='{y}' font-size='{taille}'{g} fill='{coul}' text-anchor='{ancre}'>{contenu}</text>"


def hexa(composante):
    """Entier 0-255 -> deux chiffres hexadécimaux (DAX)."""
    return (f'MID("0123456789ABCDEF", INT({composante} / 16) + 1, 1) & MID("0123456789ABCDEF", MOD({composante}, 16) + 1, 1)')


def degrade(valeur, bas, haut, couleurs, vide=GRIS_CL, nom='_v'):
    """Couleur hexadécimale (DAX) interpolée entre trois couleurs, de bas à haut ; vide si la valeur est vide."""
    rgb = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in couleurs]
    comp = []
    for j, cn in enumerate('rgb'):
        a, b, c = rgb[0][j], rgb[1][j], rgb[2][j]
        comp.append(f'VAR _{cn} = ROUND(IF(_t < 0.5, {a} + ({b} - {a}) * _t * 2, {b} + ({c} - {b}) * (_t - 0.5) * 2), 0)')
    return (f'VAR {nom} = {valeur}\nVAR _t = MAX(0, MIN(1, DIVIDE({nom} - {bas}, {haut} - {bas})))\n' + '\n'.join(comp)
            + f'\nRETURN IF(ISBLANK({nom}), "{vide}", "#" & {hexa("_r")} & {hexa("_g")} & {hexa("_b")})')
