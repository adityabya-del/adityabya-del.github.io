#!/usr/bin/env python3
"""Lighthouse fixes (26 Dec 2026): smaller image copies via srcset, and width/height on the
store badges.
- Every page: the ClearBerth logo <img> gets srcset (icon-96.png for small screens), the
  Google Play / App Store badges get width + height (and Google Play a 300px srcset copy).
- Home page: book / pnr / lock-live-onboard / pnr-notif screenshots get srcset with
  smaller copies (shots/*-560.webp, -600, -360).
  python3 tools/optimize_images.py --write      (safe to run twice)
"""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GP = 478 / 142
AS = 119.66407 / 40

def fix_img(tag):
    if 'srcset=' in tag and 'width=' in tag:
        return tag
    m = re.search(r'src="(/?)shots/(icon\.png\?v=2|google-play-badge\.png|app-store-badge\.svg)"', tag)
    if not m:
        return tag
    pre, name = m.group(1), m.group(2)
    if name.startswith('icon'):
        if 'srcset=' not in tag:
            w = re.search(r'width="(\d+)"', tag)
            tag = tag.replace('<img ', '<img srcset="%sshots/icon-96.png 96w, %sshots/icon.png?v=2 192w" sizes="%spx" ' % (pre, pre, w.group(1) if w else '38'), 1)
        return tag
    h = re.search(r'height="(\d+)"', tag)
    if not h:
        return tag
    hh = int(h.group(1))
    if name.startswith('google'):
        ww = round(hh * GP)
        extra = '' if 'srcset=' in tag else 'srcset="%sshots/google-play-badge-300.png 300w, %sshots/google-play-badge.png 478w" sizes="%dpx" ' % (pre, pre, ww)
    else:
        ww = round(hh * AS)
        extra = ''
    if 'width=' not in tag:
        extra += 'width="%d" ' % ww
    return tag.replace('<img ', '<img ' + extra, 1)

HOME = [('book.webp', 'book-560.webp', 560, 720), ('pnr.webp', 'pnr-560.webp', 560, 720),
        ('lock-live-onboard.webp', 'lock-live-onboard-600.webp', 600, 900), ('pnr-notif.webp', 'pnr-notif-360.webp', 360, 900)]

def fix_home(s):
    def rep(m):
        tag = m.group(0)
        if 'srcset=' in tag:
            return tag
        for big, small, ws, wb in HOME:
            if 'src="shots/%s"' % big in tag:
                w = re.search(r'width="(\d+)"', tag)
                return tag.replace('<img ', '<img srcset="shots/%s %dw, shots/%s %dw" sizes="(max-width: 600px) 80vw, 340px" ' % (small, ws, big, wb), 1)
        return tag
    return re.sub(r'<img [^>]*>', rep, s)

def main():
    write = '--write' in sys.argv; n = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        if '/.git/' in f or '/_gen/' in f:
            continue
        s = open(f, encoding='utf-8').read()
        new = re.sub(r'<img [^>]*>', lambda m: fix_img(m.group(0)), s)
        if os.path.relpath(f, ROOT) == 'index.html':
            new = fix_home(new)
        if new != s:
            n += 1
            if write: open(f, 'w', encoding='utf-8').write(new)
    print(('updated' if write else 'would update'), n, 'pages')

if __name__ == '__main__':
    main()
