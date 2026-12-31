#!/usr/bin/env python3
"""Put a "Videos" link to /how-to-videos/ in the top bar of every page, next to
"Get the app" (31 Dec 2026, owner's instruction). Visible on phones too.

Text follows the page language (<html lang>). Marker: <!--vidlink-->...<!--/vidlink-->.
Safe to run twice (it replaces its own block). Not added on /how-to-videos/ itself.

Usage: python3 tools/add_video_link.py --write
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = {
    'en': 'Videos', 'hi': 'वीडियो', 'mr': 'व्हिडिओ', 'bn': 'ভিডিও', 'te': 'వీడియోలు',
    'gu': 'વીડિયો', 'kn': 'ವೀಡಿಯೊ', 'ml': 'വീഡിയോ', 'pa': 'ਵੀਡੀਓ',
}
CSS = ('<style>.vidlink{display:inline-flex;align-items:center;justify-content:center;gap:6px;margin-left:auto;margin-right:8px;'
       'padding:8px 13px;border-radius:999px;border:1.5px solid #3B4CF5;color:#2339C9;background:#fff;font-weight:600;'
       'font-size:14px;line-height:1.2;white-space:nowrap;text-decoration:none;flex:none}'
       '.vidlink:hover{background:#E9EDFF}'
       # Pages with the full menu bar (home page and a few others): make room for the link.
       'nav.nav .logo{flex:none}@media(min-width:861px){nav.nav{gap:14px}nav.nav ul{gap:14px}nav.nav>.btn{white-space:nowrap}}'
       '@media(min-width:561px) and (max-width:1060px){nav.nav ul{gap:12px;font-size:14px}html[lang=ml] nav.nav ul{gap:10px;font-size:13px}nav.nav .vidlink{width:36px;height:36px;padding:0;background:#CF3A18;border-color:#CF3A18;color:#fff}nav.nav .vidlink .vlt{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}'
       # Menu bar: round play button, except on English pages wider than 1060px (the other languages' menus are longer).
       '@media(min-width:561px){html:not([lang=en]) nav.nav .vidlink{width:36px;height:36px;padding:0;background:#CF3A18;border-color:#CF3A18;color:#fff}html:not([lang=en]) nav.nav .vidlink .vlt{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}'
       # Small phones: the bar is already full, so the link becomes a round coral play button
       # (same colour as the pop-up's "Watch the videos" button) and the bar is tightened a little.
       '@media(max-width:560px){.vidlink{width:36px;height:36px;padding:0;background:#CF3A18;border-color:#CF3A18;color:#fff;margin-right:8px}'
       '.vidlink .vlt{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'
       'nav.nav{gap:8px;padding-left:16px}nav.nav .logo,.top .logo{font-size:17px;gap:8px}'
       'nav.nav>.btn,.top>.btn.sm{padding:10px 14px;font-size:14px;white-space:nowrap}}</style>')
OLD = re.compile(r'<!--vidlink-->.*?<!--/vidlink-->', re.S)


def block(lang):
    t = TEXT.get(lang, TEXT['en'])
    return ('<!--vidlink-->%s<a class="vidlink" href="/how-to-videos/" title="%s">'
            '<span aria-hidden="true">&#9654;</span><span class="vlt">%s</span></a><!--/vidlink-->') % (CSS, t, t)


def process(path):
    s = open(path, encoding='utf-8').read()
    s2 = OLD.sub('', s)
    m = re.search(r'<div class="top">|<nav class="nav"', s2)
    if not m:
        return None
    b = s2.find('<a class="btn', m.end())
    end = s2.find('</div>' if s2[m.start():m.start() + 4] == '<div' else '</nav>', m.end())
    if b < 0 or (end >= 0 and b > end):
        return None
    lm = re.search(r'<html[^>]*\blang="([a-z]+)', s2)
    lang = lm.group(1) if lm else 'en'
    s2 = s2[:b] + block(lang) + s2[b:]
    return s2 if s2 != s else False


def main():
    write = '--write' in sys.argv
    changed = skipped = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in ('.git', 'tools', 'node_modules')]
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith('how-to-videos' + os.sep):
                continue
            r = process(p)
            if r is None:
                skipped += 1
                continue
            if r is False:
                continue
            changed += 1
            if write:
                open(p, 'w', encoding='utf-8').write(r)
    print('changed', changed, 'no top bar', skipped, '(dry run)' if not write else '')


if __name__ == '__main__':
    main()
