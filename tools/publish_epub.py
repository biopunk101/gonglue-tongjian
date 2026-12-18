#!/usr/bin/env python3
"""Copy an EPUB to a release folder with a version in its title and file name.
Usage: publish_epub.py <src.epub> <dest_dir> <base_name> <version> [title]
  base_name: file name without version and extension
  title:     set this title (fixes a broken title); else keep the current title
"""
import os, re, sys, zipfile, html

src, dest_dir, base, ver = sys.argv[1:5]
fix = sys.argv[5] if len(sys.argv) > 5 else None
z = zipfile.ZipFile(src)
opf = re.search(r'full-path="([^"]+)"', z.read('META-INF/container.xml').decode()).group(1)
meta = z.read(opf).decode('utf-8')
old = html.unescape(re.search(r'<dc:title[^>]*>([^<]*)', meta).group(1))
title = fix or re.sub(r'\s*v\d+(\.\d+)*$', '', old)
new = f'{title} {ver}'
esc = html.escape(new, quote=False)

def retitle(name, data):
    s = data.decode('utf-8', 'replace')
    if name == opf:
        s = re.sub(r'(<dc:title[^>]*>)[^<]*', r'\g<1>' + esc, s)
        if '<dc:creator' in s:
            s = re.sub(r'(<dc:creator[^>]*>)[^<]*', r'\g<1>攻略手冊', s)
        else:
            s = re.sub(r'(<metadata[^>]*>)', r'\1\n    <dc:creator>攻略手冊</dc:creator>', s, count=1)
        return s.encode()
    if fix and name.endswith(('.xhtml', '.ncx')):
        s = s.replace(html.escape(old, quote=False), esc).replace(old, esc)
        s = re.sub(r'(<title>)[^<]*(\ufffd)[^<]*(</title>)', r'\g<1>' + esc + r'\g<3>', s)
        s = re.sub(r'(<h1[^>]*class="title"[^>]*>)[^<]*', r'\g<1>' + esc, s)
        s = re.sub(r'(<h1 id="toc-title">)[^<]*', r'\g<1>' + esc, s)
        s = re.sub(r'(<docTitle>\s*<text>)[^<]*', r'\g<1>' + esc, s)
        return s.encode()
    return data

os.makedirs(dest_dir, exist_ok=True)
out_path = os.path.join(dest_dir, f'{base}_{ver}.epub')
with zipfile.ZipFile(out_path, 'w') as out:
    out.writestr(zipfile.ZipInfo('mimetype'), z.read('mimetype'), compress_type=zipfile.ZIP_STORED)
    for info in z.infolist():
        if info.filename == 'mimetype':
            continue
        out.writestr(info, retitle(info.filename, z.read(info.filename)), compress_type=zipfile.ZIP_DEFLATED)
t = zipfile.ZipFile(out_path)
assert t.testzip() is None
print('OK', out_path, '|', new)
