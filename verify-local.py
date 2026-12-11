import urllib.request
import urllib.parse
import http.cookiejar
from pathlib import Path
import json
import re
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parent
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
    with ZipFile(root / path) as z:
        assert z.testzip() is None
        assert set(required) <= set(z.namelist()), path
print('Both upload ZIPs passed integrity and package-layout checks.')

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:9413/'

def read(path):
    with opener.open(urllib.parse.urljoin(base, path), timeout=25) as response:
        assert response.status == 200, path
        return response.read()

data = json.loads((root / 'plugin/pks-demo/content.json').read_text('utf-8'))
prefixes = {'page': '', 'post': 'updates/', 'pks_demand': 'demand/', 'pks_profile': 'profile/'}
checked = 0
for entry in data:
    if entry.get('status') == 'pending':
        continue
    path = '/' if entry['slug'] == 'home' else '/' + prefixes[entry['kind']] + entry['slug'] + '/'
    document = read(path).decode('utf-8')
    assert 'There has been a critical error' not in document, path
    expected = 'আনুতোষিক' if path == '/' else ('সাধারণ সদস্যদের তালিকা' if entry['slug'] == 'members' else entry['title'].replace('&', '&amp;'))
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
        assert 'pks-dhub' in document and 'data-hub-search' in document and 'pks-dhub-no-divisions' in document and 'pks-dhub-step1' not in document, path
    if entry['slug'] == 'general-members':
        assert 'pks-mmap' in document and 'data-mmap-dist="ঢাকা"' in document and 'data-mmap-drawer-list' in document, path
    if entry['slug'] == 'upazila-committees':
        uhub_sec = document.split('data-pks-upazila-hub', 1)[1].split('</section>', 1)[0]
        assert 'pks-uhub' in document and 'data-uhub-search' in uhub_sec and 'pks-uhub-scrollbox' in uhub_sec and 'pks-dhub-step1' not in uhub_sec and 'ঢাকা বিভাগ' not in uhub_sec and '৬৪ জেলা' not in uhub_sec, path
    checked += 1

print(f'{checked} published pages, demands, posts, committee & member profiles verified (HTTP 200 & subpage covers).')

homepage = read('/').decode('utf-8')
homepage_text = re.sub(r'<[^>]+>', '', homepage)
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
assert 'নোটিশ বোর্ড (Notice Board)' not in homepage_text, 'Notice Board section should be removed from homepage'
assert 'pks-notice-board' not in homepage, 'Notice Board block should be removed from homepage'
assert 'pks-hero-notice-source' in homepage, 'Hero Urgent Notice data source should be present on homepage'
assert 'সাধারণ সদস্যদের জেলাভিত্তিক তালিকা (পৃষ্ঠা' not in homepage
assert 'সর্বশেষ সংবাদ ও নোটিশ বোর্ড' not in homepage, 'Combined News/Notice heading should be split'
print('All homepage sections, hero slider, navigation, and two-tier footer rendered.')

images = set(re.findall(r'src="(' + re.escape(base.rstrip('/')) + r'/wp-content/uploads/[^"]+\.jpg)"', homepage))
assert len(images) >= 5, f'Expected >=5 homepage images, found {len(images)}'
for url in images:
    assert read(url).startswith(b'\xff\xd8'), url

for admin in [
    '/wp-admin/site-editor.php',
    '/wp-admin/tools.php?page=pks-demo',
    '/wp-admin/edit.php?post_type=pks_profile&page=pks-membership-requests',
]:
    contents = read(admin).decode('utf-8')
    assert 'wp-admin-bar' in contents, admin
print(f'{len(images)} homepage images and all 3 WordPress admin endpoints verified.')
