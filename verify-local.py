"""Local verification for the Pensioner Kallyan site.

Usage:
    python verify-local.py [base_url]

Default base URL is http://127.0.0.1:9414/ to match README.md and
start-local.ps1 (run: ./start-local.ps1 -Port 9414). Pass a different
base URL as the first argument to override.

Every check is recorded; a failure does not stop the run. A pass/fail/
warn summary is printed at the end and the exit code is 1 if any check
failed, otherwise 0.
"""
import urllib.request
import urllib.parse
import http.cookiejar
from pathlib import Path
import json
import re
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parent

results = []  # (status, name, detail) with status in PASS/FAIL/WARN


def check(name, fn):
    try:
        detail = fn() or ''
        results.append(('PASS', name, str(detail)))
        return True
    except Exception as exc:  # noqa: BLE001 - report and continue
        results.append(('FAIL', name, f'{type(exc).__name__}: {exc}'))
        return False


def warn(name, detail):
    results.append(('WARN', name, detail))


# ---------------------------------------------------------------- ZIPs
for path, required in {
    'packages/pensioner-kallyan.zip': [
        'pensioner-kallyan/style.css',
        'pensioner-kallyan/theme.json',
        'pensioner-kallyan/templates/index.html',
        'pensioner-kallyan/assets/site.js',
        'pensioner-kallyan/parts/header.html',
        'pensioner-kallyan/parts/footer.html',
    ],
    'packages/pks-demo.zip': [
        'pks-demo/pks-demo.php',
        'pks-demo/membership.php',
        'pks-demo/membership.css',
        'pks-demo/membership.js',
        'pks-demo/content.json',
        'pks-demo/upazilas.json',
        'pks-demo/bd-districts-map.json',
    ],
}.items():
    def zip_check(path=path, required=required):
        with ZipFile(root / path) as z:
            assert z.testzip() is None, 'corrupt entry in zip'
            missing = set(required) - set(z.namelist())
            assert not missing, f'missing {sorted(missing)}'
    check(f'ZIP integrity/layout: {path}', zip_check)

# ---------------------------------------------------------------- site
opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:9414/'
if not base.endswith('/'):
    base += '/'


def read(path):
    with opener.open(urllib.parse.urljoin(base, path), timeout=25) as response:
        assert response.status == 200, path
        return response.read()


def entry_check(entry):
    prefixes = {'page': '', 'post': 'updates/',
                'pks_demand': 'demand/', 'pks_profile': 'profile/'}
    path = '/' if entry['slug'] == 'home' else \
        '/' + prefixes[entry['kind']] + entry['slug'] + '/'
    document = read(path).decode('utf-8')
    assert 'There has been a critical error' not in document, path
    expected = 'আনুতোষিক' if path == '/' else (
        'সাধারণ সদস্যদের তালিকা' if entry['slug'] == 'members'
        else entry['title'].replace('&', '&amp;'))
    assert expected in document, f'Missing expected text on {path}'
    if entry['kind'] == 'page' and entry['slug'] not in ('home', 'contact'):
        assert 'subpage-cover' in document, f'Missing subpage-cover on {path}'
    if entry['slug'] == 'membership':
        assert 'data-pks-membership' in document and 'membership.js' in document
    if entry['slug'] == 'our-advocacy':
        assert len(re.findall(r'class="[^"]*type-pks_demand', document)) == 10, path
    if entry['slug'] == 'committee':
        assert 'এসএম মনিরুল ইসলাম' in document, path
    if entry['slug'] in ('members', 'general-members', 'branches'):
        assert 'pks-dhub' in document and 'data-hub-search' in document \
            and 'pks-dhub-no-divisions' in document \
            and 'pks-dhub-step1' not in document, path
    if entry['slug'] == 'general-members':
        assert 'pks-mmap' in document and 'data-mmap-dist="ঢাকা"' in document \
            and 'data-mmap-drawer-list' in document, path
    if entry['slug'] == 'upazila-committees':
        uhub_sec = document.split('data-pks-upazila-hub', 1)[1].split('</section>', 1)[0]
        assert 'pks-uhub' in document and 'data-uhub-search' in uhub_sec \
            and 'pks-uhub-scrollbox' in uhub_sec \
            and 'pks-dhub-step1' not in uhub_sec \
            and 'ঢাকা বিভাগ' not in uhub_sec and '৬৪ জেলা' not in uhub_sec, path
    return path


try:
    data = json.loads((root / 'plugin/pks-demo/content.json').read_text('utf-8'))
except Exception as exc:  # noqa: BLE001
    data = []
    results.append(('FAIL', 'content.json readable', f'{type(exc).__name__}: {exc}'))

checked = 0
for entry in data:
    if entry.get('status') == 'pending':
        continue
    if check(f"page: {entry['kind']}/{entry['slug']}",
             lambda entry=entry: entry_check(entry)):
        checked += 1
print(f'{checked} published pages, demands, posts, committee & member '
      f'profiles passed their checks.')

homepage_holder = {}


def homepage_fetch():
    homepage_holder['html'] = read('/').decode('utf-8')
    return f"{len(homepage_holder['html'].encode('utf-8'))} bytes"


check('homepage fetch', homepage_fetch)
homepage = homepage_holder.get('html', '')
homepage_text = re.sub(r'<[^>]+>', '', homepage)


def homepage_markers():
    for marker in [
        'pks-hero-slider',
        'pks-hero-form-card',
        'pks-crimson-ribbon',
        'pks-crimson-stat-band',
        'pks-process-timeline-band',
        'আরও ছবি ও সকল অ্যালবাম দেখুন',
        'Primary menu',
        'footer-bottom',
    ]:
        assert marker in homepage, marker
    for text_marker in [
        'আমাদের ১০ দফা ন্যায্য দাবীসমূহ',
        'নির্বাহী কমিটির নামের তালিকা',
        'সচরাচর জিজ্ঞাসিত প্রশ্ন',
        'সর্বশেষ সংবাদ ও মিডিয়া (News)',
    ]:
        assert text_marker in homepage_text, text_marker
    assert 'নোটিশ বোর্ড (Notice Board)' not in homepage_text, \
        'Notice Board section should be removed from homepage'
    assert 'pks-notice-board' not in homepage, \
        'Notice Board block should be removed from homepage'
    assert 'pks-hero-notice-source' in homepage, \
        'Hero Urgent Notice data source should be present on homepage'
    assert 'সাধারণ সদস্যদের জেলাভিত্তিক তালিকা (পৃষ্ঠা' not in homepage
    assert 'সর্বশেষ সংবাদ ও নোটিশ বোর্ড' not in homepage, \
        'Combined News/Notice heading should be split'


if homepage:
    check('homepage sections/markers', homepage_markers)
else:
    warn('homepage sections/markers', 'skipped: homepage fetch failed')

images = set(re.findall(
    r'src="(' + re.escape(base.rstrip('/')) + r'/wp-content/uploads/[^"]+\.jpg)"',
    homepage))


def images_check():
    assert len(images) >= 5, f'Expected >=5 homepage images, found {len(images)}'
    for url in images:
        assert read(url).startswith(b'\xff\xd8'), url
    return f'{len(images)} JPEG images'


if homepage:
    check('homepage images are JPEG', images_check)
else:
    warn('homepage images are JPEG', 'skipped: homepage fetch failed')

for admin in [
    '/wp-admin/site-editor.php',
    '/wp-admin/tools.php?page=pks-demo',
    '/wp-admin/edit.php?post_type=pks_profile&page=pks-membership-requests',
]:
    def admin_check(admin=admin):
        contents = read(admin).decode('utf-8')
        assert 'wp-admin-bar' in contents, admin
    check(f'admin endpoint: {admin}', admin_check)

# ---------------------------------------------------------------- dist
dist = root / 'dist'
if not dist.is_dir():
    warn('dist checks', 'dist/ not found; run export-static.py first')
else:
    dist_index = dist / 'index.html'
    dist_404 = dist / '404.html'

    def dist_404_check():
        assert dist_index.is_file(), 'dist/index.html missing'
        assert dist_404.is_file(), 'dist/404.html missing'
        assert dist_404.read_bytes() != dist_index.read_bytes(), \
            'dist/404.html is identical to dist/index.html'
        return f'404={dist_404.stat().st_size} B, index={dist_index.stat().st_size} B'

    check('dist 404 differs from index', dist_404_check)
    check('dist sitemap.xml exists',
          lambda: (_ for _ in ()).throw(AssertionError('missing'))
          if not (dist / 'sitemap.xml').is_file() else 'present')
    check('dist _headers exists',
          lambda: (_ for _ in ()).throw(AssertionError('missing'))
          if not (dist / '_headers').is_file() else 'present')

    def dist_homepage():
        assert dist_index.is_file(), 'dist/index.html missing'
        size = dist_index.stat().st_size
        html = dist_index.read_text('utf-8', errors='replace')
        assert 'lang="bn"' in html[:2000], 'dist homepage lang is not bn'
        if size > 600_000:
            warn('dist homepage size',
                 f'{size} bytes (>600 KB; map SVG may still be inline)')
        return f'{size} bytes, lang=bn'

    check('dist homepage size + lang bn', dist_homepage)
    check('dist has no sample-page',
          lambda: (_ for _ in ()).throw(AssertionError('dist/sample-page exists'))
          if (dist / 'sample-page').exists() else 'absent')

# ---------------------------------------------------------------- summary
passed = [r for r in results if r[0] == 'PASS']
failed = [r for r in results if r[0] == 'FAIL']
warned = [r for r in results if r[0] == 'WARN']
print()
print(f'=== Summary: {len(passed)} passed, {len(failed)} failed, '
      f'{len(warned)} warnings (base: {base}) ===')
for status, name, detail in warned:
    print(f'WARN  {name}: {detail}')
for status, name, detail in failed:
    print(f'FAIL  {name}: {detail}')
sys.exit(1 if failed else 0)
