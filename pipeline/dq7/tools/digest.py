import sys, re
t = open(sys.argv[1], encoding='utf-8').read()
s = t.find('の攻略チャート'); s = t.rfind('\n', 0, s) if s > 0 else 0
e = t.find('## 過去作'); e = e if e > 0 else len(t)
for k in ['## 関連記事', '## ドラクエ7リイマジンドの', '## 攻略お役立ち']:
    i = t.find(k, s)
    if 0 < i < e: e = i
t = t[s:e]
t = re.sub(r'\[IMG [0-9a-f]{8} ([^\]]*)\]', lambda m: f'〔圖:{m.group(1)}〕' if re.search('マップ|階|全体', m.group(1)) else '', t)
t = re.sub(r'▶︎[^\n]*', '', t)
t = re.sub(r'\n\s*\n+', '\n', t)
t = re.sub(r'[ 　]+', ' ', t)
t = re.sub(r'\n[^\n]*(拡大|フィルターボタン|全て表示|チェック済み|未チェック|推奨レベルやHPは)[^\n]*', '', t)
t = re.sub(r'\n\|[ |]*\|(?=\n)', '', t)
t = re.sub(r'\n## [^\n]*訪れる町・ダンジョン.*?(?=\n## |\Z)', '', t, flags=re.S)
t = re.sub(r'\n### STEP (\d+) \n', r'\nS\1 ', t)
print(t)
