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

def a(text, url):
    return f'<a href="{esc(url, quote=True)}">{esc(text)}</a>'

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
    gradient = 'linear-gradient(90deg, rgba(0,37,58,0.95) 0%, rgba(0,37,58,0.82) 52%, rgba(0,37,58,0.34) 100%)'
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
    card += block('post-excerpt', moreText='View profile' if post_type == 'pks_profile' else ('Read article' if grid else 'Read details'), excerptLength=26)
    post_template = block('post-template', card, **({'layout': {'type': 'grid', 'columnCount': grid_columns}} if grid else {}))
    if pages:
        post_template += block('query-pagination', '<div class="wp-block-query-pagination">' + block('query-pagination-previous') + block('query-pagination-numbers') + block('query-pagination-next') + '</div>')
    no_results = block('query-no-results', p('Updates will appear here as they are published.'))
    return block('query', f'<div class="wp-block-query alignwide {cls}">{post_template}{no_results}</div>', queryId=query_id, query=props, align='wide', className=cls)

data = []

def add(slug, title, summary, content, kind='page', category=None, image=None, member_group=None, status='publish', meta=None):
    data.append(dict(slug=slug, title=title, summary=summary, content=content, kind=kind, category=category, image=image, member_group=member_group, status=status, meta=meta or {}))

def page(slug, title, summary, tag, cover_image, body):
    add(slug, title, summary, subpage_cover(cover_image, tag, title, summary) + section(body))

# ---------------------------------------------------------------------------
# 1. All 10 Demands from the Association Leaflet (with rich details + covers)
# ---------------------------------------------------------------------------
agenda = [
    (
        'gratuity-restoration',
        '01. Return of deducted 50% gratuity & pension parity',
        'Return the remaining 50% of deducted gratuity or grant a proportional 50% pension increment, and restore 100% surrendered pensioners after 10 years.',
        'hero-2',
        'Amend the 2017 and 2018 pension rules to establish an equitable dignity-based pension system: (a) return the withheld 50% of gratuity or provide an equivalent 50% supplementary pension adjustment; (b) restore regular pension after 10 years on humanitarian grounds for 100% surrenderers and apply the 10-year restoration benefit to 50% recipients; and (c) pay arrears from 01/07/2017 for the pre-2017 10% (80% - 70%) cut with commensurate allowances.',
    ),
    (
        'pension-rules',
        '02. Reinstatement of Pension Rules 1994',
        'Restore Pension Rules 1994 for civil government employees and return voluntary choice between 50% and 100% commutation.',
        'notes',
        'Reinstate the simplified Pension Rules 1994 for civil servants so retirees regain full autonomy to choose either 50% or 100% gratuity commutation as a lawful right earned through lifetime service.',
    ),
    (
        'allowances',
        '03. Commutation rate raised to Tk 350 per Taka',
        'Increase the pension commutation rate from Tk 230 to at least Tk 350 per Taka to reflect current living costs.',
        'hall',
        'Align gratuity calculation with modern economic reality by revising the commutation rate upward from Tk 230 per Taka to a minimum of Tk 350 per Taka, alongside updating the monthly pension calculation formula.',
    ),
    (
        'minimum-pension',
        '04. Minimum monthly pension of Tk 20,000',
        'Set a floor minimum pension of Tk 20,000 per month for pre-30/06/2017 pensioners and two-member senior households.',
        'hero-1',
        'Ensure no retired public servant lives below basic subsistence by establishing a minimum monthly pension of Tk 20,000 (inclusive of living allowances) indexed to household costs for two-member senior families.',
    ),
    (
        'senior-services',
        '05. Senior citizen ration & benefits (Age 60+)',
        'Declare all pensioners aged 60 and above as Senior Citizens with two-unit ration support or equivalent cash allowance.',
        'meeting',
        'Formally recognise all pensioners aged 60+ as Senior Citizens on humanitarian grounds and provide two units of essential household ration or an equivalent monthly allowance.',
    ),
    (
        'family-pension-security',
        '06. Family pension & 20-year continuity guarantee',
        'Guarantee family pension continuity for at least 20 years, or return 50% of unpaid gratuity to heirs if discontinued earlier.',
        'hero-3',
        'Maintain family pension payments uninterrupted for at least 20 years without premature termination. If discontinued earlier, refund 50% of unrealised gratuity to legal heirs, and bring spouses and differently-abled children of 100% surrenderers under regular pension protection.',
    ),
    (
        'exceptional-cases',
        '07. Three-generation pension in special cases',
        'Extend family pension protection up to three generations for dependents with special needs or disabilities.',
        'hero-3',
        'On compelling humanitarian grounds, ensure lifelong care for households with special-needs or differently-abled dependents by extending pension continuity across up to three generations.',
    ),
    (
        'medical-allowance',
        '08. Burial support & Tk 15,000 monthly medical allowance',
        'Provide burial/funeral assistance, critical-illness support, and at least Tk 15,000/month medical allowance for pensioners aged 65+.',
        'hero-1',
        'Provide respectful burial/funeral grants upon a pensioner’s passing, financial coverage for complex illnesses, and raise the monthly medical allowance to a minimum of Tk 15,000 for all pensioners aged 65 and older.',
    ),
    (
        'spouse-pension',
        '09. Pension protection for surviving second spouses',
        'Bring surviving second spouses under lawful pension coverage as independent and vulnerable senior citizens.',
        'meeting',
        'Following the passing of a pensioner’s spouse, ensure surviving second spouses are protected under the pension framework rather than left without livelihood security.',
    ),
    (
        'senior-dignity',
        '10. Special dignity, travel & medical privileges (Age 60+)',
        'Grant Senior Citizen Special Honour status with rail, bus, and priority healthcare concessions across Bangladesh.',
        'hall',
        'Confer formal Senior Citizen Special Honour status on all 60+ pensioners with priority concessions on trains, buses, and hospitals, alongside creating a dedicated Ministry for Pensioners & Senior Citizens and observing 27 June as National Pension Day.',
    ),
]

for slug, title, short, img_key, detail in agenda:
    body = (
        p('OFFICIAL 10-POINT CHARTER · PENSIONERS WELFARE ASSOCIATION, BANGLADESH', 'eyebrow')
        + p(esc(short))
        + h('Policy Rationale & Detailed Proposal')
        + p(esc(detail))
        + stat_strip([
            ('10 Points', 'Core Welfare & Pension Reform Charter', 'is-navy'),
            ('Tk 20,000', 'Proposed Minimum Monthly Pension', ''),
            ('Tk 15,000', 'Proposed Medical Allowance (Age 65+)', 'is-red'),
        ])
        + btns(('View all 10 demands', '/our-advocacy/'), ('Read the Bengali leaflet', '/leaflet/'), ('Join the association', '/membership/'))
    )
    add(slug, title, short, body, 'pks_demand', image=img_key)

# ---------------------------------------------------------------------------
# 2. Multi-Slide Hero Cover + Reference-Style Homepage
# ---------------------------------------------------------------------------
def hero_slide(image_key, eyebrow_txt, heading_txt, lead_txt, primary_cta, secondary_cta, heading_level=1):
    src = '{{media:' + image_key + '}}'
    gradient = 'linear-gradient(90deg, rgba(0,37,58,0.96) 0%, rgba(0,37,58,0.84) 44%, rgba(0,37,58,0.28) 76%, rgba(0,37,58,0.08) 100%)'
    copy = group(
        p(esc(eyebrow_txt), 'eyebrow')
        + h(heading_txt, heading_level)
        + p(esc(lead_txt))
        + btns(primary_cta, secondary_cta),
        'hero-content',
        'wide',
    )
    return block(
        'cover',
        '<div class="wp-block-cover alignfull homepage-cover">'
        + f'<span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim wp-block-cover__gradient-background" style="background:{gradient}"></span>'
        + f'<img class="wp-block-cover__image-background" alt="" src="{src}" data-object-fit="cover"/>'
        + '<div class="wp-block-cover__inner-container">' + copy + '</div></div>',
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
        'hero-1',
        'PENSIONERS WELFARE ASSOCIATION, BANGLADESH · ESTD. 2026',
        'Protecting pensioners’ <span class="has-sky-color">dignity</span> across Bangladesh',
        'A collective national voice advocating for the return of deducted 50% gratuity, fair pension rules, healthcare security, and dignified retirement.',
        ('Explore our 10 demands', '/our-advocacy/'),
        ('Become a member', '/membership/'),
        heading_level=1,
    )
    + hero_slide(
        'hero-2',
        '10-POINT CHARTER · DEPT. OF SOCIAL SERVICES REGISTERED',
        'Uniting retired officers &amp; <span class="has-sky-color">employees</span> nationwide',
        'Advocating for Pension Rules 1994 restoration, Tk 350 commutation rate, Tk 20,000 minimum pension, and Tk 15,000 senior medical allowance.',
        ('Read principal demand', '/demand/gratuity-restoration/'),
        ('Meet the committee', '/committee/'),
        heading_level=2,
    )
    + hero_slide(
        'hero-3',
        'FAMILY SECURITY & SENIOR RECOGNITION',
        'Safeguarding <span class="has-sky-color">families</span> &amp; senior citizens',
        'Campaigning for a 20-year family pension guarantee, surviving spouse coverage, 27 June National Pension Day, and a dedicated Ministry.',
        ('Ministry proposal', '/ministry-proposal/'),
        ('Original Bengali leaflet', '/leaflet/'),
        heading_level=2,
    ),
    'pks-hero-slider',
    'full',
)

promo_banner = section(
    block(
        'cover',
        '<div class="wp-block-cover alignwide pks-promo-card">'
        + '<span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim wp-block-cover__gradient-background" style="background:linear-gradient(95deg, rgba(0,37,58,0.94) 0%, rgba(0,37,58,0.82) 55%, rgba(11,59,89,0.68) 100%)"></span>'
        + '<img class="wp-block-cover__image-background" alt="" src="{{media:hero-2}}" data-object-fit="cover"/>'
        + '<div class="wp-block-cover__inner-container">'
        + group(
            p('HEADLINE CAMPAIGN · POINT 01', 'eyebrow')
            + h('Return the deducted 50% of gratuity')
            + p('Our founding leaflet calls for returning the remaining 50% of deducted gratuity or adding an equivalent 50% pension adjustment, restoring 10-year eligibility, and paying pre-2017 arrears from July 1, 2017.')
            + btns(('What we are proposing', '/our-advocacy/', 'pks-btn-white'), ('View Bengali leaflet', '/leaflet/', 'pks-btn-outline-white')),
            'pks-promo-inner',
        )
        + '</div></div>',
        url='{{media:hero-2}}',
        dimRatio=100,
        customGradient='linear-gradient(95deg, rgba(0,37,58,0.94) 0%, rgba(0,37,58,0.82) 55%, rgba(11,59,89,0.68) 100%)',
        align='wide',
        className='pks-promo-card',
        isUserOverlayColor=False,
        layout={'type': 'default'},
    )
)

featured_news = section(
    columns([
        h('Featured news'),
        btns(('View latest news', '/news/')),
    ], 'section-heading')
    + query('post', 2, 'cards feature-news', 'news', True, query_id=1, grid_columns=2)
)

membership_banner = block(
    'cover',
    '<div class="wp-block-cover alignfull membership-cover">'
    + '<span aria-hidden="true" class="wp-block-cover__background has-background-dim-100 has-background-dim wp-block-cover__gradient-background" style="background:linear-gradient(90deg, rgba(0,37,58,0.95) 0%, rgba(0,37,58,0.82) 45%, rgba(0,37,58,0.22) 100%)"></span>'
    + '<img class="wp-block-cover__image-background" alt="" src="{{media:meeting}}" data-object-fit="cover"/>'
    + '<div class="wp-block-cover__inner-container">'
    + group(
        p('MEMBERSHIP &amp; SOLIDARITY', 'eyebrow')
        + h('Stand with <span class="has-sky-color">retired colleagues</span> nationwide')
        + p('Join retired civil servants, autonomous body retirees, corporate pensioners, and family pension recipients working together for financial security and senior dignity.')
        + btns(('Become a member', '/membership/'), ('Membership guide', '/membership-guide/')),
        'hero-content',
        'wide',
    )
    + '</div></div>',
    url='{{media:meeting}}',
    dimRatio=100,
    customGradient='linear-gradient(90deg, rgba(0,37,58,0.95) 0%, rgba(0,37,58,0.82) 45%, rgba(0,37,58,0.22) 100%)',
    align='full',
    className='membership-cover',
    isUserOverlayColor=False,
    layout={'type': 'default'},
)

faq_band = group(
    h('Frequently asked questions')
    + faq('What is the Pensioners Welfare Association, Bangladesh?', 'Registered with the Department of Social Services, the association brings together retired civil, autonomous, and corporate pensioners across Bangladesh to safeguard pension rights, family security, and senior dignity.', True)
    + faq('What is the headline demand in the 10-point charter?', 'Point 01 demands returning the remaining 50% of deducted gratuity (or providing an equivalent 50% pension increment), restoring 100% gratuity surrenderers after 10 years, and paying pre-2017 10% cut arrears from 1 July 2017.')
    + faq('What minimum pension and medical allowance are proposed?', 'The charter proposes a minimum monthly pension of Tk 20,000, a commutation rate of at least Tk 350 per Taka (up from Tk 230), and a monthly medical allowance of Tk 15,000 for pensioners aged 65 and over.')
    + faq('Who can apply for membership?', 'Retired public and autonomous employees, family pension recipients, and supporting retirees across all 64 districts can explore General or Life membership through our three-step online application demo.')
    + faq('Why does the association propose 27 June as National Pension Day?', 'To build institutional recognition for older citizens, safeguard gratuity funds transparently, and establish a dedicated Ministry for Pensioners and Senior Citizens.'),
    'pks-faq-band',
    'full',
)

cta_trio = section(
    columns([
        img('hero-3', 'Retired Bangladeshi couple reviewing pension documents')
        + h('Our 10-point charter', 3)
        + p('Explore every reform proposal—from returning 50% gratuity to Pension Rules 1994 and 20-year family pension protection.')
        + btns(('Explore priorities', '/our-advocacy/')),
        img('hall', 'Sunlit association hall ready for district delegates')
        + h('District branches &amp; committee', 3)
        + p('Connect with divisional chapters and elected office bearers coordinating member support across Bangladesh.')
        + btns(('View branches', '/branches/')),
        img('notes', 'Policy briefing notebook and reading glasses')
        + h('Publications &amp; Bengali leaflet', 3)
        + p('Inspect the original Bengali leaflet, pension circulars reference, and downloadable guides in one place.')
        + btns(('Browse publications', '/resources/')),
    ], 'resource-grid')
)

notices_strip = section(
    columns([
        h('Latest official notices'),
        btns(('View all notices', '/notices/')),
    ], 'section-heading')
    + query('post', 3, 'agenda-list', 'notices', query_id=2),
    'cream',
)

add('home', 'Home', 'Pensioners Welfare Association, Bangladesh', hero_slider + promo_banner + featured_news + membership_banner + faq_band + cta_trio + notices_strip)

# ---------------------------------------------------------------------------
# 3. Every Menu & Subpage with Topic-Matched Hero Cover Banner
# ---------------------------------------------------------------------------
page(
    'about',
    'About the association',
    'A collective voice for fair pensions, family protection, and dignity in retirement across Bangladesh.',
    'WHO WE ARE · পেনশনার কল্যাণ সমিতি',
    'hero-1',
    columns([
        h('Our mission &amp; registration')
        + p('Registered with the Department of Social Services, Government of the People’s Republic of Bangladesh, the Pensioners Welfare Association unites retired officers and employees who devoted their lives to building the nation.')
        + p('Facing rising healthcare costs, inflation, and restrictive pension rules, our association champions a humane, 10-point reform agenda anchored in equity and dignity.')
        + btns(('Explore the 10 demands', '/our-advocacy/'), ('Meet the committee', '/committee/')),
        img('meeting', 'Retired Bangladeshi members at a general assembly'),
    ], widths=['52%', '48%'])
    + stat_strip([
        ('Estd. 2026', 'Department of Social Services Registered', 'is-navy'),
        ('10 Points', 'Comprehensive Pension & Welfare Charter', ''),
        ('64 Districts', 'Nationwide Retiree & Family Network', 'is-red'),
    ]),
)

page(
    'our-advocacy',
    'Our ten demands',
    'The complete 10-point pension reform, gratuity restoration, and senior welfare agenda.',
    'ADVOCACY & REFORM CHARTER',
    'hero-2',
    p('Based on the official Bengali leaflet issued on behalf of all pensionable officers and employees of Bangladesh, these ten proposals outline concrete steps toward pension justice.')
    + block('html', '<div class="pks-filter-bar" data-pks-filter-group><button type="button" class="pks-filter-pill is-active" data-filter="all">All 10 Demands</button><button type="button" class="pks-filter-pill" data-filter="gratuity,rules,commutation,minimum">Financial &amp; Gratuity</button><button type="button" class="pks-filter-pill" data-filter="family,spouse,generation">Family &amp; Spouse</button><button type="button" class="pks-filter-pill" data-filter="senior,medical,ration">Senior Care &amp; Dignity</button></div>')
    + query('pks_demand', 10, 'agenda-list')
    + btns(('Read Separate Ministry proposal', '/ministry-proposal/'), ('View original Bengali leaflet', '/leaflet/')),
)

page(
    'ministry-proposal',
    'Dedicated Ministry for Pensioners & Senior Citizens',
    'Institutionalising retiree welfare, transparent gratuity management, and National Pension Day on 27 June.',
    'INSTITUTIONAL REFORM',
    'hall',
    h('Why a dedicated ministry matters')
    + p('Our founding charter calls for establishing a dedicated Ministry for Pensioners and Senior Citizens—alongside autonomous, scheduled, and universal citizen pension policies—to safeguard retirees’ gratuity funds and administer pensions transparently.')
    + h('Key institutional milestones proposed')
    + p('1. Declare 27 June each year as “National Pension Day” to honour retired citizens nationwide.')
    + p('2. Establish a transparent national pension & gratuity trust account protecting retiree contributions.')
    + p('3. Streamline military and civilian pension disbursements through a single citizen-friendly framework.')
    + btns(('Explore all 10 demands', '/our-advocacy/'), ('Observe 27 June Pension Day', '/national-pension-day/')),
)

page(
    'membership',
    'Become a member',
    'Join retired colleagues and family pension recipients strengthening our collective voice.',
    'MEMBERSHIP APPLICATION',
    'meeting',
    stat_strip([
        ('General', 'Annual renewable membership for all eligible retirees', 'is-navy'),
        ('Life Member', 'Permanent lifetime enrollment & priority updates', ''),
        ('Family', 'Open to surviving spouses & family pension holders', 'is-red'),
    ])
    + block('shortcode', '[pks_membership]')
    + h('Frequently asked membership questions')
    + faq('Who is eligible to apply?', 'Retired civil, semi-government, autonomous, and corporate pensioners as well as family pension recipients across Bangladesh.')
    + faq('Are my demo details stored online?', 'No. This preview validates your information on screen so the committee can review the user journey before official online registration opens.')
    + btns(('Read membership guide', '/membership-guide/'), ('Explore member benefits', '/member-benefits/')),
)

page(
    'membership-guide',
    'Membership guide & eligibility',
    'Everything you need to know about General Membership, Life Membership, and branch verification.',
    'MEMBER RESOURCE',
    'notes',
    h('Membership categories')
    + p('Consistent with comparable national retiree associations in Bangladesh, the association offers General Membership and Life Membership for retired employees as well as family pension recipients.')
    + h('Before you apply')
    + p('Keep your contact details, district of residence, former department or organisation, and retirement year handy. Sensitive NID, PPO, or banking details are not requested during initial online expression of interest.')
    + btns(('Open membership form', '/membership/'), ('Contact office bearers', '/contact/')),
)

page(
    'member-benefits',
    'Member benefits & welfare support',
    'Advisory guidance, policy circulars, community solidarity, and senior citizen privilege advocacy.',
    'MEMBER SERVICES',
    'hero-1',
    columns([
        group(h('Pension rule guidance', 3) + p('Clear explanations of 1994 Pension Rules, 2017/2018 circulars, and family pension continuity.'), 'pks-ice-card'),
        group(h('Healthcare & senior advocacy', 3) + p('Active representation for Tk 15,000 senior medical allowance, hospital priority, and transport concessions.'), 'pks-ice-card'),
        group(h('Community & fellowship', 3) + p('Divisional seminars, member assemblies, and mutual support networks across all 64 districts.'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('Become a member', '/membership/'), ('Read our 10 demands', '/our-advocacy/')),
)

page(
    'volunteer',
    'Volunteer & organise',
    'Help coordinate district chapters, member outreach, and retiree welfare seminars.',
    'GET INVOLVED',
    'hero-2',
    h('Build strength in your district')
    + p('Volunteers play a vital role in reaching retired colleagues in every upazila and district, sharing verified notices, and assisting elderly members with documentation.')
    + p('To volunteer as a district or divisional coordinator, reach out directly to our Organising Secretary (01718-514313) or General Secretary (01711-245866).')
    + btns(('View district branches', '/branches/'), ('Contact leadership', '/contact/')),
)

page(
    'community',
    'Community & member network',
    'Connecting pensioners across Bangladesh through leadership, district chapters, and shared advocacy.',
    'OUR COMMUNITY',
    'meeting',
    columns([
        group(h('Executive Committee', 3) + p('Meet the elected officers guiding policy dialogue and member outreach.') + btns(('View committee', '/committee/')), 'pks-ice-card'),
        group(h('District & Divisional Branches', 3) + p('Explore regional coordination centres across Dhaka, Chattogram, Rajshahi, Khulna, Sylhet, Barishal, Rangpur, and Mymensingh.') + btns(('View branches', '/branches/')), 'pks-ice-card'),
        group(h('National Pension Day', 3) + p('Learn about our annual 27 June observance campaign for senior dignity.') + btns(('Read campaign', '/national-pension-day/')), 'pks-ice-card'),
    ], 'quick-links'),
)

page(
    'committee',
    'Executive committee',
    'Elected office bearers leading the Pensioners Welfare Association, Bangladesh.',
    'MEMBER LEADERSHIP',
    'hero-2',
    p('Below are the leadership roles and office-bearer contacts from the association’s official leaflet, alongside supporting committee portfolios.')
    + query('pks_profile', 9, 'cards', grid=True, pages=True, member_group='committee'),
)

page(
    'members',
    'Member profiles',
    'Directory of approved general, life, and family pensioner members across Bangladesh.',
    'APPROVED MEMBER DIRECTORY · সদস্য প্রোফাইল',
    'hero-1',
    columns([
        h('Approved members across 64 districts'),
        btns(('Apply for membership', '/membership/')),
    ], 'section-heading')
    + p('Each member card below was approved from our membership review workflow. Private contact details (phone and email) remain confidential in the backend while approved public profiles appear here automatically. Click any card to view full details.')
    + query('pks_profile', 12, 'cards member-grid', grid=True, pages=True, member_group='member'),
)

page(
    'branches',
    'District & divisional branches',
    'Regional coordination chapters serving pensioners across all 8 divisions of Bangladesh.',
    'REGIONAL NETWORK',
    'hall',
    block('html', '<div class="pks-filter-bar" data-pks-filter-group><button type="button" class="pks-filter-pill is-active" data-filter="all">All Divisions</button><button type="button" class="pks-filter-pill" data-filter="dhaka,mymensingh">Dhaka &amp; Mymensingh</button><button type="button" class="pks-filter-pill" data-filter="chattogram,sylhet">Chattogram &amp; Sylhet</button><button type="button" class="pks-filter-pill" data-filter="rajshahi,rangpur">Rajshahi &amp; Rangpur</button><button type="button" class="pks-filter-pill" data-filter="khulna,barishal">Khulna &amp; Barishal</button></div>')
    + columns([
        group(h('Dhaka & Mymensingh Division', 3) + p('Central Secretariat & Dhaka Metro coordination desk supporting ministries, autonomous bodies, and family pensioners.'), 'pks-ice-card pks-branch-card'),
        group(h('Chattogram & Sylhet Division', 3) + p('Port, railway, power, and civil pensioner outreach chapters coordinating regional assemblies.'), 'pks-ice-card pks-branch-card'),
        group(h('Rajshahi & Rangpur Division', 3) + p('Northern district liaison units collecting member feedback and organising divisional consultations.'), 'pks-ice-card pks-branch-card'),
    ], 'quick-links')
    + columns([
        group(h('Khulna & Barishal Division', 3) + p('Southern regional network assisting senior members aged 65+ with medical and family pension guidance.'), 'pks-ice-card pks-branch-card'),
        group(h('Start a District Chapter', 3) + p('Contact Organising Secretary (01718-514313) to coordinate a local upazila or district unit across Dhaka, Chattogram, Rajshahi, Khulna, Sylhet, Barishal, Rangpur, or Mymensingh.'), 'pks-ice-card pks-branch-card'),
    ], 'quick-links')
    + btns(('Volunteer as a coordinator', '/volunteer/'), ('Contact central office', '/contact/')),
)

page(
    'national-pension-day',
    'National Pension Day — 27 June',
    'Calling for official recognition of 27 June as National Pension Day to honour Bangladesh’s senior citizens.',
    'ANNUAL OBSERVANCE CAMPAIGN',
    'hero-1',
    h('Why 27 June matters')
    + p('As stated in the association’s 10-point charter, proclaiming 27 June every year as “National Pension Day” recognises decades of public service and places senior citizens’ welfare at the heart of national policy.')
    + p('On this occasion, members across Bangladesh gather for policy dialogues, health camps, and civic memorandums urging timely gratuity return and minimum pension protection.')
    + btns(('Read separate Ministry proposal', '/ministry-proposal/'), ('Join the association', '/membership/')),
)

page(
    'news',
    'Featured news & campaigns',
    'Latest briefings, policy discussions, and community updates from across the association.',
    'NEWS & EVENTS',
    'hero-2',
    query('post', 9, 'cards', 'news', True, True),
)

page(
    'notices',
    'Official notices & circulars',
    'Announcements, meeting calls, publication notes, and member advisories.',
    'OFFICIAL NOTICES',
    'notes',
    query('post', 9, 'agenda-list', 'notices', pages=True),
)

page(
    'events',
    'Seminars & general meetings',
    'Upcoming consultative workshops, divisional assemblies, and annual conventions.',
    'EVENTS CALENDAR',
    'hall',
    columns([
        group(p('UPCOMING · DHAKA', 'eyebrow') + h('Consultative Seminar on 50% Gratuity Return', 3) + p('Reviewing legal documentation and economic data supporting Point 01 and Tk 350 commutation rate proposals.'), 'pks-ice-card'),
        group(p('OBSERVANCE · 27 JUNE', 'eyebrow') + h('National Pension Day Solidarity Gathering', 3) + p('Annual assembly advocating for the Dedicated Ministry for Pensioners & Senior Citizens.'), 'pks-ice-card'),
        group(p('WORKSHOP · DIVISIONAL', 'eyebrow') + h('Family Pension & Senior Medical Rights Clinic', 3) + p('Member guidance session on 20-year family pension continuity and 65+ medical allowance claims.'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('Read latest news', '/news/'), ('View official notices', '/notices/')),
)

page(
    'resources',
    'Documents & publications',
    'Access the original Bengali leaflet, pension rules summaries, circulars, and membership guides.',
    'PUBLICATIONS & RESOURCES',
    'notes',
    columns([
        group(h('Original Bengali Leaflet', 3) + p('Read the high-resolution source leaflet detailing all ten demands and office bearers.') + btns(('Open leaflet', '/leaflet/')), 'pks-ice-card'),
        group(h('Policy Briefs & Circulars', 3) + p('Reference summary of Pension Rules 1994, 2017/2018 amendments, and proposed rates.') + btns(('View circulars', '/circulars/')), 'pks-ice-card'),
        group(h('Membership Guide', 3) + p('Step-by-step instructions for General and Life membership applications.') + btns(('Read guide', '/membership-guide/')), 'pks-ice-card'),
    ], 'quick-links'),
)

page(
    'leaflet',
    'The ten demands leaflet',
    'Original Bengali source document published by Pensioners Welfare Association, Bangladesh.',
    'ORIGINAL BENGALI DOCUMENT · মূল প্রচারপত্র',
    'notes',
    p('Below is the association’s official two-page Bengali leaflet detailing the 10-point charter, contact numbers, and leadership signatures.')
    + img('leaflet', 'Two-page Bengali leaflet of Pensioners Welfare Association, Bangladesh')
    + btns(('Open full-size image', '{{media:leaflet}}'), ('Explore 10 demands in English', '/our-advocacy/')),
)

page(
    'circulars',
    'Policy briefs & pension circulars',
    'Key dates, rates, and statutory references cited in our 10-point reform charter.',
    'POLICY REFERENCE',
    'notes',
    stat_strip([
        ('1994 Rules', 'Proposed reinstatement for voluntary 50% / 100% choice', 'is-navy'),
        ('01/07/2017', 'Effective date for pre-2017 10% cut arrears claim', ''),
        ('Tk 350 / Tk 1', 'Proposed commutation rate replacing Tk 230', 'is-red'),
    ])
    + h('Summary of statutory reference points')
    + p('• 2017 & 2018 Pension Amendments: Targeted for equitable revision to restore the deducted 50% gratuity and establish 10-year restoration for 100% surrenderers.')
    + p('• Minimum Pension Benchmark: Tk 20,000/month minimum pension for two-member retiree households based on pre-30/06/2017 index parity.')
    + p('• Senior Healthcare Benchmark: Tk 15,000/month medical allowance for retirees aged 65+ plus burial/funeral expense coverage.')
    + btns(('Read all 10 demands', '/our-advocacy/'), ('View original leaflet', '/leaflet/')),
)

page(
    'faq',
    'Frequently asked questions',
    'Clear answers on our 10-point charter, membership eligibility, and association contacts.',
    'MEMBER HELP CENTRE',
    'hero-3',
    faq('What are the core demands of the Pensioners Welfare Association?', 'Our 10-point charter covers returning the deducted 50% gratuity, reinstating Pension Rules 1994, raising commutation to Tk 350/Tk 1, setting a Tk 20,000 minimum pension, 60+ senior rations, 20-year family pension guarantees, 3-generation support for special-needs dependents, Tk 15,000 senior medical allowance, second spouse coverage, and 60+ transport/medical privileges.', True)
    + faq('Who leads the association?', 'President Lt. Cdr. S.M. Monirul Islam (Retd., BN) and General Secretary Engr. M.H. Rashid lead the central executive committee alongside Organising, Finance, and Publicity Secretaries.')
    + faq('How can I join or volunteer?', 'Use our three-step interactive membership form on the Become a Member page or call the Organising Secretary at 01718-514313.')
    + faq('Where can I read the original Bengali document?', 'Visit the Original Bengali Leaflet page under Publications & Resources to view or download the full high-resolution leaflet.'),
)

page(
    'governance',
    'Governance & registration',
    'Registered non-profit advocacy structure accountable to retired members nationwide.',
    'GOVERNANCE',
    'hall',
    h('Registration & accountability')
    + p('Pensioners Welfare Association, Bangladesh is registered under the Department of Social Services, Government of the People’s Republic of Bangladesh.')
    + p('Every policy briefing, notice, and committee update on this WordPress site can be drafted, reviewed, and published transparently by authorised association editors.')
    + btns(('Meet the executive committee', '/committee/'), ('Privacy notice', '/privacy/')),
)

page(
    'contact',
    'Contact & office bearers',
    'Reach our central leadership and secretariat for membership, branch coordination, and policy enquiries.',
    'GET IN TOUCH',
    'hero-1',
    columns([
        group(p('PRESIDENT', 'eyebrow') + h('Lt. Cdr. S.M. Monirul Islam (Retd., BN)', 3) + p('Central policy leadership & official representation.') + p('Mobile: 01316-360709'), 'pks-ice-card'),
        group(p('GENERAL SECRETARY', 'eyebrow') + h('Engr. M.H. Rashid', 3) + p('Secretariat operations, circulars & general enquiries.') + p('Mobile: 01711-245866'), 'pks-ice-card'),
        group(p('SECRETARIAT DESK', 'eyebrow') + h('Organising, Finance & Publicity', 3) + p('Organising: 01718-514313') + p('Finance: 01711-489554') + p('Publicity & Publication: 01307-413948'), 'pks-ice-card'),
    ], 'quick-links')
    + btns(('Become a member', '/membership/'), ('View district branches', '/branches/')),
)

page(
    'privacy',
    'Privacy policy & data protection notice',
    'Member data protection commitments aligned with the laws of Bangladesh and transparent association governance.',
    'PRIVACY POLICY · BANGLADESH LAW',
    'notes',
    stat_strip([
        ('PDPA 2026', 'Aligned with Personal Data Protection principles of consent & purpose limitation', 'is-navy'),
        ('Zero NID / PPO', 'No National ID, PPO number, or bank account collected on online preview forms', ''),
        ('DSS Oversight', 'Governed under Voluntary Social Welfare Agencies Ordinance, 1961 accountability', 'is-red'),
    ])
    + h('1. Legal & regulatory basis in Bangladesh')
    + p('Pensioners Welfare Association, Bangladesh (পেনশনার কল্যাণ সমিতি, বাংলাদেশ) handles visitor and member information in alignment with applicable laws of the People’s Republic of Bangladesh, including Article 43 of the Constitution of Bangladesh (protection of privacy of home and correspondence), the Personal Data Protection Act, 2026 (consent, purpose limitation, data minimisation, accuracy, and member access/erasure rights), the Cyber Security Act, 2026 (safeguards against unauthorised access or alteration), the Right to Information Act, 2009 (institutional transparency), and the Voluntary Social Welfare Agencies (Registration and Control) Ordinance, 1961 administered by the Department of Social Services (DSS).')
    + h('2. Information collected & strict minimisation')
    + p('• Online Membership Expression of Interest (/membership/): Only essential details required for retiree verification and branch coordination are requested—full name, former rank/designation, retirement year, district/division, phone number, email address, optional portrait image, and a brief career bio.')
    + p('• Sensitive Identifiers Excluded Online: We do NOT collect National Identity (NID) numbers, Pension Payment Order (PPO) numbers, TIN/tax records, or bank account/mobile-banking credentials through the public web form.')
    + h('3. Approval workflow & public directory vs confidential contacts')
    + p('• Pending Review Queue: Submitted online applications enter an access-restricted “Pending Review” queue inside WordPress Admin and are never published automatically.')
    + p('• Public Member Directory (/members/): Only after verification and explicit approval by an authorised central office bearer do a member’s name, rank/cadre, district branch, portrait, and approved biography appear in the public directory.')
    + p('• Confidential Contact Details: Phone numbers and email addresses submitted by applicants are restricted to authorised Secretariat office bearers solely for membership verification, seminar circulars, and welfare assistance—they are never sold, rented, or disclosed to commercial marketers.')
    + h('4. Cookies, local storage & display preferences')
    + p('This website uses no third-party advertising cookies or cross-site tracking pixels. Functional browser storage (localStorage) is used strictly on your device to remember your chosen EN / বাংলা interface language and Display & Reading preferences (text scale, high contrast, dyslexia-friendly font, reading guide, or large pointer), and—when testing on the static showcase preview—to show your membership submission reference number locally.')
    + h('5. Member rights & data grievance desk')
    + p('Under Bangladesh data protection principles, applicants and published members retain the right to request confirmation of stored records, inspect or correct inaccurate profile details, withdraw publication consent, or request removal of their profile from the public directory at any time.')
    + p('To exercise your privacy rights or report a data concern, contact General Secretary Engr. M.H. Rashid (01711-245866) or President Lt. Cdr. S.M. Monirul Islam (Retd., BN) (01316-360709).')
    + btns(('Read Terms & Conditions', '/terms/'), ('Governance & registration', '/governance/'), ('Contact secretariat', '/contact/')),
)

page(
    'terms',
    'Terms & conditions of use',
    'Governing rules for using pensionerkallyansamiti.org, membership requests, and association publications under Bangladesh law.',
    'TERMS & CONDITIONS · BANGLADESH LAW',
    'hall',
    h('1. Acceptance & organisational scope')
    + p('By accessing or using this website (pensionerkallyansamiti.org and its official preview portals), you agree to these Terms & Conditions. This portal is operated on behalf of Pensioners Welfare Association, Bangladesh (পেনশনার কল্যাণ সমিতি, বাংলাদেশ), a voluntary non-profit retiree welfare and advocacy organisation registered under the Voluntary Social Welfare Agencies (Registration and Control) Ordinance, 1961 (Department of Social Services, Bangladesh).')
    + h('2. Lawful use & cyber security compliance')
    + p('Users must use this website exclusively for lawful, non-commercial informational and membership purposes in accordance with the Cyber Security Act, 2026, the Personal Data Protection Act, 2026, and the Contract Act, 1872 of Bangladesh. Uploading false identities, impersonating another retiree or official, attempting unauthorised administrative access, or scraping private contact data is strictly prohibited.')
    + h('3. Membership applications & executive review')
    + p('• No Automatic Membership: Completing the 3-step interactive membership form records an expression of interest and issues a tracking reference only. Formal admission, voting eligibility, and publication on the Member Profiles Directory require verification of retiree status, compliance with association bylaws, and approval by authorised Executive Committee office bearers.')
    + p('• Accuracy Responsibility: Applicants affirm that uploaded portrait images and career statements are genuine, lawful, and provided with consent for institutional review.')
    + h('4. Advocacy & informational disclaimer')
    + p('Materials regarding our 10-Point Charter—including proposals on Pension Rules 1994 reinstatement, 50% gratuity return, Tk 350 commutation parity, Tk 20,000 minimum pension, Tk 15,000 senior medical allowance, 27 June National Pension Day, and a Dedicated Ministry for Pensioners & Senior Citizens—constitute official policy advocacy and public position statements of the Association. They do not replace official Government of Bangladesh Gazette notifications, Finance Division circulars, or personalised legal/financial advice.')
    + h('5. Intellectual property & attribution')
    + p('The association emblem, bilingual charter translations, original Bengali leaflet reproduction, and original editorial briefings remain the property of Pensioners Welfare Association, Bangladesh. Retirees, branches, and journalists may share excerpts for non-commercial public-interest advocacy with attribution to pensionerkallyansamiti.org.')
    + h('6. Governing law & jurisdiction')
    + p('These Terms & Conditions are governed by and construed exclusively in accordance with the laws of the People’s Republic of Bangladesh. Any dispute arising out of or relating to this portal shall fall within the jurisdiction of the competent courts in Dhaka, Bangladesh. The Association may update these Terms from time to time by publishing the revised version on this page.')
    + btns(('Read Privacy Policy', '/privacy/'), ('Become a member', '/membership/'), ('Contact office bearers', '/contact/')),
)

# ---------------------------------------------------------------------------
# 4. Rich Demo Posts (6 News Articles + 5 Official Notices)
# ---------------------------------------------------------------------------
entries = [
    ('gratuity-return-briefing', 'Campaign briefing: Returning the deducted 50% gratuity', 'Why Point 01 of our 10-point charter calls for returning the withheld 50% gratuity or adding an equivalent pension increment.', 'news', 'hero-2', 'Across Bangladesh, retired officers and employees who opted for 50% or 100% gratuity commutation under earlier frameworks face severe inflation pressure. Point 01 of our charter proposes returning the deducted 50% or granting an equivalent 50% pension adjustment, alongside restoring 100% surrenderers after 10 years.'),
    ('commutation-and-minimum-pension', 'Why Tk 350 commutation and Tk 20,000 minimum pension are essential', 'Economic rationale behind updating the Tk 230 commutation multiplier and setting a humane Tk 20,000 pension floor.', 'news', 'hero-1', 'With rising food, utility, and housing expenses, the existing Tk 230 per Taka commutation rate no longer protects retiree livelihoods. Revising the rate to at least Tk 350 per Taka and establishing a Tk 20,000 minimum monthly pension ensures dignified subsistence for two-member senior households.'),
    ('senior-medical-support-drive', 'Expanding medical allowance to Tk 15,000 for seniors aged 65+', 'Highlighting healthcare vulnerability in later life and our call for comprehensive medical and burial assistance.', 'news', 'hero-3', 'Older retirees face recurring costs for cardiac, diabetes, vision, and mobility care. Our charter proposes a minimum Tk 15,000 monthly medical allowance for pensioners aged 65 and above, alongside critical-illness protection and funeral support.'),
    ('family-pension-20-year-security', 'Protecting families with a 20-year pension guarantee', 'How Point 06, Point 07, and Point 09 safeguard surviving spouses and differently-abled dependents.', 'news', 'meeting', 'Families should never fall into sudden hardship when a pensioner passes away. Our proposals guarantee 20 years of uninterrupted family pension, refund 50% of unpaid gratuity to heirs if ended earlier, and protect surviving second spouses and special-needs children up to three generations.'),
    ('national-pension-day-june-27', 'Preparing for 27 June: Our call for National Pension Day', 'Mobilising divisional branches around 27 June observance and a Dedicated Ministry for Pensioners & Senior Citizens.', 'news', 'hall', 'Declaring 27 June as National Pension Day alongside establishing a Dedicated Ministry for Pensioners & Senior Citizens will give retirees an institutional home for policy dialogue and transparent fund protection.'),
    ('pension-rules-1994-forum', 'Consultative forum on reinstating Pension Rules 1994', 'Retired administrators and legal advisors examine steps to restore voluntary 50% or 100% commutation choice.', 'news', 'notes', 'Forum participants emphasised that restoring Pension Rules 1994 simplifies procedures and honours retirees’ right to choose the commutation option best suited to their family responsibilities.'),
    ('notice-ten-point-charter', 'Official release: 10-point charter & Bengali leaflet archive', 'The full translated 10-point charter and high-resolution original Bengali leaflet are now published for member review.', 'notices', 'notes', 'Members and branch coordinators can now inspect every point of the 10-point charter online alongside the original Bengali leaflet and statutory reference dates.'),
    ('notice-membership-demo', 'Notice: Online 3-step membership expression of interest preview', 'Prospective members across all 64 districts can test the interactive membership workflow while rules are finalised.', 'notices', 'meeting', 'The association has published an interactive three-step membership application preview. Formal fee schedules and document checklists will be announced via official circulars.'),
    ('notice-office-bearers', 'Updated central secretariat contact numbers published', 'Direct mobile contacts for the President, General Secretary, Organising, Finance, and Publicity Secretaries.', 'notices', 'hall', 'For branch coordination, general queries, or volunteer sign-ups, members may reach President Lt. Cdr. S.M. Monirul Islam (01316-360709) or General Secretary Engr. M.H. Rashid (01711-245866).'),
    ('notice-divisional-coordinators', 'Call for divisional & district volunteer coordinators', 'Inviting retired colleagues in all eight divisions to help establish local member support desks.', 'notices', 'hero-2', 'District coordinators assist senior pensioners with circular updates, seminar invitations, and family pension guidance. Contact the Organising Secretary at 01718-514313 to volunteer.'),
    ('notice-senior-privilege-memorandum', 'Draft memorandum on Senior Citizen Special Honour (Age 60+)', 'Preparing submissions for rail, bus, and priority hospital privileges for pensioners aged 60 and above.', 'notices', 'hero-1', 'Branch feedback is invited ahead of our consultative submission on Senior Citizen Special Honour cards, two-unit ration support, and priority public transport and hospital access.'),
]

for slug, title, summary, category, image, body in entries:
    cat_label = 'FEATURED NEWS · CAMPAIGN UPDATE' if category == 'news' else 'OFFICIAL NOTICE · CIRCULAR'
    content = (
        p(cat_label, 'eyebrow')
        + p(esc(body))
        + h('Key related links')
        + btns(('Read all 10 demands', '/our-advocacy/'), ('View original leaflet', '/leaflet/'), ('Become a member', '/membership/'))
    )
    add(slug, title, summary, content, 'post', category, image)

# ---------------------------------------------------------------------------
# 5. Executive Committee Profiles (6 roles with real leaflet contacts)
# ---------------------------------------------------------------------------
profiles = [
    ('president', 'President — Lt. Cdr. S.M. Monirul Islam (Retd., BN)', 'Leads national policy dialogue, presides over executive assemblies, and represents the association across Bangladesh.', 'member-m1', '01316-360709'),
    ('general-secretary', 'General Secretary — Engr. M.H. Rashid', 'Coordinates secretariat operations, official circulars, inter-agency correspondence, and national member communication.', 'member-m2', '01711-245866'),
    ('organising-secretary', 'Organising Secretary', 'Builds and coordinates district and divisional chapters across all 64 districts and leads volunteer outreach.', 'member-m3', '01718-514313'),
    ('finance-secretary', 'Finance Secretary', 'Oversees membership accounts, transparent budgeting, and welfare fund stewardship for association activities.', 'member-m4', '01711-489554'),
    ('publicity-secretary', 'Publicity & Publication Secretary', 'Manages official leaflets, website notices, policy briefings, and press outreach for the 10-point charter.', 'member-f2', '01307-413948'),
    ('senior-welfare-coordinator', 'Senior & Family Welfare Coordinator', 'Supports senior members aged 65+ and family pension households with advisory clinics and community care.', 'member-f1', 'Central Secretariat Desk'),
]

for slug, title, summary, image, phone in profiles:
    content = (
        p('EXECUTIVE COMMITTEE PORTFOLIO', 'eyebrow')
        + p(esc(summary))
        + h('Direct coordination &amp; contact')
        + p(f'Contact: {esc(phone)} · Pensioners Welfare Association, Bangladesh')
        + btns(('Back to committee directory', '/committee/'), ('View all contact channels', '/contact/'))
    )
    add(slug, title, summary, content, 'pks_profile', image=image, member_group='committee')

# ---------------------------------------------------------------------------
# 6. Approved Public Member Profiles + 1 Sample Pending Request for Admin Demo
# ---------------------------------------------------------------------------
demo_members = [
    ('member-mahbubur-rahman', 'Engr. Md. Mahbubur Rahman', 'Life Member (আজীবন সদস্য) · Dhaka · Retired Chief Engineer, LGED (2018)', 'member-m1', 'মোঃ মাহবুবুর রহমান', 'Dhaka', 'Local Government Engineering Department (LGED)', '2018', 'Life Member (আজীবন সদস্য)', 'Retired government / autonomous employee', 'Active participant in Dhaka Metro pension reform forums and gratuity restoration consultations.'),
    ('member-shamsun-nahar', 'Mrs. Shamsun Nahar Begum', 'Life Member (আজীবন সদস্য) · Chattogram · Retired Principal, Govt. High School (2020)', 'member-f1', 'শামসুন নাহার বেগম', 'Chattogram', 'Directorate of Secondary & Higher Education', '2020', 'Life Member (আজীবন সদস্য)', 'Retired government / autonomous employee', 'Advocating for senior citizen healthcare allowances and respectful public service counters in Chattogram.'),
    ('member-dr-anwar-hossain', 'Dr. A.K.M. Anwar Hossain', 'General Member (সাধারণ সদস্য) · Rajshahi · Retired Senior Medical Officer (2017)', 'member-m2', 'ডাঃ এ.কে.এম. আনোয়ার হোসেন', 'Rajshahi', 'Directorate General of Health Services', '2017', 'General Member (সাধারণ সদস্য)', 'Retired government / autonomous employee', 'Supporting medical allowance expansion (Tk 15,000/month) and senior wellness outreach in Rajshahi division.'),
    ('member-firoza-khatun', 'Mrs. Firoza Khatun', 'General Member (সাধারণ সদস্য) · Khulna · Family Pension Recipient (2019)', 'member-f2', 'ফিরোজা খাতুন', 'Khulna', 'Bangladesh Railway (Family Pension)', '2019', 'General Member (সাধারণ সদস্য)', 'Family pension recipient (spouse / heir)', 'Standing for the 20-year family pension continuity guarantee and surviving spouse security.'),
    ('member-nurul-islam', 'Md. Nurul Islam Chowdhury', 'Life Member (আজীবন সদস্য) · Sylhet · Retired Deputy Controller of Accounts (2016)', 'member-m4', 'মোঃ নুরুল ইসলাম চৌধুরী', 'Sylhet', 'Office of the Comptroller & Auditor General', '2016', 'Life Member (আজীবন সদস্য)', 'Retired government / autonomous employee', 'Contributing pension calculation analysis on Tk 350 commutation rates and pre-2017 arrears.'),
    ('member-habibur-rahman', 'Mrs. Rehana Akter Banu', 'Life Member (আজীবন সদস্য) · Barishal · Retired Senior Agriculture Officer (2021)', 'member-f3', 'রেহানা আক্তার বানু', 'Barishal', 'Department of Agricultural Extension', '2021', 'Life Member (আজীবন সদস্য)', 'Retired government / autonomous employee', 'Coordinating southern district retiree meetings and member awareness around 27 June National Pension Day.'),
]

for slug, title, summary, image, name_bn, district, employer, year, tier, applicant, bio in demo_members:
    m_content = (
        stat_strip([
            (tier.split(' (')[0], 'Membership Tier', 'is-navy'),
            (district, 'District Chapter', ''),
            (year, 'Year of Retirement', 'is-red'),
        ])
        + group(
            p('PUBLIC BIOGRAPHY &amp; ROLE', 'eyebrow')
            + h('Member Overview')
            + p(esc(bio))
            + h('Verified Directory Information')
            + block('list', f'<ul class="wp-block-list"><li><strong>Bengali Name:</strong> {esc(name_bn)}</li><li><strong>Membership Tier:</strong> {esc(tier)}</li><li><strong>Applicant Category:</strong> {esc(applicant)}</li><li><strong>District Chapter:</strong> {esc(district)}</li><li><strong>Former Ministry / Department:</strong> {esc(employer)}</li><li><strong>Retirement Year:</strong> {esc(year)}</li></ul>')
            + p('<em>Note: Personal phone number and email address are kept private in the WordPress backend for administrative verification only.</em>'),
            'pks-ice-card',
        )
        + btns(('← Back to Member Profiles', '/members/'), ('Apply for Membership', '/membership/'))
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
            '_pks_member_name_bn': name_bn,
            '_pks_member_district': district,
            '_pks_member_employer': employer,
            '_pks_member_year': year,
            '_pks_member_tier': tier,
        },
    )

# One pending sample request so admin can test one-click "Approve & Publish" immediately
add(
    'pending-sample-kamrul',
    'Md. Kamrul Hasan (Sample Pending Request)',
    'Life Member (আজীবন সদস্য) · Cumilla · Bangladesh Water Development Board',
    p('APPROVED MEMBER PROFILE', 'eyebrow')
    + p('Retired executive officer eager to coordinate Cumilla district member outreach.')
    + h('Member Directory Details')
    + block('list', '<ul class="wp-block-list"><li><strong>Bengali Name:</strong> মোঃ কামরুল হাসান</li><li><strong>Membership Tier:</strong> Life Member (আজীবন সদস্য)</li><li><strong>Category:</strong> Retired government / autonomous employee</li><li><strong>District:</strong> Cumilla</li><li><strong>Former Department / Organisation:</strong> Bangladesh Water Development Board</li><li><strong>Retirement Year:</strong> 2022</li></ul>')
    + btns(('Back to Member Profiles', '/members/')),
    'pks_profile',
    image='hero-1',
    member_group='member',
    status='pending',
    meta={
        '_pks_member_ref': 'PKS-DEMO-1001',
        '_pks_member_name_bn': 'মোঃ কামরুল হাসান',
        '_pks_member_mobile': '01700000001',
        '_pks_member_email': 'kamrul.demo@example.com',
        '_pks_member_district': 'Cumilla',
        '_pks_member_employer': 'Bangladesh Water Development Board',
        '_pks_member_year': '2022',
        '_pks_member_tier': 'Life Member (আজীবন সদস্য)',
    },
)

(ROOT / 'plugin/pks-demo/content.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

prefixes = {'page': '', 'post': 'updates/', 'pks_demand': 'demand/', 'pks_profile': 'profile/'}
type_labels = {'page': 'Page', 'post': 'News & Notice', 'pks_demand': '10-Point Demand', 'pks_profile': 'Profile'}
search_idx = []
for item in data:
    if item.get('status') == 'pending':
        continue
    url = '/' if item['slug'] == 'home' else '/' + prefixes[item['kind']] + item['slug'] + '/'
    search_idx.append({
        'title': item['title'],
        'summary': item['summary'],
        'type': type_labels.get(item['kind'], 'Page'),
        'url': url,
    })
(ROOT / 'search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'theme/pensioner-kallyan/assets/search-index.json').write_text(json.dumps(search_idx, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Generated {len(data)} entries in plugin/pks-demo/content.json and {len(search_idx)} items in search-index.json')
