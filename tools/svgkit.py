"""Petit kit pour générer des SVG autonomes au texte vectorisé.

Les SVG affichés via <img> (cas de GitHub) ne chargent aucune ressource externe, et un SVG
statique n'est dessiné qu'une fois : une police embarquée arrive souvent trop tard.
Le texte est donc mis en forme par HarfBuzz (crénage, ligatures) puis converti en tracés :
rendu identique partout, sans dépendance aux polices. Le contenu reste décrit par <title>
et par le texte alternatif de l'image dans le README.
"""
import os
import urllib.request
from html import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib import instancer
import uharfbuzz as hb

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, 'fonts')

# Geist et Geist Mono (licence OFL), les polices du portfolio. Les fichiers variables
# servis par le site sont figés ici en graisses statiques, au premier lancement.
SOURCES = {
    'geist': 'https://harouna-mbaye.netlify.app/assets/fonts/geist-var.woff2',
    'geist-mono': 'https://harouna-mbaye.netlify.app/assets/fonts/geist-mono-var.woff2',
}
FONT_FILES = {  # clé courte -> (famille, graisse)
    'R': ('geist', 400), 'M': ('geist', 500), 'B': ('geist', 600),
    'MO': ('geist-mono', 400), 'MO5': ('geist-mono', 500),
}


def _ensure_fonts():
    os.makedirs(FONTS, exist_ok=True)
    for family, weight in FONT_FILES.values():
        path = os.path.join(FONTS, f'{family}{weight}.ttf')
        if os.path.exists(path):
            continue
        var = os.path.join(FONTS, f'{family}-var.woff2')
        if not os.path.exists(var):
            urllib.request.urlretrieve(SOURCES[family], var)
        static = instancer.instantiateVariableFont(TTFont(var), {'wght': weight})
        static.flavor = None
        static.save(path)


_ensure_fonts()
_paths = {k: os.path.join(FONTS, f'{f}{w}.ttf') for k, (f, w) in FONT_FILES.items()}
_fonts = {k: TTFont(p) for k, p in _paths.items()}
_hb = {k: hb.Font(hb.Face(hb.Blob.from_file_path(p))) for k, p in _paths.items()}
_gsets = {k: f.getGlyphSet() for k, f in _fonts.items()}
_orders = {k: f.getGlyphOrder() for k, f in _fonts.items()}

NTOS = lambda v: f'{v:.0f}' if float(v).is_integer() else f'{v:.1f}'


def shape(text, font):
    """Glyphes et avances (unités de police) après mise en forme HarfBuzz."""
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(_hb[font], buf, {'kern': True, 'liga': True})
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def nb(text):
    """Espaces insécables de la typographie française (guillemets, deux-points, etc.)."""
    for a, b in (('« ', '«\u00a0'), (' »', '\u00a0»'), (' :', '\u00a0:'), (' ?', '\u00a0?'),
                 (' !', '\u00a0!'), (' %', '\u00a0%'), (' $', '\u00a0$'), (' / ', '\u00a0/\u00a0')):
        text = text.replace(a, b)
    return text


def measure(text, font, size, ls=0.0):
    upm = _fonts[font]['head'].unitsPerEm
    g = shape(nb(text), font)
    return sum(adv for _, adv, _, _ in g) / upm * size + ls * max(len(g) - 1, 0)


def wrap(text, font, size, maxw, ls=0.0):
    words, lines, cur = nb(text).split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if measure(t, font, size, ls) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.body, self.css, self.defs = [], [], []
        self.glyphs = {}

    def _glyph(self, font, gid):
        """Définit un glyphe une seule fois par fichier (réutilisé via <use>)."""
        key = f'g{font}{gid}'
        if key not in self.glyphs:
            pen = SVGPathPen(_gsets[font], ntos=NTOS)
            _gsets[font][_orders[font][gid]].draw(pen)
            self.glyphs[key] = pen.getCommands()
        return key

    def text(self, x, y, s, font='R', size=16, fill='#000', anchor='start', ls=0, cls='', extra=''):
        upm = _fonts[font]['head'].unitsPerEm
        k = size / upm
        glyphs = shape(nb(s), font)
        width = (sum(adv for _, adv, _, _ in glyphs) * k + ls * (len(glyphs) - 1)) if glyphs else 0
        x0 = x - {'start': 0, 'middle': width / 2, 'end': width}[anchor]
        c = f' class="{cls}"' if cls else ''
        tf = f'translate({x0:.1f},{y:.1f}) scale({k:.5f},{-k:.5f})'
        uses, cx = [], 0
        for gid, adv, xo, yo in glyphs:
            if _orders[font][gid] not in ('space', 'uni00A0', 'uni202F'):
                yy = f' y="{yo}"' if yo else ''
                uses.append(f'<use href="#{self._glyph(font, gid)}" x="{cx + xo:.0f}"{yy}/>')
            cx += adv + ls / k
        return f'<g{c}{extra} fill="{fill}" transform="{tf}">{"".join(uses)}</g>'

    def lines(self, x, y, text, font, size, maxw, lh, fill, ls=0):
        """Paragraphe replié ; renvoie la position de la ligne suivante."""
        for ln in wrap(text, font, size, maxw, ls):
            self.add(self.text(x, y, ln, font, size, fill, ls=ls))
            y += lh
        return y

    def add(self, *parts):
        self.body.extend(parts)

    def pill(self, x, y, label, font='MO', size=14, pad=12, h=30, stroke='#ccc', fill='none', color='#000'):
        w = measure(label, font, size) + 2 * pad
        g = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}"/>'
             + self.text(x + pad, y + h / 2 + size * 0.36, label, font, size, color))
        return g, w

    def pills(self, x, y, labels, maxw, gap=8, row_gap=8, **kw):
        """Dispose des pastilles en lignes ; renvoie la hauteur totale."""
        cx, cy, h = x, y, kw.get('h', 30)
        font, size, pad = kw.get('font', 'MO'), kw.get('size', 14), kw.get('pad', 12)
        for lab in labels:
            w = measure(lab, font, size) + 2 * pad
            if cx + w > x + maxw and cx > x:
                cx = x; cy += h + row_gap
            g, w = self.pill(cx, cy, lab, **kw)
            self.add(g); cx += w + gap
        return cy + h - y

    def render(self):
        css = ''.join(self.css) + '@media (prefers-reduced-motion: reduce){*{animation:none!important;}}'
        glyphs = ''.join(f'<path id="{k}" d="{d}"/>' for k, d in self.glyphs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">'
                f'<title>{escape(self.title)}</title><defs>{"".join(self.defs)}{glyphs}</defs>'
                f'<style>{css}</style>{"".join(self.body)}</svg>')

    def save(self, path):
        with open(path, 'w', encoding='utf8') as fh:
            fh.write(self.render())
        return os.path.getsize(path)


# Icônes Lucide (tracés officiels, 24x24)
ICONS = {
    'arrow': '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
    'right': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    'down': '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    'mail': '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    'linkedin': '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>',
    'phone': '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    'globe': '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
}


def icon(name, x, y, size=20, color='#000', sw=1.8):
    s = size / 24
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw / s:.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')
