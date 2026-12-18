"""usage: python3 get_imgs.py <hash8> [<hash8> ...]   -> img/<hash>.jpg (searches raw/*.html for URL)"""
import sys, os, re, glob, subprocess, time
B = os.path.expanduser('~/GameGuides/dq7')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36'
want = [h for h in sys.argv[1:] if not os.path.exists(f'{B}/img/{h}.jpg')]
urls = {}
if want:
    pat = re.compile(r'https://img\.game8\.jp/\d+/(' + '|'.join(want) + r')[0-9a-f]*\.\w+')
    for f in glob.glob(f'{B}/raw/*.html'):
        for m in pat.finditer(open(f, encoding='utf-8', errors='ignore').read()):
            urls.setdefault(m.group(1), m.group(0))
        if len(urls) == len(want): break
os.makedirs(f'{B}/img', exist_ok=True)
for h in want:
    if h not in urls: print('NOTFOUND', h); continue
    raw = f'{B}/img/{h}.webp'
    subprocess.run(['curl', '-s', '-A', UA, '-e', 'https://game8.jp/', '-o', raw, urls[h] + '/original'])
    r = subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '80', '--resampleWidth', '1100', raw, '--out', f'{B}/img/{h}.jpg'], capture_output=True)
    if r.returncode: print('FAIL', h, r.stderr[:200])
    else: print('ok', h)
    time.sleep(0.3)
