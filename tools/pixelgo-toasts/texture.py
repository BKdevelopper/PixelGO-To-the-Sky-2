"""Dessine la texture Fancy Toasts de PixelGO (noir et violet), au pixel près.

Usage : python tools/pixelgo-toasts/texture.py
Sortie : config/fancytoasts/textures/pixelgo.png (256x256, activée par config/fancytoasts/toast.json)

Zones lues par le mod (DefaultUVs) : fond 162x40 en (0,0) ; bannières 162x14 en y = 40 (TASK),
54 (GOAL), 68 (CHALLENGE) ; icônes 26x26 en y = 82, x = 0 / 26 / 52 ; plaque 9x14 en (0,108).
"""
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "config/fancytoasts/textures/pixelgo.png"


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


INK = c("0d0913")      # contour extérieur
BG = c("130f1a")       # fond
BG_SHADE = c("0e0a14")
STREAK = c("1d1528")
STREAK2 = c("231930")
WHITE = c("fbe4ff")
LIGHT = c("e39cff")
MID = c("b660ee")
PURPLE = c("8a45c4")
DEEP = c("5c2b8c")
DARK = c("3a1a5e")
NIGHT = c("27123f")
GREY_L = c("94879f")
GREY = c("6f6480")
GREY_D = c("443b50")
COAL = c("19161d")
COAL_D = c("121016")

img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))


class Zone:
    """Zone de la texture en coordonnées locales ; tout pixel hors zone est ignoré."""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            img.putpixel((self.x + x, self.y + y), col)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def mx(self, x, y, col):
        """Pixel + son symétrique gauche/droite."""
        self.px(x, y, col)
        self.px(self.w - 1 - x, y, col)

    def art(self, x, y, rows, pal, mirror=False):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal:
                    (self.mx if mirror else self.px)(x + i, y + j, pal[ch])

    def frame(self, fill, top, side, bottom, corner):
        """Cadre aux coins coupés : contour noir, liseré 1 px, intérieur."""
        w, h = self.w, self.h
        self.rect(2, 0, w - 3, h - 1, INK)
        self.rect(1, 1, w - 2, h - 2, INK)
        self.rect(0, 2, w - 1, h - 3, INK)
        self.rect(1, 2, w - 2, h - 3, side)
        self.rect(2, 1, w - 3, 1, top)
        self.rect(2, h - 2, w - 3, h - 2, bottom)
        self.rect(2, 2, w - 3, h - 3, fill)
        for y, col in ((2, corner), (h - 3, bottom)):
            self.mx(2, y, col)


# --- Fond -------------------------------------------------------------------
bg = Zone(0, 0, 162, 40)
bg.frame(BG, LIGHT, PURPLE, PURPLE, MID)
for y in range(2, 38):                       # reflets diagonaux discrets
    for x in range(3, 159):
        d = x + round(y * 1.6)
        if d < 70:
            bg.px(x, y, STREAK)
        e = x + y
        if 142 <= e < 160:
            bg.px(x, y, STREAK)
        elif 160 <= e < 172:
            bg.px(x, y, STREAK2)
bg.rect(3, 2, 158, 2, BG_SHADE)
bg.rect(3, 37, 158, 37, BG_SHADE)
for y in range(3, 37):                       # liseré latéral : clair en haut, sombre en bas
    bg.mx(1, y, MID if y < 14 else PURPLE)
for x in range(2, 19):                       # renforts d'angle
    bg.mx(x, 2, PURPLE if x < 18 else DEEP)
    bg.mx(x, 37, DEEP)
CORNER = ["MMMMM PPD",
          "M...M D  ",
          "M.L.M    ",
          "M...M    ",
          "MMMMP    ",
          "         ",
          "PD       ",
          "P        ",
          "D        "]
cp = {"M": PURPLE, "L": MID, "P": DEEP, "D": DARK, ".": BG_SHADE}
for flip in (False, True):
    bg.art(4, 27 if flip else 4, CORNER[::-1] if flip else CORNER, cp, mirror=True)
for x in range(62, 77):                      # ailettes du joyau central
    bg.mx(x, 2, PURPLE if x > 62 else DEEP)
for x in range(66, 77):
    bg.mx(x, 1, MID)
    bg.mx(x, 0, INK)
GEM = ["KLMN", "LMNW", "KPMN", "KKPM", " KKP"]   # moitié gauche (x 77..80) ; le titre commence en y = 5
gp = {"K": INK, "L": LIGHT, "M": MID, "N": DARK, "W": WHITE, "P": PURPLE}
bg.art(77, 0, GEM, gp, mirror=True)


# --- Bannières ----------------------------------------------------------------
HEART = ["LL.LL", "LMMML", "MMMMM", ".PMP.", "..P.."]
HEART_ON = {"L": LIGHT, "M": MID, "P": PURPLE}
HEART_OFF = {"L": GREY_D, "M": c("3a3245"), "P": c("2f2839")}
PLUS = [".a.", "aba", ".a."]


def banner(y, fill, shade, top, side, bottom, plus, wings, hearts):
    b = Zone(0, y, 162, 14)
    b.frame(fill, top, side, bottom, side)
    b.rect(3, 11, 158, 11, shade)
    for i in range(3):
        b.art(7 + i * 5, 5, PLUS, plus)
    if wings:
        hi, md, lo, faint = wings
        # Aile gauche, pointe vers l'extérieur ; l'icône (x 68..93) recouvre le centre.
        for dy, x0, x1, col in ((3, 64, 66, hi), (4, 60, 65, hi), (5, 54, 64, hi), (6, 49, 63, md),
                                (7, 54, 64, lo), (8, 60, 65, lo), (9, 64, 66, lo)):
            for x in range(x0, x1 + 1):
                b.mx(x, dy, col)
        b.art(44, 5, PLUS, {"a": md, "b": hi}, mirror=True)
        for x, col in ((41, md), (40, lo), (39, faint), (38, faint)):
            b.mx(x, 6, col)
        for j in range(9):                   # losange central (visible pendant l'animation)
            r = 4 - abs(j - 4)
            b.mx(80 - r, 2 + j, hi if j < 5 else md)
            if r:
                b.mx(81 - r, 2 + j, md if j < 5 else lo)
        b.rect(80, 5, 81, 7, hi)
    for i in range(3):
        b.art(133 + i * 7, 5, HEART, HEART_ON if i < hearts else HEART_OFF)


banner(40, COAL, COAL_D, GREY_L, GREY, GREY, {"a": GREY, "b": GREY_L}, None, 1)
banner(54, c("41206b"), DARK, LIGHT, MID, MID, {"a": MID, "b": LIGHT}, (LIGHT, MID, PURPLE, DEEP), 2)
banner(68, BG, BG_SHADE, PURPLE, PURPLE, DEEP, {"a": GREY, "b": GREY_L}, (GREY, c("5a4a70"), GREY_D, c("2b2337")), 3)


# --- Icônes ---------------------------------------------------------------------
def icon(x, fill, inner, edge, top, side, bottom, tick):
    z = Zone(x, 82, 26, 26)
    z.frame(edge, top, side, bottom, side)
    z.rect(3, 3, 22, 22, inner)
    z.rect(4, 4, 21, 21, fill)
    for yy in (4, 21):
        z.mx(4, yy, tick)
        z.mx(5, yy, tick)
        z.mx(4, yy + (1 if yy == 4 else -1), tick)


icon(0, COAL, c("201c26"), COAL_D, GREY_L, GREY, GREY, c("2b2633"))
icon(26, c("4b2279"), DARK, NIGHT, LIGHT, MID, PURPLE, DEEP)

ch = Zone(52, 82, 26, 26)                    # coins évasés, côtés rentrés
inside = set()
for y in range(26):
    for x in range(26):
        ex, ey = min(x, 25 - x), min(y, 25 - y)
        ok = (ex >= (0 if ey < 6 else 1 if ey < 8 else 2)) and (ey >= (0 if ex < 6 else 1 if ex < 8 else 2))
        if ok and not (ex + ey < 1):
            inside.add((x, y))


def erode(s):
    return {(x, y) for (x, y) in s if all((x + i, y + j) in s for i in (-1, 0, 1) for j in (-1, 0, 1))}


ring = erode(inside)
core = erode(ring)
deep = erode(core)
for p in inside:
    ch.px(*p, INK)
for x, y in ring:
    ch.px(x, y, LIGHT if y < 5 else MID if y < 13 else PURPLE)
for p in core:
    ch.px(*p, NIGHT)
for p in deep:
    ch.px(*p, DARK)
for y in (3, 22):                            # petits éclats d'angle
    s = 1 if y == 3 else -1
    ch.mx(3, y, MID)
    ch.mx(4, y + s, LIGHT)
    ch.mx(4, y, PURPLE)
    ch.mx(3, y + s, PURPLE)
for i in range(6):                           # étoile centrale (derrière l'objet)
    col = MID if i < 3 else PURPLE if i < 5 else DEEP
    for a in (12, 13):
        for q in (12 - i, 13 + i):
            ch.px(a, q, col)
            ch.px(q, a, col)
for a in (11, 14):
    for q in (11, 14):
        ch.px(a, q, PURPLE)
ch.rect(12, 12, 13, 13, LIGHT)


# --- Plaque ---------------------------------------------------------------------
Zone(0, 108, 9, 14).art(0, 1, [
    "...KKK...",
    "..KKLKK..",
    ".KKLMLKK.",
    "KKLMNMLKK",
    "KLMNWNMLK",
    "KMMWWWMPK",
    "KPMNWNMPK",
    "KKPMNMPKK",
    ".KKPMPKK.",
    "..KKPKK..",
    "...KKK...",
], gp)

OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT, optimize=True)
print("OK", OUT)
