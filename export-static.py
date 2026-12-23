import html
import http.cookiejar
import json
import re
import datetime
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
BASE = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:9414'
PUBLIC_ORIGIN = sys.argv[2].rstrip('/') if len(sys.argv) > 2 else 'https://pensionerkalyan.pages.dev'

if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir(parents=True, exist_ok=True)

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
opener.addheaders = [('User-Agent', 'PKS-Static-Exporter/1.0')]

data = json.loads((ROOT / 'plugin/pks-demo/content.json').read_text('utf-8'))
prefixes = {'page': '', 'post': 'updates/', 'pks_demand': 'demand/', 'pks_profile': 'profile/'}

routes = [
    '/',
    '/updates/category/news/',
    '/updates/category/notices/',
    '/updates/category/tv-news/',
    '/updates/category/newspaper/',
    '/updates/category/online-portal/',
    '/member-group/committee/',
    '/member-group/member/',
    '/member-group/founder/',
    '/member-group/advisory/',
    '/member-group/divisional/',
    '/member-group/district/',
    '/member-group/upazila/',
    '/member-group/citycorp/',
    '/member-group/citycorp-north/',
    '/member-group/citycorp-south/',
]
for entry in data:
    if entry.get('status') == 'pending':
        continue
    if entry.get('slug') == 'sample-page':
        continue  # WordPress default placeholder page; never publish it
    path = '/' if entry['slug'] == 'home' else '/' + prefixes[entry['kind']] + entry['slug'] + '/'
    if path not in routes:
        routes.append(path)

# Also include any newly added published pks_profile / page entries from live REST API
try:
    for wp_ep in ('pks_profile', 'pages'):
        live_items = json.loads(opener.open(f"{BASE}/wp-json/wp/v2/{wp_ep}?per_page=100&_fields=link", timeout=20).read().decode('utf-8'))
        for li in live_items:
            lnk = li.get('link') or ''
            if lnk.startswith(BASE):
                rpath = lnk[len(BASE):]
                if rpath and '/sample-page/' not in rpath and rpath not in routes:
                    routes.append(rpath)
except Exception:
    pass

asset_urls = set()

def fetch(url):
    with opener.open(url, timeout=90) as resp:
        return resp.read()

def strip_admin_bar(text):
    idx = text.find('<div id="wpadminbar"')
    if idx != -1:
        depth = 0
        pos = idx
        n = len(text)
        while pos < n:
            next_open = text.find('<div', pos)
            next_close = text.find('</div>', pos)
            if next_close == -1:
                break
            if next_open != -1 and next_open < next_close:
                depth += 1
                pos = next_open + 4
            else:
                depth -= 1
                pos = next_close + 6
                if depth <= 0:
                    text = text[:idx] + text[pos:]
                    break
    text = re.sub(r'<link[^>]+admin-bar[^>]+>\s*', '', text)
    text = re.sub(r'<style[^>]+admin-bar[^>]*>.*?</style>\s*', '', text, flags=re.S)
    text = re.sub(r'<script[^>]+admin-bar[^>]*>.*?</script>\s*', '', text, flags=re.S)
    text = text.replace(' admin-bar', '').replace('admin-bar ', '')
    return text

def clean_html(raw_html, route='/'):
    text = raw_html.decode('utf-8', errors='replace')
    text = re.sub(r'<html\b', '<html data-pks-static="1"', text, count=1)
    # Content is Bengali; WordPress locale may still emit en-US.
    text = re.sub(r'(<html[^>]*\blang=")[^"]*(")', r'\g<1>bn\g<2>', text, count=1)
    text = strip_admin_bar(text)
    # Drop head links that cannot exist on the static host (dead links).
    text = re.sub(r'<link[^>]+href=[\'"][^\'"]*(?:/feed/|/comments/feed/|xmlrpc\.php|/wp-json/oembed/)[^\'"]*[\'"][^>]*>\s*', '', text)
    text = re.sub(r'<link[^>]+href=[\'"]//127\.0\.0\.1[^\'"]*[\'"][^>]*>\s*', '', text)

    # Collect local asset URLs (CSS, JS, images, fonts)
    pattern = re.escape(BASE) + r'(/wp-(?:content|includes)/[^\s"\'<>)]+)'
    for match in re.findall(pattern, text):
        clean_path = html_unescape(match).split('#')[0]
        asset_urls.add(clean_path)

    # Also catch escaped JSON URLs inside importmaps / script-modules
    esc_base = BASE.replace('/', r'\/')
    esc_pattern = re.escape(esc_base) + r'(\\/wp-(?:content|includes)\\/[^\s"\'<>)]+)'
    for match in re.findall(esc_pattern, text):
        asset_urls.add(match.replace(r'\/', '/').split('#')[0])

    # Rewrite bare home URL attributes BEFORE stripping BASE so <a href="BASE"> becomes href="/"
    text = re.sub(r'(href|action)=(["\'])' + re.escape(BASE) + r'\2', r'\1=\2/\2', text)

    # Preserve public origin in og:url, profile og:image, and encoded/raw Share URLs
    enc_base_url = urllib.parse.quote(BASE, safe='')
    enc_pub_url = urllib.parse.quote(PUBLIC_ORIGIN, safe='')
    text = text.replace(enc_base_url, enc_pub_url)
    text = re.sub(r'(<meta\s+property="og:url"\s+content=")' + re.escape(BASE), r'\g<1>' + PUBLIC_ORIGIN, text)
    text = re.sub(r'(data-pks-share-url=")' + re.escape(BASE), r'\g<1>' + PUBLIC_ORIGIN, text)
    is_profile_og = 'property="og:type" content="profile"' in text
    if is_profile_og:
        text = re.sub(r'(<meta\s+property="og:image"\s+content=")' + re.escape(BASE), r'\g<1>' + PUBLIC_ORIGIN, text)
        text = re.sub(r'(<meta\s+name="twitter:image"\s+content=")' + re.escape(BASE), r'\g<1>' + PUBLIC_ORIGIN, text)

    # Canonical must be an absolute public URL, not root-relative.
    text = re.sub(r'(<link\s+rel="canonical"\s+href=")[^"]*(")',
                  r'\g<1>' + PUBLIC_ORIGIN + route + r'\g<2>', text)
    # Rewrite absolute local URLs to root-relative
    text = text.replace(BASE + '/', '/')
    text = text.replace(BASE, '')
    text = text.replace(esc_base + r'\/', r'\/')
    text = text.replace(esc_base, '')
    # Rewrite og:image to default site card on non-profile pages
    og_img = f'{PUBLIC_ORIGIN}/wp-content/themes/pensioner-kallyan/assets/og-logo.jpg'
    if 'property="og:image"' in text:
        if not is_profile_og:
            text = re.sub(r'(<meta\s+property="og:image"\s+content=")[^"]+(")', r'\g<1>' + og_img + r'\g<2>', text)
            text = re.sub(r'(<meta\s+name="twitter:image"\s+content=")[^"]+(")', r'\g<1>' + og_img + r'\g<2>', text)
    else:
        og_tags = (
            f'<meta property="og:type" content="website" />\n'
            f'<meta property="og:image" content="{og_img}" />\n'
            f'<meta property="og:image:width" content="1200" />\n'
            f'<meta property="og:image:height" content="630" />\n'
            f'<meta name="twitter:card" content="summary_large_image" />\n'
            f'<meta name="twitter:image" content="{og_img}" />\n'
        )
        text = text.replace('</head>', og_tags + '</head>', 1)
    return text.encode('utf-8')

def html_unescape(s):
    import html
    return html.unescape(s)

for route in routes:
    raw = fetch(BASE + route)
    out_dir = DIST if route == '/' else DIST / route.strip('/')
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'index.html').write_bytes(clean_html(raw, route))

# Export static fallback JSON for [pks_district_hub] & [pks_member_map] across all 64 districts
district_pool = set(['ঢাকা'])
map_json_path = ROOT / 'plugin/pks-demo/bd-districts-map.json'
if map_json_path.is_file():
    map_geo = json.loads(map_json_path.read_text('utf-8'))
    for dg in map_geo.get('districts') or []:
        if dg.get('bn'):
            district_pool.add(dg['bn'].strip())
for entry in data:
    if entry.get('kind') == 'pks_profile' and entry.get('status') != 'pending':
        d_val = (entry.get('meta') or {}).get('_pks_member_district', '')
        if d_val:
            district_pool.add(d_val.strip())

static_districts = {}
for d_name in sorted(district_pool):
    all_rows = []
    page_num = 1
    while True:
        q_url = f"{BASE}/wp-json/pks/v1/district-members?district={urllib.parse.quote(d_name)}&page={page_num}&per_page=24"
        try:
            payload = json.loads(fetch(q_url).decode('utf-8'))
        except Exception:
            break
        batch = payload.get('members') or []
        for m in batch:
            for ukey in ('link', 'avatar_url'):
                if isinstance(m.get(ukey), str) and m[ukey].startswith(BASE):
                    m[ukey] = m[ukey][len(BASE):] or '/'
            if m.get('avatar_url'):
                parsed = urllib.parse.urlparse(m['avatar_url'])
                if parsed.path.startswith('/wp-'):
                    asset_urls.add(parsed.path)
            all_rows.append(m)
        if page_num >= int(payload.get('total_pages') or 1):
            break
        page_num += 1
    static_districts[d_name] = all_rows

static_api_dir = DIST / 'wp-json/pks/v1'
static_api_dir.mkdir(parents=True, exist_ok=True)
(static_api_dir / 'district-members-static.json').write_text(
    json.dumps({'districts': static_districts}, ensure_ascii=False),
    encoding='utf-8',
)

# Export 404 page. Verify it is a real 404: some local setups answer unknown
# routes with the homepage (HTTP 200), which previously shipped a 404.html
# byte-identical to index.html. Detect that and write a real 404 instead.
try:
    with opener.open(BASE + '/non-existent-pks-404-page/', timeout=20) as resp:
        status_404 = resp.status
        body_404 = clean_html(resp.read(), '/404.html')
except urllib.error.HTTPError as err:
    status_404 = err.code
    body_404 = clean_html(err.read(), '/404.html')
home_bytes = (DIST / 'index.html').read_bytes() if (DIST / 'index.html').exists() else b''
if status_404 == 200 or body_404 == home_bytes:
    print(f'WARN: unknown route returned status {status_404} / homepage copy; '
          'writing a standalone real 404.html instead. Check the WP 404 template.')
    body_404 = (
        '<!DOCTYPE html>\n<html data-pks-static="1" lang="bn">\n<head>\n'
        '<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1" />\n'
        '<meta name="robots" content="noindex" />\n'
        '<title>পেজটি পাওয়া যায়নি (404) — পেনশনার কল্যাণ সমিতি, বাংলাদেশ</title>\n'
        '<style>body{font-family:sans-serif;text-align:center;padding:4rem 1rem;color:#00253A}'
        'a{color:#0e5e40;font-weight:700}</style>\n</head>\n<body>\n'
        '<h1>পেজটি পাওয়া যায়নি</h1>\n'
        '<p>দুঃখিত, আপনি যে পেজটি খুঁজছেন সেটি নেই বা সরিয়ে ফেলা হয়েছে।</p>\n'
        '<p><a href="/">হোমপেজে ফিরুন</a></p>\n</body>\n</html>\n'
    ).encode('utf-8')
(DIST / '404.html').write_bytes(body_404)

# Download all collected static assets (ignoring query strings on disk)
downloaded = 0
seen_paths = set()
queue = list(sorted(asset_urls))
while queue:
    rel_with_q = queue.pop(0)
    rel_no_q = rel_with_q.split('?')[0]
    if rel_no_q in seen_paths or not rel_no_q.startswith('/wp-'):
        continue
    seen_paths.add(rel_no_q)
    target = DIST / rel_no_q.lstrip('/')
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        content = fetch(BASE + rel_with_q)
        target.write_bytes(content)
        downloaded += 1
        # If CSS or JS, discover relative url(...) or import references
        if rel_no_q.endswith('.css'):
            css_txt = content.decode('utf-8', errors='ignore')
            for ref in re.findall(r'url\(["\']?([^"\')]+)["\']?\)', css_txt):
                if ref.startswith('data:') or ref.startswith('http'):
                    continue
                resolved = urllib.parse.urljoin(rel_no_q, ref)
                if resolved.startswith('/wp-') and resolved.split('?')[0] not in seen_paths:
                    queue.append(resolved)
    except Exception as e:
        print(f'Warn: skipped {rel_with_q}: {e}')

# Ensure og-logo.jpg, favicons, DK mark & search-index.json are always included in static export
theme_assets_src = ROOT / 'theme/pensioner-kallyan/assets'
theme_assets_dst = DIST / 'wp-content/themes/pensioner-kallyan/assets'
theme_assets_dst.mkdir(parents=True, exist_ok=True)
for fname in ['og-logo.jpg', 'favicon.ico', 'favicon.png', 'apple-touch-icon.png', 'digital-kutum-logo.png', 'leaflet-official.pdf', 'search-index.json', 'cover-bg.jpg', 'logo-bn.png', 'logo.png']:
    fsrc = theme_assets_src / fname
    if fsrc.is_file():
        shutil.copyfile(fsrc, theme_assets_dst / fname)
        if fname in ('favicon.ico', 'favicon.png', 'apple-touch-icon.png'):
            shutil.copyfile(fsrc, DIST / fname)

idx_src = ROOT / 'search-index.json'
if idx_src.is_file():
    shutil.copyfile(idx_src, DIST / 'search-index.json')

# sitemap.xml for search engines (public origin, exported routes only)
today = datetime.date.today().isoformat()
sitemap_urls = ''.join(
    f'  <url><loc>{PUBLIC_ORIGIN}{route}</loc><lastmod>{today}</lastmod></url>\n'
    for route in routes
)
(DIST / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + sitemap_urls + '</urlset>\n',
    encoding='utf-8',
)

# robots.txt & _headers for Cloudflare Pages (caching + security headers)
(DIST / 'robots.txt').write_text(
    'User-agent: *\nDisallow: /wp-admin/\n'
    f'Sitemap: {PUBLIC_ORIGIN}/sitemap.xml\n',
    encoding='utf-8',
)
(DIST / '_headers').write_text(
    '/*\n'
    '  X-Content-Type-Options: nosniff\n'
    '  Referrer-Policy: strict-origin-when-cross-origin\n'
    '  X-Frame-Options: SAMEORIGIN\n'
    '  Permissions-Policy: camera=(), microphone=(), geolocation=()\n'
    '  Cache-Control: public, max-age=0, must-revalidate\n'
    '/wp-content/*\n'
    '  Cache-Control: public, max-age=31536000, immutable\n'
    '/wp-includes/*\n'
    '  Cache-Control: public, max-age=31536000, immutable\n',
    encoding='utf-8',
)
print(f'Exported {len(routes)} HTML routes + 404.html + {downloaded} static assets into {DIST}')
