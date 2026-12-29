#!/usr/bin/env python3
"""Puts a small "How-to videos" pop-up on every page (26 Dec 2026, owner's instruction):
a card at the bottom of the screen pointing to /how-to-videos/ (Tatkal, Premium Tatkal,
Ladies quota, Senior citizen). Shown when a visitor arrives, once per visit (closing it or
tapping the button hides it for the rest of the visit). Not on /how-to-videos/ itself.
Hindi, Marathi, Bengali, Telugu and Gujarati pages (<html lang="hi"> / "mr" / "bn" / "te" / "gu") get their own text.

  python3 tools/add_video_popup.py --write
Safe to run twice (replaces its own block, marker <!--vidpop-->...<!--/vidpop-->).
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = r'''<!--vidpop--><div id="vidpop" hidden role="dialog" aria-label="How-to videos" style="position:fixed;left:50%;transform:translateX(-50%);bottom:96px;z-index:2147483000;width:min(420px,calc(100% - 24px));background:#0B1030;color:#fff;border-radius:18px;box-shadow:0 18px 40px -10px rgba(0,0,0,.5);padding:16px 44px 16px 16px;font-family:Inter,system-ui,sans-serif;line-height:1.45"><button id="vidpopX" aria-label="Close" style="position:absolute;top:8px;right:8px;width:32px;height:32px;border:0;border-radius:16px;background:rgba(255,255,255,.14);color:#fff;font-size:17px;cursor:pointer">&#10005;</button><b id="vidpopT" style="display:block;font:600 16px Poppins,system-ui,sans-serif"></b><span id="vidpopS" style="display:block;font-size:14px;color:#C9CFEE;margin:4px 0 12px"></span><a id="vidpopA" href="/how-to-videos/" style="display:inline-block;background:#CF3A18;color:#fff;border-radius:999px;padding:10px 18px;font-weight:600;font-size:15px;text-decoration:none"></a></div><script>(function(){try{if(location.pathname.indexOf('/how-to-videos/')===0)return;if(sessionStorage.getItem('cbVidPop'))return;}catch(e){}var M={"en":["How-to videos","See how to book Tatkal, Premium Tatkal, Ladies quota and Senior citizen lower berth tickets, step by step.","Watch the videos"],"hi":["\u091f\u093f\u0915\u091f \u092c\u0941\u0915 \u0915\u0930\u0928\u093e \u0938\u0940\u0916\u0947\u0902: \u0935\u0940\u0921\u093f\u092f\u094b","\u0924\u0924\u094d\u0915\u093e\u0932, \u092a\u094d\u0930\u0940\u092e\u093f\u092f\u092e \u0924\u0924\u094d\u0915\u093e\u0932, \u0932\u0947\u0921\u0940\u091c\u093c \u0915\u094b\u091f\u093e \u0914\u0930 \u0938\u0940\u0928\u093f\u092f\u0930 \u0938\u093f\u091f\u0940\u091c\u093c\u0928 \u0932\u094b\u0905\u0930 \u092c\u0930\u094d\u0925 \u0915\u0948\u0938\u0947 \u092c\u0941\u0915 \u0915\u0930\u0947\u0902, \u0915\u0926\u092e \u0926\u0930 \u0915\u0926\u092e\u0964","\u0935\u0940\u0921\u093f\u092f\u094b \u0926\u0947\u0916\u0947\u0902"],"mr":["\u0924\u093f\u0915\u0940\u091f \u092c\u0941\u0915 \u0915\u0930\u093e\u092f\u0932\u093e \u0936\u093f\u0915\u093e: \u0935\u094d\u0939\u093f\u0921\u093f\u0913","\u0924\u0924\u094d\u0915\u093e\u0932, \u092a\u094d\u0930\u0940\u092e\u093f\u092f\u092e \u0924\u0924\u094d\u0915\u093e\u0932, \u0932\u0947\u0921\u0940\u091c \u0915\u094b\u091f\u093e \u0906\u0923\u093f \u091c\u094d\u092f\u0947\u0937\u094d\u0920 \u0928\u093e\u0917\u0930\u093f\u0915\u093e\u0902\u091a\u093e \u0932\u094b\u0905\u0930 \u092c\u0930\u094d\u0925 \u0915\u0938\u093e \u092c\u0941\u0915 \u0915\u0930\u093e\u092f\u091a\u093e, \u091f\u092a\u094d\u092a\u094d\u092f\u093e\u091f\u092a\u094d\u092a\u094d\u092f\u093e\u0928\u0947.","\u0935\u094d\u0939\u093f\u0921\u093f\u0913 \u092a\u093e\u0939\u093e"],"bn":["\u0995\u09c0\u09ad\u09be\u09ac\u09c7 \u099f\u09bf\u0995\u09bf\u099f \u09ac\u09c1\u0995 \u0995\u09b0\u09ac\u09c7\u09a8: \u09ad\u09bf\u09a1\u09bf\u0993", "\u09a4\u09ce\u0995\u09be\u09b2, \u09aa\u09cd\u09b0\u09bf\u09ae\u09bf\u09af\u09bc\u09be\u09ae \u09a4\u09ce\u0995\u09be\u09b2, \u09b2\u09c7\u09a1\u09bf\u09b8 \u0995\u09cb\u099f\u09be \u0986\u09b0 \u09b8\u09bf\u09a8\u09bf\u09af\u09bc\u09b0 \u09b8\u09bf\u099f\u09bf\u099c\u09c7\u09a8 \u09b2\u09cb\u09af\u09bc\u09be\u09b0 \u09ac\u09be\u09b0\u09cd\u09a5\u09c7\u09b0 \u099f\u09bf\u0995\u09bf\u099f \u0995\u09c0\u09ad\u09be\u09ac\u09c7 \u09ac\u09c1\u0995 \u0995\u09b0\u09ac\u09c7\u09a8, \u09a7\u09be\u09aa\u09c7 \u09a7\u09be\u09aa\u09c7 \u09a6\u09c7\u0996\u09c1\u09a8\u0964", "\u09ad\u09bf\u09a1\u09bf\u0993 \u09a6\u09c7\u0996\u09c1\u09a8"],"te":["\u0c1f\u0c3f\u0c15\u0c46\u0c1f\u0c4d \u0c0e\u0c32\u0c3e \u0c2c\u0c41\u0c15\u0c4d \u0c1a\u0c47\u0c2f\u0c3e\u0c32\u0c3f: \u0c35\u0c40\u0c21\u0c3f\u0c2f\u0c4b\u0c32\u0c41", "\u0c24\u0c24\u0c4d\u0c15\u0c3e\u0c32\u0c4d, \u0c2a\u0c4d\u0c30\u0c40\u0c2e\u0c3f\u0c2f\u0c02 \u0c24\u0c24\u0c4d\u0c15\u0c3e\u0c32\u0c4d, \u0c32\u0c47\u0c21\u0c40\u0c38\u0c4d \u0c15\u0c4b\u0c1f\u0c3e, \u0c38\u0c40\u0c28\u0c3f\u0c2f\u0c30\u0c4d \u0c38\u0c3f\u0c1f\u0c3f\u0c1c\u0c28\u0c4d \u0c32\u0c4b\u0c2f\u0c30\u0c4d \u0c2c\u0c46\u0c30\u0c4d\u0c24\u0c4d \u0c1f\u0c3f\u0c15\u0c46\u0c1f\u0c4d\u0c32\u0c41 \u0c0e\u0c32\u0c3e \u0c2c\u0c41\u0c15\u0c4d \u0c1a\u0c47\u0c2f\u0c3e\u0c32\u0c4b \u0c26\u0c36\u0c32\u0c35\u0c3e\u0c30\u0c40\u0c17\u0c3e \u0c1a\u0c42\u0c21\u0c02\u0c21\u0c3f.", "\u0c35\u0c40\u0c21\u0c3f\u0c2f\u0c4b\u0c32\u0c41 \u0c1a\u0c42\u0c21\u0c02\u0c21\u0c3f"],"gu":["\u0a9f\u0abf\u0a95\u0abf\u0a9f \u0a95\u0ac7\u0ab5\u0ac0 \u0ab0\u0ac0\u0aa4\u0ac7 \u0aac\u0ac1\u0a95 \u0a95\u0ab0\u0ab5\u0ac0: \u0ab5\u0ac0\u0aa1\u0abf\u0aaf\u0acb", "\u0aa4\u0aa4\u0acd\u0a95\u0abe\u0ab2, \u0aaa\u0acd\u0ab0\u0ac0\u0aae\u0abf\u0aaf\u0aae \u0aa4\u0aa4\u0acd\u0a95\u0abe\u0ab2, \u0ab2\u0ac7\u0aa1\u0ac0\u0a9d \u0a95\u0acd\u0ab5\u0acb\u0a9f\u0abe \u0a85\u0aa8\u0ac7 \u0ab8\u0abf\u0aa8\u0abf\u0aaf\u0ab0 \u0ab8\u0abf\u0a9f\u0ac0\u0a9d\u0aa8 \u0ab2\u0acb\u0a85\u0ab0 \u0aac\u0ab0\u0acd\u0aa5\u0aa8\u0ac0 \u0a9f\u0abf\u0a95\u0abf\u0a9f \u0a95\u0ac7\u0ab5\u0ac0 \u0ab0\u0ac0\u0aa4\u0ac7 \u0aac\u0ac1\u0a95 \u0a95\u0ab0\u0ab5\u0ac0, \u0aaa\u0a97\u0ab2\u0ac7 \u0aaa\u0a97\u0ab2\u0ac7 \u0a9c\u0ac1\u0a93.", "\u0ab5\u0ac0\u0aa1\u0abf\u0aaf\u0acb \u0a9c\u0ac1\u0a93"]},m=M[(document.documentElement.lang||'').slice(0,2)]||M.en,p=document.getElementById('vidpop');if(!p)return;document.getElementById('vidpopT').textContent=m[0];document.getElementById('vidpopS').textContent=m[1];document.getElementById('vidpopA').textContent=m[2];function done(){p.hidden=true;try{sessionStorage.setItem('cbVidPop','1')}catch(e){}}document.getElementById('vidpopX').onclick=done;document.getElementById('vidpopA').addEventListener('click',done);p.hidden=false;})();</script><!--/vidpop-->'''


def main():
    write = '--write' in sys.argv
    n = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        if os.sep + '.git' + os.sep in f or os.sep + '_gen' + os.sep in f:
            continue
        s = open(f, encoding='utf-8').read()
        if '</body>' not in s:
            continue
        new = re.sub(r'<!--vidpop-->.*?<!--/vidpop-->', '', s, flags=re.S)
        new = new.replace('</body>', BLOCK + '</body>', 1)
        if new != s:
            n += 1
            if write:
                open(f, 'w', encoding='utf-8').write(new)
    print(('updated' if write else 'would update'), n, 'pages')


if __name__ == '__main__':
    main()
