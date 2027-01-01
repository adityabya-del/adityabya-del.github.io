#!/usr/bin/env python3
"""Put a "Videos" link to /how-to-videos/ in the top bar of every page, next to
"Get the app" (31 Dec 2026, owner's instruction). Visible on phones too.

Text follows the page language (<html lang>). Marker: <!--vidlink-->...<!--/vidlink-->.
On the 9 home pages it also puts a "Rules" tab (link to /railway-rules/, page language) before the play button (1 Jan 2027).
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


RULES = {'en': 'Rules', 'hi': 'नियम', 'mr': 'नियम', 'bn': 'নিয়ম', 'te': 'నియమాలు',
         'gu': 'નિયમો', 'kn': 'ನಿಯಮಗಳು', 'ml': 'നിയമങ്ങൾ', 'pa': 'ਨਿਯਮ'}
HOMES = {'index.html'} | {l + '/index.html' for l in RULES if l != 'en'}
RCSS = ('<style>.ruleslink{display:inline-flex;align-items:center;justify-content:center;height:36px;padding:0 14px;'
        'border:1.5px solid #1B2A4A;border-radius:999px;color:#1B2A4A;font-weight:700;font-size:14px;'
        'text-decoration:none;white-space:nowrap;margin-left:auto;margin-right:8px;flex:none}'
        '.ruleslink:hover{background:#E9EDFF}.ruleslink~.vidlink{margin-left:0}'
        '@media(max-width:560px){nav.nav{gap:6px;padding-left:12px;padding-right:10px}'
        'nav.nav .ruleslink{height:34px;padding:0 10px;font-size:13px;margin-right:0}'
        'nav.nav .vidlink{width:34px;height:34px;margin-right:0}nav.nav .logo{margin:0;font-size:16px;gap:6px}'
        'nav.nav>.btn{padding:9px 11px;font-size:13px}}'
        '@media(max-width:378px){html[lang=en] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:319px){html[lang=hi] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:329px){html[lang=mr] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:336px){html[lang=bn] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:407px){html[lang=te] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:363px){html[lang=gu] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:387px){html[lang=kn] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:413px){html[lang=ml] nav.nav .logo{font-size:0;gap:0}}'
        '@media(max-width:343px){html[lang=pa] nav.nav .logo{font-size:0;gap:0}}'
        '@media(min-width:561px){nav.nav ul li{white-space:nowrap}}@media(min-width:561px) and (max-width:1060px){'
        'nav.nav .ruleslink{padding:0 10px;font-size:13px}}'
        '@media(min-width:561px) and (max-width:960px){html[lang=ml] nav.nav ul{gap:6px;font-size:12px}}'
        '@media(min-width:861px) and (max-width:880px){html[lang=ml] nav.nav .ruleslink{padding:0 8px;font-size:12px}html[lang=ml] nav.nav{gap:4px}}'
        '@media(min-width:1061px){html[lang=ml] nav.nav ul{gap:10px;font-size:13px}html[lang=ml] nav.nav .ruleslink{padding:0 10px;font-size:13px}}</style>')


def block(lang, home=False):
    t = TEXT.get(lang, TEXT['en'])
    r = ''
    if home:
        r = '<a class="ruleslink" href="/railway-rules/">%s</a>' % RULES.get(lang, 'Rules')
    return ('<!--vidlink-->' + r + '%s' + (RCSS if home else '') + '<a class="vidlink" href="/how-to-videos/" title="%s">'
            '<span aria-hidden="true">&#9654;</span><span class="vlt">%s</span></a><!--/vidlink-->') % (CSS, t, t)


def process(path, rel=""):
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
    s2 = s2[:b] + block(lang, rel.replace(os.sep, '/') in HOMES) + s2[b:]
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
            r = process(p, rel)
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
