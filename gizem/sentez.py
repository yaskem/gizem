"""Tüm efekt ve müzik kodla sentezlenir; hazır örnek/telifli ses kullanılmaz. Hepsi (2, n) stereo, 48 kHz."""
import numpy as np
from scipy import signal
SR = 48000
_r = np.random.default_rng(1959)
T = lambda s: np.arange(int(s * SR)) / SR
gur = lambda n: _r.normal(size=n)
def sf(x, tip, f, d=2): return signal.sosfilt(signal.butter(d, np.clip(f, 15, SR / 2 - 100) if np.ndim(f) == 0 else f, tip, fs=SR, output='sos'), x)
def zarf(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / r)
def gezen(n, hz, a=0., b=1.):
    k = max(4, int(n / SR * hz) + 3); p = _r.random(k); x = np.linspace(0, k - 1.001, n); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); return a + (b - a) * (p[i] * (1 - f) + p[np.minimum(i + 1, k - 1)] * f)
def st(m, gen=.5, pan=0):
    m = np.asarray(m); d = int(.011 * SR); y = np.roll(m, d); y[:d] = 0; l, r = m + gen * .5 * y, m - gen * .5 * y; return np.stack([l * (1 - max(0, pan)), r * (1 + min(0, pan))])
def suzgec_tara(x, f, q=2.5):
    """Zamanla değişen bant geçiren süzgeç (blok bazlı SVF)"""
    y = np.zeros_like(x); lo = bn = 0.; B = 32; nf = np.interp(np.arange(0, len(x), B), np.arange(len(f)), f)
    import math
    for j, i in enumerate(range(0, len(x), B)):
        g = 2 * math.sin(math.pi * min(nf[j], SR / 6.5) / SR); o = []
        for s in x[i:i + B].tolist(): lo += g * bn; h = s - lo - bn / q; bn += g * h; o.append(bn)
        y[i:i + B] = o
    return y
_ir = {}
def yanki(x, s=2.4, k=.35, parlak=4200):
    if (s, parlak) not in _ir:
        n = int(s * SR); i = np.random.default_rng(3).normal(size=(2, n)) * 10 ** (-3 * np.arange(n) / n); i = signal.sosfilt(signal.butter(2, [140, parlak], 'bp', fs=SR, output='sos'), i); i[:, :600] *= np.linspace(0, 1, 600); _ir[(s, parlak)] = i / np.sqrt((i ** 2).sum(1, keepdims=True))
    i = _ir[(s, parlak)]; y = np.pad(x, ((0, 0), (0, i.shape[1]))); return y + k * np.stack([signal.fftconvolve(x[c], i[c])[:y.shape[1]] if x.shape[1] + i.shape[1] - 1 >= y.shape[1] else np.pad(signal.fftconvolve(x[c], i[c]), (0, 1))[:y.shape[1]] for c in (0, 1)])
def norm(x, p=1.): return x * p / (np.abs(x).max() + 1e-9)

# ---- tek seferlik efektler ----
def alt_vurus(s=2.6):
    t = T(s); f = 34 + 62 * np.exp(-t * 7); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.9); y = np.tanh(2.2 * y) * .8 + sf(gur(len(t)), 'lp', 260) * np.exp(-t * 16) * 2; return yanki(st(norm(y), .15), 2.4, .22)
def darbe():
    t = T(2.2); y = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(42 + 130 * np.exp(-t * 26)) / SR) * np.exp(-t * 4.2)); m = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * (3 + i * .8)) for i, f in enumerate([173, 291, 467, 689, 1123])) * .1; c = sf(gur(len(t)), 'bp', [400, 5200]) * np.exp(-t * 30) * .8; return yanki(st(norm(y * .9 + m + c), .5), 3, .38)
def savrulma(s=.62, ust=5200):
    n = int(s * SR); u = np.linspace(0, 1, n); e = np.where(u < .55, (u / .55) ** 2.4, ((1 - u) / .45).clip(0) ** 1.5); y = suzgec_tara(gur(n), 260 + (ust - 260) * e, 1.5) * e; p = np.linspace(-.85, .85, n); y = norm(sf(y, 'lp', 5200)); return yanki(np.stack([y * np.sqrt((1 - p) / 2), y * np.sqrt((1 + p) / 2)]) * 1.3, 1.2, .2)
def yukselis(s=1.8):
    n = int(s * SR); u = np.linspace(0, 1, n); f = 110 * 2 ** (u * 2.6); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(signal.sawtooth(ph * d) for d in (1, 1.007, 1.498)) * .16 + suzgec_tara(gur(n), 400 + 6500 * u ** 2, 2) * .5; tr = 1 - .55 * (np.sin(2 * np.pi * np.cumsum(5 + 13 * u) / SR) > 0); y = sf(sf(y, 'hp', 160), 'lp', 5500) * u ** 2.3 * signal.lfilter([.02], [1, -.98], tr); k = int(.02 * SR); y[-k:] *= np.linspace(1, 0, k); return st(norm(y), .6)
def yirtma(s=.95):
    n = int(s * SR); hiz = 90 + 190 * np.linspace(0, 1, n) ** .7; ph = np.cumsum(hiz * gezen(n, 30, .6, 1.4)) / SR; tane = np.exp(-(ph % 1) * 5.5); y = sf(gur(n), 'bp', [1100, 9500]) * tane; y += sf(gur(n), 'bp', [350, 1300]) * tane * .6; e = np.minimum(1, np.linspace(0, 14, n)) * np.minimum(1, np.linspace(9, 0, n)) * gezen(n, 14, .55, 1); c = np.zeros(n); q = int(.05 * SR); c[:q] = sf(gur(q), 'hp', 2200) * np.exp(-np.arange(q) / 500); return yanki(st(norm(y * e + c * .8), .7), .7, .14)
def adim_kar():
    n = int(.24 * SR); y = sf(gur(n), 'bp', [500, 5200]) * (.25 + gezen(n, 240) ** 4 * 2.2) * zarf(n, .022, .06); return st(norm(y + sf(gur(n), 'lp', 170) * zarf(n, .008, .035) * 2.2), .4, _r.uniform(-.4, .4))
def kirilma():
    n = int(.8 * SR); y = np.zeros(n)
    for t0, g in ((0, 1), (.035, .7), (.075, .85), (.16, .35)):
        i = int(t0 * SR); m = n - i; t = np.arange(m) / SR; y[i:] += g * (sf(gur(m), 'bp', [900, 5200]) * np.exp(-t * 150) * 1.5 + np.sin(2 * np.pi * _r.uniform(260, 480) * t) * np.exp(-t * 70) * .6)
    return yanki(st(norm(y), .4), 1.6, .32)
def damga():
    t = T(.7); y = np.sin(2 * np.pi * np.cumsum(58 + 150 * np.exp(-t * 48)) / SR) * np.exp(-t * 13) * 1.2 + sf(gur(len(t)), 'bp', [180, 2600]) * np.exp(-t * 42) * 1.3; return yanki(st(norm(np.tanh(2 * y)), .2), .9, .24)
def tus():
    t = T(.09); y = sf(gur(len(t)), 'bp', [1500, 7000]) * np.exp(-t * 130) + .5 * np.sin(2 * np.pi * _r.uniform(180, 260) * t) * np.exp(-t * 75) + .22 * np.sin(2 * np.pi * _r.uniform(2300, 3100) * t) * np.exp(-t * 90); return st(norm(y), .2, _r.uniform(-.25, .25))
def tik():
    t = T(.12); return st(np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 85) + .4 * sf(gur(len(t)), 'hp', 4000) * np.exp(-t * 260), .2)
def pat():
    t = T(.35); return yanki(st(norm(np.sin(2 * np.pi * np.cumsum(120 + 260 * np.exp(-t * 60)) / SR) * np.exp(-t * 20) + .4 * sf(gur(len(t)), 'hp', 2500) * np.exp(-t * 90)), .3), .8, .2)
def parlama():
    t = T(1.8); y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * g for f, d, g in ((880, 3.2, 1), (1318.5, 4, .5), (2637, 6, .25), (3520, 8, .13))); return yanki(st(norm(y), .6), 2.6, .5)
def parazit(s=.32):
    n = int(s * SR); k = np.repeat(_r.random(n // 900 + 1), 900)[:n]; y = np.where(k > .35, np.sign(np.sin(2 * np.pi * (90 + 1900 * k ** 3) * np.arange(n) / SR)) * .35 + gur(n) * .35, 0); y = np.round(y * 6) / 6; return st(norm(sf(y, 'bp', [220, 7500])) * np.linspace(1, .3, n), .9)
def dusus(s=1.5):
    t = T(s); f = 620 * 2 ** (-t * 1.7); y = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 6 * t))) / SR) * zarf(len(t), .03, .55); return yanki(st(norm(y), .7), 2.4, .5)
def gokgurultusu(s=4.5):
    n = int(s * SR); y = sf(gur(n), 'lp', 190, 3) * zarf(n, .05, 1.5) * gezen(n, 7, .25, 1.3); y += sf(gur(n), 'bp', [300, 2600]) * zarf(n, .01, .14) * .3; return yanki(st(norm(y), .8), 3, .4)
def cig(s=5.5):
    n = int(s * SR); u = np.linspace(0, 1, n); e = np.interp(u, [0, .06, .33, .6, 1], [0, .5, 1, .5, 0]); y = np.tanh(sf(gur(n), 'lp', 95, 3) * 9) * .8 + sf(gur(n), 'bp', [150, 900]) * gezen(n, 16, .2, 1) * .8 + sf(gur(n), 'hp', 2400) * .13 * gezen(n, 5, .3, 1); c = int(.5 * SR); y[:c] += sf(gur(c), 'bp', [200, 3800]) * np.exp(-np.arange(c) / SR * 26) * 3; return yanki(st(norm(y * e), .9), 2.4, .3)
def deklansor():
    n = int(.22 * SR); y = np.zeros(n)
    for t0, g in ((0, 1), (.085, .8)): i = int(t0 * SR); m = n - i; y[i:] += g * sf(gur(m), 'bp', [1300, 8500]) * np.exp(-np.arange(m) / SR * 110)
    return yanki(st(norm(y), .3), .6, .14)
def can():
    t = T(4); return yanki(st(norm(sum(np.sin(2 * np.pi * 146.8 * k * t) * np.exp(-t * d) * g for k, d, g in ((.5, .6, .7), (1, .8, 1), (1.19, 1, .6), (1.5, 1.2, .4), (2, 1.5, .5), (2.74, 2.2, .3), (3.76, 3, .2)))), .5), 3.5, .5)
def nefes():
    n = int(1.5 * SR); u = np.linspace(0, 1, n); y = sf(gur(n), 'bp', [700, 3600]); return st(norm(y * (np.exp(-((u - .25) / .12) ** 2) + .8 * np.exp(-((u - .72) / .15) ** 2))), .6)
def ters(s=1.6): y = sf(gur(int(s * SR)), 'hp', 2600) * np.linspace(0, 1, int(s * SR)) ** 3.5; return yanki(st(norm(y), .8), 1, .1)

# ---- sahne boyunca süren sesler ----
def _tane(n, siklik, uret, duzensiz=.1, dog=None):
    y = np.zeros((2, n + SR * 4)); t = .05
    while t * SR < n:
        e = uret(); i = int(t * SR); y[:, i:i + e.shape[1]] += e * _r.uniform(.7, 1); t += _r.exponential(1 / siklik) if dog else 1 / siklik * (1 + _r.uniform(-duzensiz, duzensiz))
    return y[:, :n]
def ruzgar(s, guc=1.):
    n = int(s * SR); y = np.zeros((2, n))
    for c in (0, 1):
        g = gur(n); y[c] = sf(g, 'lp', 420) * 1.1 * gezen(n, .5, .4, 1)
        for f0, f1, k in ((320, 780, .5), (620, 1500, .23)): z = suzgec_tara(g, gezen(n, .55, f0, f1), 9); y[c] += z * k * gezen(n, .7, .1, 1) ** 1.6
    return norm(y) * guc
def firtina(s): y = ruzgar(s); n = y.shape[1]; return norm(y + .3 * np.stack([sf(gur(n), 'bp', [900, 5500]) * gezen(n, 1.6, .15, 1) ** 2 for _ in (0, 1)]))
def dalga(s): n = int(s * SR); return norm(np.stack([(sf(gur(n), 'lp', 520) + .35 * sf(gur(n), 'hp', 1600) * gezen(n, .45, 0, 1) ** 2) * gezen(n, .35, .3, 1) for _ in (0, 1)]))
def yagmur(s): n = int(s * SR); return norm(np.stack([sf(gur(n), 'bp', [900, 9500]) * gezen(n, 1, .7, 1) for _ in (0, 1)]) + .5 * dalga(s)[:, :n])
def orman(s): y = ruzgar(s) * .6; return norm(y)
def ugultu(s): n = int(s * SR); t = np.arange(n) / SR; m = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((55, 55.4, 82.6, 110.3))) * .2; return norm(st(m * gezen(n, .3, .6, 1), .5) + np.stack([sf(gur(n), 'lp', 240) for _ in (0, 1)]) * .5)
def ates(s): n = int(s * SR); return norm(np.stack([sf(gur(n), 'lp', 380) * gezen(n, 6, .4, 1) for _ in (0, 1)])) * .45 + .8 * _tane(n, 13, lambda: st(norm(sf(gur(900), 'bp', [900, 6500]) * np.exp(-np.arange(900) / 130)) * _r.random() ** 2.5, .5, _r.uniform(-.6, .6)), dog=1)
def geiger(s): return _tane(int(s * SR), 19, lambda: st(norm(sf(gur(500), 'bp', [1600, 6500]) * np.exp(-np.arange(500) / 55)), .1, _r.uniform(-.3, .3)), dog=1)
def kosma(s): return _tane(int(s * SR), 8.5, adim_kar, .4)
def yurume(s): return _tane(int(s * SR), 4.2, adim_kar, .35)
def daktilo(s): return _tane(int(s * SR), 13, tus, .35)
def kalp(s):
    def a():
        t = T(.5); f = lambda d, g: np.where(t >= d, np.sin(2 * np.pi * 48 * (t - d) * (1 + .5 * np.exp(-(t - d).clip(0) * 30))) * np.exp(-(t - d).clip(0) * 17) * g, 0); return st(np.tanh(2.4 * (f(0, 1) + f(.21, .7))), .05)
    return _tane(int(s * SR), 1.25, a, .01)
def saat(s): return _tane(int(s * SR), 2, tik, 0)
def motor(s): n = int(s * SR); t = np.arange(n) / SR; return norm(st(sf(signal.sawtooth(2 * np.pi * 62 * t + .8 * np.sin(2 * np.pi * .7 * t)) + signal.sawtooth(2 * np.pi * 63.3 * t), 'lp', 420), .7) + np.stack([sf(gur(n), 'lp', 900) for _ in (0, 1)]) * .5)
def radyo(s): n = int(s * SR); t = np.arange(n) / SR; y = sf(gur(n), 'bp', [600, 3000]) * gezen(n, 3, .2, 1) + .25 * np.sin(2 * np.pi * np.cumsum(gezen(n, 1.2, 500, 1900)) / SR) * (gezen(n, 2) > .55); return norm(st(y, .3))
_n = lambda f: (lambda *a: norm(f(*a)))
TEK = dict(alt_vurus=alt_vurus, darbe=darbe, savrulma=savrulma, yukselis=yukselis, yirtma=yirtma, kirilma=kirilma, damga=damga, tik=tik, pat=pat, parlama=parlama, parazit=parazit, dusus=dusus, gokgurultusu=gokgurultusu, cig=cig, deklansor=deklansor, can=can, nefes=nefes, ters=ters, adim=adim_kar)
SUREKLI = dict(ruzgar=ruzgar, firtina=firtina, dalga=dalga, yagmur=yagmur, orman=orman, ugultu=ugultu, ates=ates, geiger=geiger, kosma=kosma, yurume=yurume, daktilo=daktilo, kalp=kalp, saat=saat, motor=motor, radyo=radyo)
TEK = {k: _n(f) for k, f in TEK.items()}
SUREKLI = {k: _n(f) for k, f in SUREKLI.items()}

# ---- müzik ----
def muzik(sure, gerilim, tohum=0, sus=()):
    """gerilim: [(t, 0..1)] eğrisi. Karanlık dron + akor yatağı + nabız + seyrek piyano."""
    n = int(sure * SR); t = np.arange(n) / SR; g = np.interp(t, *zip(*gerilim)); g = signal.sosfiltfilt(signal.butter(1, .8, fs=SR, output='sos'), g); R = np.random.default_rng(tohum + 7)
    kok = [36.71, 34.65, 38.89, 32.70][tohum % 4]; nota = lambda s: kok * 2 ** (s / 12); y = np.zeros((2, n + SR * 6))
    for c in (0, 1):
        d = sum(signal.sawtooth(2 * np.pi * nota(k) * (1 + (c - .5) * .002 + e) * t + i) * a for i, (k, e, a) in enumerate(((0, 0, .5), (0, .003, .5), (12, -.002, .35), (19, .001, .16)))); k = sf(d, 'lp', 130); p = sf(d, 'lp', 520); y[c, :n] += (k * .9 + p * .28 * g) * gezen(n, .25, .7, 1) * .42
    diz = [[24, 27, 31, 34], [20, 24, 27, 32], [17, 24, 29, 32], [19, 23, 26, 32]]; L = 6.4
    for i in range(int(sure / L) + 1):
        a = int(i * L * SR); m = min(int((L + 2.5) * SR), y.shape[1] - a); u = np.arange(m) / SR; e = np.minimum(1, u / 2.2) * np.clip((L + 2.5 - u) / 2.5, 0, 1)
        for j, s in enumerate(diz[(i + tohum) % 4]):
            for c in (0, 1):
                f = nota(s + 12 * (j == 3)); y[c, a:a + m] += e * .034 * sum(np.sin(2 * np.pi * f * h * (1 + (.0017 * (c * 2 - 1)) * (j % 2 * 2 - 1)) * u + 5 * R.random()) / h ** 1.7 for h in (1, 2, 3, 5)) * (.75 + .25 * np.sin(2 * np.pi * (.17 + .05 * j) * u + c))
    P = np.zeros((2, n + SR * 4)); vur = 60 / 96
    for i in range(int(sure / (L / 4))):
        if R.random() < .62:
            a = int((i * L / 4) * SR); u = T(2.6); ak = diz[(int(i / 4) + tohum) % 4]; f = nota(ak[R.integers(4)] + 24); w = sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * u) * np.exp(-u * (1.5 + h * .9)) / h ** 1.25 for h in range(1, 8)) * np.minimum(1, u / .004); q = R.uniform(-.5, .5); m = min(len(u), P.shape[1] - a); P[:, a:a + m] += np.stack([w * (1 - q), w * (1 + q)])[:, :m] * .055
    P = yanki(P, 3.4, .75)[:, :y.shape[1]]; y[:, :P.shape[1]] += P
    N = np.zeros(y.shape[1]); u = T(.5); da = np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-u * 40)) / SR) * np.exp(-u * 9)); ti = sf(gur(2400), 'hp', 6500) * np.exp(-np.arange(2400) / 420) * .1
    for i in range(int(sure / vur * 2)):
        a = int(i * vur / 2 * SR); G = g[min(a, n - 1)]
        if G > .45 and i % 8 in (0, 3, 6): N[a:a + len(u)] += da * (G - .3) * (1 if i % 8 == 0 else .6)
        if G > .6: N[a:a + 2400] += ti * (G - .3) * (1.4 if i % 2 else .7)
    y += N * .3; m = np.ones(y.shape[1])
    for a, b in sus: m *= 1 - np.interp(np.arange(len(m)) / SR, [a - .06, a, b, b + .5], [0, 1, 1, 0]) * .93
    y = y * m * (.62 + .5 * np.r_[g, np.full(len(m) - n, g[-1])]); y = y[:, :n]; k = int(1.0 * SR); y[:, -k:] *= np.linspace(1, 0, k) ** 1.4; return y
