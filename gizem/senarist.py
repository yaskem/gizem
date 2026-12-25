"""Sıradaki konuyu seçer, Claude'a web araştırmalı senaryo yazdırır, doğrular. Konu biterse yenilerini önerir."""
import json, os, re, pathlib, subprocess, datetime
from . import seslendirme as sl, kurgu
KOK = pathlib.Path(__file__).resolve().parent.parent; MODEL = os.environ.get('GIZEM_MODEL', 'claude-opus-5-6')
KONU = KOK / 'konular.json'; _kat = None

def katalog():
    global _kat
    if _kat is None: _kat = json.loads(subprocess.run(['node', str(KOK / 'motor/isle.mjs'), '--katalog'], capture_output=True, text=True, check=True).stdout)
    return _kat

def dogrula(ep):
    """Render'a girmeden önce bütün hataları listeler."""
    from . import sentez as se
    H = []; k = katalog(); kelime = 0
    for a in ('id', 'baslik', 'aciklama', 'etiketler', 'kaynaklar', 'sahneler'):
        if not ep.get(a): H.append(f'eksik alan: {a}')
    if not re.fullmatch(r'[a-z0-9-]+', str(ep.get('id', ''))): H.append('id yalnız a-z 0-9 - içerebilir')
    if len(ep.get('kaynaklar') or []) < 2: H.append('en az 2 kaynak gerekli')
    for i, s in enumerate(ep.get('sahneler') or []):
        try:
            W, t = [], 0.
            for c in sl.coz(s['metin']):
                for y, o, v, n in c: W.append(dict(y=y, b=t, s=t + .4, v=v, n=n)); t += .45; kelime += len(o.split())
            c = kurgu._coz(s, W, 0); o = c['ortam']; N = c.get('nesneler', []); ks = c.get('kamera', []); ks = ks if isinstance(ks, list) else [ks]
            def var(d, L, ad):
                if d not in L: H.append(f'sahne {i}: bilinmeyen {ad} "{d}"')
            var(o.get('tip', 'kar_dagi'), k['ORTAMLAR'], 'ortam'); var(o.get('zaman', 'gece'), k['ZAMANLAR'], 'zaman'); var(c.get('gecis', 'kes'), list(kurgu.GECIS_SES), 'geçiş')
            for n in N: var(n.get('tip'), k['NESNELER'], 'nesne')
            for q in ks:
                var(q.get('tip', 'yaklas'), k['KAMERALAR'], 'kamera')
                if isinstance(q.get('hedef'), int) and q['hedef'] >= max(1, len(N)): H.append(f'sahne {i}: kamera hedefi {q["hedef"]} yok')
            if any('an' not in q for q in ks[1:]): H.append(f'sahne {i}: 2. ve sonraki kameralara "kelime" gerekli')
            if [q.get('an', 0) for q in ks] != sorted(q.get('an', 0) for q in ks): H.append(f'sahne {i}: kameralar anlatım sırasında olmalı')
            for g in c.get('grafik', []): var(g.get('tip'), k['GRAFIKLER'], 'grafik')
            for x in c.get('sfx', []): var(x.get('tip'), list(se.TEK) + list(se.SUREKLI), 'sfx')
            kurgu.olaylar(dict(sahneler=[{**c, 'bas': 0, 'son': t}]))
        except (ValueError, KeyError, TypeError, AttributeError) as e: H.append(f'sahne {i}: {type(e).__name__} {e}')
    if not 110 <= kelime <= 165: H.append(f'anlatım {kelime} kelime; 115-140 olmalı')
    return H

def _sor(sistem, mesajlar, ara=8):
    import anthropic
    c = anthropic.Anthropic(); M = list(mesajlar)
    for _ in range(6):
        with c.beta.messages.stream(model=MODEL, max_tokens=64000, system=[{'type': 'text', 'text': sistem, 'cache_control': {'type': 'ephemeral'}}], thinking={'type': 'adaptive'}, output_config={'effort': 'high'}, betas=['server-side-fallback-2026-07-01'], fallbacks='default', tools=[{'type': 'web_search_20260318', 'name': 'web_search', 'max_uses': ara}], messages=M) as s: r = s.get_final_message()
        M.append({'role': 'assistant', 'content': r.content})
        if r.stop_reason != 'pause_turn': break
    if r.stop_reason != 'end_turn': raise RuntimeError(f'Claude yanıtı tamamlanmadı: {r.stop_reason}')
    return ''.join(b.text for b in r.content if b.type == 'text'), M

def _json(t):
    m = re.findall(r'```json\s*(.*?)```', t, re.S); return json.loads(m[-1] if m else t[min(i for i in (t.find('{'), t.find('[')) if i >= 0):])

def yaz(konu):
    sistem = ('Türkçe gizem kanalı için dikey kısa video senaristi, yönetmeni ve doğrulukçususun. Hedef: ilk 2 saniyede durduran kanca, her 6-8 saniyede yeni bir şaşırtıcı bilgi, sonda yorum yazdıran soru. '
              'Önce web_search ile olguları en az iki bağımsız kaynaktan doğrula; çelişen ya da efsaneleşmiş ayrıntıları kullanma. Sonra yalnızca aşağıdaki kataloğa uyan TEK bir ```json bloğu döndür. Örneğin yapısını değil düzeyini taklit et: ortamları, kameraları ve geçişleri konuya göre çeşitlendir.\n\n'
              + (KOK / 'KATALOG.md').read_text() + '\n\nMotorun desteklediği değerler: ' + json.dumps(katalog(), ensure_ascii=False) + '\n\nÖRNEK BÖLÜM:\n' + (KOK / 'bolumler/dyatlov.json').read_text())
    M = [{'role': 'user', 'content': f'Konu: {konu}\nAraştır ve bölüm JSON\'unu yaz.'}]
    for d in range(4):
        t, M = _sor(sistem, M)
        try: ep = _json(t); H = dogrula(ep)
        except (ValueError, json.JSONDecodeError) as e: H = [f'JSON okunamadı: {e}']
        if not H: return ep
        print(f'   senaryo düzeltiliyor ({len(H)} sorun):', '; '.join(H[:3])); M.append({'role': 'user', 'content': 'Şu sorunları düzelt ve JSON\'un tamamını yeniden ver:\n- ' + '\n- '.join(H)})
    raise RuntimeError(f'"{konu}" için geçerli senaryo üretilemedi: {H}')

def konu_oner(K, n=20):
    t, _ = _sor('Türkçe gizem kısa-video kanalının konu editörüsün.', [{'role': 'user', 'content': f'Belgelenmiş, gerçek, merak uyandıran {n} yeni gizemli olay öner; en az beşi Türkiye\'den. Yaşayan özel kişileri hedef alan konu olmasın. Şunları tekrarlama: {[k["konu"] for k in K]}. Yalnız ```json içinde metin dizisi döndür.'}], 5)
    return [dict(konu=str(x), durum='bekliyor') for x in _json(t)]

def siradaki():
    K = json.loads(KONU.read_text()); b = [k for k in K if k['durum'] == 'bekliyor']
    if len(b) < 3: K += konu_oner(K); KONU.write_text(json.dumps(K, ensure_ascii=False, indent=1)); b = [k for k in K if k['durum'] == 'bekliyor']
    if not b: return None
    k = b[0]; print('KONU:', k['konu']); h = [p for p in (KOK / 'bolumler').glob('*.json') if p.stem == k.get('id')]
    if h: y = h[0]  # senaryosu önceden yazılmış
    else:
        ep = yaz(k['konu']); y = KOK / 'bolumler' / f"{ep['id']}.json"
        if y.exists(): ep['id'] += '-2'; y = y.with_name(ep['id'] + '.json')
        y.write_text(json.dumps(ep, ensure_ascii=False, indent=1)); k['id'] = ep['id']
    k.update(durum='yazildi', tarih=str(datetime.date.today())); KONU.write_text(json.dumps(K, ensure_ascii=False, indent=1)); return y
