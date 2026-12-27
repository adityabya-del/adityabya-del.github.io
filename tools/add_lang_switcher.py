#!/usr/bin/env python3
"""Language drop-down (and hreflang links) on pages that exist in more than one language.

For every English page that has a translated copy under /<code>/ (hi, bn, as, ...),
puts a <select> next to the "Get the app" button on the English page and on each
translation, listing only the languages that page exists in, and writes the
hreflang alternates into each page's <head>.
Safe to run twice (replaces <!--langsw-->...<!--/langsw--> and the alternates).

Usage: python3 tools/add_lang_switcher.py [--write]
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITE = '--write' in sys.argv
LANGS = [('en', 'English'), ('hi', 'हिन्दी (Hindi)'), ('bn', 'বাংলা (Bengali)'), ('as', 'অসমীয়া (Assamese)'), ('te', 'తెలుగు (Telugu)'),
         ('ta', 'தமிழ் (Tamil)'), ('ml', 'മലയാളം (Malayalam)'), ('gu', 'ગુજરાતી (Gujarati)'), ('mr', 'मराठी (Marathi)'), ('kn', 'ಕನ್ನಡ (Kannada)'),
         ('pa', 'ਪੰਜਾਬੀ (Punjabi)')]
CODES = [c for c, _ in LANGS if c != 'en']
STYLE_OLD = ('font:inherit;font-size:14px;line-height:1.2;padding:7px 26px 7px 10px;border:1px solid #CDD2E6;border-radius:999px;'
         'background:#fff url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2710%27 height=%276%27%3E%3Cpath d=%27M0 0l5 6 5-6z%27 fill=%27%235C6382%27/%3E%3C/svg%3E") no-repeat right 10px center;'
         '-webkit-appearance:none;appearance:none;color:#1D2240;cursor:pointer;margin:0 8px 0 auto;max-width:9.5em')


STYLE = ('font:inherit;font-size:15px;font-weight:600;line-height:1.2;padding:9px 34px 9px 14px;border:2px solid #3B4CF5;border-radius:999px;'
         'background:#fff url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2712%27 height=%277%27%3E%3Cpath d=%27M0 0l6 7 6-7z%27 fill=%27%233B4CF5%27/%3E%3C/svg%3E") no-repeat right 13px center;'
         '-webkit-appearance:none;appearance:none;color:#1D2240;cursor:pointer')


def en_pages():
    out = []
    for f in glob.glob('**/index.html', root_dir=ROOT, recursive=True):
        if f.split('/')[0] in CODES or f.startswith(('.git', 'tools')):
            continue
        out.append(f)
    return sorted(out)


def url(rel):
    return '/' + rel[:-len('index.html')] if rel != 'index.html' else '/'


def switch_html(cur, avail):
    opts = ''.join('<option value="%s"%s lang="%s">%s</option>' % (u, ' selected' if c == cur else '', c, name)
                   for c, name, u in avail)
    return ('<!--langsw--><div class="langbar" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 14px">'
            '<label for="langsw" style="font-size:15px;font-weight:600;color:#1D2240">&#127760; भाषा / Language</label>'
            '<select id="langsw" class="langsw" aria-label="Language / भाषा" '
            'onchange="if(this.value&&this.value!==location.pathname)location.href=this.value" style=\'%s\'>%s</select></div><!--/langsw-->') % (STYLE, opts)


def put(s, block):
    s = re.sub(r'<!--langsw-->.*?<!--/langsw-->', '', s, flags=re.S)
    m = re.search(r'<header class="hero"[^>]*>\s*<div class="wrap">\s*', s)
    if m:
        b = block.replace('margin:0 0 14px', 'margin:0 0 18px;justify-content:center')
        return s[:m.end()] + b + s[m.end():], True
    m = re.search(r'<p class="crumb"', s)
    if m:
        return s[:m.start()] + block + s[m.start():], True
    # header area: the main nav (home, train kahan hai) or the .top bar (guides, about, contact)
    m = re.search(r'<nav class="nav"[^>]*>.*?</nav>', s, re.S) or re.search(r'<div class="top">.*?</div>', s, re.S)
    if not m:
        return s, False
    seg = m.group(0)
    i = seg.rfind('<a class="btn')
    if i < 0:
        return s, False
    seg2 = seg[:i] + block + seg[i:]
    return s[:m.start()] + seg2 + s[m.end():], True


CSS_OLD = ('<!--langsw-css--><style>.langsw{flex:0 0 auto}.nav .btn,.top .btn{white-space:nowrap}'
       '@media(max-width:520px){.langsw{max-width:78px!important;font-size:13px!important;padding:6px 20px 6px 8px!important;'
       'margin:0 6px 0 auto!important;background-position:right 7px center!important}.nav .logo,.top .logo{min-width:0}}'
       '@media(max-width:420px){.langsw{max-width:74px!important;font-size:12px!important;padding:6px 18px 6px 7px!important;margin-right:4px!important}.nav .logo,.top .logo{font-size:17px!important;gap:6px!important}.nav .btn,.top .btn{padding-left:14px!important;padding-right:14px!important;font-size:14px!important}}</style><!--/langsw-css-->')


CSS = '<!--langsw-css--><style>.langbar .langsw:focus{outline:3px solid #A8B2FF;outline-offset:2px}</style><!--/langsw-css-->'


def put_css(s):
    s = re.sub(r'<!--langsw-css-->.*?<!--/langsw-css-->', '', s, flags=re.S)
    return s.replace('</head>', CSS + '</head>', 1)


def put_alternates(s, alts):
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', s)
    tags = ''.join('<link rel="alternate" hreflang="%s" href="https://clearberth.app%s">' % (c, u) for c, _, u in alts)
    tags += '<link rel="alternate" hreflang="x-default" href="https://clearberth.app%s">' % alts[0][2]
    if '<link rel="canonical"' in s:
        return re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + tags, s, count=1)
    return s.replace('</head>', tags + '</head>', 1)


def main():
    done, skipped = 0, []
    for rel in en_pages():
        avail = [('en', 'English', url(rel))]
        for c, name in LANGS[1:]:
            if os.path.exists(os.path.join(ROOT, c, rel)):
                avail.append((c, name, '/%s%s' % (c, url(rel))))
        if len(avail) < 2:
            continue
        for c, _, u in avail:
            f = os.path.join(ROOT, rel) if c == 'en' else os.path.join(ROOT, c, rel)
            s = open(f, encoding='utf-8').read()
            s2, ok = put(s, switch_html(c, avail))
            if not ok:
                skipped.append(f[len(ROOT) + 1:])
            s2 = put_alternates(put_css(s2), avail)
            if s2 != s:
                done += 1
                if WRITE:
                    open(f, 'w', encoding='utf-8').write(s2)
    print('%s %d pages' % ('updated' if WRITE else 'would update', done))
    if skipped:
        print('no header slot for the drop-down (alternates still added):', ', '.join(skipped))


if __name__ == '__main__':
    main()
