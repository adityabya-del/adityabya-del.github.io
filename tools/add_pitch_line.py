#!/usr/bin/env python3
"""The owner's one-line statement as the very first thing on every page (2 Jan 2027).
On the 9 home pages it is the main headline (h1) instead, so no strip there.
"Peace of mind for ₹29 a journey: the alerts come to you. Everything else is free."
A navy strip right after <body>, in the page's language (marker <!--cbpitch-->...<!--/cbpitch-->).
Must run AFTER build_lang.py. Safe to run twice (replaces its own block).
Usage: python3 tools/add_pitch_line.py --write
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {
 'en': 'Peace of mind for <b>₹29</b> a journey: the alerts come to you. Everything else is free.',
 'hi': '<b>₹29</b> में एक सफ़र का सुकून: अलर्ट खुद आप तक आते हैं। बाकी सब मुफ़्त।',
 'mr': '<b>₹29</b> मध्ये एका प्रवासाची निश्चिंती: अलर्ट स्वतः तुमच्यापर्यंत येतात. बाकी सगळं मोफत.',
 'bn': '<b>₹29</b>-এ এক যাত্রার নিশ্চিন্তি: অ্যালার্ট নিজেই আপনার কাছে আসে। বাকি সব বিনামূল্যে।',
 'te': '<b>₹29</b>కే ఒక ప్రయాణానికి నిశ్చింత: అలర్ట్‌లు మీ దగ్గరికే వస్తాయి. మిగతావన్నీ ఉచితం.',
 'gu': '<b>₹29</b>માં એક મુસાફરીની નિરાંત: અલર્ટ જાતે તમારા સુધી આવે છે. બાકી બધું મફત.',
 'kn': '<b>₹29</b>ಕ್ಕೆ ಒಂದು ಪ್ರಯಾಣದ ನೆಮ್ಮದಿ: ಅಲರ್ಟ್‌ಗಳು ನಿಮ್ಮ ಬಳಿಗೇ ಬರುತ್ತವೆ. ಉಳಿದೆಲ್ಲವೂ ಉಚಿತ.',
 'ml': '<b>₹29</b>-ന് ഒരു യാത്രയുടെ സമാധാനം: അലർട്ടുകൾ നിങ്ങളെ തേടിയെത്തും. ബാക്കിയെല്ലാം സൗജന്യം.',
 'pa': '<b>₹29</b> ਵਿੱਚ ਇੱਕ ਸਫ਼ਰ ਦੀ ਬੇਫ਼ਿਕਰੀ: ਅਲਰਟ ਆਪ ਤੁਹਾਡੇ ਤੱਕ ਆਉਂਦੇ ਹਨ। ਬਾਕੀ ਸਭ ਮੁਫ਼ਤ।',
}
CSS = ('<style>.cbpitch{background:#0B1030;color:#fff;text-align:center;padding:10px 16px;'
       'font:600 15px/1.4 Inter,system-ui,-apple-system,sans-serif;margin:0}'
       '.cbpitch b{color:#F6C744;font-weight:800}@media(min-width:900px){.cbpitch{font-size:17px;padding:11px 24px}}</style>')
OLD = re.compile(r'<!--cbpitch-->.*?<!--/cbpitch-->', re.S)


def main():
    write = '--write' in sys.argv
    n = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in ('.git', 'tools', 'node_modules')]
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            s = open(p, encoding='utf-8').read()
            new = OLD.sub('', s)
            m = re.search(r'<body[^>]*>', new)
            rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
            if rel == 'index.html' or rel in {l + '/index.html' for l in T}:
                if new != s and write:
                    open(p, 'w', encoding='utf-8').write(new)
                n += new != s
                continue
            if not m:
                continue
            lm = re.search(r'<html[^>]*\blang="([a-z]+)', new)
            lang = lm.group(1) if lm and lm.group(1) in T else 'en'
            blk = '<!--cbpitch-->%s<p class="cbpitch">%s</p><!--/cbpitch-->' % (CSS, T[lang])
            new = new[:m.end()] + blk + new[m.end():]
            if new != s:
                n += 1
                if write:
                    open(p, 'w', encoding='utf-8').write(new)
    print('updated', n, 'pages')


if __name__ == '__main__':
    main()
