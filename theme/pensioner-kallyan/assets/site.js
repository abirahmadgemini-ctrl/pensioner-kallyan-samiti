(function () {
    'use strict';

    /* Ensure site title / logo / tagline always navigate to site home cleanly */
    document.querySelectorAll('.site-header .brand a[href=""], .footer-brand a[href=""]').forEach((a) => {
        a.setAttribute('href', '/');
    });
    const brandTagline = document.querySelector('.site-header .brand-tagline');
    const brandTitleLink = document.querySelector('.site-header .wp-block-site-title a');
    if (brandTagline && brandTitleLink) {
        brandTagline.style.cursor = 'pointer';
        brandTagline.addEventListener('click', () => {
            window.location.href = brandTitleLink.getAttribute('href') || '/';
        });
    }

    /* ======================================================================
       1. Auto-Advancing Multi-Slide Hero Cover (no 1,2,3 buttons)
       ====================================================================== */
    document.querySelectorAll('.pks-hero-slider').forEach((slider) => {
        const slides = Array.from(slider.querySelectorAll(':scope > .wp-block-cover'));
        if (slides.length <= 1) return;

        let active = 0;
        let timer = null;
        const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        slider.classList.add('is-enhanced');

        function goTo(index) {
            active = index;
            slides.forEach((s, i) => {
                const isCurrent = i === active;
                s.classList.toggle('is-active', isCurrent);
                s.setAttribute('aria-hidden', isCurrent ? 'false' : 'true');
            });
        }

        function start() {
            if (reducedMotion || document.documentElement.classList.contains('pks-a11y-no-anim')) return;
            stop();
            timer = window.setInterval(() => goTo((active + 1) % slides.length), 5500);
        }

        function stop() {
            if (timer) {
                window.clearInterval(timer);
                timer = null;
            }
        }

        slider.addEventListener('mouseenter', stop);
        slider.addEventListener('mouseleave', start);
        slider.addEventListener('focusin', stop);
        slider.addEventListener('focusout', start);

        goTo(0);
        start();
    });

    /* ======================================================================
       1b. Mega-Menu Hover-Intent (keeps dropdown open while moving cursor down)
       ====================================================================== */
    const navItems = Array.from(document.querySelectorAll('.primary-nav > .wp-block-navigation__container > .wp-block-navigation-item.has-child'));
    let closeTimer = null;
    function closeAllSubmenus(except) {
        navItems.forEach((item) => {
            if (item !== except) item.classList.remove('is-pks-open');
        });
    }
    navItems.forEach((item) => {
        item.addEventListener('mouseenter', () => {
            if (window.innerWidth <= 960) return;
            if (closeTimer) {
                window.clearTimeout(closeTimer);
                closeTimer = null;
            }
            closeAllSubmenus(item);
            item.classList.add('is-pks-open');
        });
        item.addEventListener('mouseleave', () => {
            if (window.innerWidth <= 960) return;
            closeTimer = window.setTimeout(() => {
                item.classList.remove('is-pks-open');
            }, 220);
        });
    });

    /* ======================================================================
       2. Full Accessibility Adjustments Drawer (Content, Color, Orientation)
       ====================================================================== */
    const A11Y_KEY = 'pks_a11y_prefs_v1';
    const defaultPrefs = {
        fontStep: 0,
        lineStep: 0,
        cursorStep: 0,
        readable: false,
        spacing: false,
        align: false,
        weight: false,
        warmReading: false,
        lightContrast: false,
        highContrast: false,
        monochrome: false,
        readingLine: false,
        readingMask: false,
        hideImgs: false,
        highlightLinks: false,
        stopAnim: false
    };

    let prefs = { ...defaultPrefs };
    try {
        const stored = JSON.parse(localStorage.getItem(A11Y_KEY) || 'null');
        if (stored && typeof stored === 'object') {
            prefs = { ...defaultPrefs, ...stored };
            if (stored.cursor && !stored.cursorStep) prefs.cursorStep = 2;
        }
    } catch (e) {}

    const readingLineEl = document.createElement('div');
    readingLineEl.className = 'pks-reading-line';
    const readingMaskEl = document.createElement('div');
    readingMaskEl.className = 'pks-reading-mask';
    document.body.append(readingLineEl, readingMaskEl);

    const DISPLAY_ICON_SVG = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="2.75" fill="#96D8EB" stroke="currentColor"/><path d="M5 19.5h14" stroke="#96D8EB" stroke-width="1.8"/></svg>';
    document.querySelectorAll('.pks-a11y-icon').forEach((el) => {
        el.innerHTML = DISPLAY_ICON_SVG;
    });

    const fab = document.createElement('button');
    fab.type = 'button';
    fab.className = 'pks-a11y-fab';
    fab.setAttribute('aria-label', 'Display and Reading Options');
    fab.setAttribute('title', 'Display, Cursor & Reading Options');
    fab.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="2.75" fill="#96D8EB" stroke="currentColor"/><path d="M5 19.5h14" stroke="#96D8EB" stroke-width="1.8"/></svg>';

    const drawer = document.createElement('aside');
    drawer.className = 'pks-a11y-drawer';
    drawer.hidden = true;
    drawer.setAttribute('aria-label', 'Display & Reading Adjustments');
    drawer.innerHTML = `
      <div class="pks-a11y-header">
        <h2 style="display:flex;align-items:center;gap:0.5rem;"><span class="pks-a11y-icon" style="width:28px;height:28px;border-radius:8px;">${DISPLAY_ICON_SVG}</span><span>Display &amp; Reading Tools</span></h2>
        <button type="button" class="pks-a11y-close" aria-label="Close display panel">✕</button>
      </div>
      <div class="pks-a11y-body">
        <div class="pks-a11y-card">
          <h3>Senior Reading &amp; Cursor</h3>
          <div class="pks-a11y-stepper">
            <span>Cursor Size (কার্সর)</span>
            <div class="pks-a11y-step-btns">
              <button type="button" data-step="cursor" data-dir="-1" aria-label="Decrease cursor size">−</button>
              <span data-val="cursor">Default</span>
              <button type="button" data-step="cursor" data-dir="1" aria-label="Increase cursor size">+</button>
            </div>
          </div>
          <div class="pks-a11y-stepper">
            <span>Font Size</span>
            <div class="pks-a11y-step-btns">
              <button type="button" data-step="font" data-dir="-1" aria-label="Decrease font size">−</button>
              <span data-val="font">Default</span>
              <button type="button" data-step="font" data-dir="1" aria-label="Increase font size">+</button>
            </div>
          </div>
          <div class="pks-a11y-stepper">
            <span>Line Height</span>
            <div class="pks-a11y-step-btns">
              <button type="button" data-step="line" data-dir="-1" aria-label="Decrease line height">−</button>
              <span data-val="line">Default</span>
              <button type="button" data-step="line" data-dir="1" aria-label="Increase line height">+</button>
            </div>
          </div>
          <div class="pks-a11y-grid">
            <button type="button" class="pks-a11y-mod" data-toggle="readable"><span>A</span>Readable Font</button>
            <button type="button" class="pks-a11y-mod" data-toggle="spacing"><span>&#8596;</span>Letter Spacing</button>
            <button type="button" class="pks-a11y-mod" data-toggle="align"><span>&#8801;</span>Align Left</button>
            <button type="button" class="pks-a11y-mod" data-toggle="weight"><span>B</span>Font Weight</button>
          </div>
        </div>
        <div class="pks-a11y-card">
          <h3>Color Modules (Senior Eye Care)</h3>
          <div class="pks-a11y-grid">
            <button type="button" class="pks-a11y-mod" data-toggle="warmReading"><span>&#9749;</span>Warm Cream</button>
            <button type="button" class="pks-a11y-mod" data-toggle="lightContrast"><span>&#9788;</span>Light Contrast</button>
            <button type="button" class="pks-a11y-mod" data-toggle="highContrast"><span>&#9680;</span>High Contrast</button>
            <button type="button" class="pks-a11y-mod" data-toggle="monochrome"><span>&#9681;</span>Monochrome</button>
          </div>
        </div>
        <div class="pks-a11y-card">
          <h3>Orientation Modules</h3>
          <div class="pks-a11y-grid">
            <button type="button" class="pks-a11y-mod" data-toggle="readingLine"><span>&#8213;</span>Reading Line</button>
            <button type="button" class="pks-a11y-mod" data-toggle="readingMask"><span>&#9645;</span>Reading Mask</button>
            <button type="button" class="pks-a11y-mod" data-toggle="hideImgs"><span>&#9744;</span>Hide Images</button>
            <button type="button" class="pks-a11y-mod" data-toggle="highlightLinks"><span>&#128279;</span>Highlight Links</button>
            <button type="button" class="pks-a11y-mod" data-toggle="stopAnim"><span>&#8856;</span>Stop Animations</button>
          </div>
        </div>
        <div class="pks-a11y-card">
          <h3>Skip To Content</h3>
          <select class="pks-a11y-skip" aria-label="Skip to section">
            <option value="">Choose section...</option>
            <option value="main">Main Content</option>
            <option value=".navigation-bar">Main Navigation</option>
            <option value="footer">Footer</option>
          </select>
        </div>
        <button type="button" class="pks-a11y-reset">Reset Settings</button>
      </div>
    `;
    document.body.append(fab, drawer);

    function applyPrefs() {
        const html = document.documentElement;
        html.style.fontSize = prefs.fontStep === 0 ? '' : `${100 + prefs.fontStep * 8}%`;
        document.body.style.lineHeight = prefs.lineStep === 0 ? '' : String((1.68 + prefs.lineStep * 0.2).toFixed(2));

        const fontLabel = drawer.querySelector('[data-val="font"]');
        const lineLabel = drawer.querySelector('[data-val="line"]');
        const cursorLabel = drawer.querySelector('[data-val="cursor"]');
        const cursorNames = ['Default', '36px', '48px', '64px'];
        if (fontLabel) fontLabel.textContent = prefs.fontStep === 0 ? 'Default' : `${100 + prefs.fontStep * 8}%`;
        if (lineLabel) lineLabel.textContent = prefs.lineStep === 0 ? 'Default' : `${(1.68 + prefs.lineStep * 0.2).toFixed(1)}x`;
        if (cursorLabel) cursorLabel.textContent = cursorNames[prefs.cursorStep] || 'Default';

        html.classList.toggle('pks-a11y-readable', prefs.readable);
        html.classList.toggle('pks-a11y-cursor-1', prefs.cursorStep === 1);
        html.classList.toggle('pks-a11y-cursor-2', prefs.cursorStep === 2);
        html.classList.toggle('pks-a11y-cursor-3', prefs.cursorStep === 3);
        html.classList.toggle('pks-a11y-spacing', prefs.spacing);
        html.classList.toggle('pks-a11y-align', prefs.align);
        html.classList.toggle('pks-a11y-weight', prefs.weight);
        html.classList.toggle('pks-a11y-warm-reading', prefs.warmReading);
        html.classList.toggle('pks-a11y-light-contrast', prefs.lightContrast);
        html.classList.toggle('pks-a11y-high-contrast', prefs.highContrast);
        html.classList.toggle('pks-a11y-monochrome', prefs.monochrome);
        html.classList.toggle('pks-a11y-hide-imgs', prefs.hideImgs);
        html.classList.toggle('pks-a11y-links', prefs.highlightLinks);
        html.classList.toggle('pks-a11y-no-anim', prefs.stopAnim);

        readingLineEl.style.display = prefs.readingLine ? 'block' : 'none';
        readingMaskEl.style.display = prefs.readingMask ? 'block' : 'none';

        drawer.querySelectorAll('[data-toggle]').forEach((btn) => {
            btn.classList.toggle('is-on', !!prefs[btn.dataset.toggle]);
        });

        try {
            localStorage.setItem(A11Y_KEY, JSON.stringify(prefs));
        } catch (e) {}
    }

    window.addEventListener('mousemove', (e) => {
        if (prefs.readingLine) readingLineEl.style.top = `${e.clientY}px`;
        if (prefs.readingMask) readingMaskEl.style.setProperty('--mask-y', `${e.clientY}px`);
    });

    function toggleDrawer(forceOpen) {
        const willOpen = typeof forceOpen === 'boolean' ? forceOpen : drawer.hidden;
        drawer.hidden = !willOpen;
        document.querySelectorAll('[data-pks-a11y-open]').forEach((b) => b.setAttribute('aria-expanded', willOpen ? 'true' : 'false'));
    }

    fab.addEventListener('click', () => toggleDrawer());
    document.querySelectorAll('[data-pks-a11y-open]').forEach((btn) => btn.addEventListener('click', () => toggleDrawer()));
    drawer.querySelector('.pks-a11y-close').addEventListener('click', () => toggleDrawer(false));

    drawer.querySelectorAll('[data-step]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const dir = parseInt(btn.dataset.dir, 10);
            if (btn.dataset.step === 'font') prefs.fontStep = Math.max(-2, Math.min(4, prefs.fontStep + dir));
            if (btn.dataset.step === 'line') prefs.lineStep = Math.max(-1, Math.min(4, prefs.lineStep + dir));
            if (btn.dataset.step === 'cursor') prefs.cursorStep = Math.max(0, Math.min(3, prefs.cursorStep + dir));
            applyPrefs();
        });
    });

    drawer.querySelectorAll('[data-toggle]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const key = btn.dataset.toggle;
            if (['warmReading', 'lightContrast', 'highContrast'].includes(key) && !prefs[key]) {
                prefs.warmReading = false;
                prefs.lightContrast = false;
                prefs.highContrast = false;
            }
            prefs[key] = !prefs[key];
            applyPrefs();
        });
    });

    drawer.querySelector('.pks-a11y-skip').addEventListener('change', (e) => {
        const sel = e.target.value;
        if (!sel) return;
        const target = document.querySelector(sel);
        if (target) {
            target.setAttribute('tabindex', '-1');
            target.scrollIntoView({ behavior: 'smooth' });
            target.focus({ preventScroll: true });
        }
        toggleDrawer(false);
        e.target.value = '';
    });

    drawer.querySelector('.pks-a11y-reset').addEventListener('click', () => {
        prefs = { ...defaultPrefs };
        applyPrefs();
    });

    applyPrefs();

    /* ======================================================================
       3. Functional Live Site Search (Works in WordPress AND Static Pages)
       ====================================================================== */
    let searchIndex = null;
    async function getSearchIndex() {
        if (searchIndex) return searchIndex;
        const candidates = [
            window.pksSiteConfig && window.pksSiteConfig.searchIndexUrl,
            '/wp-content/themes/pensioner-kallyan/assets/search-index.json',
            '/search-index.json'
        ].filter(Boolean);
        for (const url of candidates) {
            try {
                const res = await fetch(url);
                if (res.ok) {
                    searchIndex = await res.json();
                    return searchIndex;
                }
            } catch (e) {}
        }
        return [];
    }

    const rafter = document.querySelector('.header-rafter');
    let searchPanel = null;
    if (rafter) {
        searchPanel = document.createElement('div');
        searchPanel.className = 'pks-search-panel';
        searchPanel.hidden = true;
        rafter.appendChild(searchPanel);
    }

    async function runSearch(query, targetPanel) {
        const q = (query || '').trim().toLowerCase();
        if (!q || !targetPanel) {
            if (targetPanel) targetPanel.hidden = true;
            return;
        }
        const items = await getSearchIndex();
        const matches = items.filter((item) => {
            const hay = `${item.title} ${item.summary} ${item.type}`.toLowerCase();
            return hay.includes(q);
        }).slice(0, 8);

        const lang = localStorage.getItem('pks_ui_lang') === 'bn' ? 'bn' : 'en';
        const headerTxt = lang === 'bn'
            ? `"${query}"-এর ফলাফল (${matches.length}টি)`
            : `Search results for "${query}" (${matches.length})`;

        let html = `<div class="pks-search-head"><span>${headerTxt}</span><button type="button" class="pks-search-close" aria-label="Close search">✕</button></div>`;
        if (!matches.length) {
            html += `<p style="margin:0.5rem 0;font-size:0.9rem;">${lang === 'bn' ? 'কোনো তথ্য পাওয়া যায়নি। "gratuity", "medical", "pension", অথবা "member" লিখে চেষ্টা করুন।' : 'No matches found. Try searching "gratuity", "medical", "20,000", or "member".'}</p>`;
        } else {
            matches.forEach((m) => {
                html += `<a class="pks-search-item" href="${m.url}"><span class="pks-search-badge">${m.type}</span><span class="pks-search-title">${m.title}</span><span class="pks-search-summary">${m.summary}</span></a>`;
            });
        }
        targetPanel.innerHTML = html;
        targetPanel.hidden = false;
        const closeBtn = targetPanel.querySelector('.pks-search-close');
        if (closeBtn) closeBtn.addEventListener('click', () => { targetPanel.hidden = true; });
    }

    document.querySelectorAll('.wp-block-search').forEach((form) => {
        const input = form.querySelector('input[type="search"]');
        if (!input) return;
        input.addEventListener('input', () => {
            if (searchPanel && input.value.trim().length >= 2) {
                runSearch(input.value, searchPanel);
            } else if (searchPanel && !input.value.trim()) {
                searchPanel.hidden = true;
            }
        });
        form.addEventListener('submit', (e) => {
            if (searchPanel && input.value.trim()) {
                e.preventDefault();
                runSearch(input.value, searchPanel);
                searchPanel.scrollIntoView({ block: 'nearest' });
            }
        });
    });

    document.addEventListener('click', (e) => {
        if (searchPanel && !searchPanel.hidden && rafter && !rafter.contains(e.target)) {
            searchPanel.hidden = true;
        }
    });

    /* ======================================================================
       4. Interactive Filter Pills (10 Demands & District Branches)
       ====================================================================== */
    document.querySelectorAll('[data-pks-filter-group]').forEach((group) => {
        const buttons = Array.from(group.querySelectorAll('.pks-filter-pill'));
        const container = group.parentElement;
        const items = Array.from(container.querySelectorAll('.agenda-list .wp-block-post, .pks-branch-card'));
        if (!buttons.length || !items.length) return;

        buttons.forEach((btn) => {
            btn.addEventListener('click', () => {
                const filter = btn.dataset.filter;
                buttons.forEach((b) => b.classList.toggle('is-active', b === btn));
                items.forEach((el) => {
                    if (filter === 'all') {
                        el.style.display = '';
                        return;
                    }
                    const txt = el.textContent.toLowerCase();
                    const match = filter.split(',').some((kw) => txt.includes(kw.trim()));
                    el.style.display = match ? '' : 'none';
                });
            });
        });
    });

    /* ======================================================================
       5. Comprehensive EN <-> বাংলা Bilingual Toggle (+ Google Translate Hook)
       ====================================================================== */
    const BN_MAP = {
        '10-Point Charter': '১০ দফা সনদ',
        'Membership': 'সদস্যপদ',
        'Member Profiles': 'সদস্য প্রোফাইল',
        'News & Notices': 'সংবাদ ও নোটিশ',
        'Leaflet & Resources': 'লিফলেট ও রিসোর্স',
        'About & Contact': 'পরিচিতি ও যোগাযোগ',
        'Join': 'সদস্য হোন',
        'Members': 'সদস্যবৃন্দ',
        'Contact': 'যোগাযোগ',
        'Display & Reading': 'সহজপাঠ্যতা',
        'Accessibility': 'সহজপাঠ্যতা',
        'All 10 Demands Overview': '১০ দফা দাবির সারসংক্ষেপ',
        '01. Return 50% Gratuity': '০১. কর্তনকৃত ৫০% আনুতোষিক ফেরৎ',
        '02. Pension Rules 1994': '০২. পেনশনবিধি-১৯৯৪ পুনরায় চালু',
        '03. Commutation Tk 350': '০৩. আনুতোষিক হার ৩৫০/- টাকা',
        '04. Minimum Pension Tk 20,000': '০৪. সর্বনিম্ন পেনশন ২০,০০০/- টাকা',
        '05. Senior Ration (Age 60+)': '০৫. সিনিয়র সিটিজেন রেশন (৬০+)',
        '06. 20-Year Family Pension': '০৬. ২০ বছরের পারিবারিক পেনশন',
        '07. 3-Generation Special Cases': '০৭. বিশেষ ক্ষেত্রে ৩ প্রজন্ম পেনশন',
        '08. Medical Allowance Tk 15,000': '০৮. চিকিৎসা ভাতা ১৫,০০০/- টাকা',
        '09. Surviving Spouse Support': '০৯. দ্বিতীয় স্ত্রী/স্বামীর পেনশন',
        '10. Senior Travel & Dignity': '১০. প্রবীণ নাগরিকের বিশেষ মর্যাদা',
        'Dedicated Ministry Proposal': 'স্বতন্ত্র মন্ত্রণালয়ের প্রস্তাব',
        'Online Membership Application': 'অনলাইন সদস্যপদ আবেদন',
        'Membership Guide & Rules': 'সদস্যপদ নির্দেশিকা ও নিয়মাবলি',
        'Member Benefits & Welfare': 'সদস্য সুবিধা ও কল্যাণ',
        'Volunteer & Organise': 'স্বেচ্ছাসেবক ও সাংগঠনিক কার্যক্রম',
        'Approved Member Profiles': 'অনুমোদিত সদস্য প্রোফাইল',
        'Executive Committee': 'কার্যকরী কমিটি',
        'District & Divisional Branches': 'জেলা ও বিভাগীয় শাখা',
        'National Pension Day (27 June)': 'জাতীয় পেনশন দিবস (২৭ জুন)',
        'Featured News & Campaigns': 'প্রধান সংবাদ ও কার্যক্রম',
        'Official Notices & Circulars': 'অফিসিয়াল নোটিশ ও পরিপত্র',
        'Seminars & General Meetings': 'সেমিনার ও সাধারণ সভা',
        'Original Bengali Leaflet': 'মূল বাংলা লিফলেট',
        'Policy Briefs & Circulars': 'নীতিমালা ও পরিপত্র সারসংক্ষেপ',
        'Documents & Downloads': 'নথিপত্র ও ডাউনলোড',
        'Frequently Asked Questions': 'সচরাচর জিজ্ঞাসিত প্রশ্ন',
        'About the Association': 'সমিতি সম্পর্কে',
        'Governance & Registration': 'পরিচালনা ও সমাজসেবা নিবন্ধন',
        'Contact & Office Bearers': 'যোগাযোগ ও দায়িত্বশীলবৃন্দ',
        'Privacy Policy': 'গোপনীয়তা নীতি',
        'Terms & Conditions': 'শর্তাবলি',
        'Explore our 10 demands': 'আমাদের ১০ দফা দাবি দেখুন',
        'Become a member': 'সদস্য হোন',
        'Read principal demand': 'প্রধান দাবি পড়ুন',
        'Meet the committee': 'কার্যকরী কমিটি দেখুন',
        'Ministry proposal': 'স্বতন্ত্র মন্ত্রণালয় প্রস্তাব',
        'Original Bengali leaflet': 'মূল বাংলা লিফলেট দেখুন',
        'Return the deducted 50% of gratuity': 'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ চাই',
        'What we are proposing': 'আমাদের প্রস্তাবনা দেখুন',
        'View Bengali leaflet': 'বাংলা লিফলেট দেখুন',
        'Featured news': 'প্রধান সংবাদ',
        'View latest news': 'সব সংবাদ দেখুন',
        'Read article': 'বিস্তারিত পড়ুন',
        'Read details': 'বিস্তারিত দেখুন',
        'Membership guide': 'সদস্যপদ নির্দেশিকা',
        'Frequently asked questions': 'সচরাচর জিজ্ঞাসিত প্রশ্ন',
        'Our 10-point charter': 'আমাদের ১০ দফা সনদ',
        'Explore priorities': 'অগ্রাধিকার দেখুন',
        'District branches & committee': 'জেলা শাখা ও কমিটি',
        'View branches': 'শাখাসমূহ দেখুন',
        'Publications & Bengali leaflet': 'প্রকাশনা ও বাংলা লিফলেট',
        'Browse publications': 'প্রকাশনা দেখুন',
        'Latest official notices': 'সর্বশেষ নোটিশসমূহ',
        'View all notices': 'সব নোটিশ দেখুন',
        'Stay informed': 'সর্বশেষ তথ্য জানুন',
        'Quick links': 'গুরুত্বপূর্ণ লিংক',
        'Our ten demands': 'আমাদের ১০ দফা দাবি',
        'Member profiles directory': 'সদস্য প্রোফাইল ডিরেক্টরি',
        'District & divisional branches': 'জেলা ও বিভাগীয় শাখা',
        'Publications & downloads': 'প্রকাশনা ও ডাউনলোড',
        'Apply for membership': 'সদস্যপদের জন্য আবেদন করুন',
        'View profile': 'প্রোফাইল দেখুন',
        'About the association': 'সমিতি সম্পর্কে',
        'Member profiles': 'সদস্য প্রোফাইল',
        'Executive committee': 'কার্যকরী কমিটি',
        'Protecting pensioners’ dignity across Bangladesh': 'বাংলাদেশ জুড়ে পেনশনারদের মর্যাদা সুরক্ষায়',
        'Uniting retired officers & employees nationwide': 'সারা দেশের অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের ঐক্যবদ্ধ কণ্ঠস্বর',
        'Safeguarding families & senior citizens': 'পরিবার ও প্রবীণ নাগরিকদের সুরক্ষায় আমাদের অঙ্গীকার',
        'Stand with retired colleagues nationwide': 'সারা দেশের অবসরপ্রাপ্ত সহকর্মীদের সাথে যুক্ত হোন',
        'Approved members across 64 districts': '৬৪ জেলার অনুমোদিত সদস্যবৃন্দ',
        'A collective national voice advocating for the return of deducted 50% gratuity, fair pension rules, healthcare security, and dignified retirement.': 'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ, ন্যায্য পেনশন বিধি, চিকিৎসা নিরাপত্তা ও মর্যাদাপূর্ণ অবসরের দাবিতে একটি সম্মিলিত জাতীয় কণ্ঠস্বর।',
        'Our founding leaflet calls for returning the remaining 50% of deducted gratuity or adding an equivalent 50% pension adjustment, restoring 10-year eligibility, and paying pre-2017 arrears from July 1, 2017.': 'আমাদের মূল লিফলেটে কর্তনকৃত অবশিষ্ট ৫০% আনুতোষিক ফেরৎ অথবা সমপরিমাণ ৫০% পেনশন বৃদ্ধি, ১০ বছর পর পেনশন পুনর্বহাল এবং ০১/০৭/২০১৭ থেকে বকেয়া পরিশোধের দাবি জানানো হয়েছে।',
        'Join retired civil servants, autonomous body retirees, corporate pensioners, and family pension recipients working together for financial security and senior dignity.': 'সরকারি, আধাসরকারি, স্বায়ত্তশাসিত ও কর্পোরেট অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারী এবং পারিবারিক পেনশনভোগীদের আর্থিক নিরাপত্তা ও মর্যাদা প্রতিষ্ঠায় যুক্ত হোন।',
        'What is the Pensioners Welfare Association, Bangladesh?': 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ কী?',
        'What is the headline demand in the 10-point charter?': '১০ দফা সনদের প্রধান দাবিটি কী?',
        'What minimum pension and medical allowance are proposed?': 'সর্বনিম্ন পেনশন ও চিকিৎসা ভাতা কত প্রস্তাব করা হয়েছে?',
        'Who can apply for membership?': 'কারা সদস্যপদের জন্য আবেদন করতে পারবেন?',
        'Why does the association propose 27 June as National Pension Day?': 'কেন ২৭ জুনকে জাতীয় পেনশন দিবস হিসেবে ঘোষণার দাবি করা হয়েছে?',
        'Become a member of Pensioners Welfare Association': 'পেনশনার কল্যাণ সমিতি, বাংলাদেশের সদস্য হোন',
        '1. Personal & Contact Details': '১. ব্যক্তিগত ও যোগাযোগের তথ্য',
        '2. Pension & Public Profile Details': '২. পেনশন ও প্রোফাইলের তথ্য',
        '3. Review & Submit': '৩. যাচাই ও আবেদন জমা'
    };

    const langButtons = Array.from(document.querySelectorAll('[data-pks-lang]'));
    const textTargets = [];

    function collectTargets() {
        const selectors = [
            '.primary-nav a',
            '.primary-nav .wp-block-navigation-item__label',
            '.header-cta-pills a',
            '.pks-a11y-toggle [data-pks-t]',
            '.hero-content h1',
            '.hero-content h2',
            '.hero-content p:not(.eyebrow)',
            '.hero-content .wp-block-button__link',
            '.pks-promo-inner h2',
            '.pks-promo-inner p:not(.eyebrow)',
            '.pks-promo-inner .wp-block-button__link',
            '.section-heading h2',
            '.section-heading .wp-block-button__link',
            '.cards .wp-block-post-excerpt__more-link',
            '.pks-faq-band h2',
            '.pks-faq-band summary',
            '.resource-grid h3',
            '.resource-grid .wp-block-button__link',
            '.footer-main-cols h3',
            '.footer-main-cols a',
            '.footer-cta-row .wp-block-button__link',
            '.subpage-cover-content h1',
            '.pks-membership-head h2',
            '.pks-steps .pks-step-label'
        ];
        document.querySelectorAll(selectors.join(', ')).forEach((el) => {
            if (!el.dataset.pksEnHtml) {
                el.dataset.pksEnHtml = el.innerHTML;
                el.dataset.pksEnText = el.textContent.replace(/\s+/g, ' ').trim();
            }
            textTargets.push(el);
        });
    }

    function applyLanguage(lang) {
        if (!textTargets.length) collectTargets();
        document.documentElement.lang = lang === 'bn' ? 'bn' : 'en-US';

        textTargets.forEach((el) => {
            if (lang === 'en') {
                el.innerHTML = el.dataset.pksEnHtml;
                return;
            }
            const key = el.dataset.pksEnText;
            if (BN_MAP[key]) {
                el.textContent = BN_MAP[key];
            }
        });

        document.querySelectorAll('.header-search-pill input[type="search"], .footer-search-pill input[type="search"]').forEach((input) => {
            if (!input.dataset.pksEnPlaceholder) input.dataset.pksEnPlaceholder = input.placeholder;
            input.placeholder = lang === 'bn' ? 'দাবি, নোটিশ বা সংবাদ খুঁজুন...' : input.dataset.pksEnPlaceholder;
        });

        langButtons.forEach((btn) => {
            const active = btn.dataset.pksLang === lang;
            btn.classList.toggle('is-active', active);
            btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        });

        try {
            localStorage.setItem('pks_ui_lang', lang);
        } catch (e) {}
    }

    if (langButtons.length) {
        langButtons.forEach((btn) => btn.addEventListener('click', () => applyLanguage(btn.dataset.pksLang)));
        try {
            if (localStorage.getItem('pks_ui_lang') === 'bn') applyLanguage('bn');
        } catch (e) {}
    }
})();
