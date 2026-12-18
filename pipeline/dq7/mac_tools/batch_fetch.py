"""Fetch all chapter pages + their map pages; write index.json
usage: python3 batch_fetch.py
"""
import os, re, json, subprocess, sys
B = os.path.expanduser('~/GameGuides/dq7')
T = f'{B}/tools'
CH = [(2,60312),(3,60432),(4,60538),(5,60563),(6,60599),(7,60655),(8,60714),(9,60728),(10,61038),
      (11,60818),(12,60926),(13,60626),(14,61019),(15,61072),(16,61055),(17,61097),(18,61229),(19,61242),
      (20,61333),(21,61370),(22,61378),(23,61390),(24,60994),(25,760585),(26,61401),(27,61406),(28,61425),(29,490241)]
def run(*a): return subprocess.run(['python3', f'{T}/g8.py', *a], capture_output=True, text=True).stdout
idx = {}
run('fetch', 'dq7', *[str(i) for _, i in CH])
for n, i in CH:
    run('parse', 'dq7', str(i))
    links = [l.split('\t') for l in run('links', 'dq7', str(i)).strip().split('\n') if '\t' in l]
    maps = [(a, t) for a, t in links if ('マップ' in t or '地図' in t or '謎解き' in t or '行き方' in t)]
    idx[n] = {'id': i, 'maps': maps}
    ids = [a for a, _ in maps]
    if ids:
        run('fetch', 'dq7', *ids); run('parse', 'dq7', *ids)
    print(n, i, len(maps), flush=True)
json.dump(idx, open(f'{B}/parsed/index.json', 'w'), ensure_ascii=False, indent=1)
