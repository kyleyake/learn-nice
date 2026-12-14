"""Surface textures for the paper mock (app/mock/tex/): tileable normal maps with a colour mottle in alpha.
paper: fibres over a cloudy formation; paint: brush-bristle streaks in patches; paperpaint: both.
Run: python3 pipeline/mock_textures.py   (numpy, scipy, Pillow)"""
import numpy as np
from scipy import ndimage
from PIL import Image

S = 512
rng = np.random.default_rng(7)
k = np.fft.fftfreq(S)[:, None], np.fft.fftfreq(S)[None, :]   # (ky, kx)


def band(sx, sy, angle=0.0):
    """tileable noise: white noise filtered by an (anisotropic) gaussian in frequency space; sx, sy in pixels"""
    ky, kx = k
    c, s = np.cos(angle), np.sin(angle)
    u, v = c * kx + s * ky, -s * kx + c * ky
    f = np.exp(-((u * sx) ** 2 + (v * sy) ** 2) * 2 * np.pi ** 2)
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((S, S))) * f))
    return n / n.std()


def fibres(n=9000):
    h = np.zeros((S, S))
    for _ in range(n):
        x, y, a, L = rng.random() * S, rng.random() * S, rng.random() * np.pi, 4 + rng.random() * 22
        bend, sign = (rng.random() - .5) * .08, 1 if rng.random() < .5 else -1
        t = np.linspace(0, 1, int(L * 2))
        xs = (x + np.cos(a + bend * t * L) * t * L).astype(int) % S
        ys = (y + np.sin(a + bend * t * L) * t * L).astype(int) % S
        h[ys, xs] += sign
    h = ndimage.gaussian_filter(h, .7, mode='wrap')
    return h / h.std()


def paper():
    return fibres() * .7 + band(40, 40) * .35 + band(3, 3) * .25, band(60, 60)


def paint():
    streaks = band(60, 1.6, .05) + .5 * band(25, 1.2, -.08)          # bristle ridges along the stroke
    patch = ndimage.gaussian_filter((band(30, 18, .1) > .2).astype(float), 3, mode='wrap')   # where strokes lie
    blobs = band(14, 10, .05) * .4                                     # paint pooled at the ends
    return streaks * (.35 + patch) + blobs, band(50, 35, .05)


def save(name, h, m, strength):
    dx = ndimage.sobel(h, 1, mode='wrap'); dy = ndimage.sobel(h, 0, mode='wrap')
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    a = np.clip(128 + m / np.abs(m).max() * 127, 0, 255)
    img = np.dstack([(n * .5 + .5) * 255, a]).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(f'app/mock/tex/{name}.png', optimize=True)


hp, mp = paper(); ha, ma = paint()
save('paper', hp, mp, .09)
save('paint', ha, ma, .12)
save('paperpaint', hp * .8 + ha, mp * .5 + ma, .1)
