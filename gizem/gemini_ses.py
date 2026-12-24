"""Gemini TTS + kelime hizalama. Anahtar: ağ vekili x-goog-api-key başlığını ekler; başka makinede GEMINI_API_KEY ortam değişkeni kullanılır."""
import base64, hashlib, io, json, os, pathlib, time, urllib.error, urllib.request, wave
import numpy as np
from scipy import signal
from . import seslendirme as sl
KOK = pathlib.Path(__file__).resolve().parent.parent; SR = 48000; HOP = .02
def ayar(): return json.loads((KOK / 'ayarlar.json').read_text())
def okunus(metin): return ' '.join(o + n for c in sl.coz(metin) for _, o, _, n in c)

def uret(metin, ses, deneme=0):
    """Tek istek -> 48 kHz mono. Aynı istek önbellekten döner, kota harcamaz."""
    a = ayar(); g = {'contents': [{'parts': [{'text': metin, 'speechMetadata': {'style': a['gemini_ton']}}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': ses}}}}}
    d = KOK / 'cikti/.onbellek'; d.mkdir(parents=True, exist_ok=True); f = d / ('g' + hashlib.sha1(json.dumps([a['gemini_model'], g, deneme]).encode()).hexdigest() + '.wav')
    if not f.exists():
        h = {'Content-Type': 'application/json'}
        if os.environ.get('GEMINI_API_KEY'): h['x-goog-api-key'] = os.environ['GEMINI_API_KEY']
        for i in range(4):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{a['gemini_model']}:generateContent", json.dumps(g).encode(), h), timeout=300)); break
            except urllib.error.HTTPError as e:
                m = e.read().decode()[:600]
                if e.code not in (429, 500, 503) or i == 3: raise RuntimeError(f'Gemini TTS {e.code}: {m}') from None
                time.sleep(8 * 2 ** i)
        p = [x['inlineData'] for x in r['candidates'][0].get('content', {}).get('parts', []) if 'inlineData' in x]
        if not p: raise RuntimeError(f"Gemini ses döndürmedi: {r['candidates'][0].get('finishReason')}")
        f.write_bytes(b''.join(base64.b64decode(x['data']) for x in p))
    with wave.open(io.BytesIO(f.read_bytes())) as w:
        sr, k = w.getframerate(), w.getnchannels(); assert w.getsampwidth() == 2; x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, k).mean(1) / 32768
    q = np.gcd(SR, sr); return signal.resample_poly(x, SR // q, sr // q).astype('f4')

def _oz(x):
    n, h = 1536, int(HOP * SR); x = np.pad(x, (n // 2, n)); F = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n); P = np.abs(np.fft.rfft(F)) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    m = 700 * (10 ** (np.linspace(2595 * np.log10(1 + 90 / 700), 2595 * np.log10(1 + 7600 / 700), 34) / 2595) - 1); B = np.array([np.interp(f, m[i:i + 3], [0, 1, 0], 0, 0) for i in range(32)]); L = np.log(P @ B.T + 1e-7)
    from scipy.fft import dct
    C = dct(L, norm='ortho')[:, :14]; E = 10 * np.log10(P.sum(1) + 1e-9); ses = E > np.percentile(E, 95) - 32; C = (C - C[ses].mean(0)) / (C[ses].std(0) + 1e-6); C[:, 0] *= 2.2; return np.clip(C, -4, 4), E

def hizala(ref, hed):
    """DTW: ref (zamanları bilinen Piper kaydı) saniyesi -> hed (Gemini) saniyesi"""
    A, _ = _oz(ref); B, _ = _oz(hed); n, m = len(A), len(B); D = np.sqrt(np.maximum(0, (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None] - 2 * A @ B.T)).astype('f4'); K = np.full((n + 1, m + 1), np.inf, 'f4'); K[0, 0] = 0; Y = np.zeros((n + 1, m + 1), 'i1')
    for s in range(2, n + m + 1):  # çapraz çapraz, vektörel
        i = np.arange(max(1, s - m), min(n, s - 1) + 1); j = s - i; d = D[i - 1, j - 1]; c = np.stack([K[i - 1, j - 1] + d * 1.0, K[i - 1, j] + d * .8 + .25, K[i, j - 1] + d * .8 + .25]); k = c.argmin(0); K[i, j] = c[k, np.arange(len(i))]; Y[i, j] = k
    i, j, P = n, m, []
    while i > 0 and j > 0:
        P.append((i - 1, j - 1)); k = Y[i, j]; i -= k != 2; j -= k != 1
    P = np.array(P[::-1]); u = np.unique(P[:, 0]); o = np.array([P[P[:, 0] == q, 1].mean() for q in u]); return lambda t: float(np.interp(t / HOP, u, o) * HOP)

def bolum(metinler, ses=None, deneme=3):
    """Bütün bölüm tek istekte okunur (ton tutarlı kalır), sonra sahnelere bölünür. -> [(ses, kelimeler)], rapor"""
    ses = ses or ayar()['gemini_ses']
    if not ses: raise SystemExit("Ses seçilmedi: ayarlar.json içindeki 'gemini_ses' alanını doldur.")
    R, KW, t = [], [], 0.
    for x in metinler: a, W, _ = sl.seslendir(x, 1.04, 1); R += [a, np.zeros(int(.35 * SR), 'f4')]; KW.append([{**w, 'b': w['b'] + t, 's': w['s'] + t} for w in W]); t += len(a) / SR + .35
    ref = np.concatenate(R); en = None
    for d in range(deneme):
        y = uret('\n'.join(okunus(x) for x in metinler), ses, d); y = y / np.abs(y).max() * .9; h = hizala(ref, y); Z = [[{**w, 'b': h(w['b']), 's': h(w['s'])} for w in W] for W in KW]; _, E = _oz(y); S = [0.]
        for p, q in zip(Z, Z[1:]): i, j = int((p[-1]['b'] + p[-1]['s']) / 2 / HOP), int((q[0]['b'] + q[0]['s']) / 2 / HOP) + 1; S.append((i + int(np.argmin(np.convolve(E, np.ones(5) / 5, 'same')[i:j]))) * HOP)
        S.append(len(y) / SR); esik = np.percentile(E, 95) - 38; out, rap = [], []
        for x, W, a, b in zip(metinler, Z, S, S[1:]):
            k = np.flatnonzero(E[int(a / HOP):int(b / HOP)] > esik); a2 = max(a, a + k[0] * HOP - .04); b2 = min(b, a + k[-1] * HOP + .12); p = y[int(a2 * SR):int(b2 * SR)].copy(); f = 480; p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
            W = [{**w, 'b': max(0., w['b'] - a2), 's': min(b2 - a2, w['s'] - a2)} for w in W]; W[0]['b'] = .04; W[-1]['s'] = b2 - a2 - .08; out.append((p, W)); puan, duy = sl.puanla(x, p); rap.append((round(puan, 3), ' '.join(w['y'] for w in W), duy))
        t = min(r[0] for r in rap)
        if en is None or t > en[0]: en = (t, out, rap)
        if t >= .9: break
    return en[1], en[2]
