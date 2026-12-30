#!/usr/bin/env python3
"""Build translated copies of English pages under /<lang>/.

Usage: python3 tools/build_lang.py hi|mr [--write]

Reads the English page, swaps every text block for its translation from
tools/i18n/<lang>/units.json (keyed by the English text with tags replaced by
placeholders), translates attributes (alt, title, aria-label, placeholder,
meta description / og / twitter) from attr_<lang>.json, JSON-LD strings, and
user-visible JavaScript strings from js_<lang>.json, then rewrites links so
pages that exist in that language link to each other.

A block with no translation stays in English and is reported, so a missing
translation is visible rather than silent.
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'i18n'))
from units import runs          # noqa: E402
from ph import to_ph, from_ph   # noqa: E402

LANG = sys.argv[1] if len(sys.argv) > 1 else 'hi'
WRITE = '--write' in sys.argv
D = os.path.join(ROOT, 'tools', 'i18n', LANG)
UNITS = json.load(open(os.path.join(D, 'units.json')))
ATTR = json.load(open(os.path.join(D, 'attr_%s.json' % LANG)))
JS = json.load(open(os.path.join(D, 'js_%s.json' % LANG)))

MON = {'hi': {'January': 'जनवरी', 'February': 'फ़रवरी', 'March': 'मार्च', 'April': 'अप्रैल', 'May': 'मई', 'June': 'जून',
              'July': 'जुलाई', 'August': 'अगस्त', 'September': 'सितंबर', 'October': 'अक्टूबर', 'November': 'नवंबर', 'December': 'दिसंबर'},
       'mr': {'January': 'जानेवारी', 'February': 'फेब्रुवारी', 'March': 'मार्च', 'April': 'एप्रिल', 'May': 'मे', 'June': 'जून',
              'July': 'जुलै', 'August': 'ऑगस्ट', 'September': 'सप्टेंबर', 'October': 'ऑक्टोबर', 'November': 'नोव्हेंबर', 'December': 'डिसेंबर'},
       'bn': {'January': 'জানুয়ারি', 'February': 'ফেব্রুয়ারি', 'March': 'মার্চ', 'April': 'এপ্রিল', 'May': 'মে', 'June': 'জুন',
              'July': 'জুলাই', 'August': 'আগস্ট', 'September': 'সেপ্টেম্বর', 'October': 'অক্টোবর', 'November': 'নভেম্বর', 'December': 'ডিসেম্বর'},
       'te': {'January': 'జనవరి', 'February': 'ఫిబ్రవరి', 'March': 'మార్చి', 'April': 'ఏప్రిల్', 'May': 'మే', 'June': 'జూన్',
              'July': 'జూలై', 'August': 'ఆగస్టు', 'September': 'సెప్టెంబర్', 'October': 'అక్టోబర్', 'November': 'నవంబర్', 'December': 'డిసెంబర్'},
       'gu': {'January': 'જાન્યુઆરી', 'February': 'ફેબ્રુઆરી', 'March': 'માર્ચ', 'April': 'એપ્રિલ', 'May': 'મે', 'June': 'જૂન',
              'July': 'જુલાઈ', 'August': 'ઑગસ્ટ', 'September': 'સપ્ટેમ્બર', 'October': 'ઑક્ટોબર', 'November': 'નવેમ્બર', 'December': 'ડિસેમ્બર'},
       'kn': {'January': 'ಜನವರಿ', 'February': 'ಫೆಬ್ರವರಿ', 'March': 'ಮಾರ್ಚ್', 'April': 'ಏಪ್ರಿಲ್', 'May': 'ಮೇ', 'June': 'ಜೂನ್',
              'July': 'ಜುಲೈ', 'August': 'ಆಗಸ್ಟ್', 'September': 'ಸೆಪ್ಟೆಂಬರ್', 'October': 'ಅಕ್ಟೋಬರ್', 'November': 'ನವೆಂಬರ್', 'December': 'ಡಿಸೆಂಬರ್'},
       'ml': {'January': 'ജനുവരി', 'February': 'ഫെബ്രുവരി', 'March': 'മാർച്ച്', 'April': 'ഏപ്രിൽ', 'May': 'മേയ്', 'June': 'ജൂൺ',
              'July': 'ജൂലൈ', 'August': 'ഓഗസ്റ്റ്', 'September': 'സെപ്റ്റംബർ', 'October': 'ഒക്ടോബർ', 'November': 'നവംബർ', 'December': 'ഡിസംബർ'},
       'pa': {'January': 'ਜਨਵਰੀ', 'February': 'ਫ਼ਰਵਰੀ', 'March': 'ਮਾਰਚ', 'April': 'ਅਪ੍ਰੈਲ', 'May': 'ਮਈ', 'June': 'ਜੂਨ',
              'July': 'ਜੁਲਾਈ', 'August': 'ਅਗਸਤ', 'September': 'ਸਤੰਬਰ', 'October': 'ਅਕਤੂਬਰ', 'November': 'ਨਵੰਬਰ', 'December': 'ਦਸੰਬਰ'}}[LANG]
LOCALE = {'hi': 'hi_IN', 'mr': 'mr_IN', 'bn': 'bn_IN', 'te': 'te_IN', 'gu': 'gu_IN', 'kn': 'kn_IN', 'ml': 'ml_IN', 'pa': 'pa_IN'}[LANG]
# words used by the live-status and finder scripts
JSW = {
    'hi': {'late': "' लेट चल रही है'", 'ontime': 'समय पर', 'cancel': 'कैंसिल', 'now': 'अभी', 'dist': 'दूरी', 'about': 'लगभग ', 'km': ' किमी',
           'cols': "['स्टेशन', 'पहुँचती है', 'चलती है', 'प्लेटफ़ॉर्म']", 'where': ' कहाँ है?', 'st': 'स्टेशन', 'tr': 'ट्रेनें'},
    'mr': {'late': "' लेट धावत आहे'", 'ontime': 'वेळेवर', 'cancel': 'रद्द', 'now': 'आत्ता', 'dist': 'अंतर', 'about': 'सुमारे ', 'km': ' किमी',
           'cols': "['स्टेशन', 'पोहोचते', 'सुटते', 'प्लॅटफॉर्म']", 'where': ' कुठे आहे?', 'st': 'स्टेशन', 'tr': 'ट्रेन'},
    'bn': {'late': "' দেরিতে চলছে'", 'ontime': 'সময়মতো', 'cancel': 'বাতিল', 'now': 'এখন', 'dist': 'দূরত্ব', 'about': 'প্রায় ', 'km': ' কিমি',
           'cols': "['স্টেশন', 'পৌঁছায়', 'ছাড়ে', 'প্ল্যাটফর্ম']", 'where': ' কোথায়?', 'st': 'স্টেশন', 'tr': 'ট্রেন'},
    'te': {'late': "' ఆలస్యంగా నడుస్తోంది'", 'ontime': 'సమయానికి', 'cancel': 'రద్దు', 'now': 'ఇప్పుడు', 'dist': 'దూరం', 'about': 'సుమారు ', 'km': ' కిమీ',
           'cols': "['స్టేషన్', 'చేరుతుంది', 'బయలుదేరుతుంది', 'ప్లాట్‌ఫారమ్']", 'where': ' ఎక్కడ ఉంది?', 'st': 'స్టేషన్లు', 'tr': 'రైళ్లు'},
    'gu': {'late': "' મોડી ચાલી રહી છે'", 'ontime': 'સમયસર', 'cancel': 'રદ', 'now': 'અત્યારે', 'dist': 'અંતર', 'about': 'આશરે ', 'km': ' કિમી',
           'cols': "['સ્ટેશન', 'પહોંચે છે', 'ઊપડે છે', 'પ્લેટફૉર્મ']", 'where': ' ક્યાં છે?', 'st': 'સ્ટેશન', 'tr': 'ટ્રેનો'},
    'kn': {'late': "' ತಡವಾಗಿ ಓಡುತ್ತಿದೆ'", 'ontime': 'ಸಮಯಕ್ಕೆ ಸರಿಯಾಗಿ', 'cancel': 'ರದ್ದು', 'now': 'ಈಗ', 'dist': 'ದೂರ', 'about': 'ಸುಮಾರು ', 'km': ' ಕಿಮೀ',
           'cols': "['ನಿಲ್ದಾಣ', 'ತಲುಪುತ್ತದೆ', 'ಹೊರಡುತ್ತದೆ', 'ಪ್ಲಾಟ್‌ಫಾರ್ಮ್']", 'where': ' ಎಲ್ಲಿದೆ?', 'st': 'ನಿಲ್ದಾಣಗಳು', 'tr': 'ರೈಲುಗಳು'},
    'ml': {'late': "' വൈകി ഓടുന്നു'", 'ontime': 'സമയത്ത്', 'cancel': 'റദ്ദാക്കി', 'now': 'ഇപ്പോൾ', 'dist': 'ദൂരം', 'about': 'ഏകദേശം ', 'km': ' കിമീ',
           'cols': "['സ്റ്റേഷൻ', 'എത്തുന്നത്', 'പുറപ്പെടുന്നത്', 'പ്ലാറ്റ്‌ഫോം']", 'where': ' എവിടെ?', 'st': 'സ്റ്റേഷനുകൾ', 'tr': 'ട്രെയിനുകൾ'},
    'pa': {'late': "' ਲੇਟ ਚੱਲ ਰਹੀ ਹੈ'", 'ontime': 'ਸਮੇਂ ’ਤੇ', 'cancel': 'ਰੱਦ', 'now': 'ਹੁਣ', 'dist': 'ਦੂਰੀ', 'about': 'ਲਗਭਗ ', 'km': ' ਕਿਮੀ',
           'cols': "['ਸਟੇਸ਼ਨ', 'ਪਹੁੰਚਦੀ ਹੈ', 'ਚੱਲਦੀ ਹੈ', 'ਪਲੇਟਫ਼ਾਰਮ']", 'where': ' ਕਿੱਥੇ ਹੈ?', 'st': 'ਸਟੇਸ਼ਨ', 'tr': 'ਟ੍ਰੇਨਾਂ'},
}[LANG]

PAGES = ['index.html', 'about/index.html', 'contact/index.html', 'train-kahan-hai/index.html', 'guides/index.html'] + \
    sorted(p for p in glob.glob('guides/*/index.html', root_dir=ROOT))

PH = re.compile(r'⟦/?\d+/?⟧')


def pieces(t):
    d = {}
    for k in set(re.findall(r'⟦(\d+)⟧', t)):
        m = re.search(r'⟦%s⟧(.*?)⟦/%s⟧' % (k, k), t, re.S)
        if m:
            d[k] = m.group(1)
    return d


# phrase map: link texts and whole short units, so lists of guide titles
# ("More guides" differs per page) translate from the same pieces
PM = {}
for e, h in UNITS.items():
    pe, ph_ = pieces(e), pieces(h)
    for k, v in pe.items():
        if k in ph_ and '⟦' not in v and re.search('[A-Za-z]', v) and len(v) > 3:
            PM.setdefault(v, ph_[k])
    if '⟦' not in e:
        PM.setdefault(e, h)
# breadcrumb tails: "ClearBerth / Guides / RAC tickets"
CRUMB = {}
for e, h in UNITS.items():
    if e.startswith('⟦1⟧ClearBerth⟦/1⟧ / '):
        CRUMB[PH.sub('', e).split(' / ')[-1].strip()] = PH.sub('', h).split(' / ')[-1].strip()


def tr_unit(ph):
    if ph in UNITS:
        return UNITS[ph]
    m = re.fullmatch(r'Last checked: (\d+) (\w+) (\d{4})\. Railway rules change, so confirm on IRCTC before you book or (cancel|travel)\.', ph)
    if m and LANG == 'mr':
        d, mo, y, w = m.groups()
        return 'शेवटचं तपासलं: %s %s %s. रेल्वेचे नियम बदलत असतात, त्यामुळे %s IRCTC वर नक्की खात्री करा.' % (
            d, MON[mo], y, 'बुक किंवा रद्द करण्याआधी' if w == 'cancel' else 'बुकिंग किंवा प्रवासाआधी')
    if m and LANG == 'gu':
        d, mo, y, w = m.groups()
        return 'છેલ્લે તપાસ્યું: %s %s %s. રેલવેના નિયમ બદલાતા રહે છે, એટલે %s પહેલાં IRCTC પર ખાતરી કરો.' % (
            d, MON[mo], y, 'બુક કે રદ કરતાં' if w == 'cancel' else 'બુકિંગ કે મુસાફરી')
    if m and LANG == 'pa':
        d, mo, y, w = m.groups()
        return 'ਆਖ਼ਰੀ ਜਾਂਚ: %s %s %s. ਰੇਲਵੇ ਦੇ ਨਿਯਮ ਬਦਲਦੇ ਰਹਿੰਦੇ ਹਨ, ਇਸ ਲਈ %s ਤੋਂ ਪਹਿਲਾਂ IRCTC ’ਤੇ ਪੱਕਾ ਕਰੋ।' % (
            d, MON[mo], y, 'ਬੁੱਕ ਜਾਂ ਰੱਦ ਕਰਨ' if w == 'cancel' else 'ਬੁਕਿੰਗ ਜਾਂ ਸਫ਼ਰ')
    if m and LANG == 'ml':
        d, mo, y, w = m.groups()
        return 'അവസാനം പരിശോധിച്ചത്: %s %s %s. റെയിൽവേ നിയമങ്ങൾ മാറാറുണ്ട്, അതിനാൽ %s മുമ്പ് IRCTC-യിൽ ഉറപ്പാക്കുക.' % (
            d, MON[mo], y, 'ബുക്ക് ചെയ്യുന്നതിനോ റദ്ദാക്കുന്നതിനോ' if w == 'cancel' else 'ബുക്ക് ചെയ്യുന്നതിനോ യാത്ര ചെയ്യുന്നതിനോ')
    if m and LANG == 'kn':
        d, mo, y, w = m.groups()
        return 'ಕೊನೆಯದಾಗಿ ಪರಿಶೀಲಿಸಿದ್ದು: %s %s %s. ರೈಲ್ವೆ ನಿಯಮಗಳು ಬದಲಾಗುತ್ತಿರುತ್ತವೆ, ಹಾಗಾಗಿ %s ಮುಂಚೆ IRCTC ಯಲ್ಲಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.' % (
            d, MON[mo], y, 'ಬುಕ್ ಅಥವಾ ರದ್ದು ಮಾಡುವ' if w == 'cancel' else 'ಬುಕಿಂಗ್ ಅಥವಾ ಪ್ರಯಾಣದ')
    if m and LANG == 'te':
        d, mo, y, w = m.groups()
        return 'చివరిసారి చెక్ చేసింది: %s %s %s. రైల్వే నియమాలు మారుతుంటాయి, కాబట్టి %s ముందు IRCTCలో తప్పకుండా నిర్ధారించుకోండి.' % (
            d, MON[mo], y, 'బుక్ లేదా రద్దు చేసే' if w == 'cancel' else 'బుకింగ్ లేదా ప్రయాణానికి')
    if m and LANG == 'bn':
        d, mo, y, w = m.groups()
        return 'শেষবার দেখা হয়েছে: %s %s %s। রেলের নিয়ম বদলায়, তাই %s আগে IRCTC-তে অবশ্যই মিলিয়ে নিন।' % (
            d, MON[mo], y, 'বুক বা বাতিল করার' if w == 'cancel' else 'বুকিং বা যাত্রার')
    if m and LANG == 'hi':
        d, mo, y, w = m.groups()
        return 'आखिरी बार जाँचा गया: %s %s %s। रेलवे के नियम बदलते रहते हैं, इसलिए %s से पहले IRCTC पर ज़रूर पक्का कर लीजिए।' % (
            d, MON[mo], y, 'बुकिंग या कैंसिल करने' if w == 'cancel' else 'बुकिंग या यात्रा')
    rest = re.sub(r'⟦(\d+)⟧(.*?)⟦/\1⟧', '', ph, flags=re.S)
    if not re.search('[A-Za-z]', rest) and '⟦' in ph:
        ok = [True]

        def rep(mm):
            t = mm.group(2)
            if not re.search('[A-Za-z]', t) or '⟦' in t:
                return mm.group(0)
            if t in PM:
                return '⟦%s⟧%s⟦/%s⟧' % (mm.group(1), PM[t], mm.group(1))
            ok[0] = False
            return mm.group(0)
        r = re.sub(r'⟦(\d+)⟧(.*?)⟦/\1⟧', rep, ph, flags=re.S)
        if ok[0]:
            return r
    return PM.get(ph)


def plain(s):
    return html.unescape(PH.sub('', s)).strip()


PLAIN = {}
for e, h in UNITS.items():
    PLAIN.setdefault(plain(e), plain(h))
for k, v in CRUMB.items():
    PLAIN.setdefault(k, v)


def tr_text(t):
    """attribute / JSON-LD text"""
    u = html.unescape(t)
    for table in (ATTR, PLAIN):
        if u in table:
            return table[u]
    return None


def lang_url(path):
    """English path -> translated path, if that page exists in this language"""
    p = path.split('#')[0].split('?')[0]
    frag = path[len(p):]
    if p in ('/', ''):
        return '/%s/' % LANG + frag
    cand = '/%s%s' % (LANG, p)
    f = os.path.join(ROOT, cand.lstrip('/'), 'index.html') if cand.endswith('/') else None
    rel = p.strip('/') + '/index.html'
    if rel in PAGES or (f and os.path.exists(f)):
        return cand + frag
    return path


def page_url(rel):
    return '/' + rel[:-len('index.html')] if rel != 'index.html' else '/'


missing = {}


def build(rel):
    s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    s = re.sub(r'<!--langsw-->.*?<!--/langsw-->', '', s, flags=re.S)   # add_lang_switcher.py puts it back
    en_url = page_url(rel)
    hi_url = '/%s%s' % (LANG, en_url)
    # 1. text blocks
    out, pos = [], 0
    for a, b in runs(s):
        u = s[a:b]
        ph, tags = to_ph(u)
        t = tr_unit(ph)
        out.append(s[pos:a])
        if t is None:
            if re.search('[A-Za-z]{3}', PH.sub('', ph)):
                missing.setdefault(rel, []).append(PH.sub('', ph)[:90])
            out.append(u)
        else:
            out.append(from_ph(t, tags, u))
        pos = b
    out.append(s[pos:])
    s = ''.join(out)
    # 2. attributes (outside scripts/styles)
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', s, flags=re.S)
    for i in range(0, len(parts), 2):
        def arep(m):
            t = tr_text(m.group(2))
            return m.group(0) if t is None else ' %s="%s"' % (m.group(1), html.escape(t, quote=True))
        parts[i] = re.sub(r'\s(alt|title|aria-label|placeholder)="([^"]*[A-Za-z]{2}[^"]*)"', arep, parts[i])

        def mrep(m):
            t = tr_text(m.group(3))
            return m.group(0) if t is None else '%s%s" content="%s"' % (m.group(1), m.group(2), html.escape(t, quote=True))
        parts[i] = re.sub(r'(<meta (?:name|property)=")(description|og:title|og:description|twitter:title|twitter:description|og:image:alt)" content="([^"]*)"', mrep, parts[i])
    s = ''.join(parts)

    # 3. JSON-LD
    def ld(m):
        o = json.loads(m.group(2))

        def walk(x, k=None):
            if isinstance(x, dict):
                return {kk: walk(v, kk) for kk, v in x.items()}
            if isinstance(x, list):
                return [walk(v, k) for v in x]
            if isinstance(x, str):
                if k in ('name', 'text', 'headline', 'description', 'alternativeHeadline'):
                    t = tr_text(x)
                    return t if t is not None else x
                if k in ('item', 'url', '@id', 'mainEntityOfPage') and x.startswith('https://clearberth.app/'):
                    return 'https://clearberth.app' + lang_url(x[len('https://clearberth.app'):])
            return x
        o = walk(o)
        if isinstance(o, dict) and 'inLanguage' in o:
            o['inLanguage'] = LANG
        return m.group(1) + json.dumps(o, ensure_ascii=False) + '</script>'
    s = re.sub(r'(<script type="application/ld\+json">)(.*?)</script>', ld, s, flags=re.S)

    # 4. visible JavaScript strings (only inside plain <script> blocks)
    def jsrep(m):
        js = m.group(0)
        if 'fbq(' in js or "gtag('config'" in js or 'adsbygoogle' in js[:300]:
            return js
        for e in sorted(JS, key=len, reverse=True):
            h = JS[e]
            js = js.replace("'%s'" % e, "'%s'" % h)
            js = js.replace('"%s"' % e.replace('"', '\\"'), '"%s"' % h.replace('"', '\\"'))
        w = JSW
        js = js.replace("{ t: 'Running ' + hm(dm) + ' late'", "{ t: hm(dm) + " + w['late'])
        js = js.replace("t: dm <= 0 ? 'On time' :", "t: dm <= 0 ? '%s' :" % w['ontime'])
        js = js.replace("{ t: 'Cancelled', c: 'bad' }", "{ t: '%s', c: 'bad' }" % w['cancel'])
        js = js.replace("row(rows, 'Now', now)", "row(rows, '%s', now)" % w['now'])
        js = js.replace("row(rows, 'Distance', 'about ' + km + ' of ' + Math.round(a.total) + ' km')",
                        "row(rows, '%s', '%s' + km + ' / ' + Math.round(a.total) + '%s')" % (w['dist'], w['about'], w['km']))
        js = re.sub(r"\['Station', '[^']*', '[^']*', 'Plat\.'\]", lambda _m: w['cols'], js)
        js = js.replace("'\">Where is '+esc(e.n)+'?</a>'", "'\">'+esc(e.n)+'%s</a>'" % w['where'])
        js = js.replace('data-fh="1">Stations</h3>', 'data-fh="1">%s</h3>' % w['st']).replace('data-fh="1">Trains</h3>', 'data-fh="1">%s</h3>' % w['tr'])
        if LANG == 'hi':
            # finder links point to the Hindi train pages (there are no /mr/train/ pages)
            js = js.replace("'<a href=\"/train/'", "'<a href=\"/%s/train/'" % LANG)
        return js
    s = re.sub(r'<script>.*?</script>', jsrep, s, flags=re.S)

    # Devanagari and Bengali script need more line height and no negative letter spacing
    if LANG in ('hi', 'mr', 'bn', 'te', 'gu', 'kn', 'ml', 'pa'):
        css = ('<!--i18n-css--><style>html[lang=%s] h1,html[lang=%s] h2,html[lang=%s] h3{line-height:1.3!important;letter-spacing:0!important}'
               'html[lang=%s] body{line-height:1.7}</style><!--/i18n-css-->') % ((LANG,) * 4)
        s = s.replace('</head>', css + '</head>', 1)
    # 5. language, canonical, alternates
    s = re.sub(r'<html lang="[^"]*"', '<html lang="%s"' % LANG, s, count=1)
    s = s.replace('<link rel="canonical" href="https://clearberth.app%s">' % en_url,
                  '<link rel="canonical" href="https://clearberth.app%s">' % hi_url)
    s = re.sub(r'<meta property="og:url" content="https://clearberth.app%s">' % re.escape(en_url),
               '<meta property="og:url" content="https://clearberth.app%s">' % hi_url, s)
    s = re.sub(r'<meta property="og:locale" content="[^"]*">', '<meta property="og:locale" content="%s">' % LOCALE, s)

    # 6. links and relative assets
    def href(m):
        attr, q, v = m.group(1), m.group(2), m.group(3)
        if v.startswith(('http:', 'https:', 'mailto:', 'tel:', 'data:', 'irctcavailability:', 'intent:', '#', '//', 'javascript:')):
            if v.startswith('https://clearberth.app/') and attr == 'href' and not v.startswith('https://clearberth.app/clearberth/'):
                return '%s=%s%s%s' % (attr, q, 'https://clearberth.app' + lang_url(v[len('https://clearberth.app'):]), q)
            return m.group(0)
        if not v.startswith('/'):
            v = '/' + v            # relative asset on the home page
        if attr == 'href' and not re.search(r'\.(png|jpe?g|webp|svg|css|js|json|xml|ico|pdf|txt|mp4)(\?|$)', v):
            v = lang_url(v)
        return '%s=%s%s%s' % (attr, q, v, q)
    s = re.sub(r'\b(href|src)=(")([^"]*)"', href, s)

    def srcset(m):
        items = []
        for it in m.group(1).split(','):
            it = it.strip()
            if it and not it.startswith(('/', 'http')):
                it = '/' + it
            items.append(it)
        return 'srcset="%s"' % ', '.join(items)
    s = re.sub(r'srcset="([^"]*)"', srcset, s)
    s = re.sub(r"url\((['\"]?)(shots/)", r"url(\1/\2", s)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', s)
    alt = '<link rel="alternate" hreflang="en" href="https://clearberth.app%s"><link rel="alternate" hreflang="%s" href="https://clearberth.app%s"><link rel="alternate" hreflang="x-default" href="https://clearberth.app%s">' % (en_url, LANG, hi_url, en_url)
    s = re.sub(r'(<link rel="canonical" href="[^"]*">)', r'\1' + alt, s, count=1)
    s = add_alert_lang_notes(s)
    return s


# A note next to the alert / widget examples (27 Dec 2026, owner's choice):
# journey alerts come in the chosen language; the widget and PNR Update stay English.
ALERT_NOTE = {
    'hi': 'ऐप में हिंदी चुनने पर यात्रा के अलर्ट (बोर्डिंग, पहुँचने और प्लेटफ़ॉर्म बदलने वाले) हिंदी में आते हैं। लॉक स्क्रीन विजेट और PNR अपडेट अभी अंग्रेज़ी में हैं।',
    'bn': 'অ্যাপে বাংলা বেছে নিলে যাত্রার অ্যালার্ট (বোর্ডিং, পৌঁছানো আর প্ল্যাটফর্ম বদল) বাংলায় আসে। লক স্ক্রিন উইজেট আর PNR আপডেট এখনও ইংরেজিতে।',
    'te': 'యాప్‌లో తెలుగు ఎంచుకుంటే ప్రయాణ అలర్ట్‌లు (బోర్డింగ్, చేరుకోవడం, ప్లాట్‌ఫారమ్ మార్పు) తెలుగులో వస్తాయి. లాక్ స్క్రీన్ విడ్జెట్, PNR అప్‌డేట్ ప్రస్తుతం ఇంగ్లీష్‌లోనే ఉన్నాయి.',
    'gu': 'ઍપમાં ગુજરાતી પસંદ કરો તો મુસાફરીના અલર્ટ (બોર્ડિંગ, પહોંચવું અને પ્લેટફૉર્મ બદલાવું) ગુજરાતીમાં આવે છે. લૉક સ્ક્રીન વિજેટ અને PNR અપડેટ હાલ અંગ્રેજીમાં છે.',
    'kn': 'ಆ್ಯಪ್‌ನಲ್ಲಿ ಕನ್ನಡ ಆರಿಸಿದರೆ ಪ್ರಯಾಣದ ಅಲರ್ಟ್‌ಗಳು (ಬೋರ್ಡಿಂಗ್, ತಲುಪುವುದು ಮತ್ತು ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಬದಲಾವಣೆ) ಕನ್ನಡದಲ್ಲಿ ಬರುತ್ತವೆ. ಲಾಕ್ ಸ್ಕ್ರೀನ್ ವಿಜೆಟ್ ಮತ್ತು PNR ಅಪ್‌ಡೇಟ್ ಸದ್ಯಕ್ಕೆ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿವೆ.',
    'pa': 'ਐਪ ਵਿੱਚ ਪੰਜਾਬੀ ਚੁਣਨ ’ਤੇ ਸਫ਼ਰ ਅਲਰਟ (ਬੋਰਡਿੰਗ, ਪਹੁੰਚਣਾ, ਪਲੇਟਫ਼ਾਰਮ ਬਦਲਣਾ) ਪੰਜਾਬੀ ਵਿੱਚ ਆਉਂਦੇ ਹਨ। ਲੌਕ ਸਕ੍ਰੀਨ ਵਿਜੇਟ ਅਤੇ PNR ਅਪਡੇਟ ਅਜੇ ਅੰਗਰੇਜ਼ੀ ਵਿੱਚ ਹਨ।',
    'ml': 'ആപ്പിൽ മലയാളം തിരഞ്ഞെടുത്താൽ യാത്രാ അലേർട്ടുകൾ (ബോർഡിംഗ്, എത്തിച്ചേരൽ, പ്ലാറ്റ്‌ഫോം മാറ്റം) മലയാളത്തിൽ വരും. ലോക്ക് സ്ക്രീൻ വിജറ്റും PNR അപ്ഡേറ്റും ഇപ്പോൾ ഇംഗ്ലീഷിലാണ്.',
    'mr': 'ॲपमध्ये मराठी निवडल्यावर प्रवासाचे अलर्ट (बोर्डिंग, पोहोचणं आणि प्लॅटफॉर्म बदल) मराठीत येतात. लॉक स्क्रीन विजेट आणि PNR अपडेट सध्या इंग्रजीत आहेत.',
}


def add_alert_lang_notes(s):
    note = ('<p class="alertlang" style="max-width:640px;margin:18px auto 0;padding:10px 14px;border-radius:12px;'
            'background:#FFF1EC;color:#8A2A12;font-size:15px;line-height:1.5;text-align:center">🔔 %s</p>' % ALERT_NOTE[LANG])
    # home page: after the hero, in the features band, and in the lock-screen and alert sections
    s = s.replace('</header>', note + '</header>', 1) if 'class="heropush"' in s else s
    for marker in ('aria-labelledby="paths-h"', 'id="features"', 'aria-labelledby="f2h"', 'aria-labelledby="f3h"'):
        i = s.find(marker)
        if i < 0:
            continue
        j = s.find('</section>', i)
        s = s[:j] + note + s[j:]
    # Train kahan hai: under the lock-screen card block
    i = s.find('<!--lockpromo-->')
    if i >= 0:
        j = s.find('<!--/lockpromo-->', i)
        if j >= 0:
            s = s[:j] + note + s[j:]
    return s


def main():
    n = 0
    for rel in PAGES:
        out = build(rel)
        dst = os.path.join(ROOT, LANG, rel)
        if WRITE:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'w', encoding='utf-8').write(out)
        n += 1
    print('%d pages %s' % (n, 'written' if WRITE else 'checked'))
    for k, v in missing.items():
        print('untranslated in', k, len(v))
        for x in v[:8]:
            print('   ', x)


if __name__ == '__main__':
    main()
