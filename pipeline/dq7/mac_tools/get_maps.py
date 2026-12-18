import json, os, subprocess, time
base = os.path.expanduser('~/GameGuides/dq7')
data = json.load(open(f'{base}/raw/imgs.json'))
want = ['618d2e33','d268e406','63915281','abd2e7ad','00cfd110','d61c7bca','03565402',
        'f61d90bb','3c9cc835','eab2f201','52d2aded','e935b51a','9d67c1bd','57564c08',
        'f63675a8','1437cd19','7d355611','7884a187','6b7f2518','8fe54a79','c07cfdb7',
        '2bd22902','0c56da95','53797bc9','2030dc50','84c23089','cf7f08cf','c26d2f4c',
        'e464e6c6','b3f96689','63f55785','56798afa','b2d784c3','572740e0','680c3c55','adc39fd5']
src = {}
for rows in data.values():
    for alt, r, w, s in rows:
        h = s.split('/')[-2][:8]
        if h in want and h not in src:
            src[h] = (alt, s.rsplit('/', 1)[0] + '/original')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36'
os.makedirs(f'{base}/img', exist_ok=True)
manifest = {}
for h in want:
    alt, url = src[h]
    raw = f'{base}/img/{h}.webp'
    jpg = f'{base}/img/{h}.jpg'
    if not os.path.exists(jpg):
        subprocess.run(['curl', '-s', '-A', UA, '-e', 'https://game8.jp/', '-o', raw, url], check=True)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', '--resampleWidth', '1200', raw, '--out', jpg],
                       check=True, capture_output=True)
        time.sleep(0.5)
    manifest[h] = alt
    print(h, alt, os.path.getsize(jpg))
json.dump(manifest, open(f'{base}/img/manifest.json', 'w'), ensure_ascii=False, indent=1)
