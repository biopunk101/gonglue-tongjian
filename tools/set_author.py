#!/usr/bin/env python3
"""Set dc:creator of every EPUB under a folder to a fixed author. Usage: set_author.py <folder> <author>"""
import os, re, sys, zipfile, tempfile, shutil
root, author = sys.argv[1], sys.argv[2]
for dp, dn, fn in os.walk(root):
    if '/raw' in dp or '/src' in dp:
        continue
    for f in fn:
        if not f.endswith('.epub'):
            continue
        p = os.path.join(dp, f)
        try:
            z = zipfile.ZipFile(p)
            cont = z.read('META-INF/container.xml').decode('utf-8')
            opf = re.search(r'full-path="([^"]+)"', cont).group(1)
            s = z.read(opf).decode('utf-8')
            if re.search(r'<dc:creator[^>]*>' + re.escape(author) + '</dc:creator>', s):
                print('SKIP', p); continue
            if '<dc:creator' in s:
                s2 = re.sub(r'(<dc:creator[^>]*>)[^<]*(</dc:creator>)', r'\g<1>' + author + r'\g<2>', s)
            else:
                s2 = re.sub(r'(<metadata[^>]*>)', r'\1\n    <dc:creator>' + author + '</dc:creator>', s, count=1)
                if 'xmlns:dc' not in s2:
                    print('WARN no dc ns', p)
            fd, tmp = tempfile.mkstemp(suffix='.epub', dir=dp); os.close(fd)
            with zipfile.ZipFile(tmp, 'w') as out:
                out.writestr(zipfile.ZipInfo('mimetype'), z.read('mimetype'), compress_type=zipfile.ZIP_STORED)
                for info in z.infolist():
                    if info.filename == 'mimetype':
                        continue
                    data = s2.encode('utf-8') if info.filename == opf else z.read(info.filename)
                    out.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
            z.close()
            t = zipfile.ZipFile(tmp); assert t.testzip() is None; assert author in t.read(opf).decode('utf-8'); t.close()
            st = os.stat(p); os.replace(tmp, p); os.utime(p, (st.st_atime, st.st_mtime))
            print('OK  ', p)
        except Exception as e:
            print('FAIL', p, e)
