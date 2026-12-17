#!/usr/bin/env python3
"""Adds the AdSense rewarded-ad path to the 4 pages that have the PNR / live / seats gate
(index, train-kahan-hai, pnr-status, hi/pnr-status).

Off until CFG.ADSENSE_SLOT is filled in (the rewarded unit's slot id from AdSense:
Ads > By ad unit > Rewarded ads). While it is empty the old path (Google test unit) runs
exactly as before. Safe to run twice (marker /*adsense-rewarded*/).
  python3 tools/add_adsense_rewarded.py --write
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ['index.html', 'train-kahan-hai/index.html', 'pnr-status/index.html', 'hi/pnr-status/index.html']
MARK = '/*adsense-rewarded*/'

CFG_OLD = "    AD_WAIT_MS: 4000\n  };"
CFG_NEW = ("    AD_WAIT_MS: 4000,\n"
           "    ADSENSE_CLIENT: 'ca-pub-8595461358711655',\n"
           "    ADSENSE_SLOT: '',   // paste the AdSense rewarded ad-unit slot id here to switch on\n"
           "    ADSENSE_TEST: false // true = test ads (not counted, not paid)\n  };")

FN_OLD = "  // Resolves 'granted' | 'closed' (closed before the reward) | 'failopen' (no ad within 4 s).\n  function playRewarded() {\n    return new Promise(function (resolve) {"
FN_NEW = """    // """ + MARK + """ AdSense rewarded unit (beta). Same answers as playRewarded below.
  function ensureAdsenseJs() {
    if (document.querySelector('script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]')) return;
    var s = document.createElement('script');
    s.async = true; s.crossOrigin = 'anonymous';
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + CFG.ADSENSE_CLIENT;
    if (CFG.ADSENSE_TEST) s.setAttribute('data-adtest', 'on');
    document.head.appendChild(s);
  }
  function playAdsense() {
    return new Promise(function (resolve) {
      var done = false, timer = null;
      function finish(r) { if (done) return; done = true; clearTimeout(timer); resolve(r); }
      timer = setTimeout(function () { finish('failopen'); }, CFG.AD_WAIT_MS);
      try {
        ensureAdsenseJs();
        (window.adsbygoogle = window.adsbygoogle || []).push({ params: {
          google_ad_slot: CFG.ADSENSE_SLOT,
          google_ad_format: 'rewarded',
          google_ad_loaded_callback: function (ad) {
            if (!ad) return finish('failopen');
            if (done) { try { if (ad.disposeAd) ad.disposeAd(); } catch (e) {} return; }
            clearTimeout(timer);
            try {
              ad.show(function (result) {
                var st = result && result.status;
                finish(st === 'viewed' ? 'granted' : st === 'dismissed' ? 'closed' : 'failopen');
              });
            } catch (e) { finish('failopen'); }
          }
        } });
      } catch (e) { finish('failopen'); }
    });
  }
""" + FN_OLD.replace("{\n    return new Promise(function (resolve) {", "{\n    if (CFG.ADSENSE_SLOT) return playAdsense();\n    return new Promise(function (resolve) {")

write = '--write' in sys.argv
for p in PAGES:
    f = ROOT / p
    s = f.read_text()
    if MARK in s:
        print('skip (already)', p); continue
    assert s.count(CFG_OLD) == 1 and s.count(FN_OLD) == 1, p
    s = s.replace(CFG_OLD, CFG_NEW).replace(FN_OLD, FN_NEW)
    print('patched', p)
    if write: f.write_text(s)
if not write: print('dry run; add --write')
