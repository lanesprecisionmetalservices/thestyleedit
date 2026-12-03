#!/usr/bin/env python3
"""Builds The Style Edit static site from site.json into ./docs (GitHub Pages serves /docs).

Add a product: append an object to "products" in site.json:
  slug, name, brand, showcase (outfits/home/accessories/bodycare/wellness), list (an Idea List slug),
  why (one line: why it made the edit), asin (or url), maker_url (where the facts came from),
  image ("media/products/<file>": the maker's photo, saved locally), facts (list of maker-stated
  facts), catch (one honest downside), added ("YYYY-MM-DD").
  Optional: video (YouTube/TikTok link), ai_image (true if the image is AI-built: adds a label).
  Never add prices, star ratings, review counts or urgency.
Then run:  python3 build.py            -> docs/
           python3 build.py --sample   -> preview/ with clearly-marked sample products (never deploy)
Share images and showcase renders: python3 tools/capture.py (after a build), then build again.

Pages: / · /<showcase>/ · /p/<slug>/ · /links/ (link in bio) · /about/ · /disclosure/ · /privacy/ · 404
"""
import json, html, os, re, shutil, sys, hashlib
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SAMPLE = "--sample" in sys.argv
OUT = os.path.join(ROOT, "preview" if SAMPLE else "docs")
S = json.load(open(os.path.join(ROOT, "site.json")))
if SAMPLE:
    S["products"] = json.load(open(os.path.join(ROOT, "sample_products.json")))
e = html.escape
BASE = (S.get("base_url") or "").rstrip("/")
TAG = S.get("amazon_tag", "")
SHOWCASES = S["showcases"]
SC = {s["slug"]: s for s in SHOWCASES}
PRODUCTS = sorted(S.get("products", []), key=lambda p: p.get("added", ""), reverse=True)
SOCIAL_NAMES = [("instagram", "Instagram"), ("tiktok", "TikTok"), ("pinterest", "Pinterest"), ("youtube", "YouTube")]
SOCIAL = [(n, S.get("social", {}).get(k, "")) for k, n in SOCIAL_NAMES if S.get("social", {}).get(k)]
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
WARN = []

ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
EXT = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" '
       'stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>')
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,500;'
         '1,6..96,400&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">')


def media(path):
    return os.path.exists(os.path.join(ROOT, path))


def amazon(p):
    if p.get("url"):
        return p["url"]
    if p.get("asin"):
        return "https://www.amazon.com/dp/%s/%s" % (p["asin"], ("?tag=" + TAG) if TAG else "")
    return "#"


def words(text, italic=()):
    out = []
    for i, w in enumerate(text.split()):
        inner = '<em class="it">%s</em>' % e(w) if w.strip(",.") in italic else e(w)
        out.append('<span class="w" style="--i:%d">%s</span>' % (i, inner))
    return " ".join(out)


# ───────────── shell ─────────────
def head(title, desc, path, depth, og="site", og_alt=None, ld=None, og_size=(1200, 630)):
    r = "../" * depth
    url = BASE + "/" + path if BASE else ""
    og_rel = og if og.startswith("media/") else "assets/og/%s.jpg" % og
    og_src = og_rel.replace("media/", "assets/media/", 1) if og.startswith("media/") else og_rel
    og_url = (BASE + "/" + og_src) if BASE else r + og_src
    full = title if title == S["name"] else "%s · %s" % (title, S["name"])
    icons = ""
    if media("media/icons/favicon-32.png"):
        icons = ('<link rel="icon" type="image/png" sizes="32x32" href="%sassets/media/icons/favicon-32.png">'
                 '<link rel="apple-touch-icon" href="%sassets/media/icons/apple-touch-icon.png">'
                 '<link rel="manifest" href="%ssite.webmanifest">') % (r, r, r)
    verify = "".join('<meta name="%s" content="%s">' % (k, e(v)) for k, v in
                     [("p:domain_verify", S.get("verify", {}).get("pinterest", "")),
                      ("google-site-verification", S.get("verify", {}).get("google", ""))] if v)
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
{('<link rel="canonical" href="%s">' % e(url)) if url else ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(S['name'])}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(og_url)}"><meta property="og:image:width" content="{og_size[0]}"><meta property="og:image:height" content="{og_size[1]}">
<meta property="og:image:alt" content="{e(og_alt or title + ' — The Style Edit')}">
{('<meta property="og:url" content="%s">' % e(url)) if url else ''}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FAF7F2">{verify}
{icons}
<script>document.documentElement.classList.add('js')</script>
{FONTS}
<link rel="stylesheet" href="{r}assets/style.css?v={CSSV}">
{('<script type="application/ld+json">%s</script>' % json.dumps(ld)) if ld else ''}
</head><body>
{'<div class="sample">Sample layout preview — these are not real products. Never deploy this folder.</div>' if SAMPLE else ''}
<a class="skip" href="#main">Skip to content</a>
<div class="disc">#ad The Style Edit earns from qualifying purchases as an Amazon Associate. <a href="{r}disclosure/">Disclosure</a></div>"""


def header(depth, current=None):
    r = "../" * depth
    chips = "".join('<a class="chip" href="%s%s/"%s>%s</a>' % (
        r, s["slug"], ' aria-current="page"' if s["slug"] == current else "", e(s["name"])) for s in SHOWCASES)
    store = ('<a href="%s" rel="noopener" target="_blank">Storefront</a>' % e(S["storefront_url"])) if S.get("storefront_url") else ""
    return f"""<header class="site"><div class="wrap">
<div class="bar"><a class="mark" href="{r or './'}" aria-label="The Style Edit, home">THE STYLE EDIT</a>
<nav aria-label="Site"><a class="hide-s" href="{r}#how">How we pick</a>{store}<a href="{r}about/">About</a></nav></div>
<nav class="chips" aria-label="Showcases">{chips}</nav></div></header>"""


def footer(depth):
    r = "../" * depth
    edits = "".join('<li><a href="%s%s/">%s</a></li>' % (r, s["slug"], e(s["name"])) for s in SHOWCASES)
    soc = "".join('<li><a href="%s" rel="noopener me" target="_blank">%s</a></li>' % (e(u), n) for n, u in SOCIAL) \
        or '<li>Instagram, TikTok, Pinterest and YouTube — launching soon</li>'
    store = ('<li><a href="%s" rel="noopener" target="_blank">Amazon storefront</a></li>' % e(S["storefront_url"])) if S.get("storefront_url") else ""
    return f"""<footer class="foot"><div class="wrap">
<div class="cols"><div><a class="mark" href="{r or './'}">THE STYLE EDIT</a><p style="margin-top:var(--s-3);max-width:24rem">{e(S['description'])}</p></div>
<div><h4>The edits</h4><ul>{edits}</ul></div>
<div><h4>Follow</h4><ul>{soc}{store}</ul></div>
<div><h4>The fine print</h4><ul><li><a href="{r}about/">About</a></li><li><a href="{r}disclosure/">Disclosure</a></li><li><a href="{r}privacy/">Privacy</a></li><li><a href="{r}links/">Links</a></li></ul></div></div>
<div class="fine"><span>© {date.today().year} The Style Edit. {DISCLOSURE}</span><span>Details come from each maker's own page. Prices and availability are on Amazon.</span></div>
</div></footer>
<script src="{r}assets/main.js?v={JSV}" defer></script>
</body></html>"""


def scene(n, compose="right"):
    return '<canvas class="scene" data-scene="%d" data-compose="%s" aria-hidden="true"></canvas>' % (n, compose)


def scene_js(depth):
    return '<script src="%sassets/scene.js?v=%s" defer></script>' % ("../" * depth, SCV)


# ───────────── pieces ─────────────
def card(p, depth):
    r = "../" * depth
    s = SC.get(p["showcase"], {"name": ""})
    img = p.get("image")
    well = ('<img src="%sassets/%s" alt="%s" loading="lazy" width="1000" height="1000">' % (r, e(img), e(p["name"]))) if img and media(img) \
        else '<span class="ph">Maker photo</span>'
    has_guide = bool(p.get("facts") or p.get("catch"))
    if has_guide:
        well = '<a href="%sp/%s/" tabindex="-1" aria-hidden="true">%s</a>' % (r, e(p["slug"]), well)
    guide = ('<a class="g" href="%sp/%s/">Read the guide</a>' % (r, e(p["slug"]))) if has_guide else ""
    ai = '<span class="sr"> (AI-assisted image)</span>' if p.get("ai_image") else ""
    return f"""<article class="card rv"><div class="well">{well}{ai}</div>
<p class="k">{e(s['name'])}</p><p class="n">{('<a href="%sp/%s/">' % (r, e(p['slug']))) if has_guide else ''}{('<span class="b">%s</span> ' % e(p['brand'])) if p.get('brand') else ''}{e(p['name'])}{'</a>' if has_guide else ''}</p>
<p class="wy">{e(p.get('why',''))}</p>{guide}<span class="sp"></span>
<a class="btn pri" href="{e(amazon(p))}" rel="sponsored nofollow noopener" target="_blank">Shop on Amazon {ARROW}</a></article>"""


def tile(s, i, depth, small=False):
    r = "../" * depth
    img = "media/scenes/%s.jpg" % s["slug"]
    pic = ('<div class="img"><img src="%sassets/%s" alt="" loading="lazy" width="1200" height="630"></div>' % (r, img)) if media(img) else '<div class="img"></div>'
    return f"""<a class="tile rv" style="--d:{i}" href="{r}{s['slug']}/">{pic}<div class="body">
<div class="top"><p class="kicker" style="margin:0">{e(s['kicker'])}</p><span class="num">{i+1:02d}</span></div>
<h3>{e(s['name'])}</h3>{'' if small else '<p>%s</p>' % e(s['intro'])}<span class="go">Explore the edit {ARROW}</span></div></a>"""


def follow_band(depth):
    links = "".join('<a class="btn sec-btn" href="%s" rel="noopener me" target="_blank">%s %s</a>' % (e(u), n, EXT) for n, u in SOCIAL)
    right = '<div class="links">%s</div>' % links if links else \
        '<p class="soon">Instagram, TikTok, Pinterest and YouTube are launching soon.</p>'
    return f"""<section class="sec band" id="follow"><div class="wrap follow rv">
<div><p class="kicker">Follow the edit</p><h2 class="h2">A short, considered edit — every week.</h2>
<p class="lead" style="margin-top:var(--s-3)">One idea, a few pieces, and the honest catch. In your feed on every platform.</p></div>{right}</div></section>"""


def write(path, body):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(body)


# ───────────── pages ─────────────
def home():
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": S["name"], "description": S["description"]}
    if BASE:
        ld["url"] = BASE + "/"
    pools = [[p for p in PRODUCTS if p["showcase"] == sc["slug"]] for sc in SHOWCASES]
    mixed = [pool[i] for i in range(max([len(x) for x in pools] or [0])) for pool in pools if i < len(pool)]
    latest = "".join(card(p, 0) for p in mixed[:8]) if PRODUCTS else ""
    latest_block = ('<div class="grid">%s</div>' % latest) if latest else \
        ('<div class="empty rv"><b>The first edit is on its way.</b><span>Every pick is checked against the '
         'maker\'s own page before it goes up here. Follow along to see it first.</span>'
         '<a class="quiet btn" href="#follow" style="justify-self:start;margin-top:var(--s-2)">Follow the edit</a></div>')
    pillars = " · ".join(s["name"] for s in SHOWCASES)
    body = head(S["name"], S["description"], "", 0, "site",
                "An ivory studio still life with a clay sphere, a gold ring and a plaster arch", ld) + header(0) + f"""
<main id="main">
<section class="hero">{scene(0)}
<div class="wrap hero-copy"><div class="inner">
<p class="kicker fade">The weekly edit</p>
<h1 class="display">{words(S['tagline'], italic=('edited',))}</h1>
<p class="lead fade">{e(S['description'])}</p>
<div class="row fade"><a class="btn pri" href="#edits">Explore the edit {ARROW}</a><a class="btn sec-btn" href="#how">How we pick</a></div>
</div></div>
<div class="wrap meta fade"><span>{e(pillars)}</span><span class="cue">Scroll</span></div></section>

<section class="sec" id="edits"><div class="wrap">
<div class="sec-head rv"><div><p class="kicker">Five edits</p><h2 class="h2">Shop by edit</h2></div>
<p>Each edit is a short list of pieces that work together — grouped the same way as our Amazon storefront.</p></div>
<div class="tiles">{''.join(tile(s, i, 0) for i, s in enumerate(SHOWCASES))}</div></div></section>

<section class="sec" id="latest"><div class="wrap">
<div class="sec-head rv"><div><p class="kicker">New this week</p><h2 class="h2">The latest picks</h2></div></div>
{latest_block}</div></section>

<section class="sec" id="how"><div class="wrap pick">
<div class="rv"><p class="kicker">How we pick</p><h2 class="h2">Fewer things, chosen <em class="it">with care.</em></h2></div>
<ol class="rv" style="--d:1">
<li><span class="n">01</span><div><b>Checked against the maker</b><p>Every detail we share comes from the maker's own page or label. If Amazon and the maker disagree, we go with the maker.</p></div></li>
<li><span class="n">02</span><div><b>No hype</b><p>No fake reviews, star ratings, countdowns or "selling fast". Just why it earned a place.</p></div></li>
<li><span class="n">03</span><div><b>The honest catch</b><p>Every guide names one real downside, so you can decide quickly.</p></div></li>
<li><span class="n">04</span><div><b>Always disclosed</b><p>We earn a small commission from Amazon on qualifying purchases. It never changes what you pay.</p></div></li>
</ol></div></section>
{follow_band(0)}
</main>""" + scene_js(0) + footer(0)
    write("index.html", body)


def showcase(s):
    items = [p for p in PRODUCTS if p["showcase"] == s["slug"]]
    cnt = {l["slug"]: len([p for p in items if p.get("list") == l["slug"]]) for l in s["lists"]}
    jump = "".join('<a class="chip" href="#%s">%s<span class="c">%s</span></a>' % (l["slug"], e(l["name"]), cnt[l["slug"]] or "soon") for l in s["lists"])
    lists = ""
    for l in s["lists"]:
        ps = [p for p in items if p.get("list") == l["slug"]]
        inner = ('<div class="grid">%s</div>' % "".join(card(p, 1) for p in ps)) if ps else \
            '<div class="empty"><b>Picks for this list are being checked.</b><span>They go up once every detail is confirmed on the maker\'s page.</span></div>'
        lists += f"""<section class="list-sec" id="{l['slug']}"><div class="head rv"><p class="kicker">{e(s['name'])} · Idea List</p>
<h2 class="h2">{e(l['name'])}</h2><p>{e(l['blurb'])}</p>{('<p class="count">%d %s</p>' % (len(ps), 'pick' if len(ps) == 1 else 'picks')) if ps else ''}</div>{inner}</section>"""
    note = '<p class="note rv" style="margin-top:var(--s-7)">%s</p>' % e(s["note"]) if s.get("note") else ""
    others = [o for o in SHOWCASES if o["slug"] != s["slug"]]
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": S["name"], **({"item": BASE + "/"} if BASE else {})},
        {"@type": "ListItem", "position": 2, "name": s["name"], **({"item": "%s/%s/" % (BASE, s["slug"])} if BASE else {})}]}
    body = head(s["name"] + " edit", s["intro"], s["slug"] + "/", 1, s["slug"], None, ld) + header(1, s["slug"]) + f"""
<main id="main">
<section class="hero short">{scene(s['scene'])}
<div class="wrap hero-copy"><div class="inner">
<p class="kicker fade">{e(s['kicker'])}</p>
<h1 class="display">{words(s['name'])}</h1>
<p class="lead fade">{e(s['intro'])}</p>
<nav class="row jump fade" aria-label="Idea Lists">{jump}</nav>
</div></div></section>
<div class="wrap">{note}{lists}</div>
<section class="sec band"><div class="wrap"><div class="sec-head rv"><div><p class="kicker">Keep browsing</p><h2 class="h2">More edits</h2></div></div>
<div class="tiles">{''.join(tile(o, SHOWCASES.index(o), 1, small=True) for o in others)}</div></div></section>
</main>""" + scene_js(1) + footer(1)
    write(s["slug"] + "/index.html", body)


def guide(p):
    s = SC[p["showcase"]]
    lst = next((l for l in s["lists"] if l["slug"] == p.get("list")), None)
    img = p.get("image")
    well = ('<img src="../../assets/%s" alt="%s">' % (e(img), e(p["name"]))) if img and media(img) else '<span class="ph">Maker photo</span>'
    facts = "".join("<li>%s</li>" % e(f) for f in p.get("facts", []))
    catch = ('<div class="catch"><p class="kicker">The catch</p><p>%s</p></div>' % e(p["catch"])) if p.get("catch") else ""
    src = ('<p class="src">Details from the <a href="%s" rel="noopener" target="_blank">maker\'s page</a>.</p>' % e(p["maker_url"])) if p.get("maker_url") else ""
    vid = ('<a class="btn sec-btn" href="%s" rel="noopener" target="_blank">Watch the short %s</a>' % (e(p["video"]), EXT)) if p.get("video") else ""
    ai = '<p class="src">Image note: this image was made with AI from the maker\'s real product photo.</p>' if p.get("ai_image") else ""
    name = ((p.get("brand", "") + " ") if p.get("brand") else "") + p["name"]
    og = img if img and media(img) else s["slug"]
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": S["name"], **({"item": BASE + "/"} if BASE else {})},
        {"@type": "ListItem", "position": 2, "name": s["name"], **({"item": "%s/%s/" % (BASE, s["slug"])} if BASE else {})},
        {"@type": "ListItem", "position": 3, "name": name, **({"item": "%s/p/%s/" % (BASE, p["slug"])} if BASE else {})}]}
    same = [q for q in PRODUCTS if q["slug"] != p["slug"] and q.get("list") == p.get("list")]
    rest = [q for q in PRODUCTS if q["slug"] != p["slug"] and q["showcase"] == p["showcase"] and q not in same]
    more = (same + rest)[:4]
    related = ('<section class="sec band"><div class="wrap"><div class="sec-head rv"><div><p class="kicker">Pairs well with</p>'
               '<h2 class="h2">More from %s</h2></div><a class="go" href="../../%s/">See the full edit %s</a></div>'
               '<div class="grid">%s</div></div></section>' % (e(s["name"]), s["slug"], ARROW, "".join(card(q, 2) for q in more))) if more else ""
    body = head(name, p.get("why", s["intro"]), "p/%s/" % p["slug"], 2, og, "%s — maker's product photo" % name, ld,
                (1000, 1000) if og.startswith("media/") else (1200, 630)) + header(2, s["slug"]) + f"""
<main id="main"><div class="wrap guide">
<figure class="well rv">{well}</figure>
<div class="rv" style="--d:1"><p class="kicker"><a href="../../{s['slug']}/{('#' + lst['slug']) if lst else ''}" style="text-decoration:none">{e(s['name'])}{(' · ' + e(lst['name'])) if lst else ''}</a></p>
<h1 class="h1">{e(name)}</h1><p class="lead" style="margin-top:var(--s-4)">{e(p.get('why',''))}</p>
<div class="row" style="margin-top:var(--s-6)"><a class="btn pri" href="{e(amazon(p))}" rel="sponsored nofollow noopener" target="_blank">Shop on Amazon {ARROW}</a>{vid}</div>
{('<ul class="facts" style="margin-top:var(--s-7)">%s</ul>' % facts) if facts else ''}{catch}{src}{ai}
<p class="src">{DISCLOSURE}</p></div></div>{related}</main>""" + footer(2)
    write("p/%s/index.html" % p["slug"], body)


def links():
    items = '<li><a class="lbtn main" href="../#latest"><div><span>The latest edit</span><small>New picks this week</small></div>%s</a></li>' % ARROW
    items += "".join('<li><a class="lbtn" href="../%s/"><div><span>%s</span><small>%s</small></div>%s</a></li>' % (
        s["slug"], e(s["name"]), e(s["kicker"]), ARROW) for s in SHOWCASES)
    if S.get("storefront_url"):
        items += '<li><a class="lbtn" href="%s" rel="noopener" target="_blank"><div><span>Amazon storefront</span><small>Every Idea List in one place</small></div>%s</a></li>' % (e(S["storefront_url"]), EXT)
    items += "".join('<li><a class="lbtn" href="%s" rel="noopener me" target="_blank"><div><span>%s</span></div>%s</a></li>' % (e(u), n, EXT) for n, u in SOCIAL)
    body = head("Links", S["description"], "links/", 1, "links") + f"""
<main id="main" class="lib">
<section class="hero">{scene(0, 'center')}</section>
<header><a class="mark" href="../">THE STYLE EDIT</a><p>{e(S['tagline'])}</p></header>
<ul>{items}</ul>
<p class="fine">{DISCLOSURE} <a href="../disclosure/">Disclosure</a></p>
</main>""" + scene_js(1) + '<script src="../assets/main.js?v=%s" defer></script></body></html>' % JSV
    write("links/index.html", body)


def text_page(slug, title, kicker, html_body, desc):
    body = head(title, desc, slug + "/", 1) + header(1) + f"""
<main id="main"><div class="wrap"><div class="page-head"><p class="kicker">{e(kicker)}</p><h1 class="h1">{e(title)}</h1></div>
<div class="prose">{html_body}</div></div></main>""" + footer(1)
    write(slug + "/index.html", body)


def pages():
    text_page("about", "About The Style Edit", "About", """
<p>The Style Edit is a small, independent edit of everyday essentials for women who want things to feel effortless and look considered — the wardrobe, the home, the details and the daily routine.</p>
<p>We keep it short on purpose. Each edit is a handful of pieces that work together, chosen for quality, simplicity and how often you'll actually reach for them.</p>
<h2>How a pick gets in</h2>
<ul><li>Every detail we share comes from the maker's own page or label.</li><li>We never show prices, star ratings, review counts or countdowns — Amazon shows the current price.</li><li>Every guide names one honest catch.</li><li>Bodycare and wellness picks repeat the maker's label claims only. Nothing here is medical advice.</li></ul>
<h2>How the site earns</h2><p>Links to Amazon are affiliate links. If you buy through one, we may earn a small commission at no extra cost to you. See the <a href="../disclosure/">disclosure</a>.</p>""",
              "Who we are and how a pick gets into The Style Edit.")
    text_page("disclosure", "Disclosure", "The fine print", f"""
<p><b>{DISCLOSURE}</b></p>
<p>The Style Edit is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com.</p>
<p>Links to Amazon on this site, and in our posts on Instagram, TikTok, Pinterest and YouTube, are affiliate links. If you buy through one, we may earn a commission. The price you pay is the same.</p>
<p>We don't show prices on this site because they change often; Amazon shows the current price and availability. Product details come from each maker's own page or label.</p>
<p>Bodycare and wellness descriptions repeat the maker's own label claims only. Nothing on this site is medical advice. Ask your doctor before starting any supplement.</p>""",
              "How The Style Edit earns, and how we describe products.")
    text_page("privacy", "Privacy", "The fine print", """
<p>This site doesn't use cookies, analytics or tracking scripts of its own, and it doesn't collect personal information.</p>
<p>Fonts load from Google Fonts. When you follow a link to Amazon or a social platform, that site's own privacy policy applies, including how Amazon tracks qualifying purchases.</p>""",
              "The Style Edit privacy note.")
    body = head("Page not found", S["description"], "404.html", 0) + header(0) + f"""
<main id="main"><section class="hero short">{scene(0)}<div class="wrap hero-copy"><div class="inner">
<p class="kicker">404</p><h1 class="display">{words('This page was edited out.', italic=('edited',))}</h1>
<div class="row fade" style="margin-top:var(--s-6)"><a class="btn pri" href="/">Back to the edit {ARROW}</a></div></div></div></section></main>""" + scene_js(0) + footer(0)
    write("404.html", body)


def assets():
    a = os.path.join(OUT, "assets")
    os.makedirs(a, exist_ok=True)
    open(os.path.join(a, "style.css"), "w").write(CSS)
    for f in ("scene.js", "main.js"):
        shutil.copy(os.path.join(ROOT, "src", f), a)
    if os.path.isdir(os.path.join(ROOT, "media")):
        shutil.copytree(os.path.join(ROOT, "media"), os.path.join(a, "media"), dirs_exist_ok=True)
        og = os.path.join(ROOT, "media", "og")
        if os.path.isdir(og):
            shutil.copytree(og, os.path.join(a, "og"), dirs_exist_ok=True)
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    open(os.path.join(OUT, "site.webmanifest"), "w").write(json.dumps({
        "name": S["name"], "short_name": "Style Edit", "start_url": "./", "display": "standalone",
        "background_color": "#FAF7F2", "theme_color": "#FAF7F2",
        "icons": [{"src": "assets/media/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))
    robots = "User-agent: *\nAllow: /\n" if not SAMPLE else "User-agent: *\nDisallow: /\n"
    if BASE:
        robots += "Sitemap: %s/sitemap.xml\n" % BASE
        urls = [""] + [s["slug"] + "/" for s in SHOWCASES] + ["p/%s/" % p["slug"] for p in PRODUCTS] + ["about/", "disclosure/", "links/"]
        open(os.path.join(OUT, "sitemap.xml"), "w").write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join("<url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n" % (BASE, u, S.get("updated", "")) for u in urls)
            + "</urlset>\n")
        host = re.sub(r"^https?://", "", BASE).split("/")[0]
        if not host.endswith("github.io") and not SAMPLE:
            open(os.path.join(OUT, "CNAME"), "w").write(host + "\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(robots)


def check():
    slugs = set()
    for p in PRODUCTS:
        for k in ("slug", "name", "showcase", "list", "why"):
            if not p.get(k):
                WARN.append("product %r is missing %s" % (p.get("slug") or p.get("name"), k))
        if p.get("showcase") not in SC:
            WARN.append("product %r has unknown showcase %r" % (p.get("slug"), p.get("showcase")))
        elif p.get("list") not in [l["slug"] for l in SC[p["showcase"]]["lists"]]:
            WARN.append("product %r has unknown list %r" % (p.get("slug"), p.get("list")))
        if p.get("slug") in slugs:
            WARN.append("duplicate slug %r" % p.get("slug"))
        slugs.add(p.get("slug"))
        blob = json.dumps(p).lower()
        if re.search(r"\$\s?\d|\bstars?\b|\brating|reviews?\b|selling fast|limited time|bought in past", blob):
            WARN.append("product %r mentions a price/rating/review/urgency — remove it (hard rule 2)" % p.get("slug"))
        if p.get("showcase") in ("bodycare", "wellness") and re.search(r"\b(cures?|treats?|prevents?|heals?|clinically proven)\b", blob):
            WARN.append("product %r uses a medical claim word — only keep it if quoted from the maker's label" % p.get("slug"))
    if PRODUCTS and not TAG and not SAMPLE:
        WARN.append("amazon_tag is empty — Amazon links won't earn until Abby's tracking ID is added")
    if not BASE:
        WARN.append("base_url is empty — share previews need the final domain to show images on social apps")


if __name__ == "__main__":
    css = open(os.path.join(ROOT, "..", "brand", "tokens.css")).read() + "\n" + open(os.path.join(ROOT, "src", "styles.css")).read()
    CSS = css
    CSSV = hashlib.md5(css.encode()).hexdigest()[:8]
    JSV = hashlib.md5(open(os.path.join(ROOT, "src", "main.js"), "rb").read()).hexdigest()[:8]
    SCV = hashlib.md5(open(os.path.join(ROOT, "src", "scene.js"), "rb").read()).hexdigest()[:8]
    check()
    if os.path.isdir(OUT):
        keep = {".git"}
        for f in os.listdir(OUT):
            if f in keep:
                continue
            pth = os.path.join(OUT, f)
            shutil.rmtree(pth) if os.path.isdir(pth) else os.remove(pth)
    assets(); home(); [showcase(s) for s in SHOWCASES]; [guide(p) for p in PRODUCTS]; links(); pages()
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print("Built %d files into %s (%d products)" % (n, os.path.relpath(OUT, ROOT), len(PRODUCTS)))
    for w in WARN:
        print("  ⚠ " + w)
