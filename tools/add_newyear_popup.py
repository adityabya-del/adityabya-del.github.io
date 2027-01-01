#!/usr/bin/env python3
"""New Year pop-up (owner's instruction, 1 Jan 2027): a centred card with the owner-approved
Indian-Western fusion image (/shots/newyear-2027-720.webp, made in vidIQ) wishing visitors a
happy and prosperous new year. Shown on every page, once per visit, ONLY from 1 Jan 2027 00:00
to 3 Jan 2027 23:59 India time (checked in the visitor's browser). While it is open the how-to
video pop-up is hidden. Text follows the page language.

  python3 tools/add_newyear_popup.py --write      add / refresh on every page
  python3 tools/add_newyear_popup.py --remove --write   take it off every page (after 3 Jan)
Marker <!--nypop-->...<!--/nypop-->. Safe to run twice.
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {
 'en': ['Happy New Year 2027!', 'Wishing you a happy and prosperous new year, and comfortable journeys all year.', 'Team ClearBerth'],
 'hi': ['नया साल 2027 मुबारक हो!', 'आपको नए साल की ढेर सारी शुभकामनाएं। साल खुशियों और समृद्धि से भरा रहे, और हर सफर आरामदायक हो।', 'टीम ClearBerth'],
 'mr': ['नवीन वर्ष 2027 च्या हार्दिक शुभेच्छा!', 'नवीन वर्ष तुम्हाला सुखाचं आणि समृद्धीचं जावो, आणि प्रत्येक प्रवास आरामाचा होवो.', 'टीम ClearBerth'],
 'bn': ['নতুন বছর 2027-এর শুভেচ্ছা!', 'নতুন বছর আপনার জীবন সুখ আর সমৃদ্ধিতে ভরে উঠুক, প্রতিটি যাত্রা হোক আরামের।', 'টিম ClearBerth'],
 'te': ['నూతన సంవత్సర 2027 శుభాకాంక్షలు!', 'కొత్త సంవత్సరం మీకు సంతోషం, సమృద్ధి తీసుకురావాలి, ప్రతి ప్రయాణం సుఖంగా సాగాలి.', 'టీమ్ ClearBerth'],
 'gu': ['નવા વર્ષ 2027ની હાર્દિક શુભકામનાઓ!', 'નવું વર્ષ તમારા માટે સુખ અને સમૃદ્ધિ લાવે, અને દરેક મુસાફરી આરામદાયક રહે.', 'ટીમ ClearBerth'],
 'kn': ['ಹೊಸ ವರ್ಷ 2027ರ ಶುಭಾಶಯಗಳು!', 'ಹೊಸ ವರ್ಷ ನಿಮಗೆ ಸಂತೋಷ ಮತ್ತು ಸಮೃದ್ಧಿ ತರಲಿ, ಪ್ರತಿ ಪ್ರಯಾಣ ಸುಖಕರವಾಗಿರಲಿ.', 'ClearBerth ತಂಡ'],
 'ml': ['പുതുവത്സരാശംസകൾ 2027!', 'പുതുവർഷം നിങ്ങൾക്ക് സന്തോഷവും സമൃദ്ധിയും നൽകട്ടെ, ഓരോ യാത്രയും സുഖകരമാകട്ടെ.', 'ടീം ClearBerth'],
 'pa': ['ਨਵੇਂ ਸਾਲ 2027 ਦੀਆਂ ਲੱਖ-ਲੱਖ ਵਧਾਈਆਂ!', 'ਨਵਾਂ ਸਾਲ ਤੁਹਾਡੇ ਲਈ ਖ਼ੁਸ਼ੀਆਂ ਤੇ ਖ਼ੁਸ਼ਹਾਲੀ ਲੈ ਕੇ ਆਵੇ, ਅਤੇ ਹਰ ਸਫ਼ਰ ਆਰਾਮਦਾਇਕ ਹੋਵੇ।', 'ਟੀਮ ClearBerth'],
}
BLOCK = ('<!--nypop--><div id="nypop" hidden role="dialog" aria-modal="true" aria-labelledby="nypopT" '
 'style="position:fixed;inset:0;z-index:2147483600;background:rgba(5,8,30,.72);display:none;align-items:center;justify-content:center;padding:16px">'
 '<div style="position:relative;width:min(400px,100%);max-height:calc(100vh - 32px);overflow:auto;background:#0B1030;border-radius:22px;'
 'box-shadow:0 24px 60px -12px rgba(0,0,0,.6);border:2px solid #F6C744;font-family:Inter,system-ui,sans-serif;color:#fff;text-align:center">'
 '<button id="nypopX" aria-label="Close" style="position:absolute;top:10px;right:10px;width:36px;height:36px;border:0;border-radius:18px;'
 'background:rgba(11,16,48,.75);color:#fff;font-size:18px;cursor:pointer;z-index:1">&#10005;</button>'
 '<img src="/shots/newyear-2027-720.webp" srcset="/shots/newyear-2027-420.webp 420w, /shots/newyear-2027-720.webp 720w" sizes="400px" '
 'width="400" height="400" alt="" style="display:block;width:100%;height:auto;aspect-ratio:1;border-radius:20px 20px 0 0">'
 '<div style="padding:16px 20px 20px"><b id="nypopT" style="display:block;font:700 22px/1.3 Poppins,system-ui,sans-serif;color:#F6C744"></b>'
 '<span id="nypopS" style="display:block;font-size:15px;line-height:1.5;color:#E3E7FA;margin:8px 0 6px"></span>'
 '<span id="nypopB" style="display:block;font-size:14px;font-weight:600;color:#C9CFEE"></span></div></div></div>'
 '<script>(function(){var t=Date.now();if(t<Date.parse("2027-01-01T00:00:00+05:30")||t>=Date.parse("2027-01-04T00:00:00+05:30"))return;'
 'try{if(sessionStorage.getItem("cbNY27"))return;}catch(e){}'
 'var M=__M__;var l=(document.documentElement.lang||"en").slice(0,2);var m=M[l]||M.en;'
 'var d=document.getElementById("nypop");if(!d)return;document.getElementById("nypopT").textContent=m[0];'
 'document.getElementById("nypopS").textContent=m[1];document.getElementById("nypopB").textContent="\\u2014 "+m[2];'
 'var st=document.createElement("style");st.textContent="#vidpop{display:none!important}";document.head.appendChild(st);'
 'd.hidden=false;d.style.display="flex";function c(){d.hidden=true;d.style.display="none";try{sessionStorage.setItem("cbNY27","1")}catch(e){}st.remove();}'
 'document.getElementById("nypopX").onclick=c;d.addEventListener("click",function(e){if(e.target===d)c()});'
 'document.addEventListener("keydown",function(e){if(e.key==="Escape")c()});})();</script><!--/nypop-->').replace("__M__", json.dumps(T, ensure_ascii=False))


def main():
    write = '--write' in sys.argv
    remove = '--remove' in sys.argv
    n = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        if os.sep + '.git' + os.sep in f or os.sep + '_gen' + os.sep in f:
            continue
        s = open(f, encoding='utf-8').read()
        if '</body>' not in s:
            continue
        new = re.sub(r'<!--nypop-->.*?<!--/nypop-->', '', s, flags=re.S)
        if not remove:
            new = new.replace('</body>', BLOCK + '</body>', 1)
        if new != s:
            n += 1
            if write:
                open(f, 'w', encoding='utf-8').write(new)
    print(('updated' if write else 'would update'), n, 'pages')


if __name__ == '__main__':
    main()
