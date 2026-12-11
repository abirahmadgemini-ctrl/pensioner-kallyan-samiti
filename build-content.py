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
    gradient = 'linear-gradient(102deg, rgba(26,28,33,0.88) 0%, rgba(158,19,36,0.68) 44%, rgba(58,34,40,0.28) 76%, rgba(26,28,33,0.16) 100%)'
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
            + btns(('সব ১০ দফা দেখুন', '/our-advocacy/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('মূল লিফলেট (PDF)', '/leaflet/'))
        )
    )
    add(slug, title, short, body, 'pks_demand', image=img_key)

# ---------------------------------------------------------------------------
# 2. হোমপেজ (কভারের ওপরে হেডার-মেনু + ডান পাশে রেজিস্ট্রেশন কার্ড + PDF সেকশন)
# ---------------------------------------------------------------------------
quick_reg_card = block('shortcode', '[pks_quick_reg]')

def hero_slide(image_key, eyebrow_txt, heading_txt, lead_txt, primary_cta, secondary_cta, heading_level=1, include_form=False):
    src = '{{media:' + image_key + '}}'
    gradient = 'linear-gradient(180deg, rgba(16,18,22,0.34) 0%, rgba(16,18,22,0.48) 50%, rgba(16,18,22,0.56) 100%)'
    tag = 'h1' if heading_level == 1 else 'p'
    inner = (
        '<div class="pks-cover-brand-wrap">'
        '<div class="pks-cover-brand-block">'
        f'<{tag} class="pks-cover-title-bn">পেনশনার কল্যাণ সমিতি, বাংলাদেশ</{tag}>'
        '<p class="pks-cover-title-en">Pensioners Welfare Association, Bangladesh</p>'
        '<p class="pks-cover-reg">গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধনপ্রাপ্ত</p>'
        '</div>'
        '</div>'
    )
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
        include_form=True,
    )
    + hero_slide(
        'hero-cover-1',
        'স্থাপিত: ২০২৬ · ৬৪ জেলায় সাংগঠনিক বিস্তার',
        'সর্বক্ষেত্রে <span class="has-sky-color">Same Grade Same Pension</span> ২০২৮',
        'প্রতি বছর ২৭ জুন জাতীয় পেনশন দিবস পালন ও পেনশনারদের ন্যায্য অধিকার প্রতিষ্ঠায় সারা বাংলাদেশের অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের সম্মিলিত উদ্যোগ।',
        ('সদস্য নিবন্ধন ফর্ম', '/membership/'),
        ('নির্বাহী কমিটি ২০২৫–২৬', '/committee/'),
        heading_level=2,
        include_form=True,
    )
    + hero_slide(
        'hero-cover-2',
        'পারিবারিক নিরাপত্তা ও প্রবীণ মর্যাদা',
        'সর্বনিম্ন পেনশন ২০,০০০/- ও <span class="has-sky-color">চিকিৎসা ভাতা ১৫,০০০/-</span>',
        '২০ বছরের পারিবারিক পেনশন নিশ্চয়তা, ৬০+ বয়সে রেশন ও পরিবহন সুবিধা এবং বিশেষ চাহিদাসম্পন্ন সন্তানদের জন্য ৩ প্রজন্ম পর্যন্ত পেনশন দাবি।',
        ('কার্যক্রম ও সেবামূলক কাজ', '/social-work/'),
        ('সদস্য নামের তালিকা', '/general-members/'),
        heading_level=2,
        include_form=True,
    ),
    'pks-hero-slider',
    'full',
)

cover_stats_card = group(
    block(
        'html',
        '<div class="pks-cover-stats-grid">'
        '<a class="pks-cstat-card is-red" href="/divisional-committees/"><span class="pks-cstat-num">৮টি</span><span class="pks-cstat-label">বিভাগ</span><span class="pks-cstat-sub">৮টি প্রশাসনিক বিভাগীয় কমিটি</span></a>'
        '<a class="pks-cstat-card is-green" href="/branches/"><span class="pks-cstat-num">৬৪টি</span><span class="pks-cstat-label">জেলা</span><span class="pks-cstat-sub">সারা দেশের ৬৪ জেলা শাখা</span></a>'
        '<a class="pks-cstat-card is-navy" href="/upazila-committees/"><span class="pks-cstat-num">৪৯৫টি</span><span class="pks-cstat-label">উপজেলা</span><span class="pks-cstat-sub">৪৯৫টি উপজেলা পর্যায়ের নেটওয়ার্ক</span></a>'
        '<a class="pks-cstat-card is-red" href="/our-advocacy/"><span class="pks-cstat-num">১০ দফা</span><span class="pks-cstat-label">ন্যায্য দাবি</span><span class="pks-cstat-sub">Same Grade Same Pension ২০২৮</span></a>'
        '</div>',
    ),
    'section-band pks-cover-stats-band',
    'full',
)

reg_section = group(
    group(quick_reg_card, 'pks-reg-section-inner', 'wide'),
    'section-band pks-reg-section',
    'full',
)

# Section 1b: Full-Width Crimson Ticker Ribbon (Prime Reference Style)
_ribbon_track = '<div class="pks-crimson-ribbon-track"><span>পেনশনার কল্যাণ সমিতি, বাংলাদেশ</span><span class="pks-crimson-ribbon-dot" aria-hidden="true">•</span><span>১০ দফা ন্যায্য দাবি</span><span class="pks-crimson-ribbon-dot" aria-hidden="true">•</span><span>২৭ জুন জাতীয় পেনশন দিবস</span><span class="pks-crimson-ribbon-dot" aria-hidden="true">•</span><span>সর্বক্ষেত্রে Same Grade Same Pension ২০২৮</span><span class="pks-crimson-ribbon-dot" aria-hidden="true">•</span></div>'
ribbon_divider = group(
    block(
        'html',
        '<div class="pks-crimson-ribbon-marquee">' + _ribbon_track + (_ribbon_track.replace('<div class="pks-crimson-ribbon-track">', '<div class="pks-crimson-ribbon-track" aria-hidden="true">') * 3) + '</div>',
    ),
    'pks-crimson-ribbon',
    'full',
)

# Section 2: White Spotlight Band with Bold Crimson Portrait Circle + Two-Tone Heading
spotlight_col_left = '<div class="pks-prime-circle-wrap">' + img('member-m1-cutout', 'সভাপতি — পেনশনার কল্যাণ সমিতি, বাংলাদেশ') + '</div>'
spotlight_col_right = (
    p('লিফলেটের উদ্বোধনী আহ্বান · PENSIONERS WELFARE ASSOCIATION, BANGLADESH', 'eyebrow')
    + h('সম্মানিত পেনশনার ভাই ও বোনেরা, <span class="pks-red-accent">আমাদের ন্যায্য আহ্বান</span>')
    + p('সারা জীবন শ্রম ও মেধা দিয়ে দেশ ও সমাজের সেবা করার পর শেষ বয়সে মর্যাদার সাথে বেঁচে থাকা প্রতিটি নাগরিকের মৌলিক অধিকার। কিন্তু বর্তমান পেনশন ব্যবস্থায় অমানবিক বৈষম্য, জটিলতা এবং বাজার দরের সাথে অসামঞ্জস্য ভাতার কারণে অবসরপ্রাপ্ত প্রবীণ নাগরিকগণ চরম মানবেতর জীবনযাপন করতেছেন।')
    + p('মানবিক বিবেচনায় অবিলম্বে ৫০% কর্তনকৃত আনুতোষিক ফেরৎ, পেনশনবিধি-১৯৯৪ পুনরুদ্ধার এবং স্বতন্ত্র প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠার জন্য সদাশয় সরকারের প্রতি জোর দাবি জানাচ্ছি।')
    + btns(('দশ দফা দাবি দেখুন →', '/our-advocacy/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/'))
)
pdf_appeal = section(
    columns([spotlight_col_left, spotlight_col_right], 'pks-prime-spotlight-cols', 'wide', ['42%', '58%']),
    '',
    'section-band pks-prime-spotlight',
)

# Full-Width Solid Crimson Stat Strip (Prime Reference +700 Band)
crimson_stats_band = group(
    block(
        'html',
        '<div class="pks-crimson-stat-grid" aria-label="মূল অর্জন ও লক্ষ্যসমূহ">'
        '<div class="pks-crimson-stat-item"><span class="pks-crimson-stat-num">৬৪+</span><span class="pks-crimson-stat-lbl">জেলা ও সিটি কর্পোরেশন কমিটি নেটওয়ার্ক</span></div>'
        '<div class="pks-crimson-stat-item"><span class="pks-crimson-stat-num">১০ দফা</span><span class="pks-crimson-stat-lbl">ন্যায্য দাবি ও ৫০% আনুতোষিক ফেরৎ</span></div>'
        '<div class="pks-crimson-stat-item"><span class="pks-crimson-stat-num">২৭ জুন</span><span class="pks-crimson-stat-lbl">জাতীয় পেনশন দিবস ও স্বতন্ত্র মন্ত্রণালয়</span></div>'
        '<div class="pks-crimson-stat-item"><span class="pks-crimson-stat-num">২০২৮</span><span class="pks-crimson-stat-lbl">সর্বক্ষেত্রে Same Grade Same Pension নীতি</span></div>'
        '</div>',
    ),
    'pks-crimson-stat-band',
    'full',
)

# Section 2b: Light Grey Vertical 01-05 Process & Roadmap Timeline (Nosso processo Reference)
timeline_left = (
    '<span class="pks-process-pill">অধিকার ও সদস্যপদ প্রক্রিয়া</span>'
    + h('আমাদের <span class="pks-red-accent">কার্যপ্রক্রিয়া ও রোডম্যাপ</span>')
    + p('ধাপে ধাপে ৬৪ জেলার অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের ঐক্যবদ্ধ করে ন্যায্য পেনশন অধিকার ও প্রবীণ মর্যাদা প্রতিষ্ঠার সুস্পষ্ট কর্মপদ্ধতি।')
    + btns(('সদস্য নিবন্ধন ফর্ম', '/membership/'))
)
timeline_steps_data = [
    ('০১', 'অনলাইন সদস্যপদ গ্রহণ ও যাচাই', 'মূল ৪-ধাপের অনলাইন ফর্মে নাম, দপ্তর, PPO/ePPO ও পাসপোর্ট ছবিসহ আবেদন এবং অ্যাডমিন অনুমোদনের মাধ্যমে পাবলিক প্রোফাইল প্রাপ্তি।'),
    ('০২', '১০ দফা ন্যায্য দাবিতে ঐক্যবদ্ধ হওয়া', 'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ, সর্বনিম্ন পেনশন ২০,০০০/- ও চিকিৎসা ভাতা ১৫,০০০/- টাকা আদায়ে সম্মিলিত সমর্থন।'),
    ('০৩', '৬৪ জেলা ও ৮ বিভাগীয় নেটওয়ার্ক', 'বিভাগ, জেলা ও সিটি কর্পোরেশন সমন্বয় কমিটির মাধ্যমে সারাদেশের পেনশনারদের স্থানীয় সমস্যা সমাধান ও যোগাযোগ।'),
    ('০৪', '২৭ জুন জাতীয় পেনশন দিবস ও স্বাস্থ্যসেবা', 'প্রতি বছর ২৭ জুন পেনশন দিবস পালন, ফ্রি মেডিকেল ক্যাম্প, প্রবীণ পাঠাগার ও রেশন-যাতায়াত সুবিধা বাস্তবায়ন।'),
    ('০৫', 'জুলাই ২০২৮: Same Grade Same Pension', 'স্বতন্ত্র প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠাসহ সামরিক ও বেসামরিক সর্বক্ষেত্রে সম-গ্রেড ও সম-পেনশন নীতি চালু।'),
]
timeline_right = '<div class="pks-process-steps">' + ''.join(
    f'<div class="pks-process-step"><span class="pks-process-num" aria-hidden="true">{num}</span>'
    f'<div class="pks-process-axis" aria-hidden="true"><span class="pks-process-check">✓</span></div>'
    f'<div class="pks-process-body"><h3>{esc(stitle)}</h3><p>{esc(sdesc)}</p></div></div>'
    for num, stitle, sdesc in timeline_steps_data
) + '</div>'

process_timeline = section(
    columns([timeline_left, block('html', timeline_right)], 'pks-process-grid', 'wide', ['38%', '62%']),
    'cream',
    'section-band pks-process-timeline-band',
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
        h('আমাদের <span class="pks-red-accent">১০ দফা ন্যায্য দাবীসমূহ</span>'),
        btns(('সকল ১০ দফা ও বিস্তারিত', '/our-advocacy/')),
    ], 'section-heading')
    + block('html', demand_cards_html)
)

# Section 4: Central Executive Committee Roster Preview (Separate from General Members Page)
members_home = section(
    columns([
        h('নির্বাহী কমিটির <span class="pks-red-accent">নামের তালিকা (২০২৫–২০২৬)</span>'),
        btns(('পূর্ণাঙ্গ নির্বাহী কমিটি', '/committee/'), ('ফাউন্ডারস তালিকা', '/founders/')),
    ], 'section-heading')
    + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশের কেন্দ্রীয় নির্বাহী পরিষদের দায়িত্বশীল সদস্যবৃন্দ। প্রতিটি নামে ক্লিক করলে বিস্তারিত প্রোফাইল দেখা যাবে এবং কার্ড, স্লাইডার, কমপ্যাক্ট গ্রিড ও তালিকা—এই ৪টি ভিউ স্টাইলে দেখতে পারবেন। (সাধারণ ও আজীবন সদস্যদের জেলাভিত্তিক তালিকা “সদস্যবৃন্দ ও ফর্ম” মেনুতে আলাদাভাবে সংরক্ষিত রয়েছে।)')
    + block('shortcode', '[pks_member_table group="committee" default_view="cards" title="কেন্দ্রীয় নির্বাহী কমিটির তালিকা (২০২৫–২০২৬)" kicker="কেন্দ্রীয় নির্বাহী পরিষদ · EXECUTIVE COMMITTEE" per_page="6"]')
    + btns(('উপদেষ্টা কমিটি', '/advisory-committee/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

# Section 5: Multi-Photo Gallery Preview (Dedicated Pages + Albums + Mixed-Size Safety + Lightbox), Annual Plan & WhatsApp Community
def gallery_card(slug, cat, tag, is_red, meta, title, desc, photos):
    """Build an accessible gallery entry linking to its dedicated page + quick lightbox zoom."""
    multi = len(photos) > 1
    imgs_html = ''.join(
        f'<img src="{{{{media:{key}}}}}" alt="{esc(title)} — ছবি {idx+1}" class="{"is-slide-active" if idx == 0 else ""}"{" loading=\"lazy\"" if idx > 0 else " decoding=\"async\""}>'
        for idx, key in enumerate(photos)
    )
    thumbs_html = ''
    nav_html = ''
    count_html = ''
    if multi:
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
    url = f'/{slug}/'
    return (
        f'<article class="pks-gallery-card{" is-multi-photo" if multi else ""}" data-gcat="{cat}">'
        f'<div class="pks-gallery-media" data-pks-album>'
        f'<div class="pks-album-stage">{imgs_html}</div>'
        f'{nav_html}'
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
        'ঢাকা কেন্দ্রীয় অডিটোরিয়াম · ৪টি ছবি',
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
        'ব্যাডমিন্টন, ক্যারম ও ভ্রমণ · ৩টি ছবি',
        'প্রবীণ ব্যাডমিন্টন, ক্যারম প্রতিযোগিতা ও প্রাতঃভ্রমণ ক্লাব',
        'শীতকালীন সকালে ব্যাডমিন্টন খেলা, ইনডোর ক্যারম প্রতিযোগিতা এবং নদীর পাড়ে দলগত প্রাতঃভ্রমণের চমৎকার মুহূর্ত।',
        ['gallery-sports-badminton', 'gallery-carrom-club', 'gallery-morning-walk'],
        'সিনিয়র সিটিজেনদের শারীরিক সচলতা ও আনন্দময় অবসর যাপনের অংশ হিসেবে শীতকালীন ব্যাডমিন্টন, ইনডোর ক্লাবে ক্যারম প্রতিযোগিতা এবং নদীর পাড়ে নিয়মিত প্রাতঃভ্রমণ কর্মসূচির স্থিরচিত্রসমূহ।',
    ),
    (
        'gallery-health-digital-camp', 'welfare', 'স্বাস্থ্য ও ডিজিটাল সেবা', True,
        'মেডিকেল ও প্রশিক্ষণ · ৪টি ছবি',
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
        'মানবিক ও আইনি সহায়তা · ২টি ছবি',
        '৩ প্রজন্ম পর্যন্ত পেনশন ও দাপ্তরিক নথিপত্র (পাতা ২)',
        'বিশেষ চাহিদাসম্পন্ন নির্ভরশীল সন্তানদের অধিকার ও মূল লিফলেট-পাতা ২।',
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
        h('ফটো গ্যালারি, <span class="pks-red-accent">বাৎসরিক পরিকল্পনা ও কমিউনিটি</span>'),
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
        '<div class="pks-whatsapp-banner"><div><h3>সদস্যদের মতামত ও সরাসরি যোগাযোগ: WhatsApp Community</h3><p>জটিল চ্যাট সিস্টেমের বদলে সহজে সবাই একসাথে মতামত শেয়ার ও জরুরি নোটিশ পেতে আমাদের হোয়াটসঅ্যাপ কমিউনিটিতে যুক্ত থাকুন।</p></div><div><a class="pks-btn-white wp-block-button__link wp-element-button" href="/whatsapp-community/" style="display:inline-block;padding:0.75rem 1.5rem;border-radius:999px;background:#FFFFFF;color:#9E1324;font-weight:800;text-decoration:none;">কমিউনিটি বিস্তারিত →</a></div></div>',
    ),
    'cream',
)

# Section 6: Dedicated Latest News & Media Section (separate light grey band)
news_section = section(
    columns([
        h('সর্বশেষ সংবাদ ও <span class="pks-red-accent">মিডিয়া (News)</span>'),
        btns(('টিভি নিউজ', '/tv-news/'), ('নিউজপেপার', '/newspaper/'), ('অনলাইন পোর্টাল', '/online-portal/'), ('সব সংবাদ →', '/news/')),
    ], 'section-heading')
    + query('post', 3, 'cards feature-news', 'news', True, query_id=1, grid_columns=3),
    'cream',
)

# Section 2c: Dedicated Official Notice Board Section (High Visibility Band)
notices_section = section(
    columns([
        h('নোটিশ বোর্ড <span class="pks-red-accent">(Notice Board)</span>'),
        btns(('সকল নোটিশ দেখুন →', '/notices/')),
    ], 'section-heading')
    + group(
        block(
            'html',
            '<div class="pks-notice-board-head"><div><span class="pks-notice-eyebrow">অফিসিয়াল বিজ্ঞপ্তি · NOTICE BOARD</span><h3>সাম্প্রতিক নোটিশসমূহ</h3></div><a class="pks-notice-all-link" href="/notices/">সকল নোটিশ দেখুন →</a></div>'
            '<div class="pks-notice-tabs-wrap">'
            '<div class="pks-notice-tabs" role="tablist" aria-label="নোটিশের ধরন">'
            '<button type="button" class="pks-ntab-btn is-active" role="tab" aria-selected="true" data-ntab="samiti">'
            '<span class="pks-ntab-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg></span>'
            '<span class="pks-ntab-label">সমিতির নোটিশ</span>'
            '<span class="pks-ntab-count">৩</span>'
            '</button>'
            '<button type="button" class="pks-ntab-btn" role="tab" aria-selected="false" data-ntab="govt">'
            '<span class="pks-ntab-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"/><path d="M5 21V7l8-4v18"/><path d="M19 21V11l-6-4"/><path d="M9 9v.01"/><path d="M9 12v.01"/><path d="M9 15v.01"/><path d="M9 18v.01"/></svg></span>'
            '<span class="pks-ntab-label">সরকারি নোটিশ</span>'
            '<span class="pks-ntab-count">৩</span>'
            '</button>'
            '</div>'
            '</div>'
        )
        + group(query('post', 3, 'pks-notice-grid', 'notices', query_id=2), 'pks-notice-panel is-panel-samiti is-active')
        + group(query('post', 3, 'pks-notice-grid', 'govt-notices', query_id=4), 'pks-notice-panel is-panel-govt'),
        'pks-notice-board',
        'wide',
    ),
    'cream',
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

add('home', 'মূল পাতা — পেনশনার কল্যাণ সমিতি, বাংলাদেশ', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ — ন্যায্য পেনশন, কর্তনকৃত ৫০% আনুতোষিক ফেরৎ ও প্রবীণ কল্যাণ', hero_slider + cover_stats_card + reg_section + ribbon_divider + ten_demands_home + notices_section + crimson_stats_band + process_timeline + members_home + gallery_and_community + faq_band + news_section)

# ---------------------------------------------------------------------------
# 3. প্রতিটি মেনু ও সাব-মেনুর পূর্ণাঙ্গ বাংলা-প্রধান পেজ
# ---------------------------------------------------------------------------
page(
    'about',
    'প্রতিষ্ঠান সম্পর্কে',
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
    + btns(('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('লক্ষ্য দেখুন', '/aims/'), ('রেজিস্ট্রেশন ডকুমেন্টস', '/registration-documents/')),
)

def pdf_doc_item(num_label, text, subheading=None, sub_items=None, wide=False):
    inner = ''
    if subheading:
        inner += p(esc(subheading), 'pks-pdf-subhead')
    inner += p(esc(text))
    if sub_items:
        lis = ''.join(f'<li>{esc(s)}</li>' for s in sub_items)
        inner += block('list', f'<ul class="wp-block-list pks-pdf-sublist">{lis}</ul>', className='pks-pdf-sublist')
    cls = 'pks-pdf-item is-wide' if (wide or sub_items) else 'pks-pdf-item'
    return group(p(esc(num_label), 'pks-pdf-num') + group(inner, 'pks-pdf-body'), cls)

def pdf_doc_section(title, items):
    cards = ''.join(
        pdf_doc_item(
            it['num'],
            it['text'],
            subheading=it.get('subheading'),
            sub_items=it.get('sub'),
            wide=it.get('wide', False),
        )
        for it in items
    )
    return group(
        block('heading', f'<h2 class="wp-block-heading pks-pdf-doc-title">{esc(title)}</h2>', className='pks-pdf-doc-title') + group(cards, 'pks-pdf-grid', 'wide'),
        'pks-pdf-doc',
        'wide',
    )

page(
    'aims',
    'লক্ষ্য ও উদ্দেশ্য',
    'সমিতির লক্ষ্য ও উদ্দেশ্যসমূহ (১–১৩ দফা)',
    'লক্ষ্য ও উদ্দেশ্য · AIMS & OBJECTIVES',
    'hero-1',
    pdf_doc_section(
        'সমিতির লক্ষ্য ও উদ্দেশ্যসমূহ',
        [
            {
                'num': '১.',
                'text': 'কল্যাণমুখী ও বৈষম্যহীন পেনশনবিধি প্রণয়নে সরকারের সাথে প্রয়োজনীয় যোগাযোগ স্থাপন। এর অন্তর্ভুক্ত বিষয়সমূহ:',
                'sub': [
                    '(ক) সমর্পিত ৫০% পেনশন বাবদ জমাকৃত আনুতোষিক অর্থ ফেরত অথবা গ্রহণযোগ্য বিকল্প সমাধান প্রদান।',
                    '(খ) তিন প্রজন্ম পর্যন্ত পেনশন প্রথা চালু রাখা এবং মেয়াদ শেষে জমাকৃত আনুতোষিক অর্থ ফেরত প্রদান।',
                    '(গ) সমপদে সমপেনশন নীতি চালু করা। Same Post / Same Rank = Same Pension',
                    '(ঘ) বাজারমূল্যের সাথে সংগতি রেখে মাসিক পেনশন ও চিকিৎসা ভাতা নির্ধারণ করা।',
                    '(ঙ) বাড়িভাড়া ভাতা ও রেশন ভাতা চালু করা।',
                ],
                'wide': True,
            },
            {'num': '২.', 'text': 'সামাজিক ও অর্থনৈতিক নিরাপত্তা নিশ্চিতকরণের জন্য পেনশনারদের ঐক্যবদ্ধ করা।'},
            {'num': '৩.', 'subheading': 'স্বাস্থ্যসেবা', 'text': 'আধুনিক হাসপাতালগুলোতে পেনশনারদের জন্য সহজ ও নির্ভরযোগ্য চিকিৎসা ব্যবস্থা নিশ্চিতকরণে কাজ করা।'},
            {'num': '৪.', 'subheading': 'সমাজ ও পরিবেশ উন্নয়ন', 'text': 'নিজেদের সামর্থ্য অনুযায়ী পরিবেশ ও সমাজ উন্নয়নে এবং দেশের যেকোনো ক্রান্তিলগ্নে নিজেদের অভিজ্ঞতাকে কাজে লাগিয়ে মানুষ তথা দেশের কল্যাণে এগিয়ে আসা।'},
            {'num': '৫.', 'text': 'সকল পেনশনভোগীদের সমিতির সদস্য অন্তর্ভুক্ত করা।'},
            {'num': '৬.', 'text': 'সমিতি সমাজকল্যাণ মন্ত্রণালয়ের অধীন সমাজসেবা অধিদপ্তর কর্তৃক রেজিস্ট্রেশন গ্রহণ।'},
            {'num': '৭.', 'text': 'রেজিস্ট্রেশন কর্তৃপক্ষের নীতিমালা অনুযায়ী সমিতির কার্যক্রম পরিচালনা করা।'},
            {'num': '৮.', 'text': 'হতদরিদ্র, অসহায় অসচ্ছল পেনশনার পরিবারের পাশে দাঁড়ানো / সহযোগিতা করা।'},
            {'num': '৯.', 'text': 'সমিতি পরিচালনা জন্য বিভাগ, জেলা, উপজেলা পর্যায় কমিটি গঠন করা।'},
            {'num': '১০.', 'text': 'সমিতির মাধ্যমে প্রশিক্ষণ কেন্দ্র স্থাপন (ভবিষ্যতে বিভাগ, জেলা, উপজেলা পর্যায়ে প্রশিক্ষণ কার্যক্রম পর্যায়ক্রমে সম্প্রসারণ করা)'},
            {'num': '১১.', 'text': 'প্রশিক্ষণ কেন্দ্রের মাধ্যমে মানব সম্পদ উন্নয়ন ও উদ্যোক্তা তৈরি করা।'},
            {'num': '১২.', 'text': 'পেনশনারদের স্বাস্থ্যসেবা সুরক্ষায় স্বাস্থ্যসেবা কেন্দ্র স্থাপন।'},
            {'num': '১৩.', 'text': 'সকল পেনশনারের জন্য নিরাপদ ও মানসম্মত আবাসনের ব্যবস্থা নিশ্চিত করা।'},
        ],
    )
    + btns(('ভবিষ্যৎ কর্মপরিকল্পনা', '/future-plan/'), ('দশ দফা দাবী', '/our-advocacy/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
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
    'ভবিষ্যৎ কর্ম পরিকল্পনা',
    'ভবিষ্যৎ কর্মপরিকল্পনা · FUTURE PLAN',
    'meeting',
    pdf_doc_section(
        'ভবিষ্যৎ কর্ম পরিকল্পনা',
        [
            {'num': '(১)', 'text': 'পেনশনারদের ঐক্যবদ্ধ করে এক পরিবারভুক্ত করা।'},
            {'num': '(২)', 'text': 'পেনশন সংক্রান্ত সমস্যাগুলি নিয়ে সরকারের প্রয়োজনীয় দপ্তরে যোগাযোগ করা।'},
            {'num': '(৩)', 'text': 'শারীরিক ভাবে সক্ষম অসচ্ছল পেনশনাদের কর্মসংস্থানের পথ সৃষ্টি করা। সে লক্ষ্যে প্রশিক্ষণ কেন্দ্র পরিচালনার ব্যবস্থা করা।'},
            {'num': '(৪)', 'text': 'অসচ্ছল পেনশনারদের স্বাস্থ্য সেবার প্রয়োজনীয় ব্যবস্থা করা। স্বনির্ভরতা অর্জনে সহায়তা করা।'},
            {'num': '(৫)', 'text': "সমিতি'র আয়ের পথ তৈরির জন্য বিভিন্ন কুটির শিল্পসহ ছোটখাট শিল্প প্রতিষ্ঠান গড়তে চেষ্টা করা।"},
            {'num': '(৭)', 'text': 'স্বাস্থ্য সেবার জন্য দাতব্য চিকিৎসা কেন্দ্র স্থাপন।'},
            {'num': '(৮)', 'text': 'দুর্যোগের সময় নিজের অভিজ্ঞতা কাজে লাগিয়ে অসহায়দের পাশে দাঁড়ানোর চেষ্টা করা।'},
            {'num': '(৯)', 'text': 'পরিবেশ উন্নয়নে বৃক্ষরোপণসহ বিভিন্ন শিক্ষা প্রতিষ্ঠানের শিক্ষার্থীদের মাঝে গাছের চারা বিতরণ ও পরিবেশ রক্ষায় সচেতনতা তৈরি করা।'},
            {'num': '(১০)', 'text': 'পেনশনারদের জন্য নিরাপদ সাশ্রয়ী ও মানসম্পন্ন আবাসন ব্যবস্থা নিশ্চিত করা।'},
            {'num': '(১১)', 'text': 'নিরাপদ তথা স্বাস্থ্য সম্মত খাবার নিয়ে প্রচারণা বা স্বাস্থ্য সম্মত খাবার তৈরির প্রতিষ্ঠান গড়ে তোলা।'},
            {'num': '(১২)', 'text': 'প্রশিক্ষণ কেন্দ্রের মাধ্যমে মানব সম্পদ উন্নয়ন ও উদ্যোক্তা তৈরি চেষ্টা করা।'},
            {'num': '(১৩)', 'text': 'সরকার এবং দেশী বিদেশী সংস্থার সহযোগিতায় শিল্প প্রতিষ্ঠান গড়ে কর্মসংস্থানের পথ তৈরি করা।'},
        ],
    )
    + btns(('বার্ষিক পরিকল্পনা ও রেজুলুশন', '/annual-plan/'), ('লক্ষ্য ও উদ্দেশ্য', '/aims/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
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
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের ৪ জন মূল প্রতিষ্ঠাতা ও উদ্যোগী সদস্যবৃন্দ এবং প্রত্যেকের স্বতন্ত্র প্রোফাইল পেজ।',
    'প্রতিষ্ঠাতা তালিকা · FOUNDERS',
    'seminar-pdf',
    stat_strip([
        ('প্রতিষ্ঠাকাল', '২০২৬ — সামরিক ও বেসামরিক পেনশনারদের ঐক্যবদ্ধ যাত্রা', 'is-navy'),
        ('৪ জন মূল প্রতিষ্ঠাতা', 'সংগঠন প্রতিষ্ঠা ও ১০ দফা আন্দোলনের প্রধান ৪ জন উদ্যোক্তা', ''),
    ])
    + h('সমিতির প্রতিষ্ঠাতা (Founders) পর্ষদ')
    + p('সংগঠন প্রতিষ্ঠা, গঠনতন্ত্র প্রণয়ন এবং ১০ দফা আন্দোলনের সূচনাকারী ৪ জন সম্মানিত প্রতিষ্ঠাতা সদস্যকে নিচে পাশাপাশি ৪টি কার্ডে সাজানো হয়েছে। প্রতিটি কার্ডে ক্লিক করে প্রত্যেকের আলাদা প্রোফাইল পেজ দেখুন:')
    + block('shortcode', '[pks_member_table group="founder" design="founder" per_page="12" title="সমিতির প্রতিষ্ঠাতা (Founders) তালিকা" kicker="প্রতিষ্ঠাতা তালিকা · FOUNDERS PROFILES"]')
    + btns(('নির্বাহী কমিটি ২০২৫–২৬', '/committee/'), ('উপদেষ্টা কমিটি', '/advisory-committee/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

page(
    'committee',
    'নির্বাহী কমিটির নামের তালিকা (২০২৫–২০২৬)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের কেন্দ্রীয় কার্যনির্বাহী পরিষদ (২০২৫–২০২৬)।',
    'নির্বাহী কমিটি · EXECUTIVE COMMITTEE',
    'hall',
    h('কেন্দ্রীয় নির্বাহী কমিটি (২০২৫–২০২৬)')
    + p('নির্বাহী পরিষদের প্রতিটি কার্ডে ক্লিক করলে পূর্ণ পরিচিতি ও দাপ্তরিক প্রোফাইল পেজ ওপেন হবে। সাধারণ ও আজীবন সদস্যবৃন্দ থেকেই জেলা ও কেন্দ্রীয় পর্যায়ের কমিটি মনোনয়ন ও দায়িত্ব অর্পিত হয়।')
    + block('shortcode', '[pks_member_table group="committee" design="executive" per_page="12" title="কেন্দ্রীয় নির্বাহী কমিটির তালিকা (২০২৫–২০২৬)" kicker="নির্বাহী পরিষদ · EXECUTIVE COMMITTEE"]')
    + btns(('সাধারণ সদস্যদের জেলাভিত্তিক তালিকা', '/general-members/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('ফাউন্ডারস নামের তালিকা', '/founders/')),
)

page(
    'advisory-committee',
    'উপদেষ্টা কমিটি (Advisory Committee)',
    'জ্যেষ্ঠ প্রাক্তন বিচারপতি, সচিব, সামরিক কর্মকর্তা ও শিক্ষাবিদদের সমন্বয়ে গঠিত উপদেষ্টা পরিষদ — সবার আলাদা প্রোফাইল পেজসহ।',
    'উপদেষ্টা পরিষদ · ADVISORY COMMITTEE',
    'meeting',
    stat_strip([
        ('আইনি ও নীতি পরামর্শ', 'পেনশনবিধি সংস্কার ও মন্ত্রণালয় পর্যায়ে দিকনির্দেশনা', 'is-navy'),
        ('সামরিক-বেসামরিক সেতু', 'Same Grade Same Pension ২০২৮ বাস্তবায়ন সমন্বয়', ''),
        ('স্বাস্থ্য ও কল্যাণ', '৬৫+ প্রবীণ চিকিৎসা ক্যাম্প ও সামাজিক সেবা মনিটরিং', 'is-red'),
    ])
    + h('উপদেষ্টা পরিষদের ভূমিকা ও প্রোফাইল তালিকা')
    + p('কেন্দ্রীয় নির্বাহী কমিটিকে নৈতিক, আইনগত, প্রশাসনিক ও চিকিৎসাসেবা বিষয়ক কৌশলগত পরামর্শ প্রদানের জন্য প্রথিতযশা অবসরপ্রাপ্ত পেশাজীবীদের সমন্বয়ে উপদেষ্টা কমিটি গঠিত। প্রতিটি উপদেষ্টার কার্ডে ক্লিক করলে আলাদা প্রোফাইল পেজ দেখা যাবে:')
    + block('shortcode', '[pks_member_table group="advisory" design="advisory" per_page="12" title="সমিতির সম্মানিত উপদেষ্টা পরিষদ" kicker="উপদেষ্টা পরিষদ · ADVISORY COMMITTEE PROFILES"]')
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
    + h('৮টি বিভাগীয় কমিটি ও দায়িত্বপ্রাপ্ত সমন্বয়কবৃন্দ')
    + p('প্রতিটি বিভাগীয় কমিটি কেন্দ্রীয় সচিবালয়ের সাথে সরাসরি সমন্বয় করে নিজ নিজ অঞ্চলের জেলা ও সিটি কর্পোরেশন শাখার সদস্য সংগ্রহ, মতবিনিময় সভা এবং জরুরি প্রবীণ সহায়তা পরিচালনা করে। প্রতিটি কার্ডে ক্লিক করলে বিস্তারিত প্রোফাইল দেখা যাবে:')
    + block('shortcode', '[pks_member_table group="divisional" design="regional" per_page="12" title="৮টি বিভাগীয় কমিটির সমন্বয়কবৃন্দ" kicker="বিভাগীয় কমিটি · DIVISIONAL COMMITTEES"]')
    + btns(('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('সাধারণ সদস্যদের তালিকা', '/general-members/')),
)

page(
    'branches',
    'জেলা কমিটিসমূহ (৬৪ জেলা)',
    'সারা বাংলাদেশের ৬৪ জেলা পর্যায়ের শাখা, সমন্বয়ক কমিটি ও সিনিয়র-বান্ধব সদস্য ডিরেক্টরি।',
    'আওয়ার নেটওয়ার্ক · 64 DISTRICTS',
    'hall',
    h('সারা বাংলাদেশের ৬৪টি জেলা কমিটি')
    + p('সিনিয়র সদস্যদের সুবিধার্থে একসাথে সব জেলা বা হাজার হাজার সদস্য না দেখিয়ে সহজ ধাপে সাজানো হয়েছে—জেলা বেছে নিন বা জেলার নাম লিখুন, তারপর জেলায় ক্লিক করে সমন্বয়ক ও সদস্য তালিকা দেখুন:')
    + block('shortcode', '[pks_district_hub show_divisions="no" title="৬৪ জেলা অনুযায়ী জেলা কমিটি" kicker="সিনিয়র-বান্ধব ৬৪ জেলা ডিরেক্টরি · 64 DISTRICTS"]')
    + btns(('উপজেলা কমিটি', '/upazila-committees/'), ('সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('বিভাগীয় কমিটি', '/divisional-committees/'), ('সকল সদস্যের তালিকা', '/general-members/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

page(
    'upazila-committees',
    'উপজেলা কমিটিসমূহ',
    'সারা বাংলাদেশের ৪৯৫টি উপজেলার পেনশনার কল্যাণ সমিতির উপজেলা কমিটি ও তালিকা।',
    'আওয়ার নেটওয়ার্ক · ৪৯৫টি উপজেলা',
    'hall',
    h('সারা বাংলাদেশের ৪৯৫টি উপজেলা কমিটি')
    + p('বাংলাদেশের সকল উপজেলার তালিকা নিচের স্ক্রলযোগ্য বক্সে রয়েছে—নাম লিখে সার্চ করুন অথবা স্ক্রল করে আপনার উপজেলা নির্বাচন করুন:')
    + block('shortcode', '[pks_upazila_hub title="বাংলাদেশের ৪৯৫টি উপজেলা কমিটি" kicker="উপজেলা পর্যায়ের নেটওয়ার্ক · ৪৯৫ উপজেলা"]')
    + btns(('জেলা কমিটি', '/branches/'), ('সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('বিভাগীয় কমিটি', '/divisional-committees/'), ('হোমপেজ', '/')),
)

page(
    'city-corporation-committees',
    'সিটি কর্পোরেশন কমিটিসমূহ',
    'ঢাকা উত্তর সিটি কর্পোরেশন ও ঢাকা দক্ষিণ সিটি কর্পোরেশনসহ দেশের সকল মহানগর ও সিটি কর্পোরেশন কমিটি।',
    'আওয়ার নেটওয়ার্ক · CITY CORPORATIONS',
    'hero-1',
    stat_strip([
        ('উত্তর ও দক্ষিণ সিটি', 'উত্তর ও দক্ষিণ সিটি কর্পোরেশনের পৃথক জোনাল কমিটি', 'is-navy'),
        ('প্রবীণ ক্লাব ও পাঠাগার', 'মহানগর পর্যায়ে ক্যারম, ব্যাডমিন্টন ও স্বাস্থ্য ডেস্ক', ''),
        ('দ্রুত নিবন্ধন ও সিরিয়াল', 'প্রতিটি সদস্যের নির্ধারিত সিরিয়াল নম্বরসহ জোনাল তালিকা', 'is-red'),
    ])
    + h('সিটি কর্পোরেশন নির্বাচন করুন')
    + p('নির্দিষ্ট সিটি কর্পোরেশনের সদস্য ও সমন্বয়ক তালিকা দেখতে নিচের <strong>উত্তর সিটি কর্পোরেশন</strong> অথবা <strong>দক্ষিণ সিটি কর্পোরেশন</strong> কার্ডে ক্লিক করুন:')
    + columns([
        group(
            p('উত্তর সিটি কর্পোরেশন · NORTH CITY', 'eyebrow')
            + h('<a href="/north-city-corporation/">উত্তর সিটি কর্পোরেশন</a>', 3)
            + p('উত্তরা, মিরপুর, গুলশান, বনানী, মোহাম্মদপুর, বাড্ডা ও কাফরুল জোনের অবসরপ্রাপ্ত সদস্য এবং জোনাল সমন্বয়কবৃন্দ (ক্রমিক নং CCN-01 থেকে CCN-06)।')
            + btns(('সদস্য তালিকা দেখুন →', '/north-city-corporation/')),
            'pks-cc-hub-card is-north',
        ),
        group(
            p('দক্ষিণ সিটি কর্পোরেশন · SOUTH CITY', 'eyebrow')
            + h('<a href="/south-city-corporation/">দক্ষিণ সিটি কর্পোরেশন</a>', 3)
            + p('ধানমন্ডি, রমনা, মতিঝিল, শাহবাগ, ওয়ারী, লালবাগ, পুরান ঢাকা ও খিলগাঁও জোনের অবসরপ্রাপ্ত সদস্য এবং জোনাল সমন্বয়কবৃন্দ (ক্রমিক নং CCS-01 থেকে CCS-06)।')
            + btns(('সদস্য তালিকা দেখুন →', '/south-city-corporation/')),
            'pks-cc-hub-card is-south',
        ),
    ], 'pks-cc-hub-grid')
    + h('অন্যান্য বিভাগীয় সিটি কর্পোরেশন ইউনিট', 3)
    + block('shortcode', '[pks_member_table group="citycorp" design="regional" per_page="12" title="অন্যান্য মহানগর ও সিটি কর্পোরেশন সমন্বয়কবৃন্দ" kicker="মহানগর কমিটি · OTHER CITY CORPORATIONS"]')
    + btns(('উত্তর সিটি কর্পোরেশন', '/north-city-corporation/'), ('দক্ষিণ সিটি কর্পোরেশন', '/south-city-corporation/'), ('জেলা কমিটিসমূহ', '/branches/')),
)

page(
    'north-city-corporation',
    'উত্তর সিটি কর্পোরেশন কমিটি',
    'ঢাকা উত্তর সিটি কর্পোরেশনের উত্তরা, মিরপুর, গুলশান, বনানী, মোহাম্মদপুর ও বাড্ডা জোনের সদস্য এবং সমন্বয়ক তালিকা।',
    'সিটি কর্পোরেশন · NORTH CITY CORPORATION',
    'hero-1',
    stat_strip([
        ('উত্তর সিটি (DNCC)', 'উত্তরা, মিরপুর, গুলশান, বনানী ও মোহাম্মদপুর জোন', 'is-navy'),
        ('সিরিয়াল নম্বরযুক্ত', 'প্রতিটি সদস্যের জন্য নির্ধারিত সদস্য নং (CCN)', ''),
        ('প্রবীণ সহায়তা ডেস্ক', 'স্বাস্থ্য ক্যাম্প, ePPO ও অনলাইন ফর্ম সহায়তা', 'is-red'),
    ])
    + h('উত্তর সিটি কর্পোরেশন কমিটির সদস্য ও সমন্বয়কবৃন্দ')
    + p('উত্তর সিটি কর্পোরেশনের অন্তর্ভুক্ত সকল সদস্য ও জোনাল সমন্বয়কের তালিকা নিচে দেওয়া হলো; প্রতিটি কার্ডে ক্লিক করলে পূর্ণ প্রোফাইল ও সিরিয়াল নম্বর দেখা যাবে:')
    + block('shortcode', '[pks_member_table group="citycorp-north" design="regional" per_page="12" title="উত্তর সিটি কর্পোরেশন কমিটির সদস্য তালিকা" kicker="উত্তর সিটি কর্পোরেশন · NORTH CITY CORPORATION"]')
    + btns(('← সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('দক্ষিণ সিটি কর্পোরেশন দেখুন', '/south-city-corporation/'), ('যোগাযোগ করুন', '/contact/')),
)

page(
    'south-city-corporation',
    'দক্ষিণ সিটি কর্পোরেশন কমিটি',
    'ঢাকা দক্ষিণ সিটি কর্পোরেশনের ধানমন্ডি, মতিঝিল, রমনা, শাহবাগ, ওয়ারী ও পুরান ঢাকা জোনের সদস্য এবং সমন্বয়ক তালিকা।',
    'সিটি কর্পোরেশন · SOUTH CITY CORPORATION',
    'hero-1',
    stat_strip([
        ('দক্ষিণ সিটি (DSCC)', 'ধানমন্ডি, রমনা, মতিঝিল, ওয়ারী ও লালবাগ জোন', 'is-navy'),
        ('সিরিয়াল নম্বরযুক্ত', 'প্রতিটি সদস্যের জন্য নির্ধারিত সদস্য নং (CCS)', ''),
        ('সদস্য কল্যাণ কেন্দ্র', 'আজীবন ও সাধারণ সদস্য সমন্বয় এবং প্রবীণ আড্ডা', 'is-red'),
    ])
    + h('দক্ষিণ সিটি কর্পোরেশন কমিটির সদস্য ও সমন্বয়কবৃন্দ')
    + p('দক্ষিণ সিটি কর্পোরেশনের অন্তর্ভুক্ত সকল সদস্য ও জোনাল সমন্বয়কের তালিকা নিচে দেওয়া হলো; প্রতিটি কার্ডে ক্লিক করলে পূর্ণ প্রোফাইল ও সিরিয়াল নম্বর দেখা যাবে:')
    + block('shortcode', '[pks_member_table group="citycorp-south" design="regional" per_page="12" title="দক্ষিণ সিটি কর্পোরেশন কমিটির সদস্য তালিকা" kicker="দক্ষিণ সিটি কর্পোরেশন · SOUTH CITY CORPORATION"]')
    + btns(('← সিটি কর্পোরেশন কমিটি', '/city-corporation-committees/'), ('উত্তর সিটি কর্পোরেশন দেখুন', '/north-city-corporation/'), ('যোগাযোগ করুন', '/contact/')),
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
    'বার্ষিক পরিকল্পনা',
    'বছরভিত্তিক সাংগঠনিক কর্মপরিকল্পনা ও বাৎসরিক কর্মসূচি।',
    'বার্ষিক পরিকল্পনা · ANNUAL PLAN',
    'annual-plan',
    h('বাৎসরিক কর্মপরিকল্পনা (২০২৬–২০২৮)')
    + stat_strip([
        ('৬৪ জেলা সম্মেলন', 'সকল জেলা ও সিটি কর্পোরেশনে সদস্য সংগ্রহ ও কমিটি গঠন', ''),
        ('২৭ জুন প্রোগ্রাম', 'জাতীয় পেনশন দিবস পালনের লক্ষ্যে সেমিনার ও শোভাযাত্রা', 'is-red'),
        ('জুলাই ২০২৮', 'Same Grade Same Pension নীতি বাস্তবায়নের জাতীয় লক্ষ্য', 'is-navy'),
    ])
    + h('রেজুলুশন স্লটসমূহ (Resolution Archive)')
    + block('html', '<div class="pks-resolution-slot"><strong>রেজুলুশন স্লট ০১ (সাধারণ সভা):</strong> নির্বাহী কমিটির গৃহীত প্রস্তাবনা ও অনুমোদিত রেজুলুশন PDF/টেক্সট এখানে যুক্ত থাকবে।</div><div class="pks-resolution-slot"><strong>রেজুলুশন স্লট ০২ (অর্থ ও কল্যাণ):</strong> বার্ষিক বাজেট, নিরীক্ষা ও কল্যাণ তহবিল সংক্রান্ত রেজুলুশন।</div><div class="pks-resolution-slot"><strong>রেজুলুশন স্লট ০৩ (ন্যায্য দাবি বাস্তবায়ন):</strong> মন্ত্রণালয় পর্যায়ে পেশকৃত স্মারকলিপি ও সভার কার্যবিবরণী।</div>')
    + btns(('সাধারণ সভা রেজোলিউশন', '/general-meeting-resolutions/'), ('বার্ষিক আয়-ব্যয়ের হিসাব', '/annual-accounts/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

page(
    'annual-budget',
    'বার্ষিক বাজেট (২০২৬–২০২৭)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের ২০২৬–২০২৭ অর্থবছরের অনুমোদিত বার্ষিক বাজেট ও খাতভিত্তিক বরাদ্দ।',
    'বার্ষিক বাজেট · ANNUAL BUDGET 2026–2027',
    'notes',
    stat_strip([
        ('অর্থবছর', '২০২৬–২০২৭ বার্ষিক বাজেট', 'is-navy'),
        ('কল্যাণ ও সেবা', 'স্বাস্থ্য ক্যাম্প, ওষুধ ও জরুরি সহায়তা বরাদ্দ', 'is-red'),
        ('সাংগঠনিক খাত', '৬৪ জেলা সমন্বয় ও ১০ দফা দাবি কর্মসূচি', ''),
    ])
    + h('বাজেটের প্রধান খাতসমূহ (২০২৬–২০২৭)')
    + block('html', '<div class="pks-resolution-slot"><strong>১. সদস্য কল্যাণ ও চিকিৎসা সহায়তা:</strong> ৬৫+ বয়সী সদস্যদের ফ্রি হেলথ ক্যাম্প, ডায়াগনস্টিক ও জরুরি সহায়তা তহবিল।</div><div class="pks-resolution-slot"><strong>২. সাংগঠনিক ও শাখা কার্যক্রম:</strong> ৮ বিভাগ, ৬৪ জেলা ও উপজেলা পর্যায়ের মতবিনিময় সভা ও ২৭ জুন জাতীয় পেনশন দিবস উদ্‌যাপন।</div><div class="pks-resolution-slot"><strong>৩. প্রকাশনা ও ডিজিটাল সেবা:</strong> মূল লিফলেট, ওয়েবসাইট পরিচালনা ও সদস্য নিবন্ধন নথিপত্র ব্যবস্থাপনা।</div>')
    + btns(('বার্ষিক কর্মপরিকল্পনা', '/annual-plan/'), ('বার্ষিক আয়-ব্যয়ের নিরীক্ষিত হিসাব', '/annual-accounts/'), ('হোমপেজ', '/')),
)

page(
    'annual-activity-report',
    'বার্ষিক কার্যক্রম প্রতিবেদন (২০২৬–২০২৭)',
    'সারা দেশে পেনশনার কল্যাণ সমিতি, বাংলাদেশের ২০২৬–২০২৭ মেয়াদের বাস্তবায়িত কর্মসূচি ও অগ্রগতির প্রতিবেদন।',
    'বার্ষিক কার্যক্রম প্রতিবেদন · ANNUAL ACTIVITY REPORT',
    'hall',
    stat_strip([
        ('৬৪ জেলা বিস্তার', 'সমন্বয়ক কমিটি ও সদস্য নিবন্ধন কার্যক্রম', 'is-navy'),
        ('মতবিনিময় ও দাবি', '১০ দফা ন্যায্য দাবি ও স্মারকলিপি পেশ', 'is-red'),
        ('সেবামূলক কাজ', 'স্বাস্থ্য ক্যাম্প, পাঠাগার ও বৃক্ষরোপণ', ''),
    ])
    + h('বাস্তবায়িত প্রধান কার্যক্রমসমূহ (২০২৬–২০২৭)')
    + block('html', '<div class="pks-resolution-slot"><strong>সাংগঠনিক অগ্রগতি:</strong> কেন্দ্রীয়, উপদেষ্টা, বিভাগীয়, জেলা ও উপজেলা পর্যায়ে সমন্বয় সভা ও সদস্য নিবন্ধন সম্পন্ন।</div><div class="pks-resolution-slot"><strong>অ্যাডভোকেসি ও পেনশন দিবস:</strong> ৫০% কর্তনকৃত আনুতোষিক ফেরৎ ও Same Grade Same Pension ২০২৮ দাবিতে জাতীয় সেমিনার ও গণসংযোগ।</div><div class="pks-resolution-slot"><strong>সামাজিক ও স্বাস্থ্যসেবা:</strong> প্রবীণ স্বাস্থ্য ক্যাম্প, ডিজিটাল কর্মশালা ও ফটো/ভিডিও ডকুমেন্টেশন।</div>')
    + btns(('বার্ষিক কর্মপরিকল্পনা', '/annual-plan/'), ('সাধারণ সভার রেজোলিউশন', '/general-meeting-resolutions/'), ('হোমপেজ', '/')),
)

page(
    'publications',
    'প্রকাশনা (Publications)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল লিফলেট, ১০ দফা দাবি সনদ, স্মরণিকা ও সাংগঠনিক প্রকাশনা।',
    'প্রকাশনা · PUBLICATIONS & ARCHIVE',
    'leaflet',
    h('সমিতির অফিসিয়াল প্রকাশনাসমূহ')
    + columns([
        group(h('মূল বাংলা লিফলেট (PDF)', 3) + p('১০ দফা ন্যায্য দাবি, ২৭ জুন জাতীয় পেনশন দিবস ও Same Grade Same Pension ২০২৮-এর পূর্ণাঙ্গ লিফলেট।') + btns(('লিফলেট পড়ুন', '/leaflet/')), 'pks-ice-card'),
        group(h('সমিতির গঠনতন্ত্র ও নিবন্ধন নথি', 3) + p('সমাজসেবা অধিদপ্তর নিবন্ধন তথ্য ও সংগঠনের অনুমোদিত গঠনতন্ত্রের সংকলন।') + btns(('গঠনতন্ত্র দেখুন', '/constitution/')), 'pks-ice-card'),
        group(h('বার্ষিক প্রতিবেদন ও বাজেট (২০২৬–২০২৭)', 3) + p('বার্ষিক কর্মপরিকল্পনা, সাধারণ সভার রেজোলিউশন এবং আয়-ব্যয়ের নিরীক্ষিত হিসাব বিবরণী।') + btns(('বার্ষিক প্রতিবেদন', '/annual-activity-report/')), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('সকল নোটিশ', '/notices/'), ('সংবাদ ও মিডিয়া', '/news/')),
)

page(
    'general-meeting-resolutions',
    'সাধারণ সভা রেজোলিউশন',
    'বার্ষিক সাধারণ সভা ও নির্বাহী পরিষদের গৃহীত সিদ্ধান্ত এবং রেজোলিউশন আর্কাইভ।',
    'সাধারণ সভা রেজোলিউশন · GENERAL MEETING RESOLUTIONS',
    'notes',
    h('সাধারণ সভার গৃহীত রেজোলিউশন ও কার্যবিবরণী')
    + block('html', '<div class="pks-resolution-slot"><strong>রেজোলিউশন ০১ (বার্ষিক সাধারণ সভা):</strong> ৬৪ জেলা কমিটি সমন্বয়, ১০ দফা দাবি বাস্তবায়ন ও ২৭ জুন জাতীয় পেনশন দিবস পালনের সিদ্ধান্তসমূহ।</div><div class="pks-resolution-slot"><strong>রেজোলিউশন ০২ (সাংগঠনিক কাঠামো):</strong> কেন্দ্রীয় নির্বাহী কমিটি (২০২৫–২০২৬), উপদেষ্টা পরিষদ ও বিভাগীয়/জেলা সমন্বয়ক অনুমোদন।</div><div class="pks-resolution-slot"><strong>রেজোলিউশন ০৩ (সদস্য কল্যাণ):</strong> সদস্যপদ নিবন্ধন, কল্যাণ তহবিল ও সেবামূলক স্বাস্থ্য ক্যাম্প পরিচালনা সংক্রান্ত অনুমোদিত প্রস্তাবনা।</div>')
    + btns(('বার্ষিক পরিকল্পনা', '/annual-plan/'), ('বার্ষিক আয়-ব্যয়ের হিসাব', '/annual-accounts/'), ('হোমপেজ', '/')),
)

page(
    'annual-accounts',
    'বার্ষিক আয়-ব্যয়ের হিসাব',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের বার্ষিক বাজেট, সদস্য ফি ও আয়-ব্যয়ের স্বচ্ছ হিসাব বিবরণী।',
    'বার্ষিক আয়-ব্যয়ের হিসাব · ANNUAL ACCOUNTS',
    'notes',
    stat_strip([
        ('ভর্তি ফি', '৫০০/- টাকা (এককালীন)', 'is-navy'),
        ('বার্ষিক ফি', '১,০০০/- টাকা (বার্ষিক)', 'is-red'),
        ('স্বচ্ছ হিসাব', 'বার্ষিক নিরীক্ষিত আয়-ব্যয় বিবরণী', ''),
    ])
    + h('সমিতির বার্ষিক আয়-ব্যয় ও তহবিল ব্যবস্থাপনা')
    + block('html', '<div class="pks-resolution-slot"><strong>আয়ের খাতসমূহ:</strong> নতুন সদস্য ভর্তি ফি (৫০০/-), বার্ষিক নবায়ন ফি (১,০০০/-) ও আজীবন সদস্য চাঁদা ও অনুদান।</div><div class="pks-resolution-slot"><strong>ব্যয়ের খাতসমূহ:</strong> প্রবীণ স্বাস্থ্য ক্যাম্প, সাংগঠনিক সভা ও সেমিনার, দাপ্তরিক পরিচালনা, লিফলেট-প্রকাশনা ও জরুরি সদস্য সহায়তা।</div><div class="pks-resolution-slot"><strong>অডিট ও প্রতিবেদন:</strong> প্রতি অর্থবছর শেষে অর্থ সম্পাদকের তত্ত্বাবধানে নিরীক্ষিত বার্ষিক আয়-ব্যয়ের হিসাব সাধারণ সভায় উপস্থাপিত হয়।</div>')
    + btns(('সাধারণ সভা রেজোলিউশন', '/general-meeting-resolutions/'), ('মেম্বার বেনিফিট ও ফি', '/member-benefits/'), ('হোমপেজ', '/')),
)

page(
    'social-work',
    'সেবামূলক কাজ',
    'প্রবীণ স্বাস্থ্যসেবা ক্যাম্প, বৃক্ষরোপণ, প্রবীণ পাঠাগার ও ডিজিটাল সাক্ষরতা কার্যক্রম।',
    'সেবামূলক কাজ · SOCIAL WORK',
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
    + btns(('MOU সমঝোতা স্মারক', '/mou/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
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
    + block('shortcode', '[pks_member_table design="general" per_page="12"]')
    + btns(('শুধু সাধারণ সদস্য তালিকা', '/general-members/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('নির্বাহী কমিটি (২০২৫–২০২৬)', '/committee/'), ('মেম্বার বেনিফিট ও ফি', '/member-benefits/')),
)

page(
    'general-members',
    'সাধারণ সদস্যদের তালিকা (জেলাভিত্তিক)',
    'অনলাইন ফর্ম পূরণ করে অনুমোদিত সাধারণ ও আজীবন সদস্যদের ৬৪ জেলাভিত্তিক ডিরেক্টরি।',
    'সাধারণ সদস্যবৃন্দ · GENERAL MEMBERS',
    'meeting',
    stat_strip([
        ('৬৪ জেলা নেটওয়ার্ক', 'জেলা কমিটিসমূহের মতো সহজ ধাপে জেলা অনুযায়ী সদস্য তালিকা', ''),
        ('সাধারণ ও আজীবন সদস্য', 'যেকোনো জেলায় ক্লিক করলে সেই জেলার সদস্য তালিকা ও প্রোফাইল দেখায়', 'is-navy'),
        ('কমিটিতে অন্তর্ভুক্তি', 'সক্রিয় সাধারণ সদস্যরা জেলা ও কেন্দ্রীয় কমিটিতে যোগ্য হিসেবে যুক্ত হন', 'is-red'),
    ])
    + h('সাধারণ সদস্যদের ৬৪ জেলাভিত্তিক তালিকা ও প্রোফাইল')
    + p('জেলা কমিটিসমূহের (৬৪ জেলা) মতোই জেলা বেছে নিন বা জেলার নাম লিখুন, তারপর জেলায় ক্লিক করে নিচে ওই জেলার সাধারণ ও আজীবন সদস্যদের তালিকা এবং প্রোফাইল দেখুন:')
    + block('shortcode', '[pks_district_hub mode="members" default_tier="all" show_divisions="no" title="সাধারণ সদস্যদের জেলাভিত্তিক তালিকা" kicker="সিনিয়র-বান্ধব ৬৪ জেলা সদস্য ডিরেক্টরি · ৬৪ জেলা তালিকা"]')
    + btns(('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('নির্বাহী কমিটি (২০২৫–২০২৬)', '/committee/'))
    + block('shortcode', '[pks_member_map default_district="ঢাকা" title="বাংলাদেশ সদস্য মানচিত্র (৬৪ জেলা)" kicker="লাইভ ৩ডি বাংলাদেশ ম্যাপ · ৬৪ জেলা"]'),
)

page(
    'member-benefits',
    'সদস্যদের সুযোগ-সুবিধা',
    'তথ্য শীঘ্রই যুক্ত করা হবে।',
    'সদস্য নির্দেশিকা · MEMBER BENEFITS',
    'hero-1',
    p('এই পাতার তথ্য শীঘ্রই যুক্ত করা হবে।'),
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
    + btns(('মেম্বার বেনিফিট ও ফি দেখুন', '/member-benefits/'), ('সদস্য তালিকা দেখুন', '/general-members/')),
)

page(
    'membership-guide',
    'সদস্য হওয়ার নিয়মাবলি',
    'তথ্য শীঘ্রই যুক্ত করা হবে।',
    'সদস্য নির্দেশিকা · RULES & GUIDE',
    'notes',
    p('এই পাতার তথ্য শীঘ্রই যুক্ত করা হবে।'),
)

page(
    'membership-eligibility',
    'সদস্য হওয়ার যোগ্যতা',
    'তথ্য শীঘ্রই যুক্ত করা হবে।',
    'সদস্য নির্দেশিকা · ELIGIBILITY',
    'hero-1',
    p('এই পাতার তথ্য শীঘ্রই যুক্ত করা হবে।'),
)

page(
    'membership-fee',
    'সদস্যপদ ও নবায়ন ফি',
    'তথ্য শীঘ্রই যুক্ত করা হবে।',
    'সদস্য নির্দেশিকা · FEE & RENEWAL',
    'notes',
    p('এই পাতার তথ্য শীঘ্রই যুক্ত করা হবে।'),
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
    + block('html', '<div class="pks-whatsapp-banner"><div><h3>অফিসিয়াল WhatsApp কমিউনিটিতে যুক্ত হোন</h3><p>রেজিস্ট্রেশন ফর্ম বা হেল্প ডেস্কের মাধ্যমে আপনার হোয়াটসঅ্যাপ নম্বর যাচাই করে কমিউনিটিতে যোগ দিন (ডেমো নম্বর: +880 1711-XXXXXX)।</p></div><div><a class="pks-btn-white wp-block-button__link wp-element-button" href="/membership/" style="display:inline-block;padding:0.75rem 1.5rem;border-radius:999px;background:#FFFFFF;color:#9E1324;font-weight:800;text-decoration:none;">সদস্য নিবন্ধন ফর্ম</a></div></div>')
    + btns(('যোগাযোগ ও দপ্তর', '/contact/'), ('সদস্য নামের তালিকা', '/members/')),
)

page(
    'faq',
    'সাধারণ জিজ্ঞাসা (FAQ)',
    'সদস্য নিবন্ধন ফর্ম, ফি (১,৫০০/-), ১০ দফা দাবি ও সাংগঠনিক কাঠামো নিয়ে সচরাচর জিজ্ঞাসিত প্রশ্ন।',
    'সহায়তা কেন্দ্র · FAQ',
    'notes',
    faq('কোন কোন মেইন মেনু ও পেজ রয়েছে?', 'প্রতিষ্ঠান সম্পর্কে, রেজিস্ট্রেশন ডকুমেন্টস, গঠনতন্ত্র, লক্ষ্য ও উদ্দেশ্য, ভবিষ্যৎ কর্মপরিকল্পনা, প্রতিষ্ঠাতাগণ, নির্বাহী কমিটি, উপদেষ্টা কমিটি, বিভাগীয়/জেলা/উপজেলা/সিটি কমিটি, দশ দফা দাবী, রেজিস্ট্রেশন ফর্ম, ফটো ও ভিডিও গ্যালারি, নিউজ (টিভি নিউজ, নিউজপেপার ও অনলাইন পোর্টাল), নোটিশ বোর্ড, বার্ষিক পরিকল্পনা, সাধারণ সভা রেজোলিউশন, বার্ষিক আয়-ব্যয়ের হিসাব, MOU ও সেবামূলক কাজ।', True)
    + faq('সদস্য হওয়ার ফি কত ও কীভাবে পাঠাবো?', 'ভর্তি ফি ৫০০/- ও বার্ষিক ফি ১,০০০/-সহ সর্বমোট ১,৫০০/- টাকা বিকাশ, রকেট, ব্যাংক ট্রান্সফার বা নগদে পরিশোধ করে ফর্মের ধাপ ৩-এ প্রেরকের নম্বর/Transaction ID উল্লেখ করতে হবে।')
    + faq('আমার NID, PPO ও মোবাইল নম্বর কি পাবলিকলি দেখা যাবে?', 'না। ফর্মের সকল সংবেদনশীল তথ্য শুধুমাত্র অনুমোদিত অ্যাডমিনের কাছেই সুরক্ষিত থাকবে। পাবলিক প্রোফাইলে কেবল অনুমোদিত ৮টি তথ্য (সদস্য নম্বর, নাম, জন্মতারিখ, ঠিকানা, চাকরির ধরন, দপ্তর, সদস্যপদ ও ছবি) দেখানো হয়।')
    + faq('ফর্ম জমা দেওয়ার পর সদস্য নম্বর (Member ID) কীভাবে পাবো?', 'কেন্দ্রীয় অ্যাডমিন আপনার আবেদন যাচাই ও অনুমোদন করলে সিস্টেম থেকে স্বয়ংক্রিয়ভাবে ইউনিক সদস্য নম্বর (যেমন: PKS-2026-007) তৈরি হবে এবং আপনার পাবলিক প্রোফাইল পেজ সদস্য তালিকায় যুক্ত হয়ে যাবে।'),
)

contact_intro = group(
    h('যোগাযোগ', 1),
    'pks-contact-intro', 'wide',
)
contact_details = [
    ('location', 'ঠিকানা', 'বাড়ি ১২, রোড ৪<br>ধানমন্ডি, ঢাকা ১২০৯'),
    ('phone', 'মোবাইল নাম্বার', '+৮৮০ ১XXX-XXXXXX'),
    ('email', 'ইমেইল', 'contact@example.org'),
    ('facebook', 'ফেসবুক পেজ', 'পেনশনার কল্যাণ সমিতি'),
    ('group', 'ফেসবুক গ্রুপ', 'পেনশনার কল্যাণ কমিউনিটি'),
    ('whatsapp', 'হোয়াটসঅ্যাপ গ্রুপ', 'সদস্য যোগাযোগ গ্রুপ'),
]
contact_channels = group(''.join(
    group(h(title) + p(value), f'pks-contact-channel pks-contact-{icon}')
    for icon, title, value in contact_details
), 'pks-contact-grid', 'wide')
add(
    'contact',
    'যোগাযোগ',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের ঠিকানা, মোবাইল, ইমেইল ও সামাজিক যোগাযোগের তথ্য।',
    section(contact_intro + contact_channels, cls='section-band pks-contact-page'),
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
    + p('• পাবলিক সদস্য তালিকা (/general-members/): অ্যাডমিন অ্যাপ্রুভালের পর কেবল সদস্য নম্বর, নাম, অবসরকালীন পদবি ও দপ্তর, চাকরির ধরন, জেলা এবং প্রোফাইল ছবি প্রদর্শিত হয়।')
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
    ('govt-notice-pension-circular', 'সরকারি প্রজ্ঞাপন: অবসরপ্রাপ্ত সরকারি কর্মচারীদের পেনশন ও ভাতা হালনাগাদ', 'অর্থ মন্ত্রণালয়ের পেনশন সহজীকরণ, উৎসব ভাতা ও ইলেকট্রনিক ফান্ড ট্রান্সফার (EFT) সংক্রান্ত সরকারি পরিপত্র।', 'govt-notices', 'notes', 'অর্থ বিভাগের প্রজ্ঞাপন অনুযায়ী অবসরপ্রাপ্ত সরকারি কর্মকর্তা-কর্মচারীদের মাসিক পেনশন ও উৎসব ভাতা সরাসরি EFT-এর মাধ্যমে প্রেরণ এবং পেনশনভোগীদের জীবনসংক্রান্ত তথ্য (Life Verification) ডিজিটাল পদ্ধতিতে হালনাগাদের নির্দেশনা জারি করা হয়েছে।'),
    ('govt-notice-dss-registration', 'সরকারি পরিপত্র: সমাজসেবা অধিদপ্তর ও প্রবীণ নাগরিক কল্যাণ নির্দেশিকা', 'সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধিত সংগঠন ও প্রবীণ নাগরিকদের সেবা সহজীকরণ সংক্রান্ত সরকারি বিজ্ঞপ্তি।', 'govt-notices', 'discussion', 'গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তর কর্তৃক প্রবীণ নাগরিকদের স্বাস্থ্যসেবা, সামাজিক নিরাপত্তা ও নিবন্ধিত কল্যাণ সমিতিসমূহের বার্ষিক প্রতিবেদন দাখিল সংক্রান্ত হালনাগাদ সরকারি পরিপত্র।'),
    ('govt-notice-medical-allowance', 'সরকারি গেজেট: ৬৫+ বয়সী পেনশনারদের চিকিৎসা ও পারিবারিক পেনশন নির্দেশনা', 'অবসরপ্রাপ্ত প্রবীণ নাগরিকদের চিকিৎসা ভাতা ও পারিবারিক পেনশন সুরক্ষা সংক্রান্ত সরকারি প্রজ্ঞাপন।', 'govt-notices', 'meeting', 'সরকারি নির্দেশনা অনুযায়ী ৬৫ বছর ও তদূর্ধ্ব বয়সের পেনশনারদের চিকিৎসা ভাতা সমন্বয় ও পারিবারিক পেনশন উত্তরাধিকারীদের কাগজপত্র যাচাই সংক্রান্ত প্রজ্ঞাপন প্রকাশিত হয়েছে।'),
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
        + btns(('দশ দফা দাবী দেখুন', '/our-advocacy/'), ('মূল লিফলেট (PDF)', '/leaflet/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/'))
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
            (f'EC-{cidx:02d}', 'সদস্য নং', 'is-navy'),
            (role_short, 'নির্বাহী পদবি', ''),
            ('কেন্দ্রীয় দপ্তর, ঢাকা', 'কার্যক্ষেত্র', 'is-red'),
        ])
        + group(
            p('নির্বাহী কমিটি ২০২৫–২০২৬ · EXECUTIVE PORTFOLIO', 'eyebrow')
            + h('দায়িত্ব ও দাপ্তরিক পরিচিতি')
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্য নং:</strong> EC-{cidx:02d}</li><li><strong>পদবি ও নাম:</strong> {esc(title)}</li><li><strong>দায়িত্বের পরিধি:</strong> {esc(summary)}</li><li><strong>যোগাযোগ (ডেমো):</strong> {esc(phone)}</li><li><strong>পরিষদ মেয়াদ:</strong> ২০২৫–২০২৬ (কেন্দ্রীয় নির্বাহী কমিটি)</li></ul>'),
            'pks-ice-card',
        )
        + btns(('নির্বাহী কমিটি তালিকা', '/committee/'), ('যোগাযোগ', '/contact/'))
    )
    extra_roles = f'কেন্দ্রীয় নির্বাহী কমিটি · {role_short}'
    if slug == 'president':
        extra_roles = 'কেন্দ্রীয় নির্বাহী কমিটি · প্রতিষ্ঠাতা ও কেন্দ্রীয় সভাপতি'
    elif slug == 'general-secretary':
        extra_roles = 'কেন্দ্রীয় নির্বাহী কমিটি · প্রতিষ্ঠাতা ও সাধারণ সম্পাদক'
    add(
        slug,
        title,
        summary,
        content,
        'pks_profile',
        image=image,
        member_group=['committee', 'member'],
        meta={
            '_pks_member_no': f'EC-{cidx:02d}',
            '_pks_member_name_bn': title,
            '_pks_member_present_addr': 'কেন্দ্রীয় দপ্তর, ঢাকা',
            '_pks_member_district': 'ঢাকা',
            '_pks_member_division': 'ঢাকা',
            '_pks_member_employer': summary.split('।')[0],
            '_pks_member_service_type': 'কেন্দ্রীয় পরিষদ',
            '_pks_member_tier': role_short,
            '_pks_extra_roles': extra_roles,
        },
    )

# ---------------------------------------------------------------------------
# 5b. প্রতিষ্ঠাতা (Founders — ৪টি স্বতন্ত্র প্রোফাইল পেজ) ও উপদেষ্টা পরিষদ (৪টি স্বতন্ত্র পেজ)
# ---------------------------------------------------------------------------
founder_profiles = [
    ('founder-president', 'লেঃ কমান্ডার এসএম মনিরুল ইসলাম (অব: বি এন)', 'প্রতিষ্ঠাতা ও কেন্দ্রীয় সভাপতি · বাংলাদেশ নৌবাহিনী (অবসরপ্রাপ্ত)', 'member-m1', 'FN-01', '1', 'প্রতিষ্ঠাতা ও কেন্দ্রীয় সভাপতি', 'বাংলাদেশ নৌবাহিনী (অবসরপ্রাপ্ত)', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল উদ্যোক্তা, কেন্দ্রীয় নীতিনির্ধারণ এবং ১০ দফা ন্যায্য দাবি আন্দোলনের প্রধান সমন্বয়ক।', 'Military'),
    ('founder-general-secretary', 'প্রকৌশলী এমএইচ রশিদ', 'প্রতিষ্ঠাতা ও সাধারণ সম্পাদক · অবসরপ্রাপ্ত প্রকৌশলী', 'member-m2', 'FN-02', '2', 'প্রতিষ্ঠাতা ও সাধারণ সম্পাদক', 'অবসরপ্রাপ্ত প্রকৌশলী (সরকারি ও স্বায়ত্তশাসিত)', 'কেন্দ্রীয় দপ্তর পরিচালনা, গঠনতন্ত্র প্রণয়ন ও সারাদেশের সদস্য নিবন্ধন সমন্বয়।', 'Civilian'),
    ('founder-co-founder', 'ব্রিগেডিয়ার জেনারেল (অব:) ও জ্যেষ্ঠ প্রতিনিধি (স্লট)', 'সহ-প্রতিষ্ঠাতা ও নীতি সমন্বয়ক · বাংলাদেশ সশস্ত্র বাহিনী ও বেসামরিক প্রশাসন', 'member-m3', 'FN-03', '2', 'সহ-প্রতিষ্ঠাতা ও নীতি সমন্বয়ক', 'বাংলাদেশ সশস্ত্র বাহিনী ও বেসামরিক প্রশাসন', 'সামরিক-বেসামরিক পেনশনার ঐক্য এবং “Same Grade Same Pension ২০২৮” নীতি সমন্বয়।', 'Military'),
    ('founder-finance-advisor', 'সাবেক মহাপরিচালক ও হিসাব কর্মকর্তা (স্লট)', 'প্রতিষ্ঠাতা অর্থ ও নিরীক্ষা উপদেষ্টা · মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয়', 'member-m4', 'FN-04', '3', 'অর্থ ও নিরীক্ষা উপদেষ্টা', 'মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয় (অব.)', 'বাজেট স্বচ্ছতা, আনুতোষিক হিসাব ও পেনশনবিধি-১৯৯৪ বিশ্লেষণ।', 'Civilian'),
]

for f_slug, f_name, f_summary, f_img, f_no, f_tier, f_role, f_dept, f_bio, f_srv in founder_profiles:
    f_groups = ['founder', 'member']
    f_extra = f'{f_role} · কেন্দ্রীয় নির্বাহী কমিটি' if f_no in ('FN-01', 'FN-02') else f_role
    f_content = (
        stat_strip([
            (f_no, 'সদস্য নং', 'is-navy'),
            (f_role, 'প্রতিষ্ঠাতা পদমর্যাদা', 'is-red' if f_tier == '1' else ''),
            ('স্তর ০' + f_tier, 'সাংগঠনিক স্তর', ''),
        ])
        + group(
            p('প্রতিষ্ঠাতা সদস্য পরিচিতি · FOUNDING PORTFOLIO', 'eyebrow')
            + h('প্রতিষ্ঠাতার জীবনবৃত্তান্ত ও সাংগঠনিক অবদান')
            + p(esc(f_bio))
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্য নং:</strong> {esc(f_no)}</li><li><strong>নাম / পদ:</strong> {esc(f_name)}</li><li><strong>সাংগঠনিক ভূমিকা:</strong> {esc(f_role)}</li><li><strong>সাবেক কর্মক্ষেত্র:</strong> {esc(f_dept)}</li><li><strong>অবস্থান ও কার্যক্ষেত্র:</strong> কেন্দ্রীয় সচিবালয়, ঢাকা ও দেশব্যাপী সমন্বয়</li></ul>'),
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
        member_group=f_groups,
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
            '_pks_extra_roles': f_extra,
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
            (a_no, 'সদস্য নং', 'is-navy'),
            (a_role, 'উপদেষ্টা ক্ষেত্র', 'is-red' if a_no == 'AD-01' else ''),
            ('উপদেষ্টা পর্ষদ', 'কেন্দ্রীয় পরামর্শক পরিষদ', ''),
        ])
        + group(
            p('উপদেষ্টা পরিষদ পরিচিতি · ADVISORY PORTFOLIO', 'eyebrow')
            + h('অভিজ্ঞতা ও পরামর্শ ক্ষেত্র')
            + p(esc(a_bio))
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্য নং:</strong> {esc(a_no)}</li><li><strong>নাম / পদবি:</strong> {esc(a_name)}</li><li><strong>পরামর্শ ক্ষেত্র:</strong> {esc(a_role)}</li><li><strong>সাবেক কর্মক্ষেত্র:</strong> {esc(a_dept)}</li></ul>'),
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
        member_group=['advisory', 'member'],
        meta={
            '_pks_member_no': a_no,
            '_pks_member_name_bn': a_name,
            '_pks_member_present_addr': a_dept,
            '_pks_member_district': 'ঢাকা',
            '_pks_member_division': 'ঢাকা',
            '_pks_member_employer': a_bio,
            '_pks_member_service_type': a_srv,
            '_pks_member_tier': a_role,
            '_pks_extra_roles': a_role,
        },
    )

# ---------------------------------------------------------------------------
# 5c. আঞ্চলিক নেটওয়ার্ক প্রোফাইল (বিভাগীয় ৮টি, জেলা ১৬টি নমুনা, সিটি কর্পোরেশন ৮টি)
# ---------------------------------------------------------------------------
regional_entries = [
    # Divisional (8 divisions)
    ('div-dhaka', 'মোঃ কামাল উদ্দিন আহমেদ', 'বিভাগীয় সমন্বয়ক · ঢাকা বিভাগ (১৩ জেলা)', 'member-m1', 'divisional', 'DIV-01', 'ঢাকা বিভাগ', 'ঢাকা', 'ঢাকা', 'প্রাক্তন যুগ্মসচিব · জনপ্রশাসন (অব.)', 'ঢাকা, গাজীপুর, নারায়ণগঞ্জ ও বৃহত্তর মধ্যাঞ্চল সমন্বয়', '/divisional-committees/'),
    ('div-chattogram', 'অধ্যাপক ডাঃ রফিকুল আলম', 'বিভাগীয় সমন্বয়ক · চট্টগ্রাম বিভাগ (১১ জেলা)', 'member-m2', 'divisional', 'DIV-02', 'চট্টগ্রাম বিভাগ', 'চট্টগ্রাম', 'চট্টগ্রাম', 'সাবেক সিভিল সার্জন · স্বাস্থ্য অধিদপ্তর', 'বৃহত্তর চট্টগ্রাম, কুমিল্লা, ফেনী ও পার্বত্য জেলা সমন্বয়', '/divisional-committees/'),
    ('div-rajshahi', 'প্রকৌশলী মোঃ আনিসুর রহমান', 'বিভাগীয় সমন্বয়ক · রাজশাহী বিভাগ (৮ জেলা)', 'member-m3', 'divisional', 'DIV-03', 'রাজশাহী বিভাগ', 'রাজশাহী', 'রাজশাহী', 'সাবেক প্রধান প্রকৌশলী · এলজিইডি', 'বরেন্দ্র ও উত্তরাঞ্চলীয় জেলাগুলোর সাংগঠনিক সমন্বয়', '/divisional-committees/'),
    ('div-khulna', 'মিসেস হোসনেয়ারা চৌধুরী', 'বিভাগীয় সমন্বয়ক · খুলনা বিভাগ (১০ জেলা)', 'member-f1', 'divisional', 'DIV-04', 'খুলনা বিভাগ', 'খুলনা', 'খুলনা', 'সাবেক অধ্যক্ষ · সরকারি মহিলা কলেজ', 'দক্ষিণ-পশ্চিমাঞ্চলের প্রবীণ হেলথ ক্যাম্প ও সদস্য নিবন্ধন', '/divisional-committees/'),
    ('div-sylhet', 'কর্ণেল (অব.) মোঃ নজরুল ইসলাম', 'বিভাগীয় সমন্বয়ক · সিলেট বিভাগ (৪ জেলা)', 'member-m4', 'divisional', 'DIV-05', 'সিলেট বিভাগ', 'সিলেট', 'সিলেট', 'বাংলাদেশ সেনাবাহিনী (অবসরপ্রাপ্ত)', 'সিলেট ও হাওর অঞ্চলের পেনশনার সহায়তা ডেস্ক', '/divisional-committees/'),
    ('div-barishal', 'মিসেস রেহানা পারভীন', 'বিভাগীয় সমন্বয়ক · বরিশাল বিভাগ (৬ জেলা)', 'member-f2', 'divisional', 'DIV-06', 'বরিশাল বিভাগ', 'বরিশাল', 'বরিশাল', 'কৃষি ও সমবায় অধিদপ্তর (অব.)', 'উপকূলীয় জেলা শাখা গঠন ও পারিবারিক পেনশন সহায়তা', '/divisional-committees/'),
    ('div-rangpur', 'মোঃ মোস্তাফিজুর রহমান', 'বিভাগীয় সমন্বয়ক · রংপুর বিভাগ (৮ জেলা)', 'member-m1', 'divisional', 'DIV-07', 'রংপুর বিভাগ', 'রংপুর', 'রংপুর', 'মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয় (অব.)', 'রংপুর, দিনাজপুর ও উত্তরাঞ্চলীয় জেলাগুলোর সমন্বয়', '/divisional-committees/'),
    ('div-mymensingh', 'ডাঃ জাকিয়া সুলতানা', 'বিভাগীয় সমন্বয়ক · ময়মনসিংহ বিভাগ (৪ জেলা)', 'member-f3', 'divisional', 'DIV-08', 'ময়মনসিংহ বিভাগ', 'ময়মনসিংহ', 'ময়মনসিংহ', 'মেডিকেল অফিসার ও সমাজকল্যাণ (অব.)', 'ময়মনসিংহ, জামালপুর, শেরপুর ও নেত্রকোণা সমন্বয়', '/divisional-committees/'),

    # District Coordinators (16 representatives across all 8 divisions)
    ('dist-dhaka', 'মোঃ সাইফুল ইসলাম খান', 'জেলা সমন্বয়ক · ঢাকা জেলা', 'member-m2', 'district', 'DST-01', 'ঢাকা জেলা', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত উপসচিব · অর্থ মন্ত্রণালয়', 'ঢাকা মহানগর ও জেলা সদস্য নিবন্ধন ডেস্ক', '/branches/'),
    ('dist-gazipur', 'মোঃ সিরাজুল ইসলাম মোল্লা', 'জেলা সমন্বয়ক · গাজীপুর জেলা', 'member-m3', 'district', 'DST-02', 'গাজীপুর জেলা', 'গাজীপুর', 'ঢাকা', 'মাধ্যমিক শিক্ষা কর্মকর্তা (অব.)', 'গাজীপুর সদর, টঙ্গী ও কালীগঞ্জ শাখা সমন্বয়', '/branches/'),
    ('dist-narayanganj', 'মোঃ মোশাররফ হোসেন ভূঁইয়া', 'জেলা সমন্বয়ক · নারায়ণগঞ্জ জেলা', 'member-m1', 'district', 'DST-03', 'নারায়ণগঞ্জ জেলা', 'নারায়ণগঞ্জ', 'ঢাকা', 'সড়ক ও জনপথ অধিদপ্তর (অব.)', 'চাষাঢ়া ও ফতুল্লা প্রবীণ হেল্প ডেস্ক', '/branches/'),
    ('dist-tangail', 'মেজর (অব.) মোঃ কামরুজ্জামান', 'জেলা সমন্বয়ক · টাঙ্গাইল জেলা', 'member-m4', 'district', 'DST-04', 'টাঙ্গাইল জেলা', 'টাঙ্গাইল', 'ঢাকা', 'বাংলাদেশ সেনাবাহিনী (অবসরপ্রাপ্ত)', 'টাঙ্গাইল জেলা সামরিক-বেসামরিক সমন্বয়', '/branches/'),
    ('dist-chattogram', 'ডাঃ এ.কে.এম. মোজাম্মেল হক', 'জেলা সমন্বয়ক · চট্টগ্রাম জেলা', 'member-m2', 'district', 'DST-05', 'চট্টগ্রাম জেলা', 'চট্টগ্রাম', 'চট্টগ্রাম', 'চট্টগ্রাম মেডিকেল কলেজ হাসপাতাল (অব.)', 'খুলশী ও আগ্রাবাদ আঞ্চলিক প্রবীণ ডেস্ক', '/branches/'),
    ('dist-cumilla', 'অধ্যাপক মোঃ মজিবুর রহমান', 'জেলা সমন্বয়ক · কুমিল্লা জেলা', 'member-m3', 'district', 'DST-06', 'কুমিল্লা জেলা', 'কুমিল্লা', 'চট্টগ্রাম', 'সরকারি ভিক্টোরিয়া কলেজ (অব.)', 'কান্দিরপাড় ও কোতয়ালী শাখা কার্যক্রম', '/branches/'),
    ('dist-noakhali', 'মিসেস রোকেয়া খাতুন', 'জেলা সমন্বয়ক · নোয়াখালী জেলা', 'member-f3', 'district', 'DST-07', 'নোয়াখালী জেলা', 'নোয়াখালী', 'চট্টগ্রাম', 'পরিবার পরিকল্পনা অধিদপ্তর (অব.)', 'মাইজদী ও বৃহত্তর নোয়াখালী জেলা সমন্বয়', '/branches/'),
    ('dist-coxsbazar', 'লেঃ কর্নেল (অব.) এ.এস.এম. মুস্তাফিজ', 'জেলা সমন্বয়ক · কক্সবাজার জেলা', 'member-m2', 'district', 'DST-08', 'কক্সবাজার জেলা', 'কক্সবাজার', 'চট্টগ্রাম', 'বাংলাদেশ সেনাবাহিনী (অব.)', 'উপকূলীয় জেলা শাখা ও স্বাস্থ্য ক্যাম্প', '/branches/'),
    ('dist-rajshahi', 'অধ্যাপক মোঃ শামসুল আলম', 'জেলা সমন্বয়ক · রাজশাহী জেলা', 'member-m3', 'district', 'DST-09', 'রাজশাহী জেলা', 'রাজশাহী', 'রাজশাহী', 'রাজশাহী কলেজ ও শিক্ষা ক্যাডার (অব.)', 'উপশহর ও পদ্মা পাড় প্রবীণ ক্লাব সমন্বয়', '/branches/'),
    ('dist-bogura', 'প্রকৌশলী মোঃ আব্দুল হাই', 'জেলা সমন্বয়ক · বগুড়া জেলা', 'member-m4', 'district', 'DST-10', 'বগুড়া জেলা', 'বগুড়া', 'রাজশাহী', 'বরেন্দ্র উন্নয়ন কর্তৃপক্ষ (অব.)', 'সাতমাথা ও জেলা সদস্য সংগ্রহ কেন্দ্র', '/branches/'),
    ('dist-khulna', 'মোঃ মতিউর রহমান শেখ', 'জেলা সমন্বয়ক · খুলনা জেলা', 'member-m1', 'district', 'DST-11', 'খুলনা জেলা', 'খুলনা', 'খুলনা', 'বাংলাদেশ পাটকল কর্পোরেশন (অব.)', 'খালিশপুর ও খুলনা মহানগর শাখা সমন্বয়', '/branches/'),
    ('dist-jashore', 'মিসেস রাবেয়া খাতুন', 'জেলা সমন্বয়ক · যশোর জেলা', 'member-f2', 'district', 'DST-12', 'যশোর জেলা', 'যশোর', 'খুলনা', 'সরকারি মহিলা কলেজ, যশোর (অব.)', 'যশোর জেলা প্রবীণ কল্যাণ ও রেশন দাবি', '/branches/'),
    ('dist-sylhet', 'অধ্যাপক মোঃ তফাজ্জল হোসেন', 'জেলা সমন্বয়ক · সিলেট জেলা', 'member-m2', 'district', 'DST-13', 'সিলেট জেলা', 'সিলেট', 'সিলেট', 'এমসি কলেজ, সিলেট (অবসরপ্রাপ্ত)', 'জিন্দাবাজার ও সিলেট জেলা সমন্বয়', '/branches/'),
    ('dist-barishal', 'মোঃ শহীদুল হক মৃধা', 'জেলা সমন্বয়ক · বরিশাল জেলা', 'member-m3', 'district', 'DST-14', 'বরিশাল জেলা', 'বরিশাল', 'বরিশাল', 'স্থানীয় সরকার প্রকৌশল অধিদপ্তর (অব.)', 'বাংলাবাজার ও বরিশাল জেলা শাখা', '/branches/'),
    ('dist-rangpur', 'মিসেস নাজমা বেগম', 'জেলা সমন্বয়ক · রংপুর জেলা', 'member-f1', 'district', 'DST-15', 'রংপুর জেলা', 'রংপুর', 'রংপুর', 'সরকারি বালিকা বিদ্যালয়, রংপুর (অব.)', 'ধাপ এলাকা ও রংপুর জেলা শাখা', '/branches/'),
    ('dist-mymensingh', 'মোঃ আব্দুল লতিফ আকন্দ', 'জেলা সমন্বয়ক · ময়মনসিংহ জেলা', 'member-m4', 'district', 'DST-16', 'ময়মনসিংহ জেলা', 'ময়মনসিংহ', 'ময়মনসিংহ', 'বাংলাদেশ কৃষি বিশ্ববিদ্যালয় (অব.)', 'চরপাড়া ও ময়মনসিংহ জেলা সমন্বয়', '/branches/'),

    # North City Corporation Committee (DNCC - 6 Zone Coordinators & Members)
    ('ccn-uttara-shafiq', 'ব্রিগেডিয়ার জেনারেল (অব.) কে.এম. শফিক', 'সমন্বয়ক · উত্তর সিটি কর্পোরেশন (উত্তরা জোন)', 'member-m1', 'citycorp-north', 'CCN-01', 'উত্তর সিটি · উত্তরা জোন', 'ঢাকা', 'ঢাকা', 'বাংলাদেশ সেনাবাহিনী (অবসরপ্রাপ্ত)', 'উত্তরা সেক্টর ১–১৪ প্রবীণ ক্লাব ও হেল্প ডেস্ক', '/north-city-corporation/'),
    ('ccn-mirpur-faruque', 'মোঃ ফারুক আহমেদ পাটোয়ারী', 'সদস্য ও সমন্বয়ক · উত্তর সিটি (মিরপুর জোন)', 'member-m2', 'citycorp-north', 'CCN-02', 'উত্তর সিটি · মিরপুর জোন', 'ঢাকা', 'ঢাকা', 'তিতাস গ্যাস ও জ্বালানি বিভাগ (অব.)', 'মিরপুর-১০, পল্লবী ও কাজীপাড়া সদস্য সমন্বয়', '/north-city-corporation/'),
    ('ccn-gulshan-rowshan', 'বেগম রওশন আরা চৌধুরী', 'সদস্য ও সমন্বয়ক · উত্তর সিটি (গুলশান-বনানী)', 'member-f1', 'citycorp-north', 'CCN-03', 'উত্তর সিটি · গুলশান-বনানী', 'ঢাকা', 'ঢাকা', 'বাংলাদেশ ব্যাংক (অবসরপ্রাপ্ত মহাব্যবস্থাপক)', 'গুলশান, বনানী ও বারিধারা প্রবীণ স্বাস্থ্য ডেস্ক', '/north-city-corporation/'),
    ('ccn-mohammadpur-habib', 'ডাঃ হাবিবুর রহমান মোল্লা', 'সদস্য · উত্তর সিটি (মোহাম্মদপুর জোন)', 'member-m3', 'citycorp-north', 'CCN-04', 'উত্তর সিটি · মোহাম্মদপুর', 'ঢাকা', 'ঢাকা', 'স্বাস্থ্য অধিদপ্তর (অবসরপ্রাপ্ত সিভিল সার্জন)', 'মোহাম্মদপুর, আদাবর ও শ্যামলী ফ্রি মেডিকেল ক্যাম্প', '/north-city-corporation/'),
    ('ccn-badda-nazrul', 'অধ্যাপক মোঃ নজরুল ইসলাম', 'সদস্য · উত্তর সিটি (বাড্ডা-ভাটারা জোন)', 'member-m4', 'citycorp-north', 'CCN-05', 'উত্তর সিটি · বাড্ডা-ভাটারা', 'ঢাকা', 'ঢাকা', 'মাধ্যমিক ও উচ্চশিক্ষা অধিদপ্তর (অব.)', 'বাড্ডা, রামপুরা ও ভাটারা ডিজিটাল পেনশন সহায়তা', '/north-city-corporation/'),
    ('ccn-kafrul-salma', 'মিসেস সালমা পারভীন', 'সদস্য · উত্তর সিটি (কাফরুল ও ক্যান্টনমেন্ট)', 'member-f2', 'citycorp-north', 'CCN-06', 'উত্তর সিটি · কাফরুল জোন', 'ঢাকা', 'ঢাকা', 'সামরিক ভূমি ও সেনানিবাস অধিদপ্তর (অব.)', 'কাফরুল, ইব্রাহিমপুর ও মিরপুর-১৪ প্রবীণ কেন্দ্র', '/north-city-corporation/'),

    # South City Corporation Committee (DSCC - 6 Zone Coordinators & Members)
    ('ccs-dhanmondi-mahmudul', 'প্রকৌশলী মোঃ মাহমুদুল হাসান', 'সমন্বয়ক · দক্ষিণ সিটি কর্পোরেশন (ধানমন্ডি জোন)', 'member-m2', 'citycorp-south', 'CCS-01', 'দক্ষিণ সিটি · ধানমন্ডি জোন', 'ঢাকা', 'ঢাকা', 'পূর্ত ও নগর উন্নয়ন বিভাগ (অব.)', 'ধানমন্ডি, কলাবাগান ও ঝিগাতলা প্রবীণ সমন্বয়', '/south-city-corporation/'),
    ('ccs-motijheel-jalal', 'মোঃ জালাল উদ্দিন খান', 'সদস্য ও সমন্বয়ক · দক্ষিণ সিটি (মতিঝিল জোন)', 'member-m1', 'citycorp-south', 'CCS-02', 'দক্ষিণ সিটি · মতিঝিল জোন', 'ঢাকা', 'ঢাকা', 'মহাহিসাব নিরীক্ষক ও নিয়ন্ত্রক কার্যালয় (অব.)', 'মতিঝিল, দিলকুশা ও আরামবাগ পেনশন অডিট সহায়তা', '/south-city-corporation/'),
    ('ccs-ramna-dilruba', 'মিসেস দিলরুবা ইয়াসমিন', 'সদস্য ও সমন্বয়ক · দক্ষিণ সিটি (রমনা-শাহবাগ)', 'member-f3', 'citycorp-south', 'CCS-03', 'দক্ষিণ সিটি · রমনা-শাহবাগ', 'ঢাকা', 'ঢাকা', 'জনপ্রশাসন মন্ত্রণালয় (অবসরপ্রাপ্ত উপসচিব)', 'রমনা পার্ক প্রাতঃভ্রমণ ক্লাব ও প্রবীণ পাঠাগার', '/south-city-corporation/'),
    ('ccs-wari-ashraf', 'মোঃ আশরাফুল আলম', 'সদস্য · দক্ষিণ সিটি (ওয়ারী ও পুরান ঢাকা)', 'member-m4', 'citycorp-south', 'CCS-04', 'দক্ষিণ সিটি · ওয়ারী-পুরান ঢাকা', 'ঢাকা', 'ঢাকা', 'বাংলাদেশ ডাক বিভাগ (অবসরপ্রাপ্ত পরিচালক)', 'ওয়ারী, সূত্রাপুর ও গেন্ডারিয়া মহানগর সদস্য ডেস্ক', '/south-city-corporation/'),
    ('ccs-lalbagh-khorshed', 'হাজী মোঃ খোরশেদ আলম', 'সদস্য · দক্ষিণ সিটি (লালবাগ-আজিমপুর)', 'member-m3', 'citycorp-south', 'CCS-05', 'দক্ষিণ সিটি · লালবাগ জোন', 'ঢাকা', 'ঢাকা', 'ভূমি রেকর্ড ও জরিপ অধিদপ্তর (অব.)', 'লালবাগ, আজিমপুর ও চকবাজার পারিবারিক পেনশন ডেস্ক', '/south-city-corporation/'),
    ('ccs-khilgaon-rehana', 'মিসেস রেহানা সুলতানা', 'সদস্য · দক্ষিণ সিটি (খিলগাঁও-সবুজবাগ)', 'member-f1', 'citycorp-south', 'CCS-06', 'দক্ষিণ সিটি · খিলগাঁও জোন', 'ঢাকা', 'ঢাকা', 'বাংলাদেশ রেলওয়ে (অবসরপ্রাপ্ত)', 'খিলগাঁও, বাসাবো ও মুগদা প্রবীণ কল্যাণ ইউনিট', '/south-city-corporation/'),

    # Other Divisional City Corporation Committees
    ('cc-chattogram', 'মিসেস নাসরিন সুলতানা', 'সমন্বয়ক · চট্টগ্রাম সিটি কর্পোরেশন', 'member-f1', 'citycorp', 'CC-01', 'চট্টগ্রাম সিটি', 'চট্টগ্রাম', 'চট্টগ্রাম', 'বাংলাদেশ বেসামরিক হিসাব ও কোষাগার', 'খুলশী, আগ্রাবাদ ও হালিশহর মহানগর কেন্দ্র', '/city-corporation-committees/'),
    ('cc-gazipur-narayanganj', 'মোঃ জাহাঙ্গীর আলম সরকার', 'সমন্বয়ক · গাজীপুর ও নারায়ণগঞ্জ সিটি', 'member-m3', 'citycorp', 'CC-02', 'গাজীপুর-নারায়ণগঞ্জ সিটি', 'গাজীপুর', 'ঢাকা', 'টেলিকম ও ডাক বিভাগ (অব.)', 'গাজীপুর ও নারায়ণগঞ্জ মহানগর সদস্য সহায়তা', '/city-corporation-committees/'),
    ('cc-rajshahi', 'অধ্যাপক মোঃ বজলুর রহমান', 'সমন্বয়ক · রাজশাহী সিটি কর্পোরেশন', 'member-m4', 'citycorp', 'CC-03', 'রাজশাহী সিটি', 'রাজশাহী', 'রাজশাহী', 'রাজশাহী বিশ্ববিদ্যালয় (অবসরপ্রাপ্ত)', 'উপশহর ও মহানগর ওয়ার্ড হেল্প ডেস্ক', '/city-corporation-committees/'),
    ('cc-khulna', 'মিসেস তাহমিনা পারভীন', 'সমন্বয়ক · খুলনা সিটি কর্পোরেশন', 'member-f2', 'citycorp', 'CC-04', 'খুলনা সিটি', 'খুলনা', 'খুলনা', 'সমাজকল্যাণ ও নারী উন্নয়ন (অব.)', 'খালিশপুর ও সোনাডাঙ্গা মহানগর ইউনিট', '/city-corporation-committees/'),
    ('cc-sylhet-cumilla', 'স্কোয়াড্রন লিডার (অব.) কাজী শামীম', 'সমন্বয়ক · সিলেট ও কুমিল্লা সিটি', 'member-m2', 'citycorp', 'CC-05', 'সিলেট-কুমিল্লা সিটি', 'সিলেট', 'সিলেট', 'বাংলাদেশ বিমান বাহিনী (অব.)', 'সিলেট ও কুমিল্লা মহানগর সমন্বয় ডেস্ক', '/city-corporation-committees/'),
    ('cc-barishal-rangpur-mym', 'মোঃ আব্দুল ওয়াহাব মণ্ডল', 'সমন্বয়ক · বরিশাল, রংপুর ও ময়মনসিংহ সিটি', 'member-m3', 'citycorp', 'CC-06', 'বরিশাল-রংপুর-ময়মনসিংহ', 'বরিশাল', 'বরিশাল', 'শিক্ষা ও স্থানীয় সরকার প্রশাসন (অব.)', 'মহানগর প্রবীণ ক্লাব, পাঠাগার ও ePPO সহায়তা', '/city-corporation-committees/'),
]

for r_slug, r_name, r_summary, r_img, r_group, r_no, r_badge, r_dist, r_div, r_dept, r_scope, r_back in regional_entries:
    r_content = (
        stat_strip([
            (r_no, 'সদস্য নং', 'is-navy'),
            (r_badge, 'দায়িত্বপ্রাপ্ত অঞ্চল', 'is-red'),
            (r_div + ' বিভাগ', 'সাংগঠনিক বিভাগ', ''),
        ])
        + group(
            p('আঞ্চলিক কমিটি পরিচিতি · REGIONAL PORTFOLIO', 'eyebrow')
            + h('দায়িত্ব ও কর্মপরিধি')
            + p(esc(r_scope))
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্য নং:</strong> {esc(r_no)}</li><li><strong>সমন্বয়কের নাম:</strong> {esc(r_name)}</li><li><strong>দায়িত্বপ্রাপ্ত অঞ্চল:</strong> {esc(r_badge)} ({esc(r_dist)}, {esc(r_div)} বিভাগ)</li><li><strong>সাবেক কর্মক্ষেত্র:</strong> {esc(r_dept)}</li><li><strong>কার্যক্রম:</strong> {esc(r_scope)}</li></ul>'),
            'pks-ice-card',
        )
        + btns(('← তালিকায় ফিরুন', r_back), ('নির্বাহী কমিটি', '/committee/'), ('যোগাযোগ', '/contact/'))
    )
    add(
        r_slug,
        r_name,
        r_summary,
        r_content,
        'pks_profile',
        image=r_img,
        member_group=[r_group, 'member'],
        meta={
            '_pks_member_no': r_no,
            '_pks_member_name_bn': r_name,
            '_pks_member_present_addr': r_scope,
            '_pks_member_district': r_dist,
            '_pks_member_division': r_div,
            '_pks_member_employer': r_dept,
            '_pks_member_service_type': 'আঞ্চলিক সমন্বয়',
            '_pks_member_tier': r_badge,
            '_pks_extra_roles': r_summary,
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
    ('member-mustafiz-coxsbazar', 'Md. Abul Kashem', 'আজীবন সদস্য · কলাতলী রোড, কক্সবাজার · বাংলাদেশ পল্লী বিদ্যুতায়ন বোর্ড (অব.)', 'member-m4', 'PKS-2026-022', 'হাজী মোঃ আবুল কাশেম', '1956-12-20', 'হোটেল-মোটেল জোন সংলগ্ন, কক্সবাজার', 'কক্সবাজার', 'চট্টগ্রাম', 'বাংলাদেশ পল্লী বিদ্যুতায়ন বোর্ড (অবসরপ্রাপ্ত)', 'Civilian', 'আজীবন সদস্য (Life Member)'),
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
        + btns(('← সাধারণ সদস্যদের জেলাভিত্তিক তালিকা', '/general-members/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/'))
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
    + btns(('← সদস্য তালিকায় ফিরুন', '/general-members/')),
    'pks_profile',
    image='hero-1',
    member_group='member',
    status='pending',
    meta={
        '_pks_member_no': 'PKS-2026-099',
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
    img_key = item.get('image') or ''
    avatar_url = f'/wp-content/uploads/2026/12/{img_key}.jpg' if img_key.startswith('member-') else ''
    entry = {
        'title': item['title'],
        'summary': item['summary'],
        'type': type_labels.get(item['kind'], 'পাতা'),
        'url': url,
    }
    if avatar_url:
        entry['avatar'] = avatar_url
    search_idx.append(entry)
(ROOT / 'search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'theme/pensioner-kallyan/assets/search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Generated {len(data)} entries in plugin/pks-demo/content.json and {len(search_idx)} items in search-index.json')
