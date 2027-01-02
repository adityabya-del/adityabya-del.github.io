#!/usr/bin/env python3
"""The owner's one-line statement as the very first thing on every page (2 Jan 2027).
On the 9 home pages it is the main headline (h1) instead, so no strip there.
"Waitlist to CNF Alert & Train Location Alert Only ₹29" (owner's wording, 2 Jan 2027)
A navy strip right after <body>, in the page's language (marker <!--cbpitch-->...<!--/cbpitch-->).
Must run AFTER build_lang.py. Safe to run twice (replaces its own block).
Usage: python3 tools/add_pitch_line.py --write
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {
 'en': 'Waitlist to CNF Alert &amp; Train Location Alert Only&nbsp;<b>₹29</b>',
 'hi': 'वेटलिस्ट से CNF अलर्ट और ट्रेन लोकेशन अलर्ट सिर्फ़&nbsp;<b>₹29</b>',
 'mr': 'वेटलिस्ट ते CNF अलर्ट आणि ट्रेन लोकेशन अलर्ट फक्त&nbsp;<b>₹29</b>',
 'bn': 'ওয়েটলিস্ট থেকে CNF অ্যালার্ট আর ট্রেন লোকেশন অ্যালার্ট মাত্র&nbsp;<b>₹29</b>',
 'te': 'వెయిట్‌లిస్ట్ నుంచి CNF అలర్ట్ &amp; రైలు లొకేషన్ అలర్ట్ కేవలం&nbsp;<b>₹29</b>',
 'gu': 'વેઇટલિસ્ટથી CNF અલર્ટ અને ટ્રેન લોકેશન અલર્ટ ફક્ત&nbsp;<b>₹29</b>',
 'kn': 'ವೇಟ್‌ಲಿಸ್ಟ್‌ನಿಂದ CNF ಅಲರ್ಟ್ ಮತ್ತು ರೈಲು ಲೊಕೇಶನ್ ಅಲರ್ಟ್ ಕೇವಲ&nbsp;<b>₹29</b>',
 'ml': 'വെയ്റ്റ്‌ലിസ്റ്റിൽ നിന്ന് CNF അലർട്ട്, ട്രെയിൻ ലൊക്കേഷൻ അലർട്ട് വെറും&nbsp;<b>₹29</b>',
 'pa': 'ਵੇਟਲਿਸਟ ਤੋਂ CNF ਅਲਰਟ ਅਤੇ ਟ੍ਰੇਨ ਲੋਕੇਸ਼ਨ ਅਲਰਟ ਸਿਰਫ਼&nbsp;<b>₹29</b>',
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
