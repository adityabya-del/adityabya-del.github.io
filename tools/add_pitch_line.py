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

# Pop-up shown when the statement (home page h1 / top strip) is clicked (owner, 2 Jan 2027). Same texts as the app's
# pop-up (pitchPop* in app/(tabs)/index.tsx); the two buttons look like the app's ₹29 buttons and open the app store.
POP = {
 "en": [
  "PNR in waitlist or RAC?",
  "Buy the PNR Alert for ₹29 and we will tell you when your PNR is confirmed.",
  "How far is your train? How late is it?",
  "Buy the ₹29 alert and we check and tell you every 15 minutes, and every 5 minutes in the last hour before it reaches your station.",
  "Enter your PNR to start."
 ],
 "hi": [
  "PNR वेटलिस्ट या RAC में है?",
  "₹29 का PNR अलर्ट लें, PNR कन्फ़र्म होते ही हम आपको बता देंगे।",
  "ट्रेन आपके स्टेशन से कितनी दूर है, कितनी लेट है?",
  "₹29 का अलर्ट लें, हम हर 15 मिनट में देखकर बताएंगे, और स्टेशन पहुँचने से पहले के आखिरी घंटे में हर 5 मिनट में।",
  "शुरू करने के लिए अपना PNR डालें।"
 ],
 "mr": [
  "PNR वेटलिस्ट किंवा RAC मध्ये आहे?",
  "₹29 चा PNR अलर्ट घ्या, PNR कन्फर्म होताच आम्ही तुम्हाला कळवू.",
  "ट्रेन तुमच्या स्टेशनपासून किती दूर आहे, किती उशिरा आहे?",
  "₹29 चा अलर्ट घ्या, आम्ही दर 15 मिनिटांनी तपासून कळवू, आणि स्टेशनवर पोहोचण्याआधीच्या शेवटच्या तासात दर 5 मिनिटांनी.",
  "सुरू करण्यासाठी तुमचा PNR टाका."
 ],
 "bn": [
  "PNR ওয়েটলিস্ট বা RAC-এ আছে?",
  "₹29-এর PNR অ্যালার্ট নিন, PNR কনফার্ম হলেই আমরা আপনাকে জানাব।",
  "ট্রেন আপনার স্টেশন থেকে কত দূরে, কত দেরিতে?",
  "₹29-এর অ্যালার্ট নিন, আমরা প্রতি 15 মিনিটে দেখে জানাব, আর স্টেশনে পৌঁছনোর আগের শেষ এক ঘণ্টায় প্রতি 5 মিনিটে।",
  "শুরু করতে আপনার PNR দিন।"
 ],
 "te": [
  "PNR వెయిట్‌లిస్ట్ లేదా RACలో ఉందా?",
  "₹29 PNR అలర్ట్ తీసుకోండి, PNR కన్ఫర్మ్ అయిన వెంటనే మేం మీకు చెబుతాం.",
  "రైలు మీ స్టేషన్‌కు ఎంత దూరంలో ఉంది, ఎంత ఆలస్యం?",
  "₹29 అలర్ట్ తీసుకోండి, మేం ప్రతి 15 నిమిషాలకు చూసి చెబుతాం, స్టేషన్ చేరే ముందు చివరి గంటలో ప్రతి 5 నిమిషాలకు.",
  "మొదలుపెట్టడానికి మీ PNR ఇవ్వండి."
 ],
 "gu": [
  "PNR વેઇટલિસ્ટ કે RACમાં છે?",
  "₹29નો PNR અલર્ટ લો, PNR કન્ફર્મ થતાં જ અમે તમને જણાવીશું.",
  "ટ્રેન તમારા સ્ટેશનથી કેટલી દૂર છે, કેટલી મોડી છે?",
  "₹29નો અલર્ટ લો, અમે દર 15 મિનિટે તપાસીને જણાવીશું, અને સ્ટેશન પહોંચતા પહેલાંના છેલ્લા કલાકમાં દર 5 મિનિટે.",
  "શરૂ કરવા તમારો PNR નાખો."
 ],
 "kn": [
  "PNR ವೇಟ್‌ಲಿಸ್ಟ್ ಅಥವಾ RACನಲ್ಲಿದೆಯೇ?",
  "₹29ರ PNR ಅಲರ್ಟ್ ಪಡೆಯಿರಿ, PNR ಕನ್ಫರ್ಮ್ ಆದ ತಕ್ಷಣ ನಾವು ನಿಮಗೆ ತಿಳಿಸುತ್ತೇವೆ.",
  "ರೈಲು ನಿಮ್ಮ ನಿಲ್ದಾಣದಿಂದ ಎಷ್ಟು ದೂರದಲ್ಲಿದೆ, ಎಷ್ಟು ತಡವಾಗಿದೆ?",
  "₹29ರ ಅಲರ್ಟ್ ಪಡೆಯಿರಿ, ನಾವು ಪ್ರತಿ 15 ನಿಮಿಷಕ್ಕೆ ನೋಡಿ ತಿಳಿಸುತ್ತೇವೆ, ನಿಲ್ದಾಣ ತಲುಪುವ ಮೊದಲ ಕೊನೆಯ ಗಂಟೆಯಲ್ಲಿ ಪ್ರತಿ 5 ನಿಮಿಷಕ್ಕೆ.",
  "ಶುರು ಮಾಡಲು ನಿಮ್ಮ PNR ನಮೂದಿಸಿ."
 ],
 "ml": [
  "PNR വെയ്റ്റ്‌ലിസ്റ്റിലോ RAC-ലോ ആണോ?",
  "₹29-ന്റെ PNR അലർട്ട് എടുക്കൂ, PNR കൺഫേം ആകുമ്പോൾ ഞങ്ങൾ അറിയിക്കും.",
  "ട്രെയിൻ നിങ്ങളുടെ സ്റ്റേഷനിൽ നിന്ന് എത്ര ദൂരെയാണ്, എത്ര വൈകി?",
  "₹29-ന്റെ അലർട്ട് എടുക്കൂ, ഓരോ 15 മിനിറ്റിലും നോക്കി ഞങ്ങൾ അറിയിക്കും, സ്റ്റേഷനിൽ എത്തുന്നതിന് മുമ്പുള്ള അവസാന മണിക്കൂറിൽ ഓരോ 5 മിനിറ്റിലും.",
  "തുടങ്ങാൻ നിങ്ങളുടെ PNR നൽകൂ."
 ],
 "pa": [
  "PNR ਵੇਟਲਿਸਟ ਜਾਂ RAC ਵਿੱਚ ਹੈ?",
  "₹29 ਦਾ PNR ਅਲਰਟ ਲਓ, PNR ਕਨਫਰਮ ਹੁੰਦੇ ਹੀ ਅਸੀਂ ਤੁਹਾਨੂੰ ਦੱਸਾਂਗੇ।",
  "ਟ੍ਰੇਨ ਤੁਹਾਡੇ ਸਟੇਸ਼ਨ ਤੋਂ ਕਿੰਨੀ ਦੂਰ ਹੈ, ਕਿੰਨੀ ਲੇਟ ਹੈ?",
  "₹29 ਦਾ ਅਲਰਟ ਲਓ, ਅਸੀਂ ਹਰ 15 ਮਿੰਟ ਵਿੱਚ ਦੇਖ ਕੇ ਦੱਸਾਂਗੇ, ਅਤੇ ਸਟੇਸ਼ਨ ਪਹੁੰਚਣ ਤੋਂ ਪਹਿਲਾਂ ਦੇ ਆਖ਼ਰੀ ਘੰਟੇ ਵਿੱਚ ਹਰ 5 ਮਿੰਟ ਵਿੱਚ।",
  "ਸ਼ੁਰੂ ਕਰਨ ਲਈ ਆਪਣਾ PNR ਪਾਓ।"
 ]
}
BTN = {
 "en": [
  "Get PNR Status Alerts (₹29)",
  "Get Live Journey Alerts (₹29)"
 ],
 "hi": [
  "PNR स्थिति अलर्ट पाएं (₹29)",
  "लाइव यात्रा अलर्ट पाएं (₹29)"
 ],
 "mr": [
  "PNR स्टेटस अलर्ट मिळवा (₹29)",
  "लाइव्ह प्रवास अलर्ट मिळवा (₹29)"
 ],
 "bn": [
  "PNR স্ট্যাটাস অ্যালার্ট নিন (₹29)",
  "লাইভ যাত্রা অ্যালার্ট নিন (₹29)"
 ],
 "te": [
  "PNR స్టేటస్ అలర్ట్‌లు పొందండి (₹29)",
  "లైవ్ ప్రయాణ అలర్ట్‌లు పొందండి (₹29)"
 ],
 "gu": [
  "PNR સ્ટેટસ અલર્ટ મેળવો (₹29)",
  "લાઇવ મુસાફરી અલર્ટ મેળવો (₹29)"
 ],
 "kn": [
  "PNR ಸ್ಥಿತಿ ಅಲರ್ಟ್ ಪಡೆಯಿರಿ (₹29)",
  "ಲೈವ್ ಪ್ರಯಾಣ ಅಲರ್ಟ್ ಪಡೆಯಿರಿ (₹29)"
 ],
 "ml": [
  "PNR സ്റ്റാറ്റസ് അലേർട്ട് നേടുക (₹29)",
  "ലൈവ് യാത്രാ അലേർട്ട് നേടുക (₹29)"
 ],
 "pa": [
  "PNR ਸਟੇਟਸ ਅਲਰਟ ਲਓ (₹29)",
  "ਲਾਈਵ ਸਫ਼ਰ ਅਲਰਟ ਲਓ (₹29)"
 ]
}
POPCSS = ('<style id="cbpop-css">.cbpitch,.hero h1.cbpitch-h{cursor:pointer}.cbpitch:hover{filter:brightness(1.15)}'
  '#cbpop{position:fixed;inset:0;z-index:2147483500;background:rgba(5,8,30,.72);display:none;align-items:center;justify-content:center;padding:16px}'
  '#cbpop .cbp-card{position:relative;background:#fff;border-radius:22px;padding:18px;width:min(460px,100%);max-height:calc(100vh - 32px);overflow:auto;font-family:Inter,system-ui,sans-serif;box-shadow:0 24px 60px -12px rgba(0,0,0,.5)}'
  '#cbpop .cbp-x{position:absolute;top:8px;right:8px;width:36px;height:36px;border:0;background:none;font-size:22px;color:#5C6382;cursor:pointer}'
  '#cbpop .cbp-box{border-radius:16px;padding:16px;margin-top:14px;border:2px solid}'
  '#cbpop .cbp-p{background:#FFF1EC;border-color:#FF6B4A;margin-top:22px}#cbpop .cbp-l{background:#EEF1FF;border-color:#3654FF}'
  '#cbpop h3{margin:0;font:700 19px/1.3 "Space Grotesk",Poppins,system-ui,sans-serif}#cbpop .cbp-p h3{color:#B33417}#cbpop .cbp-l h3{color:#2238C9}'
  '#cbpop p{margin:6px 0 0;font-size:15px;line-height:1.5;color:#1B1B2F}'
  '#cbpop .cbp-b{display:block;text-align:center;margin-top:12px;padding:13px;border-radius:14px;color:#fff;font:600 15px "Space Grotesk",Poppins,system-ui,sans-serif;text-decoration:none}'
  '#cbpop .cbp-p .cbp-b{background:#FF6B4A}#cbpop .cbp-l .cbp-b{background:#3654FF}'
  '#cbpop .cbp-st{display:flex;gap:10px;justify-content:center;margin-top:16px;flex-wrap:wrap}#cbpop .cbp-st img{height:44px;width:auto;display:block}</style>')


def pop_block(lang):
    t = POP.get(lang, POP['en']); b = BTN.get(lang, BTN['en'])
    e = lambda x: x.replace('&', '&amp;').replace('<', '&lt;')
    return '<!--cbpop-->' + POPCSS + (
      '<div id="cbpop" role="dialog" aria-modal="true" aria-label="ClearBerth ₹29"><div class="cbp-card"><button class="cbp-x" type="button" aria-label="Close">&#10005;</button>'
      '<div class="cbp-box cbp-p"><h3>🎫 %s</h3><p>%s</p><a class="cbp-b cbp-store" href="https://play.google.com/store/apps/details?id=com.aditya.clearberth&amp;listing=pnr">%s</a></div>'
      '<div class="cbp-box cbp-l"><h3>🚆 %s</h3><p>%s</p><a class="cbp-b cbp-store" href="https://play.google.com/store/apps/details?id=com.aditya.clearberth&amp;listing=tracking">%s</a></div>'
      '<div class="cbp-st"><a href="https://apps.apple.com/in/app/clearberth/id6802574946"><img src="/shots/app-store-badge.svg" alt="Download on the App Store" width="132" height="44"></a>'
      '<a href="https://play.google.com/store/apps/details?id=com.aditya.clearberth"><img src="/shots/google-play-badge-300.png" alt="Get it on Google Play" width="149" height="44"></a></div></div></div>'
      '<script>(function(){var d=document.getElementById("cbpop");if(!d)return;var ios=/iPhone|iPad|iPod|Macintosh/.test(navigator.userAgent);'
      'if(ios)Array.prototype.forEach.call(d.querySelectorAll(".cbp-store"),function(a){a.href="https://apps.apple.com/in/app/clearberth/id6802574946"});'
      'function o(){d.style.display="flex"}function c(){d.style.display="none"}'
      'var h=document.querySelector(".hero h1");if(h&&!document.querySelector(".cbpitch")){h.classList.add("cbpitch-h");h.setAttribute("role","button");h.setAttribute("tabindex","0");h.addEventListener("click",o);h.addEventListener("keydown",function(ev){if(ev.key==="Enter")o()})}'
      'Array.prototype.forEach.call(document.querySelectorAll(".cbpitch"),function(x){x.setAttribute("role","button");x.setAttribute("tabindex","0");x.addEventListener("click",o);x.addEventListener("keydown",function(ev){if(ev.key==="Enter")o()})});'
      'd.querySelector(".cbp-x").addEventListener("click",c);d.addEventListener("click",function(ev){if(ev.target===d)c()});document.addEventListener("keydown",function(ev){if(ev.key==="Escape")c()})})();</script><!--/cbpop-->') % (
        e(t[0]), e(t[1]), e(b[0]), e(t[2]), e(t[3]), e(b[1]))
OLDPOP = re.compile(r'<!--cbpop-->.*?<!--/cbpop-->', re.S)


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
            new = OLDPOP.sub('', OLD.sub('', s))
            lm0 = re.search(r'<html[^>]*\blang="([a-z]+)', new)
            lang0 = lm0.group(1) if lm0 and lm0.group(1) in T else 'en'
            if '</body>' in new:
                new = new.replace('</body>', pop_block(lang0) + '</body>', 1)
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
