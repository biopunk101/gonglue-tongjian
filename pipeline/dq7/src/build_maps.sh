#!/bin/sh
# usage: build_maps.sh <img_dir> <out_dir>
I=$1; O=$2; mkdir -p $O
for f in mk/*__*.csv; do b=$(basename $f .csv); sc=${b%%__*}; m=${b##*__}
  src=$I/$m.jpg; [ "$m" = crop ] && src=$I/crop_${sc#*_}.jpg
  python3 tools/mark_map.py $src $f $O/$sc.jpg; done
