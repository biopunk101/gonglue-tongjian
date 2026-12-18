"""Condense a parsed Game8 chart page: python3 digest.py <game> <id> ...  -> parsed/<game>_<id>.dig.md"""
import sys, re, os
B = os.path.expanduser('~/GameGuides/dq7/parsed')
game, *ids = sys.argv[1:]
for i in ids:
    t = open(f'{B}/{game}_{i}.md', encoding='utf-8').read()
    t = re.split(r'\n## [^\n]*過去作', t)[0]
    t = re.sub(r'\[IMG ([0-9a-f]{8}) [^\]]*\]', r'[\1]', t)
    out = []
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    skip = re.compile(r'アイコンの説明|オレンジ通常|緑 最後の鍵|▼アイコン|^▶|^- *$|^目次|前後のストーリー|チャートの攻略|^\| ◀|^\| -? *\|? *チャート')
    prev_step = False
    for l in lines:
        if skip.search(l): continue
        if l.startswith('### STEP'):
            out.append(l); prev_step = 2; continue
        if l.startswith('#'):
            out.append(l); prev_step = 0; continue
        if l.startswith('|'):
            l = re.sub(r'\s*拡大', '', l)
            out.append(l); continue
        if re.fullmatch(r'\[[0-9a-f]{8}\]', l):
            out.append(l); continue
        if prev_step:
            # keep title line and first sentence of prose
            s = re.split(r'(?<=。)', l)
            out.append(s[0][:160] if prev_step == 1 else l[:80])
            prev_step -= 1
    open(f'{B}/{game}_{i}.dig.md', 'w').write('\n'.join(out))
    print(i, len('\n'.join(out)))
