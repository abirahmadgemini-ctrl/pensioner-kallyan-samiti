import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
esc = html.escape

def block(name, body=None, **attrs):
    props = ' ' + json.dumps(attrs, ensure_ascii=False).replace('--', '\\u002d\\u002d') if attrs else ''
    if body is None:
        return f'<!-- wp:{name}{props} /-->'
    return f'<!-- wp:{name}{props} -->\n{body}\n<!-- /wp:{name} -->'

def p(text, cls=''):
    return block('paragraph', f'<p{" class=" + chr(34) + cls + chr(34) if cls else ""}>{text}</p>', **({'className': cls} if cls else {}))

def h(text, level=2):
    return block('heading', f'<h{level} class="wp-block-heading">{text}</h{level}>', **({'level': level} if level != 2 else {}))

def btn(text, url, cls=''):
    c = f' {cls}' if cls else ''
    attrs = {'className': cls} if cls else {}
    return block('button', f'<div class="wp-block-button{c}"><a class="wp-block-button__link wp-element-button" href="{esc(url, quote=True)}">{esc(text)}</a></div>', **attrs)

def btns(*links):
    items = ''.join(btn(link[0], link[1], link[2] if len(link) > 2 else '') for link in links)
    return block('buttons', '<div class="wp-block-buttons">' + items + '</div>')

def group(body, cls='', align='', bg='', colour=''):
    attrs = dict(layout={'type': 'constrained'})
    classes = ['wp-block-group']
    for attr, value, css in [
        ('className', cls, cls),
        ('align', align, 'align' + align),
        ('backgroundColor', bg, 'has-' + bg + '-background-color has-background'),
        ('textColor', colour, 'has-' + colour + '-color has-text-color'),
    ]:
        if value:
            attrs[attr] = value
            classes.append(css)
    return block('group', '<div class="' + ' '.join(classes) + '">' + body + '</div>', **attrs)

def columns(items, cls='', align='wide', widths=None):
    cols = ''
    for i, item in enumerate(items):
        width = widths[i] if widths else ''
        style = f' style="flex-basis:{width}"' if width else ''
        cols += block('column', f'<div class="wp-block-column"{style}>{item}</div>', **({'width': width} if width else {}))
    return block('columns', f'<div class="wp-block-columns align{align}{(" " + cls) if cls else ""}">{cols}</div>', align=align, **({'className': cls} if cls else {}))

def img(key, alt):
    return block('image', '<figure class="wp-block-image size-full"><img src="{{media:' + key + '}}" alt="' + esc(alt, quote=True) + '"/></figure>', sizeSlug='full', linkDestination='none')

def stat_strip(stats):
    cards = []
    for num, label, accent in stats:
        cards.append(group(p(esc(num), 'pks-stat-num') + p(esc(label)), f'pks-stat-card {accent}'.strip()))
    return columns(cards, 'pks-stat-strip')

def subpage_cover(image_key, tag, title, summary):
    src = '{{media:' + image_key + '}}'
    gradient = 'linear-gradient(102deg, rgba(6,50,34,0.88) 0%, rgba(11,72,48,0.68) 44%, rgba(14,92,60,0.28) 76%, rgba(6,40,26,0.16) 100%)'
    inner = group(
        p(esc(tag), 'eyebrow') + h(esc(title), 1) + p(esc(summary)),
        'subpage-cover-content',
        'wide',
    )
    return block(
        'cover',
        '<div class="wp-block-cover alignfull subpage-cover">'
        + f'<span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim wp-block-cover__gradient-background" style="background:{gradient}"></span>'
        + f'<img class="wp-block-cover__image-background" alt="" src="{src}" data-object-fit="cover"/>'
        + '<div class="wp-block-cover__inner-container">' + inner + '</div></div>',
        url=src,
        dimRatio=100,
        customGradient=gradient,
        align='full',
        className='subpage-cover',
        isUserOverlayColor=False,
        layout={'type': 'default'},
    )

def section(body, bg='', cls='section-band'):
    return group(body, cls, 'full', bg)

def faq(question, answer, open_default=False):
    attrs = {'showContent': True} if open_default else {}
    open_attr = ' open' if open_default else ''
    return block('details', f'<details class="wp-block-details"{open_attr}><summary>{esc(question)}</summary>{p(esc(answer))}</details>', **attrs)

def query(post_type, number, cls, category=None, grid=False, pages=False, query_id=1, grid_columns=3, member_group=None):
    props = {
        'perPage': number,
        'pages': 0,
        'offset': 0,
        'postType': post_type,
        'order': 'asc' if post_type == 'pks_demand' else 'desc',
        'orderBy': 'title' if post_type == 'pks_demand' else 'date',
        'author': '',
        'search': '',
        'exclude': [],
        'sticky': 'exclude',
        'inherit': False,
    }
    if category:
        props['taxQuery'] = {'category': ['{{category:' + category + '}}']}
    elif member_group:
        props['taxQuery'] = {'pks_member_group': ['{{group:' + member_group + '}}']}
    card = block('post-featured-image', isLink=True, sizeSlug='large') if grid else ''
    card += block('post-title', level=3, isLink=True)
    if post_type == 'post':
        card += block('post-date', fontSize='small')
    card += block('post-excerpt', moreText='প্রোফাইল দেখুন' if post_type == 'pks_profile' else ('বিস্তারিত পড়ুন' if grid else 'বিস্তারিত দেখুন'), excerptLength=26)
    post_template = block('post-template', card, **({'layout': {'type': 'grid', 'columnCount': grid_columns}} if grid else {}))
    if pages:
        post_template += block('query-pagination', '<div class="wp-block-query-pagination">' + block('query-pagination-previous') + block('query-pagination-numbers') + block('query-pagination-next') + '</div>')
    no_results = block('query-no-results', p('তথ্য যুক্ত হলে এখানে প্রকাশিত হবে।'))
    return block('query', f'<div class="wp-block-query alignwide {cls}">{post_template}{no_results}</div>', queryId=query_id, query=props, align='wide', className=cls)

data = []

def add(slug, title, summary, content, kind='page', category=None, image=None, member_group=None, status='publish', meta=None):
    data.append(dict(slug=slug, title=title, summary=summary, content=content, kind=kind, category=category, image=image, member_group=member_group, status=status, meta=meta or {}))

def page(slug, title, summary, tag, cover_image, body):
    add(slug, title, summary, subpage_cover(cover_image, tag, title, summary) + section(body))

# ---------------------------------------------------------------------------
# 1. দশ দফা ন্যায্য দাবীসমূহ (পিডিএফ থেকে ১০টি মূল দফা)
# ---------------------------------------------------------------------------
agenda = [
    (
        'gratuity-restoration',
        '০১. পেনশনবিধিতে সংশোধন ও ন্যায্যতা প্রতিষ্ঠাকরণ',
        '৫০% আনুতোষিক প্রাপ্তদের জমাকৃত অর্থ ৫০% ফেরৎ অথবা পেনশন ৫০% বৃদ্ধি, ১০০% উত্তোলনকারীদের ১০ বছরে পেনশন পুনর্বহাল ও ০১/০৭/২০১৭ থেকে বকেয়া পরিশোধ।',
        'hero-2',
        'বিগত ২০১৭ ও ২০১৮ খ্রিস্টাব্দে পরিবর্তিত পেনশনবিধিতে প্রয়োজনীয় সংশোধন করে পেনশনারদের জন্য একটি ইনসাফভিত্তিক পদক্ষেপ গ্রহণ করতে হবে।',
        'দশ দফার প্রথম ও প্রধান দাবি',
        'পেনশনারদের জন্য ন্যায্যতা প্রতিষ্ঠা ও কর্তনকৃত ৫০% আনুতোষিক ফেরৎ',
        [
            'ক) বর্তমান পেনশনারদের ন্যায্যতা প্রতিষ্ঠার লক্ষ্যে ৫০% আনুতোষিক প্রাপ্তদের জমাকৃত অর্থ ৫০% ফেরৎ প্রদান অথবা প্রাপ্ত পেনশন অতিরিক্ত ৫০% বৃদ্ধি করে দেওনা নির্ধারণপূর্বক পেনশনের ব্যবস্থা করতে হবে।',
            'খ) মানবিক কারণে ১০০% আনুতোষিক গ্রহণকারীদের ১০ বছর পর পেনশনের আওতায় আনয়ন এবং ৫০% আনুতোষিক প্রাপ্তদের সুবিধাও ১০ বছর হতে কার্যকর করতে হবে।',
            'গ) ২০১৭ খ্রিস্টাব্দের পূর্বের অবসরপ্রাপ্তদের (৯০%−৮০% = ১০%) অর্থের অতিরিক্ত কর্তনকৃত টাকা ০১/০৭/২০১৭ খ্রিস্টাব্দ হতে বকেয়া পরিশোধপূর্বক উল্লেখিত টাকা হতে প্রদানকৃত ভাতা ও অন্যান্য সুবিধা দ্বিগুণ করতে হবে।',
        ],
    ),
    (
        'pension-rules',
        '০২. পেনশনবিধি-১৯৯৪ পুনরায় চালুকরণ',
        'অবসরপ্রাপ্ত সরকারি কর্মকর্তা-কর্মচারীদের জন্য প্রণীত পেনশন বিধি-১৯৯৪ পুনরায় চালু করে ৫০% কিংবা ১০০% আনুতোষিক গ্রহণের স্বাধীন সিদ্ধান্ত ফিরিয়ে দেওয়া।',
        'notes',
        'অবসরপ্রাপ্ত সরকারি কর্মকর্তা-কর্মচারীদের জন্য প্রণীত “পেনশন বিধি-১৯৯৪” পুনরায় চালু করতে হবে।',
        'পেনশন কর্মসূচি সংস্কার',
        'পেনশন কার্যক্রম সহজীকরণ ও স্বেচ্ছামূলক আনুতোষিক নির্বাচনের অধিকার পুনঃপ্রতিষ্ঠা।',
        [
            'পেনশন কার্যক্রম সহজীকরণসহ ৫০% কিংবা ১০০% আনুতোষিক গ্রহণের স্বাধীন সিদ্ধান্ত চাকুরীরত অর্থের মালিকানা হিসাবে পেনশনারের উপর ছেড়ে দিতে হবে।',
        ],
    ),
    (
        'allowances',
        '০৩. আনুতোষিকের হার বৃদ্ধিকরণ (৩৫০/- টাকা)',
        'বাজার মূল্যের সাথে সঙ্গতি রেখে আনুতোষিক নির্ধারণের হার প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হারে নির্ধারণ।',
        'discussion',
        'জীবনযাত্রার ব্যয় ও মুদ্রাস্ফীতির সাথে সামঞ্জস্য রেখে আনুতোষিকের হার যুগোপযোগী করা অপরিহার্য।',
        'আনুতোষিক সমন্বয়',
        'প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হার কার্যকর করতে হবে।',
        [
            'বাজার মূল্যের সাথে সঙ্গতি রেখে আনুতোষিক নির্ধারণের হার প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হারে আনুতোষিক নির্ধারণ এবং মাসিক পেনশন নির্ধারণ পদ্ধতি পরিবর্তন করতে হবে।',
        ],
    ),
    (
        'minimum-pension',
        '০৪. সর্বনিম্ন পেনশন ২০ হাজার টাকা নির্ধারণ',
        '৩০/০৬/২০১৭ পূর্বের পেনশনারদের জমাকৃত আনুতোষিকের বর্তমান মূল্য অনুযায়ী ৬০+ বছর বয়সী দুই সদস্যের পরিবারের জন্য সর্বনিম্ন পেনশন ২০,০০০/- টাকা।',
        'hero-1',
        'প্রবীণ পেনশনারদের মৌলিক বাসস্থান, খাদ্য ও নিত্যপ্রয়োজনীয় ব্যয় মেটাতে সর্বনিম্ন পেনশন সীমা পুনর্নির্ধারণ জরুরি।',
        'মৌলিক সুরক্ষা সীমা',
        'দুই সদস্যের পরিবার পরিচালনার জন্য মাসিক সর্বনিম্ন পেনশন ২০,০০০/- টাকা।',
        [
            '৩০/০৬/২০১৭ তারিখের পূর্বের পেনশনারদের জমাকৃত আনুতোষিকের টাকার বর্তমান মূল্য অনুযায়ী ষাটোর্ধ (৬০) বছর বয়সী দুই সদস্যের পরিবার পরিচালনার জন্য বাড়ি ভাড়াসহ অন্যান্য খরচ মিটানোর প্রয়োজনে সর্বনিম্ন পেনশন ২০,০০০/- টাকা নির্ধারণ করতে হবে।',
        ],
    ),
    (
        'senior-services',
        '০৫. সিনিয়র সিটিজেন সুবিধা (৬০+ রেশন/ভাতা)',
        'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের মানবিক কারণে সিনিয়র সিটিজেন ঘোষণা করে দুই ইউনিট রেশন বা সমপরিমাণ ভাতা প্রদান।',
        'meeting',
        'রাষ্ট্রের প্রবীণ নাগরিক হিসেবে ৬০ বছর পূর্ণ হওয়ার সাথে সাথে প্রাতিষ্ঠানিক সিনিয়র সিটিজেন মর্যাদা ও খাদ্য নিরাপত্তা নিশ্চিত করতে হবে।',
        'সিনিয়র সিটিজেন সহায়তা',
        '৬০+ বয়সী সকল পেনশনারদের দুই ইউনিট রেশন বা সমপরিমাণ ভাতা প্রদান।',
        [
            'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের মানবিক কারণে সিনিয়র সিটিজেন ঘোষণা করে দুই ইউনিট রেশন বা সমপরিমাণ ভাতা প্রদান করতে হবে।',
        ],
    ),
    (
        'family-pension-security',
        '০৬. পারিবারিক পেনশন ও ২০ বছরের নিশ্চয়তা',
        'পারিবারিক পেনশন কমপক্ষে ২০ বছর চালু রাখা, পূর্বে বিলুপ্ত হলে জমাকৃত আনুতোষিকের ৫০% ফেরৎ এবং ১০০% উত্তোলনকারীর স্ত্রী ও প্রতিবন্ধী সন্তানের নিয়মিত পেনশন।',
        'hall',
        'অবসরপ্রাপ্ত সদস্যের অবর্তমানে পরিবারের অসহায়ত্ব দূর করতে পারিবারিক পেনশনের দীর্ঘমেয়াদী আইনি সুরক্ষা প্রয়োজন।',
        'পরিবার সুরক্ষা',
        'কমপক্ষে ২০ বছরের পারিবারিক পেনশন নিশ্চয়তা ও প্রযোজ্য ওয়ারিশ সুরক্ষা।',
        [
            'পারিবারিক পেনশন কমপক্ষে ২০ বছর চালু রাখতে হবে, ২০ বছরের পূর্বে বিলুপ্ত করা যাবে না।',
            'পেনশন বিলুপ্ত করতে হলে জমাকৃত আনুতোষিকের ৫০% ওয়ারিশদের অনুকূলে ফেরৎ দিতে হবে এবং ১০০% উত্তোলনকারীদের স্ত্রী ও প্রতিবন্ধী সন্তানদের নিয়মিত পেনশনের আওতায় আনতে হবে।',
        ],
    ),
    (
        'exceptional-cases',
        '০৭. বিশেষ ক্ষেত্রে তিন প্রজন্ম পর্যন্ত পেনশন',
        'নেহায়েত মানবিক দিক বিবেচনা করে বিশেষ চাহিদাসম্পন্ন সদস্যদের ক্ষেত্রে তিন প্রজন্ম পর্যন্ত পেনশনের আওতায় আনয়ন।',
        'hero-3',
        'বিশেষ চাহিদাসম্পন্ন ও নির্ভরশীল উত্তরাধিকারীদের মানবিক সুরক্ষা রাষ্ট্রের নৈতিক দায়িত্ব।',
        'বিশেষ মানবিক সুরক্ষা',
        'বিশেষ চাহিদাসম্পন্ন পরিবারের জন্য তিন প্রজন্ম পর্যন্ত পেনশন নিরাপত্তা।',
        [
            'নেহায়েত মানবিক দিক বিবেচনা নিয়ে বিশেষ ক্ষেত্রে (বিশেষ চাহিদাসম্পন্ন সদস্যদের ক্ষেত্রে) তিন প্রজন্ম পর্যন্ত পেনশনের আওতায় আনতে হবে।',
        ],
    ),
    (
        'medical-allowance',
        '০৮. মৃত্যুজনিত সহায়তা ও চিকিৎসা ভাতা (১৫,০০০/-)',
        'দাফন খরচ পরিশোধ, জটিল রোগের আর্থিক প্রিমিয়াম ভাতা এবং ৬৫+ বয়সের পেনশনারদের চিকিৎসা ভাতা প্রতি মাসে সর্বনিম্ন ১৫,০০০/- টাকা নির্ধারণ।',
        'hero-3',
        'বার্ধক্যে হৃদরোগ, ডায়াবেটিস ও জটিল চিকিৎসার ব্যয় বর্তমান ভাতায় বহন করা অসম্ভব।',
        'স্বাস্থ্য ও দাফন সুরক্ষা',
        '৬৫+ বয়সে মাসিক সর্বনিম্ন ১৫,০০০/- টাকা চিকিৎসা ভাতা ও দাফন সহায়তা।',
        [
            'মৃত্যুজনিত কারণে পেনশনারদের দাফন খরচ পরিশোধ এবং জটিল রোগের চিকিৎসার জন্য আর্থিক প্রিমিয়াম ভাতাসহ ৬৫ বছরের অধিক বয়সের পেনশনারদের চিকিৎসা ভাতা প্রতি মাসে সর্বনিম্ন ১৫,০০০/- টাকা করতে হবে।',
        ],
    ),
    (
        'spouse-pension',
        '০৯. দ্বিতীয় স্ত্রী/স্বামীর পেনশন',
        'পেনশনারদের স্ত্রী/স্বামীর মৃত্যুর পর দ্বিতীয় স্ত্রী/স্বামীকে রাষ্ট্রের স্বাধীন ও অসহায় নাগরিক হিসেবে পেনশনের আওতায় আনয়ন।',
        'hero-1',
        'জীবনসঙ্গীর মৃত্যুর পর প্রবীণ অবস্থায় দ্বিতীয় স্ত্রী/স্বামী যেন কোনোভাবে বঞ্চিত না হন তা নিশ্চিত করতে হবে।',
        'অন্তর্ভুক্তিমূলক পারিবারিক অধিকার',
        'দ্বিতীয় স্ত্রী/স্বামীকেও নিয়মিত পারিবারিক পেনশনের আওতায় আনয়ন।',
        [
            'পেনশনারদের স্ত্রী/স্বামীর মৃত্যুর পর দ্বিতীয় স্ত্রী/স্বামীকে রাষ্ট্রের স্বাধীন ও অসহায় নাগরিক হিসেবে পেনশনের আওতায় আনতে হবে।',
        ],
    ),
    (
        'senior-dignity',
        '১০. প্রবীণ নাগরিকের বিশেষ মর্যাদা (৬০+)',
        'ষাটোর্ধ (৬০) সকল পেনশনারদের “প্রবীণ নাগরিকের বিশেষ মর্যাদা” প্রদানপূর্বক ট্রেন, বাস ও চিকিৎসাকেন্দ্রসহ প্রয়োজনীয় ক্ষেত্রে বিশেষ সুবিধা।',
        'meeting',
        'জনপরিবহন ও হাসপাতালে অগ্রাধিকার সেবা প্রবীণদের দৈনন্দিন চলাচল ও সম্মানের জন্য অপরিহার্য।',
        'নাগরিক সম্মান ও অগ্রাধিকার',
        'ট্রেন, বাস, হাসপাতাল ও জনসেবায় প্রবীণ নাগরিকদের অগ্রাধিকার সুবিধা।',
        [
            'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের “প্রবীণ নাগরিকের বিশেষ মর্যাদা” প্রদানপূর্বক ট্রেন, বাস ও চিকিৎসাকেন্দ্রসহ প্রয়োজনীয় ক্ষেত্রে বিশেষ সুবিধা প্রদান করতে হবে।',
        ],
    ),
]

for slug, title, short, img_key, lead, point_tag, point_heading, bullets in agenda:
    body = (
        subpage_cover(img_key, f'দশ দফা সনদ · {point_tag}', title, short)
        + section(
            h(point_heading)
            + p(esc(lead))
            + ''.join(p(esc(item)) for item in bullets)
            + btns(('সব ১০ দফা দেখুন', '/our-advocacy/'), ('রেজিস্ট্রেশন ফর্ম', '/membership/'), ('মূল লিফলেট (PDF)', '/leaflet/'))
        )
    )
    add(slug, title, short, body, 'pks_demand', image=img_key)

# ---------------------------------------------------------------------------
# 2. হোমপেজ (কভারের ওপরে হেডার-মেনু + ডান পাশে রেজিস্ট্রেশন কার্ড + PDF সেকশন)
# ---------------------------------------------------------------------------
quick_reg_card = block('shortcode', '[pks_quick_reg]')

def hero_slide(image_key, eyebrow_txt, heading_txt, lead_txt, primary_cta, secondary_cta, heading_level=1, include_form=False):
    src = '{{media:' + image_key + '}}'
    gradient = 'linear-gradient(102deg, rgba(6,52,35,0.92) 0%, rgba(10,74,49,0.78) 34%, rgba(14,92,60,0.22) 52%, rgba(6,40,26,0.0) 64%)'
    left_copy = group(
        p(esc(eyebrow_txt), 'eyebrow')
        + h(heading_txt, heading_level)
        + p(esc(lead_txt))
        + btns(primary_cta, secondary_cta),
        'hero-content',
    )
    if include_form:
        inner = columns([left_copy, quick_reg_card], 'pks-hero-grid', 'wide', ['56%', '44%'])
    else:
        inner = left_copy
    return block(
        'cover',
        '<div class="wp-block-cover alignfull homepage-cover">'
        + f'<span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim wp-block-cover__gradient-background" style="background:{gradient}"></span>'
        + f'<img class="wp-block-cover__image-background" alt="" src="{src}" data-object-fit="cover"/>'
        + '<div class="wp-block-cover__inner-container">' + inner + '</div></div>',
        url=src,
        dimRatio=100,
        customGradient=gradient,
        align='full',
        className='homepage-cover',
        isUserOverlayColor=False,
        layout={'type': 'default'},
    )

hero_slider = group(
    hero_slide(
        'seminar-pdf',
        'পেনশনার কল্যাণ সমিতি, বাংলাদেশ · সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধনপ্রাপ্ত',
        'কর্তনকৃত ৫০% <span class="has-sky-color">আনুতোষিক</span> ফেরৎ চাই',
        'ন্যায়ভিত্তিক, বৈষম্যহীন এবং মানবিক পেনশন নীতি প্রণয়নসহ পেনশনার ও দেশের প্রবীণ নাগরিকদের জন্য স্বতন্ত্র মন্ত্রণালয় প্রতিষ্ঠায় ঐক্যবদ্ধ হোন।',
        ('দশ দফা দাবি দেখুন', '/our-advocacy/'),
        ('মূল লিফলেট (PDF)', '/leaflet/'),
        heading_level=1,
        include_form=False,
    )
    + hero_slide(
        'hero-1',
        'স্থাপিত: ২০২৬ · ৬৪ জেলায় সাংগঠনিক বিস্তার',
        'সর্বক্ষেত্রে <span class="has-sky-color">Same Grade Same Pension</span> ২০২৮',
        'প্রতি বছর ২৭ জুন জাতীয় পেনশন দিবস পালন ও পেনশনারদের ন্যায্য অধিকার প্রতিষ্ঠায় সারা বাংলাদেশের অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের সম্মিলিত উদ্যোগ।',
        ('নিবন্ধন ফর্ম পূরণ করুন', '/membership/'),
        ('নির্বাহী কমিটি ২০২৫–২৬', '/committee/'),
        heading_level=2,
        include_form=False,
    )
    + hero_slide(
        'hero-2',
        'পারিবারিক নিরাপত্তা ও প্রবীণ মর্যাদা',
        'সর্বনিম্ন পেনশন ২০,০০০/- ও <span class="has-sky-color">চিকিৎসা ভাতা ১৫,০০০/-</span>',
        '২০ বছরের পারিবারিক পেনশন নিশ্চয়তা, ৬০+ বয়সে রেশন ও পরিবহন সুবিধা এবং বিশেষ চাহিদাসম্পন্ন সন্তানদের জন্য ৩ প্রজন্ম পর্যন্ত পেনশন দাবি।',
        ('কার্যক্রম ও সেবামূলক কাজ', '/social-work/'),
        ('সদস্য নামের তালিকা', '/members/'),
        heading_level=2,
        include_form=False,
    ),
    'pks-hero-slider',
    'full',
)

quick_reg_section = section(quick_reg_card, 'cream', 'section-band pks-quick-reg-band')

# Section 2: Opening Appeal & Strategic Pillars from PDF
pdf_appeal = section(
    p('লিফলেটের উদ্বোধনী আহ্বান · PENSIONERS WELFARE ASSOCIATION, BANGLADESH', 'eyebrow')
    + h('সম্মানিত পেনশনার ভাই ও বোনেরা, আসসালামু আলাইকুম')
    + p('সারা জীবন শ্রম ও মেধা দিয়ে দেশ ও সমাজের সেবা করার পর শেষ বয়সে মর্যাদার সাথে বেঁচে থাকা প্রতিটি নাগরিকের মৌলিক অধিকার। কিন্তু বর্তমান পেনশন ব্যবস্থায় অমানবিক বৈষম্য, জটিলতা এবং বাজার দরের সাথে অসামঞ্জস্য ভাতার কারণে অবসরপ্রাপ্ত প্রবীণ নাগরিকগণ চরম মানবেতর জীবনযাপন করতেছেন। মানবিক বিবেচনায় অবিলম্বে আমাদের ন্যায্য অধিকার প্রতিষ্ঠা করার জন্য সদাশয় সরকারের প্রতি জোর দাবি জানাচ্ছি।')
    + stat_strip([
        ('স্বতন্ত্র মন্ত্রণালয়', 'পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠা ও স্বচ্ছ হিসাব সংরক্ষণ', ''),
        ('২৭ জুন', 'প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” পালনের দাবি', 'is-red'),
        ('জুলাই ২০২৮', 'সর্বক্ষেত্রে (সামরিক/বেসামরিক) “Same Grade Same Pension” নীতি চালু', 'is-navy'),
    ]),
    'cream',
)

# Section 3: 10 Demands Interactive Multi-Style Showcase (Carousel Swipe default, List & Box Grid)
bn_digits = str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯')
demand_cards_html = (
    '<div class="wp-block-group alignwide pks-demands-showcase is-mode-carousel" data-pks-demands-showcase>'
    '<div class="pks-demands-toolbar" role="toolbar" aria-label="১০ দফা দেখার ধরন নির্বাচন">'
    '<div class="pks-demands-modes" role="tablist" aria-label="দশ দফা ভিউ স্টাইল">'
    '<button type="button" class="pks-dmode-btn is-active" role="tab" aria-selected="true" data-dmode="carousel">স্লাইডার / সোয়াইপ</button>'
    '<button type="button" class="pks-dmode-btn" role="tab" aria-selected="false" data-dmode="list">সংক্ষিপ্ত তালিকা</button>'
    '<button type="button" class="pks-dmode-btn" role="tab" aria-selected="false" data-dmode="grid">বক্স গ্রিড</button>'
    '</div>'
    '<div class="pks-demands-counter" aria-live="polite">'
    '<span class="pks-dcount-pill" data-pks-dcount>১ / ১০</span>'
    '</div>'
    '</div>'
    '<div class="pks-demand-stage">'
    '<div class="wp-block-group pks-demand-grid">'
)
dots_html = ''
for i, (slug, title, short, _img, _lead, _tag, _head, bullets) in enumerate(agenda):
    red_cls = ' is-red-accent' if i % 2 == 1 else ''
    cur_cls = ' is-current is-list-open' if i == 0 else ''
    num = f'দফা {i+1:02d}'
    dot_bn = f'{i+1:02d}'.translate(bn_digits)
    detail = esc(bullets[0]) if i > 0 else '<strong>ক)</strong> ৫০% আনুতোষিক প্রাপ্তদের অর্থ ৫০% ফেরৎ বা ৫০% পেনশন বৃদ্ধি; <strong>খ)</strong> ১০০% উত্তোলনকারীদের ১০ বছরে পেনশন পুনর্বহাল; <strong>গ)</strong> ০১/০৭/২০১৭ থেকে ১০% কাটা বকেয়া ও দ্বিগুণ ভাতা।'
    demand_cards_html += (
        f'<div class="pks-demand-card{red_cls}{cur_cls}" data-dindex="{i}">'
        f'<span class="pks-demand-num">{num}</span>'
        f'<h3>{esc(title)}</h3>'
        f'<p>{detail}</p>'
        f'<a href="/demand/{slug}/">বিস্তারিত পড়ুন →</a>'
        f'</div>'
    )
    dots_html += (
        f'<button type="button" class="pks-ddot{" is-active" if i == 0 else ""}" '
        f'data-ddot="{i}" aria-label="দফা {dot_bn}" aria-pressed="{"true" if i == 0 else "false"}">{dot_bn}</button>'
    )
demand_cards_html += (
    '</div></div>'
    '<div class="pks-demands-nav" data-pks-dnav>'
    '<button type="button" class="pks-dnav-btn" data-pks-dprev aria-label="পূর্ববর্তী দফা">← পূর্ববর্তী</button>'
    f'<div class="pks-demands-dots" role="tablist" aria-label="দফা নম্বর নির্বাচন">{dots_html}</div>'
    '<button type="button" class="pks-dnav-btn is-next" data-pks-dnext aria-label="পরবর্তী দফা">পরবর্তী →</button>'
    '</div>'
    '<p class="pks-demands-swipe-hint">মোবাইল বা মাউসে বাম-ডানে সোয়াইপ করে অথবা নম্বর ট্যাপ করে সবগুলো দফা দেখুন</p>'
    '</div>'
)

ten_demands_home = section(
    columns([
        h('আমাদের ১০ দফা ন্যায্য দাবীসমূহ'),
        btns(('সকল ১০ দফা ও বিস্তারিত', '/our-advocacy/')),
    ], 'section-heading')
    + block('html', demand_cards_html)
)

# Section 4: Central Executive Committee Roster Preview (Separate from General Members Page)
members_home = section(
    columns([
        h('নির্বাহী কমিটির নামের তালিকা (২০২৫–২০২৬)'),
        btns(('পূর্ণাঙ্গ নির্বাহী কমিটি', '/committee/'), ('ফাউন্ডারস তালিকা', '/founders/')),
    ], 'section-heading')
    + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশের কেন্দ্রীয় নির্বাহী পরিষদের দায়িত্বশীল সদস্যবৃন্দ। প্রতিটি নামে ক্লিক করলে বিস্তারিত প্রোফাইল দেখা যাবে এবং কার্ড, স্লাইডার, কমপ্যাক্ট গ্রিড ও তালিকা—এই ৪টি ভিউ স্টাইলে দেখতে পারবেন। (সাধারণ ও আজীবন সদস্যদের জেলাভিত্তিক তালিকা “সদস্যবৃন্দ ও ফর্ম” মেনুতে আলাদাভাবে সংরক্ষিত রয়েছে।)')
    + block('shortcode', '[pks_member_table group="committee" default_view="cards" title="কেন্দ্রীয় নির্বাহী কমিটির তালিকা (২০২৫–২০২৬)" kicker="কেন্দ্রীয় নির্বাহী পরিষদ · EXECUTIVE COMMITTEE" per_page="6"]')
    + btns(('উপদেষ্টা কমিটি', '/advisory-committee/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('নতুন সদস্য নিবন্ধন ফর্ম', '/membership/')),
    'cream',
)

# Section 5: Multi-Photo Gallery Preview (Dedicated Pages + Albums + Mixed-Size Safety + Lightbox), Annual Plan & WhatsApp Community
def gallery_card(slug, cat, tag, is_red, meta, title, desc, photos):
    """Build an accessible gallery entry linking to its dedicated page + quick lightbox zoom."""
    multi = len(photos) > 1
    imgs_html = ''.join(
        f'<img src="{{{{media:{key}}}}}" alt="{esc(title)} — ছবি {idx+1}" class="{"is-slide-active" if idx == 0 else ""}" loading="lazy">'
        for idx, key in enumerate(photos)
    )
    thumbs_html = ''
    nav_html = ''
    count_html = ''
    if multi:
        bn_nums = str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯')
        cnt_bn = str(len(photos)).translate(bn_nums)
        count_html = f'<span class="pks-gallery-count-badge" data-album-badge>১ / {cnt_bn} ছবি</span>'
        nav_html = (
            '<div class="pks-album-arrows">'
            '<button type="button" class="pks-album-arrow" data-album-prev aria-label="পূর্ববর্তী ছবি">‹</button>'
            '<button type="button" class="pks-album-arrow" data-album-next aria-label="পরবর্তী ছবি">›</button>'
            '</div>'
        )
        t_btns = ''.join(
            f'<button type="button" class="pks-album-thumb{" is-active" if idx == 0 else ""}" data-album-thumb="{idx}" aria-label="ছবি {idx+1}">'
            f'<img src="{{{{media:{key}}}}}" alt="" loading="lazy"></button>'
            for idx, key in enumerate(photos)
        )
        thumbs_html = f'<div class="pks-album-thumbs" aria-label="এই এন্ট্রির সকল ছবি">{t_btns}</div>'
    tag_cls = ' is-red' if is_red else ''
    url = f'/{slug}/'
    return (
        f'<article class="pks-gallery-card{" is-multi-photo" if multi else ""}" data-gcat="{cat}">'
        f'<div class="pks-gallery-media" data-pks-album>'
        f'<div class="pks-album-stage">{imgs_html}</div>'
        f'<span class="pks-gallery-tag{tag_cls}">{esc(tag)}</span>'
        f'{count_html}{nav_html}'
        f'</div>'
        f'{thumbs_html}'
        f'<div class="pks-gallery-body">'
        f'<span class="pks-gallery-meta">{esc(meta)}</span>'
        f'<h3 class="pks-gallery-title"><a href="{url}">{esc(title)}</a></h3>'
        f'<p class="pks-gallery-desc">{esc(desc)}</p>'
        f'<div class="pks-gallery-actions">'
        f'<a class="pks-gallery-page-btn" href="{url}">বিস্তারিত পেজ →</a>'
        f'<button type="button" class="pks-gallery-zoom-btn" data-pks-zoom>🔍 বড় ছবি</button>'
        f'</div>'
        f'</div></article>'
    )

gallery_albums = [
    (
        'gallery-auditorium-summit', 'seminar', 'মতবিনিময় ও দাবি', False,
        'ঢাকা কেন্দ্রীয় অডিটোরিয়াম · ৪টি ছবি (ভিন্ন সাইজসহ)',
        'কেন্দ্রীয় অডিটোরিয়ামে ১০ দফা দাবি, সংবর্ধনা ও জাতীয় মতবিনিময় সভা',
        'অবসরপ্রাপ্ত সামরিক ও বেসামরিক পেনশনারদের মহাসমাবেশ, ফুলেল সংবর্ধনা, মূল মুদ্রিত লিফলেট (লম্বা পোর্ট্রেট ফরম্যাট) এবং আলোচনা সভার মুহূর্তসমূহ।',
        ['gallery-auditorium', 'gallery-bouquet-honor', 'seminar-pdf', 'leaflet'],
        'কেন্দ্রীয় অডিটোরিয়ামে দেশের বিভিন্ন প্রান্ত থেকে আগত অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারী ও জ্যেষ্ঠ পেনশনারদের উপস্থিতিতে ১০ দফা ন্যায্য দাবি বাস্তবায়ন, ৫০% কর্তনকৃত আনুতোষিক ফেরৎ এবং প্রবীণ নেতৃবৃন্দের পুষ্পস্তবক সংবর্ধনা অনুষ্ঠিত হয়। এই অ্যালবামে আড়াআড়ি (৪:৩) সভার ছবি ও লম্বা (পোর্ট্রেট) অফিসিয়াল লিফলেট কোনো অংশ না কেটে স্বয়ংক্রিয় সাইজ সামঞ্জস্যসহ প্রদর্শিত হয়েছে।',
    ),
    (
        'gallery-cultural-pitha-memory', 'district', 'সাংস্কৃতিক ও সম্মিলন', False,
        'সাংস্কৃতিক আসর ও মিলনমেলা · ৪টি ছবি',
        'সংগীত সন্ধ্যা, স্মৃতিচারণ, পিঠা উৎসব ও প্রীতি সম্মিলন',
        'হারমোনিয়াম-গানের আসর, পুরনো ফটো অ্যালবাম দেখে স্মৃতিচারণ, পৌষ পিঠা আপ্যায়ন ও বাগানের আনন্দঘন আড্ডা।',
        ['gallery-cultural-song', 'gallery-memory-album', 'gallery-pitha-utsab', 'gallery-fellowship'],
        'অবসরের পর প্রবীণ সদস্যদের মানসিক প্রশান্তি ও পারস্পরিক সৌহার্দ্য দৃঢ় করতে হারমোনিয়ামসহ সংগীত সন্ধ্যা, পুরনো কর্মজীবনের ছবির অ্যালবাম দেখে স্মৃতিচারণ, শীতকালীন পিঠা উৎসব এবং বাগানের খোলা পরিবেশে প্রীতি সম্মিলন আয়োজন করা হয়।',
    ),
    (
        'gallery-sports-badminton-carrom', 'district', 'ক্রীড়া ও প্রবীণ ক্লাব', False,
        'ব্যাডমিন্টন, ক্যারম ও ভ্রমণ · ৩টি ছবি (১৬:৯ ও ৪:৩)',
        'প্রবীণ ব্যাডমিন্টন, ক্যারম প্রতিযোগিতা ও প্রাতঃভ্রমণ ক্লাব',
        'শীতকালীন সকালে ব্যাডমিন্টন খেলা, ইনডোর ক্যারম প্রতিযোগিতা এবং নদীর পাড়ে দলগত প্রাতঃভ্রমণের চমৎকার মুহূর্ত।',
        ['gallery-sports-badminton', 'gallery-carrom-club', 'gallery-morning-walk'],
        'সিনিয়র সিটিজেনদের শারীরিক সচলতা ও আনন্দময় অবসর যাপনের অংশ হিসেবে শীতকালীন ব্যাডমিন্টন, ইনডোর ক্লাবে ক্যারম প্রতিযোগিতা এবং নদীর পাড়ে নিয়মিত প্রাতঃভ্রমণ কর্মসূচির স্থিরচিত্রসমূহ।',
    ),
    (
        'gallery-health-digital-camp', 'welfare', 'স্বাস্থ্য ও ডিজিটাল সেবা', True,
        'মেডিকেল ও প্রশিক্ষণ · ৪টি ছবি (১৬:৯ ও ৪:৩)',
        '৬৫+ প্রবীণ স্বাস্থ্য ক্যাম্প, ওষুধ ও ডিজিটাল মোবাইল প্রশিক্ষণ',
        'বিনামূল্যে রক্তচাপ-ডায়াবেটিস পরীক্ষা, ওষুধ বিতরণ, পিপিও সহায়তা ও স্মার্টফোন-অনলাইন পেনশন কর্মশালা।',
        ['gallery-healthcheck', 'gallery-medicine', 'gallery-digital-literacy', 'hero-3'],
        'অভিজ্ঞ চিকিৎসক দলের মাধ্যমে বিনামূল্যে রক্তচাপ ও ডায়াবেটিস পরীক্ষা, প্রয়োজনীয় ওষুধ বিতরণ, ৬৫+ সদস্যদের পিপিও (ePPO) কাগজপত্র যাচাই এবং স্মার্টফোন ও অনলাইন পেনশন সেবা ব্যবহারের হাতে-কলমে ডিজিটাল প্রশিক্ষণ কর্মশালা।',
    ),
    (
        'gallery-tree-library-welfare', 'welfare', 'সমাজসেবা ও পাঠাগার', True,
        'পরিবেশ ও জ্ঞানচর্চা · ৩টি ছবি',
        'বৃক্ষরোপণ কর্মসূচি, প্রবীণ পাঠাগার ও বই বিনিময় উৎসব',
        'সবুজায়নে যৌথ বৃক্ষরোপণ এবং প্রবীণ সদস্যদের পাঠাগারে বই বিনিময় ও নিয়মিত পাঠচক্রের স্থিরচিত্র।',
        ['gallery-tree-planting', 'gallery-library-books', 'notes'],
        'আগামী প্রজন্মের জন্য সবুজ পরিবেশ গড়ে তুলতে প্রবীণ সদস্যদের যৌথ বৃক্ষরোপণ কর্মসূচি এবং অবসরপ্রাপ্ত জ্ঞানানুরাগী সদস্যদের অংশগ্রহণে প্রবীণ পাঠাগারে বই আদান-প্রদান ও পাঠচক্রের আয়োজন।',
    ),
    (
        'gallery-secretariat-roundtable', 'seminar', 'মতবিনিময় ও দাবি', False,
        'কেন্দ্রীয় সচিবালয় · ৩টি ছবি',
        'প্রবীণ প্রতিনিধিদের গোলটেবিল ও নির্বাহী পরিষদ বৈঠক',
        'স্বতন্ত্র “পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয়” প্রতিষ্ঠা, ২৭ জুন পেনশন দিবস প্রস্তুতি ও ২০২৫–২০২৬ নির্বাহী পরিকল্পনা।',
        ['gallery-roundtable', 'meeting', 'discussion'],
        'কেন্দ্রীয় সচিবালয়ে প্রবীণ প্রতিনিধিদের গোলটেবিল বৈঠক, সভাপতি ও সাধারণ সম্পাদকের উপস্থিতিতে নির্বাহী কমিটির কর্মপরিকল্পনা সভা এবং ১৯৯৪ পেনশনবিধি পুনরুদ্ধার সংক্রান্ত গবেষণা কর্মশালার চিত্র।',
    ),
    (
        'gallery-annual-reunion-districts', 'district', 'সাংস্কৃতিক ও সম্মিলন', False,
        'সম্মাননা সন্ধ্যা · ৩টি ছবি',
        'বার্ষিক পুনর্মিলনী ও বিভাগীয়-জেলা সমন্বয় সম্মেলন',
        'ষাটোর্ধ (৬০+) প্রবীণ নাগরিকদের বিশেষ মর্যাদা, প্রতিষ্ঠাতা সম্মাননা ও ৬৪ জেলা প্রতিনিধিদের একত্র সম্মেলন।',
        ['gallery-reunion', 'hero-2', 'hall'],
        'জাতীয় ও বিভাগীয় প্রতিনিধিদের অংশগ্রহণে বার্ষিক পুনর্মিলনী, জ্যেষ্ঠ প্রতিষ্ঠাতা সদস্যদের সম্মাননা এবং ৬৪ জেলা ও সিটি কর্পোরেশন শাখার সাংগঠনিক সমন্বয় সম্মেলনের মুহূর্তসমূহ।',
    ),
    (
        'gallery-family-pension-security', 'district', 'পারিবারিক পেনশন', False,
        'পারিবারিক নিরাপত্তা · ২টি ছবি',
        '২০ বছরের পারিবারিক পেনশন ও দ্বিতীয় জীবনসঙ্গী সুরক্ষা সভা',
        'পরিবারের আর্থিক নিরাপত্তা নিশ্চিতে ২০ বছরের পারিবারিক পেনশন ও প্রবীণ দম্পতি কল্যাণ কর্মসূচি।',
        ['hero-1', 'hero'],
        'অবসরপ্রাপ্তদের স্ত্রী/স্বামী ও পরিবারের আর্থিক সুরক্ষায় কমপক্ষে ২০ বছর পারিবারিক পেনশন অব্যাহত রাখা এবং দ্বিতীয় স্ত্রী/স্বামীর পেনশন অধিকার বিষয়ে প্রবীণ পরিবারের মতবিনিময়।',
    ),
    (
        'gallery-three-gen-legal-aid', 'welfare', 'আইনি সহায়তা ও নথি', True,
        'মানবিক ও আইনি সহায়তা · ২টি ছবি (লম্বা/ভিন্ন সাইজ)',
        '৩ প্রজন্ম পর্যন্ত পেনশন ও দাপ্তরিক নথিপত্র (পাতা ২)',
        'বিশেষ চাহিদাসম্পন্ন নির্ভরশীল সন্তানদের অধিকার ও মূল লিফলেট-পাতা ২ (ভিন্ন অনুপাতের ছবি না কেটে প্রদর্শিত)।',
        ['leaflet-p2', 'notes'],
        'বিশেষ চাহিদাসম্পন্ন সন্তান ও নির্ভরশীলদের জন্য ৩ প্রজন্ম পর্যন্ত পেনশন নীতিমালার দাবি এবং মূল বাংলা লিফলেটের পাতা-২ ও দাপ্তরিক নথিপত্রের পূর্ণাঙ্গ আর্কাইভ।',
    ),
]

home_album_html = (
    '<div class="wp-block-group alignwide pks-home-album-wrap">'
    '<div class="pks-gallery-grid is-home-preview" data-pks-lightbox-grid>'
    + ''.join(gallery_card(slug, cat, tag, is_red, meta, title, desc, photos) for slug, cat, tag, is_red, meta, title, desc, photos, _story in gallery_albums[:3])
    + '</div></div>'
)

gallery_and_community = section(
    columns([
        h('ফটো গ্যালারি, বাৎসরিক পরিকল্পনা ও কমিউনিটি'),
        btns(('সম্পূর্ণ ফটো গ্যালারি দেখুন →', '/photo-gallery/')),
    ], 'section-heading')
    + block('html', home_album_html)
    + btns(('আরও ছবি ও সকল অ্যালবাম দেখুন →', '/photo-gallery/'))
    + columns([
        img('annual-plan', 'বার্ষিক পরিকল্পনা ও রেজুলুশন স্লট')
        + h('বার্ষিক পরিকল্পনা ও রেজুলুশন', 3)
        + p('২০২৬–২০২৮ সাংগঠনিক রোডম্যাপ, রেজুলুশন স্লট, সমঝোতা স্মারক (MOU) ও সামাজিক স্বাস্থ্যসেবা কর্মসূচি।')
        + btns(('বার্ষিক পরিকল্পনা', '/annual-plan/')),
        img('district-network', 'বিভাগীয় ও ৬৪ জেলা সাংগঠনিক নেটওয়ার্ক')
        + h('৬৪ জেলা ও বিভাগীয় নেটওয়ার্ক', 3)
        + p('বিভাগীয়, জেলা ও সিটি কর্পোরেশন কমিটির মাধ্যমে দেশব্যাপী পেনশনারদের অধিকার আদায়ের কার্যক্রম।')
        + btns(('আমাদের নেটওয়ার্ক', '/divisional-committees/')),
        img('meeting', 'হোয়াটসঅ্যাপ কমিউনিটি ও স্বাস্থ্যসেবা')
        + h('হোয়াটসঅ্যাপ কমিউনিটি ও সেবা', 3)
        + p('সদস্যদের পারস্পরিক মতামত বিনিময় ও দ্রুত বার্তার জন্য অফিসিয়াল হোয়াটসঅ্যাপ কমিউনিটি ও স্বাস্থ্যসেবা।')
        + btns(('হোয়াটসঅ্যাপ কমিউনিটি', '/whatsapp-community/')),
    ], 'resource-grid')
    + block(
        'html',
        '<div class="pks-whatsapp-banner"><div><h3>সদস্যদের মতামত ও সরাসরি যোগাযোগ: WhatsApp Community</h3><p>জটিল চ্যাট সিস্টেমের বদলে সহজে সবাই একসাথে মতামত শেয়ার ও জরুরি নোটিশ পেতে আমাদের হোয়াটসঅ্যাপ কমিউনিটিতে যুক্ত থাকুন।</p></div><div><a class="pks-btn-white wp-block-button__link wp-element-button" href="/whatsapp-community/" style="display:inline-block;padding:0.75rem 1.5rem;border-radius:999px;background:#FFFFFF;color:#0B4229;font-weight:800;text-decoration:none;">কমিউনিটি বিস্তারিত →</a></div></div>',
    )
)

# Section 6: Dedicated Latest News & Media Section (separate cream band)
news_section = section(
    columns([
        h('সর্বশেষ সংবাদ ও মিডিয়া (News)'),
        btns(('টিভি নিউজ', '/tv-news/'), ('নিউজপেপার', '/newspaper/'), ('অনলাইন পোর্টাল', '/online-portal/'), ('সব সংবাদ →', '/news/')),
    ], 'section-heading')
    + query('post', 3, 'cards feature-news', 'news', True, query_id=1, grid_columns=3),
    'cream',
)

# Section 7: Dedicated Official Notice Board Section (separate white band)
notices_section = section(
    columns([
        h('নোটিশ বোর্ড (Notice Board)'),
        btns(('সকল নোটিশ দেখুন →', '/notices/')),
    ], 'section-heading')
    + group(
        block('html', '<div class="pks-notice-board-head"><div><span class="pks-notice-eyebrow">অফিসিয়াল বিজ্ঞপ্তি · NOTICE BOARD</span><h3>সাম্প্রতিক নোটিশসমূহ</h3></div><a class="pks-notice-all-link" href="/notices/">সকল নোটিশ দেখুন →</a></div>')
        + query('post', 3, 'pks-notice-grid', 'notices', query_id=2),
        'pks-notice-board',
        'wide',
    )
)

faq_band = group(
    h('সচরাচর জিজ্ঞাসিত প্রশ্ন (FAQ)')
    + faq('সদস্য নিবন্ধনের জন্য কী কী তথ্য ও ছবি প্রয়োজন এবং ফি কত?', 'অফিসিয়াল ৪-ধাপের ফর্মে বাংলা ও ইংরেজি নাম, জন্ম তারিখ, NID নম্বর, রক্তের গ্রুপ, মোবাইল/হোয়াটসঅ্যাপ, চাকরির ধরন (Military/Civilian), অবসরকালীন পদবি ও PPO/ePPO নম্বর, উত্তরাধিকারীর তথ্য এবং ভর্তি ফি ৫০০/- ও বার্ষিক ১,০০০/-সহ মোট ১,৫০০/- টাকা পেমেন্ট তথ্য, ছবি ও স্বাক্ষর দিতে হয়।', True)
    + faq('ফর্মে দেওয়া আমার NID, PPO নম্বর ও মোবাইল নম্বর কি পাবলিকলি দেখাবে?', 'না। শুধুমাত্র অ্যাডমিন প্যানেলে যাচাই ও অনুমোদনের জন্য সেগুলো গোপনীয়ভাবে সংরক্ষিত থাকে। পাবলিক সদস্য তালিকায় কেবল অনুমোদিত নাম, সদস্য নম্বর, জেলা, পদবি/দপ্তর ও প্রোফাইল ছবি দেখানো হয়।')
    + faq('“Same Grade Same Pension” ও ২৭ জুন জাতীয় পেনশন দিবসের দাবিটি কী?', 'মূল লিফলেট অনুযায়ী ২০২৮ সালের জুলাই মাসের মধ্যে সামরিক ও বেসামরিক সর্বক্ষেত্রে “Same Grade Same Pension” নীতি চালু করা এবং প্রতি বছর ২৭ জুনকে “জাতীয় পেনশন দিবস” ঘোষণা করার দাবি জানানো হয়েছে।')
    + faq('গঠনতন্ত্র, রেজিস্ট্রেশন ডকুমেন্টস ও ফাউন্ডারদের তালিকা কোথায় পাওয়া যাবে?', 'ওপরের “পরিচিতি ও নথি” এবং “কমিটি ও নেটওয়ার্ক” মেনু থেকে গঠনতন্ত্র, রেজিস্ট্রেশন ডকুমেন্টস, ফাউন্ডারস নামের তালিকা, নির্বাহী কমিটি ২০২৫–২০২৬ ও উপদেষ্টা কমিটি দেখতে পারবেন।'),
    'pks-faq-band',
    'full',
)

add('home', 'মূল পাতা — পেনশনার কল্যাণ সমিতি, বাংলাদেশ', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ — ন্যায্য পেনশন, কর্তনকৃত ৫০% আনুতোষিক ফেরৎ ও প্রবীণ কল্যাণ', hero_slider + quick_reg_section + pdf_appeal + ten_demands_home + members_home + gallery_and_community + faq_band + news_section + notices_section)

# ---------------------------------------------------------------------------
# 3. প্রতিটি মেনু ও সাব-মেনুর পূর্ণাঙ্গ বাংলা-প্রধান পেজ
# ---------------------------------------------------------------------------
page(
    'about',
    'অর্গানাইজেশন সম্পর্কে',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশ (স্থাপিত: ২০২৬) — গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধনপ্রাপ্ত।',
    'পরিচিতি ও নথি · ABOUT ORGANIZATION',
    'seminar-pdf',
    stat_strip([
        ('স্থাপিত ২০২৬', 'সামরিক ও বেসামরিক পেনশনারদের জাতীয় কল্যাণ প্ল্যাটফর্ম', 'is-navy'),
        ('DSS নিবন্ধিত', 'সমাজসেবা অধিদপ্তর নিবন্ধন ও স্বচ্ছ সাংগঠনিক কাঠামো', ''),
        ('৬৪ জেলা নেটওয়ার্ক', 'সারা দেশের বিভাগ, জেলা ও সিটি কর্পোরেশন পর্যায়ে বিস্তার', 'is-red'),
    ])
    + h('পেনশনার কল্যাণ সমিতি, বাংলাদেশ সম্পর্কে')
    + p('সারা জীবন শ্রম, সততা ও মেধা দিয়ে দেশ ও সমাজের সেবা করার পর অবসরপ্রাপ্ত প্রবীণ নাগরিকদের সামাজিক মর্যাদা, আর্থিক নিরাপত্তা এবং ন্যায্য পেনশন অধিকার সুরক্ষায় গঠিত একটি অরাজনৈতিক ও অলাভজনক স্বেচ্ছাসেবী কল্যাণ সংগঠন “পেনশনার কল্যাণ সমিতি, বাংলাদেশ”।')
    + p('সংগঠনটি গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তরের বিধিবিধান অনুযায়ী পরিচালিত এবং অবসরপ্রাপ্ত বেসামরিক কর্মকর্তা-কর্মচারী, সশস্ত্র বাহিনীর প্রাক্তন সদস্য ও পারিবারিক পেনশনভোগীদের স্বার্থ সংরক্ষণে ঐক্যবদ্ধভাবে কাজ করছে।')
    + h('সাংগঠনিক মূল স্তম্ভ ও নেতৃত্ব', 3)
    + columns([
        group(p('সভাপতি', 'eyebrow') + h('লেঃ কমান্ডার এসএম মনিরুল ইসলাম (অব: বি এন)', 3) + p('জাতীয় নীতিনির্ধারণ, মন্ত্রণালয় পর্যায়ে স্মারকলিপি ও কেন্দ্রীয় পরিষদের সভাপতিত্ব।') + p('মোবাইল: 01316-XXXXXX (ডেমো)'), 'pks-ice-card'),
        group(p('সাধারণ সম্পাদক', 'eyebrow') + h('প্রকৌশলী এমএইচ রশিদ', 3) + p('কেন্দ্রীয় দপ্তর পরিচালনা, পরিপত্র প্রকাশনা ও ৬৪ জেলা কমিটির সমন্বয়।') + p('মোবাইল: 01711-XXXXXX (ডেমো)'), 'pks-ice-card'),
        group(p('সদস্য কল্যাণ ও সেবা', 'eyebrow') + h('১,৫০০/- কল্যাণ কাঠামো', 3) + p('ভর্তি ফি ৫০০/- ও বার্ষিক ১,০০০/- ফিসহ স্বাস্থ্য ক্যাম্প, পাঠাগার ও আইনি পরামর্শ।') + p('অফিসিয়াল পোর্টাল: pensionerkallyansamiti.org'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('গঠনতন্ত্র দেখুন', '/constitution/'), ('রেজিস্ট্রেশন ডকুমেন্টস', '/registration-documents/'), ('ফাউন্ডারদের তালিকা', '/founders/')),
)

page(
    'registration-documents',
    'রেজিস্ট্রেশন রিলেটেড পেপার ও ডকুমেন্টস',
    'সমাজসেবা অধিদপ্তর নিবন্ধন ও সরকারি-দাপ্তরিক কাগজপত্রের সংরক্ষণাগার।',
    'সরকারি নথিপত্র · REGISTRATION DOCUMENTS',
    'notes',
    stat_strip([
        ('১৯৬১ অধ্যাদেশ', 'স্বেচ্ছাসেবী সমাজকল্যাণ সংস্থা (নিবন্ধন ও নিয়ন্ত্রণ) বিধি', 'is-navy'),
        ('অনুমোদিত সনদ', 'সমাজসেবা অধিদপ্তর ও কেন্দ্রীয় অডিট নথিপত্র', ''),
        ('পাবলিক আর্কাইভ', 'যেকোনো সদস্যের দেখার জন্য উন্মুক্ত সংরক্ষণাগার', 'is-red'),
    ])
    + h('নিবন্ধন ও অনুমোদন সংক্রান্ত নথিপত্র')
    + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশ একটি নিবন্ধিত ও বিধিবদ্ধ সামাজিক কল্যাণ সংস্থা। সাংগঠনিক স্বচ্ছতা বজায় রাখতে নিবন্ধন সনদ, নির্বাহী পরিষদ অনুমোদনপত্র এবং বার্ষিক অডিট রিপোর্টের সংক্ষিপ্ত তালিকা ও ডকুমেন্ট আপলোড স্লট নিচে দেওয়া হলো:')
    + block('html', """<div class="pks-member-table-wrap"><table class="pks-member-table"><thead><tr><th>ক্রমিক</th><th>নথির নাম</th><th>জারিকারী কর্তৃপক্ষ / দপ্তর</th><th>অবস্থা</th></tr></thead><tbody>
<tr><td>০১</td><td>সমাজসেবা অধিদপ্তর নিবন্ধন সনদপত্র</td><td>সমাজসেবা অধিদপ্তর, গণপ্রজাতন্ত্রী বাংলাদেশ সরকার</td><td>মূল কপি সংযুক্তির জন্য প্রস্তুত</td></tr>
<tr><td>০২</td><td>অনুমোদিত গঠনতন্ত্র (Constitution)</td><td>কেন্দ্রীয় সাধারণ সভা ও নিবন্ধন কর্তৃপক্ষ</td><td>খসড়া প্রকাশিত / চূড়ান্ত PDF স্লট</td></tr>
<tr><td>০৩</td><td>নির্বাহী কমিটি ২০২৫–২০২৬ তালিকা অনুমোদন</td><td>কেন্দ্রীয় নির্বাচন ও সাধারণ পরিষদ</td><td>সক্রিয় ও হালনাগাদ</td></tr>
<tr><td>০৪</td><td>ব্যাংক হিসাব ও বার্ষিক অডিট প্রতিবেদন</td><td>কেন্দ্রীয় অর্থ সম্পাদক ও নিরীক্ষক</td><td>বার্ষিক সাধারণ সভায় উপস্থাপিত</td></tr>
</tbody></table></div>""")
    + block('html', '<div class="pks-resolution-slot"><strong>স্ক্যান কপি ও PDF আপলোড স্লট:</strong> WordPress মিডিয়া লাইব্রেরি থেকে নিবন্ধন সনদ, টিআইএন/ট্যাক্স ও অডিট রিপোর্টের সরাসরি PDF লিংক এখানে যুক্ত করুন।</div>')
    + btns(('গঠনতন্ত্র দেখুন', '/constitution/'), ('সমঝোতা স্মারক (MOU)', '/mou/'), ('মূল বাংলা লিফলেট (PDF)', '/leaflet/')),
)

page(
    'constitution',
    'সমিতির গঠনতন্ত্র (Constitution)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের সাংগঠনিক গঠনতন্ত্র ও ধারা-উপধারা সমূহ।',
    'গঠনতন্ত্র · CONSTITUTION',
    'hall',
    stat_strip([
        ('ধারা ১–৩', 'নাম, অরাজনৈতিক মর্যাদা ও সদস্যপদের শ্রেণিবিন্যাস', ''),
        ('ধারা ৪–৫', 'নির্বাহী পরিষদ গঠন, মেয়াদ ২০২৫–২০২৬ ও কল্যাণ তহবিল', 'is-navy'),
        ('ধারা ৬', 'বিভাগীয়, ৬৪ জেলা ও সিটি কর্পোরেশন শাখা পরিচালনা', 'is-red'),
    ])
    + h('গঠনতন্ত্রের মূল রূপরেখা ও অধ্যায়সমূহ')
    + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশের সাংগঠনিক কাঠামো, সদস্যপদ শর্ত, নির্বাহী পরিষদের দায়িত্ব ও তহবিল ব্যবস্থাপনার মূল ধারাসমূহ নিচে সংক্ষেপে তুলে ধরা হলো (চূড়ান্ত স্বাক্ষরিত গঠনতন্ত্র PDF প্রাপ্তি সাপেক্ষে নিচের স্লটে সরাসরি যুক্ত হবে):')
    + columns([
        group(h('ধারা ১ ও ২: নাম, কার্যালয় ও লক্ষ্য', 3) + p('সংগঠনের নাম “পেনশনার কল্যাণ সমিতি, বাংলাদেশ”; কেন্দ্রীয় কার্যালয় ঢাকা এবং সম্পূর্ণ অরাজনৈতিক, অলাভজনক প্রবীণ কল্যাণ সংস্থা।'), 'pks-ice-card'),
        group(h('ধারা ৩: সদস্যপদ ও ফি কাঠামো', 3) + p('সামরিক ও বেসামরিক অবসরপ্রাপ্ত ও পারিবারিক পেনশনারবৃন্দ সদস্য হতে পারবেন। ভর্তি ফি ৫০০/- ও বার্ষিক ফি ১,০০০/- (মোট ১,৫০০/- টাকা)।'), 'pks-ice-card'),
        group(h('ধারা ৪–৬: পরিষদ, তহবিল ও শাখা', 3) + p('দ্বি-বার্ষিক কেন্দ্রীয় নির্বাহী কমিটি, জয়েন্ট-সিগনেটরি স্বচ্ছ ব্যাংক তহবিল ও ৮ বিভাগ ও ৬৪ জেলায় শাখা কমিটি গঠন বিধি।'), 'pks-ice-card'),
    ], 'quick-links')
    + block('html', '<div class="pks-resolution-slot"><strong>চূড়ান্ত অনুমোদিত গঠনতন্ত্র (PDF স্লট):</strong> চূড়ান্ত গঠনতন্ত্রের অনুমোদিত PDF ফাইল বা পূর্ণাঙ্গ ধারা WordPress ব্লক এডিটর থেকে সরাসরি এখানে যুক্ত করুন।</div>')
    + btns(('নতুন সদস্য আবেদন', '/membership/'), ('লক্ষ্য দেখুন', '/aims/'), ('রেজিস্ট্রেশন ডকুমেন্টস', '/registration-documents/')),
)

page(
    'aims',
    'লক্ষ্য (Aims & Vision)',
    'বৈষম্যহীন পেনশন নীতি ও স্বতন্ত্র পেনশনার মন্ত্রণালয় প্রতিষ্ঠাই আমাদের মূল লক্ষ্য।',
    'লক্ষ্য · AIMS & VISION',
    'hero-1',
    stat_strip([
        ('মূল লক্ষ্য', 'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ ও ১৯৯৪ পেনশনবিধি চালু', 'is-navy'),
        ('২০২৮ লক্ষ্য', 'সামরিক/বেসামরিক সর্বক্ষেত্রে Same Grade Same Pension', 'is-red'),
        ('স্বতন্ত্র মন্ত্রণালয়', 'পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠা', ''),
    ])
    + h('পেনশনার কল্যাণ সমিতি, বাংলাদেশের সুদূরপ্রসারী লক্ষ্য')
    + p('দীর্ঘ চাকরি ও দেশসেবার পর অবসরপ্রাপ্ত প্রবীণ নাগরিকেরা যেন কারও করুণা নয়, বরং রাষ্ট্রীয় ও সামাজিক সম্মান নিয়ে সচ্ছলভাবে জীবনযাপন করতে পারেন—এটাই আমাদের মূল লক্ষ্য।')
    + columns([
        group(h('১. ন্যায়ভিত্তিক পেনশন নীতি', 3) + p('৫০% কর্তনকৃত আনুতোষিক ফেরৎ অথবা ৫০% পেনশন বৃদ্ধি এবং ১০ বছরে ১০০% উত্তোলনকারীদের পেনশন পুনর্বহাল নিশ্চিত করা।'), 'pks-ice-card'),
        group(h('২. সমগ্রেড সমপেনশন (২০২৮)', 3) + p('সামরিক ও বেসামরিক সর্বক্ষেত্রে ২০২৮ সালের জুলাইয়ের মধ্যে বৈষম্যহীন “Same Grade Same Pension” নীতি কার্যকর করা।'), 'pks-ice-card'),
        group(h('৩. স্বতন্ত্র মন্ত্রণালয় প্রতিষ্ঠা', 3) + p('পেনশনারদের জমাকৃত তহবিলের স্বচ্ছ হিসাব সংরক্ষণ ও কল্যাণের লক্ষ্যে “পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয়” গঠন করা।'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('উদ্দেশ্য দেখুন', '/objectives/'), ('ভবিষ্যৎ কর্মপরিকল্পনা', '/future-plan/'), ('দশ দফা দাবী', '/our-advocacy/')),
)

page(
    'objectives',
    'উদ্দেশ্য (Objectives)',
    '১০ দফা ন্যায্য দাবি আদায়, চিকিৎসা ভাতা ও পারিবারিক পেনশন সুরক্ষা নিশ্চিত করা।',
    'উদ্দেশ্য · OBJECTIVES',
    'discussion',
    stat_strip([
        ('২০,০০০/-', '৬০+ পরিবারের জন্য সর্বনিম্ন মাসিক পেনশন দাবি', 'is-navy'),
        ('১৫,০০০/-', '৬৫+ প্রবীণদের মাসিক চিকিৎসা ভাতা ও দাফন সহায়তা', 'is-red'),
        ('২০ বছর ও ৩ প্রজন্ম', 'পারিবারিক ও বিশেষ চাহিদাসম্পন্ন সন্তানদের পেনশন সুরক্ষা', ''),
    ])
    + h('সমিতির সুনির্দিষ্ট উদ্দেশ্যসমূহ')
    + columns([
        group(h('আর্থিক ও আনুতোষিক ন্যায্যতা', 3) + p('• পেনশনবিধি-১৯৯৪ পুনরায় চালু এবং আনুতোষিকের হার ২৩০/- টাকার বদলে কমপক্ষে ৩৫০/- টাকা নির্ধারণ।'), 'pks-ice-card'),
        group(h('সিনিয়র সিটিজেন মর্যাদা ও রেশন', 3) + p('• ৬০+ বছর বয়সীদের রাষ্ট্রীয় “প্রবীণ নাগরিকের বিশেষ মর্যাদা”, ২ ইউনিট রেশন ও ট্রেন-বাস-হাসপাতালে অগ্রাধিকার।'), 'pks-ice-card'),
        group(h('পারিবারিক ও স্বাস্থ্য সুরক্ষা', 3) + p('• পারিবারিক পেনশন কমপক্ষে ২০ বছর চালু রাখা, দ্বিতীয় স্ত্রী/স্বামীর পেনশন এবং ফ্রি মেডিকেল ক্যাম্প ও হেলথ কেয়ার সেবা।'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('দশ দফা দাবী দেখুন', '/our-advocacy/'), ('লক্ষ্য দেখুন', '/aims/'), ('সেবামূলক কাজ', '/social-work/')),
)

page(
    'future-plan',
    'ভবিষ্যৎ কর্মপরিকল্পনা (Future Action Plan)',
    '৬৪ জেলায় শাখা বিস্তার, ডিজিটাল সদস্য সেবা, ২৭ জুন জাতীয় পেনশন দিবস ও বার্ষিক সম্মেলন।',
    'ভবিষ্যৎ কর্মপরিকল্পনা · FUTURE PLAN',
    'meeting',
    stat_strip([
        ('ধাপ ১ (২০২৬)', '৬৪ জেলা ও সিটি কর্পোরেশন কমিটি গঠন ও ডিজিটাল নিবন্ধন', ''),
        ('ধাপ ২ (২০২৭)', 'জাতীয় পেনশন দিবস (২৭ জুন) ও মন্ত্রণালয়ে স্মারকলিপি', 'is-red'),
        ('ধাপ ৩ (২০২৮)', 'জুলাই ২০২৮ Same Grade Same Pension ও জাতীয় মহাসমাবেশ', 'is-navy'),
    ])
    + h('পর্যায়ক্রমিক কর্মপরিকল্পনা (২০২৬–২০২৮)')
    + columns([
        group(h('সাংগঠনিক সম্প্রসারণ', 3) + p('• ৬৪টি জেলা এবং বিভাগীয় ও সিটি কর্পোরেশন পর্যায়ে সক্রিয় কমিটি গঠন ও নতুন সদস্য সংগ্রহ অভিযান জোরদার করা।'), 'pks-ice-card'),
        group(h('ডিজিটাল ও হেলথ কেয়ার নেটওয়ার্ক', 3) + p('• হাসপাতাল, ডায়াগনস্টিক সেন্টার ও ল্যাবের সাথে MOU সম্পাদন, ডিজিটাল প্রোফাইল ও প্রবীণদের হোয়াটসঅ্যাপ ও মোবাইল প্রশিক্ষণ।'), 'pks-ice-card'),
        group(h('জাতীয় অ্যাডভোকেসি ও দিবস', 3) + p('• প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” উদযাপন, সেমিনার এবং জাতীয় পর্যায়ে ১০ দফা দাবি বাস্তবায়নে জনমত গঠন।'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('বার্ষিক পরিকল্পনা ও রেজুলুশন', '/annual-plan/'), ('সমঝোতা স্মারক (MOU)', '/mou/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

page(
    'mou',
    'সমঝোতা স্মারক (MOU Partnerships)',
    'হাসপাতাল, ডায়াগনস্টিক সেন্টার, ওষুধ সরবরাহ ও প্রবীণ কল্যাণ প্রতিষ্ঠানের সাথে সমঝোতা স্মারক।',
    'MOU · সমঝোতা স্মারক',
    'discussion',
    stat_strip([
        ('হাসপাতাল ও ল্যাব', 'সদস্যদের বিশেষ ডিসকাউন্ট ও অগ্রাধিকার স্বাস্থ্যসেবা', 'is-red'),
        ('ওষুধ ও ফার্মেসি', 'দীর্ঘমেয়াদি রোগের ওষুধে সাশ্রয়ী কর্পোরেট ছাড়', ''),
        ('আইনি ও আবাসন', 'পেনশন পরামর্শ, নবায়ন ও প্রবীণ বান্ধব পার্টনারশিপ', 'is-navy'),
    ])
    + h('প্রস্তাবিত ও চলমান সমঝোতা স্মারক কাঠামো')
    + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশের নিবন্ধিত ও অনুমোদিত সদস্যবৃন্দ এবং তাঁদের পরিবারের জন্য স্বাস্থ্য, রোগ নির্ণয়, ভ্রমণ ও আইনগত সহায়তা সহজ করতে দেশের স্বনামধন্য প্রতিষ্ঠানগুলোর সাথে দ্বিপাক্ষিক সমঝোতা স্মারক (MOU) প্রক্রিয়াধীন ও সক্রিয় রয়েছে।')
    + block('html', '<div class="pks-resolution-slot"><strong>MOU স্লট ০১ (হেলথ কেয়ার ও ডায়াগনস্টিক):</strong> অনুমোদিত পেনশনার কার্ড প্রদর্শনে বিশেষায়িত হাসপাতাল ও প্যাথলজি ল্যাবে ২০%–৩০% ছাড়ের সমঝোতা স্মারক এখানে যুক্ত হবে।</div><div class="pks-resolution-slot"><strong>MOU স্লট ০২ (আইনি, ব্যাংক ও আর্থিক পরামর্শ):</strong> ePPO/PPO নবায়ন, পারিবারিক পেনশন ও ওয়ারিশ সনদ সহায়তা পার্টনারশিপ।</div><div class="pks-resolution-slot"><strong>MOU স্লট ০৩ (ভ্রমণ ও প্রবীণ ক্লাব সুবিধা):</strong> সিনিয়র সিটিজেনদের অভ্যন্তরীণ যাতায়াত ও মিলনায়তন ব্যবহারের প্রাতিষ্ঠানিক চুক্তিপত্র।</div>')
    + btns(('সেবামূলক কাজ ও হেলথ কেয়ার', '/social-work/'), ('মেম্বার বেনিফিট ও ফি', '/member-benefits/'), ('যোগাযোগ করুন', '/contact/')),
)

page(
    'leaflet',
    'মূল বাংলা লিফলেট (অফিসিয়াল PDF)',
    '“কর্তনকৃত ৫০% আনুতোষিক ফেরৎ চাই” ও আমাদের ১০ দফা ন্যায্য দাবির ২-পাতার মূল বাংলা লিফলেট।',
    'প্রকাশনা · OFFICIAL LEAFLET',
    'notes',
    btns(('সম্পূর্ণ অফিসিয়াল PDF ডাউনলোড করুন', '/wp-content/themes/pensioner-kallyan/assets/leaflet-official.pdf'), ('দশ দফা দাবী অনলাইনে পড়ুন', '/our-advocacy/'))
    + h('লিফলেট — পাতা ১')
    + img('leaflet', 'পেনশনার কল্যাণ সমিতি বাংলাদেশ মূল বাংলা লিফলেট পাতা ১')
    + h('লিফলেট — পাতা ২')
    + img('leaflet-p2', 'পেনশনার কল্যাণ সমিতি বাংলাদেশ মূল বাংলা লিফলেট পাতা ২'),
)

page(
    'founders',
    'ফাউন্ডারস নামের তালিকা',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের প্রতিষ্ঠাতা ও উদ্যোগী সদস্যবৃন্দ — পদমর্যাদা ও সাংগঠনিক স্তর অনুযায়ী তালিকা এবং সবার আলাদা প্রোফাইল পেজ।',
    'প্রতিষ্ঠাতা তালিকা · FOUNDERS',
    'seminar-pdf',
    stat_strip([
        ('প্রতিষ্ঠাকাল', '২০২৬ — সামরিক ও বেসামরিক পেনশনারদের ঐক্যবদ্ধ যাত্রা', 'is-navy'),
        ('৫টি ভিউ স্টাইল', 'স্তরভিত্তিক, কার্ড গ্রিড, স্লাইডার, কমপ্যাক্ট গ্রিড ও তালিকা', ''),
        ('আলাদা প্রোফাইল পেজ', 'যেকোনো প্রতিষ্ঠাতার নামে ক্লিক করলে স্বতন্ত্র প্রোফাইল ওপেন হয়', 'is-red'),
    ])
    + h('সমিতির প্রতিষ্ঠাতা (Founders) সাংগঠনিক পর্ষদ')
    + p('সংগঠন প্রতিষ্ঠা, গঠনতন্ত্র প্রণয়ন এবং ১০ দফা আন্দোলনের সূচনাকারী সম্মানিত প্রতিষ্ঠাতা সদস্যদের পদমর্যাদা অনুযায়ী স্তরভিত্তিক এবং বিভিন্ন ভিউয়িং স্টাইলে নিচে সাজানো হয়েছে। প্রতিটি নামের ওপর ক্লিক করে প্রত্যেকের আলাদা প্রোফাইল পেজ দেখুন:')
    + block('shortcode', '[pks_member_table group="founder" default_view="hierarchy" per_page="24" title="সমিতির প্রতিষ্ঠাতা (Founders) তালিকা ও স্তরবিন্যাস" kicker="প্রতিষ্ঠাতা তালিকা · FOUNDERS HIERARCHY & PROFILES"]')
    + btns(('নির্বাহী কমিটি ২০২৫–২৬', '/committee/'), ('উপদেষ্টা কমিটি', '/advisory-committee/'), ('নতুন সদস্য আবেদন', '/membership/')),
)

page(
    'committee',
    'নির্বাহী কমিটির নামের তালিকা (২০২৫–২০২৬)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের কেন্দ্রীয় কার্যনির্বাহী পরিষদ (২০২৫–২০২৬)।',
    'নির্বাহী কমিটি · EXECUTIVE COMMITTEE',
    'hall',
    h('কেন্দ্রীয় নির্বাহী কমিটি (২০২৫–২০২৬)')
    + p('নির্বাহী পরিষদের প্রতিটি কার্ডে ক্লিক করলে পূর্ণ পরিচিতি ও দাপ্তরিক প্রোফাইল পেজ ওপেন হবে এবং ৪টি আলাদা ভিউয়িং স্টাইলে (কার্ড, স্লাইডার, কমপ্যাক্ট গ্রিড ও তালিকা) দেখতে পারবেন। সাধারণ ও আজীবন সদস্যবৃন্দ থেকেই জেলা ও কেন্দ্রীয় পর্যায়ের কমিটি মনোনয়ন ও দায়িত্ব অর্পিত হয়।')
    + block('shortcode', '[pks_member_table group="committee" default_view="cards" per_page="12" title="কেন্দ্রীয় নির্বাহী কমিটির তালিকা (২০২৫–২০২৬)" kicker="নির্বাহী পরিষদ · EXECUTIVE COMMITTEE"]')
    + btns(('সাধারণ সদস্যদের জেলাভিত্তিক তালিকা', '/general-members/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('ফাউন্ডারস নামের তালিকা', '/founders/')),
)

page(
    'advisory-committee',
    'উপদেষ্টা কমিটি (Advisory Committee)',
    'জ্যেষ্ঠ প্রাক্তন বিচারপতি, সচিব, সামরিক কর্মকর্তা ও শিক্ষাবিদদের সমন্বয়ে গঠিত উপদেষ্টা পরিষদ — সবার আলাদা প্রোফাইল পেজ ও ভিউ স্টাইলসহ।',
    'উপদেষ্টা পরিষদ · ADVISORY COMMITTEE',
    'meeting',
    stat_strip([
        ('আইনি ও নীতি পরামর্শ', 'পেনশনবিধি সংস্কার ও মন্ত্রণালয় পর্যায়ে দিকনির্দেশনা', 'is-navy'),
        ('সামরিক-বেসামরিক সেতু', 'Same Grade Same Pension ২০২৮ বাস্তবায়ন সমন্বয়', ''),
        ('স্বাস্থ্য ও কল্যাণ', '৬৫+ প্রবীণ চিকিৎসা ক্যাম্প ও সামাজিক সেবা মনিটরিং', 'is-red'),
    ])
    + h('উপদেষ্টা পরিষদের ভূমিকা ও প্রোফাইল তালিকা')
    + p('কেন্দ্রীয় নির্বাহী কমিটিকে নৈতিক, আইনগত, প্রশাসনিক ও চিকিৎসাসেবা বিষয়ক কৌশলগত পরামর্শ প্রদানের জন্য প্রথিতযশা অবসরপ্রাপ্ত পেশাজীবীদের সমন্বয়ে উপদেষ্টা কমিটি গঠিত। প্রতিটি উপদেষ্টার নামে ক্লিক করলে আলাদা প্রোফাইল পেজ দেখা যাবে এবং উপরের বাটন থেকে বিভিন্ন ভিউ স্টাইলে দেখতে পারবেন:')
    + block('shortcode', '[pks_member_table group="advisory" default_view="cards" per_page="12" title="সমিতির সম্মানিত উপদেষ্টা পরিষদ" kicker="উপদেষ্টা পরিষদ · ADVISORY COMMITTEE PROFILES"]')
    + btns(('নির্বাহী কমিটি ২০২৫–২৬', '/committee/'), ('ফাউন্ডারদের তালিকা', '/founders/'), ('যোগাযোগ করুন', '/contact/')),
)

page(
    'divisional-committees',
    'আওয়ার নেটওয়ার্ক: বিভাগীয় কমিটি',
    'বাংলাদেশের ৮টি প্রশাসনিক বিভাগে পেনশনার কল্যাণ সমিতির বিভাগীয় কমিটি ও সমন্বয় নেটওয়ার্ক।',
    'আওয়ার নেটওয়ার্ক · DIVISIONAL COMMITTEES',
    'district-network',
    stat_strip([
        ('৮টি বিভাগ', 'সারা দেশের সকল প্রশাসনিক বিভাগে আঞ্চলিক সমন্বয় ডেস্ক', ''),
        ('৬৪টি জেলা', 'জেলা পর্যায়ে সদস্য সংগ্রহ ও প্রবীণ সহায়তা নেটওয়ার্ক', 'is-navy'),
        ('২৭ জুন প্রস্তুতি', 'প্রতি বিভাগে বার্ষিক জাতীয় পেনশন দিবস কর্মসূচি', 'is-red'),
    ])
    + h('৮টি বিভাগীয় কমিটি ও দায়িত্বপ্রাপ্ত অঞ্চল')
    + p('প্রতিটি বিভাগীয় কমিটি কেন্দ্রীয় সচিবালয়ের সাথে সরাসরি সমন্বয় করে নিজ নিজ অঞ্চলের জেলা ও সিটি কর্পোরেশন শাখার সদস্য সংগ্রহ, মতবিনিময় সভা এবং জরুরি প্রবীণ সহায়তা পরিচালনা করে।')
    + columns([
        group(h('ঢাকা ও ময়মনসিংহ বিভাগ', 3) + p('কেন্দ্রীয় কার্যালয়ের সাথে সমন্বয় করে ঢাকা মহানগর, গাজীপুর, নারায়ণগঞ্জ, টাঙ্গাইল ও ময়মনসিংহ অঞ্চলের সদস্য সেবা, ডিজিটাল সাক্ষরতা ও মতবিনিময়।'), 'pks-ice-card'),
        group(h('চট্টগ্রাম ও সিলেট বিভাগ', 3) + p('বৃহত্তর চট্টগ্রাম, কুমিল্লা, ফেনী, নোয়াখালী, কক্সবাজার ও সিলেট অঞ্চলের পেনশনারদের নিয়মিত মতবিনিময়, স্বাস্থ্য ক্যাম্প ও আইনি সহায়তা।'), 'pks-ice-card'),
        group(h('রাজশাহী ও রংপুর বিভাগ', 3) + p('উত্তরাঞ্চলের ১৬টি জেলায় পেনশনবিধি-১৯৯৪, সর্বনিম্ন ২০,০০০/- পেনশন দাবি এবং গ্রামীণ পেনশনার সচেতনতা কার্যক্রম।'), 'pks-ice-card'),
        group(h('খুলনা ও বরিশাল বিভাগ', 3) + p('দক্ষিণাঞ্চলের উপকূলীয় ও জেলা পর্যায়ে প্রবীণ সদস্যদের ফ্রি ওষুধ ক্যাম্প, পারিবারিক পেনশন ও রেশন সুবিধা দাবি সমন্বয়।'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('অনুমোদিত সদস্য তালিকা', '/members/')),
)

page(
    'branches',
    'জেলা কমিটিসমূহ (৬৪ জেলা)',
    'সারা বাংলাদেশের ৬৪ জেলা পর্যায়ের শাখা ও স্বেচ্ছাসেবক সমন্বয় নেটওয়ার্ক।',
    'আওয়ার নেটওয়ার্ক · 64 DISTRICTS',
    'hall',
    h('বিভাগ অনুযায়ী জেলা শাখাসমূহ খুঁজুন')
    + p('নিচের বাটনগুলোতে ক্লিক করে আপনার বিভাগের জেলা তালিকা সহজে আলাদা করে দেখুন এবং স্থানীয় শাখা সমন্বয়ে যুক্ত হোন:')
    + block('html', '<div class="pks-filter-bar" data-pks-filter-group><button type="button" class="pks-filter-pill is-active" data-filter="all">সকল জেলা</button><button type="button" class="pks-filter-pill" data-filter="ঢাকা,ময়মনসিংহ">ঢাকা ও ময়মনসিংহ</button><button type="button" class="pks-filter-pill" data-filter="চট্টগ্রাম,সিলেট">চট্টগ্রাম ও সিলেট</button><button type="button" class="pks-filter-pill" data-filter="রাজশাহী,রংপুর">রাজশাহী ও রংপুর</button><button type="button" class="pks-filter-pill" data-filter="খুলনা,বরিশাল">খুলনা ও বরিশাল</button></div>')
    + columns([
        group(h('ঢাকা ও ময়মনসিংহ জেলার শাখাসমূহ', 3) + p('ঢাকা, গাজীপুর, নারায়ণগঞ্জ, নরসিংদী, মুন্সীগঞ্জ, মানিকগঞ্জ, টাঙ্গাইল, কিশোরগঞ্জ, ফরিদপুর, গোপালগঞ্জ, মাদারীপুর, রাজবাড়ী, শরীয়তপুর, ময়মনসিংহ, জামালপুর, শেরপুর ও নেত্রকোণা।'), 'pks-ice-card pks-branch-card'),
        group(h('চট্টগ্রাম ও সিলেট জেলার শাখাসমূহ', 3) + p('চট্টগ্রাম, কক্সবাজার, কুমিল্লা, ব্রাহ্মণবাড়িয়া, চাঁদপুর, ফেনী, লক্ষ্মীপুর, নোয়াখালী, রাঙ্গামাটি, খাগড়াছড়ি, বান্দরবান, সিলেট, মৌলভীবাজার, হবিগঞ্জ ও সুনামগঞ্জ।'), 'pks-ice-card pks-branch-card'),
        group(h('রাজশাহী ও রংপুর জেলার শাখাসমূহ', 3) + p('রাজশাহী, নাটোর, নওগাঁ, চাঁপাইনবাবগঞ্জ, পাবনা, সিরাজগঞ্জ, বগুড়া, জয়পুরহাট, রংপুর, দিনাজপুর, কুড়িগ্রাম, গাইবান্ধা, নীলফামারী, লালমনিরহাট, ঠাকুরগাঁও ও পঞ্চগড়।'), 'pks-ice-card pks-branch-card'),
        group(h('খুলনা ও বরিশাল জেলার শাখাসমূহ', 3) + p('খুলনা, বাগেরহাট, সাতক্ষীরা, যশোর, ঝিনাইদহ, মাগুরা, নড়াইল, কুষ্টিয়া, চুয়াডাঙ্গা, মেহেরপুর, বরিশাল, ভোলা, ঝালকাঠি, পিরোজপুর, বরগুনা ও পটুয়াখালী।'), 'pks-ice-card pks-branch-card'),
    ], 'quick-links')
    + btns(('সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('বিভাগীয় কমিটি', '/divisional-committees/'), ('নতুন সদস্য আবেদন', '/membership/')),
)

page(
    'city-corporation-committees',
    'সিটি কর্পোরেশন কমিটিসমূহ',
    'ঢাকা উত্তর/দক্ষিণ, চট্টগ্রাম, রাজশাহী, খুলনা, সিলেট, বরিশাল ও অন্যান্য সিটি কর্পোরেশন অঞ্চল।',
    'আওয়ার নেটওয়ার্ক · CITY CORPORATIONS',
    'hero-1',
    stat_strip([
        ('১২টি সিটি কর্পোরেশন', 'নগর অঞ্চলের ওয়ার্ড ও জোনভিত্তিক পেনশনার সমন্বয়', 'is-navy'),
        ('প্রবীণ ক্লাব ও পাঠাগার', 'মহানগর পর্যায়ে ক্যারম, ব্যাডমিন্টন ও স্বাস্থ্য ডেস্ক', ''),
        ('দ্রুত নিবন্ধন', 'নগরবাসীর অনলাইন ফর্ম ও ePPO কাগজপত্র সহায়তা', 'is-red'),
    ])
    + h('সিটি কর্পোরেশন ভিত্তিক সাংগঠনিক ইউনিট')
    + p('দেশের প্রধান মহানগর ও সিটি কর্পোরেশন এলাকায় বসবাসরত অবসরপ্রাপ্ত প্রবীণ নাগরিকদের দ্রুত সেবা ও সাংগঠনিক প্রতিনিধিত্ব নিশ্চিত করতে সিটি কর্পোরেশন কমিটিসমূহ কাজ করছে:')
    + block('html', """<div class="pks-member-table-wrap"><table class="pks-member-table"><thead><tr><th>সিটি কর্পোরেশন</th><th>সমন্বয় এলাকা</th><th>সেবা কার্যক্রম</th><th>অবস্থা</th></tr></thead><tbody>
<tr><td>ঢাকা উত্তর ও ঢাকা দক্ষিণ</td><td>উত্তরা, মিরপুর, ধানমন্ডি, রমনা, মতিঝিল ও পুরান ঢাকা</td><td>সদস্য নিবন্ধন, কেন্দ্রীয় সেমিনার ও প্রবীণ ক্লাব</td><td>সক্রিয় ইউনিট</td></tr>
<tr><td>চট্টগ্রাম ও গাজীপুর</td><td>খুলশী, আগ্রাবাদ, হালিশহর ও গাজীপুর মহানগর</td><td>হেলথ ক্যাম্প, ePPO সহায়তা ও মতবিনিময়</td><td>সক্রিয় ইউনিট</td></tr>
<tr><td>রাজশাহী, খুলনা, সিলেট ও বরিশাল</td><td>মহানগর সদর, উপশহর, খালিশপুর, জিন্দাবাজার ও বাংলাবাজার</td><td>আঞ্চলিক সিটি কর্পোরেশন সমন্বয় কেন্দ্র</td><td>সংগঠিত হচ্ছে</td></tr>
<tr><td>কুমিল্লা, নারায়ণগঞ্জ, রংপুর ও ময়মনসিংহ</td><td>নগর ওয়ার্ডভিত্তিক প্রবীণ হেল্প ডেস্ক</td><td>সদস্য সংগ্রহ ও ২৭ জুন দিবস প্রস্তুতি</td><td>সংগঠিত হচ্ছে</td></tr>
</tbody></table></div>""")
    + btns(('জেলা কমিটিসমূহ', '/branches/'), ('অনুমোদিত সদস্য তালিকা', '/members/'), ('যোগাযোগ করুন', '/contact/')),
)

page(
    'our-advocacy',
    'আমাদের ১০ দফা ন্যায্য দাবীসমূহ',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল লিফলেটের সম্পূর্ণ ১০ দফা ও উপ-দফাসমূহ।',
    'দশ দফা সনদ · 10-POINT CHARTER',
    'seminar-pdf',
    p('পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল বাংলা লিফলেট থেকে গৃহীত ১০ দফা ন্যায্য দাবিসমূহ। নিচের ভিউয়িং স্টাইল ও বিষয়ভিত্তিক ফিল্টার ব্যবহার করে আপনার সুবিধামতো পড়ুন:')
    + group(
        block(
            'html',
            '<div class="pks-demands-toolbar pks-advocacy-toolbar" role="toolbar" aria-label="১০ দফা দেখার ধরন নির্বাচন">'
            '<div class="pks-demands-modes" role="tablist" aria-label="দশ দফা ভিউ স্টাইল">'
            '<button type="button" class="pks-dmode-btn is-active" role="tab" aria-selected="true" data-dmode="grid">বক্স গ্রিড</button>'
            '<button type="button" class="pks-dmode-btn" role="tab" aria-selected="false" data-dmode="carousel">স্লাইডার / সোয়াইপ</button>'
            '<button type="button" class="pks-dmode-btn" role="tab" aria-selected="false" data-dmode="list">সংক্ষিপ্ত তালিকা</button>'
            '<button type="button" class="pks-dmode-btn" role="tab" aria-selected="false" data-dmode="detailed">বিস্তারিত তালিকা</button>'
            '</div>'
            '<div class="pks-demands-counter" aria-live="polite">'
            '<span class="pks-dcount-pill" data-pks-dcount>১ / ১০</span>'
            '</div>'
            '</div>'
            '<div class="pks-filter-bar" data-pks-filter-group>'
            '<button type="button" class="pks-filter-pill is-active" data-filter="all">সকল ১০ দফা</button>'
            '<button type="button" class="pks-filter-pill" data-filter="আনুতোষিক,১৯৯৪,২০ হাজার">পেনশন ও আনুতোষিক</button>'
            '<button type="button" class="pks-filter-pill" data-filter="পারিবারিক,প্রজন্ম,স্ত্রী">পরিবার ও ওয়ারিশ</button>'
            '<button type="button" class="pks-filter-pill" data-filter="চিকিৎসা,সিটিজেন,মর্যাদা">স্বাস্থ্য ও সিনিয়র মর্যাদা</button>'
            '</div>'
        )
        + query('pks_demand', 10, 'agenda-list', query_id=4)
        + block(
            'html',
            '<div class="pks-demands-nav pks-advocacy-nav" data-pks-dnav>'
            '<button type="button" class="pks-dnav-btn" data-pks-dprev aria-label="পূর্ববর্তী দফা">← পূর্ববর্তী</button>'
            '<div class="pks-demands-dots" role="tablist" aria-label="দফা নম্বর নির্বাচন"></div>'
            '<button type="button" class="pks-dnav-btn is-next" data-pks-dnext aria-label="পরবর্তী দফা">পরবর্তী →</button>'
            '</div>'
            '<p class="pks-demands-swipe-hint">মোবাইল বা মাউসে বাম-ডানে সোয়াইপ করে অথবা নম্বর ট্যাপ করে সবগুলো দফা দেখুন</p>'
        ),
        cls='pks-advocacy-showcase is-mode-grid',
        align='wide',
    )
    + btns(('স্বতন্ত্র মন্ত্রণালয় ও ২৭ জুন', '/ministry-proposal/'), ('মূল লিফলেট (PDF)', '/leaflet/')),
)

page(
    'activities',
    'সমিতির কার্যক্রমসমূহ',
    'মতবিনিময় সভা, সাংস্কৃতিক সন্ধ্যা, প্রবীণ ক্রীড়া উৎসব, স্মারকলিপি ও অধিকার সচেতনতা।',
    'কার্যক্রম · ACTIVITIES',
    'meeting',
    h('চলমান ও নিয়মিত কার্যক্রম')
    + p('• বিভাগ ও জেলা পর্যায়ে পেনশনারদের সাথে মতবিনিময় সভা এবং ১০ দফা দাবির প্রচার।')
    + p('• পেনশন বিধি সংস্কার ও “Same Grade Same Pension” ২০২৮ লক্ষ্যমাত্রা বাস্তবায়নে স্মারকলিপি ও নীতি আলোচনা।')
    + p('• প্রবীণ সদস্যদের মানসিক ও শারীরিক সুস্থতায় সাংস্কৃতিক সন্ধ্যা, স্মৃতিচারণ, ব্যাডমিন্টন ও ইনডোর ক্যারম ক্লাব পরিচালনা।')
    + columns([
        img('gallery-cultural-song', 'সাংস্কৃতিক অনুষ্ঠান ও সংগীত সন্ধ্যা')
        + h('সাংস্কৃতিক সন্ধ্যা ও স্মৃতিচারণ', 3)
        + p('হারমোনিয়াম-গানের আসর এবং পুরনো স্মৃতির অ্যালবাম নিয়ে অবসরপ্রাপ্ত সহকর্মীদের আন্তরিক আড্ডা।'),
        img('gallery-sports-badminton', 'প্রবীণ ব্যাডমিন্টন ও প্রাতঃভ্রমণ')
        + h('প্রবীণ ক্রীড়া ও ব্যাডমিন্টন', 3)
        + p('শীতকালীন সকালের ব্যাডমিন্টন ও নিয়মিত শরীরচর্চার মাধ্যমে সুস্থ অবসর জীবন যাপন।'),
        img('gallery-carrom-club', 'ইনডোর ক্যারম প্রতিযোগিতা ও ক্লাব')
        + h('ইনডোর ক্যারম ও বিনোদন ক্লাব', 3)
        + p('ক্লাব কক্ষে প্রবীণ সদস্যদের ক্যারম খেলা, বই পাঠ ও সুস্থ সামাজিক বিনোদনের আয়োজন।'),
    ], 'resource-grid')
    + btns(('সেবামূলক কাজ ও হেলথ কেয়ার', '/social-work/'), ('ফটো গ্যালারি', '/photo-gallery/')),
)

page(
    'annual-plan',
    'বার্ষিক পরিকল্পনা ও রেজুলুশন স্লট',
    'বছরভিত্তিক সাংগঠনিক কর্মপরিকল্পনা, সাধারণ সভার সিদ্ধান্ত ও রেজুলুশন আর্কাইভ।',
    'বার্ষিক পরিকল্পনা · ANNUAL PLAN & RESOLUTIONS',
    'annual-plan',
    h('বাৎসরিক কর্মপরিকল্পনা (২০২৬–২০২৮)')
    + stat_strip([
        ('৬৪ জেলা সম্মেলন', 'সকল জেলা ও সিটি কর্পোরেশনে সদস্য সংগ্রহ ও কমিটি গঠন', ''),
        ('২৭ জুন প্রোগ্রাম', 'জাতীয় পেনশন দিবস পালনের লক্ষ্যে সেমিনার ও শোভাযাত্রা', 'is-red'),
        ('জুলাই ২০২৮', 'Same Grade Same Pension নীতি বাস্তবায়নের জাতীয় লক্ষ্য', 'is-navy'),
    ])
    + h('রেজুলুশন স্লটসমূহ (Resolution Archive)')
    + block('html', '<div class="pks-resolution-slot"><strong>রেজুলুশন স্লট ০১ (সাধারণ সভা):</strong> নির্বাহী কমিটির গৃহীত প্রস্তাবনা ও অনুমোদিত রেজুলুশন PDF/টেক্সট এখানে যুক্ত থাকবে।</div><div class="pks-resolution-slot"><strong>রেজুলুশন স্লট ০২ (অর্থ ও কল্যাণ):</strong> বার্ষিক বাজেট, নিরীক্ষা ও কল্যাণ তহবিল সংক্রান্ত রেজুলুশন।</div><div class="pks-resolution-slot"><strong>রেজুলুশন স্লট ০৩ (ন্যায্য দাবি বাস্তবায়ন):</strong> মন্ত্রণালয় পর্যায়ে পেশকৃত স্মারকলিপি ও সভার কার্যবিবরণী।</div>')
    + btns(('কার্যক্রম দেখুন', '/activities/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

page(
    'social-work',
    'সেবামূলক কাজ / সোশ্যাল ওয়ার্ক / হেলথ কেয়ার প্রোগ্রাম',
    'প্রবীণ স্বাস্থ্যসেবা ক্যাম্প, বৃক্ষরোপণ, প্রবীণ পাঠাগার ও ডিজিটাল সাক্ষরতা কার্যক্রম।',
    'সেবামূলক কাজ · SOCIAL WORK & HEALTHCARE',
    'hero-3',
    h('প্রবীণ স্বাস্থ্যসেবা, পরিবেশ ও সামাজিক কল্যাণ কর্মসূচি')
    + columns([
        img('gallery-healthcheck', 'বিনামূল্যে স্বাস্থ্য ক্যাম্প ও ডায়াগনস্টিক')
        + h('স্বাস্থ্য ক্যাম্প ও ফ্রি ওষুধ', 3)
        + p('৬৫+ বয়সী সদস্যদের জন্য ডায়াবেটিস, রক্তচাপ, চক্ষু পরামর্শ ক্যাম্প ও বিনামূল্যে প্রয়োজনীয় ওষুধ বিতরণ।'),
        img('gallery-tree-planting', 'বৃক্ষরোপণ ও সবুজায়ন সমাজসেবা')
        + h('বৃক্ষরোপণ ও সবুজায়ন কর্মসূচি', 3)
        + p('পরিবেশ সুরক্ষা ও আগামী প্রজন্মের জন্য সবুজায়নে প্রবীণ সদস্যদের যৌথ বৃক্ষরোপণ ও পার্ক পরিচর্যা।'),
        img('gallery-library-books', 'প্রবীণ পাঠাগার ও ডিজিটাল সাক্ষরতা')
        + h('পাঠাগার ও ডিজিটাল সহায়তা', 3)
        + p('প্রবীণ পাঠাগারে বই বিনিময় এবং স্মার্টফোন-অনলাইন পেনশন-হোয়াটসঅ্যাপ ব্যবহার প্রশিক্ষণ কর্মশালা।'),
    ], 'resource-grid')
    + columns([
        group(h('ডিজিটাল পেনশন ও স্মার্টফোন সহায়তা', 3) + p('ePPO ডাউনলোড, অনলাইন ফর্ম পূরণ ও হোয়াটসঅ্যাপ ব্যবহার বিষয়ে হাতে-কলমে প্রশিক্ষণ।'), 'pks-ice-card'),
        group(h('দাফন ও মানবিক জরুরি সহায়তা', 3) + p('অস্বচ্ছল ও নিঃসঙ্গ প্রবীণ সদস্যদের আপদকালীন চিকিৎসা ও দাফন সহায়তা তহবিল।'), 'pks-ice-card'),
        group(h('পেনশন ও পারিবারিক আইন সহায়তা ডেস্ক', 3) + p('বিধবা/বিপত্নীক ও প্রতিবন্ধী নির্ভরশীলদের পারিবারিক পেনশন কাগজপত্র প্রসেসিং পরামর্শ।'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('MOU সমঝোতা স্মারক', '/mou/'), ('সদস্য হোন', '/membership/')),
)

page(
    'ministry-proposal',
    'স্বতন্ত্র মন্ত্রণালয়, ২৭ জুন ও Same Grade Same Pension',
    '“পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয়”, ২৭ জুন জাতীয় পেনশন দিবস ও ২০২৮ সালের জুলাইয়ের মধ্যে নতুন নীতি।',
    'কৌশলগত দাবি · MINISTRY & PENSION DAY',
    'hall',
    stat_strip([
        ('মন্ত্রণালয়', 'পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠা', 'is-navy'),
        ('২৭ জুন', 'প্রতি বছর “জাতীয় পেনশন দিবস” ঘোষণা ও পালন', 'is-red'),
        ('জুলাই ২০২৮', 'সামরিক ও বেসামরিক সর্বক্ষেত্রে “Same Grade Same Pension”', ''),
    ])
    + h('মূল লিফলেটের বিশেষ প্রস্তাবনা')
    + p('পেনশনারদের আনুতোষিক থেকে কর্তনকৃত অর্থ জমা রাখা এবং পেনশন প্রদানের স্বচ্ছ হিসাব রাখার প্রয়োজনে “পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয়” প্রতিষ্ঠাসহ প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” পালনের ব্যবস্থা গ্রহণ এবং সর্বক্ষেত্রে (সামরিক/বেসামরিক) “Same Grade Same Pension” নীতি ২০২৮ সালের জুলাই মাসের মধ্যে চালু করার জোর দাবি জানানো হয়েছে।')
    + btns(('দশ দফা দাবী পড়ুন', '/our-advocacy/'), ('মূল লিফলেট (PDF)', '/leaflet/')),
)

page(
    'national-pension-day',
    '২৭ জুন: জাতীয় পেনশন দিবস',
    'প্রতি বছর ২৭ জুন রাষ্ট্রীয়ভাবে “জাতীয় পেনশন দিবস” পালনের দাবি।',
    'দিবস পালন · 27 JUNE',
    'seminar-pdf',
    h('কেন ২৭ জুন জাতীয় পেনশন দিবস')
    + p('দেশের লক্ষ লক্ষ অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারী ও প্রবীণ নাগরিকের অবদানকে জাতীয় মর্যাদায় স্বীকৃতি দিতে এবং পেনশন তহবিলের স্বচ্ছ হিসাব নিশ্চিত করতে প্রতি বছর ২৭ জুন জাতীয় পেনশন দিবস পালনের আহ্বান জানানো হয়েছে।')
    + btns(('স্বতন্ত্র মন্ত্রণালয় প্রস্তাব', '/ministry-proposal/'), ('ফটো গ্যালারি', '/photo-gallery/')),
)

page(
    'members',
    'মেম্বারদের নামের তালিকা ও প্রোফাইল',
    'সাধারণ ও আজীবন সকল অনুমোদিত সদস্যের বিভাগ, জেলা ও ধরনভিত্তিক পূর্ণ তালিকা — যেকোনো নামে ক্লিক করলে প্রোফাইল দেখা যাবে।',
    'সদস্য ডিরেক্টরি · MEMBERS DIRECTORY',
    'meeting',
    stat_strip([
        ('কমিটি ও সাধারণ সদস্য', 'নির্বাহী কমিটি আলাদা এবং ফর্ম-পূরণকৃত সদস্যবৃন্দ এখানে তালিকাভুক্ত', ''),
        ('বহুমাত্রিক ফিল্টার', 'সাধারণ/আজীবন, বিভাগ, জেলা, চাকরির ধরন ও সার্চ ফিল্টার', 'is-navy'),
        ('হাজার+ সদস্য সাপোর্ট', 'পেজিনেশন ও দ্রুত সার্চের মাধ্যমে বড় তালিকাও সহজে ব্রাউজযোগ্য', 'is-red'),
    ])
    + h('অনুমোদিত সদস্যদের নামের তালিকা (জেলা ও ধরনভিত্তিক ফিল্টার)')
    + p('অ্যাডমিন প্যানেলে যাচাই ও অনুমোদনের পর প্রতিটি সদস্যের নাম স্বয়ংক্রিয়ভাবে নিচের তালিকায় যুক্ত হয়। এখানকার সক্রিয় ও আগ্রহী সদস্যরাই পরবর্তীতে জেলা ও নির্বাহী কমিটির দায়িত্ব গ্রহণ করতে পারেন। ব্যক্তিগত NID, PPO, ফোন ও পেমেন্ট তথ্য সম্পূর্ণ গোপন রাখা হয়েছে।')
    + block('shortcode', '[pks_member_table per_page="12"]')
    + btns(('শুধু সাধারণ সদস্য তালিকা', '/general-members/'), ('নতুন সদস্য নিবন্ধন ফর্ম', '/membership/'), ('নির্বাহী কমিটি (২০২৫–২০২৬)', '/committee/'), ('মেম্বার বেনিফিট ও ফি', '/member-benefits/')),
)

page(
    'general-members',
    'সাধারণ সদস্যদের তালিকা (জেলাভিত্তিক)',
    'অনলাইন ফর্ম পূরণ করে অনুমোদিত সাধারণ সদস্যদের বিভাগ ও জেলাভিত্তিক পূর্ণ ডিরেক্টরি।',
    'সাধারণ সদস্যবৃন্দ · GENERAL MEMBERS',
    'meeting',
    stat_strip([
        ('সাধারণ সদস্য তালিকা', 'সদস্য ফর্ম পূরণকৃত সাধারণ সদস্যবৃন্দ (ডেমো ২৪ জনে ১৬ সাধারণ, ৮ আজীবন)', ''),
        ('জেলা ও বিভাগ ফিল্টার', '৮টি বিভাগ ও সব জেলার তাৎক্ষণিক ফিল্টার এবং কার্ড/তালিকা ভিউ', 'is-navy'),
        ('কমিটিতে অন্তর্ভুক্তি', 'সক্রিয় সাধারণ সদস্যরা জেলা ও কেন্দ্রীয় কমিটিতে যোগ্য হিসেবে যুক্ত হন', 'is-red'),
    ])
    + h('সাধারণ সদস্যদের জেলাভিত্তিক তালিকা ও প্রোফাইল')
    + p('কেন্দ্রীয় নির্বাহী কমিটি ও ফাউন্ডারস তালিকার পাশাপাশি পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল ভিত্তি হলো সারাদেশের নিবন্ধিত সাধারণ সদস্যবৃন্দ। নিচের তালিকায় “সাধারণ সদস্য” আগে থেকে নির্বাচিত রয়েছে; প্রয়োজনে বিভাগ, জেলা, আজীবন সদস্য, চাকরির ধরন (Civilian/Military) বা নাম দিয়ে আলাদাভাবে ফিল্টার করে দেখতে পারবেন।')
    + block('shortcode', '[pks_member_table default_tier="general" per_page="12" title="সাধারণ সদস্যদের জেলাভিত্তিক তালিকা" kicker="সাধারণ সদস্য ডিরেক্টরি · GENERAL MEMBERS BY DISTRICT"]')
    + btns(('নতুন সদস্য নিবন্ধন ফর্ম', '/membership/'), ('সকল সদস্য (সাধারণ ও আজীবন)', '/members/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('নির্বাহী কমিটি (২০২৫–২০২৬)', '/committee/')),
)

page(
    'member-benefits',
    'মেম্বার বেনিফিট ও ফি (Membership Benefits & Fee)',
    'ভর্তি ফি ৫০০/- ও বার্ষিক ফি ১,০০০/- (মোট ১,৫০০/- টাকা) এবং সদস্যদের প্রাপ্য সুবিধাসমূহ।',
    'সদস্য সুবিধা ও ফি · BENEFITS & FEE',
    'hero-1',
    stat_strip([
        ('৫০০/- টাকা', 'এককালীন সদস্য ভর্তি ফি', ''),
        ('১,০০০/- টাকা', 'এক বছরের বার্ষিক সদস্য ফি', 'is-navy'),
        ('১,৫০০/- টাকা', 'সর্বমোট প্রদানযোগ্য পরিচলন ফি', 'is-red'),
    ])
    + h('সদস্য হিসেবে যেসব সুবিধা ও অধিকার পাবেন')
    + p('• অফিসিয়াল সদস্য নম্বর ও ডিজিটাল মেম্বার প্রোফাইল পেজ এবং আইডি কার্ড ইস্যু।')
    + p('• পেনশনার কল্যাণ সমিতির বিভাগীয়/জেলা ও জাতীয় মতবিনিময় সভায় অংশগ্রহণ ও মতামত প্রদানের সুযোগ।')
    + p('• পারিবারিক পেনশন, আনুতোষিক হিসাব ও হেলথ কেয়ার/MOU ডিসকাউন্ট সুবিধায় অগ্রাধিকার।')
    + btns(('অনলাইন রেজিস্ট্রেশন ফর্ম', '/membership/'), ('সদস্য নামের তালিকা', '/members/')),
)

page(
    'membership',
    'সদস্য রেজিস্ট্রেশন ফর্ম (৪ ধাপ)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের অফিসিয়াল ৪-ধাপের অনলাইন সদস্য নিবন্ধন ফর্ম।',
    'রেজিস্ট্রেশন ফর্ম · MEMBER REGISTRATION',
    'meeting',
    stat_strip([
        ('ধাপ ১', 'ব্যক্তিগত তথ্য: বাংলা/ইংরেজি নাম, NID, রক্ত ও ঠিকানা', 'is-navy'),
        ('ধাপ ২', 'চাকরিসংক্রান্ত: Military/Civilian, PPO ও উত্তরাধিকারী', ''),
        ('ধাপ ৩–৪', 'সম্মতি, ১,৫০০/- ফি, ছবি, স্বাক্ষর ও ঘোষণা', 'is-red'),
    ])
    + block('shortcode', '[pks_membership]')
    + btns(('মেম্বার বেনিফিট ও ফি দেখুন', '/member-benefits/'), ('সদস্য তালিকা দেখুন', '/members/')),
)

page(
    'membership-guide',
    'সদস্যপদ নির্দেশিকা ও নিয়মাবলি',
    'নতুন সদস্য ফর্ম পূরণের পূর্বে প্রয়োজনীয় কাগজপত্র, ফি ও পেমেন্ট নির্দেশনা।',
    'নির্দেশিকা · GUIDE',
    'notes',
    h('ফর্ম পূরণের সহজ নির্দেশনা')
    + p('১. আপনার সাম্প্রতিক পাসপোর্ট সাইজ ছবি ও সাদা কাগজে স্বাক্ষরের স্পষ্ট ছবি (JPG/PNG, সর্বোচ্চ ১০ MB) প্রস্তুত রাখুন।')
    + p('২. NID নম্বর, মোবাইল/হোয়াটসঅ্যাপ নম্বর এবং PPO/ePPO নম্বর ইংরেজি অঙ্কে লিখুন।')
    + p('৩. ভর্তি ফি ৫০০/- + বার্ষিক ১,০০০/- = সর্বমোট ১,৫০০/- টাকা বিকাশ/রকেট/ব্যাংক/নগদ মাধ্যমে প্রদান করে প্রেরকের নম্বর বা Transaction ID উল্লেখ করুন।')
    + btns(('ফর্ম পূরণ শুরু করুন', '/membership/'), ('গোপনীয়তা নীতি', '/privacy/')),
)

page(
    'news',
    'নিউজ ও গণমাধ্যম প্রতিবেদন (৩টি আলাদা বিভাগ)',
    'টিভি নিউজ, নিউজপেপার এবং অনলাইন পোর্টালে প্রকাশিত পেনশনার কল্যাণ সমিতির সংবাদসমূহ।',
    'নিউজ · NEWS ARCHIVE',
    'seminar-pdf',
    h('সংবাদ ও গণমাধ্যমের ৩টি স্বতন্ত্র বিভাগ')
    + p('নিচের কার্ডগুলো থেকে সরাসরি টিভি নিউজ, নিউজপেপার বা অনলাইন পোর্টাল পেজে প্রবেশ করুন—অথবা সর্বশেষ প্রকাশিত সংবাদ পড়ুন:')
    + columns([
        img('gallery-auditorium', 'টিভি নিউজ ও সম্প্রচার প্রতিবেদন')
        + h('১. টিভি নিউজ (TV News)', 3)
        + p('টেলিভিশন সংবাদ, টক-শো ও কেন্দ্রীয় মতবিনিময় সভার সম্প্রচার প্রতিবেদনসমূহ।')
        + btns(('টিভি নিউজ পেজ →', '/tv-news/')),
        img('leaflet', 'জাতীয় দৈনিক ও নিউজপেপার প্রতিবেদন')
        + h('২. নিউজপেপার (Newspaper)', 3)
        + p('দৈনিক প্রিন্ট পত্রিকায় প্রকাশিত সংবাদ কাটিং, প্রেস বিজ্ঞপ্তি ও সম্পাদকীয়সমূহ।')
        + btns(('নিউজপেপার পেজ →', '/newspaper/')),
        img('gallery-digital-literacy', 'অনলাইন নিউজ পোর্টাল প্রতিবেদন')
        + h('৩. অনলাইন পোর্টাল (Online Portal)', 3)
        + p('দেশের প্রথম সারির ডিজিটাল মিডিয়া ও অনলাইন পোর্টালে প্রকাশিত প্রতিবেদন ও লিংকসমূহ।')
        + btns(('অনলাইন পোর্টাল পেজ →', '/online-portal/')),
    ], 'resource-grid')
    + h('সর্বশেষ প্রকাশিত সাংগঠনিক সংবাদসমূহ')
    + query('post', 6, 'cards feature-news', 'news', True, pages=True, query_id=2, grid_columns=2)
    + btns(('নোটিশ বোর্ড', '/notices/'), ('ফটো গ্যালারি', '/photo-gallery/')),
)

page(
    'tv-news',
    'টিভি নিউজ (TV News)',
    'টেলিভিশন চ্যানেলে সম্প্রচারিত পেনশনার কল্যাণ সমিতির সংবাদ প্রতিবেদন, টক-শো ও ভিডিও কভারেজ।',
    'টিভি নিউজ · TELEVISION COVERAGE',
    'gallery-auditorium',
    stat_strip([
        ('টিভি প্রতিবেদন', 'চ্যানেল সম্প্রচার ও জনসভা কভারেজ আর্কাইভ', 'is-navy'),
        ('টক-শো ও ব্রিফিং', '৫০% আনুতোষিক ও ১৯৯৪ পেনশনবিধি আলোচনা', 'is-red'),
        ('সহজ আপলোড', 'YouTube / Facebook / MP4 ভিডিও এম্বেড সুবিধা', ''),
    ])
    + h('সম্প্রচারিত টিভি নিউজ ও প্রেস ব্রিফিংসমূহ')
    + query('post', 6, 'cards feature-news', 'tv-news', True, pages=True, query_id=6, grid_columns=3)
    + block('html', '<div class="pks-resolution-slot"><strong>টিভি চ্যানেল লিংক ও ভিডিও এম্বেড:</strong> সম্প্রচারিত নতুন টেলিভিশন সংবাদের পোস্ট অ্যাডমিনে "টিভি নিউজ (TV News)" ক্যাটাগরিতে প্রকাশ করলে স্বয়ংক্রিয়ভাবে এখানে দেখাবে।</div>')
    + btns(('নিউজপেপার দেখুন', '/newspaper/'), ('অনলাইন পোর্টাল দেখুন', '/online-portal/'), ('সব সংবাদ আর্কাইভ', '/news/')),
)

page(
    'newspaper',
    'নিউজপেপার (Newspaper)',
    'জাতীয় দৈনিক ও আঞ্চলিক প্রিন্ট পত্রিকায় প্রকাশিত পেনশনার কল্যাণ সমিতির প্রতিবেদন ও প্রেস বিজ্ঞপ্তি।',
    'নিউজপেপার · PRINT PRESS & CLIPPINGS',
    'leaflet',
    stat_strip([
        ('জাতীয় দৈনিক', 'প্রথম সারির দৈনিক পত্রিকায় প্রকাশিত প্রতিবেদন', ''),
        ('প্রেস বিজ্ঞপ্তি', 'কেন্দ্রীয় কমিটির আনুষ্ঠানিক বিবৃতি ও লিফলেট', 'is-red'),
        ('কাটিং আর্কাইভ', 'পত্রিকার পাতার ছবি বড় করে দেখার সুবিধা', 'is-navy'),
    ])
    + h('দৈনিক পত্রিকায় প্রকাশিত সংবাদ ও প্রতিবেদন')
    + query('post', 6, 'cards feature-news', 'newspaper', True, pages=True, query_id=7, grid_columns=3)
    + h('প্রেস কাটিং ও মূল লিফলেট আর্কাইভ', 3)
    + block('html', '<div class="pks-gallery-grid" data-pks-lightbox-grid>'
        + gallery_card('gallery-auditorium-summit', 'seminar', 'প্রেস ও লিফলেট', False, 'দাপ্তরিক প্রকাশনা · পাতা ১', 'মূল বাংলা লিফলেট ও ১০ দফা ন্যায্য দাবির প্রেস বিজ্ঞপ্তি', 'জাতীয় দৈনিকে প্রকাশিত বিজ্ঞপ্তির মূল বাংলা দাবিনামা—ক্লিক করে বড় করে পরিষ্কারভাবে পড়া যাবে।', ['leaflet', 'seminar-pdf'])
        + gallery_card('gallery-three-gen-legal-aid', 'seminar', 'প্রেস কাটিং · পাতা ২', True, 'দাপ্তরিক প্রকাশনা · পাতা ২', 'মূল লিফলেট পাতা ২ ও ৩ প্রজন্ম পেনশন বিবৃতি', 'পেনশনবিধি-১৯৯৪, ৩৫০/- আনুতোষিক এবং ৩ প্রজন্ম পেনশন সুরক্ষা সংক্রান্ত প্রিন্ট বিবৃতি।', ['leaflet-p2', 'notes'])
        + '</div>')
    + block('html', '<div class="pks-resolution-slot"><strong>নতুন পত্রিকার কাটিং সংযোজন:</strong> দৈনিক পত্রিকায় প্রকাশিত প্রতিবেদন "নিউজপেপার (Newspaper)" ক্যাটাগরিতে প্রকাশ করলে স্বয়ংক্রিয়ভাবে এখানে যুক্ত হবে।</div>')
    + btns(('টিভি নিউজ দেখুন', '/tv-news/'), ('অনলাইন পোর্টাল দেখুন', '/online-portal/'), ('সব সংবাদ আর্কাইভ', '/news/')),
)

page(
    'online-portal',
    'অনলাইন পোর্টাল (Online Portal)',
    'দেশের শীর্ষ অনলাইন নিউজ পোর্টাল ও ডিজিটাল গণমাধ্যমে প্রকাশিত পেনশনার কল্যাণ সমিতির প্রতিবেদনসমূহ।',
    'অনলাইন পোর্টাল · DIGITAL NEWS PORTALS',
    'gallery-digital-literacy',
    stat_strip([
        ('ডিজিটাল নিউজ', 'অনলাইন নিউজ পোর্টালের প্রতিবেদন ও লিংকসমূহ', 'is-navy'),
        ('তাৎক্ষণিক প্রচার', 'ফ্রি স্বাস্থ্য ক্যাম্প ও সামাজিক কর্মকাণ্ড', ''),
        ('সরাসরি লিংক', 'অ্যাডমিন প্যানেল থেকে নতুন পোর্টাল পোস্ট যুক্ত করার সুবিধা', 'is-red'),
    ])
    + h('অনলাইন নিউজ পোর্টালে প্রকাশিত সাম্প্রতিক প্রতিবেদনসমূহ')
    + query('post', 6, 'cards feature-news', 'online-portal', True, pages=True, query_id=5, grid_columns=3)
    + block('html', '<div class="pks-resolution-slot"><strong>অনলাইন নিউজ পোর্টাল লিংক সংযোজন:</strong> অনলাইন পোর্টালে প্রকাশিত খবরের শিরোনাম ও লিংক "অনলাইন পোর্টাল (Online Portal)" ক্যাটাগরিতে প্রকাশ করলে এখানে দেখাবে।</div>')
    + btns(('টিভি নিউজ দেখুন', '/tv-news/'), ('নিউজপেপার দেখুন', '/newspaper/'), ('সব সংবাদ আর্কাইভ', '/news/')),
)

page(
    'notices',
    'নোটিশ বোর্ড (Notice Board)',
    'কেন্দ্রীয় ও জেলা শাখার সব আনুষ্ঠানিক বিজ্ঞপ্তি, সাধারণ সভার নোটিশ ও পরিপত্র।',
    'নোটিশ বোর্ড · NOTICES',
    'hall',
    group(
        block('html', '<div class="pks-notice-board-head"><div><span class="pks-notice-eyebrow">অফিসিয়াল পরিপত্র ও বিজ্ঞপ্তি · NOTICE BOARD</span><h3>সর্বশেষ অফিসিয়াল নোটিশ ও বিজ্ঞপ্তি</h3></div></div>')
        + query('post', 8, 'pks-notice-grid is-archive', 'notices', pages=True, query_id=3),
        'pks-notice-board',
        'wide',
    ),
)

page(
    'photo-gallery',
    'ফটো গ্যালারি (Photo Gallery)',
    'মতবিনিময় সভা, ফ্রি স্বাস্থ্য ক্যাম্প, পিঠা উৎসব ও প্রবীণ সম্মিলন — প্রতিটি এন্ট্রির জন্য আলাদা পেজ, একাধিক ছবি ও স্বয়ংক্রিয় সাইজ সামঞ্জস্য।',
    'ফটো গ্যালারি · PHOTO GALLERY',
    'gallery-auditorium',
    h('সাংগঠনিক অ্যালবাম ও বহুমুখী ফটো গ্যালারি')
    + p('প্রতিটি ইভেন্ট এন্ট্রির জন্য আলাদা বিস্তারিত পেজ ও একাধিক ছবি একত্রে অ্যালবাম আকারে রয়েছে। লম্বা বা চওড়া—যেকোনো ভিন্ন সাইজের ছবিই কার্ডের ভারসাম্য নষ্ট না করে পরিচ্ছন্নভাবে প্রদর্শিত হয়।')
    + block('html', '<div class="pks-filter-bar" data-pks-gallery-filters><button type="button" class="pks-filter-pill is-active" data-gfilter="all">সকল বিষয় (৯)</button><button type="button" class="pks-filter-pill" data-gfilter="seminar">মতবিনিময় ও দাবি (২)</button><button type="button" class="pks-filter-pill" data-gfilter="welfare">স্বাস্থ্য, শিক্ষা ও সমাজসেবা (৩)</button><button type="button" class="pks-filter-pill" data-gfilter="district">সাংস্কৃতিক, ক্রীড়া ও সম্মিলন (৪)</button></div>')
    + block('html', '<div class="pks-gallery-grid" data-pks-lightbox-grid>'
        + ''.join(gallery_card(slug, cat, tag, is_red, meta, title, desc, photos) for slug, cat, tag, is_red, meta, title, desc, photos, _story in gallery_albums)
        + '</div>')
    + btns(('ভিডিও গ্যালারি দেখুন', '/video-gallery/'), ('মূল লিফলেট দেখুন', '/leaflet/')),
)

# Dedicated single page for every Photo Gallery album entry
for slug, cat, tag, is_red, meta, title, desc, photos, story in gallery_albums:
    album_imgs_grid = (
        '<div class="pks-gallery-grid" data-pks-lightbox-grid>'
        + ''.join(
            f'<article class="pks-gallery-card" data-gcat="{cat}">'
            f'<div class="pks-gallery-media" data-pks-album><div class="pks-album-stage"><img src="{{{{media:{key}}}}}" alt="{esc(title)} — ছবি {idx+1}" class="is-slide-active" loading="lazy"></div>'
            f'<span class="pks-gallery-tag{" is-red" if is_red else ""}">ছবি {idx+1} / {len(photos)}</span></div>'
            f'<div class="pks-gallery-body"><span class="pks-gallery-meta">{esc(meta)}</span>'
            f'<h3 class="pks-gallery-title">{esc(title)} (দৃশ্য #{idx+1})</h3>'
            f'<p class="pks-gallery-desc">{esc(desc)}</p>'
            f'<div class="pks-gallery-actions"><button type="button" class="pks-gallery-zoom-btn" data-pks-zoom>🔍 বড় করে দেখুন ও জুম করুন</button></div></div></article>'
            for idx, key in enumerate(photos)
        )
        + '</div>'
    )
    page(
        slug,
        title,
        desc,
        f'ফটো অ্যালবাম · {tag}',
        photos[0],
        h('আয়োজনের বিস্তারিত বিবরণ')
        + p(esc(story))
        + h(f'এই অ্যালবামের সকল স্থিরচিত্র ({len(photos)}টি ছবি)', 3)
        + block('html', album_imgs_grid)
        + btns(('← ফটো গ্যালারিতে ফিরুন', '/photo-gallery/'), ('ভিডিও গ্যালারি', '/video-gallery/')),
    )

page(
    'video-gallery',
    'ভিডিও গ্যালারি (Video Gallery)',
    'মতবিনিময় সভা, প্রেস ব্রিফিং ও পেনশন সচেতনতা বিষয়ক ভিডিও সংগ্রহ।',
    'ভিডিও গ্যালারি · VIDEO GALLERY',
    'hero-2',
    h('ভিডিও প্রতিবেদন ও সভা আর্কাইভ')
    + p('WordPress ব্লক এডিটর দিয়ে YouTube, Facebook বা আপলোডকৃত MP4 ভিডিও সরাসরি নিচের স্লটগুলোতে এম্বেড করা যাবে:')
    + columns([
        group(h('ভিডিও ০১: জাতীয় মতবিনিময় সভা', 3) + p('“কর্তনকৃত ৫০% আনুতোষিক ফেরৎ চাই” শীর্ষক কেন্দ্রীয় মতবিনিময় সভার মূল বক্তব্য।'), 'pks-ice-card'),
        group(h('ভিডিও ০২: ১০ দফা দাবির ব্যাখ্যা', 3) + p('পেনশনবিধি-১৯৯৪, চিকিৎসা ভাতা ১৫,০০০/- ও ২০ বছরের পারিবারিক পেনশন ব্যাখ্যা।'), 'pks-ice-card'),
        group(h('ভিডিও ০৩: ফর্ম পূরণের ভিডিও গাইড', 3) + p('বয়স্ক সদস্যরা কীভাবে সহজে ৪-ধাপের অনলাইন রেজিস্ট্রেশন ফর্ম পূরণ করবেন।'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('ফটো গ্যালারি দেখুন', '/photo-gallery/'), ('হোয়াটসঅ্যাপ কমিউনিটি', '/whatsapp-community/')),
)

page(
    'whatsapp-community',
    'হোয়াটসঅ্যাপ কমিউনিটি (WhatsApp Community)',
    'সদস্যদের পারস্পরিক মতামত বিনিময়, ডিজিটাল সাক্ষরতা ও দ্রুত অফিসিয়াল নোটিশ প্রাপ্তির অফিসিয়াল কমিউনিটি চ্যানেল।',
    'সদস্য যোগাযোগ · WHATSAPP COMMUNITY',
    'gallery-digital-literacy',
    h('সহজ ও সরাসরি মতামত বিনিময় মাধ্যম')
    + p('ওয়েবসাইটের ভেতরে জটিল ফোরাম বা চ্যাট সিস্টেমের বদলে সকল নিবন্ধিত ও আগ্রহী সদস্যের সহজ যোগাযোগের জন্য একটি অফিসিয়াল **WhatsApp Community** চালু করা হয়েছে। এখানে প্রতিটি বিভাগের আলাদা গ্রুপ ও সাধারণ মতামত শেয়ারের সুযোগ থাকবে।')
    + block('html', '<div class="pks-whatsapp-banner"><div><h3>অফিসিয়াল WhatsApp কমিউনিটিতে যুক্ত হোন</h3><p>রেজিস্ট্রেশন ফর্ম বা হেল্প ডেস্কের মাধ্যমে আপনার হোয়াটসঅ্যাপ নম্বর যাচাই করে কমিউনিটিতে যোগ দিন (ডেমো নম্বর: +880 1711-XXXXXX)।</p></div><div><a class="pks-btn-white wp-block-button__link wp-element-button" href="/membership/" style="display:inline-block;padding:0.75rem 1.5rem;border-radius:999px;background:#FFFFFF;color:#0B4229;font-weight:800;text-decoration:none;">নিবন্ধন ফর্মে যান →</a></div></div>')
    + btns(('যোগাযোগ ও দপ্তর', '/contact/'), ('সদস্য নামের তালিকা', '/members/')),
)

page(
    'faq',
    'সাধারণ জিজ্ঞাসা (FAQ)',
    'সদস্য নিবন্ধন ফর্ম, ফি (১,৫০০/-), ১০ দফা দাবি ও সাংগঠনিক কাঠামো নিয়ে সচরাচর জিজ্ঞাসিত প্রশ্ন।',
    'সহায়তা কেন্দ্র · FAQ',
    'notes',
    faq('কোন কোন মেইন মেনু ও পেজ রয়েছে?', 'অর্গানাইজেশন সম্পর্কে, রেজিস্ট্রেশন ডকুমেন্টস, গঠনতন্ত্র, লক্ষ্য, উদ্দেশ্য, ভবিষ্যৎ কর্মপরিকল্পনা, ফাউন্ডারস নামের তালিকা, নির্বাহী কমিটি ২০২৫–২০২৬, উপদেষ্টা কমিটি, বিভাগীয়/জেলা/সিটি কমিটি, দশ দফা দাবী, রেজিস্ট্রেশন ফর্ম, ফটো ও ভিডিও গ্যালারি, নিউজ (টিভি নিউজ, নিউজপেপার ও অনলাইন পোর্টাল), নোটিশ বোর্ড, বার্ষিক পরিকল্পনা, MOU ও সেবামূলক কাজ।', True)
    + faq('সদস্য হওয়ার ফি কত ও কীভাবে পাঠাবো?', 'ভর্তি ফি ৫০০/- ও বার্ষিক ফি ১,০০০/-সহ সর্বমোট ১,৫০০/- টাকা বিকাশ, রকেট, ব্যাংক ট্রান্সফার বা নগদে পরিশোধ করে ফর্মের ধাপ ৩-এ প্রেরকের নম্বর/Transaction ID উল্লেখ করতে হবে।')
    + faq('আমার NID, PPO ও মোবাইল নম্বর কি পাবলিকলি দেখা যাবে?', 'না। ফর্মের সকল সংবেদনশীল তথ্য শুধুমাত্র অনুমোদিত অ্যাডমিনের কাছেই সুরক্ষিত থাকবে। পাবলিক প্রোফাইলে কেবল অনুমোদিত ৮টি তথ্য (সদস্য নম্বর, নাম, জন্মতারিখ, ঠিকানা, চাকরির ধরন, দপ্তর, সদস্যপদ ও ছবি) দেখানো হয়।')
    + faq('ফর্ম জমা দেওয়ার পর সদস্য নম্বর (Member ID) কীভাবে পাবো?', 'কেন্দ্রীয় অ্যাডমিন আপনার আবেদন যাচাই ও অনুমোদন করলে সিস্টেম থেকে স্বয়ংক্রিয়ভাবে ইউনিক সদস্য নম্বর (যেমন: PKS-2026-007) তৈরি হবে এবং আপনার পাবলিক প্রোফাইল পেজ সদস্য তালিকায় যুক্ত হয়ে যাবে।'),
)

page(
    'contact',
    'যোগাযোগ (Contact)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের কেন্দ্রীয় দপ্তর ও দায়িত্বশীলদের যোগাযোগ।',
    'যোগাযোগ · CONTACT',
    'seminar-pdf',
    h('কেন্দ্রীয় নেতৃত্ব ও দপ্তর')
    + columns([
        group(p('সভাপতি', 'eyebrow') + h('লেঃ কমান্ডার এসএম মনিরুল ইসলাম (অব: বি এন)', 3) + p('কেন্দ্রীয় নেতৃত্ব ও জাতীয় নীতিনির্ধারণ।') + p('মোবাইল: 01316-XXXXXX (ডেমো)'), 'pks-ice-card'),
        group(p('সাধারণ সম্পাদক', 'eyebrow') + h('প্রকৌশলী এমএইচ রশিদ', 3) + p('কেন্দ্রীয় দপ্তর, নোটিশ ও সাধারণ যোগাযোগ।') + p('মোবাইল: 01711-XXXXXX (ডেমো)'), 'pks-ice-card'),
        group(p('সাংগঠনিক, অর্থ ও প্রচার ডেস্ক', 'eyebrow') + h('কেন্দ্রীয় সচিবালয়', 3) + p('সাংগঠনিক সম্পাদক: 01718-XXXXXX') + p('অর্থ সম্পাদক (ফর্ম/bKash): 01711-XXXXXX') + p('প্রচার ও প্রকাশনা: 01307-XXXXXX'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('হোয়াটসঅ্যাপ কমিউনিটি', '/whatsapp-community/')),
)

page(
    'privacy',
    'গোপনীয়তা নীতি (Privacy Policy · বাংলাদেশ আইন অনুযায়ী)',
    'ব্যক্তিগত তথ্য, NID, PPO/ePPO ও পেমেন্ট নথি সুরক্ষায় বাংলাদেশের আইন অনুযায়ী আমাদের অঙ্গীকার।',
    'গোপনীয়তা নীতি · BANGLADESH LAW',
    'notes',
    stat_strip([
        ('PDPA 2026', 'ব্যক্তিগত উপাত্ত সুরক্ষা আইন ও সুস্পষ্ট সম্মতি নীতি', 'is-navy'),
        ('গোপন যাচাই', 'NID, PPO, মোবাইল ও স্বাক্ষর পাবলিকে প্রদর্শিত হয় না', ''),
        ('DSS 1961', 'সমাজসেবা অধিদপ্তর নিবন্ধিত স্বচ্ছ শাসনব্যবস্থা', 'is-red'),
    ])
    + h('১. বাংলাদেশের প্রযোজ্য আইনি ভিত্তি')
    + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশ গণপ্রজাতন্ত্রী বাংলাদেশের সংবিধানের ৪৩ অনুচ্ছেদ, ব্যক্তিগত উপাত্ত সুরক্ষা আইন ২০২৬ (Personal Data Protection Act, 2026), সাইবার সুরক্ষা আইন ২০২৬, তথ্য অধিকার আইন ২০০৯ এবং স্বেচ্ছাসেবী সমাজকল্যাণ সংস্থা (নিবন্ধন ও নিয়ন্ত্রণ) অধ্যাদেশ, ১৯৬১ অনুযায়ী সদস্য ও ভিজিটরদের তথ্য সংরক্ষণ ও পরিচালনা করে।')
    + h('২. সংগৃহীত তথ্য ও গোপনীয়তা বিভাজন')
    + p('• অভ্যন্তরীণ অ্যাডমিন যাচাই (গোপন): সদস্য ফর্মে প্রদত্ত NID, PPO/ePPO নম্বর, জন্ম তারিখ, মোবাইল/হোয়াটসঅ্যাপ, ইমেইল, উত্তরাধিকারীর মোবাইল, পেমেন্ট প্রেরক নম্বর ও স্বাক্ষরের ছবি কেবল অনুমোদিত কেন্দ্রীয় দপ্তর কর্তৃক পরিচয় যাচাই ও সদস্যপদ অনুমোদনের কাজে ব্যবহৃত হয়—তৃতীয় পক্ষের কাছে বিক্রি বা প্রকাশ করা হয় না।')
    + p('• পাবলিক সদস্য তালিকা (/members/): অ্যাডমিন অ্যাপ্রুভালের পর কেবল সদস্য নম্বর, নাম, অবসরকালীন পদবি ও দপ্তর, চাকরির ধরন, জেলা এবং প্রোফাইল ছবি প্রদর্শিত হয়।')
    + h('৩. তথ্য সংশোধন ও অপসারণের অধিকার')
    + p('যেকোনো সদস্য তার প্রদত্ত তথ্য যাচাই, সংশোধন অথবা পাবলিক প্রোফাইল অপসারণের অনুরোধ জানাতে পারেন—যোগাযোগ করুন সাধারণ সম্পাদক প্রকৌশলী এমএইচ রশিদ (01711-XXXXXX) অথবা সভাপতি লেঃ কমান্ডার এসএম মনিরুল ইসলাম (01316-XXXXXX)-এর সাথে।')
    + btns(('শর্তাবলি পড়ুন', '/terms/'), ('যোগাযোগ করুন', '/contact/')),
)

page(
    'terms',
    'শর্তাবলি (Terms & Conditions · বাংলাদেশ আইন অনুযায়ী)',
    'pensionerkallyansamiti.org ওয়েবসাইট, সদস্য নিবন্ধন ফর্ম ও প্রকাশনা ব্যবহারের শর্তাবলি।',
    'শর্তাবলি · BANGLADESH LAW',
    'hall',
    h('১. গ্রহণযোগ্যতা ও সাংগঠনিক মর্যাদা')
    + p('এই ওয়েবসাইট ব্যবহারের মাধ্যমে আপনি বাংলাদেশের প্রচলিত আইন (সাইবার সুরক্ষা আইন ২০২৬, ব্যক্তিগত উপাত্ত সুরক্ষা আইন ২০২৬, চুক্তি আইন ১৮৭২ এবং সমাজসেবা অধিদপ্তর অধ্যাদেশ ১৯৬১) ও পেনশনার কল্যাণ সমিতি, বাংলাদেশের নির্ধারিত ব্যবহারবিধি মেনে চলতে সম্মত হচ্ছেন।')
    + h('২. সদস্য নিবন্ধন ও অ্যাডমিন অনুমোদন')
    + p('• অনলাইন ফর্ম জমা দেওয়ার সাথে সাথে সদস্যপদ চূড়ান্ত হয় না; জমা দেওয়া সকল তথ্য, কাগজপত্র ও ১,৫০০/- টাকা ফি কেন্দ্রীয় অ্যাডমিন দ্বারা যাচাই ও অনুমোদনের পরই সদস্য নম্বর প্রদান ও পাবলিক তালিকাভুক্তি কার্যকর হয়।')
    + p('• ভুয়া, মিথ্যা বা বিভ্রান্তিকর তথ্য প্রদান করলে আবেদন বাতিলসহ গঠতন্ত্র অনুযায়ী সদস্যপদ স্থগিত/প্রত্যাহারের অধিকার সমিতির সংরক্ষিত থাকবে।')
    + h('৩. এখতিয়ার ও বিরোধ নিষ্পত্তি')
    + p('এই শর্তাবলি গণপ্রজাতন্ত্রী বাংলাদেশের প্রচলিত আইন দ্বারা পরিচালিত হবে এবং যেকোনো আইনি বিষয়ে ঢাকার উপযুক্ত আদালতের এখতিয়ার প্রযোজ্য হবে।')
    + btns(('গোপনীয়তা নীতি', '/privacy/'), ('গঠনতন্ত্র দেখুন', '/constitution/')),
)

# ---------------------------------------------------------------------------
# 4. সংবাদ ও নোটিশ (Posts)
# ---------------------------------------------------------------------------
entries = [
    ('tree-planting-library-social-drive', 'বৃক্ষরোপণ, প্রবীণ পাঠাগার ও ডিজিটাল সাক্ষরতা কর্মসূচি সম্পন্ন', 'সবুজায়নে বৃক্ষরোপণ, পাঠাগার বই বিনিময় এবং প্রবীণদের স্মার্টফোন প্রশিক্ষণ অনুষ্ঠিত।', ['news', 'online-portal'], 'gallery-tree-planting', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশের উদ্যোগে প্রবীণ সদস্যদের অংশগ্রহণে বৃক্ষরোপণ, প্রবীণ পাঠাগার বই আদান-প্রদান এবং অনলাইন পেনশন ও মোবাইল ব্যবহারের ডিজিটাল সাক্ষরতা কর্মশালা সফলভাবে অনুষ্ঠিত হয়েছে।'),
    ('cultural-sports-fellowship-2026', 'সাংস্কৃতিক সংগীত সন্ধ্যা, ব্যাডমিন্টন ও ক্যারম ক্লাবের আনন্দ আয়োজন', 'প্রবীণ সদস্যদের মানসিক প্রশান্তিতে গান, স্মৃতিচারণ, পিঠা উৎসব ও প্রীতি ক্রীড়া প্রতিযোগিতা।', ['news', 'online-portal'], 'gallery-cultural-song', 'অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারী ও পরিবারের অংশগ্রহণে হারমোনিয়াম-গানের আসর, স্মৃতিচারণ আড্ডা, ব্যাডমিন্টন ও ইনডোর ক্যারম প্রতিযোগিতা আনন্দঘন পরিবেশে আয়োজিত হয়েছে।'),
    ('digital-pension-health-camp-2026', '৬৫+ প্রবীণদের ফ্রি স্বাস্থ্য পরীক্ষা ও ডিজিটাল পেনশন সহায়তা ক্যাম্প', 'বিনামূল্যে রক্তচাপ-ডায়াবেটিস পরীক্ষা, ওষুধ বিতরণ ও ePPO কাগজপত্র যাচাই সেবা।', ['news', 'online-portal'], 'gallery-healthcheck', 'চিকিৎসকদের তত্ত্বাবধানে প্রবীণ ও অসুস্থ পেনশনার সদস্যদের জন্য ফ্রি স্বাস্থ্য পরীক্ষা, প্রয়োজনীয় ওষুধ বিতরণ এবং পেনশন নথিপত্র সহায়তা ডেস্ক পরিচালনা করা হয়েছে।'),
    ('tv-report-national-auditorium', 'টিভি প্রতিবেদন: কেন্দ্রীয় অডিটোরিয়ামে ১০ দফা দাবি ও সংবর্ধনা অনুষ্ঠান', 'জাতীয় টেলিভিশন চ্যানেলে সম্প্রচারিত প্রবীণ মহাসমাবেশ ও ৫০% আনুতোষিক দাবির বিশেষ প্রতিবেদন।', ['news', 'tv-news'], 'gallery-auditorium', 'ঢাকা কেন্দ্রীয় অডিটোরিয়ামে অনুষ্ঠিত পেনশনার কল্যাণ সমিতি, বাংলাদেশের জাতীয় মতবিনিময় সভা, ফুলেল সংবর্ধনা এবং ১০ দফা দাবিনামা উপস্থাপনের সচিত্র টেলিভিশন প্রতিবেদন সম্প্রচারিত হয়েছে।'),
    ('tv-talkshow-pension-parity-2028', 'টেলিভিশন টক-শো: জুলাই ২০২৮ “Same Grade Same Pension” ও স্বতন্ত্র মন্ত্রণালয়', 'সামরিক ও বেসামরিক পেনশনারদের সমগ্রেড পেনশন নীতি নিয়ে বিশেষ সম্প্রচার আলোচনা।', ['news', 'tv-news'], 'gallery-roundtable', 'প্রবীণ নেতৃবৃন্দের অংশগ্রহণে পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠা, ২৭ জুন জাতীয় পেনশন দিবস এবং ২০২৮ সালের জুলাইয়ের মধ্যে Same Grade Same Pension বাস্তবায়নের যৌক্তিকতা নিয়ে টক-শো প্রচারিত হয়েছে।'),
    ('tv-briefing-medical-allowance-65', 'টেলিভিশন সংবাদ: ৬৫+ প্রবীণদের ১৫,০০০/- চিকিৎসা ভাতা ও রেশন সুবিধা দাবি', 'বয়োজ্যেষ্ঠ পেনশনারদের মানবিক মর্যাদা ও স্বাস্থ্য সুরক্ষা নিয়ে সম্প্রচারিত সংবাদ প্রতিবেদন।', ['news', 'tv-news'], 'hero-3', 'জটিল রোগের চিকিৎসা ব্যয় ও বাজার দরের সাথে সঙ্গতি রেখে ৬৫+ প্রবীণদের জন্য মাসে ১৫,০০০/- চিকিৎসা ভাতা এবং ৬০+ বয়সে দুই ইউনিট রেশন দেওয়ার দাবিতে বিশেষ টিভি প্রতিবেদন প্রকাশিত হয়েছে।'),
    ('newspaper-editorial-pension-1994', 'দৈনিক পত্রিকার প্রতিবেদন: পেনশনবিধি-১৯৯৪ পুনরায় চালু ও ৩৫০/- আনুতোষিক', 'জাতীয় দৈনিকে প্রকাশিত অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের ন্যায্য আনুতোষিক হার সংক্রান্ত প্রতিবেদন।', ['news', 'newspaper'], 'discussion', 'জাতীয় দৈনিক পত্রিকায় বাজার দরের সাথে সঙ্গতি রেখে প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হারে আনুতোষিক নির্ধারণ ও ১৯৯৪ পেনশনবিধি পুনর্বহালের বিশদ প্রতিবেদন প্রকাশিত হয়েছে।'),
    ('newspaper-press-release-min-20000', 'প্রেস বিজ্ঞপ্তি: সর্বনিম্ন মাসিক পেনশন ২০,০০০/- ও ২০ বছর পারিবারিক পেনশন', 'মুদ্রিত পত্রিকায় প্রকাশিত কেন্দ্রীয় কমিটির আনুষ্ঠানিক দাবি ও জীবনযাত্রার ব্যয় সমীক্ষা।', ['news', 'newspaper'], 'notes', 'কেন্দ্রীয় কমিটির প্রেস বিজ্ঞপ্তি অনুযায়ী ৬০+ দুই সদস্যের পরিবার পরিচালনায় সর্বনিম্ন পেনশন ২০,০০০/- টাকা নির্ধারণ এবং পারিবারিক পেনশন কমপক্ষে ২০ বছর চালুর সংবাদ জাতীয় পত্রিকায় স্থান পেয়েছে।'),
    ('gratuity-return-briefing', 'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ ও পেনশনবিধি সংশোধনের দাবি', '১০ দফা দাবির ১নং দফায় ৫০% আনুতোষিক ফেরৎ বা সমপরিমাণ বৃদ্ধি ও ১০ বছরে পেনশন পুনর্বহালের আহ্বান।', ['news', 'newspaper'], 'seminar-pdf', 'বিগত ২০১৭ ও ২০১৮ খ্রিস্টাব্দে পরিবর্তিত পেনশনবিধি সংশোধন করে ৫০% আনুতোষিক প্রাপ্তদের জমাকৃত অর্থ ৫০% ফেরৎ বা ৫০% অতিরিক্ত পেনশন বৃদ্ধি এবং ১০০% উত্তোলনকারীদের ১০ বছর পর পেনশন পুনর্বহালের জোর দাবি জানানো হয়েছে।'),
    ('same-grade-same-pension-2028', 'জুলাই ২০২৮-এর মধ্যে “Same Grade Same Pension” চালুর দাবি', 'সামরিক ও বেসামরিক সর্বক্ষেত্রে সমগ্রেড সমপেনশন নীতি এবং স্বতন্ত্র মন্ত্রণালয় প্রতিষ্ঠার যৌক্তিকতা।', ['news', 'tv-news'], 'hero-2', 'অবসরপ্রাপ্ত সকল নাগরিকের বৈষম্য নিরসনে ২০২৮ সালের জুলাই মাসের মধ্যে সামরিক ও বেসামরিক সর্বক্ষেত্রে “Same Grade Same Pension” নীতি কার্যকর করা এবং পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠা অপরিহার্য।'),
    ('senior-medical-support-drive', '৬৫+ বয়সের পেনশনারদের চিকিৎসা ভাতা ১৫,০০০/- করার দাবি', 'জটিল রোগের প্রিমিয়াম ভাতা ও মৃত্যুজনিত দাফন সহায়তা পরিশোধে সমিতির অবস্থান।', ['news', 'online-portal'], 'gallery-medicine', 'বার্ধক্যজনিত জটিল রোগের চিকিৎসা ব্যয় বিবেচনায় ৬৫ বছরের অধিক বয়সী সকল পেনশনারের জন্য মাসে সর্বনিম্ন ১৫,০০০/- টাকা চিকিৎসা ভাতা ও দাফন সহায়তা নির্ধারণের দাবি জানানো হয়েছে।'),
    ('notice-registration-open', 'বিজ্ঞপ্তি: ৪-ধাপের অনলাইন সদস্য নিবন্ধন ফর্ম চালু', 'দেশের সকল জেলার অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের জন্য অনলাইন সদস্য ফর্ম ও ফি কাঠামো প্রকাশিত।', 'notices', 'meeting', 'নতুন সদস্য নিবন্ধনের জন্য ৫০০/- ভর্তি ফি ও ১,০০০/- বার্ষিক ফিসহ মোট ১,৫০০/- টাকা ও প্রয়োজনীয় তথ্যসহ ওয়েবসাইটের রেজিস্ট্রেশন ফর্ম পূরণের আহ্বান জানানো হচ্ছে।'),
    ('notice-june-27-pension-day', 'বিজ্ঞপ্তি: প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” পালন', '৬৪ জেলা ও সিটি কর্পোরেশন কমিটির প্রস্তুতি ও আলোচনা সভার নির্দেশনা।', 'notices', 'hero-1', 'প্রতি বছর ২৭ জুন জাতীয় পেনশন দিবস পালনের লক্ষ্যে সকল বিভাগীয়, জেলা ও সিটি কর্পোরেশন কমিটিকে সেমিনার ও গণসংযোগ জোরদার করার অনুরোধ করা হচ্ছে।'),
    ('notice-annual-resolutions', 'বিজ্ঞপ্তি: ২০২৫–২০২৬ নির্বাহী কমিটি ও বার্ষিক পরিকল্পনা', 'কেন্দ্রীয় ও উপদেষ্টা কমিটির সমন্বয় এবং বার্ষিক রেজুলুশন স্লট হালনাগাদ প্রসঙ্গে।', 'notices', 'notes', 'নির্বাহী কমিটি ২০২৫–২০২৬ এবং সকল শাখাকে বার্ষিক পরিকল্পনা ও রেজুলুশন আর্কাইভের জন্য নিজ নিজ প্রস্তাবনা কেন্দ্রীয় দপ্তরে পাঠানোর অনুরোধ করা হলো।'),
]

for slug, title, summary, category, image, body in entries:
    cats = category if isinstance(category, (list, tuple)) else [category]
    if 'tv-news' in cats:
        cat_label = 'টিভি নিউজ · TV NEWS'
    elif 'newspaper' in cats:
        cat_label = 'নিউজপেপার · PRINT PRESS'
    elif 'online-portal' in cats:
        cat_label = 'অনলাইন পোর্টাল · ONLINE PORTAL'
    elif 'news' in cats:
        cat_label = 'সাংগঠনিক সংবাদ · NEWS'
    else:
        cat_label = 'অফিসিয়াল নোটিশ · NOTICE'
    content = (
        p(cat_label, 'eyebrow')
        + p(esc(body))
        + btns(('দশ দফা দাবী দেখুন', '/our-advocacy/'), ('মূল লিফলেট (PDF)', '/leaflet/'), ('রেজিস্ট্রেশন ফর্ম', '/membership/'))
    )
    add(slug, title, summary, content, 'post', category, image)

# ---------------------------------------------------------------------------
# 5. নির্বাহী কমিটি ২০২৫–২০২৬ প্রোফাইল (কমিটি কার্ড ও প্রোফাইল পেজ)
# ---------------------------------------------------------------------------
profiles = [
    ('president', 'সভাপতি — লেঃ কমান্ডার এসএম মনিরুল ইসলাম (অব: বি এন)', 'কেন্দ্রীয় নীতিনির্ধারণ, নির্বাহী পরিষদের সভাপতিত্ব ও জাতীয় প্রতিনিধিত্ব। মোবাইল: 01316-XXXXXX', 'member-m1', '01316-XXXXXX'),
    ('general-secretary', 'সাধারণ সম্পাদক — প্রকৌশলী এমএইচ রশিদ', 'কেন্দ্রীয় দপ্তর পরিচালনা, পরিপত্র ও সদস্য যোগাযোগ সমন্বয়। মোবাইল: 01711-XXXXXX', 'member-m2', '01711-XXXXXX'),
    ('organising-secretary', 'সাংগঠনিক সম্পাদক', '৬৪ জেলা, বিভাগীয় ও সিটি কর্পোরেশন কমিটি সমন্বয় ও সদস্য সংগ্রহ। মোবাইল: 01718-XXXXXX', 'member-m3', '01718-XXXXXX'),
    ('finance-secretary', 'অর্থ সম্পাদক', 'সদস্য ফি হিসাব, বাজেট স্বচ্ছতা ও কল্যাণ তহবিল তত্ত্বাবধান। মোবাইল: 01711-XXXXXX', 'member-m4', '01711-XXXXXX'),
    ('publicity-secretary', 'প্রচার ও প্রকাশনা সম্পাদক', 'লিফলেট, ওয়েবসাইট বিজ্ঞপ্তি ও গণমাধ্যম যোগাযোগ। মোবাইল: 01307-XXXXXX', 'member-f2', '01307-XXXXXX'),
    ('senior-welfare-coordinator', 'প্রবীণ ও পারিবারিক কল্যাণ সমন্বয়ক', '৬৫+ প্রবীণ সদস্যদের স্বাস্থ্যসেবা ও পারিবারিক পেনশন পরামর্শ ডেস্ক।', 'member-f1', 'কেন্দ্রীয় দপ্তর ডেস্ক'),
]

for cidx, (slug, title, summary, image, phone) in enumerate(profiles, start=1):
    role_short = title.split(' — ')[0]
    content = (
        stat_strip([
            (f'EC-{cidx:02d}', 'কমিটি ক্রমিক', 'is-navy'),
            (role_short, 'নির্বাহী পদবি', ''),
            ('কেন্দ্রীয় দপ্তর, ঢাকা', 'কার্যক্ষেত্র', 'is-red'),
        ])
        + group(
            p('নির্বাহী কমিটি ২০২৫–২০২৬ · EXECUTIVE PORTFOLIO', 'eyebrow')
            + h('দায়িত্ব ও দাপ্তরিক পরিচিতি')
            + block('list', f'<ul class="wp-block-list"><li><strong>পদবি ও নাম:</strong> {esc(title)}</li><li><strong>দায়িত্বের পরিধি:</strong> {esc(summary)}</li><li><strong>যোগাযোগ (ডেমো):</strong> {esc(phone)}</li><li><strong>পরিষদ মেয়াদ:</strong> ২০২৫–২০২৬ (কেন্দ্রীয় নির্বাহী কমিটি)</li></ul>'),
            'pks-ice-card',
        )
        + btns(('নির্বাহী কমিটি তালিকা', '/committee/'), ('যোগাযোগ', '/contact/'))
    )
    add(
        slug,
        title,
        summary,
        content,
        'pks_profile',
        image=image,
        member_group='committee',
        meta={
            '_pks_member_no': f'EC-{cidx:02d}',
            '_pks_member_name_bn': title,
            '_pks_member_present_addr': 'কেন্দ্রীয় দপ্তর, ঢাকা',
            '_pks_member_district': 'ঢাকা',
            '_pks_member_division': 'ঢাকা',
            '_pks_member_employer': summary.split('।')[0],
            '_pks_member_service_type': 'কেন্দ্রীয় পরিষদ',
            '_pks_member_tier': role_short,
        },
    )

# ---------------------------------------------------------------------------
# 5b. প্রতিষ্ঠাতা (Founders — ১০টি স্বতন্ত্র প্রোফাইল পেজ ও ৪ স্তর) ও উপদেষ্টা পরিষদ (৪টি স্বতন্ত্র পেজ)
# ---------------------------------------------------------------------------
founder_profiles = [
    ('founder-president', 'লেঃ কমান্ডার এসএম মনিরুল ইসলাম (অব: বি এন)', 'প্রতিষ্ঠাতা ও কেন্দ্রীয় সভাপতি · বাংলাদেশ নৌবাহিনী (অবসরপ্রাপ্ত)', 'member-m1', 'FN-01', '1', 'প্রতিষ্ঠাতা ও কেন্দ্রীয় সভাপতি', 'বাংলাদেশ নৌবাহিনী (অবসরপ্রাপ্ত)', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল উদ্যোক্তা, কেন্দ্রীয় নীতিনির্ধারণ এবং ১০ দফা ন্যায্য দাবি আন্দোলনের প্রধান সমন্বয়ক।', 'Military'),
    ('founder-general-secretary', 'প্রকৌশলী এমএইচ রশিদ', 'প্রতিষ্ঠাতা ও সাধারণ সম্পাদক · অবসরপ্রাপ্ত প্রকৌশলী', 'member-m2', 'FN-02', '2', 'প্রতিষ্ঠাতা ও সাধারণ সম্পাদক', 'অবসরপ্রাপ্ত প্রকৌশলী (সরকারি ও স্বায়ত্তশাসিত)', 'কেন্দ্রীয় দপ্তর পরিচালনা, গঠনতন্ত্র প্রণয়ন ও সারাদেশের সদস্য নিবন্ধন সমন্বয়।', 'Civilian'),
    ('founder-co-founder', 'ব্রিগেডিয়ার জেনারেল (অব:) ও জ্যেষ্ঠ প্রতিনিধি (স্লট)', 'সহ-প্রতিষ্ঠাতা ও নীতি সমন্বয়ক · বাংলাদেশ সশস্ত্র বাহিনী ও বেসামরিক প্রশাসন', 'member-m3', 'FN-03', '2', 'সহ-প্রতিষ্ঠাতা ও নীতি সমন্বয়ক', 'বাংলাদেশ সশস্ত্র বাহিনী ও বেসামরিক প্রশাসন', 'সামরিক-বেসামরিক পেনশনার ঐক্য এবং “Same Grade Same Pension ২০২৮” নীতি সমন্বয়।', 'Military'),
    ('founder-finance-advisor', 'সাবেক মহাপরিচালক ও হিসাব কর্মকর্তা (স্লট)', 'প্রতিষ্ঠাতা অর্থ ও নিরীক্ষা উপদেষ্টা · মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয়', 'member-m4', 'FN-04', '3', 'অর্থ ও নিরীক্ষা উপদেষ্টা', 'মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয় (অব.)', 'বাজেট স্বচ্ছতা, আনুতোষিক হিসাব ও পেনশনবিধি-১৯৯৪ বিশ্লেষণ।', 'Civilian'),
    ('founder-organising-coordinator', 'সাবেক প্রধান প্রকৌশলী ও জেলা প্রতিনিধি (স্লট)', 'প্রতিষ্ঠাতা সাংগঠনিক সমন্বয়ক · স্থানীয় সরকার প্রকৌশল ও পূর্ত বিভাগ', 'member-m3', 'FN-05', '3', 'সাংগঠনিক সমন্বয়ক', 'স্থানীয় সরকার প্রকৌশল ও পূর্ত বিভাগ (অব.)', '৮টি বিভাগ ও ৬৪ জেলায় শাখা বিস্তার এবং জাতীয় সম্মেলন ব্যবস্থাপনা।', 'Civilian'),
    ('founder-welfare-coordinator', 'অবসরপ্রাপ্ত জ্যেষ্ঠ শিক্ষা ও প্রশাসন প্রতিনিধি (স্লট)', 'প্রতিষ্ঠাতা প্রবীণ ও নারী কল্যাণ সমন্বয়ক · মাধ্যমিক ও উচ্চশিক্ষা অধিদপ্তর', 'member-f1', 'FN-06', '3', 'প্রবীণ ও নারী কল্যাণ', 'মাধ্যমিক ও উচ্চশিক্ষা অধিদপ্তর (অব.)', 'প্রবীণ নারী সদস্য, ফ্রি হেলথ ক্যাম্প এবং পারিবারিক পেনশন সুরক্ষা।', 'Civilian'),
    ('founder-health-member', 'সাবেক সিভিল সার্জন ও মেডিকেল প্রতিনিধি (স্লট)', 'প্রতিষ্ঠাতা সদস্য · স্বাস্থ্য ও চিকিৎসা সমন্বয়', 'member-m2', 'FN-07', '4', 'স্বাস্থ্য ও চিকিৎসা সমন্বয়', 'স্বাস্থ্য অধিদপ্তর (অবসরপ্রাপ্ত)', '৬৫+ চিকিৎসা ভাতা ১৫,০০০/- দাবি ও হাসপাতাল সমঝোতা স্মারক (MOU) সহায়তা।', 'Civilian'),
    ('founder-family-pension-member', 'অবসরপ্রাপ্ত রেলওয়ে ও সমাজকল্যাণ প্রতিনিধি (স্লট)', 'প্রতিষ্ঠাতা সদস্য · পারিবারিক পেনশন ও ওয়ারিশ ডেস্ক', 'member-f2', 'FN-08', '4', 'পারিবারিক পেনশন ডেস্ক', 'বাংলাদেশ রেলওয়ে / পারিবারিক পেনশন শাখা', '২০ বছরের পারিবারিক পেনশন নিশ্চয়তা ও ৩ প্রজন্ম পেনশন সহায়তা কার্যক্রম।', 'Civilian'),
    ('founder-regional-member', 'অবসরপ্রাপ্ত ডাক ও সমবায় কর্মকর্তা প্রতিনিধি (স্লট)', 'প্রতিষ্ঠাতা সদস্য · আঞ্চলিক ও জেলা শাখা বিস্তার', 'member-f3', 'FN-09', '4', 'আঞ্চলিক ও জেলা সমন্বয়', 'বাংলাদেশ ডাক ও সমবায় অধিদপ্তর (অব.)', 'মফস্বল ও জেলা পর্যায়ে প্রবীণ পেনশনারদের সংগঠিত ও তালিকাভুক্তকরণ।', 'Civilian'),
    ('founder-member-slot', 'আঞ্চলিক / বিভাগীয় প্রতিষ্ঠাতা সদস্য (নতুন স্লট)', 'প্রতিষ্ঠাতা সদস্য · সরকারি ও স্বায়ত্তশাসিত প্রতিষ্ঠান', 'member-m3', 'FN-10', '4', 'নতুন প্রতিষ্ঠাতা সদস্য', 'সরকারি ও স্বায়ত্তশাসিত প্রতিষ্ঠান (অব.)', 'WordPress ড্যাশবোর্ড থেকে এখানে সহজেই এক বা একাধিক প্রতিষ্ঠাতা সদস্য যুক্ত ও সম্পাদনা করা যাবে।', 'Civilian'),
]

for f_slug, f_name, f_summary, f_img, f_no, f_tier, f_role, f_dept, f_bio, f_srv in founder_profiles:
    f_content = (
        stat_strip([
            (f_no, 'প্রতিষ্ঠাতা ক্রমিক', 'is-navy'),
            (f_role, 'প্রতিষ্ঠাতা পদমর্যাদা', 'is-red' if f_tier == '1' else ''),
            ('স্তর ০' + f_tier, 'সাংগঠনিক স্তর', ''),
        ])
        + group(
            p('প্রতিষ্ঠাতা সদস্য পরিচিতি · FOUNDING PORTFOLIO', 'eyebrow')
            + h('প্রতিষ্ঠাতার জীবনবৃত্তান্ত ও সাংগঠনিক অবদান')
            + p(esc(f_bio))
            + block('list', f'<ul class="wp-block-list"><li><strong>প্রতিষ্ঠাতা ক্রমিক:</strong> {esc(f_no)}</li><li><strong>নাম / পদ:</strong> {esc(f_name)}</li><li><strong>সাংগঠনিক ভূমিকা:</strong> {esc(f_role)}</li><li><strong>সাবেক কর্মক্ষেত্র:</strong> {esc(f_dept)}</li><li><strong>অবস্থান ও কার্যক্ষেত্র:</strong> কেন্দ্রীয় সচিবালয়, ঢাকা ও দেশব্যাপী সমন্বয়</li></ul>'),
            'pks-ice-card',
        )
        + btns(('← ফাউন্ডারস তালিকায় ফিরুন', '/founders/'), ('নির্বাহী কমিটি ২০২৫–২৬', '/committee/'), ('যোগাযোগ', '/contact/'))
    )
    add(
        f_slug,
        f_name,
        f_summary,
        f_content,
        'pks_profile',
        image=f_img,
        member_group='founder',
        meta={
            '_pks_member_no': f_no,
            '_pks_member_name_bn': f_name,
            '_pks_member_present_addr': f_dept,
            '_pks_member_district': 'ঢাকা',
            '_pks_member_division': 'ঢাকা',
            '_pks_member_employer': f_bio,
            '_pks_member_service_type': f_srv,
            '_pks_member_tier': f_role,
            '_pks_founder_tier': f_tier,
        },
    )

advisor_profiles = [
    ('advisor-chief', 'প্রধান উপদেষ্টা (প্রাক্তন সচিব / বিচারপতি স্লট)', 'বাংলাদেশ সিভিল সার্ভিস / বিচার বিভাগ (অবসরপ্রাপ্ত) · পেনশনবিধি-১৯৯৪ ও রাষ্ট্রীয় নীতিনির্ধারণ', 'member-m1', 'AD-01', 'প্রধান উপদেষ্টা', 'বাংলাদেশ সিভিল সার্ভিস / বিচার বিভাগ (অব.)', 'পেনশনবিধি-১৯৯৪ পুনর্বহাল, রাষ্ট্রীয় নীতিনির্ধারণ ও স্বতন্ত্র পেনশনার মন্ত্রণালয় প্রতিষ্ঠার আইনি ও প্রশাসনিক পরামর্শ।', 'Civilian'),
    ('advisor-defence', 'প্রতিরক্ষা ও সামরিক পেনশন উপদেষ্টা', 'বাংলাদেশ সশস্ত্র বাহিনী (অবসরপ্রাপ্ত জ্যেষ্ঠ কর্মকর্তা) · Same Grade Same Pension সমন্বয়', 'member-m3', 'AD-02', 'প্রতিরক্ষা ও সামরিক উপদেষ্টা', 'বাংলাদেশ সশস্ত্র বাহিনী (অবসরপ্রাপ্ত)', 'সর্বক্ষেত্রে (সামরিক ও বেসামরিক) Same Grade Same Pension ২০২৮ বাস্তবায়ন এবং আন্তঃবাহিনী পেনশনারদের অধিকার সমন্বয়।', 'Military'),
    ('advisor-health', 'স্বাস্থ্য ও প্রবীণ কল্যাণ উপদেষ্টা', 'সাবেক অধ্যাপক / মেডিসিন ও কার্ডিওলজি বিশেষজ্ঞ · ৬৫+ চিকিৎসা ভাতা ১৫,০০০/- ও হেলথ ক্যাম্প', 'member-f1', 'AD-03', 'স্বাস্থ্য ও কল্যাণ উপদেষ্টা', 'সরকারি মেডিকেল কলেজ ও হাসপাতাল (অব.)', '৬৫+ বয়সের প্রবীণ পেনশনারদের মাসিক ১৫,০০০/- চিকিৎসা ভাতা দাবি, ফ্রি হেলথ ক্যাম্প এবং হাসপাতাল MOU তত্ত্বাবধান।', 'Civilian'),
    ('advisor-legal', 'আইন, নিরীক্ষা ও পারিবারিক পেনশন উপদেষ্টা', 'সিনিয়র অ্যাডভোকেট / অডিট ও অ্যাকাউন্টস বিভাগ · ২০ বছরের পারিবারিক পেনশন ও ৩ প্রজন্ম সুরক্ষা', 'member-m4', 'AD-04', 'আইন ও নিরীক্ষা উপদেষ্টা', 'মহাহিসাব নিরীক্ষক কার্যালয় ও সুপ্রিম কোর্ট (অব.)', '২০ বছরের পারিবারিক পেনশন, বিশেষ চাহিদাসম্পন্ন সন্তানের ৩ প্রজন্ম পেনশন ও ePPO/অডিট সংক্রান্ত জটিলতা নিরসনে পরামর্শ।', 'Civilian'),
]

for a_slug, a_name, a_summary, a_img, a_no, a_role, a_dept, a_bio, a_srv in advisor_profiles:
    a_content = (
        stat_strip([
            (a_no, 'উপদেষ্টা ক্রমিক', 'is-navy'),
            (a_role, 'উপদেষ্টা ক্ষেত্র', 'is-red' if a_no == 'AD-01' else ''),
            ('উপদেষ্টা পর্ষদ', 'কেন্দ্রীয় পরামর্শক পরিষদ', ''),
        ])
        + group(
            p('উপদেষ্টা পরিষদ পরিচিতি · ADVISORY PORTFOLIO', 'eyebrow')
            + h('অভিজ্ঞতা ও পরামর্শ ক্ষেত্র')
            + p(esc(a_bio))
            + block('list', f'<ul class="wp-block-list"><li><strong>উপদেষ্টা ক্রমিক:</strong> {esc(a_no)}</li><li><strong>নাম / পদবি:</strong> {esc(a_name)}</li><li><strong>পরামর্শ ক্ষেত্র:</strong> {esc(a_role)}</li><li><strong>সাবেক কর্মক্ষেত্র:</strong> {esc(a_dept)}</li></ul>'),
            'pks-ice-card',
        )
        + btns(('← উপদেষ্টা কমিটিতে ফিরুন', '/advisory-committee/'), ('নির্বাহী কমিটি', '/committee/'), ('ফাউন্ডারস তালিকা', '/founders/'))
    )
    add(
        a_slug,
        a_name,
        a_summary,
        a_content,
        'pks_profile',
        image=a_img,
        member_group='advisory',
        meta={
            '_pks_member_no': a_no,
            '_pks_member_name_bn': a_name,
            '_pks_member_present_addr': a_dept,
            '_pks_member_district': 'ঢাকা',
            '_pks_member_division': 'ঢাকা',
            '_pks_member_employer': a_bio,
            '_pks_member_service_type': a_srv,
            '_pks_member_tier': a_role,
        },
    )

# ---------------------------------------------------------------------------
# 6. অনুমোদিত সাধারণ ও আজীবন সদস্য প্রোফাইল (জেলা ও বিভাগভিত্তিক ২৪ জন ডেমো সদস্য)
# ---------------------------------------------------------------------------
demo_members = [
    ('member-mahbubur-rahman', 'Engr. Md. Mahbubur Rahman', 'আজীবন সদস্য · মিরপুর-১০, ঢাকা · স্থানীয় সরকার প্রকৌশল অধিদপ্তর (LGED)', 'member-m1', 'PKS-2026-001', 'প্রকৌশলী মোঃ মাহবুবুর রহমান', '1958-03-14', 'বাড়ি ১২, রোড ৪, মিরপুর-১০, ঢাকা', 'ঢাকা', 'ঢাকা', 'স্থানীয় সরকার প্রকৌশল অধিদপ্তর (LGED)', 'Civilian', 'আজীবন সদস্য (Life Member)'),
    ('member-shamsun-nahar', 'Mrs. Shamsun Nahar Begum', 'আজীবন সদস্য · খুলশী, চট্টগ্রাম · মাধ্যমিক ও উচ্চশিক্ষা অধিদপ্তর', 'member-f1', 'PKS-2026-002', 'মিসেস শামসুন নাহার বেগম', '1960-08-22', 'জাকির হোসেন রোড, খুলশী, চট্টগ্রাম', 'চট্টগ্রাম', 'চট্টগ্রাম', 'মাধ্যমিক ও উচ্চশিক্ষা অধিদপ্তর', 'Civilian', 'আজীবন সদস্য (Life Member)'),
    ('member-dr-anwar-hossain', 'Dr. A.K.M. Anwar Hossain', 'সাধারণ সদস্য · উপশহর, রাজশাহী · স্বাস্থ্য অধিদপ্তর', 'member-m2', 'PKS-2026-003', 'ডাঃ এ.কে.এম. আনোয়ার হোসেন', '1959-11-05', 'সেক্টর ২, উপশহর, রাজশাহী', 'রাজশাহী', 'রাজশাহী', 'স্বাস্থ্য অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-firoza-khatun', 'Mrs. Firoza Khatun', 'সাধারণ সদস্য · খালিশপুর, খুলনা · বাংলাদেশ রেলওয়ে', 'member-f2', 'PKS-2026-004', 'মিসেস ফিরোজা খাতুন', '1963-01-19', 'হাউজিং এস্টেট, খালিশপুর, খুলনা', 'খুলনা', 'খুলনা', 'বাংলাদেশ রেলওয়ে (পারিবারিক পেনশন)', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-nurul-islam', 'Md. Nurul Islam Chowdhury', 'আজীবন সদস্য · জিন্দাবাজার, সিলেট · মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয়', 'member-m4', 'PKS-2026-005', 'মোঃ নুরুল ইসলাম চৌধুরী', '1957-06-30', 'পূর্ব জিন্দাবাজার, সিলেট', 'সিলেট', 'সিলেট', 'মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয়', 'Civilian', 'আজীবন সদস্য (Life Member)'),
    ('member-rehana-akter', 'Mrs. Rehana Akter Banu', 'আজীবন সদস্য · বাংলাবাজার, বরিশাল · কৃষি সম্প্রসারণ অধিদপ্তর', 'member-f3', 'PKS-2026-006', 'মিসেস রেহানা আক্তার বানু', '1961-09-10', 'কলেজ রোড, বাংলাবাজার, বরিশাল', 'বরিশাল', 'বরিশাল', 'কৃষি সম্প্রসারণ অধিদপ্তর', 'Civilian', 'আজীবন সদস্য (Life Member)'),
    ('member-abdul-majid-dhaka', 'Md. Abdul Majid Talukder', 'সাধারণ সদস্য · উত্তরা সেক্টর-১১, ঢাকা · বাংলাদেশ ডাক বিভাগ', 'member-m3', 'PKS-2026-007', 'মোঃ আব্দুল মজিদ তালুকদার', '1960-04-18', 'সেক্টর-১১, উত্তরা, ঢাকা', 'ঢাকা', 'ঢাকা', 'বাংলাদেশ ডাক বিভাগ', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-salma-begum-gazipur', 'Mrs. Salma Begum', 'সাধারণ সদস্য · জয়দেবপুর, গাজীপুর · প্রাথমিক শিক্ষা অধিদপ্তর', 'member-f1', 'PKS-2026-008', 'মিসেস সালমা বেগম', '1962-07-12', 'চান্দনা চৌরাস্তা, জয়দেবপুর, গাজীপুর', 'গাজীপুর', 'ঢাকা', 'প্রাথমিক শিক্ষা অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-rafiqul-islam-tangail', 'Sgt. (Retd.) Md. Rafiqul Islam', 'সাধারণ সদস্য · আকুরটাকুর পাড়া, টাঙ্গাইল · বাংলাদেশ বিমান বাহিনী (অব.)', 'member-m2', 'PKS-2026-009', 'সার্জেন্ট (অব.) মোঃ রফিকুল ইসলাম', '1961-02-25', 'আকুরটাকুর পাড়া, টাঙ্গাইল সদর', 'টাঙ্গাইল', 'ঢাকা', 'বাংলাদেশ বিমান বাহিনী (অবসরপ্রাপ্ত)', 'Military', 'সাধারণ সদস্য (General Member)'),
    ('member-mosharraf-narayanganj', 'Md. Mosharraf Hossain', 'সাধারণ সদস্য · চাষাঢ়া, নারায়ণগঞ্জ · সড়ক ও জনপথ অধিদপ্তর', 'member-m1', 'PKS-2026-010', 'মোঃ মোশাররফ হোসেন', '1959-10-08', 'বিবি রোড, চাষাঢ়া, নারায়ণগঞ্জ', 'নারায়ণগঞ্জ', 'ঢাকা', 'সড়ক ও জনপথ অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-hosne-ara-cumilla', 'Mrs. Hosne Ara Begum', 'সাধারণ সদস্য · কান্দিরপাড়, কুমিল্লা · সরকারি কলেজ শিক্ষা ক্যাডার', 'member-f2', 'PKS-2026-011', 'অধ্যাপক হোসনে আরা বেগম', '1958-12-03', 'ধর্মসাগর উত্তরপাড়, কান্দিরপাড়, কুমিল্লা', 'কুমিল্লা', 'চট্টগ্রাম', 'মাধ্যমিক ও উচ্চশিক্ষা অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-zakir-cumilla', 'WO (Retd.) Md. Zakir Hossain Bhuiyan', 'সাধারণ সদস্য · রেসকোর্স, কুমিল্লা · বাংলাদেশ সেনাবাহিনী (অব.)', 'member-m4', 'PKS-2026-012', 'ওয়ারেন্ট অফিসার (অব.) মোঃ জাকির হোসেন ভূঁইয়া', '1963-05-21', 'পুলিশ লাইন সংলগ্ন, রেসকোর্স, কুমিল্লা', 'কুমিল্লা', 'চট্টগ্রাম', 'বাংলাদেশ সেনাবাহিনী (অবসরপ্রাপ্ত)', 'Military', 'সাধারণ সদস্য (General Member)'),
    ('member-delwar-noakhali', 'Md. Delwar Hossain Patwary', 'সাধারণ সদস্য · মাইজদী কোর্ট, নোয়াখালী · বাংলাদেশ পানি উন্নয়ন বোর্ড', 'member-m3', 'PKS-2026-013', 'মোঃ দেলোয়ার হোসেন পাটোয়ারী', '1960-06-14', 'হাউজিং রোড, মাইজদী কোর্ট, নোয়াখালী', 'নোয়াখালী', 'চট্টগ্রাম', 'বাংলাদেশ পানি উন্নয়ন বোর্ড', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-nasreen-chattogram', 'Mrs. Nasreen Sultana', 'সাধারণ সদস্য · আগ্রাবাদ, চট্টগ্রাম · হিসাবরক্ষণ ও কোষাগার অফিস', 'member-f3', 'PKS-2026-014', 'মিসেস নাসরিন সুলতানা', '1961-11-28', 'সিডিএ আবাসিক এলাকা, আগ্রাবাদ, চট্টগ্রাম', 'চট্টগ্রাম', 'চট্টগ্রাম', 'বাংলাদেশ বেসামরিক হিসাব ও কোষাগার', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-lutfor-bogura', 'Md. Lutfor Rahman', 'সাধারণ সদস্য · সাতমাথা, বগুড়া · সমাজসেবা অধিদপ্তর', 'member-m1', 'PKS-2026-015', 'মোঃ লুৎফর রহমান', '1959-04-09', 'শেরপুর রোড, সাতমাথা, বগুড়া', 'বগুড়া', 'রাজশাহী', 'সমাজসেবা অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-shafiqul-pabna', 'Md. Shafiqul Alam', 'সাধারণ সদস্য · কাচারীপাড়া, পাবনা · ভূমি প্রশাসন ও জরিপ বিভাগ', 'member-m2', 'PKS-2026-016', 'মোঃ শফিকুল আলম', '1960-09-17', 'আব্দুল হামিদ রোড, পাবনা সদর', 'পাবনা', 'রাজশাহী', 'ভূমি রেকর্ড ও জরিপ অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-harun-jashore', 'CPO (Retd.) Md. Harun-or-Rashid', 'সাধারণ সদস্য · আরএন রোড, যশোর · বাংলাদেশ নৌবাহিনী (অব.)', 'member-m4', 'PKS-2026-017', 'সিপিও (অব.) মোঃ হারুন-অর-রশিদ', '1962-03-07', 'ঘোপ নওয়াপাড়া রোড, যশোর', 'যশোর', 'খুলনা', 'বাংলাদেশ নৌবাহিনী (অবসরপ্রাপ্ত)', 'Military', 'সাধারণ সদস্য (General Member)'),
    ('member-aminul-rangpur', 'Md. Aminul Haque', 'সাধারণ সদস্য · ধাপ এলাকা, রংপুর · সমবায় অধিদপ্তর', 'member-m3', 'PKS-2026-018', 'মোঃ আমিনুল হক', '1958-08-29', 'জেল রোড, ধাপ, রংপুর', 'রংপুর', 'রংপুর', 'সমবায় অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-khairul-dinajpur', 'Md. Khairul Anam', 'সাধারণ সদস্য · বালুবাড়ি, দিনাজপুর · খাদ্য অধিদপ্তর', 'member-m1', 'PKS-2026-019', 'মোঃ খায়রুল আনাম', '1961-01-11', 'মুন্সিপাড়া, বালুবাড়ি, দিনাজপুর', 'দিনাজপুর', 'রংপুর', 'খাদ্য অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-monowara-mymensingh', 'Mrs. Monowara Begum', 'সাধারণ সদস্য · চরপাড়া, ময়মনসিংহ · নার্সিং ও মিডওয়াইফারি অধিদপ্তর', 'member-f1', 'PKS-2026-020', 'মিসেস মনোয়ারা বেগম', '1962-10-15', 'গাঙ্গিনারপাড়, চরপাড়া, ময়মনসিংহ', 'ময়মনসিংহ', 'ময়মনসিংহ', 'নার্সিং ও মিডওয়াইফারি অধিদপ্তর', 'Civilian', 'সাধারণ সদস্য (General Member)'),
    ('member-tahmina-dhaka', 'Begum Tahmina Akhter', 'আজীবন সদস্য · ধানমন্ডি-৭, ঢাকা · জাতীয় রাজস্ব বোর্ড (অব.)', 'member-f2', 'PKS-2026-021', 'বেগম তাহমিনা আক্তার', '1957-07-04', 'রোড-৭/এ, ধানমন্ডি, ঢাকা', 'ঢাকা', 'ঢাকা', 'জাতীয় রাজস্ব বোর্ড (অবসরপ্রাপ্ত)', 'Civilian', 'আজীবন সদস্য (Life Member)'),
    ('member-mustafiz-coxsbazar', 'Lt. Col. (Retd.) A.S.M. Mustafiz', 'আজীবন সদস্য · কলাতলী রোড, কক্সবাজার · বাংলাদেশ সেনাবাহিনী (অব.)', 'member-m2', 'PKS-2026-022', 'লেঃ কর্নেল (অব.) এ.এস.এম. মুস্তাফিজ', '1956-12-20', 'হোটেল-মোটেল জোন সংলগ্ন, কক্সবাজার', 'কক্সবাজার', 'চট্টগ্রাম', 'বাংলাদেশ সেনাবাহিনী (অবসরপ্রাপ্ত)', 'Military', 'আজীবন সদস্য (Life Member)'),
    ('member-azizul-kushtia', 'Md. Azizul Islam', 'আজীবন সদস্য · মজমপুর, কুষ্টিয়া · গণপূর্ত অধিদপ্তর', 'member-m3', 'PKS-2026-023', 'মোঃ আজিজুল ইসলাম', '1958-05-16', 'এনএস রোড, মজমপুর, কুষ্টিয়া', 'কুষ্টিয়া', 'খুলনা', 'গণপূর্ত অধিদপ্তর (PWD)', 'Civilian', 'আজীবন সদস্য (Life Member)'),
    ('member-shamim-sylhet', 'Sqn. Ldr. (Retd.) Kazi Shamim', 'আজীবন সদস্য · উপশহর বি-ব্লক, সিলেট · বাংলাদেশ বিমান বাহিনী (অব.)', 'member-m4', 'PKS-2026-024', 'স্কোয়াড্রন লিডার (অব.) কাজী শামীম', '1959-02-02', 'ব্লক-বি, শাহজালাল উপশহর, সিলেট', 'সিলেট', 'সিলেট', 'বাংলাদেশ বিমান বাহিনী (অবসরপ্রাপ্ত)', 'Military', 'আজীবন সদস্য (Life Member)'),
]

for slug, title, summary, image, mno, name_bn, dob, present_addr, district, division, employer, srv, tier in demo_members:
    m_content = (
        stat_strip([
            (mno, 'সদস্যপদ নম্বর', 'is-navy'),
            (district + ' (' + division + ')', 'জেলা ও বিভাগ', ''),
            (tier.split(' (')[0], 'সদস্যপদ', 'is-red'),
        ])
        + group(
            p('অনুমোদিত সদস্য পরিচিতি · VERIFIED MEMBER PROFILE', 'eyebrow')
            + h('সদস্য পরিচিতি ও পাবলিক তথ্য')
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্যপদ নম্বর (Member ID):</strong> {esc(mno)}</li><li><strong>সদস্যের নাম (বাংলা):</strong> {esc(name_bn)}</li><li><strong>Full Name (English):</strong> {esc(title)}</li><li><strong>জন্মতারিখ (Date of Birth):</strong> {esc(dob)}</li><li><strong>বর্তমান ঠিকানা ও জেলা:</strong> {esc(present_addr)} ({esc(district)} জেলা · {esc(division)} বিভাগ)</li><li><strong>চাকরির ধরন (Type of Service):</strong> {esc(srv)}</li><li><strong>অবসরকালীন দপ্তর (Office at Retirement):</strong> {esc(employer)}</li><li><strong>সংগঠনে সদস্যপদ (Membership / Role):</strong> {esc(tier)}</li></ul>')
            + p('<em>নোট: ব্যক্তিগত NID, PPO/ePPO, মোবাইল, ইমেইল, রক্তের গ্রুপ, স্থায়ী ঠিকানা, উত্তরাধিকারী, পেমেন্ট তথ্য ও স্বাক্ষর প্রাইভেসি নীতিমালা অনুযায়ী গোপন রাখা হয়েছে।</em>'),
            'pks-ice-card',
        )
        + btns(('← সাধারণ সদস্যদের জেলাভিত্তিক তালিকা', '/general-members/'), ('পূর্ণাঙ্গ সদস্য ডিরেক্টরি', '/members/'), ('নতুন সদস্য আবেদন', '/membership/'))
    )
    add(
        slug,
        title,
        summary,
        m_content,
        'pks_profile',
        image=image,
        member_group='member',
        status='publish',
        meta={
            '_pks_member_no': mno,
            '_pks_member_name_bn': name_bn,
            '_pks_member_dob': dob,
            '_pks_member_present_addr': present_addr,
            '_pks_member_district': district,
            '_pks_member_division': division,
            '_pks_member_service_type': srv,
            '_pks_member_employer': employer,
            '_pks_member_tier': tier,
        },
    )

# Sample Pending Request for Admin Demo
add(
    'pending-sample-kamrul',
    'Md. Kamrul Hasan (Sample Pending Request)',
    'আজীবন সদস্য · কান্দিরপাড়, কুমিল্লা · বাংলাদেশ পানি উন্নয়ন বোর্ড',
    p('অনুমোদিত সদস্য প্রোফাইল', 'eyebrow')
    + p('কুমিল্লা জেলা সমন্বয় কার্যক্রমে আগ্রহী অবসরপ্রাপ্ত কর্মকর্তা।')
    + btns(('← সদস্য তালিকায় ফিরুন', '/members/')),
    'pks_profile',
    image='hero-1',
    member_group='member',
    status='pending',
    meta={
        '_pks_member_ref': 'PKS-DEMO-1001',
        '_pks_member_name_bn': 'মোঃ কামরুল হাসান',
        '_pks_member_dob': '1962-05-14',
        '_pks_member_nid': '1962345678901',
        '_pks_member_blood': 'B+',
        '_pks_member_mobile': '01700000001',
        '_pks_member_email': 'kamrul.demo@example.com',
        '_pks_member_present_addr': 'কান্দিরপাড়, কুমিল্লা',
        '_pks_member_district': 'কুমিল্লা',
        '_pks_member_service_type': 'Civilian',
        '_pks_member_employer': 'বাংলাদেশ পানি উন্নয়ন বোর্ড',
        '_pks_member_desig': 'নির্বাহী প্রকৌশলী (অব:)',
        '_pks_member_ppo': 'PPO-998877',
        '_pks_member_paid': '1500',
        '_pks_member_pay_method': 'বিকাশ (bKash)',
        '_pks_member_pay_sender': '01700000001',
        '_pks_member_tier': 'আজীবন সদস্য (Life Member)',
    },
)

(ROOT / 'plugin/pks-demo/content.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

prefixes = {'page': '', 'post': 'updates/', 'pks_demand': 'demand/', 'pks_profile': 'profile/'}
type_labels = {'page': 'পাতা (Page)', 'post': 'সংবাদ ও নোটিশ', 'pks_demand': '১০ দফা দাবি', 'pks_profile': 'প্রোফাইল'}
search_idx = []
for item in data:
    if item.get('status') == 'pending':
        continue
    url = '/' if item['slug'] == 'home' else '/' + prefixes[item['kind']] + item['slug'] + '/'
    search_idx.append({
        'title': item['title'],
        'summary': item['summary'],
        'type': type_labels.get(item['kind'], 'পাতা'),
        'url': url,
    })
(ROOT / 'search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'theme/pensioner-kallyan/assets/search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Generated {len(data)} entries in plugin/pks-demo/content.json and {len(search_idx)} items in search-index.json')
