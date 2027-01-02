#!/usr/bin/env python3
"""Puts the AdSense script (publisher ca-pub-8595461358711655) before </head> on every page,
so Auto ads (switched on in AdSense for clearberth.app on 17 Dec 2026) can run site-wide.
Also makes the home page banners reuse that script instead of loading it a second time.
Safe to run twice (marker <!--adsense-auto-->).
  python3 tools/add_adsense_auto.py --write
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = '<!--adsense-auto-->'
TAG = (MARK + '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8595461358711655" data-overlays="bottom" crossorigin="anonymous"></script>')
GO_OLD = "    var s = document.createElement('script'); s.async = true; s.crossOrigin = 'anonymous';\n    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADS.CLIENT;\n    s.onload = function(){ used.forEach(function(){ try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {} }); };\n    document.head.appendChild(s);"
GO_NEW = "    var push = function(){ used.forEach(function(){ try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {} }); };\n    if (document.querySelector('script[src*=\"pagead2.googlesyndication.com/pagead/js/adsbygoogle.js\"]')) { push(); return; }\n    var s = document.createElement('script'); s.async = true; s.crossOrigin = 'anonymous';\n    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADS.CLIENT;\n    s.onload = push;\n    document.head.appendChild(s);"
write = '--write' in sys.argv
n = skipped = 0
for f in ROOT.rglob('*.html'):
    if '.git' in f.parts: continue
    s = f.read_text(encoding='utf-8')
    if MARK in s: skipped += 1; continue
    if s.count('</head>') < 1: print('no </head>', f); continue
    s = s.replace('</head>', TAG + '</head>', 1)
    if f == ROOT / 'index.html':
        assert GO_OLD in s; s = s.replace(GO_OLD, GO_NEW)
    n += 1
    if write: f.write_text(s, encoding='utf-8')
print(('patched ' if write else 'would patch ') + str(n), 'skipped', skipped)
