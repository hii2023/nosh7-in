"""One time: move nosh7.in from the December 2026 menu to January 2027 (owner, 27 Dec 2026: "Switch on 1 January").
Same anchored rules as rewriteMenuMonth in cms-worker/worker.js. Does nothing before 1 January (IST), after January, or once the
site has left December (for example a menu published from the CMS). FORCE=1 skips the date check, for rehearsals."""
import datetime as dt, os, re, struct, sys
IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); today = dt.datetime.now(IST).date()
if os.environ.get('FORCE') != '1' and not (dt.date(2027, 1, 1) <= today <= dt.date(2027, 1, 31)):
    print('not January yet:', today); sys.exit(0)
rd = lambda p: open(p, encoding='utf-8', newline='').read()
if 'menu-december-2026-' not in rd('menu/index.html'):
    print('menu page is not on December any more, nothing to do'); sys.exit(0)
A = 'assets/nosh7-salad-meal-menu-january-2027-ahmedabad'
for f in (A + '.jpg', A + '.webp', 'assets/nosh7-menu-og-january-2027.jpg'):
    assert os.path.getsize(f) > 50000, f
W, H, OW, OH = 1080, 1527, 1200, 1696   # real sizes of the January pictures
RULES = [(r'nosh7-salad-meal-menu-december-2026-ahmedabad\.(jpg|webp)(\?v=\d+)?', r'nosh7-salad-meal-menu-january-2027-ahmedabad.\1'),
         (r'nosh7-menu-og-december-2026\.jpg(\?v=\d+)?', 'nosh7-menu-og-january-2027.jpg'),
         (r'December 2026', 'January 2027'), (r'%20December%20menu', '%20January%20menu'), (r'View December Menu', 'View January Menu')]
out = {}
for p in ('menu/index.html', 'subscription.html', 'index.html'):
    t = rd(p); hits = 0
    for a, b in RULES:
        t, n = re.subn(a, b, t); hits += n
    t = re.sub(r'(<img\b[^>]*?src="/assets/nosh7-salad-meal-menu-january-2027-ahmedabad\.webp"[^>]*?)width="\d+" height="\d+"', rf'\g<1>width="{W}" height="{H}"', t)
    if p.startswith('menu/'):
        t = re.sub(r'(property="og:image:width" content=")\d+', rf'\g<1>{OW}', t); t = re.sub(r'(property="og:image:height" content=")\d+', rf'\g<1>{OH}', t)
    assert hits, 'no match in ' + p
    assert not re.search(r'december-2026|December 2026|December%20menu', t), 'December left in ' + p
    out[p] = t; print(p, hits)
x = rd('sitemap.xml')
for u in ('https://nosh7.in/menu/', 'https://nosh7.in/subscription.html', 'https://nosh7.in/subscription', 'https://nosh7.in/'):
    x, n = re.subn('(<loc>' + re.escape(u) + r'</loc>\s*<lastmod>)\d{4}-\d\d-\d\d', r'\g<1>' + today.isoformat(), x); print('sitemap', u, n)
out['sitemap.xml'] = x
for p, t in out.items(): open(p, 'w', encoding='utf-8', newline='').write(t)   # written only when every page passed
