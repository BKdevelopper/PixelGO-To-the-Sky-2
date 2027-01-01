"""Ecran de chargement PixelGO : la chambre du menu, la nuit, hantee par Ectoplasma.

Genere les PNG animes (APNG) lus par Drippy Early Loading (fenetre de demarrage) puis par
Drippy / FancyMenu (chargement des ressources) : config/fancymenu/assets/loading/.

    python tools/pixelgo-loading/scene.py            tout regenerer
    python tools/pixelgo-loading/scene.py --preview D  ecrit aussi quelques images fixes dans D

Dependances : numpy, scipy, opencv-python-headless. Sources : banner.png et wallpaper.png du menu.
"""
import functools, os, struct, sys, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
MENU = ROOT / 'config/fancymenu/assets/menu/last_chance'
OUT = ROOT / 'config/fancymenu/assets/loading'
W, H, FPS, N = 640, 360, 12, 96          # 8 s en boucle parfaite
TAU = 2 * np.pi
WORKERS = max(1, min(6, (os.cpu_count() or 2) // 2))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16 - .5
rng = np.random.default_rng(94)          # n° 094 : Ectoplasma


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def load(path, size=None):
    im = cv2.imread(str(path))
    if size:
        im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
    return im


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def pulse(t, center, width):
    """Bosse lisse de largeur `width` (secondes) autour de `center`, sur la boucle."""
    d = abs((t - center + 4) % 8 - 4)
    return float(smooth(width, 0, d))


# ------------------------------------------------------------------ APNG
def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))


def pack(idx):
    h, w = idx.shape
    return zlib.compress(np.hstack([np.zeros((h, 1), np.uint8), idx]).tobytes(), 9)


def write_apng(path, frames, palette, fps):
    """frames : index de palette ; l'index 0 est transparent. Seuls les pixels modifies sont ecrits."""
    h, w = frames[0].shape
    pal = np.vstack([[0, 0, 0], palette]).astype(np.uint8)
    out = [b'\x89PNG\r\n\x1a\n', chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 3, 0, 0, 0)),
           chunk(b'acTL', struct.pack('>II', len(frames), 0)),
           chunk(b'PLTE', pal.tobytes()), chunk(b'tRNS', b'\0')]
    parts, prev = [], None
    for f in frames:
        x = y = 0
        part, blend = f, 0
        if prev is not None:
            diff = f != prev
            ys, xs = np.nonzero(diff)
            if len(ys):
                y, y2, x, x2 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            else:
                y2 = x2 = 1
            full = f[y:y2, x:x2]
            part = full
            if not ((full == 0) & diff[y:y2, x:x2]).any():      # pas d'effacement : delta transparent
                part, blend = np.where(diff[y:y2, x:x2], full, 0).astype(np.uint8), 1
        parts.append((part, x, y, blend))
        prev = f
    seq = 0
    with ThreadPoolExecutor(WORKERS) as ex:
        for i, ((part, x, y, blend), data) in enumerate(zip(parts, ex.map(pack, [p[0] for p in parts]))):
            ph, pw = part.shape
            out.append(chunk(b'fcTL', struct.pack('>IIIIIHHBB', seq, pw, ph, x, y, 1, fps, 0, blend)))
            out.append(chunk(b'IDAT', data) if i == 0 else chunk(b'fdAT', struct.pack('>I', seq + 1) + data))
            seq += 1 if i == 0 else 2
    out.append(chunk(b'IEND', b''))
    path.write_bytes(b''.join(out))
    print(f'{path.name}: {len(frames)} images, {path.stat().st_size / 1e6:.2f} Mo')


def make_palette(samples, k):
    px = np.concatenate([s.reshape(-1, 3) for s in samples]).astype(np.float32)
    px = px[rng.choice(len(px), min(len(px), 48000), replace=False)]
    cv2.setRNGSeed(94)
    _, _, centers = cv2.kmeans(px, k, None, (3, 12, .5), 1, cv2.KMEANS_PP_CENTERS)
    return np.clip(np.rint(centers), 0, 255).astype(np.uint8)


class Indexer:
    def __init__(self, palette):
        g = (np.arange(64) * 4 + 2)
        grid = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
        self.lut = (cKDTree(palette).query(grid)[1] + 1).astype(np.uint8).reshape(64, 64, 64)

    def __call__(self, im, dither=4):
        h, w = im.shape[:2]
        b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * dither
        q = (np.clip(im + b, 0, 255) / 4).astype(np.uint8)
        return self.lut[q[..., 0], q[..., 1], q[..., 2]]


# ------------------------------------------------------------------ logo decoupe en calques
def emblem_layers():
    """Detoure la banniere et la separe en Ectoplasma / texte / ile / debris (BGRA premultiplie, echelle K)."""
    im = load(MENU / 'banner.png', (1604, 500))
    f = im.astype(np.float32)
    h, w = f.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    u, v = xx / w * 2 - 1, yy / h * 2 - 1
    basis = np.stack([u ** i * v ** j * np.exp(-k * (u * u * 2.2 + v * v))
                      for k in (0., 1.5, 4.) for i in range(5) for j in range(5 - i)], -1)
    ext = np.ones((h, w), bool)
    ext[45:475, 445:1110] = False
    for it in range(6):                                   # degrade du fond, ajuste puis soustrait
        s = ext & ((xx + yy * 3) % 7 == 0)
        c, *_ = np.linalg.lstsq(basis[s], f[s], rcond=None)
        near = np.abs(f - basis @ c).max(-1) < 9 + max(0, 4 - it) * 3
        lab, _ = nd.label(near)
        ids = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
        ext = nd.binary_erosion(np.isin(lab, ids[ids > 0]), iterations=2)
    fg = nd.binary_opening(~nd.binary_dilation(ext, iterations=2))
    im, fg = im[30:480, 440:1120], fg[30:480, 440:1120]
    h, w = fg.shape
    b, g, r = [im[..., i].astype(int) for i in range(3)]
    # poche de fond enfermee entre Ectoplasma et le texte
    cand = nd.binary_opening(fg & (b < 135) & (r < 75) & (g < 62) & (b > r + 14) & (b > g + 18))
    lab, n = nd.label(cand)
    pocket = np.zeros_like(fg)
    for i in range(1, n + 1):
        a = lab == i
        if a.sum() > 250 and np.nonzero(a)[1].mean() > 318:
            pocket |= a
    fg &= ~(nd.binary_dilation(pocket, iterations=2) & (im.max(-1) < 140))

    def poly(*pts):
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [np.array(pts)], 1)
        return m.astype(bool)

    def biggest(m, keep):
        lab, n = nd.label(m)
        sz = nd.sum(m, lab, range(1, n + 1))
        return np.isin(lab, [i + 1 for i, a in enumerate(sz) if a > keep])

    isl = fg & poly((246, 294), (296, 283), (294, 262), (302, 256), (318, 262), (319, 284), (362, 274), (365, 270),
                    (330, 262), (329, 234), (358, 229), (358, 205), (394, 203), (396, 226), (430, 231), (430, 269),
                    (394, 280), (394, 284), (426, 291), (427, 323), (417, 337), (384, 342), (383, 372), (352, 374),
                    (300, 374), (299, 370), (270, 366), (270, 342), (250, 334))
    deb = fg & poly((284, 385), (372, 385), (372, 440), (284, 440))
    txt = biggest(fg & ~isl & ~deb & (np.arange(w)[None] > 378), 400)
    gen = biggest(fg & ~isl & ~deb & ~txt & (np.arange(w)[None] <= 378), 3000)

    def hidden(mask, region):
        """Prolonge un calque sous l'ile, a partir de ses propres pixels seulement."""
        hole = isl & region
        ys, xs = np.nonzero(region)
        y0, y1, x0, x1 = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20
        img = im.copy()
        unknown = ~nd.binary_erosion(mask, iterations=3)
        img[y0:y1, x0:x1] = cv2.inpaint(im[y0:y1, x0:x1], unknown[y0:y1, x0:x1].astype(np.uint8), 3, cv2.INPAINT_TELEA)
        return mask | hole, np.where(mask[..., None], im, img)

    gm, gi = hidden(gen, poly((240, 285), (318, 250), (318, 300), (300, 340), (268, 345), (240, 330)))
    tm, ti = hidden(txt, poly((409, 228), (432, 228), (432, 300), (417, 300), (409, 270)))
    res = {}
    for name, m, i in (('gengar', gm, gi), ('text', tm, ti), ('island', isl, im), ('debris', deb, im)):
        a = m.astype(np.float32)
        pm = np.dstack([i[..., ::-1] / 255. * a[..., None], a]).astype(np.float32)
        res[name] = cv2.resize(pm, None, fx=K, fy=K, interpolation=cv2.INTER_AREA)
    return res


K = .52
OX, OY = 144, 39


def place(layer, dx, dy):
    """Pose un calque premultiplie dans l'image entiere, decalage entier (pixel art)."""
    out = np.zeros((H, W, 4), np.float32)
    h, w = layer.shape[:2]
    out[OY + dy:OY + dy + h, OX + dx:OX + dx + w] = layer
    a = out[..., 3:]
    hard = (a > .5).astype(np.float32)                    # contour franc
    return np.dstack([np.where(a > 0, out[..., :3] / np.maximum(a, 1e-3), 0), hard])


def over(dst, src, alpha=1.):
    a = src[..., 3:] * alpha
    return dst * (1 - a) + src[..., :3] * a


# ------------------------------------------------------------------ bruit periodique (fumee)
def tile_noise(size, beta):
    fx = np.fft.fftfreq(size)[:, None]
    fy = np.fft.rfftfreq(size)[None]
    r = np.sqrt(fx ** 2 + fy ** 2)
    r[0, 0] = 1
    spec = np.fft.rfft2(rng.normal(size=(size, size))) / r ** beta
    spec[0, 0] = 0
    n = np.fft.irfft2(spec, (size, size))
    return ((n - n.min()) / (n.max() - n.min())).astype(np.float32)


T = 256
NA, NB, NC = tile_noise(T, 2.1), tile_noise(T, 1.9), tile_noise(T, 2.3)


def sample(n, x, y):
    return cv2.remap(n, (x % T).astype(np.float32), (y % T).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def smoke(p):
    """Flammes spectrales qui montent ; p = phase 0..1, boucle car defilement d'un nombre entier de tuiles."""
    wx = (sample(NC, XX * .8, YY * .8 + p * T) - .5) * 70
    a = sample(NA, XX * 1.3 + wx, YY * .95 + p * T * 2)
    b = sample(NB, XX * 2.1 - wx * .6, YY * 1.5 + p * T * 3)
    return a * .68 + b * .32


RAMP = [(.34, rgb('#1b0f4a'), .55), (.45, rgb('#3a1f8f'), .70), (.56, rgb('#6a35d6'), .80),
        (.68, rgb('#a65cff'), .88), (.80, rgb('#f0b0ff'), .95)]


def paint_smoke(dst, dens, gain=1.):
    d = dens + np.tile(BAYER, (H // 4, W // 4)).astype(np.float32) * .045
    for th, col, al in RAMP:
        m = (d > th)[..., None] * al * gain
        dst = dst * (1 - m) + col * m
    return dst


# ------------------------------------------------------------------ decor
@functools.lru_cache(64)
def glow(cx, cy, rx, ry=None):
    """Halo gaussien (separable, donc rapide)."""
    gx = np.exp(-((np.arange(W) - cx) / rx) ** 2)
    gy = np.exp(-((np.arange(H) - cy) / (ry or rx)) ** 2)
    return np.outer(gy, gx).astype(np.float32)[..., None]


ROOM = load(MENU / 'wallpaper.png', (W, H))[..., ::-1].astype(np.float32) / 255
LUM = (ROOM @ np.array([.3, .59, .11], np.float32))[..., None]
WIN = (XX >= 270) & (XX < 373) & (YY < 116)
GLASS = (WIN & (((LUM[..., 0] > .66) & (YY < 76)) | ((ROOM[..., 2] > .56) & (ROOM[..., 0] < .37) & (YY >= 76))))[..., None]
NIGHT = ROOM * np.array([.33, .31, .60], np.float32) + LUM * np.array([.02, .03, .09], np.float32)
STARS = [(rng.integers(271, 372), rng.integers(0, 74), rng.uniform(0, 1), rng.integers(1, 4)) for _ in range(46)]
MOTES = [dict(x=rng.uniform(20, 620), y=rng.uniform(70, 350), ax=rng.uniform(5, 26), ay=rng.uniform(6, 24), p=rng.uniform(0, 1),
              q=rng.uniform(0, 1), n=int(rng.integers(1, 3)), c=i % 3) for i in range(64)]
MOTE_COL = [rgb('#ffe2a0'), rgb('#c9a8ff'), rgb('#9fe8ff')]
SCREENS = [(487, 87, 518, 99), (493, 104, 517, 113)]
BEAM = np.zeros((H, W), np.uint8)
cv2.fillPoly(BEAM, [np.array([(272, 40), (371, 40), (505, 345), (165, 345)])], 255)
BEAM = (cv2.GaussianBlur(BEAM, (0, 0), 13).astype(np.float32) / 255 * np.clip(1.15 - YY / 400, 0, 1))[..., None]


def sky(t, p):
    k = np.clip(YY / 110, 0, 1)[..., None]
    s = rgb('#0a0f3c') * (1 - k) + rgb('#33449c') * k
    for x, y, ph, n in STARS:
        s[y, x] += (.25 + .75 * max(0, np.sin(TAU * (p * n * 2 + ph)))) * np.array([.9, .92, 1.])
    d = np.hypot(XX - 322, YY - 24)
    s += (np.exp(-(d / 26) ** 2) * .55)[..., None] * rgb('#b9c6ff')
    moon = d < 14.5
    crater = (np.hypot(XX - 317, YY - 20) < 3.4) | (np.hypot(XX - 327, YY - 28) < 2.6) | (np.hypot(XX - 326, YY - 17) < 1.8)
    s[moon] = rgb('#fff3cf')
    s[moon & (np.hypot(XX - 318, YY - 21) > 13)] = rgb('#ead9ad')
    s[moon & crater] = rgb('#e0cc9c')
    cl = sample(NA, XX * 1.6 + p * T, YY * 4.2)                   # nuages qui passent devant la lune
    s = np.where((cl > .60)[..., None], s * .45 + rgb('#4b5cb4') * .5, s)
    q = (t - 1.1) / .8                                            # etoile filante
    if 0 < q < 1:
        for i in range(16):
            x, y = int(275 + q * 115 - i * 1.6), int(4 + q * 62 - i * .85)
            if 0 <= x < W and 0 <= y < H:
                s[y, x] = np.maximum(s[y, x], (1 - i / 16) * np.array([1, 1, 1.]))
    return s


def room(t, p, haunt):
    im = NIGHT.copy()
    # lune : faisceau dans la chambre et sur le tapis
    im += ROOM * BEAM * rgb('#7f9dff') * (.38 + .05 * np.sin(TAU * p))
    im += BEAM * rgb('#6f86ff') * .045
    # lampe : vacille, puis s'eteint presque quand Ectoplasma se manifeste
    flick = .93 + .05 * np.sin(TAU * p * 7) + .04 * np.sin(TAU * p * 13 + 1)
    lamp = flick * (1 - .85 * haunt * (.7 + .3 * np.sin(t * 40)))
    im += (ROOM * 1.05 + .05) * (glow(60, 108, 95, 110) * .85 + glow(60, 108, 34) * .5) * rgb('#ffb45a') * lamp
    im += glow(60, 108, 11) * rgb('#ffe9b0') * .5 * lamp
    # ecrans sur la commode
    for i, (x0, y0, x1, y1) in enumerate(SCREENS):
        r = np.s_[y0:y1, x0:x1]
        scan = ((YY[r] + int(t * FPS) // 2) % 4 < 1)[..., None] * .18
        base = rgb('#4fd6ff') * (.72 + .06 * np.sin(TAU * (p * 5 + i * .3)))
        if haunt > .25:
            base = np.random.default_rng(int(t * FPS)).uniform(.1, .95, (y1 - y0, x1 - x0, 1)) * rgb('#d9b0ff')
        im[r] = base - scan
    im += ROOM * glow(503, 112, 62, 44) * rgb('#55c8ff') * (.42 + .04 * np.sin(TAU * p * 5)) * (1 + .5 * haunt)
    # aura violette d'Ectoplasma sur les murs et le sol
    im += (ROOM * .9 + .03) * glow(265, 190, 230, 150) * rgb('#8a45ff') * (.42 + .08 * np.sin(TAU * p * 2) + .45 * haunt)
    return np.where(GLASS, sky(t, p), im).astype(np.float32)


def vignette():
    v = 1 - .55 * smooth(.55, 1.25, np.hypot((XX - W / 2) / (W / 2), (YY - H / 2) / (H / 2)))
    bar = np.exp(-(((XX - 320) / 235) ** 6 + ((YY - 306) / 26) ** 4))   # assise sombre sous la barre
    return (v * (1 - .5 * bar))[..., None]


VIG = vignette()


def star(im, x, y, size, col, k):
    for i in range(-size, size + 1):
        f = k * (1 - abs(i) / (size + 1))
        for xx, yy in ((x + i, y), (x, y + i)):
            if 0 <= xx < W and 0 <= yy < H:
                im[yy, xx] = im[yy, xx] * (1 - f) + col * f


def setup():
    """Calques et masques du logo, prepares une fois par processus."""
    L = emblem_layers()
    g = L['gengar']
    col = g[..., :3] / np.maximum(g[..., 3:], 1e-3)
    gy, gx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
    eyes = (col[..., 0] > .6) & (col[..., 0] > col[..., 2] + .12) & (gy > 140 * K) & (gy < 204 * K) & (gx > 145 * K) & (gx < 306 * K)
    eyes = nd.binary_fill_holes(nd.binary_closing(eyes, iterations=3))
    eye_rows = {i: np.nonzero(eyes & ((gx < 225 * K) if i == 0 else (gx >= 225 * K))) for i in (0, 1)}
    tl = L['text']
    ty, tx = np.mgrid[0:tl.shape[0], 0:tl.shape[1]]
    tcol = tl[..., :3] / np.maximum(tl[..., 3:], 1e-3)
    sat = tcol.max(-1) - tcol.min(-1)
    egg = (((tx - 551 * K) / (22 * K)) ** 2 + ((ty - 275 * K) / (26 * K)) ** 2 < 1) & (tx < 567 * K) & (sat > .3)
    face = (tcol[..., 0] > .72) & ~egg & (tl[..., 3] > .5)
    return g, tl, tcol, tx, ty, face, egg, eyes, eye_rows, L


SET = None


def render(f):
    g, tl, tcol, tx, ty, face, egg, eyes, eye_rows, L = SET
    p = f / N
    t = f / FPS
    haunt = pulse(t, 4.6, .9)
    surge = .5 + .5 * np.sin(TAU * p * 2)
    im = room(t, p, haunt)

    # ombre portee + fumee derriere
    im *= 1 - .45 * glow(300, 282, 150, 22)
    n = smoke(p)
    body = np.exp(-(((XX - 250) / 158) ** 4 + ((YY - 178) / 118) ** 4))
    right = np.exp(-(((XX - 400) / 120) ** 4 + ((YY - 190) / 92) ** 4)) * .80
    mask = np.maximum(body, right)
    im = paint_smoke(im, ((n - .42) * 1.45 + .46 + .05 * surge + .12 * haunt) * mask, .88)

    dg = int(round(3 * np.sin(TAU * (p * 2))))
    dt = int(round(2 * np.sin(TAU * (p * 2 - .18))))
    di = int(round(3 * np.sin(TAU * (p * 2 - .10))))
    dd = int(round(4 * np.sin(TAU * (p * 2 - .30))))

    # feux follets : orbite autour du logo, derriere puis devant
    orbs = []
    for i in range(6):
        a0 = TAU * (p + i / 6)
        for j in range(9, -1, -1):
            a = a0 - j * .045
            orbs.append((np.sin(a), 320 + 222 * np.cos(a), 168 + 62 * np.sin(a) + 9 * np.sin(TAU * p * 3 + i), i % 3, 1 - j / 10))

    def draw_orbs(im, front):
        for z, x, y, c, k in orbs:
            if (z > 0) != front:
                continue
            col = (rgb('#b06bff'), rgb('#57e0ff'), rgb('#ff7bd0'))[c]
            x, y = int(x), int(y)
            if k < 1:
                s = 2 if k > .6 else 1
                im[max(0, y):y + s, max(0, x):x + s] = im[max(0, y):y + s, max(0, x):x + s] * (1 - k * .7) + col * k * .7
            else:
                r = np.s_[max(0, y - 16):y + 17, max(0, x - 16):x + 17]
                im[r] += np.exp(-((XX[r] - x) ** 2 + (YY[r] - y) ** 2) / 52)[..., None] * col * .8
                d = np.hypot(XX[r] - x, YY[r] - y)
                im[r] = np.where((d < 3.3)[..., None], col * .5 + .5, im[r])
                im[r] = np.where((d < 1.8)[..., None], 1., im[r])
        return im

    im = draw_orbs(im, False)

    # Ectoplasma : clignement, puis regard embrase
    gl = g.copy()
    blink = {27: .55, 28: 1, 29: .55, 84: .55, 85: 1, 86: 1, 87: .5}.get(f, 0)
    if blink:
        for ys, xs in eye_rows.values():
            cut = ys.min() + (ys.max() - ys.min() + 1) * blink
            s = ys <= cut
            gl[ys[s], xs[s], :3] = rgb('#6f57b8')
            edge = (ys > cut - 1.5) & s
            gl[ys[edge], xs[edge], :3] = rgb('#1a1030')
    elif haunt:
        e = eyes[..., None] * haunt
        gl[..., :3] = gl[..., :3] * (1 - e * .75) + np.array([1., .55, .45], np.float32) * e * .75
    im = over(im, place(gl, 0, dg))

    # texte : reflet diagonal et pierre arc-en-ciel
    tt = tl.copy()
    hue = np.clip(tcol, 0, 1).astype(np.float32)
    hsv = cv2.cvtColor(hue, cv2.COLOR_RGB2HSV)
    hsv[..., 0] = (hsv[..., 0] + 360 * p * 2) % 360
    tt[egg, :3] = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)[egg]
    for start in (5.7, 1.9):
        q = (t - start) / 1.0
        if 0 <= q <= 1:
            d = (tx + ty * .55) - (180 + q * 250)
            band = (np.abs(d) < 8) * .75 + ((np.abs(d - 16) < 3) * .5)
            tt[..., :3] = np.where(face[..., None], tt[..., :3] * (1 - band[..., None]) + rgb('#fff6d8') * band[..., None], tt[..., :3])
    im = over(im, place(tt, 0, dt))
    im = over(im, place(L['debris'], 0, dd))
    im = over(im, place(L['island'], 0, di))

    # fumee devant, aux pieds
    low = np.exp(-(((XX - 262) / 165) ** 4 + ((YY - 270) / 27) ** 2))
    im = paint_smoke(im, ((smoke((p + .37) % 1) - .5) * 1.5 + .52 + .04 * surge + .07 * haunt) * low, .72)
    im = draw_orbs(im, True)

    # halo des yeux
    for i, (ys, xs) in eye_rows.items():
        im += glow(xs.mean() + OX, ys.mean() + OY + dg, 17 + 9 * haunt) * rgb('#ff3a4e') * (.14 + .06 * surge + .42 * haunt) * (1 - blink)
        if haunt > .35:
            im += glow(xs.mean() + OX, ys.mean() + OY + dg, 80 * haunt, 1.6) * rgb('#ff8a9a') * haunt * .55
    s = pulse(t, 3.1, .45)                            # eclat sur les dents
    if s > .05:
        star(im, int(268 * K) + OX, int(232 * K) + OY + dg, int(2 + 8 * s), np.ones(3), s)
    s = pulse(t, 6.9, .4)                             # eclat sur le L
    if s > .05:
        star(im, int(598 * K) + OX, int(92 * K) + OY + dt, int(2 + 8 * s), rgb('#fff2c0'), s)

    # poussiere dans le clair de lune
    for m in MOTES:
        x = int(m['x'] + m['ax'] * np.sin(TAU * (p * m['n'] + m['p'])))
        y = int(m['y'] + m['ay'] * np.cos(TAU * (p * m['n'] + m['q'])))
        k = max(0., np.sin(TAU * (p * m['n'] * 2 + m['p'] * 3)))
        if 0 <= x < W - 1 and 0 <= y < H - 1 and k > .05:
            im[y:y + 2, x:x + (2 if m['c'] == 0 else 1)] += MOTE_COL[m['c']] * k * .75
    im = im * VIG
    return (np.clip(im, 0, 1) ** .94 * 255).astype(np.float32)


# ------------------------------------------------------------------ barre et Poke Ball
def downsample(fn, size, ss=8):
    """Dessine en grand puis reduit : contours nets, aspect pixel art."""
    w, h = size
    y, x = (np.mgrid[0:h * ss, 0:w * ss] + .5) / ss
    im = fn(x, y).reshape(h, ss, w, ss, 4)
    a = im[..., 3].mean((1, 3))
    c = (im[..., :3] * im[..., 3:]).sum((1, 3)) / np.maximum(im[..., 3].sum((1, 3)), 1e-6)[..., None]
    return np.dstack([c, a > .5])


def index_rgba(frames, k=48):
    op = [f[..., :3][f[..., 3] > .5] * 255 for f in frames]
    pal = np.unique(np.concatenate(op).round().astype(np.uint8), axis=0)
    if len(pal) > k:
        pal = make_palette(op, k)
    tree = cKDTree(pal)
    return [np.where(f[..., 3] > .5, tree.query(f[..., :3] * 255)[1] + 1, 0).astype(np.uint8) for f in frames], pal


def ball(x, y, cx, cy, r, ang):
    """Poke Ball tournee de `ang`."""
    dx, dy = x - cx, y - cy
    d = np.hypot(dx, dy)
    u = dx * np.cos(ang) + dy * np.sin(ang)
    v = -dx * np.sin(ang) + dy * np.cos(ang)
    im = np.zeros(x.shape + (4,))
    shade = (dx * .6 + dy * .8) / r
    red = np.where((shade > .45)[..., None], rgb('#b3202f'), rgb('#ee3b43'))
    white = np.where((shade > .45)[..., None], rgb('#b9b4d6'), rgb('#f7f4ff'))
    c = np.where((v < 0)[..., None], red, white)
    c = np.where((np.hypot(dx + r * .38, dy + r * .42) < r * .17)[..., None], 1., c)
    ink = rgb('#1a1030')
    c = np.where((np.abs(v) < r * .13)[..., None], ink, c)
    b = np.hypot(u, v)
    c = np.where((b < r * .36)[..., None], ink, c)
    c = np.where((b < r * .20)[..., None], 1., c)
    c = np.where((d > r - 1.15)[..., None], ink, c)
    im[..., :3], im[..., 3] = c, d < r
    return im


def make_ball_capture():
    """La capture : trois secousses, puis le clic et ses etoiles."""
    frames = []
    for f in range(36):
        t = f / FPS
        ang = jump = 0.
        for s in (0., .65, 1.3):
            q = (t - s) / .5
            if 0 <= q < 1:
                ang = .55 * np.sin(TAU * q) * (1 - q * .35)
        click = np.clip((t - 2.0) / .75, 0, 1)
        im = downsample(lambda x, y: ball(x, y, 20 + ang * 5, 22, 11.5, ang), (40, 40))
        if 0 < click < 1:
            if click < .3:
                m = np.hypot(*(np.mgrid[0:40, 0:40][::-1] - np.array([20, 22])[:, None, None] + .5)) < 3.4
                im[m, :3] = rgb('#ffe27a')
            for a in (-2.35, -1.57, -.79):
                x, y = 20 + np.cos(a) * (9 + 13 * click), 22 + np.sin(a) * (9 + 12 * click)
                s = 3 if click < .6 else 2 if click < .85 else 1
                for i in range(-s + 1, s):
                    for xx, yy in ((x + i, y), (x, y + i)):
                        if 0 <= int(xx) < 40 and 0 <= int(yy) < 40:
                            im[int(yy), int(xx)] = (*(rgb('#fff6c8') if i == 0 else rgb('#ffd24a')), 1)
        frames.append(im)
    return frames


def make_ball_roll():
    return [downsample(lambda x, y: ball(x, y, 12, 12, 11.6, TAU * f / 12), (24, 24)) for f in range(12)]


BW, BH = 360, 16


def make_bar_frame():
    """Cadre repris des boutons du menu : lilas, lisere clair, angles coupes."""
    im = np.zeros((BH, BW, 4))
    y, x = np.mgrid[0:BH, 0:BW]
    e = np.minimum(np.minimum(x, BW - 1 - x), np.minimum(y, BH - 1 - y))
    corner = np.minimum(x, BW - 1 - x) + np.minimum(y, BH - 1 - y)
    im[...] = (*rgb('#140c33'), 1)
    im[e == 1] = (*rgb('#8f8fd0'), 1)
    im[e == 2] = (*rgb('#5b558f'), 1)
    im[(e == 1) & (y == 1)] = (*rgb('#c3c6ff'), 1)
    im[e >= 3] = (*rgb('#1d1445'), 1)
    im[(e >= 3) & (y == 3)] = (*rgb('#0f0928'), 1)
    for q in range(1, 10):                                # graduations tous les 10 %
        im[4:BH - 3, BW * q // 10] = (*rgb('#2c2160'), 1)
    im[corner < 2] = 0
    return [im]


def make_bar_fill():
    """Energie : violet spectral -> rose -> orange du logo, rayures qui avancent, etincelles."""
    stops = np.array([rgb('#5b2be0'), rgb('#a63dff'), rgb('#ff4f9a'), rgb('#ff7a45'), rgb('#ffcf5c')])
    y, x = np.mgrid[0:BH, 0:BW].astype(np.float32)
    k = x / (BW - 1) * (len(stops) - 1)
    k = np.floor(k * 6 + np.tile(BAYER, (BH // 4, BW // 4)) + .5) / 6
    i = np.clip(k.astype(int), 0, len(stops) - 2)
    base = stops[i] * (1 - (k - i)[..., None]) + stops[i + 1] * (k - i)[..., None]
    sp = [(int(rng.integers(4, BW - 4)), int(rng.integers(5, BH - 5)), rng.uniform()) for _ in range(34)]
    frames = []
    for f in range(24):
        p = f / 24
        c = base * .86
        stripe = ((x + y - p * 36) % 18) < 7
        c = np.where(stripe[..., None], c * 1.16 + .03, c)
        c = np.where((y <= 5)[..., None], c * .55 + .45, c)
        c = np.where((y >= BH - 5)[..., None], c * .68, c)
        sweep = np.exp(-(((x - (p * (BW + 120) - 60)) / 16) ** 2))[..., None]
        c = c + sweep * .5
        im = np.dstack([np.clip(c, 0, 1), ((y >= 3) & (y < BH - 3) & (x >= 3) & (x < BW - 3))])
        for sx, sy, ph in sp:
            if np.sin(TAU * (p + ph)) > .72:
                im[sy, sx, :3] = 1
        frames.append(im)
    return frames


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
    prev = Path(sys.argv[sys.argv.index('--preview') + 1]) if '--preview' in sys.argv else None
    for name, fn, fps in (('bar_frame', make_bar_frame, 1), ('bar_fill', make_bar_fill, 15),
                          ('ball_capture', make_ball_capture, FPS), ('ball_roll', make_ball_roll, 15)):
        if only and name not in only:
            continue
        fr, pal = index_rgba(fn(), 96)
        write_apng(OUT / f'{name}.{"png" if len(fr) == 1 else "apng"}', fr, pal, fps)
    if not only or 'scene' in only:
        global SET
        SET = setup()
        with ThreadPoolExecutor(WORKERS) as ex:
            frames = list(ex.map(render, range(N)))
        pal = make_palette(frames[::8], 250)
        ix = Indexer(pal)
        fr = [ix(f) for f in frames]
        write_apng(OUT / 'scene.apng', fr, pal, FPS)
        if prev:
            prev.mkdir(parents=True, exist_ok=True)
            lut = np.vstack([[0, 0, 0], pal]).astype(np.uint8)
            for i, f in enumerate(fr):
                cv2.imwrite(str(prev / f'f{i:03d}.png'), lut[f][..., ::-1])


if __name__ == '__main__':
    main()
