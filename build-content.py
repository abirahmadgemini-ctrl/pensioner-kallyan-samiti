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

def query(post_type, number, cls, category=None, grid=False, pages=False, query_id=1, grid_columns=3, member_group=None, full_content=False):
    props = {
        'perPage': number,
        'pages': 0,
        'offset': 0,
        'postType': post_type,
        'order': 'asc' if post_type == 'pks_demand' else 'desc',
        'orderBy': 'menu_order' if post_type == 'pks_demand' else 'date',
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
    card = block('post-featured-image', isLink=True, sizeSlug='large') if (grid and not full_content) else ''
    card += block('post-title', level=3, isLink=(not full_content))
    if post_type == 'post':
        card += block('post-date', fontSize='small')
    if full_content:
        card += block('post-content')
    else:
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
        '১। পেনশনবিধিতে সংশোধন ও ন্যায্যতা প্রতিষ্ঠাকরণঃ',
        'বিগত ২০১৭ ও ২০১৮ খ্রিস্টাব্দে উদ্দ্যেশ্যপ্রনোদিত পরিবর্তিত পেনশনবিধিতে প্রয়োজনীয় সংশোধন করে পেনশনারদের জন্য একটি ইনসাফভিত্তিক পদক্ষেপ গ্রহণ করতে হবে।',
        'hero-2',
        '',
        '',
        '',
        [
            'বিগত ২০১৭ ও ২০১৮ খ্রিস্টাব্দে উদ্দ্যেশ্যপ্রনোদিত পরিবর্তিত পেনশনবিধিতে প্রয়োজনীয় সংশোধন করে পেনশনারদের জন্য একটি ইনসাফভিত্তিক পদক্ষেপ গ্রহণ করতে হবে।',
            '(ক) বর্তমান পেনশনারদের ন্যায্যতা প্রতিষ্ঠার লক্ষ্যে ৫০% আনুতোষিক প্রাপ্তদের জমাকৃত অর্থ ৫০% ফেরৎ প্রদান অথবা প্রাপ্ত পেনশন অতিরিক্ত ৫০% বৃদ্ধি করে দেওনা নির্ধারণপূর্বক পেনশনের ব্যবস্থা করতে হবে।',
            '(খ) মানবিক কারনে ১০০% আনুতোষিক গ্রহণকারীদের ১০ বছর পর পেনশনের আওতায় আনয়ন এবং ৫০% আনুতোষিক প্রাপ্তদের সুবিধাও ১০ বছর হতে কার্যকর করতে হবে।',
            '(গ) ২০১৭ খ্রিস্টাব্দের পূর্বের অবসরপ্রাপ্তদের (৯০%-৮০%=১০%) অর্থের অতিরিক্ত কর্তনকৃত টাকা ০১/০৭/২০১৭ খ্রিস্টাব্দ হতে বকেয়া পরিশোধপূর্বক উল্লেখিত টাকা হতে প্রদানকৃত ভাতা ও অন্যান্য সুবিধা দ্বিগুন করতে হবে।',
        ],
    ),
    (
        'pension-rules',
        '২। পেনশনবিধি-১৯৯৪ পুনরায় চালুকরণঃ',
        'অবসরপ্রাপ্ত সরকারি কর্মকর্তা-কর্মচারীদের জন্য প্রণীত “পেনশন বিধি-১৯৯৪” পুনরায় চালু করে পেনশন কার্যক্রম সহজীকরণসহ ৫০% কিংবা ১০০% আনুতোষিক গ্রহণের স্বাধীন সিদ্ধান্ত ছারকৃত অর্থের মালিকানা হিসাবে পেনশনারের উপর ছেড়ে দিতে হবে।',
        'notes',
        '',
        '',
        '',
        [
            'অবসরপ্রাপ্ত সরকারি কর্মকর্তা-কর্মচারীদের জন্য প্রণীত “পেনশন বিধি-১৯৯৪” পুনরায় চালু করে পেনশন কার্যক্রম সহজীকরণসহ ৫০% কিংবা ১০০% আনুতোষিক গ্রহণের স্বাধীন সিদ্ধান্ত ছারকৃত অর্থের মালিকানা হিসাবে পেনশনারের উপর ছেড়ে দিতে হবে।',
        ],
    ),
    (
        'allowances',
        '৩। আনুতোষিকের হার বৃদ্ধিকরণঃ',
        'বাজার মূল্যের সাথে সঙ্গতি রেখে আনুতোষিক নির্ধারণের হার প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হারে আনুতোষিক নির্ধারণ এবং মাসিক পেনশন নির্ধারণ পদ্ধতি পরিবর্তন করতে হবে।',
        'discussion',
        '',
        '',
        '',
        [
            'বাজার মূল্যের সাথে সঙ্গতি রেখে আনুতোষিক নির্ধারণের হার প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হারে আনুতোষিক নির্ধারণ এবং মাসিক পেনশন নির্ধারণ পদ্ধতি পরিবর্তন করতে হবে।',
        ],
    ),
    (
        'minimum-pension',
        '৪। সর্বনিম্ন পেনশন ২০ হাজার টাকা নির্ধারণঃ',
        '৩০/০৬/২০১৭ তারিখের পূর্বের পেনশনারদের জমাকৃত আনুতোষিকের টাকার বর্তমান মূল্য অনুযায়ী ষাটোর্ধ (৬০) বছর বয়সী দুই সদস্যের পরিবার পরিচালনার জন্য বাড়ি ভাড়াসহ অন্যান্য খরচ মিটানোর প্রয়োজনে সর্বনিম্ন পেনশন ২০,০০০/- টাকা নির্ধারণ করতে হবে।',
        'hero-1',
        '',
        '',
        '',
        [
            '৩০/০৬/২০১৭ তারিখের পূর্বের পেনশনারদের জমাকৃত আনুতোষিকের টাকার বর্তমান মূল্য অনুযায়ী ষাটোর্ধ (৬০) বছর বয়সী দুই সদস্যের পরিবার পরিচালনার জন্য বাড়ি ভাড়াসহ অন্যান্য খরচ মিটানোর প্রয়োজনে সর্বনিম্ন পেনশন ২০,০০০/- টাকা নির্ধারণ করতে হবে।',
        ],
    ),
    (
        'senior-services',
        '৫। সিনিয়র সিটিজেন সুবিধাঃ',
        'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের মানবিক কারণে সিনিয়র সিটিজেন ঘোষণা করে দুই ইউনিট রেশন বা সমপরিমান ভাতা প্রদান করতে হবে।',
        'meeting',
        '',
        '',
        '',
        [
            'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের মানবিক কারণে সিনিয়র সিটিজেন ঘোষণা করে দুই ইউনিট রেশন বা সমপরিমান ভাতা প্রদান করতে হবে।',
        ],
    ),
    (
        'family-pension-security',
        '৬। পারিবারিক পেনশন ও ২০ বছরের নিশ্চয়তাঃ',
        'পারিবারিক পেনশন কমপক্ষে ২০ বছর চালু রাখতে হবে, ২০ বছরের পূর্বে বিলুপ্ত করা যাবে না। পেনশন বিলুপ্ত করতে হলে জমাকৃত আনুতোষিকের ৫০% ওয়ারিশদের অনুকূলে ফেরৎ দিতে হবে এবং ১০০% উত্তোলনকারীদের স্ত্রী ও প্রতিবন্ধি সন্তানদের নিয়মিত পেনশনের আওতায় আনতে হবে।',
        'hall',
        '',
        '',
        '',
        [
            'পারিবারিক পেনশন কমপক্ষে ২০ বছর চালু রাখতে হবে, ২০ বছরের পূর্বে বিলুপ্ত করা যাবে না। পেনশন বিলুপ্ত করতে হলে জমাকৃত আনুতোষিকের ৫০% ওয়ারিশদের অনুকূলে ফেরৎ দিতে হবে এবং ১০০% উত্তোলনকারীদের স্ত্রী ও প্রতিবন্ধি সন্তানদের নিয়মিত পেনশনের আওতায় আনতে হবে।',
        ],
    ),
    (
        'exceptional-cases',
        '৭। বিশেষ ক্ষেত্রে তিন প্রজন্ম পর্যন্ত পেনশনঃ',
        'নেহায়েত মানবিক দিক বিবেচনা নিয়ে বিশেষ ক্ষেত্রে (বিশেষ চাহিদাসম্পন্ন সদস্যদের ক্ষেত্রে) তিন প্রজন্ম পর্যন্ত পেনশনের আওতায় আনতে হবে।',
        'hero-3',
        '',
        '',
        '',
        [
            'নেহায়েত মানবিক দিক বিবেচনা নিয়ে বিশেষ ক্ষেত্রে (বিশেষ চাহিদাসম্পন্ন সদস্যদের ক্ষেত্রে) তিন প্রজন্ম পর্যন্ত পেনশনের আওতায় আনতে হবে।',
        ],
    ),
    (
        'medical-allowance',
        '৮। মৃত্যুজনিত সহায়তা ও চিকিৎসা ভাতাঃ',
        'মৃত্যুজনিত কারণে পেনশনারদের দাফন খরচ পরিশোধ এবং জটিল রোগের চিকিৎসার জন্য আর্থিক প্রিমিয়াম ভাতাসহ ৬৫ বছরের অধিক বয়সের পেনশনারদের চিকিৎসা ভাতা প্রতি মাসে সর্বনিম্ন ১৫,০০০/- করতে হবে।',
        'hero-3',
        '',
        '',
        '',
        [
            'মৃত্যুজনিত কারণে পেনশনারদের দাফন খরচ পরিশোধ এবং জটিল রোগের চিকিৎসার জন্য আর্থিক প্রিমিয়াম ভাতাসহ ৬৫ বছরের অধিক বয়সের পেনশনারদের চিকিৎসা ভাতা প্রতি মাসে সর্বনিম্ন ১৫,০০০/- করতে হবে।',
        ],
    ),
    (
        'spouse-pension',
        '৯। দ্বিতীয় স্ত্রী/স্বামীর পেনশনঃ',
        'পেনশনারদের স্ত্রী/স্বামীর মৃত্যুর পর দ্বিতীয় স্ত্রী/স্বামীকে রাষ্ট্রের স্বাধীন ও অসহায় নাগরিক হিসেবে পেনশনের আওতায় আনতে হবে।',
        'hero-1',
        '',
        '',
        '',
        [
            'পেনশনারদের স্ত্রী/স্বামীর মৃত্যুর পর দ্বিতীয় স্ত্রী/স্বামীকে রাষ্ট্রের স্বাধীন ও অসহায় নাগরিক হিসেবে পেনশনের আওতায় আনতে হবে।',
        ],
    ),
    (
        'senior-dignity',
        '১০। প্রবীণ নাগরিকের বিশেষ মর্যাদাঃ',
        'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের “প্রবীণ নাগরিকের বিশেষ মর্যাদা” প্রদানপূর্বক ট্রেন, বাস ও চিকিৎসাকেন্দ্রসহ প্রয়োজনীয় ক্ষেত্রে বিশেষ সুবিধা প্রদান করতে হবে।',
        'meeting',
        '',
        '',
        '',
        [
            'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের “প্রবীণ নাগরিকের বিশেষ মর্যাদা” প্রদানপূর্বক ট্রেন, বাস ও চিকিৎসাকেন্দ্রসহ প্রয়োজনীয় ক্ষেত্রে বিশেষ সুবিধা প্রদান করতে হবে।',
        ],
    ),
]

for slug, title, short, img_key, lead, point_tag, point_heading, bullets in agenda:
    body = ''.join(p(esc(item)) for item in bullets)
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
        '<a class="pks-cstat-card is-navy" href="/general-members/"><span class="pks-cstat-num">৩৯ জন</span><span class="pks-cstat-label">মোট সদস্য</span><span class="pks-cstat-sub">নিবন্ধিত ও অনুমোদিত সদস্য তালিকা</span></a>'
        '<a class="pks-cstat-card is-red" href="/our-advocacy/"><span class="pks-cstat-num">১০ দফা</span><span class="pks-cstat-label">ন্যায্য দাবি</span><span class="pks-cstat-sub">Same Grade Same Pension ২০২৮</span></a>'
        '</div>',
    ),
    'section-band pks-cover-stats-band',
    'full',
)

hero_notice_source = group(
    group(query('post', 3, 'pks-notice-grid', 'notices', query_id=2), 'pks-notice-panel is-panel-samiti is-active')
    + group(query('post', 3, 'pks-notice-grid', 'govt-notices', query_id=4), 'pks-notice-panel is-panel-govt'),
    'pks-hero-notice-source',
    'full',
)

reg_section = group(
    group(quick_reg_card, 'pks-reg-section-inner', 'wide') + hero_notice_source,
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
    + group(
        block('html', '<style>.pks-ec-home-wrap:not(.is-expanded) .pks-roster-row:nth-of-type(n+4){display:none !important;}.pks-ec-home-wrap:not(.is-expanded) .pks-roster-pager,.pks-ec-home-wrap:not(.is-expanded) .pks-roster-pagination{display:none !important;}.pks-ec-expand-btn{display:inline-flex;align-items:center;gap:0.5rem;padding:0.78rem 1.9rem;border-radius:999px;font-weight:700;background:#9E1324;color:#ffffff;border:1px solid #9E1324;cursor:pointer;box-shadow:0 6px 18px rgba(158,19,36,0.2);font-family:inherit;font-size:0.95rem;}.pks-ec-expand-btn:hover{background:#7E0F1D;border-color:#7E0F1D;}</style>')
        + block('shortcode', '[pks_member_table group="committee" default_view="cards" title="কেন্দ্রীয় নির্বাহী কমিটির তালিকা (২০২৫–২০২৬)" kicker="কেন্দ্রীয় নির্বাহী পরিষদ · EXECUTIVE COMMITTEE" per_page="13"]')
        + block('html', '<div class="pks-ec-more-wrap" style="text-align:center;margin:1.25rem 0 0.75rem;"><button type="button" class="wp-block-button__link wp-element-button pks-ec-expand-btn" aria-expanded="false" onclick="var w=this.closest(\'.pks-ec-home-wrap\');if(!w)return;var open=w.classList.toggle(\'is-expanded\');this.setAttribute(\'aria-expanded\',open?\'true\':\'false\');this.textContent=open?\'সংক্ষিপ্ত করুন ↑\':\'আরও দেখুন (বাকি ১০ জন সদস্য) ↓\';">আরও দেখুন (বাকি ১০ জন সদস্য) ↓</button></div>'),
        'pks-ec-home-wrap',
    )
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

faq_band = group(
    h('সচরাচর জিজ্ঞাসিত প্রশ্ন (FAQ)')
    + faq('সদস্য নিবন্ধনের জন্য কী কী তথ্য ও ছবি প্রয়োজন এবং ফি কত?', 'অফিসিয়াল ৪-ধাপের ফর্মে বাংলা ও ইংরেজি নাম, জন্ম তারিখ, NID নম্বর, রক্তের গ্রুপ, মোবাইল/হোয়াটসঅ্যাপ, চাকরির ধরন (Military/Civilian), অবসরকালীন পদবি ও PPO/ePPO নম্বর, উত্তরাধিকারীর তথ্য এবং ভর্তি ফি ৫০০/- ও বার্ষিক ১,০০০/-সহ মোট ১,৫০০/- টাকা পেমেন্ট তথ্য, ছবি ও স্বাক্ষর দিতে হয়।', True)
    + faq('ফর্মে দেওয়া আমার NID, PPO নম্বর ও মোবাইল নম্বর কি পাবলিকলি দেখাবে?', 'না। শুধুমাত্র অ্যাডমিন প্যানেলে যাচাই ও অনুমোদনের জন্য সেগুলো গোপনীয়ভাবে সংরক্ষিত থাকে। পাবলিক সদস্য তালিকায় কেবল অনুমোদিত নাম, সদস্য নম্বর, জেলা, পদবি/দপ্তর ও প্রোফাইল ছবি দেখানো হয়।')
    + faq('“Same Grade Same Pension” ও ২৭ জুন জাতীয় পেনশন দিবসের দাবিটি কী?', 'মূল লিফলেট অনুযায়ী ২০২৮ সালের জুলাই মাসের মধ্যে সামরিক ও বেসামরিক সর্বক্ষেত্রে “Same Grade Same Pension” নীতি চালু করা এবং প্রতি বছর ২৭ জুনকে “জাতীয় পেনশন দিবস” ঘোষণা করার দাবি জানানো হয়েছে।')
    + faq('গঠনতন্ত্র, রেজিস্ট্রেশন ডকুমেন্টস ও ফাউন্ডারদের তালিকা কোথায় পাওয়া যাবে?', 'ওপরের “পরিচিতি ও নথি” এবং “কমিটি ও নেটওয়ার্ক” মেনু থেকে গঠনতন্ত্র, রেজিস্ট্রেশন ডকুমেন্টস, ফাউন্ডারস নামের তালিকা, নির্বাহী কমিটি ২০২৫–২০২৬ ও উপদেষ্টা কমিটি দেখতে পারবেন।'),
    'pks-faq-band',
    'full',
)

add('home', 'মূল পাতা — পেনশনার কল্যাণ সমিতি, বাংলাদেশ', 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ — ন্যায্য পেনশন, কর্তনকৃত ৫০% আনুতোষিক ফেরৎ ও প্রবীণ কল্যাণ', hero_slider + cover_stats_card + reg_section + ribbon_divider + ten_demands_home + crimson_stats_band + process_timeline + members_home + gallery_and_community + faq_band + news_section)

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
    'registration-documents',
    'রেজিস্ট্রেশন রিলেটেড পেপার ও ডকুমেন্টস',
    'সমাজসেবা অধিদপ্তর নিবন্ধন ও সরকারি-দাপ্তরিক কাগজপত্রের সংরক্ষণাগার।',
    'সরকারি নথিপত্র · REGISTRATION DOCUMENTS',
    'notes',
    pdf_doc_section(
        'রেজিস্ট্রেশন ও দাপ্তরিক নথিপত্র',
        [
            {
                'num': '১.',
                'subheading': 'সমাজসেবা অধিদপ্তর নিবন্ধন সনদপত্র',
                'text': 'জারিকারী কর্তৃপক্ষ: সমাজসেবা অধিদপ্তর, গণপ্রজাতন্ত্রী বাংলাদেশ সরকার (১৯৬১ সনের ৪৬নং অধ্যাদেশ)। মূল কপি সংযুক্তির জন্য প্রস্তুত।',
            },
            {
                'num': '২.',
                'subheading': 'গঠনতন্ত্র (Constitution)',
                'text': 'সমিতির পূর্ণাঙ্গ গঠনতন্ত্র (ধারা-১ থেকে ধারা-২৫, ১১ পাতা) ওয়েবসাইটে প্রকাশিত হয়েছে।',
            },
            {
                'num': '৩.',
                'subheading': 'নির্বাহী কমিটি ২০২৫–২০২৬ অনুমোদন',
                'text': 'কেন্দ্রীয় নির্বাচন ও সাধারণ পরিষদ কর্তৃক অনুমোদিত ১৩ সদস্য বিশিষ্ট নির্বাহী কমিটি তালিকা — সক্রিয় ও হালনাগাদ।',
            },
            {
                'num': '৪.',
                'subheading': 'ব্যাংক হিসাব ও বার্ষিক অডিট প্রতিবেদন',
                'text': 'কেন্দ্রীয় অর্থ সম্পাদক ও নিরীক্ষক কর্তৃক বার্ষিক সাধারণ সভায় উপস্থাপিত হিসাব ও অডিট প্রতিবেদন।',
            },
        ],
    )
    + btns(('গঠনতন্ত্র দেখুন', '/constitution/'), ('সমঝোতা স্মারক (MOU)', '/mou/'), ('মূল বাংলা লিফলেট (PDF)', '/leaflet/')),
)

def const_card(title, body_html):
    return (
        '<section class="pks-ice-card" style="margin-bottom:1.1rem;padding:1.25rem 1.45rem;border-radius:12px;border:1px solid #d5e5dc;background:#f8fbf9;">'
        f'<h3 style="margin:0 0 0.65rem;color:#0e5e40;font-size:1.15rem;border-bottom:1px solid #d9e7df;padding-bottom:0.4rem;">{esc(title)}</h3>'
        f'<div style="line-height:1.85;color:#1f2933;">{body_html}</div>'
        '</section>'
    )

constitution_html = (
    '<div class="pks-constitution-doc" style="max-width:960px;margin:0 auto;">'
    '<div style="text-align:center;margin:0 0 1.4rem;padding:1rem 1.25rem;background:#edf4ef;border:1px solid #c9dfd2;border-radius:12px;">'
    '<h2 style="margin:0;color:#0e5e40;font-size:1.65rem;">গঠনতন্ত্র</h2>'
    '<p style="margin:0.35rem 0 0;color:#3d5247;font-size:0.95rem;">পেনশনার কল্যাণ সমিতি · ধারা-১ থেকে ধারা-২৫ (সম্পূর্ণ ১১ পাতা)</p>'
    '</div>'
    + const_card('ধারা-১ : সমিতির নাম', '<p><strong>“পেনশনার কল্যাণ সমিতি”</strong></p>')
    + const_card(
        'ধারা-২ : সমিতির ঠিকানা',
        '<p><strong>১/১৭ সিকদার রিয়েল এস্টেট সোসাইটি, রায়ের বাজার, ঢাকা-১২০৭</strong></p>'
        '<p>কার্যনির্বাহী পরিষদের সিদ্ধান্তক্রমে সমিতির কার্যালয় ঢাকা জেলার যে কোন স্থানে স্থানান্তরিত করা যাবে। সমিতির কার্যালয় স্থানান্তরিত হলে ০১ (এক) মাসের মধ্যে নিবন্ধীকরণ কর্তৃপক্ষকে নতুন ঠিকানা অবহিত করা হবে।</p>',
    )
    + const_card(
        'ধারা-৩ : সমিতির কার্যএলাকা',
        '<p>ঢাকা জেলা। পরবর্তীতে নিবন্ধীকরণ কর্তৃপক্ষের অনুমোদনক্রমে বাংলাদেশ ব্যাপী কার্যক্রম সম্প্রসারন করা যাবে।</p>',
    )
    + const_card(
        'ধারা-৪ : সমিতির ধরণ',
        '<p>এটি একটি সম্পূর্ণ অরাজনৈতিক, অলাভজনক, স্বেচ্ছাসেবী সমাজকল্যাণ মূলক সংস্থা। এক বা একাধিক কিংবা বিভিন্ন কার্যক্রমের সমন্বয়ে সমাজ কল্যাণমূলক ও মানব হিতৈষী সমিতিরূপে প্রতিষ্ঠিত হবে।</p>',
    )
    + const_card(
        'ধারা-৫ : সমিতির বিস্তারিত লক্ষ্য ও উদ্দেশ্য',
        '<ol style="margin:0;padding-left:1.35rem;">'
        '<li><strong>কল্যাণমুখী ও বৈষম্যহীন পেনশনবিধি প্রণয়নে সরকারের সাথে প্রয়োজনীয় যোগাযোগ স্থাপন।</strong><br>এর অন্তর্ভুক্ত বিষয়সমূহ:'
        '<ul style="list-style:none;padding-left:1rem;margin:0.35rem 0;">'
        '<li>(ক) তিন প্রজন্ম পর্যন্ত পেনশন প্রথা চালু রাখা এবং মেয়াদ শেষে জমাকৃত আনুতোষিক অর্থ ফেরত প্রদান।</li>'
        '<li>(খ) সমপদে সমপেনশন নীতি চালু করা। Same Post / Same Rank = Same Pension</li>'
        '<li>(গ) বাজারমূল্যের সাথে সংগতি রেখে মাসিক পেনশন ও চিকিৎসা ভাতা নির্ধারণ করা।</li>'
        '<li>(ঘ) বাড়িভাড়া ভাতা ও রেশন ভাতা চালু করা।</li>'
        '<li>(ঙ) পেনশনার, সরকার, ব্যবসায়ী এবং দাতা সমিতির সহযোগিতায় একটি কল্যানমুখী সংগঠন হিসাবে গড়ে তোলাই আমাদের লক্ষ্য।</li>'
        '</ul></li>'
        '<li>সামাজিক ও অর্থনৈতিক নিরাপত্তা নিশ্চিতকরণের জন্য পেনশনারদের ঐক্যবদ্ধ করা।</li>'
        '<li><strong>স্বাস্থ্যসেবা:</strong> আধুনিক হাসপাতালগুলোতে পেনশনারদের জন্য সহজ ও নির্ভরযোগ্য চিকিৎসা ব্যবস্থা নিশ্চিতকরণে কাজ করা।</li>'
        '<li><strong>সমাজ ও পরিবেশ উন্নয়ন:</strong> নিজেদের সামর্থ্য অনুযায়ী পরিবেশ ও সমাজ উন্নয়নে এবং দেশের যেকোনো ক্লান্তিলগ্নে নিজেদের অভিজ্ঞতাকে কাজে লাগিয়ে মানুষ তথা দেশের কল্যাণে এগিয়ে আসা।</li>'
        '<li>সকল পেনশনভোগীদের সমিতির সদস্য অন্তর্ভুক্ত করা।</li>'
        '<li>সমিতি সমাজকল্যাণ মন্ত্রণালয়ের অধীন সমাজসেবা অধিদপ্তর কর্তৃক রেজিস্ট্রেশন গ্রহণ।</li>'
        '<li>রেজিস্ট্রেশন কর্তৃপক্ষের নীতিমালা অনুযায়ী সমিতির কার্যক্রম পরিচালনা করা।</li>'
        '<li>হতদরিদ্র, অসহায় অসচ্ছল পেনশনার পরিবারের পাশে দাঁড়ানো / সহযোগিতা করা।</li>'
        '<li>সমিতি পরিচালনা জন্য বিভাগ, জেলা, উপজেলা পর্যায় কমিটি গঠন করা।</li>'
        '<li>সমিতির মাধ্যমে প্রশিক্ষণ কেন্দ্র স্থাপন (ভবিষ্যতে বিভাগ, জেলা, উপজেলা পর্যায়ে প্রশিক্ষণ কার্যক্রম পর্যায়ক্রমে সম্প্রসারণ করা)</li>'
        '<li>প্রশিক্ষণ কেন্দ্রের মাধ্যমে মানব সম্পদ উন্নয়ন ও উদ্যোক্তা তৈরি করা।</li>'
        '<li>পেনশনারদের স্বাস্থ্যসেবা সুরক্ষায় স্বাস্থ্যসেবা কেন্দ্র স্থাপন।</li>'
        '<li>সকল পেনশনারের জন্য নিরাপদ ও মানসম্মত আবাসনের ব্যবস্থা নিশ্চিত করা।</li>'
        '</ol>',
    )
    + const_card(
        'ধারা-৬ : সদস্যপদ',
        '<p><strong>(ক) সদস্য পদের যোগ্যতা :</strong></p>'
        '<ul style="list-style:none;padding-left:1rem;margin-top:0.25rem;">'
        '<li>৬.ক.১ সকল সরকারি অবসরপ্রাপ্ত কর্মকর্তা কর্মচারী এই সমিতির সাধারণ সদস্য বলে গন্য হবেন।</li>'
        '<li>৬.ক.২ প্রত্যেক সাধারণ সদস্যকে মাসিক ১০০/- (একশত) টাকা হারে চাঁদা পরিশোধ করতে হবে।</li>'
        '</ul>'
        '<p><strong>(খ) সদস্য ভর্তির নিয়মাবলী :</strong></p>'
        '<ul style="list-style:none;padding-left:1rem;margin-top:0.25rem;">'
        '<li>৬.খ.১ সমিতি কর্তৃক নির্ধারিত আবেদনপত্র যথাযথভাবে পূরণ করে ৫০০/-(পাঁচশত টাকা) ভর্তি ফিসহ সভাপতি/সাধারণ সম্পাদক বরাবরে আবেদনপত্র জমা দিতে হবে।</li>'
        '<li>৬.খ.২ কার্যকরী পরিষদের সভায় গৃহীত সিদ্ধান্ত অনুযায়ী সদস্যপদের আবেদন পত্র মঞ্জুর/খারিজ হবে।</li>'
        '</ul>',
    )
    + const_card(
        'ধারা-৭ : সদস্যপদের ধরণ',
        '<p>এই প্রতিষ্ঠানে নিম্নরূপ ৪ (চার) ধরনের সদস্য থাকবে : ১) প্রতিষ্ঠাতা সদস্য, ২) সাধারণ সদস্য, ৩) পৃষ্ঠপোষক সদস্য, ৪) আজীবন সদস্য।</p>'
        '<p><strong>৭.১) প্রতিষ্ঠাতা সদস্য :</strong> যাদের উদ্যোগে সংস্থা প্রতিষ্ঠিত হয়েছে তারাই প্রতিষ্ঠাতা সদস্য হিসেবে বিবেচিত হবেন। সাধারণ সদস্যদের ন্যায় তারা মাসিক/বার্ষিক চাঁদা পরিশোধ করবেন। তাদের ভোটাধিকার এবং নির্বাচনে প্রতিদ্বন্দ্বিতা করার ক্ষমতা থাকবে। প্রতিষ্ঠাতা সদস্যদের মধ্যে সাংগঠনিক সম্পাদক, সাহিত্য ও প্রচার সম্পাদক, অর্থ-সম্পাদক সিলেকশনের মাধ্যমে নির্বাচিত হবেন। তাদের সদস্যপদ আমৃত্যু পর্যন্ত বহাল থাকবে এবং ২ বছর পর পর উক্ত পদ নবায়নযোগ্য।</p>'
        '<p><strong>৭.২) সাধারণ সদস্য :</strong> সমিতি সকল প্রতিষ্ঠাতা সদস্য, আজীবন সদস্য এবং ধারা-৬ মোতাবেক সকল সদস্য সাধারণ সদস্য হিসেবে গণ্য হবেন। সাধারণ সদস্যদের ভোটাধিকার এবং সমিতির যে কোন বিষয়ে ভূমিকা রাখার অধিকার থাকবে। তারা নির্বাচনে অংশ গ্রহণ ও প্রতিদ্বন্দ্বিতা করতে পারবেন।</p>'
        '<p><strong>৭.৩) পৃষ্ঠপোষক সদস্য :</strong> সমিতি কার্যক্রম পরিচালনার জন্য যিনি আর্থিকভাবে কিংবা পরামর্শ প্রদানপূর্বক অবদান রাখবেন, কার্যনির্বাহী পরিষদের অনুমোদনক্রমে তাকে পৃষ্ঠপোষক সদস্য হিসেবে গ্রহণ করা যাবে। তবে তার ভোটাধিকার ও নির্বাচনে অংশ গ্রহণের ক্ষমতা থাকবে না।</p>'
        '<p><strong>৭.৪) আজীবন সদস্য :</strong> সমিতি আদর্শ, উদ্দেশ্য এবং গঠনতন্ত্রের প্রতি আস্থাশীল হয়ে কেউ এককালীন ২০,০০০/- (বিশহাজার) টাকা কিংবা সমপরিমান সম্পদ দান করলে কার্যনির্বাহী পরিষদের অনুমোদনক্রমে তাঁকে আজীবন সদস্য হিসেবে গ্রহণ করা যাবে। তিনি ভোট প্রদান এবং নির্বাচনে প্রতিদ্বন্দ্বিতা করার অধিকার লাভ করবেন। তাকে মাসিক চাঁদা প্রদান করতে হবে না।</p>',
    )
    + const_card(
        'ধারা-৮ : সদস্যপদ বাতিলের নিয়মাবলী',
        '<p>নিম্নেউল্লেখিত কারণে একজন সদস্যের সদস্যপদ বাতিল হতে পারে :-</p>'
        '<ul style="list-style:none;padding-left:1rem;margin:0;">'
        '<li>৮.ক) একাধারে ০৬ (ছয়) মাস মাসিক চাঁদা প্রদান না করলে।</li>'
        '<li>৮.খ) পরপর তিন সভায় অনুপস্থিত থাকলে।</li>'
        '<li>৮.গ) স্বেচ্ছায় পদত্যাগ করলে।</li>'
        '<li>৮.ঘ) আদালত কর্তৃক সাজাপ্রাপ্ত হলে।</li>'
        '<li>৮.ঙ) পাগল কিংবা দেউলিয়া সাব্যস্থ হলে।</li>'
        '<li>৮.চ) গঠনতন্ত্রের পরিপন্থী কোন কার্যকলাপে লিপ্ত হলে।</li>'
        '<li>৮.ছ) সমাজ বিরোধী কোন কাজে অংশ গ্রহণ করলে।</li>'
        '<li>৮.জ) সমিতি থেকে বেতন, ভাতা গ্রহণ করলে।</li>'
        '<li>৮.ঝ) রাষ্ট্র বিরোধী কোন কাজে অংশ গ্রহণ করলে।</li>'
        '<li>৮.ঞ) মৃত্যুবরণ করলে।</li>'
        '</ul>',
    )
    + const_card(
        'ধারা-৯ : সদস্যপদ পুনঃলাভের পদ্ধতি',
        '<p>সদস্যপদ হারানোর পর উপযুক্ত জবাব লিখিতভাবে সভাপতি/সাধারণ সম্পাদক এর কাছে পেশ করতে হবে। সভাপতি/সাধারণ সম্পাদক ঐ জবাব কার্যনির্বাহী পরিষদের সভায় পেশ করবেন। সভায় ২/৩ (দুই-তৃতীয়াংশ) সদস্য তা অনুমোদন করলে বকেয়া চাঁদা পরিশোধ করে পুনরায় সদস্যপদ লাভ করা যাবে।</p>',
    )
    + const_card(
        'ধারা-১০ : সাংগঠনিক কাঠামো',
        '<p>সমিতির ব্যবস্থাপনার জন্য সাংগঠনিক কাঠামো হবে তিনটি-যথা : ১। সাধারণ পরিষদ, ২। কার্যনির্বাহী পরিষদ এবং ৩। উপদেষ্টা পরিষদ।</p>'
        '<p><strong>১০.১। সাধারণ পরিষদ :</strong> সমিতির সাধারণ সদস্য, প্রতিষ্ঠাতা সদস্য ও আজীবন সদস্য সমন্বয়ে এ পরিষদ গঠিত হবে। এ পরিষদের সদস্য সংখ্যার কোন উর্দ্ধসীমা থাকবে না।</p>'
        '<p><strong>১০.২। কার্যনির্বাহী পরিষদ :</strong> সাধারণ পরিষদ কর্তৃক ভোটের মাধ্যমে অথবা দ্বি-বার্ষিক সাধারণ সভা/নির্বাচনী সভায় উপস্থিত সদস্যদের সর্বসম্মতিক্রমে ০২ (দুই) বছরের জন্য নিম্নোক্ত ১৩ (তের) সদস্য বিশিষ্ট কার্যনির্বাহী পরিষদ গঠন করা হবে।</p>'
        '<table style="width:100%;max-width:460px;border-collapse:collapse;margin:0.5rem 0 1rem;">'
        '<tbody>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.১। সভাপতি</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.২। সহ-সভাপতি</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">২ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৩। সাধারণ সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৪। যুগ্ম সাধারণ সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৫। সাংগঠনিক সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৬। অর্থ সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৭। সাহিত্য ও প্রচার সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৮। দপ্তর সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;">১০.২.৯। মহিলা বিষয়ক সম্পাদক</td><td style="padding:4px 8px;border-bottom:1px solid #e1ece5;text-align:right;">১ জন।</td></tr>'
        '<tr><td style="padding:4px 8px;border-bottom:1px solid #c9dfd2;">১০.২.১০। কার্যনির্বাহী সদস্য</td><td style="padding:4px 8px;border-bottom:1px solid #c9dfd2;text-align:right;">৩ জন।</td></tr>'
        '<tr><td style="padding:6px 8px;font-weight:700;">মোট=</td><td style="padding:6px 8px;text-align:right;font-weight:700;">১৩ (তের) জন।</td></tr>'
        '</tbody></table>'
        '<p><strong>১০.৩। উপদেষ্টা পরিষদ :</strong> কার্যনির্বাহী পরিষদ তাদের পরামর্শ প্রদানের মাধ্যমে সহায়তা করার জন্য একটি উপদেষ্টা পরিষদ গঠন করবে, যার মেয়াদ হবে ০২ (দুই) বছর। বিশিষ্ট সমাজকর্মী, বিশেষত গণ্যমান্য ব্যক্তি এবং সমিতির শুভাকাঙ্খীর সমন্বয়ে এ পরিষদ গঠিত হবে। এ পরিষদের সদস্য থাকবে ০৫ (পাঁচ) জন, তাদের ভোটাধিকার থাকবে না।</p>',
    )
    + const_card(
        'ধারা-১১ : সাধারণ পরিষদের ক্ষমতা-দায়িত্ব',
        '<ul style="list-style:none;padding-left:1rem;margin:0;">'
        '<li>১১.ক) সমিতির সকল কার্যাবলী নিয়ন্ত্রণ করবে।</li>'
        '<li>১১.খ) সমিতির বার্ষিক বাজেট অনুমোদন করবে।</li>'
        '<li>১১.গ) সমিতির নিরীক্ষিত হিসাব অনুমোদন করবে।</li>'
        '<li>১১.ঘ) সমিতির গঠনতন্ত্রের রক্ষক হিসেবে কাজ করবে।</li>'
        '<li>১১.ঙ) সমিতির গঠনতন্ত্রের কোন প্রকার সংশোধনের প্রয়োজন হলে ২/৩ (দুই-তৃতীয়াংশ) সদস্যদের অনুমোদনক্রমে তা সংশোধন করবে।</li>'
        '<li>১১.চ) সমিতির বিলোপ সাধনের প্রয়োজন দেখা দিলে ৩/৫ (তিন-পঞ্চমাংশ) সদস্যদের অনুমোদনক্রমে সিদ্ধান্ত গ্রহণ করবে।</li>'
        '<li>১১.ছ) সমিতির চরম সংকটে প্রয়োজনীয় সিদ্ধান্ত গ্রহণ করবে এবং তা চূড়ান্ত বলে বিবেচিত হবে।</li>'
        '<li>১১.জ) সমিতির আর্থিক নিয়মনীতি ও চাকুরীবিধি অনুমোদন করবে।</li>'
        '<li>১১.ঝ) সমিতির কার্যনির্বাহী পরিষদ গঠন ও অনুমোদন করবে।</li>'
        '</ul>',
    )
    + const_card(
        'ধারা-১২ : কার্যনির্বাহী পরিষদের ক্ষমতা ও দায়িত্ব',
        '<ul style="list-style:none;padding-left:1rem;margin:0;">'
        '<li>১২.ক. সমিতির গঠনতন্ত্র অনুযায়ী দৈনন্দিন কার্যাবলী পরিচালনা করা।</li>'
        '<li>১২.খ. সাধারণ পরিষদ কর্তৃক অনুমোদিত বাজেট অনুযায়ী আয় ও ব্যয় করা।</li>'
        '<li>১২.গ. দৈনন্দিন খরচ অনুমোদন করা।</li>'
        '<li>১২.ঘ. বাজেট প্রণয়ন এবং অনুমোদনের জন্য সাধারণ সভায় পেশ করা।</li>'
        '<li>১২.ঙ. অনুমোদিত হিসাব সমাজসেবা অফিস/নিরীক্ষা ফার্ম কর্তৃক বার্ষিক হিসাব নিরীক্ষা করা।</li>'
        '<li>১২.চ. সমিতির ব্যাংক একাউন্ট পরিচালনা করা।</li>'
        '<li>১২.ছ. সকল কার্যক্রম লক্ষ্য ও উদ্দেশ্য অনুযায়ী পরিচালনা করা।</li>'
        '<li>১২.জ. সমিতির কার্যক্রম বাস্তবায়নে প্রয়োজনীয় জনবল নিয়োগ করা এবং নিয়োগকৃত কর্মকর্তা-কর্মচারীদের বেতন ও ভাতাদি নির্ধারণ করা।</li>'
        '<li>১২.ঝ. সমিতির নিয়োগকৃত কর্মকর্তা-কর্মচারীদের দায়িত্ব ও কর্তব্য নির্ধারণ করা এবং তাদের নিয়ন্ত্রণ করা।</li>'
        '<li>১২.ঞ. সমিতির জনবল নিয়োগের বিষয়ে চাকুরীবিধিমালা প্রণয়ন ও সাধারণ পরিষদের অনুমোদন গ্রহণ করা।</li>'
        '<li>১২.ট. বিশেষ কার্য সম্পাদনে উপ-কমিটি গঠন করা।</li>'
        '<li>১২.ঠ. সভা করার দিন, তারিখ, সময়, স্থান এবং এজেন্ডা নির্ধারণ করা।</li>'
        '<li>১২.ড. সমিতির সকল হিসাব-নিকাশ, খরচের ভাউচার, বই ও ক্যাশ বই করার ব্যবস্থা করা।</li>'
        '<li>১২.ঢ. সমিতির সকল প্রশাসনিক, ব্যবস্থাপনা, প্রকল্প গ্রহণ, বাস্তবায়ন ও মূল্যায়ন করা।</li>'
        '<li>১২.ণ. ধারা-৮ অনুযায়ী কোন সদস্যের সদস্যপদ বাতিলের ব্যবস্থা গ্রহণ করা।</li>'
        '</ul>',
    )
    + const_card(
        'ধারা-১৩ : কার্যনির্বাহী পরিষদের প্রশাসনিক দায়িত্ব ও কর্তব্য',
        '<p><strong>১৩.ক. সভাপতি :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.ক.১. সমিতির সভাপতি সাংবিধানিক প্রধান হিসেবে দায়িত্ব পালন করবেন।</li>'
        '<li>১৩.ক.২. অবৈতনিক নির্বাহী প্রধান হিসেবে দায়িত্ব পালন করবেন।</li>'
        '<li>১৩.ক.৩. সমিতির পক্ষে চিঠিপত্র আদান প্রদান করবেন। সমিতির পক্ষে সরকারি, আধা-সরকারি ও দাতা সংস্থাসমূহের সাথে যোগাযোগ রক্ষা করবেন।</li>'
        '<li>১৩.ক.৪. সমিতির সকল সম্পদের দেখাশুনা ও প্রয়োজনে সংশ্লিষ্ট ব্যক্তিদের সাথে পরামর্শ করবেন।</li>'
        '<li>১৩.ক.৫. সাধারণ পরিষদ ও কার্যনির্বাহী পরিষদ সভাসমূহে সভাপতিত্ব করবেন।</li>'
        '<li>১৩.ক.৬. কোন সভায় সিদ্ধান্ত গ্রহণের ক্ষেত্রে যদি সমান সংখ্যক ভোট পড়ে তবে কাস্টিং ভোট প্রদান করে সমস্যার সমাধান করবেন।</li>'
        '<li>১৩.ক.৭. প্রতিষ্ঠানের আয়-ব্যয়ের অনুমোদন দিবেন।</li></ul>'
        '<p><strong>১৩.খ. সহ-সভাপতি :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.খ.১. তিনি সংস্থা পরিচালনায় সভাপতিকে সর্বাত্মক সহযোগিতা প্রদান করবেন।</li>'
        '<li>১৩.খ.২. তিনি সভাপতির অবর্তমানে সভাপতির দায়িত্ব ও কর্তব্য পালন করবেন।</li></ul>'
        '<p><strong>১৩.গ. সাধারণ সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.গ.১. সভাপতির সাথে পরামর্শক্রমে সভার তারিখ, সময়, স্থান ও আলোচ্যসূচী নির্ধারণপূর্বক সভার নোটিশ প্রদান করবেন।</li>'
        '<li>১৩.গ.২. কোষাধ্যক্ষের মাধ্যমে সমিতির আয় ও ব্যয়ের হিসাব রক্ষণাবেক্ষণ করবেন।</li>'
        '<li>১৩.গ.৩. বার্ষিক সাধারণ সভায় সমিতির কাজের প্রতিবেদন ও নিরীক্ষিত হিসাব পেশ করবেন।</li>'
        '<li>১৩.গ.৪. বাৎসরিক বাজেট প্রণয়ন এবং সাধারণ সভায় অনুমোদনের জন্য উপস্থাপন করবেন।</li>'
        '<li>১৩.গ.৫. কার্যনির্বাহী পরিষদ কর্তৃক গঠিত বিভিন্ন পরিষদের কাজের তদারকি করবেন।</li>'
        '<li>১৩.গ.৬. সদস্য চাঁদা, দান, অনুদান সংগ্রহ নিশ্চিত করবেন।</li>'
        '<li>১৩.গ.৭. সমিতির সকল কার্যক্রম পরিচালনা করবেন।</li></ul>'
        '<p><strong>১৩.ঘ. যুগ্ম সাধারণ সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.ঘ.১. তিনি সমিতির উন্নয়নের জন্য সরকারী ও বেসরকারী পর্যায়ে তাহার প্রচেষ্টা চালিয়ে সঠিক পদক্ষেপ গ্রহণ করবেন।</li>'
        '<li>১৩.ঘ.২. তিনি সমস্ত কর্মচারী, কর্মকর্তা নিয়োগ, পদন্নতি, বেতন ভাতা, বদলী ছুটি ইত্যাদি কার্য সম্পাদন করবেন।</li>'
        '<li>১৩.ঘ.৩. দেশী বিদেশী বিভিন্ন দাতা সংস্থার সাথে যুগ্ম সাধারণ সম্পাদক যোগাযোগ রাখিবে এবং সমিতির উন্নয়নে সার্বিক প্রচেষ্টা গ্রহণ করবেন।</li>'
        '<li>১৩.ঘ.৪. সাধারণ সম্পাদকের অনুপস্থিতিতে যুগ্ম সাধারণ সম্পাদক সাধারণ সম্পাদকের সকল কার্যাবলি সম্পাদন করবেন।</li></ul>'
        '<p><strong>১৩.ঙ. সাংগঠনিক সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.ঙ.১. তিনি সমিতি সংক্রান্ত সকল কার্যাবলি সম্পাদন করবেন।</li>'
        '<li>১৩.ঙ.২. তিনি সমিতি সংক্রান্ত ব্যাপারে নির্বাহী কমিটিকে পরামর্শ প্রদান করবেন।</li>'
        '<li>১৩.ঙ.৩. সাংগঠনিক সম্পাদকের পরামর্শ ব্যতিত কোন সদস্য ভর্তি বা সদস্য পদ বাতিল করা যাবেনা।</li></ul>'
        '<p><strong>১৩.চ. অর্থ সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.চ.১. সমিতির সকল প্রকার আর্থিক বিষয়ক দায়িত্ব পালন করবেন।</li>'
        '<li>১৩.চ.২. আয়-ব্যয় হিসাব ক্যাশ বইতে উঠানোর ব্যবস্থা করবেন।</li>'
        '<li>১৩.চ.৩. সমিতির খরচ, বিলের ভাউচার ও সদস্যদের চাঁদার হিসাবসহ সকল প্রকার আর্থিক হিসাবপত্র সংরক্ষণের ব্যবস্থা করবেন।</li>'
        '<li>১৩.চ.৪. সমিতির মাসিক ও বার্ষিক আয়-ব্যয়ের হিসাব এবং অডিট রিপোর্ট করানোর জন্য সকল প্রকার প্রস্তুতি তিনি গ্রহণ করবেন। এবং সমিতির যাবতীয় রেকর্ডপত্র ও কাগজপত্র সংরক্ষণ করবেন।</li>'
        '<li>১৩.চ.৫. ব্যাংকে টাকা জমাদান এবং ব্যাংক থেকে টাকা উত্তোলনের ব্যবস্থা করবেন।</li></ul>'
        '<p><strong>১৩.ছ. সাহিত্য ও প্রচার সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.ছ.১. তিনি সমিতির বিভিন্ন কার্যাবলি সভাপতি ও সাধারণ সম্পাদককে অবহিত করবেন এবং তাদের যৌথ সিদ্ধান্তের প্রেক্ষিতে প্রচার প্রচারনা সম্পাদন করবেন।</li></ul>'
        '<p><strong>১৩.জ. দপ্তর সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.জ.১. সমিতির বিভিন্ন সিদ্ধান্ত ও সমাজ উন্নয়নের বিভিন্ন পদক্ষেপ তিনি লিপিবদ্ধ করবেন। এছাড়া সংস্থার বিভিন্ন প্রয়োজনীয় দপ্তরের কাজ তিনি সমাপ্ত করবেন এবং অর্থ সম্পাদককে যাবতীয় কাজে সহযোগিতা করবেন।</li></ul>'
        '<p><strong>১৩.ঝ. মহিলা বিষয়ক সম্পাদক :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.ঝ.১. তিনি সমিতির মহিলা ও শিশু বিষয়ক সংক্রান্ত সকল কার্য পরিচালনা করবেন।</li></ul>'
        '<p><strong>১৩.ঞ. নির্বাহী সদস্য :</strong></p><ul style="list-style:none;padding-left:1rem;margin-top:0;">'
        '<li>১৩.ঞ.১. নির্বাহী সদস্যগণ সমিতির অনুষ্ঠিত সভাসমূহে উপস্থিত থাকবেন এবং সিদ্ধান্ত গ্রহণের ক্ষেত্রে মতামত প্রদান করবেন।</li>'
        '<li>১৩.ঞ.২. কার্যনির্বাহী পরিষদ কর্তৃক তাঁদের উপর অর্পিত দায়িত্ব যথাযথভাবে পালন করবেন।</li></ul>',
    )
    + const_card(
        'ধারা-১৪ : সমিতির শাখা',
        '<p>নিবন্ধীকরণ কর্তৃপক্ষের অনুমোদনক্রমে ঢাকা জেলার বাইরে সমিতির শাখা অফিস খোলা যাবে।</p>'
        '<p><strong>১৪.ক. শাখা পরিষদ গঠন ও কাঠামো :</strong> বিভিন্ন জেলা/উপজেলা/থানা/ওয়ার্ড/ইউনিয়ন/মহল্লায় সমিতির শাখা অফিস খুলতে পারবে। প্রতিটি জেলায় ০৭ (সাত) সদস্য বিশিষ্ট একটি জেলা শাখা পরিষদ থাকবে। জেলা শাখা পরিষদের সদস্যরা হবেন সভাপতি-১জন, সহ-সভাপতি-১জন, সম্পাদক-১জন, অর্থ সম্পাদক-১জন এবং সদস্য-৩জন মোট ০৭ (সাত) জন।</p>'
        '<p><strong>১৪.খ. শাখা পরিষদসমূহের দায়িত্ব, কর্তব্য ও সুবিধা :</strong> শাখা পরিষদ সমিতির কার্যনির্বাহী পরিষদ কর্তৃক গৃহীত কার্যাদি বাস্তবায়ন করবে। শাখা পরিষদ তাদের সকল কাজের জন্য কার্যনির্বাহী পরিষদের নিকট জবাবদিহি করতে হবে। কেন্দ্রীয় পরিষদ কর্তৃক অনুমোদন ছাড়া শাখা পরিষদ অতিরিক্ত কোন কার্যাদি সম্পন্ন করতে পারবেন না। কেন্দ্রীয় পরিষদ কর্তৃক প্রদত্ত সুযোগ শাখা পরিষদ ভোগ করবেন।</p>'
        '<p><strong>১৪.গ. শাখা সমূহের কার্যক্রম স্থগিত :</strong> কার্যনির্বাহী পরিষদের সিদ্ধান্ত অনুযায়ী যে কোন সময় যে কোন শাখা পরিষদের কার্যক্রম কোনরূপ জবাবদিহিতা ছাড়াই স্থগিত করা যাবে। এ ব্যাপারে শাখা পরিষদের কোন প্রকার দায়-দায়িত্ব থাকবে না। কার্যনির্বাহী পরিষদ কোন শাখার কার্যক্রম স্থগিত করলে উক্ত শাখা স্থগিতের কারণ উল্লেখ করে ৩০ (ত্রিশ) দিনের মধ্যে নিবন্ধীকরণ কর্তৃপক্ষকে লিখিতভাবে অবহিত করতে হবে।</p>'
        '<p><strong>১৪.ঘ. কার্যনির্বাহী পরিষদ কর্তৃক শাখা পরিষদ নিয়ন্ত্রণ :</strong> কার্যনির্বাহী পরিষদ কর্তৃক প্রদত্ত কার্যক্রমসমূহ বাস্তবায়নে বরাদ্দকৃত বাজেট অনুযায়ী শাখা পরিষদ কার্যক্রম সম্পন্ন করতে বাধ্য থাকবে।</p>',
    )
    + const_card(
        'ধারা-১৫ : নির্বাচন পদ্ধতি',
        '<ul style="list-style:none;padding-left:1rem;margin:0;">'
        '<li>১৫.১) সাধারণ পরিষদ কর্তৃক সরাসরি গোপন ভোটের মাধ্যমে অথবা সর্বসম্মতিক্রমে দ্বি-বার্ষিক সাধারণ সভা বা নির্বাচনী সভার মাধ্যমে কার্যনির্বাহী পরিষদ গঠন করা যাবে।</li>'
        '<li>১৫.২) কার্যনির্বাহী পরিষদের মেয়াদকাল শেষ হওয়ার ৪৫ (পঁয়তাল্লিশ) দিন পূর্বে সাধারণ পরিষদের সভার সিদ্ধান্তক্রমে ০৩ (তিন) সদস্য বিশিষ্ট নির্বাচন কমিশন গঠন করা হবে। এদের মধ্যে একজন প্রধান নির্বাচন কমিশনার এবং অপর দুইজন সহকারী নির্বাচন কমিশনার থাকবে।</li>'
        '<li>১৫.৩) কার্যনির্বাহী পরিষদের নির্বাচনে অংশ গ্রহণ করবেন না এমন সদস্য অথবা সমিতির সদস্য নন এমন গণ্যমান্য ব্যক্তি নির্বাচন কমিশনের সদস্য হবেন।</li>'
        '<li>১৫.৪) নির্বাচন কমিশন ৩০ (ত্রিশ) দিন পূর্বে নির্বাচনের তফসিল ঘোষণা করবেন এবং নির্বাচনের প্রস্তুতি গ্রহণ করবেন।</li>'
        '<li>১৫.৫) দুই বা ততোধিক প্রার্থী নির্বাচনে সমান সংখ্যক ভোট পেলে লটারীর মাধ্যমে ফলাফল চূড়ান্ত করা হবে।</li>'
        '<li>১৫.৬) বর্তমান কার্যনির্বাহী পরিষদ নবনির্বাচিত কার্যনির্বাহী পরিষদের নিকট নির্বাচনের ১৫ (পনের) দিনের মধ্যে ক্ষমতা হস্তান্তর করবে।</li>'
        '<li>১৫.৭) নবনির্বাচিত কার্যনির্বাহী পরিষদ অনুমোদনের জন্য নিবন্ধীকরণ কর্তৃপক্ষের নিকট ৩০ (ত্রিশ) দিনের মধ্যে আবেদন করতে হবে এবং অনুমোদন গ্রহণ করতে হবে।</li>'
        '</ul>',
    )
    + const_card(
        'ধারা-১৬ : সভাসমূহ',
        '<p><strong>১৬.ক) সাধারণ পরিষদের সভা :</strong> সাধারণ সভা বছরে একবার অনুষ্ঠিত হবে। ১৫ (পনের) দিনের নোটিশে এবং মোট সদস্যদের ২/৩ (দুই-তৃতীয়াংশ)-সদস্যের উপস্থিতিতে কোরাম পূর্ণ হবে।</p>'
        '<p><strong>১৬.খ) কার্যনির্বাহী পরিষদের সভা :</strong> কার্যনির্বাহী পরিষদের সভা বছরে কমপক্ষে ৪ (চার) টি করতে হবে। ৭ (সাত) দিন পূর্বে তারিখ, সময়, স্থান ও এজেন্ডাসহ নোটিশ প্রদান করতে হবে। সভার কোরাম পূর্ণ হবে মোট সদস্যদের ২/৩ (দুই-তৃতীয়াংশ)-এর উপস্থিতিতে।</p>'
        '<p><strong>১৬.গ) জরুরী সভা :</strong><br>১৬.গ.১) সাধারণ সভা ৩ (তিন) দিনের নোটিশে আহ্বান করা যাবে। মোট সদস্যের ২/৩ (দুই-তৃতীয়াংশ)-এর উপস্থিতিতে কোরাম পূর্ণ হবে।<br>১৬.গ.২) কার্যকরী পরিষদের সভা ২৪ (চব্বিশ) ঘণ্টার নোটিশে আহ্বান করা যাবে। মোট সদস্যের ২/৩ (দুই-তৃতীয়াংশ)-এর উপস্থিতিতে কোরাম হবে।</p>'
        '<p><strong>১৬.ঘ) বিশেষ সাধারণ সভা :</strong> যে কোন বিশেষ কারণে সাধারণ সভা ০৭ (সাত) দিনের নোটিশে আহ্বান করা যাবে। তবে এ সভায় বিশেষ এজেন্ডা ছাড়া অন্য কোন বিষয়ে আলোচনা ও সিদ্ধান্ত নেয়া যাবে না। বিশেষ এজেন্ডার উদ্দেশ্য লিপিবদ্ধ করে যথারীতি নোটিশ প্রদান করতে হবে। মোট সদস্যের ২/৩ (দুই-তৃতীয়াংশ)-এর উপস্থিতিতে কোরাম পূর্ণ হবে।</p>'
        '<p><strong>১৬.ঙ) তলবী সভা :</strong><br>১৬.ঙ.১) সভাপতি, সাধারণ সম্পাদক গঠনতন্ত্র মোতাবেক সভা আহ্বান না করলে কমপক্ষে মোট সদস্যের ২/৩ (দুই-তৃতীয়াংশ) সদস্যের সমন্বয়ে বিশেষ সাধারণ সভার এজেন্ডা বা উদ্দেশ্য ব্যক্ত করে স্বাক্ষর দান করতঃ সভা আহ্বানের জন্য সমিতির সভাপতি, সাধারণ সম্পাদকের কাছে আবেদন জমা দিতে পারবেন। আবেদন কার্যকর না হলে সভাপতি, সাধারণ সম্পাদকের বিরুদ্ধে অনাস্থা প্রস্তাব গ্রহণ পূর্বক প্রয়োজনীয় সিদ্ধান্ত গ্রহণ করতে পারবেন।<br>১৬.ঙ.২) সভাপতি, সাধারণ সম্পাদক তলবী সভার আবেদন প্রাপ্তির ২১ (একুশ) দিনের মধ্যে তলবী সভা আহ্বান না করলে তলবী সদস্যবৃন্দ পরবর্তী মাসে ১৫ (পনের) দিনের নোটিশে সভা আহ্বান করতে পারবেন। তবে তলবী সভা সমিতির অফিসে ডাকতে হবে। মোট সদস্যের ২/৩ (দুই-তৃতীয়াংশ)-এর উপস্থিতিতে কোরাম পূর্ণ হবে।</p>'
        '<p><strong>১৬.চ) মূলতবী সভা :</strong><br>১৬.চ.১) সাধারণ সভার নির্ধারিত সময়ের সর্বোচ্চ ৩০ (ত্রিশ) মিনিট বিলম্বে সভা করা যাবে অন্যথায় স্থগিত করতে হবে।<br>১৬.চ.২) সাধারণ সভা কোরামের অভাবে স্থগিত করলে ৩০ (ত্রিশ) দিনের মধ্যে পরবর্তী সভার নোটিশ প্রদান করতে হবে এবং ঐ স্থগিত সাধারণ সভা কোরাম না হলে যতজন সদস্য উপস্থিত থাকবেন তাঁদের নিয়েই সভা অনুষ্ঠিত হবে ও তাঁদের মতামত/সিদ্ধান্ত চূড়ান্ত করা হবে।<br>১৬.চ.৩) কার্যনির্বাহী পরিষদের সভা দুইবার কোরামের অভাবে স্থগিত হলে তৃতীয়বার উপস্থিত সদস্যদের নিয়ে সভা পরিচালনা ও সিদ্ধান্ত গ্রহণ করা যাবে।</p>',
    )
    + const_card(
        'ধারা-১৭ : শূন্য পদ পূরণ',
        '<p>সাধারণ পরিষদের ২/৩ (দুই-তৃতীয়াংশ) সদস্যের সিদ্ধান্তক্রমে কার্যনির্বাহী পরিষদের শূন্য পদ অবশ্যই পূরণ করা হবে এবং নিবন্ধণ কর্তৃপক্ষের অনুমোদন গ্রহণের পর তা কার্যকরী হবে।</p>',
    )
    + const_card(
        'ধারা-১৮ : আর্থিক ব্যবস্থাপনা',
        '<ul style="list-style:none;padding-left:1rem;margin:0;">'
        '<li>১৮.ক) সদস্যদের চাঁদা ও অনুদান, দানশীল ব্যক্তিদের দান, সরকারি/বেসরকারি, দেশী/বিদেশী দাতা সংস্থা, ব্যক্তির অনুদান বা ব্যাংক ঋণ ও অন্যান্য উৎসের আয়ই সমিতির আয় বলে বিবেচিত হবে।</li>'
        '<li>১৮.খ) সমিতির আর্থিক লেনদেনের ক্ষেত্রে যে কোন ব্যাংকে সমিতির নামে একটি সঞ্চয়ী/চলতি হিসাব খুলতে হবে।</li>'
        '<li>১৮.গ) উক্ত সঞ্চয়ী/চলতি হিসাবটি সমিতির সভাপতি, সাধারণ সম্পাদক এবং কোষাধ্যক্ষ এই তিন জনের যৌথ স্বাক্ষরে পরিচালিত হবে। তবে যে কোন দুইজনের স্বাক্ষরে ব্যাংক থেকে অর্থ উত্তোলন করা যাবে।</li>'
        '<li>১৮.ঘ) সমিতির নামে সংগৃহীত অর্থ কোন অবস্থাতেই হাতে রাখা যাবে না। অর্থ প্রাপ্তির সাথে সাথে নগদ অর্থ সংশ্লিষ্ট ব্যাংকে জমা দিতে হবে।</li>'
        '<li>১৮.ঙ) সমিতির দৈনন্দিন কাজ পরিচালনার জন্য সভাপতি যথাযথ ভাউচারের মাধ্যমে প্রয়োজনীয় অর্থ ব্যয় করতে পারবেন। তবে এ ব্যয়ের অংক কোন ক্রমেই ১০,০০০/- (দশ হাজার) টাকার উপরে যাবে না।</li>'
        '<li>১৮.চ) অর্থ খরচের পর খরচকৃত অর্থ কার্যনির্বাহী পরিষদের সভায় অনুমোদন নিতে হবে এবং বাৎসরিক সাধারণ সভায় সকল খরচ অনুমোদন এবং বাজেট পেশ ও অনুমোদন করে নিতে হবে।</li>'
        '</ul>',
    )
    + const_card(
        'ধারা-১৯ : অডিট',
        '<p>সমিতির সকল হিসাব-নিকাশ সরকার অনুমোদিত এবং এনজিও বিষয়ক ব্যুরোর তালিকাভুক্ত যে কোন হিসাব সংস্থা (অডিট ফার্ম) বা সংশ্লিষ্ট সমাজসেবা কর্মকর্তা দ্বারা হিসাব নিরীক্ষা করাতে হবে। এ ধরনের হিসাব নিরীক্ষা বার্ষিক ভিত্তিতে হবে। নিরীক্ষা শেষে প্রতিবেদন নিবন্ধীকরণ কর্তৃপক্ষ বরাবরে প্রেরণ করতে হবে।</p>',
    )
    + const_card(
        'ধারা-২০ : বৈদেশিক সাহায্য/অনুদান বিষয়ক',
        '<p>সংস্থাটি বৈদেশিক সাহায্য/অনুদান গ্রহণের ক্ষেত্রে ২০১৬ সালের ফরেন ডোনেশন অধ্যাদেশের বিধি বিধান অনুসরণ করবে। বৈদেশিক সাহায্য/অনুদান গ্রহণের ক্ষেত্রে সংস্থাটি সরকারের যে কোন একটি সিডিউল ব্যাংকে হিসাব পরিচালনা করবে। প্রকল্প পরিচালনার জন্য পৃথক প্রকল্প বাস্তবায়ন কমিটি থাকবে।</p>',
    )
    + const_card(
        'ধারা-২১ : সমিতির কর্মকর্তা-কর্মচারী নিয়োগ',
        '<p>সমিতির কার্যভার সুষ্ঠুভাবে পরিচালনার স্বার্থে কার্যনির্বাহী পরিষদের অনুমোদন সাপেক্ষে কর্মকর্তা-কর্মচারী নিয়োগ করতে হবে। নিয়োগকৃত কর্মকর্তা-কর্মচারীর বেতন ভাতা চাকুরীর শর্তাবলী ও চাকুরী হতে বরখাস্তের বিষয়ে কার্যনির্বাহী পরিষদের সিদ্ধান্ত অনুযায়ী ব্যবস্থা গ্রহণ করতে হবে। কর্মকর্তা-কর্মচারী নিয়োগের পূর্বে নিবন্ধীকরণ কর্তৃপক্ষের অনুমোদন গ্রহণ করতে হবে এবং কোন প্রকার ব্যাংক ড্রাফট বা জামানত গ্রহণ করা হবে না।</p>',
    )
    + const_card(
        'ধারা-২২ : তহবিল বৃদ্ধি',
        '<p>সমিতির তহবিল বৃদ্ধিতে যে কোন প্রকল্প/কর্মসূচী/অনুষ্ঠান নিবন্ধীকরণ কর্তৃপক্ষের অনুমতি সাপেক্ষে পরিচালনা করা যাবে এবং গৃহীত প্রকল্প/কর্মসূচী/অনুষ্ঠান শেষে আয় ও ব্যয়ের পূর্ণ হিসাব নিবন্ধীকরণ কর্তৃপক্ষের নিকট দাখিল করা হবে।</p>',
    )
    + const_card(
        'ধারা-২৩ : গঠনতন্ত্রের সংশোধন পদ্ধতি',
        '<p>গঠনতন্ত্রের যে কোন বিষয়ের উপর সংশোধনী আনয়নের জন্য সংশোধিত অনুচ্ছেদের উপর সমিতির মোট সদস্যের ২/৩ (দুই-তৃতীয়াংশ) সদস্যের অনুমোদন গ্রহণের পর তা চূড়ান্ত অনুমোদনের জন্য নিবন্ধীকরণ কর্তৃপক্ষের নিকট পেশ করতে হবে। নিবন্ধীকরণ কর্তৃপক্ষ কর্তৃক অনুমোদিত হলে সংশোধনী কার্যকরী বলে বিবেচিত হবে।</p>',
    )
    + const_card(
        'ধারা-২৪ : আইন ও বিধির প্রাধান্য',
        '<p>অত্র গঠনতন্ত্রে যা কিছু উল্লেখ থাকুক না কেন সংস্থাটি ১৯৬১ সনের ৪৬নং অধ্যাদেশের আওতায় প্রচলিত আইন অনুযায়ী সকল কার্যক্রম পরিচালিত হবে। অন্যান্য কার্যক্রম সংশ্লিষ্ট মন্ত্রণালয়/বিভাগ/কর্তৃপক্ষের অনুমোদন সাপেক্ষে কার্যকরী হবে।</p>',
    )
    + const_card(
        'ধারা-২৫ : সমিতির বিলুপ্তি',
        '<p>যদি কোন সুনির্দিষ্ট কারণে সমিতির মোট সদস্যের পাঁচ ভাগের তিন ভাগ সদস্য সমিতির বিলুপ্তি চান তবে যথানিয়মে নিবন্ধীকরণ কর্তৃপক্ষ বরাবরে আবেদনের পর নিবন্ধীকরণ কর্তৃপক্ষ এ বিষয়ে প্রয়োজনীয় ব্যবস্থা গ্রহণ করবেন। বিলুপ্তিকালে সমিতির কোন দায় দেনা থাকলে সর্বশেষ দায়িত্ব পালনকারী কার্যনির্বাহী পরিষদের সদস্যগণ ব্যক্তিগতভাবে দায়ী থাকবেন।</p>',
    )
    + '<p style="text-align:center;font-weight:700;color:#0e5e40;margin:1.5rem 0 0.5rem;">— সমাপ্ত —</p>'
    + '</div>'
)

page(
    'constitution',
    'সমিতির গঠনতন্ত্র (Constitution)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের পূর্ণাঙ্গ গঠনতন্ত্র (ধারা-১ থেকে ধারা-২৫)।',
    'গঠনতন্ত্র · CONSTITUTION',
    'hall',
    block('html', constitution_html)
    + btns(('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('লক্ষ্য দেখুন', '/aims/'), ('রেজিস্ট্রেশন ডকুমেন্টস', '/registration-documents/')),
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
    pdf_doc_section(
        'প্রস্তাবিত ও চলমান সমঝোতা স্মারক',
        [
            {'num': '১.', 'subheading': 'হেলথ কেয়ার ও ডায়াগনস্টিক', 'text': 'অনুমোদিত পেনশনার কার্ড প্রদর্শনে বিশেষায়িত হাসপাতাল ও প্যাথলজি ল্যাবে ২০%–৩০% ছাড়ের সমঝোতা স্মারক।'},
            {'num': '২.', 'subheading': 'ওষুধ ও ফার্মেসি', 'text': 'দীর্ঘমেয়াদি রোগের ওষুধে সাশ্রয়ী কর্পোরেট ছাড় ও অগ্রাধিকার সেবা।'},
            {'num': '৩.', 'subheading': 'আইনি, ব্যাংক ও আর্থিক পরামর্শ', 'text': 'ePPO/PPO নবায়ন, পারিবারিক পেনশন ও ওয়ারিশ সনদ সহায়তা পার্টনারশিপ।'},
            {'num': '৪.', 'subheading': 'ভ্রমণ ও প্রবীণ ক্লাব সুবিধা', 'text': 'সিনিয়র সিটিজেনদের অভ্যন্তরীণ যাতায়াত ও মিলনায়তন ব্যবহারের প্রাতিষ্ঠানিক চুক্তিপত্র।'},
        ],
    )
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
    group(
        block(
            'html',
            '<div class="pks-leaflet-header-card">'
            '<div class="pks-leaflet-banner">কর্তনকৃত ৫০% আনুতোষিক ফেরৎ চাই</div>'
            '<div class="pks-leaflet-body">'
            '<p class="pks-leaflet-submotto">ন্যায়ভিত্তিক, বৈষম্যহীন এবং মানবিক পেনশন নীতি প্রণয়নসহ পেনশনার<br>ও দেশের প্রবীণ নাগরিকদের জন্য স্বতন্ত্র মন্ত্রণালয় চাই।</p>'
            '<h2 class="pks-leaflet-org-bn">পেনশনার কল্যাণ সমিতি, বাংলাদেশ</h2>'
            '<p class="pks-leaflet-org-en">PENSIONERS WELFARE ASSOCIATION, BANGLADESH</p>'
            '<p class="pks-leaflet-reg">“গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধনপ্রাপ্ত।”</p>'
            '<div class="pks-leaflet-salutation">'
            '<p>সম্মানিত পেনশনার ভাই ও বোনেরা, আসসালামু আলাইকুম।</p>'
            '<p>সারা জীবন শ্রম ও মেধা দিয়ে দেশ ও সমাজের সেবা করার পর শেষ বয়সে মর্যাদার সাথে বেঁচে থাকা প্রতিটি নাগরিকের মৌলিক অধিকার। কিন্তু বর্তমান পেনশন ব্যবস্থায় অমানবিক, বৈষম্য, জটিলতা এবং বাজার দরের সাথে অসামঞ্জস্য ভাতার কারনে অবসরপ্রাপ্ত প্রবীণ নাগরিকগণ চরম মানবেতর জীবনযাপন করতেছেন। মানবিক বিবেচনায় অবিলম্বে আমাদের ন্যায্য অধিকার প্রতিষ্ঠা করার জন্য সদাশয় সরকারের প্রতি জোর দাবী জানাচ্ছি।</p>'
            '</div>'
            '<div class="pks-leaflet-section-pill">আমাদের ১০ দফা ন্যায্য দাবীসমূহ</div>'
            '</div>'
            '</div>'
        )
        + query('pks_demand', 10, 'agenda-list', query_id=4, full_content=True)
        + block(
            'html',
            '<div class="pks-leaflet-footer-card">'
            '<p>এতদসংক্রান্ত বিষয়ে পেনশনারের আনুতোষিক থেকে কর্তনকৃত অর্থ জমা রাখা এবং পেনশন প্রদানের স্বচ্ছ হিসাব রাখার প্রয়োজনে “পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয়” প্রতিষ্ঠাসহ প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” পালনের ব্যবস্থা গ্রহণসহ সর্বক্ষেত্রে (সামরিক/বেসামরিক) “Same Grade Same Pension” নীতি-২০২৮ সালের মধ্যে জুলাই মাসের মধ্যে চালু করার জন্য সদাশয় সরকারের প্রতি জোর দাবি জানাচ্ছি।</p>'
            '<p>এমতাবস্থায়, প্রবীণ পেনশনারদের উপরোক্ত ন্যায্য দাবিসমূহ বাস্তবায়ন করার লক্ষ্যে গঠনমূলকভাবে (Constructive way) ঐক্যবদ্ধ থাকার জন্য দেশের সকল পেনশনারদের প্রতি উদাত্ত আহ্বান জানাচ্ছি।</p>'
            '<p class="pks-leaflet-behalf">গণপ্রজাতন্ত্রী বাংলাদেশের পেনশনভুক্ত সকল কর্মকর্তা-কর্মচারীদের পক্ষে</p>'
            '<div class="pks-leaflet-signatories">'
            '<div class="pks-leaflet-sig"><strong>প্রকৌশলী এমএইচ রশিদ</strong><span>সাধারণ সম্পাদক,</span><span>পেনশনার কল্যাণ সমিতি, বাংলাদেশ।</span></div>'
            '<div class="pks-leaflet-sig"><strong>লেঃ কমান্ডার এসএএম মনিরুল ইসলাম (অব: বি এন)</strong><span>সভাপতি,</span><span>পেনশনার কল্যাণ সমিতি, বাংলাদেশ।</span></div>'
            '</div>'
            '<div class="pks-leaflet-contacts">'
            '<p class="pks-leaflet-publicity">প্রচারেঃ পেনশনার কল্যাণ সমিতি, বাংলাদেশ</p>'
            '<p>(সভাপতি: ০১৩১৬-৩৬৬৭০৬, সাধারণ সম্পাদকঃ ০১৭১১-২৪৫৬৬৬</p>'
            '<p>সাংগঠনিক সম্পাদকঃ ০১৮১৮-৫১৪৩১৩, অর্থ সম্পাদকঃ ০১৭১১-৪৬৯৫৫৪</p>'
            '<p>প্রচার ও প্রকাশনা সম্পাদকঃ ০১৫৩৭-৪১৩৯৪৬)।</p>'
            '</div>'
            '<div class="pks-leaflet-whatsapp-bar">সদস্য ফর্ম সংগ্রহ করতে যোগাযোগ করুনঃ ০১৭১১-৪৬৯৫৫৪ (WhatsApp)</div>'
            '<p class="pks-leaflet-website">website: www.pensionerswelfareassociation.org</p>'
            '</div>'
        ),
        cls='pks-advocacy-leaflet',
        align='wide',
    ),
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
    pdf_doc_section(
        'বাৎসরিক কর্মপরিকল্পনা (২০২৬–২০২৮)',
        [
            {'num': '১.', 'subheading': '৬৪ জেলা সম্মেলন', 'text': 'সকল জেলা ও সিটি কর্পোরেশনে সদস্য সংগ্রহ ও কমিটি গঠন কার্যক্রম।'},
            {'num': '২.', 'subheading': '২৭ জুন জাতীয় পেনশন দিবস', 'text': 'জাতীয় পেনশন দিবস পালনের লক্ষ্যে সেমিনার, মতবিনিময় ও শোভাযাত্রা।'},
            {'num': '৩.', 'subheading': 'জুলাই ২০২৮ লক্ষ্যমাত্রা', 'text': 'Same Grade Same Pension নীতি বাস্তবায়নের জাতীয় লক্ষ্য।'},
            {'num': '৪.', 'subheading': 'রেজুলুশন ও নথিপত্র সংরক্ষণ', 'text': 'সাধারণ সভা, বার্ষিক বাজেট, নিরীক্ষা ও মন্ত্রণালয় পর্যায়ে পেশকৃত স্মারকলিপি ও সভার কার্যবিবরণী।'},
        ],
    )
    + btns(('সাধারণ সভা রেজোলিউশন', '/general-meeting-resolutions/'), ('বার্ষিক আয়-ব্যয়ের হিসাব', '/annual-accounts/'), ('সদস্য নিবন্ধন ফর্ম', '/membership/')),
)

page(
    'annual-budget',
    'বার্ষিক বাজেট (২০২৬–২০২৭)',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের ২০২৬–২০২৭ অর্থবছরের অনুমোদিত বার্ষিক বাজেট ও খাতভিত্তিক বরাদ্দ।',
    'বার্ষিক বাজেট · ANNUAL BUDGET 2026–2027',
    'notes',
    pdf_doc_section(
        'বাজেটের প্রধান খাতসমূহ (২০২৬–২০২৭)',
        [
            {'num': '১.', 'subheading': 'সদস্য কল্যাণ ও চিকিৎসা সহায়তা', 'text': '৬৫+ বয়সী সদস্যদের ফ্রি হেলথ ক্যাম্প, ডায়াগনস্টিক ও জরুরি সহায়তা তহবিল।'},
            {'num': '২.', 'subheading': 'সাংগঠনিক ও শাখা কার্যক্রম', 'text': '৮ বিভাগ, ৬৪ জেলা ও উপজেলা পর্যায়ের মতবিনিময় সভা ও ২৭ জুন জাতীয় পেনশন দিবস উদ্‌যাপন।'},
            {'num': '৩.', 'subheading': 'প্রকাশনা ও ডিজিটাল সেবা', 'text': 'মূল লিফলেট, ওয়েবসাইট পরিচালনা ও সদস্য নিবন্ধন নথিপত্র ব্যবস্থাপনা।'},
        ],
    )
    + btns(('বার্ষিক কর্মপরিকল্পনা', '/annual-plan/'), ('বার্ষিক আয়-ব্যয়ের নিরীক্ষিত হিসাব', '/annual-accounts/'), ('হোমপেজ', '/')),
)

page(
    'annual-activity-report',
    'বার্ষিক কার্যক্রম প্রতিবেদন (২০২৬–২০২৭)',
    'সারা দেশে পেনশনার কল্যাণ সমিতি, বাংলাদেশের ২০২৬–২০২৭ মেয়াদের বাস্তবায়িত কর্মসূচি ও অগ্রগতির প্রতিবেদন।',
    'বার্ষিক কার্যক্রম প্রতিবেদন · ANNUAL ACTIVITY REPORT',
    'hall',
    pdf_doc_section(
        'বাস্তবায়িত প্রধান কার্যক্রমসমূহ (২০২৬–২০২৭)',
        [
            {'num': '১.', 'subheading': 'সাংগঠনিক অগ্রগতি', 'text': 'কেন্দ্রীয়, উপদেষ্টা, বিভাগীয়, জেলা ও উপজেলা পর্যায়ে সমন্বয় সভা ও সদস্য নিবন্ধন সম্পন্ন।'},
            {'num': '২.', 'subheading': 'অ্যাডভোকেসি ও পেনশন দিবস', 'text': '৫০% কর্তনকৃত আনুতোষিক ফেরৎ ও Same Grade Same Pension ২০২৮ দাবিতে জাতীয় সেমিনার ও গণসংযোগ।'},
            {'num': '৩.', 'subheading': 'সামাজিক ও স্বাস্থ্যসেবা', 'text': 'প্রবীণ স্বাস্থ্য ক্যাম্প, ডিজিটাল কর্মশালা ও ফটো/ভিডিও ডকুমেন্টেশন।'},
        ],
    )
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
    pdf_doc_section(
        'সাধারণ সভার গৃহীত রেজোলিউশন',
        [
            {'num': '১.', 'subheading': 'বার্ষিক সাধারণ সভা', 'text': '৬৪ জেলা কমিটি সমন্বয়, ১০ দফা দাবি বাস্তবায়ন ও ২৭ জুন জাতীয় পেনশন দিবস পালনের সিদ্ধান্তসমূহ।'},
            {'num': '২.', 'subheading': 'সাংগঠনিক কাঠামো', 'text': 'কেন্দ্রীয় নির্বাহী কমিটি (২০২৫–২০২৬), উপদেষ্টা পরিষদ ও বিভাগীয়/জেলা সমন্বয়ক অনুমোদন।'},
            {'num': '৩.', 'subheading': 'সদস্য কল্যাণ', 'text': 'সদস্যপদ নিবন্ধন, কল্যাণ তহবিল ও সেবামূলক স্বাস্থ্য ক্যাম্প পরিচালনা সংক্রান্ত অনুমোদিত প্রস্তাবনা।'},
        ],
    )
    + btns(('বার্ষিক পরিকল্পনা', '/annual-plan/'), ('বার্ষিক আয়-ব্যয়ের হিসাব', '/annual-accounts/'), ('হোমপেজ', '/')),
)

page(
    'annual-accounts',
    'বার্ষিক আয়-ব্যয়ের হিসাব',
    'পেনশনার কল্যাণ সমিতি, বাংলাদেশের বার্ষিক বাজেট, সদস্য ফি ও আয়-ব্যয়ের স্বচ্ছ হিসাব বিবরণী।',
    'বার্ষিক আয়-ব্যয়ের হিসাব · ANNUAL ACCOUNTS',
    'notes',
    pdf_doc_section(
        'বার্ষিক আয়-ব্যয় ও তহবিল ব্যবস্থাপনা',
        [
            {'num': '১.', 'subheading': 'আয়ের খাতসমূহ', 'text': 'নতুন সদস্য ভর্তি ফি (৫০০/-), বার্ষিক নবায়ন ফি (১,০০০/-), আজীবন সদস্য চাঁদা ও অনুদান।'},
            {'num': '২.', 'subheading': 'ব্যয়ের খাতসমূহ', 'text': 'প্রবীণ স্বাস্থ্য ক্যাম্প, সাংগঠনিক সভা ও সেমিনার, দাপ্তরিক পরিচালনা, লিফলেট-প্রকাশনা ও জরুরি সদস্য সহায়তা।'},
            {'num': '৩.', 'subheading': 'অডিট ও প্রতিবেদন', 'text': 'প্রতি অর্থবছর শেষে অর্থ সম্পাদকের তত্ত্বাবধানে নিরীক্ষিত বার্ষিক আয়-ব্যয়ের হিসাব সাধারণ সভায় উপস্থাপিত হয়।'},
        ],
    )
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
    h('২৭ জুন জাতীয় পেনশন দিবস')
    + btns(('স্বতন্ত্র মন্ত্রণালয় প্রস্তাব', '/ministry-proposal/')),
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
        ('৬৪টি জেলা', 'যেসব জেলায় আমাদের সদস্য যুক্ত আছেন (ডেমো)', ''),
        ('২,৪৫০+ সদস্য', 'মোট নিবন্ধিত সাধারণ ও আজীবন সদস্য (ডেমো)', 'is-navy'),
        ('৬৪টি কমিটি', 'মোট জেলা ও সমন্বয় কমিটি (ডেমো)', 'is-red'),
    ])
    + block('shortcode', '[pks_member_map default_district="ঢাকা" title="বাংলাদেশ সদস্য মানচিত্র (৬৪ জেলা)" kicker="লাইভ ৩ডি বাংলাদেশ ম্যাপ · ৬৪ জেলা"]')
    + h('সাধারণ সদস্যদের ৬৪ জেলাভিত্তিক তালিকা ও প্রোফাইল')
    + p('জেলা কমিটিসমূহের (৬৪ জেলা) মতোই জেলা বেছে নিন বা জেলার নাম লিখুন, তারপর জেলায় ক্লিক করে নিচে ওই জেলার সাধারণ ও আজীবন সদস্যদের তালিকা এবং প্রোফাইল দেখুন:')
    + block('shortcode', '[pks_district_hub mode="members" default_tier="all" show_divisions="no" title="সাধারণ সদস্যদের জেলাভিত্তিক তালিকা" kicker="সিনিয়র-বান্ধব ৬৪ জেলা সদস্য ডিরেক্টরি · ৬৪ জেলা তালিকা"]')
    + btns(('সদস্য নিবন্ধন ফর্ম', '/membership/'), ('জেলা কমিটিসমূহ (৬৪ জেলা)', '/branches/'), ('নির্বাহী কমিটি (২০২৫–২০২৬)', '/committee/')),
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
    'membership-instructions',
    'সদস্য নিবন্ধন নির্দেশনা',
    'সদস্য নিবন্ধন ফর্ম পূরণের পূর্বে গুরুত্বপূর্ণ নির্দেশনা ও নিয়মাবলী।',
    'নির্দেশনা · INSTRUCTIONS',
    'hero-1',
    group(
        block('heading', '<h2 class="wp-block-heading pks-pdf-doc-title">সদস্য নিবন্ধন নির্দেশনা</h2>', className='pks-pdf-doc-title')
        + group(
            p('প্রিয় সহকর্মী,')
            + p('পেনশনার কল্যাণ সমিতি, বাংলাদেশ-এর সাংগঠনিক কার্যক্রমকে আরও সুসংগঠিত, কার্যকর ও শক্তিশালী করার লক্ষ্যে সদস্য নিবন্ধন কার্যক্রম শুরু করা হয়েছে।')
            + p('সমিতির সদস্য হিসেবে যুক্ত হতে আগ্রহী সকলকে অনুরোধ করা যাচ্ছে, নিচের Member Registration Form-টি ধৈর্যসহকারে, মনোযোগ দিয়ে এবং সঠিক ও পূর্ণাঙ্গ তথ্যের মাধ্যমে পূরণ করুন। নিজে ফর্ম পূরণ করতে অসুবিধা হলে পরিবারের সদস্য, সহকর্মী অথবা বিশ্বস্ত ব্যক্তির সহযোগিতা নিতে পারেন।')
            + p('ফর্মটি পূরণ করার পর Submit করার আগে প্রতিটি তথ্য পুনরায় ভালোভাবে যাচাই ও রিভিউ করুন। প্রদত্ত তথ্যের কোনো ভুল, অসম্পূর্ণতা বা অসঙ্গতির কারণে নিবন্ধনে ত্রুটি হলে তার দায়ভার সংশ্লিষ্ট তথ্য প্রদানকারীর। তাই প্রয়োজনীয় কাগজপত্র ও তথ্য যাচাই করে ফর্ম পূরণ করার জন্য বিশেষভাবে অনুরোধ করা হচ্ছে।')
            + p('ফর্মে প্রদত্ত তথ্য সদস্য নিবন্ধন, সদস্য তালিকা প্রস্তুত, যোগাযোগ রক্ষা এবং সমিতির সাংগঠনিক কার্যক্রম পরিচালনার প্রয়োজনে ব্যবহার করা হবে। সমিতি প্রাপ্ত তথ্য যথাসম্ভব দায়িত্বশীলভাবে সংরক্ষণ ও ব্যবহারের বিষয়ে সচেষ্ট থাকবে। প্রয়োজন ছাড়া ব্যক্তিগত তথ্য প্রকাশ বা তৃতীয় পক্ষের কাছে প্রদান না করার বিষয়ে সমিতি সতর্ক থাকবে।')
            + p('ভবিষ্যতে সমিতির ওয়েবসাইট চালু হলে সদস্যদের জন্য Personal Account ও Public Profile Page চালু করা হতে পারে। সে ক্ষেত্রে বর্তমানে প্রদত্ত তথ্যের কিছু অংশ পুনরায় ওয়েবসাইটে প্রদান, যাচাই বা আপলোড করার প্রয়োজন হতে পারে। তাই ফর্মে প্রদত্ত তথ্য ও প্রয়োজনীয় কাগজপত্রের একটি কপি ভবিষ্যতের জন্য সংরক্ষণ করে রাখার অনুরোধ করা হচ্ছে।')
            + p('সঠিক তথ্য প্রদান করা সদস্যের দায়িত্ব এবং প্রাপ্ত তথ্য যথাযথভাবে সংরক্ষণ ও ব্যবহারে দায়িত্বশীল থাকা সমিতির অঙ্গীকার।')
            + p('আপনার আন্তরিক অংশগ্রহণ, সহযোগিতা ও দায়িত্বশীলতার মাধ্যমে আমাদের এই সম্মিলিত উদ্যোগ আরও সুসংগঠিত ও শক্তিশালী হবে।')
            + p('ধন্যবাদান্তে,<br><strong>পেনশনার কল্যাণ সমিতি, বাংলাদেশ</strong>'),
            'pks-pdf-doc-letter',
            'wide',
        ),
        'pks-pdf-doc',
        'wide',
    )
    + btns(('← সদস্য নিবন্ধন ফর্মে ফিরুন', '/membership/')),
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
# 5. নির্বাহী কমিটি ২০২৫–২০২৬ প্রোফাইল (কার্যকরী পরিষদ তালিকা অনুযায়ী ১৩ জন)
# ---------------------------------------------------------------------------
profiles = [
    ('president', 'সভাপতি — এস.এ.এম. মনিরুল ইসলাম', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · কলাবাগান, ঢাকা।', 'member-m1', 'ঢাকা', 'কলাবাগান, ঢাকা'),
    ('vice-president-1', 'সহ-সভাপতি — মোঃ নজরুল ইসলাম', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · মালিবাগ, ঢাকা।', 'member-m2', 'ঢাকা', 'মালিবাগ, ঢাকা'),
    ('vice-president-2', 'সহ-সভাপতি — হাসান মোঃ আবু হান্নান', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · চট্টগ্রাম।', 'member-m3', 'চট্টগ্রাম', 'চট্টগ্রাম'),
    ('general-secretary', 'সাধারণ সম্পাদক — মোঃ হারুনুর রশিদ', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · বরিশাল।', 'member-m4', 'বরিশাল', 'বরিশাল'),
    ('joint-secretary', 'যুগ্ম-সাধারণ সম্পাদক — মোঃ শাহীন কামাল', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · সিরাজগঞ্জ।', 'member-m1', 'সিরাজগঞ্জ', 'সিরাজগঞ্জ'),
    ('organizing-secretary', 'সাংগঠনিক সম্পাদক — ফজলল হক মনোয়ার', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · কাজিপুর, সিরাজগঞ্জ।', 'member-m2', 'সিরাজগঞ্জ', 'কাজিপুর, সিরাজগঞ্জ'),
    ('treasurer', 'অর্থ সম্পাদক — মর্জিনা খাতুন', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · কুষ্টিয়া।', 'member-f1', 'কুষ্টিয়া', 'কুষ্টিয়া'),
    ('publicity-secretary', 'সাহিত্য ও প্রচার সম্পাদক — মোঃ ফারুক আহমেদ মেহেদী চৌধুরী', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · খুলনা।', 'member-m3', 'খুলনা', 'খুলনা'),
    ('office-secretary', 'দপ্তর সম্পাদক — মোঃ মাহাতাব উদ্দিন', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · উত্তর বাড্ডা, ঢাকা।', 'member-m4', 'ঢাকা', 'উত্তর বাড্ডা, ঢাকা'),
    ('women-affairs-secretary', 'মহিলা বিষয়ক সম্পাদক — মমতাজ বেগম', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · সিরাজগঞ্জ।', 'member-f2', 'সিরাজগঞ্জ', 'সিরাজগঞ্জ'),
    ('executive-member-1', 'নির্বাহী সদস্য — মোঃ সিরাজুল ইসলাম', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · কামরাঙ্গীরচর, ঢাকা।', 'member-m1', 'ঢাকা', 'কামরাঙ্গীরচর, ঢাকা'),
    ('executive-member-2', 'নির্বাহী সদস্য — মোঃ ইকবাল হোসেন', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · সোনাগাজী, ফেনী।', 'member-m2', 'ফেনী', 'সোনাগাজী, ফেনী'),
    ('executive-member-3', 'নির্বাহী সদস্য — শরীফ তজিবুর রহমান', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি · লোহাগড়া, নড়াইল।', 'member-m3', 'নড়াইল', 'লোহাগড়া, নড়াইল'),
]

_dist_to_div = {
    'ঢাকা': 'ঢাকা', 'মানিকগঞ্জ': 'ঢাকা', 'নরসিংদী': 'ঢাকা', 'টাঙ্গাইল': 'ঢাকা',
    'চট্টগ্রাম': 'চট্টগ্রাম', 'ফেনী': 'চট্টগ্রাম', 'লক্ষ্মীপুর': 'চট্টগ্রাম', 'নোয়াখালী': 'চট্টগ্রাম', 'কক্সবাজার': 'চট্টগ্রাম', 'কুমিল্লা': 'চট্টগ্রাম',
    'বরিশাল': 'বরিশাল',
    'সিরাজগঞ্জ': 'রাজশাহী', 'পাবনা': 'রাজশাহী',
    'কুষ্টিয়া': 'খুলনা', 'খুলনা': 'খুলনা', 'নড়াইল': 'খুলনা', 'মাগুরা': 'খুলনা',
    'ময়মনসিংহ': 'ময়মনসিংহ',
}

_founder_slugs = {
    'organizing-secretary': '1',
    'general-secretary': '1',
    'treasurer': '2',
    'publicity-secretary': '2',
}

for cidx, (slug, title, summary, image, ec_dist, ec_upazila) in enumerate(profiles, start=1):
    role_short = title.split(' — ')[0]
    ec_name = title.split(' — ', 1)[1] if ' — ' in title else title
    ec_div = _dist_to_div.get(ec_dist, 'ঢাকা')
    ec_groups = ['committee', 'founder', 'member'] if slug in _founder_slugs else ['committee', 'member']
    content = (
        stat_strip([
            (f'PWAB-2026-{cidx:03d}', 'সদস্য নং', 'is-navy'),
            (role_short, 'নির্বাহী পদবি', ''),
            (ec_dist, 'জেলা', 'is-red'),
        ])
        + group(
            p('নির্বাহী কমিটি ২০২৫–২০২৬ · EXECUTIVE PORTFOLIO', 'eyebrow')
            + h('দায়িত্ব ও দাপ্তরিক পরিচিতি')
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্য নং:</strong> PWAB-2026-{cidx:03d}</li><li><strong>পদবি ও নাম:</strong> {esc(title)}</li><li><strong>পেশা:</strong> অবসরপ্রাপ্ত সরকারি চাকুরিজীবি</li><li><strong>জেলা / এলাকা:</strong> {esc(ec_upazila)} ({esc(ec_div)} বিভাগ)</li><li><strong>পরিষদ মেয়াদ:</strong> ২০২৫–২০২৬ (কেন্দ্রীয় নির্বাহী কমিটি)</li></ul>'),
            'pks-ice-card',
        )
        + btns(('নির্বাহী কমিটি তালিকা', '/committee/'), ('সাধারণ সদস্য তালিকা', '/general-members/'))
    )
    extra_roles = f'কেন্দ্রীয় নির্বাহী কমিটি · {role_short}' + (' · প্রতিষ্ঠাতা সদস্য' if slug in _founder_slugs else '')
    ec_meta = {
        '_pks_member_no': f'PWAB-2026-{cidx:03d}',
        '_pks_member_name_bn': ec_name,
        '_pks_member_district': ec_dist,
        '_pks_member_upazila': ec_upazila.split(',')[0].strip(),
        '_pks_member_division': ec_div,
        '_pks_member_employer': 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি',
        '_pks_member_service_type': 'সরকারি (অবসরপ্রাপ্ত)',
        '_pks_member_tier': role_short,
        '_pks_extra_roles': extra_roles,
    }
    if slug in _founder_slugs:
        ec_meta['_pks_founder_tier'] = _founder_slugs[slug]
    add(
        slug,
        title,
        summary,
        content,
        'pks_profile',
        image=image,
        member_group=ec_groups,
        meta=ec_meta,
    )

# ---------------------------------------------------------------------------
# 5b. উপদেষ্টা পরিষদ (শুধু ১টি করে ডেমো কার্ড ডিজাইন; প্রতিষ্ঠাতা ৪ জন কমিটি থেকে সংযুক্ত)
# ---------------------------------------------------------------------------

advisor_profiles = [
    ('advisor-demo-slot', 'সম্মানিত উপদেষ্টা — নাম যুক্ত হবে (ডেমো কার্ড)', 'উপদেষ্টা পরিষদ · ডেমো কার্ড ডিজাইন (নতুন তথ্য যুক্ত হলে এখানে প্রকাশিত হবে)', 'member-m1', 'PWAB-DEMO', 'উপদেষ্টা (ডেমো)', 'কেন্দ্রীয় পরামর্শক পরিষদ', 'উপদেষ্টা পরিষদের অনুমোদিত তথ্য যুক্ত হলে এই কার্ড ডিজাইনে প্রদর্শিত হবে।', 'Civilian'),
]

for a_slug, a_name, a_summary, a_img, a_no, a_role, a_dept, a_bio, a_srv in advisor_profiles:
    a_content = (
        stat_strip([
            (a_no, 'সদস্য নং', 'is-navy'),
            (a_role, 'উপদেষ্টা ক্ষেত্র', 'is-red' if a_no == 'PWAB-DEMO' else ''),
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
            '_pks_extra_roles': a_role,
        },
    )

# ---------------------------------------------------------------------------
# 5c. আঞ্চলিক নেটওয়ার্ক (প্রতিটি ক্যাটাগরিতে শুধু ১টি করে ডেমো কার্ড ডিজাইন)
# ---------------------------------------------------------------------------
regional_entries = [
    ('div-demo-slot', 'বিভাগীয় সমন্বয়ক — নাম যুক্ত হবে (ডেমো কার্ড)', 'বিভাগীয় কমিটি · ডেমো কার্ড ডিজাইন', 'member-m1', 'divisional', 'PWAB-DEMO', 'বিভাগীয় কমিটি (ডেমো)', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত কর্মকর্তা', 'বিভাগীয় কমিটির তথ্য যুক্ত হলে এই কার্ড ডিজাইনে প্রদর্শিত হবে।', '/divisional-committees/'),
    ('dist-demo-slot', 'জেলা সমন্বয়ক — নাম যুক্ত হবে (ডেমো কার্ড)', 'জেলা কমিটি · ডেমো কার্ড ডিজাইন', 'member-m1', 'district', 'PWAB-DEMO', 'জেলা কমিটি (ডেমো)', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত কর্মকর্তা', 'জেলা কমিটির তথ্য যুক্ত হলে এই কার্ড ডিজাইনে প্রদর্শিত হবে।', '/branches/'),
    ('ccn-demo-slot', 'উত্তর সিটি সমন্বয়ক — নাম যুক্ত হবে (ডেমো কার্ড)', 'ঢাকা উত্তর সিটি কর্পোরেশন · ডেমো কার্ড ডিজাইন', 'member-m1', 'citycorp-north', 'PWAB-DEMO', 'উত্তর সিটি (ডেমো)', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত কর্মকর্তা', 'ঢাকা উত্তর সিটি কর্পোরেশন কমিটির তথ্য যুক্ত হলে এখানে প্রদর্শিত হবে।', '/north-city-corporation/'),
    ('ccs-demo-slot', 'দক্ষিণ সিটি সমন্বয়ক — নাম যুক্ত হবে (ডেমো কার্ড)', 'ঢাকা দক্ষিণ সিটি কর্পোরেশন · ডেমো কার্ড ডিজাইন', 'member-m1', 'citycorp-south', 'PWAB-DEMO', 'দক্ষিণ সিটি (ডেমো)', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত কর্মকর্তা', 'ঢাকা দক্ষিণ সিটি কর্পোরেশন কমিটির তথ্য যুক্ত হলে এখানে প্রদর্শিত হবে।', '/south-city-corporation/'),
    ('cc-demo-slot', 'সিটি কর্পোরেশন সমন্বয়ক — নাম যুক্ত হবে (ডেমো কার্ড)', 'সিটি কর্পোরেশন কমিটি · ডেমো কার্ড ডিজাইন', 'member-m1', 'citycorp', 'PWAB-DEMO', 'সিটি কর্পোরেশন (ডেমো)', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত কর্মকর্তা', 'সিটি কর্পোরেশন কমিটির তথ্য যুক্ত হলে এই কার্ড ডিজাইনে প্রদর্শিত হবে।', '/city-corporation-committees/'),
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
        member_group=r_group,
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
# 6. অনুমোদিত সাধারণ সদস্য প্রোফাইল (সদস্য তালিকা PDF অনুযায়ী ২৬ জন অনন্য সাধারণ সদস্য)
# ---------------------------------------------------------------------------
demo_members = [
    ('member-shamsul-alam', 'Shamsul Alam', 'সাধারণ সদস্য · নড়াইল · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m1', 'PWAB-2026-014', 'শামছুল আলম', 'নড়াইল', 'খুলনা', 'নড়াইল', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-kazi-shamsuddin', 'Kazi Mohammad Shamsuddin', 'সাধারণ সদস্য · লক্ষ্মীপুর সদর, লক্ষ্মীপুর · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m2', 'PWAB-2026-015', 'কাজী মোহাম্মদ শামছুদ্দিন', 'লক্ষ্মীপুর সদর', 'চট্টগ্রাম', 'লক্ষ্মীপুর', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-arju-miah', 'Md. Arju Miah', 'সাধারণ সদস্য · ধামরাই, ঢাকা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m3', 'PWAB-2026-016', 'মোঃ আরজু মিয়া', 'ধামরাই', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-motalib-hossain', 'K.M. Motalib Hossain', 'সাধারণ সদস্য · পল্লবী, ঢাকা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m4', 'PWAB-2026-017', 'কে.এম মোতালিব হোসেন', 'পল্লবী', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-hafizur-rahman', 'Agriculturist Md. Hafizur Rahman', 'সাধারণ সদস্য · মিরপুর, ঢাকা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m1', 'PWAB-2026-018', 'কৃষিবিদ মো: হাফিজুর রহমান', 'মিরপুর', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-zahidur-rahman', 'Suha: Zahidur Rahman Biswas', 'সাধারণ সদস্য · সিংগাইর, মানিকগঞ্জ · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m2', 'PWAB-2026-019', 'সুহা: জাহিদুর রহমান বিশ্বাস', 'সিংগাইর', 'ঢাকা', 'মানিকগঞ্জ', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-anwar-hossain-bhuiyan', 'Md. Anwar Hossain Bhuiyan', 'সাধারণ সদস্য · শিবপুর, নরসিংদী · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m3', 'PWAB-2026-020', 'মোঃ আনোয়ার হোসেন ভূঞা', 'শিবপুর', 'ঢাকা', 'নরসিংদী', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-anwar-hossain-dhaka', 'Md. Anwar Hossain', 'সাধারণ সদস্য · ঝিগাতলা, ঢাকা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m4', 'PWAB-2026-021', 'মোহ: আনোয়ার হোসেন', 'ঝিগাতলা', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-abdullah-mymensingh', 'Md. Abdullah', 'সাধারণ সদস্য · গফরগাঁও, ময়মনসিংহ · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m1', 'PWAB-2026-022', 'মোঃ আবদুল্লাহ', 'গফরগাঁও', 'ময়মনসিংহ', 'ময়মনসিংহ', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-shafiqul-islam-pabna', 'Md. Shafiqul Islam', 'সাধারণ সদস্য · পাবনা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m2', 'PWAB-2026-023', 'মোঃ শফিকুল ইসলাম', 'পাবনা', 'রাজশাহী', 'পাবনা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-abdul-matin-dhaka', 'Md. Abdul Matin', 'সাধারণ সদস্য · যাত্রাবাড়ী, ঢাকা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m3', 'PWAB-2026-024', 'মোঃ আব্দুল মতিন', 'যাত্রাবাড়ী', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-abdur-razzak', 'Md. Abdur Razzak', 'সাধারণ সদস্য · কাজিপুর, সিরাজগঞ্জ · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m4', 'PWAB-2026-025', 'মোঃ আব্দুর রাজ্জাক', 'কাজিপুর', 'রাজশাহী', 'সিরাজগঞ্জ', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-mosharek-chowdhury', 'Mosharek Hossain Chowdhury', 'সাধারণ সদস্য · লক্ষ্মীপুর · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m1', 'PWAB-2026-026', 'মোশাররেক হোসেন চৌধুরী', 'লক্ষ্মীপুর সদর', 'চট্টগ্রাম', 'লক্ষ্মীপুর', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-mohiuddin-ahmad', 'Md. Mohiuddin Ahmad', 'সাধারণ সদস্য · কমলনগর, লক্ষ্মীপুর · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m2', 'PWAB-2026-027', 'মোঃ মহিউদ্দিন আহম্মদ', 'কমলনগর', 'চট্টগ্রাম', 'লক্ষ্মীপুর', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-moin-uddin-noakhali', 'A.K.M. Moin Uddin Ahmed', 'সাধারণ সদস্য · বেগমগঞ্জ, নোয়াখালী · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m3', 'PWAB-2026-028', 'এ.কে.এম মইন উদ্দিন আহমেদ', 'বেগমগঞ্জ', 'চট্টগ্রাম', 'নোয়াখালী', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-hemayetul-khulna', 'Md. Hemayetul Islam', 'সাধারণ সদস্য · খালিশপুর, খুলনা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m4', 'PWAB-2026-029', 'মোঃ হেমায়েতুল ইসলাম', 'খালিশপুর', 'খুলনা', 'খুলনা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-lutfur-magura', 'Kazi Lutfur Rahman', 'সাধারণ সদস্য · শ্রীপুর, মাগুরা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m1', 'PWAB-2026-030', 'কাজী লুৎফুর রহমান', 'শ্রীপুর', 'খুলনা', 'মাগুরা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-shafiqul-tangail', 'Md. Shafiqul Islam (Tangail)', 'সাধারণ সদস্য · কালিহাতী, টাঙ্গাইল · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m2', 'PWAB-2026-031', 'মোঃ শফিকুল ইসলাম', 'কালিহাতী', 'ঢাকা', 'টাঙ্গাইল', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-latifa-khanam', 'Latifa Khanam', 'সাধারণ সদস্য · সিরাজগঞ্জ · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-f1', 'PWAB-2026-032', 'লতিফা খানম', 'সিরাজগঞ্জ', 'রাজশাহী', 'সিরাজগঞ্জ', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-jafar-ullah-feni', 'Md. Jafar Ullah', 'সাধারণ সদস্য · সোনাগাজী, ফেনী · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m3', 'PWAB-2026-033', 'মোহাঃ জাফর উল্যাহ', 'সোনাগাজী', 'চট্টগ্রাম', 'ফেনী', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-solaiman-sarker', 'Md. Solaiman Sarker', 'সাধারণ সদস্য · শাহজাহানপুর, সিরাজগঞ্জ · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m4', 'PWAB-2026-034', 'মোঃ সোলায়মান সরকার', 'শাহজাহানপুর', 'রাজশাহী', 'সিরাজগঞ্জ', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-jafar-alam-coxsbazar', 'Jafar Alam Chowdhury', 'সাধারণ সদস্য · উখিয়া, কক্সবাজার · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m1', 'PWAB-2026-035', 'জাফর আলম চৌধুরী', 'উখিয়া', 'চট্টগ্রাম', 'কক্সবাজার', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-abdul-malek-barishal', 'Abdul Malek Howlader', 'সাধারণ সদস্য · বরিশাল সদর, বরিশাল · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m2', 'PWAB-2026-036', 'আবদুল মালেক হাওলাদার', 'বরিশাল সদর', 'বরিশাল', 'বরিশাল', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-jasim-uddin-cumilla', 'Md. Jasim Uddin', 'সাধারণ সদস্য · দেবিদ্বার, কুমিল্লা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m3', 'PWAB-2026-037', 'মোঃ জসিম উদ্দিন', 'দেবিদ্বার', 'চট্টগ্রাম', 'কুমিল্লা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-maruf-hossain-kushtia', 'Md. Maruf Hossain', 'সাধারণ সদস্য · দৌলতপুর, কুষ্টিয়া · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-m4', 'PWAB-2026-038', 'মোঃ মারুফ হোসেন', 'দৌলতপুর', 'খুলনা', 'কুষ্টিয়া', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
    ('member-hasneara-afroz', 'Hasneara Afroz', 'সাধারণ সদস্য · উত্তরা, ঢাকা · অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'member-f2', 'PWAB-2026-039', 'হাসনেয়ারা আফরোজ', 'উত্তরা', 'ঢাকা', 'ঢাকা', 'অবসরপ্রাপ্ত সরকারি চাকুরিজীবি', 'Civilian', 'সাধারণ সদস্য'),
]

for slug, title, summary, image, mno, name_bn, upazila, division, district, employer, srv, tier in demo_members:
    m_content = (
        stat_strip([
            (mno, 'সদস্যপদ নম্বর', 'is-navy'),
            (district + ' (' + division + ')', 'জেলা ও বিভাগ', ''),
            (tier, 'সদস্যপদ', 'is-red'),
        ])
        + group(
            p('অনুমোদিত সদস্য পরিচিতি · VERIFIED MEMBER PROFILE', 'eyebrow')
            + h('সদস্য পরিচিতি ও পাবলিক তথ্য')
            + block('list', f'<ul class="wp-block-list"><li><strong>সদস্যপদ নম্বর (Member ID):</strong> {esc(mno)}</li><li><strong>সদস্যের নাম (বাংলা):</strong> {esc(name_bn)}</li><li><strong>Full Name (English):</strong> {esc(title)}</li><li><strong>উপজেলা ও জেলা:</strong> {esc(upazila)}, {esc(district)} ({esc(division)} বিভাগ)</li><li><strong>চাকরির ধরন (Type of Service):</strong> {esc(srv)}</li><li><strong>পেশা:</strong> {esc(employer)}</li><li><strong>সংগঠনে সদস্যপদ (Membership / Role):</strong> {esc(tier)}</li></ul>')
            + p('<em>নোট: ব্যক্তিগত NID, জন্মতারিখ, মোবাইল নম্বর, পূর্ণ ঠিকানা ও স্বাক্ষর প্রাইভেসি নীতিমালা অনুযায়ী গোপন রাখা হয়েছে।</em>'),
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
            '_pks_member_upazila': upazila,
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
        '_pks_member_no': 'PWAB-2026-099',
        '_pks_member_ref': 'PWAB-DEMO-1001',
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
    avatar_url = f'/wp-content/uploads/2026/12/{img_key}.png' if img_key.startswith('member-') else ''
    member_no = str((item.get('meta') or {}).get('_pks_member_no') or '').strip()
    summary_txt = item['summary']
    if member_no and member_no not in summary_txt:
        summary_txt = f"{member_no} · {summary_txt}"
    entry = {
        'title': item['title'],
        'summary': summary_txt,
        'type': type_labels.get(item['kind'], 'পাতা'),
        'url': url,
    }
    if member_no:
        entry['member_no'] = member_no
    if avatar_url:
        entry['avatar'] = avatar_url
    search_idx.append(entry)
(ROOT / 'search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'theme/pensioner-kallyan/assets/search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Generated {len(data)} entries in plugin/pks-demo/content.json and {len(search_idx)} items in search-index.json')
