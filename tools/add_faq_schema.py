#!/usr/bin/env python3
"""Add a visible FAQ + FAQPage JSON-LD to English train, station and route pages.

Every answer is a paragraph already on the page (the page-specific facts block,
<!--uf-start-->...<!--uf-end-->), word for word, so the markup matches visible
content. Marker block <!--faq-start-->...<!--faq-end--> is inserted right after
<!--uf-end--> and replaced on re-run (safe to run twice).

Usage: python3 tools/add_faq_schema.py [--write]   (dry run without --write)
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRITE = '--write' in sys.argv
UF = re.compile(r'<!--uf-start-->(.*?)<!--uf-end-->', re.S)
OLD = re.compile(r'<!--faq-start-->.*?<!--faq-end-->\n?', re.S)


def text(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def paragraphs(block):
    return [text(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', block, re.S)]


def train_qs(no, ps):
    out = []
    for p in ps:
        if p.startswith('The fastest stretch'):
            out.append((f'What are the fastest and slowest stretches of train {no}?', p))
        elif p.startswith('At its '):
            out.append((f'How long does train {no} stand at stations?', p))
        elif p.startswith('Between midnight'):
            out.append((f'Which stops does train {no} make at night?', p))
        elif p.startswith('It reaches '):
            m = re.match(r'It reaches (.+?) at ', p)
            dest = m.group(1) if m else 'its last stop'
            out.append((f'When does train {no} reach {dest}?', p))
        elif p.startswith('ClearBerth has '):
            out.append((f'How does train {no} compare with other trains on its route?', p))
        elif p.startswith('The busiest stop'):
            out.append((f'Which is the busiest stop on the route of train {no}?', p))
    return out


def station_qs(name, ps):
    out = []
    for p in ps:
        if p.startswith('By time of day'):
            out.append((f'At what time of day do trains reach {name}?', p))
        elif p.startswith('The first scheduled arrival'):
            out.append((f'When is the first and last train at {name}?', p))
        elif p.startswith('The longest stretch'):
            out.append((f'What is the longest gap between trains at {name}?', p))
        elif p.startswith('A typical scheduled halt'):
            out.append((f'How long do trains usually stop at {name}?', p))
        elif p.startswith('The most common next stop'):
            out.append((f'Which is the most common next stop after {name}?', p))
        elif p.startswith('The longest ride on'):
            out.append((f'What is the longest ride from {name} without changing trains?', p))
    return out


def route_qs(title, ps):
    out = []
    for p in ps:
        if p.startswith('Journey times between'):
            out.append((f'How long does it take to travel {title}?', p))
        elif re.match(r'\d+ of the \d+ trains reach', p):
            out.append((f'Do trains from {title} arrive the same day?', p))
        elif p.startswith('The earliest arrival'):
            out.append((f'When are the earliest and latest arrivals on {title}?', p))
        elif p.startswith('Train types on this route'):
            out.append((f'What types of trains run {title}?', p))
        elif p.startswith('Stations these trains stop at'):
            out.append((f'Which stations do trains stop at on {title}?', p))
    return out


def build(path, h):
    m = UF.search(h)
    if not m:
        return None
    blk = m.group(1)
    ps = paragraphs(blk)
    kind, _, rest = path.partition('/')
    if kind == 'train':
        no = rest.split('/')[0]
        qs, heading = train_qs(no, ps), f'Questions about train {no}'
    elif kind == 'station':
        t = re.search(r'<h2[^>]*>(.*?) timetable patterns</h2>', blk, re.S)
        if not t:
            return None
        name = text(t.group(1))
        qs, heading = station_qs(name, ps), f'Questions about {name}'
    elif kind == 'route':
        t = re.search(r'<h2[^>]*>(.*?): stops, speed and arrival</h2>', blk, re.S)
        if not t:
            return None
        title = text(t.group(1))
        qs, heading = route_qs(title, ps), f'Questions about {title}'
    else:
        return None
    qs = qs[:6]
    if len(qs) < 2:
        return None
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qs]}
    items = ''.join(
        f'<details style="margin:.5rem 0"><summary style="cursor:pointer;font-weight:600">{html.escape(q)}</summary>'
        f'<p style="margin:.4rem 0 0">{html.escape(a)}</p></details>' for q, a in qs)
    return ('<!--faq-start--><section class="faq" id="faq"><h2>' + html.escape(heading) + '</h2>' + items +
            '</section><script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) +
            '</script><!--faq-end-->\n')


def main():
    n = skipped = 0
    for kind in ('train', 'station', 'route'):
        base = os.path.join(ROOT, kind)
        for d in sorted(os.listdir(base)):
            f = os.path.join(base, d, 'index.html')
            if not os.path.isfile(f):
                continue
            h = open(f, encoding='utf-8').read()
            blk = build(f'{kind}/{d}/', h)
            if not blk:
                skipped += 1
                continue
            h2 = OLD.sub('', h)
            h2 = h2.replace('<!--uf-end-->', '<!--uf-end-->\n' + blk, 1)
            if h2 != h:
                n += 1
                if WRITE:
                    open(f, 'w', encoding='utf-8').write(h2)
    print(('wrote' if WRITE else 'would write'), n, 'pages; skipped', skipped)


main()
