#!/usr/bin/env python3
"""Smaller stations list (26 Dec 2026, owner's instruction): stations that appear in a train
timetable but have no /station/<code>/ page get ONE LINE each on 4 list pages
/stations/more-1/ .. /stations/more-4/ (A-Z), e.g.
  "New Harangajao (NHGJ) lies between New Haflong and Badarpur Jn, about 26 km from New Haflong."
The two "major" stations are the nearest stops before and after it, on the same train, that
have their own station page; the km comes from the "Km from start" column of that train's
stop-by-stop table (<!--uf-start--> block). Of all trains through the station, the one with
the shortest gap between the two major stations is used. Each line has an anchor (#nhgj),
which the home page finder links to.
  python3 tools/build_minor_stations.py --write        (then: python3 tools/add_footer_finder.py --write)
Safe to run twice. Adds the 4 pages to sitemap.xml.
"""
import glob, html, os, re, sys, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = 4
# Owner's photos (26 Dec 2026), one per page, with a generic name written on the station board.
PHOTOS = [('modern', 'A modern railway station'), ('classic', 'A classic railway station'),
          ('hilltown', 'A hill town railway station'), ('tier3', 'A tier three city railway station')]
e = html.escape


def load():
    have = set(os.listdir(os.path.join(ROOT, 'station')))
    best = {}   # code -> (gap, name, prev(name,code,km_to), next(name,code,km_to))
    names = {}
    for f in glob.glob(os.path.join(ROOT, 'train', '*', 'index.html')):
        s = open(f, encoding='utf-8').read()
        tt = re.findall(r'<tr><td>(?:<a [^>]*>)?([^<]*?)(?:</a>)? <small>\(([A-Z0-9]+)\)</small></td>', s)
        u = re.search(r'<!--uf-start-->.*?<tbody>(.*?)</tbody>', s, re.S)
        if not tt or not u:
            continue
        kms = re.findall(r'<tr><td>[^<]*</td><td>(\d+)</td>', u.group(1))
        if len(kms) != len(tt):
            continue
        stops = [(html.unescape(n).strip(), c, int(k)) for (n, c), k in zip(tt, kms)]
        for i, (n, c, k) in enumerate(stops):
            names.setdefault(c, n)
            if c.lower() in have:
                continue
            prev = next((stops[j] for j in range(i - 1, -1, -1) if stops[j][1].lower() in have), None)
            nxt = next((stops[j] for j in range(i + 1, len(stops)) if stops[j][1].lower() in have), None)
            if prev and nxt:
                gap = nxt[2] - prev[2]
                cand = (gap, n, (prev[0], prev[1], k - prev[2]), (nxt[0], nxt[1], nxt[2] - k))
            elif prev or nxt:
                o = prev or nxt
                cand = (10**6 + abs(k - o[2]), n, (o[0], o[1], abs(k - o[2])), None)
            else:
                continue
            if c not in best or cand[0] < best[c][0]:
                best[c] = cand
    return best


def line(c, b):
    gap, n, p, q = b
    A = '<a href="/station/%s/">%s</a>' % (p[1].lower(), e(p[0]))
    if q:
        B = '<a href="/station/%s/">%s</a>' % (q[1].lower(), e(q[0]))
        near = p if p[2] <= q[2] else q
        km = max(1, near[2])
        txt = '<b>%s (%s)</b> lies between %s and %s, about %d km from %s.' % (e(n), c, A, B, km, e(near[0]))
    else:
        txt = '<b>%s (%s)</b> is about %d km from %s, the nearest station with its own page on its route.' % (e(n), c, max(1, p[2]), A)
    return '<li id="%s">%s</li>' % (c.lower(), txt)


def main():
    write = '--write' in sys.argv
    best = load()
    codes = sorted(best, key=lambda c: (best[c][1].lower(), c))
    per = -(-len(codes) // PAGES)
    chunks = [codes[i * per:(i + 1) * per] for i in range(PAGES)]
    print('stations', len(codes), 'per page', per)
    src = open(os.path.join(ROOT, 'guides', 'index.html'), encoding='utf-8').read()
    head = src[:src.index('</head>')]
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<meta name="robots"[^>]*>\n?', '', head)
    top = re.search(r'<div class="top">.*?</div>', src).group(0)
    foot = re.search(r'<footer>.*?</footer>', src, re.S).group(0)
    tail = src[src.index('</footer>') + len('</footer>'):]   # keeps the pop-up block
    tail = tail.replace('</body></html>', '').replace('</body>\n</html>', '')
    sm = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    for i, ch in enumerate(chunks, 1):
        first, last = best[ch[0]][1], best[ch[-1]][1]
        T = 'Smaller railway stations %d of %d: %s to %s | ClearBerth' % (i, PAGES, first, last)
        D = 'Where %d smaller Indian railway stations are, from %s to %s: the two larger stations each lies between and the distance.' % (len(ch), first, last)
        U = 'https://clearberth.app/stations/more-%d/' % i
        h = head
        h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(T), h)
        h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % e(D), h)
        h = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % U, h)
        h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % e(T), h)
        h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % e(D), h)
        h = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % U, h)
        h += '<style>.ms{list-style:none;padding:0;display:grid;gap:10px;margin:22px 0}.ms li{line-height:1.55}.ms a{text-decoration:underline}figure.sph{margin:18px 0}figure.sph img{width:100%;height:auto;border-radius:16px;display:block}.pg{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}.pg a,.pg b{border:1.5px solid var(--line,#E3E7F5);border-radius:999px;padding:6px 14px;font-size:14px}</style>'
        pg = '<div class="pg">' + ''.join(('<b>%d</b>' % j) if j == i else '<a href="/stations/more-%d/">%d</a>' % (j, j) for j in range(1, PAGES + 1)) + '</div>'
        ph, alt = PHOTOS[(i - 1) % len(PHOTOS)]
        fig = ('<figure class="sph"><img src="/shots/station-%s.webp" srcset="/shots/station-%s-640.webp 640w, /shots/station-%s.webp 1344w" '
               'sizes="(max-width: 900px) 92vw, 820px" width="1344" height="756" alt="%s" loading="eager"></figure>') % (ph, ph, ph, alt)
        body = ('</head>\n<body><div class="wrap art">\n%s\n<p class="crumb"><a href="/">ClearBerth</a> / <a href="/train/">Trains</a> / Smaller stations %d</p>\n'
                '<h1>Smaller stations: %s to %s</h1>\n<p class="lead">%d smaller stations, A to Z. Each line names the two nearest larger stations it lies between on a train route in our timetables, and the distance from the nearer one.</p>\n'
                '%s%s<ul class="ms">%s</ul>%s\n</div>\n%s%s</body></html>\n') % (top, i, e(first), e(last), len(ch), fig, pg, ''.join(line(c, best[c]) for c in ch), pg, foot, tail)
        if write:
            d = os.path.join(ROOT, 'stations', 'more-%d' % i)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(h + body)
            if U not in sm:
                sm = sm.replace('</urlset>', '<url><loc>%s</loc><lastmod>2026-12-26</lastmod></url>\n</urlset>' % U)
    if write:
        open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
        json.dump({c: i + 1 for i, ch in enumerate(chunks) for c in ch}, open(os.path.join(ROOT, 'tools', '_minor_station_pages.json'), 'w'))
        print('written')


if __name__ == '__main__':
    main()
