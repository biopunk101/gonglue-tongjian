"""Group traced labels into markers.  usage: group.py <auto.json> <out_dir>
writes <out_dir>/<hash>.tsv : no x y type keyclass labels(| sep)"""
import sys, json, math, colorsys, os, re
res = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
def cls(rgb):
    r, g, b = [v / 255 for v in rgb]; h, s, v = colorsys.rgb_to_hsv(r, g, b); h *= 360
    if s < .35: return None
    if 15 <= h < 50: return 'item'
    if h >= 330 or h < 15: return 'thief'
    if 190 <= h < 260: return 'magic'
    if 100 <= h < 190: return 'last'
    return None
FAC = re.compile(r'女神像|宿屋|教会|武器|防具|道具|よろず|ショップ|カジノ|メダル王|旅の扉')
EVT = re.compile(r'ボス|頭目')
for f, labs in res.items():
    H = 1100
    pts = []
    for o in labs:
        t = o['text']; k = cls(o['col'])
        if o['ex'] is not None and k:
            if o['ex'] in (0, 1099) or o['ey'] in (0, 1099): continue
            pts.append([o['ex'], o['ey'], k, t])
        elif k and not FAC.search(t) and not EVT.search(t):
            # leader not traced: anchor the marker at the label's left edge
            pts.append([max(22, o['lx'] - o.get('lw', 80) // 2 - 20), o['ly'], k, t + '§'])
        elif FAC.search(t) or EVT.search(t):
            pts.append([o['lx'], o['ly'], 'facility' if FAC.search(t) else 'event', t])
    # cluster
    cl = []
    for p in pts:
        for c in cl:
            if c['t'] in ('facility', 'event') or p[2] in ('facility', 'event'): continue
            if min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in c['p']) < 55:
                c['p'].append(p); break
        else:
            cl.append({'p': [p], 't': p[2] if p[2] in ('facility', 'event') else 'g'})
    for c in cl:
        ks = {q[2] for q in c['p']}
        c['x'] = int(sum(q[0] for q in c['p']) / len(c['p'])); c['y'] = int(sum(q[1] for q in c['p']) / len(c['p']))
        c['type'] = c['t'] if c['t'] != 'g' else ('item' if 'item' in ks else 'later')
    # NN tour from bottom-most
    order = []; rest = cl[:]
    cur = max(rest, key=lambda c: c['y']) if rest else None
    while rest:
        rest.remove(cur); order.append(cur)
        if rest: cur = min(rest, key=lambda c: math.hypot(c['x'] - cur['x'], c['y'] - cur['y']))
    with open(f'{od}/{f[:-4]}.tsv', 'w') as w:
        for i, c in enumerate(order, 1):
            # offset circle up-left so icon stays visible
            if all(q[3].endswith('§') for q in c['p']): x, y = c['x'], c['y']
            else: x = max(20, c['x'] - 28); y = max(20, c['y'] - 22)
            w.write(f"{i}\t{x}\t{y}\t{c['type']}\t" + ' | '.join(f"{q[3]}〈{q[2]}〉" for q in c['p']) + '\n')
