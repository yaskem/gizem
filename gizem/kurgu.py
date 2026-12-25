"""Bölüm JSON'u -> zaman çizelgesi (kelimelere kilitli) + ses miksi."""
import copy, json, subprocess
import numpy as np
from . import gemini_ses, seslendirme as sl, sentez as se
SR = 48000; FPS = 30

def _bul(ref, W, bas):
    """'kelime' ya da 'kelime#2' -> sahne içi saniye"""
    k, _, i = str(ref).partition('#'); k = sl.sade(k); i = int(i or 1)
    u = [w for w in W if sl.sade(w['y']) == k] or [w for w in W if sl.sade(w['y']).startswith(k)]
    if len(u) < i: raise ValueError(f"'{ref}' kelimesi anlatımda yok: {' '.join(w['y'] for w in W)}")
    return u[i - 1]['b'] - bas

def _coz(o, W, bas):
    if isinstance(o, list): return [_coz(x, W, bas) for x in o]
    if not isinstance(o, dict): return o
    o = {k: _coz(v, W, bas) for k, v in o.items()}; g = o.pop('gecikme', 0)
    if 'kelime' in o: o['an'] = max(0, _bul(o.pop('kelime'), W, bas) + g)
    if 'bitis_kelime' in o: o['bitis'] = _bul(o.pop('bitis_kelime'), W, bas)
    return o

def altyazi_grupla(sahneler):
    G = []
    for s in sahneler:
        g = []
        for w in s['kelimeler']:
            if g and (len(g) >= 3 or sum(len(x['y']) + 1 for x in g) + len(w['y']) > 21): G.append(g); g = []
            g.append(w)
            if w['n']: G.append(g); g = []
        if g: G.append(g)
    out = []
    for i, g in enumerate(G):
        son = g[-1]['s'] + .35
        if i + 1 < len(G): son = min(son, G[i + 1][0]['b'] - .02) if G[i + 1][0]['b'] - g[-1]['s'] < .5 else son
        k = [dict(y=w['y'] + (w['n'] if w['n'] in '?!…' else ''), b=w['b'], s=(g[j + 1]['b'] if j + 1 < len(g) else son), v=w['v']) for j, w in enumerate(g)]
        out.append(dict(b=g[0]['b'] - .04, s=son, k=k))
    return out

def cizelge(ep, hiz=None, deneme=5):
    """Seslendirir ve her sahnenin başlangıç/bitişini belirler."""
    t, S, ses, rapor = 0., [], [], []; hiz = hiz or ep.get('hiz', 1.04); L = [x['metin'] for x in ep['sahneler']]; gem = gemini_ses.ayar()['ses_motoru'] == 'gemini'
    if gem and not gemini_ses.ayar()['gemini_ses']: raise SystemExit("Ses seçilmedi: ayarlar.json içindeki 'gemini_ses' alanını doldur.")
    sl.hazirla(L, 1.04 if gem else hiz, 1 if gem else deneme); G, rapor = gemini_ses.bolum(L, ep.get('ses'), tonlar=[x.get('ton', '') for x in ep['sahneler']], ad=ep['id']) if gem else (None, [])
    for i, s0 in enumerate(ep['sahneler']):
        s = copy.deepcopy(s0); a, W, r = (*G[i], []) if gem else sl.seslendir(s['metin'], hiz, deneme); rapor += r
        on = s.get('on_bosluk', .06 if i == 0 else .14); v0 = t + on; W = [{**w, 'b': w['b'] + v0, 's': w['s'] + v0} for w in W]
        son = v0 + len(a) / SR + s.get('bosluk', .16); son = round(son * FPS) / FPS
        s = _coz(s, W, t); s.update(bas=t, son=son, kelimeler=W); ses.append((v0, a)); S.append(s); t = son
    Z = dict(fps=FPS, sure=t, sahneler=S, altyazi=altyazi_grupla(S)); return Z, ses, rapor

ORTAM_SES = {('kar_dagi', 'firtina'): ('firtina', .30), ('kar_dagi', None): ('ruzgar', .22), ('orman', None): ('orman', .17), ('okyanus', 'firtina'): ('yagmur', .24), ('okyanus', None): ('dalga', .2), ('col', None): ('ruzgar', .2), ('bosluk', None): ('ugultu', .12), ('masa', None): ('ugultu', .1), ('harita', None): ('ugultu', .11)}
GECIS_SES = dict(flas=[('darbe', .5), ('savrulma', .3)], savrul=[('savrulma', .5)], zoom=[('savrulma', .42)], parazit=[('parazit', .3), ('alt_vurus', .4)], karart=[('alt_vurus', .5)], kes=[('pat', .16)])
def olaylar(Z):
    """Görüntüdeki her şeyin sesi: (tip, başlangıç, süre|None, seviye)"""
    E = []
    for i, s in enumerate(Z['sahneler']):
        b, d = s['bas'], s['son'] - s['bas']; o = s['ortam']; tip = o.get('tip', 'kar_dagi'); a = ORTAM_SES.get((tip, o.get('zaman'))) or ORTAM_SES[(tip, None)]; E.append((a[0], b - .25, d + .5, a[1]))
        if i:
            for k, v in GECIS_SES[s.get('gecis', 'kes')]: E.append((k, b - (.33 if k == 'savrulma' else 0), None, v))
        for k in ([s['kamera']] if isinstance(s.get('kamera'), dict) else s.get('kamera', []))[1:]: E.append(('savrulma', b + k['an'] - .3, None, .22))
        for n in s.get('nesneler', []):
            q, an = n['tip'], b + n.get('an', 0); kal = max(.3, s['son'] - an)
            if q == 'cadir' and n.get('yirtik') and 'an' in n: E.append(('yirtma', an - .05, None, .62))
            if q == 'kisiler' and n.get('poz') in ('kos', 'yuru'): E.append(('kosma' if n['poz'] == 'kos' else 'yurume', an, kal, .26 if n['poz'] == 'kos' else .2))
            if q == 'ates' and not n.get('sonuk'): E.append(('ates', an, kal, .3))
            if q == 'kaburga' and 'an' in n: E += [('kirilma', an, None, .55), ('alt_vurus', an, None, .5)]
            if q == 'radyasyon': E += [('geiger', an, kal, .34), ('alt_vurus', an, None, .35)]
            if q == 'cig': E.append(('cig', an, None, .8))
            if q == 'dosya' and n.get('damga'): E.append(('damga', b + n.get('an', .6) - .01, None, .7))
            if q == 'ucak': E.append(('motor', an, kal, .16))
            if q in ('siluet', 'soru'): E.append(('alt_vurus', an, None, .55))
            if q == 'isik_sutunu': E += [('parlama', an + .28 * j, None, .13) for j in range(len(n.get('noktalar', [0])))]
            if q == 'rota': E += [('parlama', b + p.get('an', 0), None, .14) for p in n['noktalar'] if p.get('ad')]
        for g in s.get('grafik', []):
            q, an = g['tip'], b + g.get('an', 0)
            if q == 'sayi': E.append(('darbe', an, None, .3))
            if q == 'baslik': E += [('savrulma', an - .3, None, .2), ('alt_vurus', an, None, .3)]
            if q in ('konum', 'alinti'): E.append(('daktilo', an, min(1.7, len(g['metin'] + g.get('alt', '')) / 25), .2))
            if q == 'damga': E.append(('damga', an + .1, None, .7))
            if q == 'termometre': E.append(('dusus', an, None, .2))
            if q == 'mesafe': E.append(('savrulma', an, None, .2))
            if q == 'etiketler': E += [('pat', b + l.get('an', g.get('an', 0) + j * .35), None, .4) for j, l in enumerate(g['liste'])]
        for x in s.get('sfx', []):
            t0 = b + x.get('an', 0); v = x.get('ses', .5)
            if x['tip'] in se.SUREKLI: E.append((x['tip'], t0, x.get('sure', max(.3, s['son'] - t0)), v))
            elif x['tip'] in ('yukselis', 'ters'): E.append((x['tip'], t0 - (1.8 if x['tip'] == 'yukselis' else 1.6), None, v))  # doruğu 'an'a denk gelir
            else: E.append((x['tip'], t0, None, v))
    return E

def miks(Z, ses, yol, ep):
    n = int(Z['sure'] * SR); K = SR; bos = lambda: np.zeros((2, n + 9 * SR + K))
    vo, fx, amb = np.zeros(n + 9 * SR), bos(), bos()
    for t, a in ses: i = int(t * SR); vo[i:i + len(a)] += a
    vo = sl.isle(vo)
    for tip, t, d, v in olaylar(Z):
        if tip in se.SUREKLI:
            y = se.SUREKLI[tip](d); m = y.shape[1]; f = min(int(.22 * SR), m // 3); e = np.ones(m); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f); hd = amb; y = y * e
        else: y = se.TEK[tip](); hd = fx
        i = int(t * SR) + K; c = max(0, -i); i = max(0, i); y = y[:, c:]; m = min(y.shape[1], hd.shape[1] - i)
        if m > 0: hd[:, i:i + m] += y[:, :m] * v
    fx, amb = fx[:, K:K + n], amb[:, K:K + n]; vo = vo[:, :n]
    ger = [(s['bas'] + .3, s.get('gerilim', .3 + .6 * i / len(Z['sahneler']))) for i, s in enumerate(Z['sahneler'])]
    sus = [(s['bas'] + x['an'], s['bas'] + x['an'] + x.get('sure', .8)) for s in Z['sahneler'] for x in s.get('sessizlik', [])]
    mz = se.muzik(Z['sure'], ger, ep.get('muzik_tohum', sum(map(ord, ep['id']))), sus)
    e = np.abs(vo).max(0); w = int(.09 * SR); e = np.convolve(e, np.ones(w) / w, 'same'); duk = np.clip(e / .11, 0, 1); from scipy import signal; duk = signal.sosfiltfilt(signal.butter(1, 3.5, fs=SR, output='sos'), duk).clip(0, 1)
    vr = 20 * np.log10(np.sqrt((vo ** 2).mean()) + 1e-9); yt = 10 ** ((vr + 15.4) / 20); mz, amb, fx = mz * yt, amb * yt, fx * yt  # yatak, konuşmanın gerçek seviyesine göre
    y = vo * 1.0 + mz * .5 * (1 - .5 * duk) + amb * .8 * (1 - .5 * duk) + fx * .72 * (1 - .28 * duk)
    y = np.tanh(y * .95); y = np.clip(y, -1, 1)
    ham = y.T.astype('<f4').tobytes(); G = ['ffmpeg', '-y', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-']
    o = subprocess.run(G + ['-af', 'loudnorm=print_format=json', '-f', 'null', '-'], input=ham, capture_output=True, check=True).stderr.decode(); kaz = -14 - float(json.loads(o[o.rindex('{'):o.rindex('}') + 1])['input_i'])
    subprocess.run(G + ['-af', f'volume={kaz:.2f}dB,alimiter=limit=0.86:attack=4:release=80:level=false', yol], input=ham, capture_output=True, check=True)
    r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); return dict(ses=r(vo), muzik=r(mz * .5), ortam=r(amb * .8), efekt=r(fx * .72))
