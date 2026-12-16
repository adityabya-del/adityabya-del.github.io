#!/usr/bin/env python3
"""Meta (Facebook) pixel on every page (16 Dec 2026).

Adds the Meta pixel 2617764882043785 just before </head> on every page, plus a
click listener: a tap on any App Store / Google Play link sends the custom Meta
event StoreClick {store: app_store | google_play}.
Safe to run twice (marker <!--metapixel-->). Run with --write.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = "<!--metapixel-->"
PIXEL = "2617764882043785"
BLOCK = (
    MARK +
    "<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
    "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
    "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
    "fbq('init','" + PIXEL + "');fbq('track','PageView');"
    "document.addEventListener('click',function(e){"
    "var a=e.target&&e.target.closest&&e.target.closest('a[href*=\"apps.apple.com\"],a[href*=\"play.google.com\"]');"
    "if(!a)return;fbq('trackCustom','StoreClick',{store:a.href.indexOf('apple.com')>-1?'app_store':'google_play'});"
    "},true);</script>"
    "<noscript><img height=\"1\" width=\"1\" style=\"display:none\" src=\"https://www.facebook.com/tr?id=" + PIXEL + "&ev=PageView&noscript=1\"/></noscript>"
)
write = '--write' in sys.argv
done = skipped = 0
for dp, dn, fn in os.walk(ROOT):
    if '/.git' in dp or '/node_modules' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf-8').read()
        if MARK in s or '</head>' not in s:
            skipped += 1
            continue
        if write:
            open(p, 'w', encoding='utf-8').write(s.replace('</head>', BLOCK + '</head>', 1))
        done += 1
print(f"{'updated' if write else 'would update'} {done} pages, skipped {skipped}")
