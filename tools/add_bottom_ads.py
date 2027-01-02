#!/usr/bin/env python3
"""One AdSense display unit at the BOTTOM of every page (just above <footer>), on every page
that has no ad boxes of its own (the 9 home pages keep their 3 boxes). Owner, 2 Jan 2027:
"keep the top part clean, ads come only in the bottom". Auto ads are switched OFF in AdSense,
so these manual units are the only ads Google shows outside the home pages.
Slot 9718735893 (the home page's box c). Safe to run twice (marker <!--cbadbottom-->).
  python3 tools/add_bottom_ads.py --write
"""
import sys, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
LABEL = {'en': 'Advertisement', 'hi': 'विज्ञापन', 'mr': 'जाहिरात', 'bn': 'বিজ্ঞাপন', 'te': 'ప్రకటన',
         'gu': 'જાહેરાત', 'kn': 'ಜಾಹೀರಾತು', 'ml': 'പരസ്യം', 'pa': 'ਇਸ਼ਤਿਹਾਰ'}
OLD = re.compile(r'<!--cbadbottom-->.*?<!--/cbadbottom-->', re.S)

def block(lang):
    return ('<!--cbadbottom--><aside class="cbadb" aria-label="%s" style="max-width:1100px;margin:28px auto 8px;padding:0 16px;text-align:center">'
            '<span style="display:block;font:500 11px Inter,system-ui,sans-serif;color:#5C6382;letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px">%s</span>'
            '<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-8595461358711655" data-ad-slot="9718735893" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></aside><!--/cbadbottom-->') % (LABEL[lang], LABEL[lang])

write = '--write' in sys.argv
n = 0
for f in ROOT.rglob('*.html'):
    if '.git' in f.parts: continue
    s = f.read_text(encoding='utf-8')
    new = OLD.sub('', s)
    if 'class="adslot' not in new and '<footer' in new and 'adsense-auto' in new:
        m = re.search(r'<html[^>]*\blang="([a-z]+)', new)
        lang = m.group(1) if m and m.group(1) in LABEL else 'en'
        i = new.rfind('<footer')
        new = new[:i] + block(lang) + new[i:]
    if new != s:
        n += 1
        if write: f.write_text(new, encoding='utf-8')
print(('updated ' if write else 'would update ') + str(n))
