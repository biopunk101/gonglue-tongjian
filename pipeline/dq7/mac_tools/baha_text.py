import re, html, os, glob
d = os.path.expanduser('~/GameGuides/dq7/raw/baha')
for f in glob.glob(f'{d}/*.html'):
    t = open(f, encoding='utf-8', errors='ignore').read()
    m = (re.search(r'<div class="c-article__content">(.*?)<div class="c-post__footer', t, re.S)
         or re.search(r'<div class="MSG-list8C"[^>]*>(.*?)<div class="(?:BH-rbox|article-footer)', t, re.S)
         or re.search(r'<div class="GN-lbox3B">(.*?)<ul class="platform-tag', t, re.S)
         or re.search(r'<body[^>]*>(.*)</body>', t, re.S))
    b = m.group(1)
    b = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', b, flags=re.S)
    b = re.sub(r'<br\s*/?>|</p>|</div>|</li>|</h\d>', '\n', b)
    b = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>', r'[圖:\1]', b)
    b = re.sub(r'<[^>]+>', '', b)
    b = html.unescape(b)
    b = '\n'.join(x.strip() for x in b.splitlines() if x.strip())
    out = f[:-5] + '.txt'
    open(out, 'w').write(b)
    print(os.path.basename(out), len(b))
