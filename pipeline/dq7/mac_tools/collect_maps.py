"""Download candidate map images per chapter; keep big ones (h>=700 after 1100 resize).
Writes parsed/maps_manifest.json {chap: [[hash, alt, w, h, page]]}"""
import os, re, json, subprocess
B = os.path.expanduser('~/GameGuides/dq7')
idx = json.load(open(f'{B}/parsed/index.json'))
PAT = re.compile(r'\[IMG ([0-9a-f]{8}) ([^\]]*)\]')
KEEP = re.compile(r'マップ|階|全体|周辺|（過去）|（現代）|フィールド|外観|内部|屋上|地下|ダンジョン|洞窟|塔|城|村|町|神殿|ほこら|遺跡|山|森|島|谷')
SKIP = re.compile(r'バナー|攻略$|の心$|職業|ランク')
def dims(p):
    r = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', p], capture_output=True, text=True).stdout
    w = re.search(r'pixelWidth: (\d+)', r); h = re.search(r'pixelHeight: (\d+)', r)
    return (int(w.group(1)), int(h.group(1))) if w and h else (0, 0)
man = {}
for n, d in idx.items():
    pages = [(str(d['id']), 'chart')] + [(a, t) for a, t in d['maps']]
    cands = []
    for pid, pt in pages:
        p = f'{B}/parsed/dq7_{pid}.md'
        if not os.path.exists(p): continue
        for h, alt in PAT.findall(open(p, encoding='utf-8').read()):
            if (pid != str(d['id']) or KEEP.search(alt)) and not SKIP.search(alt) and h not in [c[0] for c in cands]:
                cands.append((h, alt, pid))
    hs = [c[0] for c in cands]
    for k in range(0, len(hs), 30):
        subprocess.run(['python3', f'{B}/tools/get_imgs.py', *hs[k:k+30]], capture_output=True)
    out = []
    for h, alt, pid in cands:
        w, hh = dims(f'{B}/img/{h}.jpg')
        if hh >= 700: out.append([h, alt, w, hh, pid])
    man[n] = out
    print(n, len(cands), len(out), flush=True)
json.dump(man, open(f'{B}/parsed/maps_manifest.json', 'w'), ensure_ascii=False, indent=0)
