"""Game8 fetch + parse.  usage:
  python3 g8.py fetch <game> <id> [<id> ...]      game = dq1remake | dq2
  python3 g8.py links <game> <id>                  list /<game>/<id> links in article
  python3 g8.py parse <game> <id> [...]            -> parsed/<game>_<id>.md
"""
import sys, os, re, time, subprocess, json
from bs4 import BeautifulSoup, NavigableString, Tag
BASE = os.path.expanduser('~/GameGuides/dq7')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

def raw(game, i): return f'{BASE}/raw/{game}_{i}.html'

def fetch(game, ids):
    os.makedirs(f'{BASE}/raw', exist_ok=True)
    for i in ids:
        p = raw(game, i)
        if os.path.exists(p) and os.path.getsize(p) > 50000: continue
        subprocess.run(['curl', '-s', '-A', UA, '-o', p, f'https://game8.jp/{game}/{i}'])
        print(i, os.path.getsize(p)); time.sleep(0.8)

def article(game, i):
    s = BeautifulSoup(open(raw(game, i), encoding='utf-8').read(), 'html.parser')
    a = s.select_one('div.archive-style-wrapper') or s.body
    for x in a.select('script,style,noscript,svg,.a-chevronList,.p-archiveRelated,.l-comment'): x.decompose()
    return s, a

def links(game, i):
    s, a = article(game, i)
    seen = []
    for l in a.find_all('a', href=True):
        m = re.search(rf'/{game}/(\d+)', l['href'])
        if m and m.group(1) not in [x[0] for x in seen]:
            seen.append((m.group(1), l.get_text(strip=True)))
    for x in seen: print(*x, sep='\t')

def img_tok(t):
    src = t.get('data-src') or t.get('src') or ''
    m = re.search(r'img\.game8\.jp/\d+/([0-9a-f]{8})', src)
    if not m: return ''
    w = t.get('width') or '0'
    if int(w) < 200: return ''
    return f' [IMG {m.group(1)} {t.get("alt","")}] '

def walk(node, out):
    for c in node.children:
        if isinstance(c, NavigableString):
            out.append(str(c)); continue
        if not isinstance(c, Tag): continue
        n = c.name
        cls = ' '.join(c.get('class', []))
        if n == 'img': out.append(img_tok(c)); continue
        if 'a-flowChart__number' in cls: out.append(f'\n\n### STEP {c.get_text(strip=True)} '); continue
        if 'a-flowChart__title' in cls: out.append(c.get_text(' ', strip=True) + '\n'); continue
        if n in ('h2', 'h3', 'h4'):
            out.append('\n\n' + '#' * int(n[1]) + ' ' + c.get_text(' ', strip=True) + '\n'); continue
        if n == 'table':
            rows = []
            for tr in c.find_all('tr'):
                cells = []
                for td in tr.find_all(['td', 'th'], recursive=False):
                    o = []; walk(td, o)
                    cells.append(re.sub(r'\s+', ' ', ''.join(o)).replace('拡大', '').strip())
                if any(cells): rows.append('| ' + ' | '.join(cells) + ' |')
            # tds outside tr
            stray = [td for td in c.find_all(['td'], recursive=True) if td.find_parent('tr') is None]
            out.append('\n' + '\n'.join(rows) + '\n'); continue
        if n in ('br',): out.append('\n'); continue
        if n in ('li',): out.append('\n- '); walk(c, out); continue
        if n in ('p', 'div') and c.get_text(strip=True) == '' and not c.find('img'): continue
        walk(c, out)
        if n in ('p', 'div', 'ul', 'ol'): out.append('\n')

def parse(game, i):
    s, a = article(game, i)
    title = s.title.get_text(strip=True) if s.title else ''
    out = [f'# {title}\n']
    walk(a, out)
    txt = ''.join(out)
    txt = re.sub(r'[ \t　]+', ' ', txt)
    txt = re.sub(r'\n\s*\n\s*\n+', '\n\n', txt)
    # cut trailing generic sections
    txt = re.split(r'\n## [^\n]*(?:関連記事|攻略トップ|おすすめ記事|マップ攻略一覧)', txt)[0]
    os.makedirs(f'{BASE}/parsed', exist_ok=True)
    open(f'{BASE}/parsed/{game}_{i}.md', 'w').write(txt)
    print(i, len(txt), title[:40])

if __name__ == '__main__':
    cmd, game, *ids = sys.argv[1:]
    if cmd == 'fetch': fetch(game, ids)
    elif cmd == 'links': links(game, ids[0])
    elif cmd == 'parse':
        for i in ids: parse(game, i)
