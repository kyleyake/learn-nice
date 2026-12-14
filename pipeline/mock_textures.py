"""Surface textures for the paper mock (app/mock/tex/), made ahead so the phone only loads small images.

Papers and paints are tileable normal maps (RGB) with a colour mottle in alpha; a wall or roof uses one paper,
optionally with one paint on top ("cold+wash"). The table is long dark-oak boards (colour, bump, roughness).
The mock uses one paper on everything (tex/paper.png, fibres over a cloudy formation: the first version of this
script, commit f166c4b; Kyle, 2026-12-14: "the first paper texture was fine", only its strength varies by part).
Run: python3 pipeline/mock_textures.py   writes the table; add 'papers' to also write the other papers and paints to try.
(numpy, scipy, Pillow)"""
import numpy as np
from scipy import ndimage
from PIL import Image

S = 512
OUT = 'app/mock/tex/'
rng = np.random.default_rng(7)


def band(sx, sy=None, angle=0.0, shape=(S, S)):
    """tileable noise: white noise filtered by an (anisotropic) gaussian in frequency space; sx, sy ~ feature size in px"""
    sy = sx if sy is None else sy
    ky, kx = np.fft.fftfreq(shape[0])[:, None], np.fft.fftfreq(shape[1])[None, :]
    c, s = np.cos(angle), np.sin(angle)
    u, v = c * kx + s * ky, -s * kx + c * ky
    f = np.exp(-((u * sx) ** 2 + (v * sy) ** 2) * 2 * np.pi ** 2)
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal(shape)) * f))
    return n / n.std()


def fibres(n, L0, L1, blur=.7):
    h = np.zeros((S, S))
    for _ in range(n):
        x, y, a, L = rng.random() * S, rng.random() * S, rng.random() * np.pi, L0 + rng.random() * (L1 - L0)
        bend, sign = (rng.random() - .5) * .08, 1 if rng.random() < .5 else -1
        t = np.linspace(0, 1, int(L * 2))
        h[(y + np.sin(a + bend * t * L) * t * L).astype(int) % S, (x + np.cos(a + bend * t * L) * t * L).astype(int) % S] += sign
    h = ndimage.gaussian_filter(h, blur, mode='wrap')
    return h / h.std()


# ---- papers: (height, mottle, strength)
def hot():        # hot-press: almost smooth, the faintest fibres
    return fibres(6000, 3, 12, .6) * .5 + band(2) * .3, band(50), .03

def cold():       # cold-press watercolour paper: soft rounded pebbles
    b = band(5); return np.tanh(b * 1.2) + band(14) * .4 + fibres(3000, 3, 10) * .2, band(40), .05

def rough():      # rough watercolour paper: bigger, deeper pebbles
    b = band(9); return np.tanh(b * 1.5) + band(22) * .5, band(45), .07

def laid():       # laid paper: fine ribs from the mould's wires, a chain line every so often
    y = np.arange(S)[:, None] * np.ones((1, S)); x = np.ones((S, 1)) * np.arange(S)[None, :]
    ribs = np.sin(y / S * 2 * np.pi * 96 + band(30) * .4)
    chain = np.exp(-(((x % 64) - 32) / 2.5) ** 2) * 1.5
    return ribs * .6 + chain + fibres(3000, 3, 10) * .3, band(40), .04

def rag():        # handmade cotton rag: cloudy formation, longer soft fibres
    return band(26) * .7 + fibres(4000, 8, 30, 1) * .5 + band(3) * .2, band(30), .05

def felt():       # pastel paper (Mi-Teintes style): a small even honeycomb of dimples
    y, x = np.mgrid[0:S, 0:S].astype(float); w = band(40) * 3
    cell = np.abs(np.sin((x + w) / S * 2 * np.pi * 64)) * np.abs(np.sin((y + .5 * x + w) / S * 2 * np.pi * 64))
    return cell + band(2) * .3, band(40), .045

def kraft():      # kraft card: long brown fibres and dark flecks
    flecks = (band(2) > 2.6).astype(float)
    return fibres(7000, 10, 40, .8) * .7 + band(20) * .4, band(30) * .6 - ndimage.gaussian_filter(flecks, 1, mode='wrap') * 6, .05

# ---- paints: (height, mottle, strength)
def gouache():    # flat opaque paint: barely any relief, gentle patches of colour
    return band(4) * .15 + band(30) * .1, band(35) + band(10) * .3, .03

def wash():       # watercolour: pigment granulates into the grain and blooms; no relief of its own
    return band(2) * .05, band(2) * .7 + band(45) * 1.0 + np.tanh(band(18) * 2) * .5, .01

def acrylic():    # brushed acrylic: soft bristle ridges in patches, much fainter than before
    streaks = band(60, 1.6, .05) + .5 * band(25, 1.2, -.08)
    patch = ndimage.gaussian_filter((band(30, 18, .1) > .3).astype(float), 3, mode='wrap')
    return streaks * patch * .6, band(50, 35, .05), .05

def sponge():     # dabbed with a sponge: little craters and blobs
    d = band(4); return np.clip(d - .8, 0, None) * 1.5 - np.clip(-d - 1.2, 0, None), band(25) + band(5) * .4, .05

PAPERS = dict(hot=hot, cold=cold, rough=rough, laid=laid, rag=rag, felt=felt, kraft=kraft)
PAINTS = dict(gouache=gouache, wash=wash, acrylic=acrylic, sponge=sponge)


def save(name, h, m, strength):
    dx = ndimage.sobel(h, 1, mode='wrap'); dy = ndimage.sobel(h, 0, mode='wrap')
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    a = np.clip(128 + m / max(1e-6, np.abs(m).max()) * 127, 0, 255)
    Image.fromarray(np.dstack([(n * .5 + .5) * 255, a]).astype(np.uint8), 'RGBA').save(OUT + name + '.png', optimize=True)


def norm(h): return h / max(1e-6, np.abs(h).max())


def wood():
    """long dark-oak boards running along x, four to a 2048x512 tile: rings warped by slow noise, fine pores,
    the odd ray fleck, a thin dark joint; colour, bump and roughness"""
    W, H, B = 2048, 512, 4
    col = np.zeros((H, W, 3)); bump = np.zeros((H, W)); rough = np.zeros((H, W))
    dark, mid, light = np.array([46, 31, 20]), np.array([78, 56, 38]), np.array([104, 78, 54])
    for b in range(B):
        h = H // B; y = np.arange(h)[:, None] / h; x = np.arange(W)[None, :] / W
        warp = band(300, 25, 0, (h, W)) * .35 + band(80, 8, 0, (h, W)) * .08
        rings = (y * (3 + rng.random() * 3) + warp + rng.random()) % 1
        ring = np.where(rings < .7, rings / .7, (1 - rings) / .3) ** 1.5          # early wood light, late wood dark and narrow
        pores = band(120, .7, 0, (h, W)); pores = np.clip(pores - 1, 0, None)      # long thin dark streaks
        fleck = np.clip(band(10, 2, 0, (h, W)) - 2.4, 0, None)                      # oak's ray flecks, shiny
        tone = .55 + ring * .35 - pores * .25 + band(400, 60, 0, (h, W)) * .06 + (rng.random() - .5) * .12
        c = np.where(tone[..., None] < .5, dark + (mid - dark) * (tone[..., None] / .5), mid + (light - mid) * ((tone[..., None] - .5) / .5))
        c = c + fleck[..., None] * 12
        e = np.exp(-((np.arange(h)[:, None] - 0) / 1.3) ** 2) + np.exp(-((np.arange(h)[:, None] - (h - 1)) / 1.3) ** 2)   # the joints
        c = c * (1 - .55 * e)[..., None]
        col[b * h:(b + 1) * h] = c
        bump[b * h:(b + 1) * h] = ring * .4 - pores * .6 - e * 2
        rough[b * h:(b + 1) * h] = .7 + pores * .1 - fleck * .3
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(OUT + 'wood.jpg', quality=88)
    Image.fromarray(np.clip(128 + norm(bump) * 120, 0, 255).astype(np.uint8)).save(OUT + 'wood_bump.jpg', quality=90)
    Image.fromarray(np.clip(rough * 255, 0, 255).astype(np.uint8)).save(OUT + 'wood_rough.jpg', quality=90)


def oak():
    """light oak for the wooden people and cars (Kyle, 2026-12-14: "normal looking light wood ... more like oak", from his
    photo of flat-sawn oak): honey colour, cathedral rings (arches along the grain), dark pore streaks, faint ray flecks.
    One 512 tile, seamless both ways: the rings are an integer count of a field that grows by exactly 1 down the tile"""
    y = np.arange(S)[:, None] / S; x = np.arange(S)[None, :] / S
    f = y + .12 * ((np.cos(2 * np.pi * (x - .3)) + 1) / 2) ** 3 + .05 * ((np.cos(4 * np.pi * (x - .1)) + 1) / 2) ** 4 \
        + band(200, 30, 0) * .02 + band(60, 6, 0) * .004
    r = (f * 12) % 1
    dash = np.clip(band(14, 1.2, 0) * .8 + .5, 0, 1)                         # the ring lines are broken into dashes of pores
    late = np.exp(-((r - .8) / .035) ** 2) * dash + np.exp(-((r - .74) / .06) ** 2) * .35
    pores = np.clip(band(40, .5, 0) - 1.1, 0, None) * .7                      # short open-pore streaks along the grain
    fleck = np.clip(band(6, 1.5, 0) - 2.2, 0, None)
    tone = .6 - late * .42 - pores * .25 + r * .14 + band(300, 80, 0) * .05 + fleck * .06
    lo, hi = np.array([150, 104, 58]), np.array([222, 184, 138])
    col = lo + (hi - lo) * np.clip(tone, 0, 1)[..., None]
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(OUT + 'oak.jpg', quality=88)
    Image.fromarray(np.clip(128 + norm(-late * .3 - pores) * 120, 0, 255).astype(np.uint8)).save(OUT + 'oak_bump.jpg', quality=90)


if __name__ == '__main__':
    import sys
    if 'papers' in sys.argv:
      P = {k: f() for k, f in PAPERS.items()}
      for k, (h, m, s) in P.items(): save(k, norm(h), m, 4 * s)
      for pk in ['hot', 'cold', 'rough', 'rag', 'laid']:            # paper + paint combinations to try
          for ak, f in PAINTS.items():
              h2, m2, s2 = f(); h, m, s = P[pk]
              save(pk + '+' + ak, norm(h) * s + norm(h2) * s2, norm(m) * .4 + norm(m2), 4)
    if 'oak' in sys.argv: oak()
    else: wood()
