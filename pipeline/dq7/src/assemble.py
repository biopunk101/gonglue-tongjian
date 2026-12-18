#!/usr/bin/env python3
"""Assemble DQ7 map-oriented book -> ../build/book.md
@@ N 名稱  -> #### marker heading with anchor {#scene-NN}
- ↩ 鑰匙：道具 -> collected into 附錄 A 回訪表, plus back-link
"""
import csv, os, re, glob, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KEYS = [('thief', '盜賊的鑰匙'), ('magic', '魔法的鑰匙'), ('last', '最後的鑰匙'), ('story', '劇情進度')]
KN = {kn: k for k, kn in KEYS}
COLW = {'item': '金', 'event': '紅', 'shop': '藍', 'npc': '綠', 'later': '灰'}
DOT = {'item': '[●]{.dot .gold}', 'event': '[●]{.dot .red}', 'shop': '[●]{.dot .blue}', 'npc': '[●]{.dot .green}', 'later': '[◌]{.dot .grey}'}
types = {(r['scene'], int(r['no'])): r['type'] for r in csv.DictReader(open('markers.csv', encoding='utf-8'))}
rd = lambda p: open(p, encoding='utf-8').read()
lo, hi, vol = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (1, 99, '')
files = [f for f in sorted(glob.glob('c[0-9][0-9].md')) if lo <= int(f[1:3]) <= hi]
body = '\n\n'.join(rd(f) for f in files)
out, scene, sname, cur, errors, seen = [], None, '', None, [], set()
revisit = {k: [] for k, _ in KEYS}
for l in body.split('\n'):
    m = re.match(r'^## (.*?) \{#([\w-]+)\}', l)
    if m: sname, scene = m.group(1), m.group(2)
    m = re.match(r'^@@ (\d+) (.*)$', l)
    if m:
        no, name = int(m.group(1)), m.group(2).strip()
        t = types.get((scene, no))
        if t is None: errors.append(f'no CSV marker {scene} #{no}'); t = 'item'
        cur = (no, name, f'{scene}-{no:02d}'); seen.add((scene, no))
        out.append(f'#### #{no} {COLW[t]}｜{name} {{#{cur[2]}}}')
        continue
    m = re.match(r'^- ↩ (.+?)：(.*)$', l)
    if m:
        k = KN.get(m.group(1))
        if k is None: errors.append(f'unknown key {m.group(1)}'); k = 'story'
        revisit[k].append((sname, cur[0], cur[1], cur[2], m.group(2)))
        out.append(f'- ↩ **{m.group(1)}**：{m.group(2)}　→ [回訪表](#revisit-{k})')
        continue
    out.append(l)
present = set(re.findall(r'\{#([\w-]+)\}', body))
for key in types:
    if key not in seen and key[0] in present: errors.append(f'CSV marker without text {key}')
ap = ['# 附錄 A　回訪表 {#revisit}', '', '拿到鑰匙或劇情推進後，照這張表回去拿。點地點會跳到該標號。', '']
for k, kn in KEYS:
    if not revisit[k]: continue
    ap += [f'## {kn} {{#revisit-{k}}}', '', '| 地點 | 道具 |', '|---|---|']
    ap += [f'| [{s.split("　")[-1]} #{n} {nm}](#{a}) | {it} |' for s, n, nm, a, it in revisit[k]]
    ap.append('')
meta = rd('meta.yaml')
VOLS = [(1, 10, '上集'), (11, 20, '中集'), (21, 99, '下集')]
if vol:
    meta = re.sub(r'subtitle: .*', f'subtitle: {vol}（第 {lo}～{min(hi, 28)} 章）', meta)
    meta = re.sub(r'title: (.*)', lambda m: f'title: {m.group(1)}（{vol}）', meta, count=1)
VER = rd('VERSION').strip() if os.path.exists('VERSION') else ''
if VER:
    meta = re.sub(r'title: (.*)', lambda m: f'title: {m.group(1)} {VER}', meta, count=1)
    meta = meta.replace('lang: zh-TW', f'lang: zh-TW\ndate: "{VER}（{__import__("datetime").date.today().isoformat()}）"')
book = meta + '\n' + rd('intro.md') + '\n\n' + '\n'.join(out) + '\n\n' + '\n'.join(ap) + '\n\n' + rd('conflicts.md') + '\n\n' + rd('sources.md')
os.makedirs('../build', exist_ok=True)
if vol:
    where = {}
    for f in glob.glob('c[0-9][0-9].md'):
        n = int(f[1:3]); vn = next(v for a, b, v in VOLS if a <= n <= b)
        for a in re.findall(r'\{#([\w-]+)\}', rd(f)): where[a] = vn
        for m2 in re.findall(r'^@@ (\d+) ', rd(f), re.M): pass
    for sc, no in types: where.setdefault(f'{sc}-{no:02d}', next((v for a, b, v in VOLS if a <= int(re.match(r'c?(\d*)', sc).group(1) or 1) <= b), '上集'))
    here = set(re.findall(r'\{#([\w-]+)\}', book))
    def fix(m):
        if m.group(2) in here: return m.group(0)
        return f'{m.group(1)}（{where.get(m.group(2), "其他集")}）'
    book = re.sub(r'\[([^\]]+)\]\(#([\w-]+)\)', fix, book)
open(f'../build/book{lo:02d}.md' if vol else '../build/book.md', 'w', encoding='utf-8').write(book)
print('revisit:', {k: len(v) for k, v in revisit.items()})
for e in errors: print('ERROR', e)
sys.exit(1 if errors else 0)
