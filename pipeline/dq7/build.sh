#!/bin/sh
# full build: maps -> 3 volumes -> checks
cd "$(dirname "$0")/src"
sh build_maps.sh ../data/img ../build/img > /dev/null
cp ../data/img/883ec455.jpg ../build/img/puzzle_tunnel.jpg; cp ../data/img/05cd70e6.jpg ../build/img/puzzle_cove.jpg
for v in "1 10 上集" "11 20 中集" "21 99 下集"; do set -- $v; python3 assemble.py $1 $2 $3 || exit 1; done
cd ../build
for v in "01 上集" "11 中集" "21 下集"; do set -- $v
  [ -s book$1.md ] || continue
  grep -q '^# 第' book$1.md || continue
  pandoc book$1.md -o "DQ7R_攻略_$2_$(cat ../src/VERSION).epub" --toc --toc-depth=3 --split-level=1 --columns=10000 --css ../src/style.css --resource-path=. 2>/dev/null
  python3 - book$1.md <<'PY'
import re,sys,os
b=open(sys.argv[1],encoding='utf-8').read()
kana=re.findall(r'[\u3040-\u30ff]+',re.sub(r'<https?://[^>]+>','',b))
a=set(re.findall(r'\{#([\w-]+)\}',b)); l=set(re.findall(r'\]\(#([\w-]+)\)',b))
im=set(re.findall(r'\]\((img/[^)]+)\)',b))
print(sys.argv[1],'kana',kana[:10],'broken',sorted(l-a),'missing',[i for i in im if not os.path.exists(i)],'TODO',b.count('TODO'),'？',len(re.findall(r'？[^\s，。]',b)))
PY
done
rm -f DQ7R_攻略_上集.epub DQ7R_攻略_中集.epub DQ7R_攻略_下集.epub; ls -la *.epub
