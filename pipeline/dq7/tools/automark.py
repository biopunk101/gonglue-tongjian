"""Trace Game8 label leaders.  usage: automark.py <img_dir> <ocr.tsv> <out.json> [debug_dir]
For each OCR text box inside a coloured label, flood the label colour and find the leader end.
Output: {img: [{text,lx,ly,ex,ey,col}]}"""
import sys, json, csv, collections
import numpy as np, cv2
imgdir, tsv, outp = sys.argv[1:4]; dbg = sys.argv[4] if len(sys.argv) > 4 else None
rows = collections.defaultdict(list)
for r in csv.reader(open(tsv, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
    if len(r) >= 6: rows[r[0]].append((int(r[1]), int(r[2]), int(r[3]), int(r[4]), r[5]))
res = {}
for f, boxes in rows.items():
    im = cv2.imread(f'{imgdir}/{f}')
    if im is None: continue
    H, W = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.int16)
    out = []
    for x, y, w, h, t in boxes:
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        hsv = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
        sel = hsv[..., 1] > 110
        if sel.sum() < 20: continue      # navy / white label -> skip
        c = np.median(lab[y0:y1, x0:x1][sel], axis=0)
        bgr = np.median(im[y0:y1, x0:x1][sel], axis=0).astype(int)
        R = 520
        wx0, wy0, wx1, wy1 = max(0, x0 - R), max(0, y0 - R), min(W, x1 + R), min(H, y1 + R)
        d = np.abs(lab[wy0:wy1, wx0:wx1] - c).sum(axis=2)
        mask = (d < 45).astype(np.uint8)
        mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
        n, cc = cv2.connectedComponents(mask, connectivity=8)
        sub = cc[y0 - wy0:y1 - wy0, x0 - wx0:x1 - wx0]
        ids = [i for i in np.unique(sub) if i]
        if not ids: continue
        cid = collections.Counter(sub[sub > 0].ravel()).most_common(1)[0][0]
        ys_, xs_ = np.nonzero(cc == cid); ys_ = ys_ + wy0; xs_ = xs_ + wx0
        if len(ys_) > 40000: continue
        by0, by1, bx0, bx1 = ys_.min(), ys_.max() + 1, xs_.min(), xs_.max() + 1
        comp = (cc[by0 - wy0:by1 - wy0, bx0 - wx0:bx1 - wx0] == cid).astype(np.uint8)
        seed = np.zeros_like(comp)
        sy0, sy1, sx0, sx1 = max(0, y0 - by0), max(0, y1 - by0), max(0, x0 - bx0), max(0, x1 - bx0)
        seed[sy0:sy1, sx0:sx1] = comp[sy0:sy1, sx0:sx1]
        # thin the component a bit to cut pixel count, then BFS
        Hc, Wc = comp.shape
        dist = np.full(comp.shape, -1, np.int32)
        q = collections.deque()
        for sy, sx in zip(*np.nonzero(seed)):
            dist[sy, sx] = 0; q.append((sy, sx))
        while q:
            cy, cx = q.popleft(); dv = dist[cy, cx] + 1
            for ny, nx in ((cy-1, cx), (cy+1, cx), (cy, cx-1), (cy, cx+1)):
                if 0 <= ny < Hc and 0 <= nx < Wc and comp[ny, nx] and dist[ny, nx] < 0:
                    dist[ny, nx] = dv; q.append((ny, nx))
        yy, xx = np.unravel_index(np.argmax(dist), dist.shape); yy += by0; xx += bx0
        # euclidean distance of the end from the box, to reject leaderless labels
        ddx = max(0, x0 - 8 - xx, xx - (x1 + 8)); ddy = max(0, y0 - 8 - yy, yy - (y1 + 8))
        if np.hypot(ddx, ddy) < 18: ex, ey = None, None
        else: ex, ey = int(xx), int(yy)
        out.append({'text': t, 'lw': w, 'lx': x + w // 2, 'ly': y + h // 2, 'ex': ex, 'ey': ey,
                    'col': [int(v) for v in bgr[::-1]]})
    res[f] = out
    if dbg:
        dd = im.copy()
        for o in out:
            if o['ex'] is not None:
                cv2.line(dd, (o['lx'], o['ly']), (o['ex'], o['ey']), (255, 0, 255), 2)
                cv2.circle(dd, (o['ex'], o['ey']), 10, (255, 0, 255), 3)
        cv2.imwrite(f'{dbg}/{f}', dd)
json.dump(res, open(outp, 'w'), ensure_ascii=False, indent=0)
