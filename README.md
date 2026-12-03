# The Style Edit — website

A static site for GitHub Pages: `site.json` → `build.py` → `docs/`. No frameworks, no tracking.

## Everyday use
1. Add a product to `"products"` in `site.json` (fields listed at the top of `build.py`).
   Facts come from the maker's page only. No prices, star ratings, review counts or urgency.
2. Put the maker's product photo in `media/products/` and set `"image": "media/products/<file>"`.
3. Run `python3 build.py`. Read any ⚠ warnings (they catch banned wording and missing fields).
4. Commit and push `docs/` (only after Abby's OK).

## Before launch (one-time)
- `amazon_tag`: Abby's Associates tracking ID (e.g. `thestyleedit-20`).
- `base_url`: the final domain, e.g. `https://thestyleeditpicks.com`. Share previews on Instagram,
  Pinterest, Facebook, iMessage and X need it. Setting it also writes `CNAME` and `sitemap.xml`.
- `social`: the four profile URLs, which then appear in the footer, the follow band and `/links/`.
- `storefront_url`: the Amazon storefront link once it exists.
- `verify.pinterest` / `verify.google`: site-claim codes, when Pinterest or Search Console ask.

## Social kit (in `media/`)
- `icons/avatar-1080.png`: profile picture for all four platforms (circle-safe).
- `social/youtube-banner-2560x1440.jpg`: YouTube channel art (text sits in the safe area).
- `social/cover-1920x1080.jpg`: wide cover for Pinterest and Facebook.
- `og/*.jpg`: link-preview cards (1200×630) per page. `/links/` is the link-in-bio page.

## Re-rendering the 3D images
Serve the Style Edit folder (`python3 -m http.server 8793` from `The Style Edit/`) and open
`site/tools/og.html?og&scene=N&mode=card|plain|avatar|banner` at the target size, then screenshot it.
Scenes: 0 home, 1 outfits, 2 home edit, 3 accessories, 4 bodycare, 5 wellness.

## Preview with sample products
`python3 build.py --sample` → `preview/` (clearly-marked fake products, robots blocked). Never deploy it.
