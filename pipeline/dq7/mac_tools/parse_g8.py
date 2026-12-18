import re, glob, os, html, sys
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]; s.buf=''; s.intable=0; s.row=[]; s.cell=None; s.skip=0; s.inh=None; s.inli=False
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in ('script','style','noscript'): s.skip+=1
        if t in ('h2','h3','h4'): s.inh=t; s.buf=''
        if t=='table': s.intable+=1
        if t=='tr':
            if s.row: s.out.append('| '+' | '.join(s.row)+' |')
            s.row=[]
        if t in ('td','th'): s.cell=''
        if t=='li' and not s.intable: s.inli=True; s.buf=''
        if t=='img' and s.cell is not None and a.get('alt'): s.cell+='['+a['alt']+']'
        if t=='br' and s.cell is not None: s.cell+=' / '
    def handle_endtag(s,t):
        if t in ('script','style','noscript'): s.skip-=1
        if t==s.inh: s.out.append('\n'+'#'*int(t[1])+' '+s.buf.strip()); s.inh=None
        if t in ('td','th') and s.cell is not None: s.row.append(re.sub(r'\s+',' ',s.cell).strip()); s.cell=None
        if t=='tr' and s.row: s.out.append('| '+' | '.join(s.row)+' |'); s.row=[]
        if t=='table':
            if s.row: s.out.append('| '+' | '.join(s.row)+' |'); s.row=[]
            s.intable-=1; s.out.append('')
        if t=='li' and s.inli: 
            x=re.sub(r'\s+',' ',s.buf).strip()
            if x: s.out.append('- '+x)
            s.inli=False
    def handle_data(s,d):
        if s.skip: return
        if s.cell is not None: s.cell+=d
        elif s.inh or s.inli: s.buf+=d

base=os.path.expanduser('~/GameGuides/dq7')
os.makedirs(f'{base}/parsed',exist_ok=True)
for f in sorted(glob.glob(f'{base}/raw/g8_*.html')):
    pid=re.search(r'g8_(\d+)',f).group(1)
    t=open(f,encoding='utf-8').read()
    m=re.search(r'<div class="archive-style-wrapper">(.*?)(<div[^>]*class="[^"]*(?:p-archiveRelated|l-comment|a-commentArea)|$)',t,re.S)
    body=m.group(1) if m else t
    p=P(); p.feed(body)
    txt='\n'.join(p.out)
    # drop the shared map-index footer
    txt=re.split(r'\n#+ .*(?:マップ一覧|関連記事|その他の攻略)',txt)[0]
    open(f'{base}/parsed/{pid}.md','w').write(txt)
    print(pid,len(txt))
