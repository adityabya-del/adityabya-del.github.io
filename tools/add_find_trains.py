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
 '.ftb-tabs button{display:block;flex:none;white-space:nowrap;padding:15px 30px;color:#fff;font:600 17px Inter,system-ui,sans-serif;line-height:1.2;border:0;background:none;cursor:pointer}.ftb form[hidden]{display:none}'
 '.ftb-tabs button:hover{background:#18395A}.ftb-tabs button.on{background:#3E7CA8}'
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
 '@media(max-width:900px){.ftb-tabs>div{width:100%}.ftb-tabs button{padding:13px 14px;font-size:15px}.ftb-p{padding:20px 0}'
 '.ftb-row{flex-direction:column;gap:12px}.ftb-od{flex-direction:column;align-items:stretch;position:relative}'
 '.ftb-od input{flex:none;height:54px;font-size:18px;padding-right:60px}.ftb-od input+input{border-top:1px solid #E1E4E8}'
 '.ftb-sw{position:absolute;right:6px;top:30px;background:#fff;border-radius:50%;transform:rotate(90deg)}'
 '.ftb-dt,.ftb-dt input,.ftb-go{min-height:54px;height:54px}.ftb-dt span{font-size:18px}.ftb-r2{margin-top:14px}}'
 '.ftb-f{flex:2.3;display:flex;align-items:center;background:#fff;min-height:62px}.ftb-f input{flex:1;min-width:0;border:0;outline:0;background:none;padding:0 18px;height:62px;font:400 20px Inter,system-ui,sans-serif;color:#1B1B1B}'
 '.ftb-sel{flex:1.2;flex-direction:column;align-items:stretch;justify-content:center;padding:4px 14px}.ftb-sel span{font-size:13px;color:#5A6068}.ftb-sel select{border:0;outline:0;background:none;font:400 18px Inter,system-ui,sans-serif;color:#1B1B1B;height:30px;cursor:pointer}'
 '.ftb-pp .ftb-err,.ftb-pl .ftb-err{margin-top:14px}@media(max-width:900px){.ftb-f{min-height:54px}.ftb-f input{height:54px;font-size:18px}}'
 '@media(max-width:560px){.ftb-tabs button{flex:1 1 0;white-space:normal;padding:12px 6px;font-size:14px;line-height:1.25;text-align:center}}'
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
location.href=f.dataset.home+'?from='+x+'&to='+y+'&date='+d.value+'&quota='+f.elements.quota.value+'#check'});
var tabs=b.querySelectorAll('.ftb-tabs button'),forms=b.querySelectorAll('.ftb-p form');
Array.prototype.forEach.call(tabs,function(tb){tb.addEventListener('click',function(){Array.prototype.forEach.call(tabs,function(o){var on=o===tb;o.classList.toggle('on',on);o.setAttribute('aria-selected',on?'true':'false')});
Array.prototype.forEach.call(forms,function(fm){fm.hidden=fm.dataset.p!==tb.dataset.p})})});
function used(k){try{var u=+localStorage.getItem(k);return u&&Date.now()-u<864e5}catch(x){return false}}
var pf=b.querySelector('.ftb-pp'),lf=b.querySelector('.ftb-pl');
[[pf,'cbPnrAt'],[lf,'cbLiveAt']].forEach(function(z){if(z[0]&&used(z[1])){var g=z[0].querySelector('.ftb-go'),er=z[0].querySelector('.ftb-err');g.disabled=true;g.classList.add('used');er.textContent=z[0].dataset.app;er.classList.add('ok')}});
if(pf)pf.addEventListener('submit',function(ev){ev.preventDefault();var v=pf.elements.pnr.value.replace(/\D/g,''),er=pf.querySelector('.ftb-err');if(v.length!==10){er.textContent=pf.dataset.err;return}er.textContent='';location.href=pf.dataset.home+'?pnr='+v+'#check'});
if(lf)lf.addEventListener('submit',function(ev){ev.preventDefault();var v=lf.elements.train.value.trim(),er=lf.querySelector('.ftb-err');if(!v){er.textContent=lf.dataset.err;return}er.textContent='';location.href=lf.dataset.home+'?train='+encodeURIComponent(v)+'&start='+lf.elements.start.value+'#check'})
})();</script>"""

GREEN = ('<style id="ck-green">'
 '.check-top{padding:0 0 18px!important;background:none!important}'
 '.check-top .check-head,.check-top .check-hint{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'
 '.check-top .check-card{position:relative;left:50%;width:100vw;max-width:none;margin:0 0 0 -50vw;border:0!important;border-radius:0!important;box-shadow:none!important;background:#EEF0F2;overflow:visible}'
 '.check-top .check-tabs{display:flex;gap:0;padding:0 max(16px,calc((100vw - 1200px)/2))!important;background:#0E2A44!important;border:0!important;overflow-x:auto;scrollbar-width:none}'
 '.check-top .check-tabs::-webkit-scrollbar{display:none}'
 '.check-top .check-tabs button{flex:none;border-radius:0!important;padding:15px 30px;color:#fff!important;font:600 17px Inter,system-ui,sans-serif;background:none;box-shadow:none!important;white-space:nowrap}'
 '.check-top .check-tabs button:hover{background:#18395A}.check-top .check-tabs button[aria-selected="true"]{background:#3E7CA8!important}'
 '.check-top #ck-t-seats{order:-1}.check-top #ck-t-pnr{order:0}.check-top #ck-t-live{order:1}'
 '.check-top .check-panel{background:#EEF0F2;padding:30px max(16px,calc((100vw - 1200px)/2))!important}'
 '.check-top .ck-form .field{border:0!important;border-radius:0!important;box-shadow:none!important;background:#fff;min-height:62px;justify-content:center;position:relative}'
 '.check-top .ck-form .field:focus-within{outline:3px solid #3E7CA8;outline-offset:2px}'
 '.check-top .ck-form .btn-coral{background:#138808!important;border-radius:0!important;animation:none!important;box-shadow:none!important;min-height:62px;color:#fff;font:600 17px Inter,system-ui,sans-serif;text-transform:uppercase}'
 'html[lang=en] .check-top .ck-form .btn-coral{letter-spacing:.12em}.check-top .ck-form .btn-coral:hover{background:#0F6E06!important}'
 '.check-top .ck-form-seats{grid-template-columns:2fr 2fr 1.3fr 1.2fr 1.4fr}.check-top .ck-form-seats .btn{grid-column:auto}'
 '.check-top .ck-out{max-width:1200px;margin-left:auto;margin-right:auto}'
 '@media(max-width:900px){.check-top .check-tabs button{padding:13px 14px;font-size:15px}.check-top .check-panel{padding:20px 16px!important}'
 '.check-top .ck-form-seats{grid-template-columns:1fr 1fr}.check-top .ck-form-seats .btn{grid-column:1/-1}.check-top .ck-form .field,.check-top .ck-form .btn-coral{min-height:54px}}'
 '@media(max-width:560px){.check-top .ck-form,.check-top .ck-form-seats{grid-template-columns:1fr}.check-top .check-tabs{padding:0!important}.check-top .check-tabs button{flex:1 1 0;white-space:normal;padding:12px 6px;font-size:14px;line-height:1.25;text-align:center}}'
 '.check-top .ck-form .btn-coral{white-space:nowrap}'
 '.ftb-sug{position:absolute;z-index:60;background:#fff;border:1px solid #C9CFE0;border-radius:8px;box-shadow:0 10px 24px rgba(0,0,0,.18);max-height:320px;overflow:auto;left:0;right:0;top:100%}.ftb-sug[hidden]{display:none}'
 '.ftb-sug button{display:block;width:100%;text-align:left;padding:12px 14px;border:0;border-bottom:1px solid #EEF0F6;background:none;font:500 15px Inter,system-ui,sans-serif;color:#0B1030;cursor:pointer}.ftb-sug button:hover{background:#EEF2FF}'
 '</style>')
OLD_GREEN = re.compile(r'<style id="ck-green">.*?</style>', re.S)

# On the pages with their own checker (9 home pages, Train kahan hai pages, PNR status pages):
# opens the right tab from ?from=&to=&date=&quota= / ?pnr= / ?train=&start= (sent by the green
# band on every other page) and runs the check; home pages open on Find trains; station name
# suggestions for the From/To boxes.
HOME_JS = r"""<!--findtrains-home--><script>(function(){try{var HOME=__HOME__,q=new URLSearchParams(location.search);function $(i){return document.getElementById(i)}
function sub(F){setTimeout(function(){if(F.requestSubmit)F.requestSubmit();else F.querySelector('[type=submit]').click()},300)}
function go(){var c=$('check'),f=q.get('from'),t=q.get('to'),d=q.get('date'),k=q.get('quota'),p=q.get('pnr'),tr=q.get('train'),s=q.get('start');
if(p&&/^\d{10}$/.test(p)&&$('ckPnrForm')){$('ck-t-pnr').click();$('ckPnr').value=p;if(c)c.scrollIntoView();sub($('ckPnrForm'));return}
if(tr&&$('ckLiveForm')){$('ck-t-live').click();$('ckTrain').value=tr.slice(0,40);if(s&&/^[012]$/.test(s))$('ckStart').value=s;if(c)c.scrollIntoView();sub($('ckLiveForm'));return}
if(f&&t&&d&&/^[A-Z]{2,5}$/.test(f)&&/^[A-Z]{2,5}$/.test(t)&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&$('ckSeatsForm')){$('ck-t-seats').click();$('ckFrom').value=f;$('ckTo').value=t;var D=$('ckDate');D.value=d;D.dispatchEvent(new Event('change'));if(k&&/^(GN|TQ|PT|LD|SS)$/.test(k))$('ckQuota').value=k;if(c)c.scrollIntoView();sub($('ckSeatsForm'));return}
}
var st=null;function load(cb){if(st){cb();return}fetch('/search-index.json').then(function(r){return r.json()}).then(function(j){st=j.s||[];cb()}).catch(function(){})}
['ckFrom','ckTo'].forEach(function(id){var inp=$(id);if(!inp)return;inp.removeAttribute('list');inp.removeAttribute('maxlength');var fld=inp.parentNode,sg=document.createElement('div');sg.className='ftb-sug';sg.hidden=true;fld.appendChild(sg);
function show(){if(!st||!st.length){sg.hidden=true;return}var v=inp.value.trim().toLowerCase();if(v.length<2){sg.hidden=true;return}var out=[],i,x;
for(i=0;i<st.length&&out.length<8;i++){x=st[i];if(x[0].toLowerCase()===v||x[1].toLowerCase().indexOf(v)===0)out.push(x)}
for(i=0;i<st.length&&out.length<8;i++){x=st[i];if(out.indexOf(x)<0&&x[1].toLowerCase().indexOf(v)>0)out.push(x)}
if(!out.length){sg.hidden=true;return}sg.innerHTML='';out.forEach(function(x){var o=document.createElement('button');o.type='button';o.textContent=x[1]+' ('+x[0]+')';
o.addEventListener('mousedown',function(ev){ev.preventDefault()});o.addEventListener('click',function(){inp.value=x[0];sg.hidden=true});sg.appendChild(o)});sg.hidden=false}
inp.addEventListener('focus',function(){load(show)});inp.addEventListener('input',function(){load(show)});inp.addEventListener('blur',function(){setTimeout(function(){sg.hidden=true},150)})});
if(HOME&&$('ck-t-seats')&&!q.get('pnr')&&!q.get('train'))$('ck-t-seats').click();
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


def _tr(lang):
    """Texts for the PNR and Where-is-my-train panels, taken from the site's own translations."""
    keys = ['10-digit PNR', 'Check PNR', 'Train number or name', 'Train left its first station', 'Track train',
            'Today', 'Yesterday', '2 days ago']
    jkeys = ['Enter your 10-digit PNR.', 'Enter a 5-digit train number.', 'Check your PNR status in the app.', 'Track your train live in the app.']
    if lang == 'en':
        return dict(zip(keys + jkeys, keys + jkeys))
    d = os.path.join(ROOT, 'tools', 'i18n', lang)
    u = json.load(open(os.path.join(d, 'units.json'), encoding='utf-8'))
    j = json.load(open(os.path.join(d, 'js_%s.json' % lang), encoding='utf-8'))
    out = {k: u.get(k, k) for k in keys}
    out.update({k: j.get(k, k) for k in jkeys})
    return out


def extra_panels(lang, home):
    t = _tr(lang)
    a = lambda x: x.replace('"', '&quot;')
    opts = ''.join('<option value="%d">%s</option>' % (i, t[k]) for i, k in enumerate(['Today', 'Yesterday', '2 days ago']))
    return ('<form class="ftb-in ftb-pp" data-p="p" hidden novalidate data-home="%s" data-err="%s" data-app="%s">'
            '<div class="ftb-row"><div class="ftb-f"><input name="pnr" inputmode="numeric" autocomplete="off" maxlength="10" placeholder="%s" aria-label="%s"></div>'
            '<button class="ftb-go" type="submit">%s</button></div><p class="ftb-err" role="alert"></p></form>'
            '<form class="ftb-in ftb-pl" data-p="l" hidden novalidate data-home="%s" data-err="%s" data-app="%s">'
            '<div class="ftb-row"><div class="ftb-f"><input name="train" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="40" placeholder="%s" aria-label="%s"></div>'
            '<label class="ftb-f ftb-sel"><span>%s</span><select name="start">%s</select></label>'
            '<button class="ftb-go" type="submit">%s</button></div><p class="ftb-err" role="alert"></p></form>') % (
        home, a(t['Enter your 10-digit PNR.']), a(t['Check your PNR status in the app.']), a(t['10-digit PNR']), a(t['10-digit PNR']), t['Check PNR'],
        home, a(t['Enter a 5-digit train number.']), a(t['Track your train live in the app.']), a(t['Train number or name']), a(t['Train number or name']),
        t['Train left its first station'], opts, t['Track train'])


def band(lang, rel):
    s = T.get(lang, T['en'])
    pre = '' if lang == 'en' else '/' + lang
    home = pre + '/'
    live = pre + '/train-kahan-hai/'
    pnr = '/hi/pnr-status/' if lang == 'hi' else '/pnr-status/'
    opts = ''.join('<option value="%s">%s</option>' % (v, n) for v, n in zip(QV, s['q']))
    a = lambda t: t.replace('"', '&quot;')
    return ('<!--findtrains-->%s<section class="ftb" aria-label="%s"><div class="ftb-tabs"><div>'
            '<button type="button" role="tab" class="on" aria-selected="true" data-p="f">%s</button><button type="button" role="tab" aria-selected="false" data-p="p">%s</button><button type="button" role="tab" aria-selected="false" data-p="l">%s</button></div></div>'
            '<div class="ftb-p"><form class="ftb-in" data-p="f" novalidate data-home="%s" data-err="%s" data-same="%s" data-app="%s">'
            '<div class="ftb-row"><div class="ftb-od">'
            '<input name="from" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="%s" aria-label="%s">'
            '<button type="button" class="ftb-sw" aria-label="%s" title="%s">%s</button>'
            '<input name="to" autocomplete="off" autocapitalize="words" spellcheck="false" placeholder="%s" aria-label="%s"></div>'
            '<label class="ftb-dt empty"><span data-ph="%s">%s</span><input name="date" type="date" aria-label="%s"></label>'
            '<button class="ftb-go" type="submit">%s</button></div>'
            '<div class="ftb-r2"><div class="ftb-q"><label for="ftbQ">%s</label><select id="ftbQ" name="quota">%s</select></div>'
            '<p class="ftb-err" role="alert"></p></div></form>%s</div></section>%s<!--/findtrains-->') % (
        CSS, a(s['tab']), s['tab'], s['pnr'], s['live'], home, a(s['err']), a(s['same']), a(s['app']),
        a(s['fr']), a(s['fr']), a(s['swap']), a(s['swap']), SWAP_SVG, a(s['to']), a(s['to']),
        a(s['date']), s['date'], a(s['date']), s['btn'], s['quota'], opts, extra_panels(lang, home), JS)


def move_checker(n):
    """Put the checker section right after the top bar (the nav-shell div) and mark it check-top."""
    m = re.search(r'(?:<!-- live checks \(PNR / live status / seats\) -->\s*)?<section class="check[^"]*" id="check"', n)
    if not m:
        return n
    e = n.index('</section>', m.end()) + len('</section>')
    sec = n[m.start():e]
    if sec.count('<section') != 1:
        return None
    ns = n.find('<div class="nav-shell">')
    if ns < 0:
        return None
    depth = 0
    for mm in re.finditer(r'<(/?)div\b', n[ns:]):
        depth += -1 if mm.group(1) else 1
        if depth == 0:
            end = n.index('>', ns + mm.start()) + 1
            break
    sec = re.sub(r'<section class="check[^"]*"', '<section class="check check-top"', sec, count=1)
    if n[end:m.start()].strip() == '':
        return n[:m.start()] + sec + n[e:]
    rest = n[:m.start()] + n[e:]
    if m.start() < end:
        return None
    return rest[:end] + '\n' + sec + '\n' + rest[end:]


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
    n = OLD_GREEN.sub('', n)
    if '<section class="check' in n and 'id="ckPnrForm"' in n:
        n = move_checker(n)
        if n is None:
            return None
        n = n.replace('</head>', GREEN + '</head>', 1)
        n = n.replace('</body>', HOME_JS.replace('__HOME__', 'true' if is_home(rel) else 'false') + '</body>', 1)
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
