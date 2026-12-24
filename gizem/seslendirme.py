"""Metin -> Türkçe seslendirme + kelime zamanları (fonem hizalamalı)."""
import os, re, glob, difflib, unicodedata, hashlib, json, pickle, multiprocessing
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import signal
SR = 48000
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ses = _asr = None

def tr_kucuk(s): return s.replace('I', 'ı').replace('İ', 'i').lower()
def sade(s): return re.sub(r'[^\wçğıöşü]', '', tr_kucuk(s))

def coz(metin):
    """'*vurgu*' ve '[1959|bin dokuz yüz elli dokuz]' işaretlerini çözer.
    Dönen: cümle listesi; her cümle [(ekranda, okunuş, vurgu, noktalama)]"""
    cumleler, c = [], []
    for ham in re.findall(r'\*?\[[^\]]+\]\*?[^\s]*|\S+', metin):
        v = '*' in ham; ham = ham.replace('*', '')
        m = re.match(r'\[([^|\]]+)\|([^\]]+)\](.*)$', ham)
        y, o, n = (m[1], m[2], m[3]) if m else (ham, ham, '')
        if not m:
            k = re.match(r'^(.*?)([.,;:!?…]*)$', ham); y, n = k[1], k[2]; o = y
        c.append((y, o, v, n))
        if re.search(r'[.!?…]$', n): cumleler.append(c); c = []
    if c: cumleler.append(c)
    return cumleler

def _yukle():
    global _ses, _asr
    if _ses is None:
        from piper_tts import PiperVoice
        m = os.environ.get('GIZEM_SES') or sorted(glob.glob(f'{KOK}/modeller/*.onnx'))[0]
        _ses = PiperVoice.load(m, include_alignments=True)
        w = glob.glob(f'{KOK}/modeller/whisper/*encoder.int8.onnx')
        if w:  # telaffuz kalite kontrolü (isteğe bağlı)
            import sherpa_onnx; o = w[0].replace('encoder.int8.onnx', '')
            _asr = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=w[0], decoder=o + 'decoder.int8.onnx', tokens=o + 'tokens.txt', language='tr', num_threads=1 if multiprocessing.parent_process() else 4)
    return _ses

def dinle(a, sr):
    s = _asr.create_stream(); s.set_option('max_tokens_per_second', '14'); s.accept_waveform(16000, signal.resample_poly(a, 16000, sr).astype('f4')); _asr.decode_stream(s); return s.result.text

def cumle(c, hiz, deneme):
    """Önbellekli: metin değişmediyse cümle yeniden seslendirilmez."""
    d = f'{KOK}/cikti/.onbellek'; os.makedirs(d, exist_ok=True)
    f = f'{d}/' + hashlib.sha1(json.dumps([c, hiz, deneme, os.environ.get('GIZEM_SES')], ensure_ascii=False).encode()).hexdigest() + '.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = _cumle(c, hiz, deneme); pickle.dump(r, open(f + f'.{os.getpid()}', 'wb')); os.replace(f + f'.{os.getpid()}', f); return r

def hazirla(metinler, hiz, deneme):
    """Bütün bölümün cümlelerini paralel üretir."""
    L = [c for m in metinler for c in coz(m)]
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1), mp_context=multiprocessing.get_context('spawn')) as p: list(p.map(cumle, L, [hiz] * len(L), [deneme] * len(L)))

def puanla(metin, a):
    """48 kHz kaydı dinleyip metinle benzerliğini ölçer (1 = birebir)."""
    _yukle()
    if not _asr: return 1., ''
    duy = dinle(a, SR); g = sade(duy); C = [w for c in coz(metin) for w in c]
    return max(difflib.SequenceMatcher(None, sade(' '.join(w[i] for w in C)), g).ratio() for i in (0, 1)), duy

def _cumle(c, hiz, deneme):
    from piper_tts import SynthesisConfig
    v = _yukle(); sr = v.config.sample_rate
    metin = ' '.join(o + (n.replace('…', ',') if i < len(c) - 1 else (n or '.')) for i, (_, o, _, n) in enumerate(c))
    en = None
    for d in range(deneme if _asr else 1):
        A, sure = [], []
        for p in v.synthesize(metin, SynthesisConfig(length_scale=hiz, noise_scale=.55 + .05 * (d % 3), noise_w_scale=.6 + .1 * (d % 3)), include_alignments=True):
            A.append(p.audio_float_array); sure += [(x.phoneme, x.num_samples) for x in p.phoneme_alignments]
        a = np.concatenate(A); puan = 1; duy = ''
        if _asr:
            duy = dinle(a, sr); h = sade(' '.join(y for y, *_ in c)); h2 = sade(' '.join(o for _, o, *_ in c)); g = sade(duy)
            puan = max(difflib.SequenceMatcher(None, h, g).ratio(), difflib.SequenceMatcher(None, h2, g).ratio())
        if en is None or puan > en[0]: en = (puan, a, sure, duy)
        if puan > .985: break
    puan, a, sure, duy = en
    # fonem sürelerinden okunuş kelimelerinin sınırları
    t, bas, son, W = 0, None, 0, []
    for f, n in sure:
        harf = f not in (' ', '_', '^', '$') and unicodedata.category(f[0])[0] != 'P'
        if f == ' ':
            if bas is not None: W.append((bas, son)); bas = None
        elif harf:
            if bas is None: bas = t
            son = t + n
        t += n
    if bas is not None: W.append((bas, son))
    say = [len(o.split()) for _, o, *_ in c]
    if len(W) != sum(say):  # espeak kelime birleştirdiyse harf sayısına göre dağıt
        T = (W[0][0], W[-1][1]); ag = np.array([len(x) + 1 for _, o, *_ in c for x in o.split()], float); k = T[0] + np.r_[0, np.cumsum(ag)] / ag.sum() * (T[1] - T[0]); W = list(zip(k[:-1], k[1:]))
    out, i = [], 0
    for (y, o, vu, n), k in zip(c, say):
        out.append(dict(y=y, b=W[i][0] / sr, s=W[i + k - 1][1] / sr, v=vu, n=n)); i += k
    return signal.resample_poly(a, SR // 50, sr // 50).astype('f4'), out, puan, duy

def isle(a):
    """Belgesel anlatıcısı tonu: derin gövde, net üst bant, kompresyon, küçük oda."""
    a = signal.sosfilt(signal.butter(2, 70, 'hp', fs=SR, output='sos'), a)
    alt = signal.sosfilt(signal.butter(2, [95, 230], 'bp', fs=SR, output='sos'), a)
    ust = signal.sosfilt(signal.butter(2, [2600, 6500], 'bp', fs=SR, output='sos'), a)
    a = a + .32 * alt + .38 * ust; hava = signal.sosfilt(signal.butter(2, 5000, 'hp', fs=SR, output='sos'), np.tanh(ust * 4)); a = a + .05 * hava
    w = int(.012 * SR); e = np.sqrt(signal.fftconvolve(a ** 2, np.hanning(w) / np.hanning(w).sum(), 'same').clip(1e-9))
    g = np.where(e > .09, (.09 / e) ** .6, 1); g = signal.sosfiltfilt(signal.butter(1, 18, fs=SR, output='sos'), g); a = a * g
    r = np.random.default_rng(1); n = int(.55 * SR); ir = r.normal(size=(2, n)) * np.exp(-np.arange(n) / SR * 11); ir[:, :int(.012 * SR)] = 0; ir = signal.sosfilt(signal.butter(2, [300, 5200], 'bp', fs=SR, output='sos'), ir); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    y = np.stack([a + .085 * signal.fftconvolve(a, k)[:len(a)] for k in ir]); return np.tanh(y / np.abs(y).max() * 1.15) * .82

def seslendir(metin, hiz=1.06, deneme=5, ara=.2):
    P, K, t, rapor = [], [], 0., []
    C = coz(metin)
    for i, c in enumerate(C):
        a, w, puan, duy = cumle(c, hiz, deneme); rapor.append((round(puan, 3), ' '.join(x[0] for x in c), duy))
        for x in w: K.append({**x, 'b': x['b'] + t, 's': x['s'] + t})
        P.append(a); t += len(a) / SR
        if i < len(C) - 1: P.append(np.zeros(int(ara * SR), 'f4')); t += int(ara * SR) / SR
    return np.concatenate(P), K, rapor
