#!/usr/bin/env python3
"""Amtrak-style "Find trains" band under the top bar of every page (31 Dec 2026, owner's
instruction), plus hiding of empty Google ad spaces.

- Every page except the home pages (/ and /xx/): a full-width band right under the top bar,
  laid out like amtrak.com's booking box (dark tab strip, grey panel, From <-> To box,
  date box, green FIND TRAINS button, quota box below). Marker <!--findtrains-->...<!--/findtrains-->.
- FIND TRAINS opens the home page of the same language with ?from=&to=&date=&quota=#check;
  the home pages get a small script (<!--findtrains-home-->) that fills the Seats checker with
  those values, opens the Seats tab and starts the search.
- Every page (home pages too) gets Google's documented CSS that hides ad spaces AdSense left
  empty (ins.adsbygoogle[data-ad-status="unfilled"]), so no blank gap is left.

Text follows the page language. Safe to run twice (replaces its own blocks).
Must run AFTER tools/build_lang.py (it puts English back on /xx/ pages).
Usage: python3 tools/add_find_trains.py --write
"""
import os, re, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['hi', 'mr', 'bn', 'te', 'gu', 'kn', 'ml', 'pa']

T = {
 'en': dict(app='Please download the app and check in the app.', tab='Find trains', pnr='PNR status', live='Where is my train', fr='From', to='To', date='Depart Date',
            quota='Quota', q=['General', 'Tatkal', 'Premium Tatkal', 'Ladies', 'Senior citizen'], btn='Find trains',
            swap='Swap stations', err='Choose both stations from the list and a date.', same='Choose two different stations.'),
 'hi': dict(app='कृपया ऐप डाउनलोड करें और ऐप में चेक करें।', tab='ट्रेन खोजें', pnr='PNR स्टेटस', live='ट्रेन कहाँ है', fr='कहाँ से', to='कहाँ तक', date='यात्रा की तारीख',
            quota='कोटा', q=['सामान्य', 'तत्काल', 'प्रीमियम तत्काल', 'महिला', 'सीनियर सिटीजन'], btn='ट्रेन खोजें',
            swap='स्टेशन बदलें', err='लिस्ट से दोनों स्टेशन और तारीख चुनें।', same='दो अलग स्टेशन चुनें।'),
 'mr': dict(app='कृपया ॲप डाउनलोड करा आणि ॲपमध्ये तपासा.', tab='ट्रेन शोधा', pnr='PNR स्टेटस', live='ट्रेन कुठे आहे', fr='कुठून', to='कुठे', date='प्रवासाची तारीख',
            quota='कोटा', q=['सामान्य', 'तत्काळ', 'प्रीमियम तत्काळ', 'महिला', 'ज्येष्ठ नागरिक'], btn='ट्रेन शोधा',
            swap='स्टेशन अदलाबदल करा', err='यादीतून दोन्ही स्टेशन आणि तारीख निवडा.', same='दोन वेगळी स्टेशन निवडा.'),
 'bn': dict(app='অনুগ্রহ করে অ্যাপটি ডাউনলোড করুন এবং অ্যাপে দেখুন।', tab='ট্রেন খুঁজুন', pnr='PNR স্ট্যাটাস', live='ট্রেন কোথায়', fr='কোথা থেকে', to='কোথায়', date='যাত্রার তারিখ',
            quota='কোটা', q=['সাধারণ', 'তৎকাল', 'প্রিমিয়াম তৎকাল', 'মহিলা', 'প্রবীণ নাগরিক'], btn='ট্রেন খুঁজুন',
            swap='স্টেশন বদলান', err='তালিকা থেকে দুটি স্টেশন আর তারিখ বেছে নিন।', same='দুটি আলাদা স্টেশন বেছে নিন।'),
 'te': dict(app='దయచేసి యాప్ డౌన్\u200cలోడ్ చేసి, యాప్\u200cలో చెక్ చేయండి.', tab='రైళ్లు వెతకండి', pnr='PNR స్టేటస్', live='రైలు ఎక్కడ ఉంది', fr='ఎక్కడి నుంచి', to='ఎక్కడికి', date='ప్రయాణ తేదీ',
            quota='కోటా', q=['జనరల్', 'తత్కాల్', 'ప్రీమియం తత్కాల్', 'మహిళలు', 'సీనియర్ సిటిజన్'], btn='రైళ్లు వెతకండి',
            swap='స్టేషన్లు మార్చండి', err='జాబితా నుంచి రెండు స్టేషన్లు, తేదీ ఎంచుకోండి.', same='రెండు వేర్వేరు స్టేషన్లు ఎంచుకోండి.'),
 'gu': dict(app='કૃપા કરીને ઍપ ડાઉનલોડ કરો અને ઍપમાં ચેક કરો.', tab='ટ્રેન શોધો', pnr='PNR સ્ટેટસ', live='ટ્રેન ક્યાં છે', fr='ક્યાંથી', to='ક્યાં સુધી', date='મુસાફરીની તારીખ',
            quota='ક્વોટા', q=['જનરલ', 'તત્કાલ', 'પ્રીમિયમ તત્કાલ', 'મહિલા', 'સિનિયર સિટીઝન'], btn='ટ્રેન શોધો',
            swap='સ્ટેશન બદલો', err='યાદીમાંથી બંને સ્ટેશન અને તારીખ પસંદ કરો.', same='બે અલગ સ્ટેશન પસંદ કરો.'),
 'kn': dict(app='ದಯವಿಟ್ಟು ಆ್ಯಪ್ ಡೌನ್\u200cಲೋಡ್ ಮಾಡಿ ಮತ್ತು ಆ್ಯಪ್\u200cನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.', tab='ರೈಲು ಹುಡುಕಿ', pnr='PNR ಸ್ಥಿತಿ', live='ರೈಲು ಎಲ್ಲಿದೆ', fr='ಎಲ್ಲಿಂದ', to='ಎಲ್ಲಿಗೆ', date='ಪ್ರಯಾಣದ ದಿನಾಂಕ',
            quota='ಕೋಟಾ', q=['ಸಾಮಾನ್ಯ', 'ತತ್ಕಾಲ್', 'ಪ್ರೀಮಿಯಂ ತತ್ಕಾಲ್', 'ಮಹಿಳೆಯರು', 'ಹಿರಿಯ ನಾಗರಿಕರು'], btn='ರೈಲು ಹುಡುಕಿ',
            swap='ನಿಲ್ದಾಣಗಳನ್ನು ಬದಲಿಸಿ', err='ಪಟ್ಟಿಯಿಂದ ಎರಡೂ ನಿಲ್ದಾಣಗಳು ಮತ್ತು ದಿನಾಂಕ ಆಯ್ಕೆಮಾಡಿ.', same='ಎರಡು ಬೇರೆ ನಿಲ್ದಾಣಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ.'),
 'ml': dict(app='ദയവായി ആപ്പ് ഡൗൺലോഡ് ചെയ്ത് ആപ്പിൽ പരിശോധിക്കുക.', tab='ട്രെയിൻ തിരയുക', pnr='PNR സ്റ്റാറ്റസ്', live='ട്രെയിൻ എവിടെ', fr='എവിടെ നിന്ന്', to='എവിടേക്ക്', date='യാത്രാ തീയതി',
            quota='ക്വോട്ട', q=['ജനറൽ', 'തത്കാൽ', 'പ്രീമിയം തത്കാൽ', 'സ്ത്രീകൾ', 'മുതിർന്ന പൗരന്മാർ'], btn='ട്രെയിൻ തിരയുക',
            swap='സ്റ്റേഷനുകൾ മാറ്റുക', err='പട്ടികയിൽ നിന്ന് രണ്ട് സ്റ്റേഷനും തീയതിയും തിരഞ്ഞെടുക്കുക.', same='രണ്ട് വ്യത്യസ്ത സ്റ്റേഷനുകൾ തിരഞ്ഞെടുക്കുക.'),
 'pa': dict(app='ਕਿਰਪਾ ਕਰਕੇ ਐਪ ਡਾਊਨਲੋਡ ਕਰੋ ਅਤੇ ਐਪ ਵਿੱਚ ਚੈੱਕ ਕਰੋ।', tab='ਟ੍ਰੇਨ ਲੱਭੋ', pnr='PNR ਸਟੇਟਸ', live='ਟ੍ਰੇਨ ਕਿੱਥੇ ਹੈ', fr='ਕਿੱਥੋਂ', to='ਕਿੱਥੇ', date='ਸਫ਼ਰ ਦੀ ਤਾਰੀਖ਼',
            quota='ਕੋਟਾ', q=['ਜਨਰਲ', 'ਤਤਕਾਲ', 'ਪ੍ਰੀਮੀਅਮ ਤਤਕਾਲ', 'ਔਰਤਾਂ', 'ਸੀਨੀਅਰ ਸਿਟੀਜ਼ਨ'], btn='ਟ੍ਰੇਨ ਲੱਭੋ',
            swap='ਸਟੇਸ਼ਨ ਬਦਲੋ', err='ਲਿਸਟ ਵਿੱਚੋਂ ਦੋਵੇਂ ਸਟੇਸ਼ਨ ਅਤੇ ਤਾਰੀਖ਼ ਚੁਣੋ।', same='ਦੋ ਵੱਖਰੇ ਸਟੇਸ਼ਨ ਚੁਣੋ।'),
}
QV = ['GN', 'TQ', 'PT', 'LD', 'SS']

HIDE_UNFILLED = '<style id="ad-unfilled-css">ins.adsbygoogle[data-ad-status="unfilled"]{display:none!important}</style>'

CSS = ('<style>'
 'html{overflow-x:clip}'
 '.ftb{position:relative;left:50%;width:100vw;margin:0 0 22px -50vw;font-family:Inter,system-ui,-apple-system,sans-serif;text-align:left}'
 '.ftb *{box-sizing:border-box}'
 '.ftb-tabs{background:#0E2A44}.ftb-tabs>div,.ftb-in{width:min(1200px,100% - 32px);margin:0 auto}'
 '.ftb-tabs>div{display:flex;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.ftb-tabs>div::-webkit-scrollbar{display:none}'
 '.ftb-tabs a{display:block;flex:none;white-space:nowrap;padding:15px 30px;color:#fff;font-weight:600;font-size:17px;text-decoration:none;line-height:1.2}'
 '.ftb-tabs a:hover{background:#18395A}.ftb-tabs a.on{background:#3E7CA8}'
 '.ftb-p{background:#EEF0F2;padding:34px 0 30px}'
 '.ftb-row{display:flex;gap:18px;align-items:stretch}.ftb-row>*{min-width:0}.ftb-dt input{min-width:0}'
 '.ftb-od{flex:2.3;display:flex;align-items:center;background:#fff;min-height:62px;position:relative}'
 '.ftb-od input{flex:1;min-width:0;border:0;outline:0;background:none;padding:0 18px;height:62px;font:400 20px Inter,system-ui,sans-serif;color:#1B1B1B}'
 '.ftb input::placeholder{color:#8A8F96;opacity:1}'
 '.ftb-sw{flex:none;width:48px;height:48px;border:0;background:none;cursor:pointer;color:#1B2A3A;display:flex;align-items:center;justify-content:center}'
 '.ftb-dt{flex:1.1;position:relative;background:#fff;min-height:62px;display:flex;align-items:center}'
 '.ftb-dt span{position:absolute;left:22px;font-size:20px;color:#1B1B1B;pointer-events:none}.ftb-dt.empty span{color:#8A8F96}'
 '.ftb-dt input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;border:0;font-size:16px}'
 '.ftb-dt:focus-within{outline:3px solid #3E7CA8;outline-offset:2px}'
 '.ftb-dt::after{content:"";position:absolute;right:18px;width:20px;height:20px;pointer-events:none;background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%231B2A3A%27 stroke-width=%272%27%3E%3Crect x=%273%27 y=%275%27 width=%2718%27 height=%2716%27 rx=%272%27/%3E%3Cpath d=%27M3 10h18M8 3v4M16 3v4%27/%3E%3C/svg%3E") center/contain no-repeat}'
 
 '.ftb-go{flex:.85;min-height:62px;border:0;background:#138808;color:#fff;font:600 17px Inter,system-ui,sans-serif;text-transform:uppercase;cursor:pointer;padding:0 18px}html[lang=en] .ftb-go{letter-spacing:.12em}'
 '.ftb-go:hover{background:#0F6E06}.ftb-go.used{opacity:.4;filter:grayscale(.7);cursor:not-allowed;pointer-events:none}'
 '.ftb-err.ok{color:#fff;background:#00A651;padding:9px 14px;font-weight:600}'
 '.ftb-r2{display:flex;gap:16px;align-items:center;margin-top:22px;flex-wrap:wrap}'
 '.ftb-q{display:flex;align-items:center;gap:10px;background:#fff;padding:0 14px;height:48px}'
 '.ftb-q label{font-size:17px;color:#3A4048}'
 '.ftb-q select{border:0;outline:0;background:none;font:400 17px Inter,system-ui,sans-serif;color:#1B1B1B;height:46px;cursor:pointer}'
 '.ftb-err{color:#B3261E;font-size:15px;margin:0}'
 '.ftb input:focus-visible,.ftb select:focus-visible,.ftb button:focus-visible,.ftb a:focus-visible{outline:3px solid #3E7CA8;outline-offset:2px}'
 '@media(max-width:900px){.ftb-tabs>div{width:100%}.ftb-tabs a{padding:13px 14px;font-size:15px}.ftb-p{padding:20px 0}'
 '.ftb-row{flex-direction:column;gap:12px}.ftb-od{flex-direction:column;align-items:stretch;position:relative}'
 '.ftb-od input{flex:none;height:54px;font-size:18px;padding-right:60px}.ftb-od input+input{border-top:1px solid #E1E4E8}'
 '.ftb-sw{position:absolute;right:6px;top:30px;background:#fff;border-radius:50%;transform:rotate(90deg)}'
 '.ftb-dt,.ftb-dt input,.ftb-go{min-height:54px;height:54px}.ftb-dt span{font-size:18px}.ftb-r2{margin-top:14px}}'
 '.ftb-sug{position:absolute;z-index:60;background:#fff;border:1px solid #C9CFE0;border-radius:8px;box-shadow:0 10px 24px rgba(0,0,0,.18);max-height:320px;overflow:auto}.ftb-sug[hidden]{display:none}'
 '.ftb-sug button{display:block;width:100%;text-align:left;padding:12px 14px;border:0;border-bottom:1px solid #EEF0F6;background:none;font:500 15px Inter,system-ui,sans-serif;color:#0B1030;cursor:pointer}.ftb-sug button:hover{background:#EEF2FF}'
 '</style>')

SWAP_SVG = ('<svg width="34" height="34" viewBox="0 0 34 34" fill="none" stroke="currentColor" stroke-width="2.4" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 11h22M22 5l6 6-6 6"/>'
            '<path d="M28 23H6M12 17l-6 6 6 6"/></svg>')

JS = r"""<script>(function(){var b=document.currentScript.previousElementSibling;if(!b||!b.classList.contains('ftb'))return;
var f=b.querySelector('form'),a=f.elements.from,c=f.elements.to,d=f.elements.date,dw=d.parentNode,e=b.querySelector('.ftb-err'),st=null;
var od=b.querySelector('.ftb-od'),sg=document.createElement('div');sg.className='ftb-sug';sg.hidden=true;od.appendChild(sg);
function show(inp){if(!st||!st.length){sg.hidden=true;return}var q=inp.value.trim().toLowerCase();if(q.length<2){sg.hidden=true;return}var out=[],i,x;
for(i=0;i<st.length&&out.length<8;i++){x=st[i];if(x[0].toLowerCase()===q||x[1].toLowerCase().indexOf(q)===0)out.push(x)}
for(i=0;i<st.length&&out.length<8;i++){x=st[i];if(out.indexOf(x)<0&&x[1].toLowerCase().indexOf(q)>0)out.push(x)}
if(!out.length){sg.hidden=true;return}sg.innerHTML='';out.forEach(function(x){var o=document.createElement('button');o.type='button';o.textContent=x[1]+' ('+x[0]+')';
o.addEventListener('mousedown',function(ev){ev.preventDefault()});o.addEventListener('click',function(){inp.value=x[1]+' ('+x[0]+')';sg.hidden=true});sg.appendChild(o)});
var R=od.getBoundingClientRect(),r=inp.getBoundingClientRect();sg.style.left=(r.left-R.left)+'px';sg.style.top=(r.bottom-R.top)+'px';sg.style.width=r.width+'px';sg.hidden=false}
function load(){if(st)return;st=[];fetch('/search-index.json').then(function(r){return r.json()}).then(function(j){st=j.s||[];var ae=document.activeElement;if(ae===a||ae===c)show(ae)}).catch(function(){})}
[a,c].forEach(function(inp){inp.addEventListener('focus',function(){load();show(inp)});inp.addEventListener('input',function(){show(inp)});inp.addEventListener('blur',function(){setTimeout(function(){sg.hidden=true},150)})});
function code(v){v=(v||'').trim();var m=v.match(/\(([A-Za-z]{2,5})\)\s*$/);if(m)return m[1].toUpperCase();if(/^[A-Za-z]{2,5}$/.test(v)){var u=v.toUpperCase();if(!st||!st.length||st.some(function(s){return s[0]===u}))return u}
var l=v.toLowerCase();if(st)for(var i=0;i<st.length;i++)if(st[i][1].toLowerCase()===l)return st[i][0];return ''}
var sp=dw.querySelector('span');function dd(){var v=d.value,m=v.match(/^(\d{4})-(\d{2})-(\d{2})$/);dw.classList.toggle('empty',!m);sp.textContent=m?m[3]+'/'+m[2]+'/'+m[1]:sp.dataset.ph}
d.addEventListener('click',function(){try{d.showPicker&&d.showPicker()}catch(x){}});d.addEventListener('input',dd);d.addEventListener('change',dd);dd();
try{var u=+localStorage.getItem('cbSearchAt');if(u&&Date.now()-u<864e5){var g=b.querySelector('.ftb-go');g.disabled=true;g.classList.add('used');e.textContent=f.dataset.app;e.classList.add('ok')}}catch(x){}
var t=new Date(),p=function(n){return(n<10?'0':'')+n};d.min=t.getFullYear()+'-'+p(t.getMonth()+1)+'-'+p(t.getDate());
b.querySelector('.ftb-sw').addEventListener('click',function(){var x=a.value;a.value=c.value;c.value=x});
f.addEventListener('submit',function(ev){ev.preventDefault();var x=code(a.value),y=code(c.value);
if(!x||!y||!d.value){e.textContent=f.dataset.err;return}if(x===y){e.textContent=f.dataset.same;return}e.textContent='';
location.href=f.dataset.home+'?from='+x+'&to='+y+'&date='+d.value+'&quota='+f.elements.quota.value+'#check'})})();</script>"""

HOME_JS = r"""<!--findtrains-home--><script>(function(){try{var q=new URLSearchParams(location.search),f=q.get('from'),t=q.get('to'),d=q.get('date'),k=q.get('quota');
if(!f||!t||!d||!/^[A-Z]{2,5}$/.test(f)||!/^[A-Z]{2,5}$/.test(t)||!/^\d{4}-\d{2}-\d{2}$/.test(d))return;
function go(){var F=document.getElementById('ckSeatsForm');if(!F)return;document.getElementById('ckFrom').value=f;document.getElementById('ckTo').value=t;
var D=document.getElementById('ckDate');D.value=d;D.dispatchEvent(new Event('change'));if(k&&/^(GN|TQ|PT|LD|SS)$/.test(k))document.getElementById('ckQuota').value=k;
var tb=document.getElementById('ck-t-seats');if(tb)tb.click();var s=document.getElementById('check');if(s)s.scrollIntoView();
setTimeout(function(){if(F.requestSubmit)F.requestSubmit();else F.querySelector('[type=submit]').click()},300)}
if(document.readyState==='complete')go();else window.addEventListener('load',go)}catch(e){}})();</script><!--/findtrains-home-->"""


# Indian date style (DD/MM/YYYY) for the checkers' own date box (#ckDate on the home, PNR
# and Train kahan hai pages): the browser box stays on top, invisible, and opens the calendar.
INDATE = r"""<!--indate--><style>.ckd-in{position:absolute!important;inset:0;opacity:0;cursor:pointer;width:100%!important;height:100%}.ckd-show{display:block;font:600 18px var(--font-head,Poppins,sans-serif);color:var(--ink,#0B1030);padding:2px 0;min-height:1.5em}.ckd-show.e{color:#A4AAC4;font-weight:500}</style><script>(function(){var d=document.getElementById('ckDate');if(!d||d.dataset.ind)return;d.dataset.ind=1;var f=d.parentNode;f.style.position='relative';var s=document.createElement('span');s.className='ckd-show';s.setAttribute('aria-hidden','true');f.insertBefore(s,d.nextSibling);d.classList.add('ckd-in');
var P=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value');function up(){var m=(P.get.call(d)||'').match(/^(\d{4})-(\d{2})-(\d{2})$/);s.textContent=m?m[3]+'/'+m[2]+'/'+m[1]:'DD/MM/YYYY';s.classList.toggle('e',!m)}
try{Object.defineProperty(d,'value',{configurable:true,get:function(){return P.get.call(d)},set:function(v){P.set.call(d,v);up()}})}catch(e){}
d.addEventListener('input',up);d.addEventListener('change',up);d.addEventListener('click',function(){try{d.showPicker&&d.showPicker()}catch(e){}});up()})();</script><!--/indate-->"""
OLD_INDATE = re.compile(r'<!--indate-->.*?<!--/indate-->', re.S)

OLD = re.compile(r'<!--findtrains-->.*?<!--/findtrains-->', re.S)
OLD_HOME = re.compile(r'<!--findtrains-home-->.*?<!--/findtrains-home-->', re.S)
OLD_HIDE = re.compile(r'<style id="ad-unfilled-css">.*?</style>', re.S)


def band(lang, rel):
    s = T.get(lang, T['en'])
    pre = '' if lang == 'en' else '/' + lang
    home = pre + '/'
    live = pre + '/train-kahan-hai/'
    pnr = '/hi/pnr-status/' if lang == 'hi' else '/pnr-status/'
    opts = ''.join('<option value="%s">%s</option>' % (v, n) for v, n in zip(QV, s['q']))
    a = lambda t: t.replace('"', '&quot;')
    return ('<!--findtrains-->%s<section class="ftb" aria-label="%s"><div class="ftb-tabs"><div>'
            '<a class="on" href="%s#check">%s</a><a href="%s">%s</a><a href="%s">%s</a></div></div>'
            '<div class="ftb-p"><form class="ftb-in" novalidate data-home="%s" data-err="%s" data-same="%s" data-app="%s">'
            '<div class="ftb-row"><div class="ftb-od">'
            '<input name="from" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="%s" aria-label="%s">'
            '<button type="button" class="ftb-sw" aria-label="%s" title="%s">%s</button>'
            '<input name="to" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="%s" aria-label="%s"></div>'
            '<label class="ftb-dt empty"><span data-ph="%s">%s</span><input name="date" type="date" aria-label="%s"></label>'
            '<button class="ftb-go" type="submit">%s</button></div>'
            '<div class="ftb-r2"><div class="ftb-q"><label for="ftbQ">%s</label><select id="ftbQ" name="quota">%s</select></div>'
            '<p class="ftb-err" role="alert"></p></div></form></div></section>%s<!--/findtrains-->') % (
        CSS, a(s['tab']), home, s['tab'], pnr, s['pnr'], live, s['live'], home, a(s['err']), a(s['same']), a(s['app']),
        a(s['fr']), a(s['fr']), a(s['swap']), a(s['swap']), SWAP_SVG, a(s['to']), a(s['to']),
        a(s['date']), s['date'], a(s['date']), s['btn'], s['quota'], opts, JS)


def is_home(rel):
    return rel == 'index.html' or any(rel == l + '/index.html' for l in LANGS)


def process(path, rel):
    s = open(path, encoding='utf-8').read()
    n = OLD_HIDE.sub('', OLD_HOME.sub('', OLD.sub('', s)))
    n = OLD_INDATE.sub('', n)
    if 'id="ckDate"' in n and '</body>' in n:
        n = n.replace('</body>', INDATE + '</body>', 1)
    if '</head>' in n:
        n = n.replace('</head>', HIDE_UNFILLED + '</head>', 1)
    lm = re.search(r'<html[^>]*\blang="([a-z]+)', n)
    lang = lm.group(1) if lm else 'en'
    if is_home(rel):
        if 'id="ckSeatsForm"' in n:
            n = n.replace('</body>', HOME_JS + '</body>', 1)
    else:
        m = re.search(r'<div class="top">', n)
        if m:
            end = n.find('</div>', m.end()) + len('</div>')
        else:
            m = re.search(r'<nav class="nav"', n)
            if not m:
                return None
            end = n.find('</nav>', m.end()) + len('</nav>')
            if n.startswith('</div>', end):
                end += len('</div>')
        n = n[:end] + band(lang, rel) + n[end:]
    return n if n != s else False


def main():
    write = '--write' in sys.argv
    changed = skipped = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in ('.git', 'tools', 'node_modules')]
        for f in fn:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
            r = process(p, rel)
            if r is None:
                skipped += 1
                continue
            if r is False:
                continue
            changed += 1
            if write:
                open(p, 'w', encoding='utf-8').write(r)
    print('changed', changed, 'no top bar', skipped, '' if write else '(dry run)')


if __name__ == '__main__':
    main()
