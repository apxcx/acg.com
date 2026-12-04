#!/usr/bin/env python3
"""Generate source-backed ACG pages; only shared shell/CTA routing changes on Home.

Content is taken from the supplied 38-page 2026 company profile. Existing source
assets and CSS remain untouched. Run after sync-reference.py if re-mirroring Home.
"""
from pathlib import Path
from html import escape
import json
import re
from bs4 import BeautifulSoup, Tag

ROOT = Path(__file__).resolve().parents[1]
CLIENT = ROOT / 'client'
ASSET_ALIASES = {
    '/profile/gem-zabala.webp': 'gem-brion-zabala-p36.jpg',
    '/profile/berend-aanraad.webp': 'berend-aanraad-p36.jpg',
    '/profile/jc-chiong.webp': 'jc-chiong-p37.jpg',
    '/profile/christine-lim-siruelo.webp': 'christine-lim-siruelo-p37.jpg',
    '/profile/ronald-turla.webp': 'ronald-turla-p37.jpg',
    '/profile/jeff-paredes.webp': 'jeff-paredes-p37.jpg',
    '/profile/cerma-de-jesus.webp': 'cerma-de-jesus-p37.jpg',
    '/profile/rowell-mariano.webp': 'rowell-mariano-p37.jpg',
    '/profile/rebie-cagampan.webp': 'rebie-lucille-cagampan-p37.jpg',
    '/profile/jessel-sola.webp': 'jessel-sola-p37.jpg',
    '/profile/armando-reyes.webp': 'armando-reyes-mang-boy-p37.jpg',
    '/profile/innovation-bridge.webp': 'its-bridge-p16.jpg',
    '/profile/sustainability-forest.webp': 'futurefit-forest-suspension-bridge-p27.jpg',
    '/profile/sustainability-community.webp': 'futurefit-community-tree-planting-p29.jpg',
}

def required_match(pattern, source):
    match = re.search(pattern, source, re.S)
    assert match is not None, f'Missing expected source block: {pattern}'
    return match

def required_select(soup: BeautifulSoup | Tag, selector: str) -> Tag:
    tag = soup.select_one(selector)
    assert isinstance(tag, Tag), f'Missing expected source element: {selector}'
    return tag

SERVICES = [
    ('life-orientations', 'Life Orientations', '/reference/images/2d49a56aef-lifo.webp', 'LIFO® Life Orientations', 'An applied behavioral science system that improves individual productivity, interpersonal communication and collaborative teamwork.'),
    ('innovative-thinking-system', 'Innovative Thinking System', '/reference/images/bf0372b572-ITS-logo.webp', 'Innovative Thinking System', 'Develop innovative action: the ability to create and apply superior ideas at critical times.'),
    ('service-quality-solutions', 'Service Quality Solutions', '/reference/images/ec45f5512e-SQS-logo.webp', 'Service Quality Solutions', 'Customizable learning programs for organizational development, leadership, communication and service quality.'),
    ('future-fit-collab', 'Future Fit Collab', '/reference/images/9a020edc2e-Future-fit-collab-1.webp', 'Future Fit Collab', 'Move from intention to transformation by embedding sustainability in strategy, leadership and organizational culture.'),
]

def link(label, href, cls='acg-text-link'):
    return f'<a class="{cls}" href="{escape(href, quote=True)}">{escape(label)}</a>'

def button(label='Get Consultation', href='/contact/'):
    return f'<a class="acg-button" href="{href}"><span>{escape(label)}</span><span aria-hidden="true">↗</span></a>'

def image(src, alt, cls='acg-photo', eager=False):
    if src in ASSET_ALIASES:
        src = '/profile/' + ASSET_ALIASES[src]
    return f'<img class="{cls}" src="{src}" alt="{escape(alt, quote=True)}" loading="{"eager" if eager else "lazy"}" decoding="async"/>'

def eyebrow(label):
    return f'<p class="acg-eyebrow">{escape(label)}</p>'

def section(content, cls='', ident=''):
    return f'<section class="acg-section {cls}"{f" id=\"{ident}\"" if ident else ""}><div class="acg-container">{content}</div></section>'

def heading(label, title, text=''):
    return f'<div class="acg-section-heading acg-reveal"><div>{eyebrow(label)}<h2>{title}</h2></div>{f"<p>{text}</p>" if text else ""}</div>'

def hero(label, title, text, visual='', services=False):
    crumb = link('Home', '/') + '<span aria-hidden="true">/</span>'
    if services:
        crumb += link('Services', '/services/') + '<span aria-hidden="true">/</span>'
    crumb += f'<span aria-current="page">{escape(label)}</span>'
    return section(f'<nav class="acg-breadcrumb" aria-label="Breadcrumb">{crumb}</nav><div class="acg-hero-grid {"acg-hero-grid--plain" if not visual else ""}"><div class="acg-hero-copy acg-reveal">{eyebrow(label)}<h1>{title}</h1><p class="acg-lead">{text}</p></div>{visual}</div>', 'acg-hero')

def listing(items, cls='acg-list'):
    return f'<ul class="{cls}">' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'

def accordion(title, content, idx):
    return f'<div class="acg-accordion"><h3><button class="acg-accordion-toggle" id="toggle-{idx}" aria-controls="panel-{idx}" aria-expanded="false" type="button"><span>{title}</span><span class="acg-accordion-icon" aria-hidden="true">+</span></button></h3><div class="acg-accordion-panel" id="panel-{idx}" role="region" aria-labelledby="toggle-{idx}" inert><div><div class="acg-accordion-content">{content}</div></div></div></div>'

def closing(title='Your journey to success starts here.', text='Let’s talk about the people, leadership and organizational development needs of your company.'):
    return section(f'<div class="acg-closing acg-reveal"><div>{eyebrow("We Make Things Happen")}<h2>{title}</h2><p>{text}</p></div>{button()}</div>', 'acg-section--pale')

def nav_item(label, href, ident, children=None):
    if not children:
        return f'<li class="breakdance-menu-item" data-nav-path="{href}"><a class="breakdance-link breakdance-menu-link" href="{href}">{label}</a></li>'
    items = ''.join(f'<li class="breakdance-dropdown-item"><a class="breakdance-dropdown-link" href="{url}"><span class="breakdance-dropdown-link__text">{text}</span></a></li>' for text, url in children)
    return f'''<li class="bde-menu-dropdown-293-{ident} bde-menu-dropdown breakdance-menu-item" data-nav-path="{href}"><div class="breakdance-dropdown breakdance-dropdown--with-link"><div class="breakdance-dropdown-toggle"><a class="breakdance-link breakdance-menu-link" href="{href}">{label}</a><button aria-controls="dropdown-{ident}" aria-expanded="false" aria-label="{label} Submenu" class="breakdance-menu-link-arrow" type="button"></button></div><div aria-hidden="true" class="breakdance-dropdown-floater" id="dropdown-{ident}"><div class="breakdance-dropdown-body"><div class="breakdance-dropdown-section"><div class="breakdance-dropdown-columns"><div class="breakdance-dropdown-column"><ul class="breakdance-dropdown-links">{items}</ul></div></div></div></div></div></div></li>'''

def update_home_shell(source):
    """Reserialize shared header/footer only; never reserialize homepage sections."""
    header_text = required_match(r'<header\b.*?</header>', source).group()
    header = BeautifulSoup(header_text, 'html.parser')
    nav = required_select(header, '#menu-126')
    nav.clear()
    nav['data-acg-navigation'] = 'true'
    entries = [
        nav_item('Home', '/', 139),
        nav_item('About Us', '/about/', 128, [('About the Company','/about/'), ('Mission, Vision & Values','/about/#purpose'), ('Our Team','/team/')]),
        nav_item('Services', '/services/', 129, [('All Services','/services/')] + [(name, f'/services/{slug}/') for slug,name,*_ in SERVICES]),
        nav_item('Activities', '/activities/', 130),
        nav_item('Partners', '/partners/', 137),
        nav_item('Contact', '/contact/', 136),
        '<li class="bde-button-293-138 bde-button breakdance-menu-item"><a class="button-atom button-atom--primary bde-button__button" href="/contact/"><span class="button-atom__text">Free Consultation</span></a></li>',
    ]
    for entry in entries:
        nav.append(BeautifulSoup(entry, 'html.parser'))
    required_select(header, '.bde-container-link-293-102')['href'] = '/'
    required_select(header, '.bde-button-293-116 a')['href'] = '/contact/'
    source = source.replace(header_text, str(header))

    foot_start = source.index('<section class="bde-section-365-100')
    foot_end = source.index('<link href="/reference/styles/source-inline-05.css"', foot_start)
    footer_text = source[foot_start:foot_end]
    footer = BeautifulSoup(footer_text, 'html.parser')
    required_select(footer, '.bde-container-link-365-102')['href'] = '/'
    required_select(footer, '.bde-text-365-104').string = 'We Make Things Happen. Your integrated Human Capital Solutions specialist.'
    required_select(footer, '.bde-heading-365-135').string = 'Contact'
    routes = {198:'/contact/',116:'/about/',120:'/team/',121:'/contact/',127:'/services/#training',128:'/services/#leadership',199:'/services/#consulting',130:'/services/#coaching'}
    for number,url in routes.items():
        control = footer.select_one(f'.bde-button-365-{number} .bde-button__button')
        if control:
            control.name = 'a'
            control.attrs.pop('type',None)
            control['href'] = url
    for number in [119,118,195,196]:
        item = footer.select_one(f'.bde-button-365-{number}')
        if item: item.decompose()
    dot = footer.select_one('.bde-icon-365-197')
    if dot: dot.decompose()
    required_select(footer, '.bde-icon-list__text').string = '+632-8652-0211'
    address = footer.select_one('a[href="https://maps.app.goo.gl/kmpkQ7MPASdsHmKT6"]')
    if address:
        address['rel'] = 'noopener noreferrer'
        span = required_select(address, '.bde-icon-list__text')
        span.clear()
        span.append(BeautifulSoup('4F GC Corporate Plaza<br/>No. 150 Legazpi St., Legaspi Village<br/>Makati City, Philippines 1239', 'html.parser'))
    source = source[:foot_start] + str(footer) + '\n' + source[foot_end:]
    # Existing visible source CTA controls get destinations, without new design.
    source = re.sub(r'(<a[^>]*class="[^"]*button-atom[^"]*"[^>]*href=")tel:63286520211("[^>]*>\s*<span class="button-atom__text">Get Consultation)',r'\1/contact/\2',source)
    for number,url in {171:'/about/',198:'/services/',484:'/contact/',1353:'/contact/',1354:'/contact/',1355:'/contact/'}.items():
        pattern = rf'(<div class="bde-button-30-{number} bde-button"[^>]*>\s*)<button([^>]*)>(.*?)</button>'
        def replace(m):
            attrs = re.sub(r'\s*type="button"','',m.group(2))
            return f'{m.group(1)}<a{attrs} href="{url}">{m.group(3)}</a>'
        source = re.sub(pattern,replace,source, flags=re.S)
    # The hero's already-authored service graphics now lead to supported details.
    for slug,name,src,*_ in SERVICES:
        pattern = rf'(<figure class="ee-imagehover c4-izmir c4-image-zoom-in">\s*)(<img\b[^>]*src="{re.escape(src)}"[^>]*/>)(\s*<figcaption>)'
        source = re.sub(pattern,rf'\1<a class="acg-service-image-link" href="/services/{slug}/" aria-label="Explore {name}">\2</a>\3',source)
    if '/site-pages.css' not in source:
        source = source.replace('</head>','<link href="/site-pages.css" rel="stylesheet"/></head>')
    if 'src="/src/site.ts"' not in source:
        source = source.replace('</body>','<script src="/src/site.ts" type="module"></script></body>')
    return source

source = update_home_shell((CLIENT/'index.html').read_text())
(CLIENT/'index.html').write_text(source)
head = required_match(r'<head>(.*?)</head>',source).group(1)
header = required_match(r'<header\b.*?</header>',source).group()
footer = source[source.index('<section class="bde-section-365-100'):source.index('<link href="/reference/styles/source-inline-05.css"')]
page_scripts = '\n'.join(f'<script defer src="/reference/scripts/{name}"></script>' for name in ['8d34f49344-breakdance-utils.js','a6c045de1a-header-builder.js','5c6d7edb73-awesome-menu.js','e9f490795d-gsap.min.js','11fd43b384-ScrollTrigger.min.js','ccc53d4ff9-imagesloaded.pkgd.min.js','6fd49bfe99-entrance.js','page-init.js'])

def make_page(route, title, description, body, contact=False):
    # Remove source-only article metadata. Each new route has its own title/copy.
    page_head = re.sub(r'<meta[^>]*(?:article:|twitter:label|twitter:data|og:updated_time)[^>]*>','',head)
    page_head = re.sub(r'<title>.*?</title>',f'<title>{escape(title)} | ACG Human Capital Solutions</title>',page_head)
    for attr,value in [('name="description"',description),('property="og:title"',title+' | ACG'),('property="og:description"',description),('name="twitter:title"',title+' | ACG'),('name="twitter:description"',description)]:
        page_head = re.sub(r'<meta[^>]*'+re.escape(attr)+r'[^>]*>',f'<meta {attr} content="{escape(value,quote=True)}"/>',page_head)
    content = f'<!doctype html>\n<html lang="en-US"><head>{page_head}</head><body class="breakdance acg-inner-page"><a class="bde-skip-link" href="#bde-main">Skip to main content</a>{header}<main id="bde-main" class="acg-page">{body}</main>{footer}{page_scripts}<script src="/src/site.ts" type="module"></script>{"<script src=\"/src/contact-entry.tsx\" type=\"module\"></script>" if contact else ""}</body></html>\n'
    target = CLIENT / '404.html' if route == '/404.html' else CLIENT / route.strip('/') / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)
    return {'path':route,'title':title}

routes = [{'path':'/','title':'Home'}]

# About: profile pp2–12. No invented history or result statistics.
about = hero('About Us','Your integrated Human Capital Solutions specialist.','We work with you, our clients and our partners, to improve organizational effectiveness and make learning a critical success factor in your company.',image('/reference/images/d5e6bce7a6-about-1-2-1.webp','ACG training and development session','acg-hero-photo',True))
about += section(heading('About the Company','Locally trusted.<br/>Committed to your people.','ACG Human Capital Solutions, Corp. specializes in the design and implementation of strategic leadership services and organization development programs across industries.') + '<div class="acg-two-column acg-reveal"><p>Our team of Human Capital Solutions experts brings business experience from varied industries. We have forged partnerships with local and multinational corporations, helping them assess their organizations and people, then develop and implement practical strategies for individual and company performance.</p><p>Globalization, market consolidation and outsourcing are changing the way organizations work. Human capital remains a crucial differentiator for success. Together with our clients and partners, we make learning a critical part of the response to change.</p></div>')
about += section(heading('Our Purpose','Vision, mission<br/>and values.'), 'acg-section--pale', 'purpose')
vision='We aim to be the client’s top choice locally by 2028 and be known internationally when it comes to organizational productivity, innovation and implementation, service quality and planetary sustainable development needs.'
mission='We create a framework for business relationships bounded by trust. We deliver services through face-to-face or virtual learning across organizations in Asia Pacific, enabling individuals and business units to grow in understanding human behavior, creativity and innovation. We balance socio-economic sustainability with service quality, supporting optimum productivity while preserving self-worth and achieving reasonable gains based on business objectives.'
about += section(f'<div class="acg-purpose-grid acg-reveal"><article><span class="acg-number">01</span><h3>Our Vision</h3><p>{vision}</p></article><article><span class="acg-number">02</span><h3>Our Mission</h3><p>{mission}</p></article></div>')
values=[('Business Partnership','We promote synergy.','With trust, respect and unity of purpose, our team works toward shared aspirations. Open communication, camaraderie and professional growth support a dynamic and flexible team.'),('Productivity and Accountability','We own up to our promise.','We take responsibility for our decisions and actions, seek opportunities and commit to accomplishing our deliverables. Our promise is our word; we keep our word.'),('Planned Delivery','We do it efficiently.','We respond with urgency while taking time to understand, think and plan. Getting it right takes precedence over simply getting it done fast.'),('Excellence and Pride','We are driven to be the best.','We create value in what we do, with a passion for success and dedication to results. We strive to provide services that exceed client expectations.'),('Creativity and Innovation','We innovate to make a difference.','We look for ways to outdo ourselves, anticipate client needs and create better approaches. We maximize internal resources to deliver expected results.'),('Dedication and Commitment','We do what is right, even when no one is looking.','We are guided by what is ethical, fair and right. We foster transparency and truthfulness, and maintain consistency between what we say and do.')]
about += section(heading('Our Values','How we work.<br/>What we stand for.','Our vision guides our future, our mission inspires our purpose, and our values define how we relate to our clients, our colleagues and the communities we serve.') + '<div class="acg-value-list">' + ''.join(f'<article class="acg-value acg-reveal"><span class="acg-number">{i:02d}</span><h3>{a}</h3><div><h4>{b}</h4><p>{c}</p></div></article>' for i,(a,b,c) in enumerate(values,1)) + '</div><p class="acg-footnote">Our values also call for aligning actions and output with the Sustainable Development Goals (SDG) and Environmental, Social and Governance (ESG) considerations.</p>')
about += section(f'<div class="acg-closing"><div>{eyebrow("Our People")}<h2>Meet the people<br/>who make things happen.</h2><p>Get to know ACG’s leadership, field experts and consulting team.</p></div>{button("Meet Our Team","/team/")}</div>','acg-section--pale')
routes.append(make_page('/about/','About Us','Get to know ACG Human Capital Solutions: our company, vision, mission and values for leadership and organizational effectiveness.',about))

# Team: profile pp34–37; photos extracted directly from the supplied document.
team = hero('Our Team','Expertise that puts people first.','Meet ACG’s leadership, field experts and team, bringing experience in human behavior, innovation and sustainable organizational development.')
team += section(heading('Leadership & Field Experts','The people behind<br/>our practice.'))
gem = '<p>Dr. Gem Brion Zabala is a Certified Master Practitioner in the LIFO® Method (California, USA) and Innovative Thinking System (Tokyo, Japan), with a focus on leadership, innovation and sustainability across Southeast Asia.</p><p>A graduate of the University of the Philippines with a double major in Political Science and History, she holds a Doctor of Business Administration from Jose Rizal University and a certification in Strategic Sustainable Development from The Natural Step, Netherlands.</p><p>She has worked with organizations including San Miguel Corporation, Jam Seafood, Jollibee, Sysu International, DMCI, EDC and Megawide. Her practice helps leaders and teams drive real-world impact through sustainable innovation.</p>'
berend = '<p>Berend Aanraad is a Certified Master Trainer and Master Facilitator in The Natural Step / Framework for Strategic Sustainable Development (FSSD), and the CEO and Founder of FutureFit Collab.</p><p>He brings over two decades of global experience working with municipalities, governments, corporations and NGOs, weaving sustainability into organizational strategy and culture.</p><p>His work includes strategic sustainability advice and facilitation with Philips, Dow Chemical, the City of Dublin, European universities, and the Dutch Ministries of Economic Affairs and Agriculture. He translates sustainability frameworks into practical strategies for leaders at every level.</p>'
team += section(f'<article class="acg-expert acg-reveal">{image("/profile/gem-zabala.webp","Dr. Gem Brion Zabala, ACG President and CEO","acg-portrait")}<div>{eyebrow("Philippines")}<h2>Dr. Gem Brion Zabala, DBA</h2><p class="acg-role">President and CEO · Master Practitioner · Executive Coach</p>{gem}{listing(["LIFO® Master Practitioner certification — 2004","ITS Master Practitioner certification — 2010","Founding member in Asia of FutureFit Collab — 2024"],"acg-credentials")}</div></article><article class="acg-expert acg-expert--reverse acg-reveal">{image("/profile/berend-aanraad.webp","Berend Aanraad, FutureFit Collab CEO and Founder","acg-portrait")}<div>{eyebrow("The Netherlands")}<h2>Berend Aanraad, ISS</h2><p class="acg-role">CEO and Founder, FutureFit Collab · ACG Field Expert</p>{berend}{listing(["FSSD Master Practitioner — Stockholm, Sweden, 2009","FSSD Master Facilitator — Ottawa, Canada, 2013","Founder and CEO, FutureFit Collab — 2023"],"acg-credentials")}</div></article>')
staff=[('jc-chiong','JC Chiong, EdD, PhD, DPA','Senior Consultant'),('christine-lim-siruelo','Christine Lim–Siruelo','LIFO® Consultant'),('ronald-turla','Ronald Turla, CHRP','LIFO® Consultant'),('jeff-paredes','Jeff Paredes','External IT Consultant'),('cerma-de-jesus','Cerma De Jesus','Project and Marketing Consultant'),('rowell-mariano','Rowell V. Mariano, M.A.','Continuing Education and Training Consultant'),('rebie-cagampan','Rebie Lucille Cagampan','Executive Assistant'),('jessel-sola','Jessel Sola','Office Assistant'),('armando-reyes','Armando Reyes “Mang Boy”','On Call Driver and Maintenance')]
team += section(heading('The ACG Team','A shared commitment<br/>to making things happen.')+'<div class="acg-team-grid">'+''.join(f'<article class="acg-person acg-reveal">{image("/profile/"+slug+".webp",name,"acg-staff-portrait")}<h3>{name}</h3><p>{role}</p></article>' for slug,name,role in staff)+'</div>','acg-section--pale')
team += closing()
routes.append(make_page('/team/','Our Team','Meet ACG President Dr. Gem Brion Zabala, FutureFit Collab founder Berend Aanraad, and the company’s consulting and support team.',team))

# Services overview: profile pp11–12 and existing homepage's coaching description.
services=hero('Services','Develop people.<br/>Strengthen organizations.','We design and implement strategic leadership services and organization development programs, helping clients build high-performing individuals, teams and organizations.',image('/reference/images/0676f22119-service-4-1-1.webp','Collaborative training and organizational development','acg-hero-photo',True))
services+=section(heading('Our Expertise','Practical support for<br/>organizational effectiveness.')+'<div class="acg-expertise-list">'+''.join(f'<article class="acg-expertise acg-reveal" id="{ident}"><span class="acg-number">{i:02d}</span><div><h3>{title}</h3><p>{text}</p></div>{link("Discuss your needs ↗","/contact/")}</article>' for i,(ident,title,text) in enumerate([('training','Training and Development','We help design and implement development programs, processes and systems to maximize people’s productivity, support their career goals and prepare them for bigger organizational roles.'),('consulting','Consulting for Organizational Effectiveness','Through tested Organization Development tools, we advise clients on areas of employee risk that could otherwise detract from organizational performance and effectiveness.'),('leadership','Building Leadership Capital','We help develop the leadership and managerial talent for your company.'),('coaching','Coaching','We help develop strategies for the challenges faced by managers in the workplace using coaching models and concepts.')],1))+'</div>')
services+=section(heading('Our Services','Four complementary<br/>areas of practice.')+'<div class="acg-service-grid">'+''.join(f'<article class="acg-service-card acg-reveal"><span class="acg-number">{i:02d}</span>{image(src,alt,"acg-service-mark")}<h3>{name}</h3><p>{text}</p>{link("Explore this service ↗",f"/services/{slug}/")}</article>' for i,(slug,name,src,alt,text) in enumerate(SERVICES,1))+'</div>','acg-section--pale')
services+=closing()
routes.append(make_page('/services/','Our Services','Explore ACG’s training, organization development, LIFO® Method, Innovative Thinking System, Service Quality Solutions and sustainability services.',services))

# LIFO: profile pp13–15.
slug,name,src,alt,text=SERVICES[0]
lifo=hero(name,'Understand behavior.<br/>Unlock performance.','LIFO® (Life Orientations) Method is an applied behavioral science system that fosters high performance for individuals and teams.',f'<div class="acg-hero-mark acg-reveal">{image(src,alt,"acg-service-mark",True)}</div>',True)
lifo+=section(heading('The LIFO® Method','Self-knowledge that<br/>works in practice.','LIFO® improves individual productivity, interpersonal communication and collaborative teamwork.')+'<div class="acg-two-column acg-reveal"><p>The method begins by identifying an individual’s basic orientation to life, or behavioral style. This foundation of self-knowledge helps individuals understand how they work and interact with others.</p><p>It offers strategies that enable individuals and groups to be more productive at work and more influential when dealing with key people. ACG is the sole distributor and agent of the LIFO® Method.</p></div>')
lifo+=section(heading('Applications','From insight<br/>to everyday impact.')+listing(['Productivity booster','Application of the fundamental model of 4-2-6','Validation through Feedback Charts','Comprehensive Intention–Behavior–Impact','Leadership and coaching tool','Feedback-giving process'],'acg-program-list'),'acg-section--pale')
lifo+=section(heading('Products & Services','Ways to work<br/>with LIFO®.')+listing(['LIFO® Licensing Workshop','Complete Modular Programs','Complete eWorkshops for various applications','Style Dimensional Tool','Consulting','Coaching','Materials','eSurvey','eFeedback','eStyle Dimensional Tool'],'acg-program-list')+'<p class="acg-footnote">The company profile also lists LIFO® affiliation with the ICF International Coaching Federation.</p>')
lifo+=closing('Bring LIFO® into your organization.','Speak with ACG about the LIFO® applications, workshops and tools appropriate for your team.')
routes.append(make_page('/services/life-orientations/',name,'Explore the LIFO® Life Orientations Method, its behavioral applications, licensing workshops, coaching and development tools from ACG.',lifo))

# ITS: profile pp16–21. Use exact stages rather than inventing framework mechanics.
slug,name,src,alt,text=SERVICES[1]
its=hero(name,'Creativity.<br/>Implementation.<br/>Innovative action.','The Innovative Thinking System (ITS™) develops the ability to create and apply superior ideas at critical times.',f'<div class="acg-hero-mark acg-reveal">{image(src,alt,"acg-service-mark",True)}</div>',True)
its+=section(f'<div class="acg-image-text acg-reveal">{image("/profile/innovation-bridge.webp","Bridge photograph from the ACG Innovative Thinking System profile")}<div>{eyebrow("Innovation = Creativity + Implementation")}<h2>Turn ideas into<br/>practical action.</h2><p>ITS helps participants recognize self-constraining ways of thinking that prevent new thoughts and ideas from emerging.</p><p>Creative-thinking techniques support the application of new ideas, while presentation skills enhance the probability of plan adoption. The intended results are practical, relevant and connected to the company’s bottom line.</p></div></div>')
its+=section(heading('The Framework','Four interconnected<br/>processes.')+'<ol class="acg-process-list">'+''.join(f'<li class="acg-reveal"><span class="acg-number">{i:02d}</span><h3>{t}</h3></li>' for i,t in enumerate(['Generate ideas','Qualify the ideas','Polish the chosen ideas','Prepare your team to implement the best and most feasible idea'],1))+'</ol><p class="acg-footnote">The profile describes four interconnected processes and flexibility in the use of 28 techniques.</p>','acg-section--pale')
its+=section(heading('Programs & Applications','Innovation for products,<br/>processes and projects.')+'<div class="acg-two-column acg-reveal"><div><h3>Products and services</h3>'+listing(['Focused Modular Programs','eWorkshops','Complete Modular Programs','Materials','Certification Workshop'])+'</div><div><h3>Program applications</h3>'+listing(['Enhance the process for product and process improvements','Support project development and preparation for stakeholders','Post-program recommendations'])+'</div></div>')
its+=closing('Develop your team’s innovative action.','Discuss ITS programs and creative-thinking applications for your organization with ACG.')
routes.append(make_page('/services/innovative-thinking-system/',name,'Learn how ACG’s Innovative Thinking System develops creative thinking, idea qualification and implementation through practical programs.',its))

# SQS: all listed module series from profile pp22–25.
slug,name,src,alt,text=SERVICES[2]
sqs=hero(name,'Cultivate a culture<br/>of service quality.','Service Quality Solutions (SQS) offers customizable programs and modules for human capitalization, organizational development and professional growth.',f'<div class="acg-hero-mark acg-reveal">{image(src,alt,"acg-service-mark",True)}</div>',True)
sqs+=section(heading('Programs & Modules','Learning built around<br/>your organization.','Explore the program series in the company profile. ACG can customize the following programs and modules for your organization.')+'<div class="acg-accordion-list">'+''.join(accordion(title,listing(items),f'sqs-{i}') for i,(title,items) in enumerate([
('Human Capitalization & Organizational Development',['Basic Organization Development','Business Continuity Program','Competency Framework','Executive Development Program','Job Proficiency','Management Development Program','Organizational Climate','Performance Management System','Succession Planning','Supervisory Development Program']),
('Aspiring Leaders Module — Levels 1–3',['Level 1: LIFO® Method applications on productivity and communications; PLOCC: Control and Communications','Level 2: HPMS, Problem Solving, Managing Your Subordinates, Decision Making','Level 3: Managing Results; Managing Conflicts (optional); LIFO® application on Natural Leadership; Project Management; Innovative Thinking System (optional)']),
('Communication Skills',['Effective Business Writing','Effective Presentations','Interpersonal Communication','Technical Writing']),
('Management & Leadership',['Basic Leadership Training','Effective Office Administration','Problem Solving and Decision Making','Supervisory Training','Teambuilding']),
('Selling Skills',['Essential Sales Connection, Overcoming Objections','Mastering Professional Presence','Negotiations, Strategic Sales Management']),
('Personal Development',['Email Etiquette','Emotional Intelligence','Excellence in Service — Basic & Advanced','Fundamentals of Customer Service','Grammar Essentials','Public Management','Stress Management']),
('Digital Workshops & eLearning Services',['MYH: Mind You Heart (LiveWire)','eCoaching — private / public','eWorkshops — online training on selected modules'])],1))+'</div>')
sqs+=closing('Make learning relevant to your team.','Talk with ACG about the Service Quality Solutions programs and modules that fit your organization’s needs.')
routes.append(make_page('/services/service-quality-solutions/',name,'Discover ACG Service Quality Solutions programs in organizational development, aspiring leadership, communication, selling and personal development.',sqs))

# FutureFit: profile pp26–29.
slug,name,src,alt,text=SERVICES[3]
future=hero(name,'Empowering sustainable<br/>transformation.','At ACG–FutureFit Collab, we move beyond ESG compliance to equip organizations with the inner and systemic capabilities needed to thrive in a changing world.',f'<div class="acg-hero-mark acg-reveal">{image(src,alt,"acg-service-mark",True)}</div>',True)
future+=section(f'<div class="acg-image-text acg-reveal">{image("/profile/sustainability-forest.webp","Forest suspension bridge from the ACG FutureFit Collab profile")}<div>{eyebrow("From Intention to Transformation")}<h2>Sustainability as<br/>a shared purpose.</h2><p>Our sustainability services are about cultivating leadership, reshaping mindsets and embedding regenerative practices into the heart of organizational culture—not only reports and metrics.</p><p>Through coaching, strategic development and cultural integration, we help people lead with resilience, authenticity and vision. Sustainability becomes a lived experience, not a checklist.</p></div></div>')
future+=section(heading('Our Approach','Bridging knowledge<br/>and action.')+'<div class="acg-value-list">'+''.join(f'<article class="acg-value acg-reveal"><span class="acg-number">{i:02d}</span><h3>{t}</h3><p>{p}</p></article>' for i,(t,p) in enumerate([('Sustainability Coaching','Personalized coaching for leaders and teams to internalize sustainability principles and drive change from within.'),('Strategic Sustainable Development','Bespoke sustainability strategies aligned with global standards, Sustainable Development Goals (SDGs), the Framework for Strategic Sustainable Development (FSSD), and local contexts.'),('Cultural Integration Programs','Using the Embedding Framework, Inner Development Goals (IDGs) and LIFO® Life Orientations to weave sustainability into the organizational fabric.'),('Capacity Building Programs','Interactive sessions to enhance skills in sustainable practices and change management.')],1))+'</div>','acg-section--pale')
future+=section(heading('Our Programs','From vision<br/>to action.')+listing(['Strategic Planning & Roadmaps','FSSD Certification Workshops — Practitioner','Leadership in Sustainability — Management Program','Sustainable Innovation with ITS','FSSD Train the Trainer Program — FSSD Facilitator','FSSD for Schools and Universities','FSSD Embedding in Corporate Culture','Systems Thinking','Planetary Boundaries, Impact and Readiness Assessments','Stakeholder / Community Engagement Programs','Human Needs & Poverty Alleviation'],'acg-program-list'))
future+=section(f'<div class="acg-image-text acg-reveal">{image("/profile/sustainability-community.webp","Community tree planting photograph from the ACG FutureFit Collab profile")}<div>{eyebrow("Why Collaborate With Us")}<h2>People are at the heart<br/>of sustainable change.</h2><p>We highlight the role of leaders and employees in sustainability, connecting coaching, LIFO® and inner development goals with change in the wider organization.</p><p>Our work emphasizes strategy, values and daily behaviors, with relevance to the Philippine context. HR and Organization Development professionals play an important role as stewards of cultural change.</p></div></div>','acg-section--pale')
future+=closing('Move from intention to transformation.','Connect with ACG about sustainability coaching, strategy, capacity building and cultural integration.')
routes.append(make_page('/services/future-fit-collab/',name,'Explore ACG–FutureFit Collab sustainability coaching, strategy, cultural integration and FSSD programs for sustainable transformation.',future))

# Partners: actual licensing relationships and highlighted clients are distinct.
partners=hero('Partners','Business relationships<br/>bounded by trust.','We work with our clients and partners to build human capital, develop leadership and bring innovation and sustainability into organizational practice.')
partners+=section(heading('Our Partnerships','Connected expertise.<br/>Shared purpose.')+'<div class="acg-partnerships">'+f'<article class="acg-partnership acg-reveal">{image(SERVICES[0][2],"LIFO® Life Orientations","acg-partner-mark")}<div><h3>LIFO® Method</h3><p>ACG is the sole distributor and agent of the LIFO® Method. The method supports productivity, interpersonal communication and collaborative teamwork.</p>{link("Explore Life Orientations ↗","/services/life-orientations/")}</div></article>'+f'<article class="acg-partnership acg-reveal">{image(SERVICES[1][2],"Innovative Thinking System","acg-partner-mark")}<div><h3>Business Consultants, Inc., Japan</h3><p>ACG is an affiliate of Business Consultants, Inc., Tokyo, Japan for the distribution of the Innovative Thinking System. ITS supports the development and application of superior ideas at critical times.</p>{link("Explore Innovative Thinking System ↗","/services/innovative-thinking-system/")}</div></article>'+f'<article class="acg-partnership acg-reveal">{image(SERVICES[3][2],"Future Fit Collab","acg-partner-mark")}<div><h3>ACG–FutureFit Collab</h3><p>The collaboration combines human-capital expertise with sustainability strategy, coaching, cultural integration and capacity building. FutureFit Collab founder Berend Aanraad is an ACG field expert and partner.</p>{link("Explore sustainable transformation ↗","/services/future-fit-collab/")}</div></article>'+'</div>')
clients=[('Prime Infra.png','Prime Infrastructure Capital'),('Petron.png','Petron Corporation'),('Philippine Airlines.png','Philippine Airlines'),('PITX.png','PITX Terminals'),('Megawide.jpg','Megawide Construction Corporation'),('San Miguel Corporation.png','San Miguel Corporation'),('SYSU INternational.png','Sysu International'),('Citicore Renewable Energy.png','Citicore Renewable Energy Corporation')]
from urllib.parse import quote
partners+=section(heading('Highlighted ACG Clients','Relationships across<br/>industries.','A selection of clients named in the 2026 company profile. These are client organizations, separate from the licensing and collaboration partners above.')+'<div class="acg-client-grid">'+''.join(f'<figure>{image("/reference/images/drive-logos/"+quote(file),label,"acg-client-logo")}<figcaption>{label}</figcaption></figure>' for file,label in clients)+'</div>','acg-section--pale','clients')
partners+=section(heading('FutureFit Global Clients','A global perspective<br/>on sustainable change.','The profile separately names organizations served by FutureFit globally.')+listing(['Philips Healthcare','Dow Chemical','City of Dublin','Cambridge University','IKEA','Ministry of Economic Affairs, Netherlands','World Wildlife Foundation','Technical University Eindhoven'],'acg-program-list')+'<p class="acg-footnote">Client names are drawn from the profile’s “FutureFit Global Clients” list; no project outcomes or endorsements are implied.</p>')
partners+=closing()
routes.append(make_page('/partners/','Partners & Clients','Learn about ACG’s LIFO® licensing, Business Consultants Japan affiliation, FutureFit collaboration and highlighted client organizations.',partners))

# Activities: sufficient historical speaking entries in profile pp34–35, no upcoming calendar invented.
activities=hero('Activities','Sharing ideas.<br/>Advancing practice.','Selected speaking engagements and conferences documented in the 2026 company profile, across leadership, innovation and sustainability.')
gem_events=[('June 2026','Technological Intelligence and Business Strategies (TIBS)','Keynote speaker · AIM Conference Center, Manila'),('2026','PSTD Book, Chapter 10','Co-author · Increasing Productivity through Change Management of Behavioral Preferences using Life Orientations (LIFO®)'),('September–December 2025','NextGen Leaders','Head Coach · San Miguel Corporation'),('October 2025','International Poverty Conference','Keynote speaker · Biliran Island, Naval'),('May 2025','Risk Sustainability Quality Summit','Keynote speaker · Eastern Telecommunication'),('September 2024','National Sales Conference','Keynote speaker · Energy Development Corporation'),('August 2024','Research Presentation','Speaker · Philippine Society for Talent Development'),('April 2024','National Sales Conference','Keynote speaker · Ayala Logistics'),('September 2023','PSTD National Convention','Speaker · Philippine Society for Talent Development'),('August 2023','National Sales Convention','Keynote speaker · Global Pacific, Philippines'),('July 31, 2022','Kanrin-Maru Training Program','Guest speaker · Nagano Prefecture Department of Education, Japan'),('December 1, 2021','Sustainability Seminar','Guest speaker · University of Malaysia, Sabah'),('June 2019','HR Symposium','Speaker · Philippines'),('March 2019','Innovation and Sustainability Summit','Japan'),('2019','Sustainability Conference','Speaker · Manila')]
berend_events=[('September 2025','Philippines Human Resource Group','Keynote speaker · Manila'),('September 2025','Lufthansa Annual Conference','Keynote speaker · Manila'),('May 2025','Life Orientations Global Summit','Keynote speaker · Munich'),('February 2025','IATA Conference','Keynote speaker · Kaatsheuvel'),('September 2024 / March 2025','Ministry of Agriculture and Economic Affairs','Keynote speaker · The Hague'),('2020, 2024, 2025','International Sustainability Summit','Keynote speaker · Manila'),('March 2020','Innovation and Sustainability Conference','Keynote speaker · Japan'),('January 2020','Dutch Housing Associations Summit','Keynote speaker · Utrecht'),('November 2019','International Practitioner Gathering','Keynote speaker · Ottawa'),('September 2019','Sustainable Textiles Conference','Keynote speaker · Ayr, Scotland'),('April 2019','International Polymer Alliance (VinylPlus)','Keynote speaker · Vienna'),('September 2018','Sustainable Brands Barcelona','Keynote speaker')]
for person,events in [('Dr. Gem Brion Zabala',gem_events),('Berend Aanraad',berend_events)]:
    activities+=section(heading('Speaking Engagements & Conferences',person)+'<ol class="acg-event-list">'+''.join(f'<li class="acg-event acg-reveal"><p class="acg-event-date">{date}</p><div><h3>{event}</h3><p>{detail}</p></div></li>' for date,event,detail in events)+'</ol>','acg-section--pale' if person.startswith('Berend') else '')
activities+=closing('Start a conversation with ACG.','For questions about our expertise and learning programs, contact the ACG team.')
routes.append(make_page('/activities/','Activities & Speaking Engagements','Explore ACG’s documented speaking engagements and conferences in leadership, innovation and sustainability from the 2026 company profile.',activities))

# Contact: PDF p2 address + existing homepage email/telephone. No invented hours or response promise.
contact=hero('Contact','Let’s make<br/>things happen.','Tell us about your organization and the people-development challenges you want to address. We’ll use your message to start a conversation about the right support for your team.')
contact+=section(f'<div class="acg-contact-grid"><aside class="acg-contact-details acg-reveal">{eyebrow("Get in Touch")}<h2>Your journey to<br/>success starts here.</h2><p>Connect with ACG Human Capital Solutions, Corp. about training, leadership, organizational development and sustainability.</p><div class="acg-contact-detail"><h3>Email</h3>{link("info@acghumancapital.com","mailto:info@acghumancapital.com")}</div><div class="acg-contact-detail"><h3>Phone</h3>{link("+632-8652-0211","tel:+63286520211")}</div><div class="acg-contact-detail"><h3>Office</h3><address>4F GC Corporate Plaza<br/>No. 150 Legazpi St., Legaspi Village<br/>Makati City, Philippines 1239</address>{link("View location ↗","https://maps.app.goo.gl/kmpkQ7MPASdsHmKT6")}</div></aside><div class="acg-contact-form-panel acg-reveal"><h2>Send us a message.</h2><p class="acg-form-intro">Fields marked with an asterisk (*) are required.</p><div id="acg-contact-form"><p>JavaScript is required for the online form. Please <a href="mailto:info@acghumancapital.com">email info@acghumancapital.com</a> or call +632-8652-0211.</p></div></div></div>')
routes.append(make_page('/contact/','Contact Us','Contact ACG Human Capital Solutions in Makati for training, leadership and organization development. Send a message or reach us by email and phone.',contact,True))

# A genuine not-found document; unsupported pages are not silently served Home.
not_found = '<section class="acg-section acg-hero"><div class="acg-container">'+eyebrow('Page not found')+'<h1>This page is<br/>not available.</h1><p class="acg-lead">Please use our navigation to find the company information, services or contact details you need.</p>'+button('Return Home','/')+'</div></section>'
make_page('/404.html','Page Not Found','This page is not available. Return to the ACG homepage or browse our supported pages.',not_found)
# This generated HTML is a 404-only response, not a normal manifest route.
(CLIENT/'public'/'manus-routes.json').write_text(json.dumps({'routes':routes},indent=2)+'\n')
print(f'Generated {len(routes)-1} supported pages and updated shared navigation.')
