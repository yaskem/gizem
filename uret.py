#!/usr/bin/env python3
"""Gizem Fabrikası
  python uret.py bolumler/dyatlov.json     bölümü uçtan uca üret
  python uret.py --siradaki                konular.json'daki sıradaki konuyu yaz + üret
  python uret.py --siradaki --adet 3       arka arkaya 3 video
Seçenekler: --taslak (hızlı, düşük çözünürlük) · --kareler 1.5,8 (yalnız önizleme kareleri) · --isci 4 · --olcek .75"""
import argparse, hashlib, json, os, subprocess, sys, pathlib
KOK = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(KOK))
from gizem import kurgu
def srt(Z, yol):
    f = lambda t: f'{int(t // 3600):02}:{int(t // 60 % 60):02}:{int(t % 60):02},{int(t % 1 * 1000):03}'
    yol.write_text('\n'.join(f"{i}\n{f(max(0, g['b']))} --> {f(g['s'])}\n{' '.join(k['y'] for k in g['k'])}\n" for i, g in enumerate(Z['altyazi'], 1)), encoding='utf-8')
def uret(yol, a):
    ep = json.loads(pathlib.Path(yol).read_text(encoding='utf-8')); D = KOK / 'cikti' / ep['id']; D.mkdir(parents=True, exist_ok=True); zj = D / 'zaman.json'
    imza = json.dumps(ep, sort_keys=True) + hashlib.sha1(b''.join((KOK / 'gizem' / f).read_bytes() for f in ('kurgu.py', 'sentez.py', 'seslendirme.py', 'gemini_ses.py', '../ayarlar.json'))).hexdigest(); im = D / '.imza'
    if not (zj.exists() and (D / 'ses.wav').exists() and im.exists() and im.read_text() == imza):
        print('1/3 seslendirme ve ses tasarımı'); Z, ses, rapor = kurgu.cizelge(ep)
        for p, y, d in rapor: print(f'   {"!" if p < .85 else " "} {p:.2f}  {y}' + (f'   → duyulan: {d}' if p < .93 and d else ''))
        print('   seviyeler (dB):', {k: round(float(v), 1) for k, v in kurgu.miks(Z, ses, str(D / 'ses.wav'), ep).items()}); zj.write_text(json.dumps(Z, ensure_ascii=False)); im.write_text(imza); srt(Z, D / 'altyazi.srt')
        subprocess.run(['rm', '-rf', str(D / 'goruntu.mp4.parcalar')])
    Z = json.loads(zj.read_text()); print(f"   süre {Z['sure']:.1f} sn · {len(Z['sahneler'])} sahne · " + ' '.join(f"{s['bas']:.1f}" for s in Z['sahneler']))
    if a.ses: return
    nd = lambda c, *x: subprocess.run(['node', str(KOK / 'motor/isle.mjs'), str(zj), str(c), '--isci', str(a.isci), '--olcek', str(.4 if a.taslak else a.olcek), *x], check=True)
    if a.kareler: return nd(D / 'kareler', '--kareler', a.kareler)
    print('2/3 3D görüntü'); nd(D / 'goruntu.mp4'); print('3/3 birleştirme'); v = D / f"{ep['id']}.mp4"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(D / 'goruntu.mp4'), '-i', str(D / 'ses.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', str(v)], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(ep.get('kapak_an', 1.5)), '-i', str(v), '-frames:v', '1', '-q:v', '2', str(D / 'kapak.jpg')], check=True)
    (D / 'paylasim.txt').write_text(f"BAŞLIK\n{ep['baslik']}\n\nAÇIKLAMA\n{ep.get('aciklama', '')}\n\n{' '.join('#' + e.lstrip('#') for e in ep.get('etiketler', []))}\n\nKAYNAKLAR\n" + '\n'.join(ep.get('kaynaklar', [])) + '\n', encoding='utf-8')
    subprocess.run(['rm', '-rf', str(D / 'goruntu.mp4.parcalar'), str(D / 'goruntu.mp4')]); print('BİTTİ:', v); return v
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('bolum', nargs='?'); p.add_argument('--siradaki', action='store_true'); p.add_argument('--adet', type=int, default=1); p.add_argument('--taslak', action='store_true'); p.add_argument('--ses', action='store_true', help='yalnız ses'); p.add_argument('--kareler'); p.add_argument('--isci', type=int, default=max(1, min(6, os.cpu_count() or 2))); p.add_argument('--olcek', type=float, default=.75); a = p.parse_args()
    if a.siradaki:
        from gizem import senarist
        for _ in range(a.adet):
            b = senarist.siradaki()
            if not b: print('konular.json içinde bekleyen konu kalmadı'); break
            uret(b, a)
    elif a.bolum: uret(a.bolum, a)
    else: p.print_help()
