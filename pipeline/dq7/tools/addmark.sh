# usage: addmark.sh hash...  -> auto-mark images not yet in data/grp
cd "$(dirname "$0")/.."
pat=$(echo "$@" | sed 's/ /|/g')
grep -E "^($pat)" data/parsed/ocr_all.tsv > /tmp/add_ocr.tsv
python3 tools/automark.py data/img /tmp/add_ocr.tsv /tmp/add_auto.json
python3 tools/group.py /tmp/add_auto.json data/grp
