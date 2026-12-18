import re, sys, glob, json, os, html
out = {}
for f in sorted(glob.glob(os.path.expanduser('~/GameGuides/dq7/raw/g8_*.html'))):
    pid = re.search(r'g8_(\d+)', f).group(1)
    t = open(f, encoding='utf-8').read()
    m = re.search(r'<div class="archive-style-wrapper">(.*)', t, re.S)
    body = m.group(1) if m else t
    rows = []
    for tag in re.findall(r'<img[^>]*data-src="https://img\.game8\.jp[^>]*>', body):
        alt = html.unescape((re.search(r'alt="([^"]*)"', tag) or [None, ''])[1])
        src = re.search(r'data-src="([^"]+)"', tag).group(1)
        w = re.search(r'width="(\d+)"', tag); h = re.search(r'height="(\d+)"', tag)
        pb = re.search(r'\*(\d+)/(\d+)\)', tag)
        w = int(w.group(1)) if w else 0
        if h: ratio = int(h.group(1)) / max(w, 1)
        elif pb: ratio = int(pb.group(1)) / int(pb.group(2))
        else: ratio = 0
        if w < 200: continue
        rows.append((alt, round(ratio, 2), w, src))
    out[pid] = rows
json.dump(out, open(os.path.expanduser('~/GameGuides/dq7/raw/imgs.json'), 'w'), ensure_ascii=False, indent=0)
for pid, rows in out.items():
    print('==', pid, len(rows))
    for alt, r, w, src in rows:
        if abs(r - 0.56) > 0.03:
            print('  ', r, w, alt, src.split('/')[-2][:8])
