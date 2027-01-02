#!/usr/bin/env python3
"""Three AdSense display units in the BOTTOM part of every page that has no ad boxes of its own:
one just above <footer> (slot 9718735893), and two placed by a small script before headings in the
lower half of the page (below 50% and below 75% of the page height; slots 2889282866, 5978480631).
If no heading is found there, they go right above the footer box. Owner, 2 Jan 2027: "3 ad boxes in
the bottom part of each page". Pages (the 9 home pages keep their 3 boxes). Owner, 2 Jan 2027:
"keep the top part clean, ads come only in the bottom". Auto ads are switched OFF in AdSense,
so these manual units are the only ads Google shows outside the home pages.
Slot 9718735893 (the home page's box c). Safe to run twice (marker <!--cbadbottom-->).
  python3 tools/add_bottom_ads.py --write
"""
import sys, re, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
LABEL = {'en': 'Advertisement', 'hi': 'विज्ञापन', 'mr': 'जाहिरात', 'bn': 'বিজ্ঞাপন', 'te': 'ప్రకటన',
         'gu': 'જાહેરાત', 'kn': 'ಜಾಹೀರಾತು', 'ml': 'പരസ്യം', 'pa': 'ਇਸ਼ਤਿਹਾਰ'}
OLD = re.compile(r'<!--cbadbottom-->.*?<!--/cbadbottom-->', re.S)

def block(lang):
    return ('<!--cbadbottom--><aside class="cbadb" aria-label="%s" style="max-width:1100px;margin:28px auto 8px;padding:0 16px;text-align:center">'
            '<span style="display:block;font:500 11px Inter,system-ui,sans-serif;color:#5C6382;letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px">%s</span>'
            '<ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-8595461358711655" data-ad-slot="9718735893" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></aside>'
            '<script>(function(){var last=document.querySelector(".cbadb");if(!last)return;var L=%s;'
            'function box(slot){var a=document.createElement("aside");a.className="cbadb cbadb-x";a.setAttribute("aria-label",L);a.style.cssText=last.style.cssText;'
            'a.innerHTML=\'<span style="display:block;font:500 11px Inter,system-ui,sans-serif;color:#5C6382;letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px">\'+L+\'</span><ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-8595461358711655" data-ad-slot="\'+slot+\'" data-ad-format="auto" data-full-width-responsive="true"></ins>\';return a}'
            'function place(){var H=document.documentElement.scrollHeight,top=last.getBoundingClientRect().top+scrollY,used=[];'
            'var hs=[].filter.call(document.querySelectorAll("h2,h3"),function(h){if(h.closest("nav,header,footer,aside,table,#cbpop,#check,.findtrains,[role=dialog],details"))return false;var y=h.getBoundingClientRect().top+scrollY;h._y=y;return y>H*0.5&&y<top-300&&h.offsetParent});'
            'function pick(min){for(var i=0;i<hs.length;i++){var h=hs[i];if(h._y>=min&&used.every(function(u){return Math.abs(u._y-h._y)>500}))return h}return null}'
            'var h1=pick(H*0.5),h2;if(h1)used.push(h1);h2=pick(Math.max(H*0.75,h1?h1._y+500:0));if(h2)used.push(h2);'
            '[["2889282866",h1],["5978480631",h2]].forEach(function(p){var a=box(p[0]);(p[1]?p[1].parentNode.insertBefore(a,p[1]):last.parentNode.insertBefore(a,last));try{(adsbygoogle=window.adsbygoogle||[]).push({})}catch(e){}})}'
            'if(document.readyState==="complete")place();else addEventListener("load",place)})();</script><!--/cbadbottom-->') % (LABEL[lang], LABEL[lang], json.dumps(LABEL[lang], ensure_ascii=False))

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
