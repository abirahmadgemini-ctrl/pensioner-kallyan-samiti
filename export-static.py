import html
import http.cookiejar
import json
import re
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
                if rpath and rpath not in routes:
                    routes.append(rpath)
except Exception:
    pass

asset_urls = set()

def fetch(url):
    with opener.open(url, timeout=30) as resp:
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

def clean_html(raw_html):
    text = raw_html.decode('utf-8', errors='replace')
    text = re.sub(r'<html\b', '<html data-pks-static="1"', text, count=1)
    text = strip_admin_bar(text)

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
    (out_dir / 'index.html').write_bytes(clean_html(raw))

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

# Export 404 page
try:
    with opener.open(BASE + '/non-existent-pks-404-page/', timeout=20) as resp:
        (DIST / '404.html').write_bytes(clean_html(resp.read()))
except urllib.error.HTTPError as err:
    (DIST / '404.html').write_bytes(clean_html(err.read()))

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

# Add robots.txt & _headers for clean Cloudflare Pages caching
(DIST / 'robots.txt').write_text('User-agent: *\nDisallow: /wp-admin/\n', encoding='utf-8')
print(f'Exported {len(routes)} HTML routes + 404.html + {downloaded} static assets into {DIST}')
