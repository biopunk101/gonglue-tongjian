import sys,re
for pid in sys.argv[1:]:
    t=open(f'data/parsed/dq7_{pid}.md',encoding='utf-8').read()
    for m in re.finditer(r'\n###? ([^\n]*ショップ[^\n]*)\n(.*?)(?=\n#|\Z)',t,re.S):
        rows=re.findall(r'\| (?:どうぐ|そうび|ぶき|ぼうぐ)? ?([^|]+?) \| (\d+G) \|',m.group(2))
        if rows: print(pid,m.group(1)[:30],'；'.join(f'{a} {b}' for a,b in rows))
