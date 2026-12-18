"""For each chapter, fetch linked pages with id>=480000, keep those whose <title> has マップ or 謎解き.
Writes parsed/index.json {chap: {id, title, maps:[[id,title]]}}"""
import os, re, json, subprocess
B = os.path.expanduser('~/GameGuides/dq7'); T = f'{B}/tools'
CH = [(1,60285),(2,60312),(3,60432),(4,60538),(5,60563),(6,60599),(7,60655),(8,60714),(9,60728),(10,61038),
      (11,60818),(12,60926),(13,60626),(14,61019),(15,61072),(16,61055),(17,61097),(18,61229),(19,61242),
      (20,61333),(21,61370),(22,61378),(23,61390),(24,60994),(25,760585),(26,61401),(27,61406),(28,61425),(29,490241)]
CHIDS = {i for _, i in CH} | {57650}
def run(*a): return subprocess.run(['python3', f'{T}/g8.py', *a], capture_output=True, text=True).stdout
def title(i):
    p = f'{B}/raw/dq7_{i}.html'
    if not os.path.exists(p): return ''
    m = re.search(r'<title>(.*?)</title>', open(p, encoding='utf-8', errors='ignore').read(), re.S)
    return m.group(1).strip() if m else ''
idx = {}; seen = set()
for n, i in CH:
    links = [l.split('\t') for l in run('links', 'dq7', str(i)).strip().split('\n') if '\t' in l]
    cand = [a for a, t in links if int(a) >= 480000 and int(a) not in CHIDS]
    new = [a for a in cand if a not in seen]
    if new: run('fetch', 'dq7', *new)
    seen |= set(cand)
    maps = []
    for a in cand:
        t = title(a)
        if 'マップ' in t or '謎解き' in t or '行き方' in t:
            maps.append([a, re.sub(r'【.*?】|｜.*', '', t).strip()])
    if maps: run('parse', 'dq7', *[a for a, _ in maps])
    idx[n] = {'id': i, 'title': title(i), 'maps': maps}
    print(n, len(cand), len(maps), flush=True)
json.dump(idx, open(f'{B}/parsed/index.json', 'w'), ensure_ascii=False, indent=1)
