"""python3 titles.py dq2 ids... -> parsed/dq2_titles.md : STEP titles (+img hash), level lines, boss tables"""
import sys, re, os
B = os.path.expanduser('~/GameGuides/dq7/parsed')
game, *ids = sys.argv[1:]
out = []
for i in ids:
    t = open(f'{B}/{game}_{i}.md', encoding='utf-8').read()
    title = t.splitlines()[0]
    m = re.search(r'の攻略・(チャート\d+|クリア後[^｜【]*)', title) or re.search(r'】(.*?)【', title)
    out.append(f'\n## {i} {title[2:60]}')
    t = re.split(r'\n## [^\n]*過去作', t)[0]
    lines = [l.strip() for l in t.splitlines() if l.strip()]
    k = 0
    while k < len(lines):
        l = lines[k]
        if l.startswith('### STEP'):
            num = l.split()[2] if len(l.split()) > 2 else ''
            ttl = lines[k + 1] if k + 1 < len(lines) else ''
            img = ''
            if k + 2 < len(lines):
                mm = re.search(r'\[IMG ([0-9a-f]{8})', lines[k + 2])
                if mm: img = mm.group(1)
            out.append(f'S{num} {ttl} [{img}]')
            k += 2; continue
        if re.match(r'\| (推奨レベル|クリア時間|攻略目安|HP|\d|経験値)', l) or re.match(r'\| [^|]*(約\d|ゴールド)', l):
            out.append(l)
        elif l.startswith('| ') and ('攻略ポイント' in lines[k - 1] if k else False):
            out.append(l[:300])
        k += 1
open(f'{B}/{game}_titles.md', 'w').write('\n'.join(out))
print(len('\n'.join(out)))
