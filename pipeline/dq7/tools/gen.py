"""Generate scene skeletons from auto markers.
usage: gen.py <spec.json>   spec: {"ch":2,"title":"伍德帕納","scenes":[["scene_id","hash","名稱","era"],...]}
writes src/mk/<scene>__<hash>.csv, appends src/markers.csv, prints scene markdown"""
import sys, json, re, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = json.load(open(sys.argv[1]))
G = {}
for l in open(f'{B}/src/glossary.tsv', encoding='utf-8'):
    if '\t' in l: a, b = l.rstrip('\n').split('\t'); G[a] = b
KEY = {'thief': '盜賊的鑰匙', 'magic': '魔法的鑰匙', 'last': '最後的鑰匙'}
def floor(s):
    s = re.sub(r'地下(\d+)階', r'B\1', s); s = re.sub(r'(\d+)階', r'\1F', s)
    for a, b in [('屋上', '屋頂'), ('船内', '船內'), ('洞窟内', '洞窟內'), ('タンス', '衣櫃'), ('ツボ', '罐子'), ('タル', '木桶'),
                 ('宝箱', '寶箱'), ('キラキラ', '閃光點'), ('井戸', '井'), ('引き出し', '抽屜'), ('本棚', '書架'), ('外観', '外觀')]:
        s = s.replace(a, b)
    return s
def tr(lab):
    t = re.sub(r'〈.*?〉', '', lab).replace('§', '').strip().strip('」】［【「•（(')
    m = re.match(r'^([^（(※]+)(.*)$', t)
    base, rest = (m.group(1).strip(), m.group(2)) if m else (t, '')
    g = re.match(r'^(\d+)\s*(G|ゴールド)$', base)
    zh = f'{g.group(1)} 金幣' if g else G.get(base)
    unk = zh is None
    if unk: zh = f'？{base}'
    note = ''
    pm = re.search(r'[（(]([^）)]*)[）)]?', rest)
    if pm: note = floor(pm.group(1))
    return zh, note, unk
out = []; unknown = set(); csv_rows = []
PLACE = re.compile(r'リーフ|廃墟|周辺|の村|の町|採掘場|城|神殿|洞|塔|へ|外|入口|森|島|谷|湖|ほこら|屋敷|集落|アジト|宿|遺跡|地下道|館|跡地|丘|修道院|山道|山|研究所|拠点|休息地|祭壇|宮|パレス|迷宮|ピラミッド|オアシス|ほら穴|家')
for sid, h, name, era in spec['scenes']:
    gp = f'{B}/data/grp_frozen/{h}.tsv' if os.path.exists(f'{B}/data/grp_frozen/{h}.tsv') else f'{B}/data/grp/{h}.tsv'
    rows = [l.rstrip('\n').split('\t') for l in open(gp)]
    def ok1(l):
        zh, note, unk = tr(l); base = zh.lstrip('？')
        if unk and (PLACE.search(l) or len(base) <= 2 or not re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', base)): return False
        return True
    def keep(labs): return any(ok1(l) for l in labs.split(' | '))
    rows = [r for r in rows if keep(r[4])]
    for d in spec.get('drop', {}).get(sid, []): rows = [r for r in rows if r[0] != str(d)]
    for ex in spec.get('extra', {}).get(sid, []): rows.append(['0', str(ex[0]), str(ex[1]), ex[2], ex[3]])
    rows = [[str(i)] + r[1:] for i, r in enumerate(rows, 1)]
    os.makedirs(f'{B}/src/mk', exist_ok=True)
    with open(f'{B}/src/mk/{sid}__{h}.csv', 'w') as f:
        f.write('no,x,y,type\n')
        for no, x, y, t, labs in rows:
            if t == 'later' and spec.get('owned'):
                ks = set(re.findall(r'〈(\w+)〉', labs)); t = 'item' if ks <= set(spec['owned']) | {'item'} else t
            f.write(f"{no},{x},{y},{'facility' if t == 'facility' else t}\n")
            csv_rows.append(f"{sid},{h},{no},{x},{y},{'shop' if t == 'facility' else t}")
    out.append(f'## {name} {{#{sid}}}\n\n### 場景卡\n\n| 項目 | 內容 |\n|---|---|\n| 前往方式 | TODO |\n| 傳送點 | TODO |\n| ★ 本區必拿 | TODO |\n| ⚠ 可錯過 | 沒有 |\n| 隊伍進度 | TODO |\n')
    out.append(f'### 標號地圖\n\n![{re.sub(r"^[0-9]+-[0-9]+　", "", name)}（底圖：Game8；編號：本書）](img/{sid}.jpg)\n\n### 標號說明\n')
    for no, x, y, t, labs in rows:
        items = []; later = []
        labs = ' | '.join(l for l in labs.split(' | ') if ok1(l))
        if not labs: continue
        for lab in labs.split(' | '):
            k = re.search(r'〈(\w+)〉', lab); k = k.group(1) if k else 'item'
            zh, note, unk = tr(lab)
            if unk: unknown.add(zh)
            s = zh + (f'（{note}）' if note else '')
            if k in spec.get('owned', []): s += f'（{KEY[k]}）'; k = 'item'
            (later if k in KEY else items).append((k, s))
        title = '、'.join(dict.fromkeys(re.sub(r'（.*', '', s) for _, s in items + later))[:24]
        if t == 'facility': title = items[0][1] if items else '設施'
        out.append(f'@@ {no} {title}\n')
        for k, s in items:
            if t not in ('facility', 'event'): out.append(f'- {s}')
        for k, s in later: out.append(f'- ↩ {KEY[k]}：{s}')
        out.append('')
    out.append('### 離開前檢查\n\n- ☐ TODO\n')
sids = {sc[0] for sc in spec['scenes']}
old = [l for l in open(f'{B}/src/markers.csv') if l.split(',')[0] not in sids]
open(f'{B}/src/markers.csv', 'w').write(''.join(old) + '\n'.join(csv_rows) + '\n')
print('\n'.join(out))
if unknown: print('<!-- UNKNOWN: ' + '、'.join(sorted(unknown)) + ' -->', file=sys.stderr)
