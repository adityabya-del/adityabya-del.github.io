#!/usr/bin/env python3
"""Build /railway-rules/ (1 Jan 2027, owner's instruction): Indian Railways ticket rules in one
user-friendly page, every rule with its own anchor, on-page search, FAQPage markup.

Only rules found on official pages (IRCTC, Indian Railways, PIB, Gazette of India) are shown.
A viral "Ticket Rules 2027" post listed the OLD 48/12/4-hour cancellation windows and an
8-hour chart; the official 2026 rules (72/24/8 hours, charts 9-18 hours before departure)
are shown instead, with a note. Template: a guide page (head, top bar, footer).

Usage: python3 tools/build_rules_page.py   (then run the language chain in CLAUDE.md)
"""
import os, re, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, 'guides/advance-reservation-period-60-days/index.html')
OUT = os.path.join(ROOT, 'railway-rules/index.html')
URL = 'https://clearberth.app/railway-rules/'
TITLE = 'Indian Railways ticket rules 2027: cancellation, refund, Tatkal'
DESC = ('Indian Railways ticket rules in one page: 60-day booking, Tatkal timings, chart time, '
        'cancellation charges (72, 24, 8 hours), RAC and waitlist refund, Vande Bharat Sleeper rules.')

S = {
 'pib26': ('PIB, 24 March 2026: Indian Railways announces five new reforms under Reform Express',
           'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2244597&reg=3&lang=1'),
 'nis26': ('New India Samachar (PIB), 16-30 April 2026: changes in confirmed ticket cancellation rules',
           'https://newindiasamachar.pib.gov.in/WriteReadData/flipbook/2026/Apr/2nd/English/files/basic-html/page7.html'),
 'arp': ('PIB, 17 October 2024: Advance Reservation Period cut from 120 days to 60 days w.e.f. 01.11.2024',
         'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2065879&reg=48&lang=2'),
 'tc': ('IRCTC: Terms and conditions (opening-day booking after 8 AM, Tatkal timings, Tatkal refund)',
        'https://contents.irctc.co.in/en/Terms%20and%20conditions.pdf'),
 'tq': ('IRCTC: Tatkal booking FAQ', 'https://contents.irctc.co.in/en/tatkal_faq.pdf'),
 'ref15': ('IRCTC: Refund rules and TDR filing (Railway Board authority, w.e.f. 12 November 2015)',
           'https://contents.irctc.co.in/en/REFUND%20RULES%20wef%2012-Nov-15.pdf'),
 'wl': ('IRCTC: Scheme for issue of waitlisted e-tickets', 'https://contents.irctc.co.in/en/Waitlisted_E-Ticket.html'),
 'gaz': ('Gazette of India, 16 January 2026: Railway Passengers (Cancellation of Ticket and Refund of Fare) Amendment Rules, 2026',
         'https://egazette.gov.in/WriteReadData/2026/269409.pdf'),
}

# Each rule: id, number, title, key facts (big pills), sentences (each one searchable),
# FAQ question + the visible sentence used as answer, sources.
RULES = [
 dict(id='booking-timings', n=1, t='Ticket booking timings',
      pills=[('Advance booking', '60 days'), ('General booking opens', '8:00 AM'),
             ('Tatkal (AC)', '10:00 AM'), ('Tatkal (Sleeper)', '11:00 AM')],
      p=['Reserved train tickets can be booked 60 days in advance, not counting the date of journey. This has applied since 1 November 2024.',
         'On the opening day, booking starts at 8:00 AM. The opening day is counted from the date the train leaves its first station.',
         'Tatkal booking opens one day before the journey, not counting the date of journey, from the train\u2019s first station.',
         'Tatkal for AC classes (2A, 3A, CC, EC, 3E) opens at 10:00 AM. Tatkal for non-AC classes (SL, FC, 2S) opens at 11:00 AM.',
         'Example from IRCTC: for a train leaving its first station on 2 August, Tatkal opens on 1 August.'],
      q='How many days in advance can I book a train ticket?', a=0, src=['arp', 'tc', 'tq']),
 dict(id='chart-preparation', n=2, t='Reservation chart time',
      pills=[('First chart', '9 to 18 hours before departure')],
      p=['Reservation charts are now prepared 9 to 18 hours before departure, instead of 4 hours before departure.',
         'The Ministry of Railways says early charts give waitlisted passengers time to make other travel plans.',
         'Posts saying the chart is made 8 hours before departure give an older timing.'],
      q='When is the train reservation chart prepared?', a=0, src=['pib26']),
 dict(id='cancellation-charges', n=3, t='Cancellation charges for a confirmed ticket',
      table=[('More than 72 hours before departure', 'Flat charge per passenger (see Rule 4)', 'Rest of the fare'),
             ('72 to 24 hours before departure', '25% of the fare', '75% of the fare'),
             ('24 to 8 hours before departure', '50% of the fare', '50% of the fare'),
             ('Less than 8 hours before departure', 'Whole fare', 'No refund')],
      p=['The cancellation time windows changed from 48, 12 and 4 hours to 72, 24 and 8 hours before departure.',
         'Cancelling a confirmed ticket 72 to 24 hours before departure costs 25% of the fare.',
         'Cancelling a confirmed ticket 24 to 8 hours before departure costs 50% of the fare.',
         'Cancelling a confirmed ticket less than 8 hours before departure gives no refund.',
         'Posts listing 48, 12 and 4 hours give the old rule from 2015. IRCTC\u2019s older rule pages still show those hours, so check the amount IRCTC shows before you cancel.'],
      q='What are the train ticket cancellation charges now?', a=0, src=['pib26', 'nis26', 'ref15']),
 dict(id='class-wise-charges', n=4, t='Flat cancellation charge by class',
      pills=[('1A / Executive', '\u20b9240 + GST'), ('2A / First Class', '\u20b9200 + GST'),
             ('3A / CC / 3E', '\u20b9180 + GST'), ('Sleeper', '\u20b9120'), ('Second Class (2S)', '\u20b960')],
      p=['The flat charge is per passenger: \u20b9240 for AC First and Executive Class, \u20b9200 for AC 2 Tier and First Class, \u20b9180 for AC 3 Tier, AC Chair Car and AC 3 Economy, \u20b9120 for Sleeper and \u20b960 for Second Class.',
         'GST is added to the charge for AC classes.',
         'When 25% or 50% of the fare is deducted, the deduction is never less than this flat charge.'],
      q='What is the train ticket cancellation charge for Sleeper and 3AC?', a=0, src=['ref15']),
 dict(id='rac-waitlist-refund', n=5, t='RAC and waitlisted ticket refund',
      pills=[('Clerkage per passenger', '\u20b960 (+ GST for AC)'), ('Cancel by', '30 minutes before departure')],
      p=['An RAC or waitlisted ticket can be cancelled up to 30 minutes before the train\u2019s scheduled departure, with a clerkage charge of \u20b960 per passenger, plus GST for AC classes.',
         'After that time, an RAC or waitlisted ticket gets no refund.',
         'An e-ticket that is still fully waitlisted when the chart is prepared is cancelled by IRCTC. The passengers cannot board, and the refund is credited after deducting clerkage.',
         'If only some passengers on a ticket are confirmed, all names stay on the chart. If the waitlisted passengers do not travel, a TDR is filed with a certificate from the ticket checking staff.'],
      q='How much is deducted when I cancel a waitlisted train ticket?', a=0, src=['ref15', 'wl']),
 dict(id='tatkal-rules', n=6, t='Tatkal ticket rules',
      pills=[('Confirmed Tatkal', 'No refund'), ('Waitlisted Tatkal', 'Refund with charges')],
      p=['A confirmed Tatkal ticket gets no refund when it is cancelled.',
         'A waitlisted Tatkal ticket can be cancelled, and charges are deducted as per Railway rules.',
         'Part of a Tatkal e-ticket can be cancelled: you can cancel some passengers and keep the others.',
         'Tatkal booking opens one day before the journey from the train\u2019s first station (see Rule 1).'],
      q='Do I get a refund if I cancel a Tatkal ticket?', a=0, src=['tc']),
 dict(id='vande-bharat-sleeper-amrit-bharat', n=7, t='Vande Bharat Sleeper and Amrit Bharat II trains',
      table=[('More than 72 hours before departure', '25% of the fare', '75% of the fare'),
             ('72 to 8 hours before departure', '50% of the fare', '50% of the fare'),
             ('Less than 8 hours before departure', 'Whole fare', 'No refund')],
      p=['On the Vande Bharat Sleeper Express, cancelling a confirmed ticket more than 72 hours before departure costs 25% of the fare.',
         'Cancelling 72 to 8 hours before departure costs 50% of the fare.',
         'Cancelling less than 8 hours before departure gives no refund, and there is no refund if the ticket is not cancelled up to 8 hours before departure.',
         'Reserved tickets on Amrit Bharat II Express follow the same rules as the Vande Bharat Sleeper Express.',
         'These rules came into force on 16 January 2026.'],
      q='What is the cancellation charge on Vande Bharat Sleeper and Amrit Bharat trains?', a=0, src=['gaz']),
 dict(id='train-cancelled-late-tdr', n=8, t='Train cancelled, late by 3 hours, and TDR',
      pills=[('Train cancelled', 'Full refund'), ('Train late 3+ hours', 'Full refund (if you do not travel)')],
      p=['If the railway cancels your train, the full fare of a confirmed or RAC e-ticket is refunded to the account you paid from. You do not need to cancel or file a TDR.',
         'If your train runs more than three hours late from its starting station and you do not travel, the full fare is refunded. For an e-ticket, the TDR must be filed online before the train actually leaves.',
         'The Ministry of Railways said in March 2026 that the TDR requirement for e-tickets has been removed and refunds will be processed automatically on cancellation. It gave no start date, so check what IRCTC shows for your ticket.'],
      q='Do I get a full refund if my train is cancelled or late?', a=0, src=['ref15', 'pib26']),
]

CSS = '''<style>
.rl-hero{background:linear-gradient(135deg,#0E2A44,#15365a);color:#fff;border-radius:22px;padding:26px 24px;margin:6px 0 22px}
.rl-hero h1{color:#fff;margin:0 0 8px}.rl-hero p{margin:0;color:#D6DEF0;font-size:17px}
.rl-hero .rl-date{display:inline-block;background:#F6C744;color:#1B1B1B;font-weight:700;border-radius:999px;padding:4px 12px;font-size:13px;margin-bottom:12px}
.rl-search{position:sticky;top:0;z-index:5;background:#fff;padding:10px 0 12px}
.rl-search input{width:100%;border:2px solid #3654FF;border-radius:14px;padding:14px 16px;font:500 17px Inter,system-ui,sans-serif;color:#0B1030;outline:0}
.rl-search input:focus{box-shadow:0 0 0 4px #E9EDFF}
.rl-count{font-size:14px;color:#5A6180;margin:6px 2px 0;min-height:20px}
.rl-toc{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 18px}.rl-toc a{border:1.5px solid var(--line);border-radius:999px;padding:7px 12px;font-size:14px;color:var(--ink)}.rl-toc a:hover{border-color:#3654FF;color:#3654FF}
.rl-card{border:1.5px solid var(--line);border-radius:20px;padding:20px 20px 8px;margin:0 0 18px;scroll-margin-top:90px;background:#fff}
.rl-card h2{display:flex;align-items:center;gap:12px;margin:0 0 14px;font-size:21px}
.rl-card h2 .rl-n{flex:none;background:#F6C744;color:#1B1B1B;border-radius:10px;padding:3px 10px;font-size:14px;font-weight:700}
.rl-pills{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:0 0 14px}
.rl-pills div{background:#0E2A44;border-radius:14px;padding:12px 14px;color:#fff}.rl-pills small{display:block;font-size:12.5px;color:#C5D0E6}.rl-pills b{font:700 18px var(--font-head);color:#F6C744}
.rl-t{overflow-x:auto;border-radius:14px;border:1.5px solid var(--line);margin:0 0 14px}.rl-t table{width:100%;border-collapse:collapse;font-size:15px}
.rl-t th{background:#F6C744;color:#1B1B1B;text-align:left;padding:10px 12px}.rl-t td{padding:10px 12px;border-top:1px solid var(--line);vertical-align:top}
.rl-t td:last-child{font-weight:600;color:var(--ink)}
.rl-card ul{margin:0 0 12px;padding-left:20px;display:grid;gap:8px}.rl-card li{line-height:1.55}
.rl-card .rl-src{font-size:13.5px;color:#5A6180;margin:0 0 12px}.rl-card .rl-src a{text-decoration:underline}
.rl-card .rl-link{font-size:13px;color:#3654FF;margin:0 0 12px;display:inline-block}
mark{background:#FFE58A;color:inherit;border-radius:3px;padding:0 1px}
.rl-hide{display:none}
.rl-warn{border:1.5px solid #F6C744;background:#FFF8E1;border-radius:16px;padding:14px 16px;font-size:15.5px;margin:0 0 18px}
@media(max-width:640px){.rl-hero{padding:20px 18px}.rl-card{padding:16px 14px 6px}.rl-t th,.rl-t td{padding:9px 8px;font-size:14px}}
</style>'''

JS = r'''<script>(function(){var q=document.getElementById('rlq'),cnt=document.getElementById('rlc'),cards=[].slice.call(document.querySelectorAll('.rl-card'));
cards.forEach(function(c){[].slice.call(c.querySelectorAll('li,td,th,small,b,h2 span.rl-tt')).forEach(function(e){e.dataset.o=e.innerHTML})});
function esc(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}
function run(){var v=q.value.trim().toLowerCase(),words=v.split(/\s+/).filter(function(w){return w.length>1}),shown=0;
cards.forEach(function(c){var els=[].slice.call(c.querySelectorAll('[data-o]'));els.forEach(function(e){e.innerHTML=e.dataset.o});
if(!words.length){c.classList.remove('rl-hide');shown++;return}
var txt=c.textContent.toLowerCase(),ok=words.every(function(w){return txt.indexOf(w)>-1});c.classList.toggle('rl-hide',!ok);
if(ok){shown++;var re=new RegExp('('+words.map(esc).join('|')+')','gi');els.forEach(function(e){if(!/<(a|mark)\b/i.test(e.innerHTML))e.innerHTML=e.innerHTML.replace(/(^|>)([^<]+)/g,function(m,a,b){return a+b.replace(re,'<mark>$1</mark>')})})}});
cnt.textContent=words.length?(shown?shown+' of '+cards.length+' rules match':'No rule matches. Try another word, for example refund, Tatkal or chart.'):''}
q.addEventListener('input',run);var h=new URLSearchParams(location.search).get('q');if(h){q.value=h;run()}})();</script>'''


def esc(s):
    return html.escape(s, quote=False)


def build_main():
    o = []
    o.append('<div class="crumb"><a href="/">ClearBerth</a> / Railway rules</div>')
    o.append('<section class="rl-hero"><span class="rl-date">Last checked: 1 January 2027</span>'
             '<h1>Indian Railways ticket rules 2027</h1>'
             '<p>Booking times, chart time, cancellation charges, RAC and waitlist refunds, Tatkal, Vande Bharat Sleeper and TDR. '
             'Every rule here is taken from an official IRCTC, Indian Railways, PIB or Gazette of India page, linked under each rule.</p></section>')
    o.append('<p class="rl-warn"><b>Old rules are still being shared.</b> Many "Ticket Rules 2027" posts show cancellation windows of 48, 12 and 4 hours and a chart 8 hours before departure. '
             'Those are older rules. The Ministry of Railways changed the windows to 72, 24 and 8 hours, with charts prepared 9 to 18 hours before departure. This page shows the official rules.</p>')
    o.append('<div class="rl-search"><input id="rlq" type="search" placeholder="Search the rules: refund, Tatkal, chart, waitlist, Vande Bharat..." '
             'aria-label="Search the railway rules" autocomplete="off"><p class="rl-count" id="rlc" role="status"></p></div>')
    o.append('<nav class="rl-toc" aria-label="Rules on this page">' + ''.join(
        '<a href="#%s">%d. %s</a>' % (r['id'], r['n'], esc(r['t'])) for r in RULES) + '</nav>')
    for r in RULES:
        c = ['<section class="rl-card" id="%s"><h2><span class="rl-n">Rule %d</span><span class="rl-tt">%s</span></h2>' % (r['id'], r['n'], esc(r['t']))]
        if r.get('pills'):
            c.append('<div class="rl-pills">' + ''.join('<div><small>%s</small><b>%s</b></div>' % (esc(a), esc(b)) for a, b in r['pills']) + '</div>')
        if r.get('table'):
            c.append('<div class="rl-t"><table><thead><tr><th>When you cancel</th><th>Charge</th><th>Refund</th></tr></thead><tbody>' +
                     ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % tuple(esc(x) for x in row) for row in r['table']) + '</tbody></table></div>')
        c.append('<ul>' + ''.join('<li>%s</li>' % esc(s) for s in r['p']) + '</ul>')
        c.append('<p class="rl-src">Source: ' + '; '.join('<a href="%s" rel="noopener">%s</a>' % (html.escape(S[k][1]), esc(S[k][0])) for k in r['src']) + '</p>')
        c.append('<a class="rl-link" href="#%s">Link to this rule</a></section>' % r['id'])
        o.append(''.join(c))
    o.append('<p class="note">Railway rules change. ClearBerth is not linked to IRCTC or Indian Railways. Before you cancel, check the amount IRCTC shows on the cancellation screen.</p>')
    o.append('<h2>Check your ticket in the app</h2><p>ClearBerth shows your PNR status with a berth diagram, tracks your train live and alerts you when your waitlist moves. Tickets are booked on IRCTC, not in ClearBerth.</p>')
    return '\n'.join(o)


def main():
    t = open(TPL, encoding='utf-8').read()
    # head
    t = re.sub(r'<title>.*?</title>', '<title>%s | ClearBerth</title>' % esc(TITLE), t, 1)
    t = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(DESC), t, 1)
    t = re.sub(r'<link rel="canonical" href="[^"]*">(<link rel="alternate"[^>]*>)*', '<link rel="canonical" href="%s">' % URL, t, 1)
    t = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % html.escape(TITLE), t, 1)
    t = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % html.escape(DESC), t, 1)
    t = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % URL, t, 1)
    t = t.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">', 1)
    t = re.sub(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="https://clearberth.app/shots/og.png">', t, 1) \
        if os.path.exists(os.path.join(ROOT, 'shots/og.png')) else re.sub(r'<meta property="og:image" content="[^"]*">', '', t, 1)
    # structured data: breadcrumb + FAQPage (answers are visible sentences, word for word)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', t, flags=re.S)
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "ClearBerth", "item": "https://clearberth.app/"},
        {"@type": "ListItem", "position": 2, "name": "Railway rules", "item": URL}]}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": r['q'], "acceptedAnswer": {"@type": "Answer", "text": ' '.join(r['p'][:2]) if r['n'] in (3, 8) else r['p'][r['a']]}}
        for r in RULES]}
    ld = ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(x, ensure_ascii=False) for x in (bc, faq))
    t = t.replace('</head>', CSS + '\n' + ld + '</head>', 1)
    # body: drop language bar, replace content from breadcrumb up to "More guides"
    t = re.sub(r'<!--langsw-->.*?(?=<h1|<div class="crumb")', '', t, 1, flags=re.S)
    a = t.find('<div class="crumb">') if '<div class="crumb">' in t else t.find('<h1')
    b = t.find('<h2 id="il-guides">')
    assert a > 0 and b > a
    m = re.search(r'<div class="stores">.*?</div>', t[a:b], re.S)
    stores = m.group(0) if m else ''
    t = t[:a] + build_main() + stores + '\n' + t[b:]
    t = t.replace('</body>', JS + '</body>', 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(t)
    print('wrote', OUT, len(t))


if __name__ == '__main__':
    main()
