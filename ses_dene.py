#!/usr/bin/env python3
"""Ses seçimi: python3 ses_dene.py bolumler/dyatlov.json Charon Algieba Gacrux  → ilk iki sahne, her sesle bir mp3 (render yok)"""
import json, subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
from gizem import gemini_ses as g, seslendirme as sl
if __name__ == '__main__':
    Q = json.loads(pathlib.Path(sys.argv[1]).read_text())['sahneler'][:2]; M = [s['metin'] for s in Q]; t = [g.okunus(m) for m in M]; N = [s.get('ton', '') for s in Q]; D = pathlib.Path('cikti/ses-ornekleri'); D.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as p: S = list(p.map(lambda v: g.uret(t, v, N), sys.argv[2:]))
    for i, (v, a) in enumerate(zip(sys.argv[2:], S), len(list(D.glob('*.mp3'))) + 1):
        y = D / f'{i}-{v}.mp3'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '48000', '-b:a', '192k', str(y)], input=a.tobytes(), check=True)
        print(y, f'{len(a) / 48000:.1f} sn', [round(x, 3) if isinstance(x, float) else x for x in sl.puanla(' '.join(M), a)])
