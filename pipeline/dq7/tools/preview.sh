#!/bin/sh
# usage: preview.sh <prefix e.g. c02>  -> build/img/<scene>.jpg and /tmp/g/prev_<prefix>.jpg
cd "$(dirname "$0")/../src"
mkdir -p ../build/img /tmp/g
for f in mk/$1-*__*.csv; do b=$(basename $f .csv); sc=${b%%__*}; m=${b##*__}
  python3 tools/mark_map.py ../data/img/$m.jpg $f ../build/img/$sc.jpg; done
python3 - "$1" <<'PY'
import sys,glob,cv2,numpy as np
fs=sorted(glob.glob(f'../build/img/{sys.argv[1]}-*.jpg')); T=560; cols=2
rows=(len(fs)+1)//2; S=np.full((rows*T,cols*T,3),255,np.uint8)
for k,f in enumerate(fs):
    im=cv2.imread(f); s=T/max(im.shape[:2]); im=cv2.resize(im,(int(im.shape[1]*s),int(im.shape[0]*s)),interpolation=cv2.INTER_AREA)
    r,c=divmod(k,cols); S[r*T:r*T+im.shape[0],c*T:c*T+im.shape[1]]=im
    cv2.putText(S,f.split('/')[-1][:-4],(c*T+5,r*T+20),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,0,255),2)
cv2.imwrite(f'/tmp/g/prev_{sys.argv[1]}.jpg',S,[cv2.IMWRITE_JPEG_QUALITY,80])
PY
