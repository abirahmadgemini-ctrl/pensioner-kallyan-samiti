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
       1. Auto-Advancing Multi-Slide Hero Cover (Swipe Gesture + Minimal Dots)
       ====================================================================== */
    document.querySelectorAll('.pks-hero-slider').forEach((slider) => {
        const slides = Array.from(slider.querySelectorAll(':scope > .wp-block-cover'));
        if (slides.length <= 1) return;

        let active = 0;
        let timer = null;
        const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        slider.classList.add('is-enhanced');

        const ctrlBar = document.createElement('div');
        ctrlBar.className = 'pks-hero-controls';
        ctrlBar.setAttribute('aria-label', 'স্লাইড নিয়ন্ত্রণ');

        const prevBtn = document.createElement('button');
        prevBtn.type = 'button';
        prevBtn.className = 'pks-hero-arrow';
        prevBtn.setAttribute('aria-label', 'পূর্ববর্তী স্লাইড');
        prevBtn.textContent = '‹';

        const dotsWrap = document.createElement('div');
        dotsWrap.className = 'pks-hero-dots';

        const dotBtns = slides.map((_, idx) => {
            const dot = document.createElement('button');
            dot.type = 'button';
            dot.className = 'pks-hero-dot is-dot-pill';
            dot.setAttribute('aria-label', `স্লাইড ${idx + 1}`);
            dot.addEventListener('click', () => {
                goTo(idx);
                start();
            });
            dotsWrap.appendChild(dot);
            return dot;
        });

        const nextBtn = document.createElement('button');
        nextBtn.type = 'button';
        nextBtn.className = 'pks-hero-arrow';
        nextBtn.setAttribute('aria-label', 'পরবর্তী স্লাইড');
        nextBtn.textContent = '›';

        ctrlBar.append(prevBtn, dotsWrap, nextBtn);
        slider.appendChild(ctrlBar);

        function goTo(index) {
            active = (index + slides.length) % slides.length;
            slides.forEach((s, i) => {
                const isCurrent = i === active;
                s.classList.toggle('is-active', isCurrent);
                s.setAttribute('aria-hidden', isCurrent ? 'false' : 'true');
            });
            dotBtns.forEach((dot, i) => {
                dot.classList.toggle('is-active', i === active);
                dot.setAttribute('aria-current', i === active ? 'true' : 'false');
            });
        }

        prevBtn.addEventListener('click', () => {
            goTo(active - 1);
            start();
        });
        nextBtn.addEventListener('click', () => {
            goTo(active + 1);
            start();
        });

        let hTouchX = 0;
        let hTouchY = 0;
        let hSwiping = false;
        slider.addEventListener('touchstart', (e) => {
            if (!e.touches || !e.touches[0]) return;
            if (e.target && e.target.closest && e.target.closest('input, select, textarea, button, a, .pks-hero-form-card')) return;
            hTouchX = e.touches[0].clientX;
            hTouchY = e.touches[0].clientY;
            hSwiping = true;
            stop();
        }, { passive: true });
        slider.addEventListener('touchend', (e) => {
            if (!hSwiping || !e.changedTouches || !e.changedTouches[0]) return;
            hSwiping = false;
            const dx = e.changedTouches[0].clientX - hTouchX;
            const dy = e.changedTouches[0].clientY - hTouchY;
            if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.15) {
                goTo(dx < 0 ? active + 1 : active - 1);
            }
            start();
        }, { passive: true });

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
       1a. Active Page Top-Menu Highlight (.is-pks-current)
       ====================================================================== */
    const normPath = (raw) => {
        try {
            const u = new URL(raw, window.location.origin);
            let p = u.pathname.replace(/\/+$/, '') || '/';
            return p === '/' ? '/' : p + '/';
        } catch (e) {
            return '';
        }
    };
    const curPath = normPath(window.location.href);
    if (curPath && curPath !== '/') {
        const topNavItems = Array.from(document.querySelectorAll('.primary-nav .wp-block-navigation__container > .wp-block-navigation-item'));
        let matched = false;
        topNavItems.forEach((li) => {
            const links = Array.from(li.querySelectorAll('a[href]'));
            const hit = links.find((a) => normPath(a.getAttribute('href')) === curPath);
            if (hit) {
                li.classList.add('is-pks-current');
                hit.classList.add('is-pks-current-link');
                matched = true;
            }
        });
        if (curPath === '/membership/') {
            const cta = document.querySelector('.pks-header-membership-cta');
            if (cta) cta.classList.add('is-pks-current');
        }
        if (!matched) {
            const fallbackParent =
                curPath.startsWith('/demand/') ? '/about/' :
                curPath.startsWith('/profile/') || curPath.startsWith('/member-group/') || curPath.startsWith('/city-corporation') || curPath.startsWith('/divisional-committees') ? '/committee/' :
                curPath.startsWith('/updates/') || curPath.startsWith('/news/') || curPath.startsWith('/notices/') ? '/publications/' :
                curPath.startsWith('/gallery') ? '/photo-gallery/' : '';
            if (fallbackParent) {
                topNavItems.forEach((li) => {
                    const hasMatch = Array.from(li.querySelectorAll('a[href]')).some(
                        (a) => normPath(a.getAttribute('href')) === fallbackParent
                    );
                    if (hasMatch) {
                        li.classList.add('is-pks-current');
                    }
                });
            }
        }
    }

    /* ======================================================================
       1b. Dropdown-Only Top Parents (Hover-Intent + Toggle Click, No Page Navigation)
       ====================================================================== */
    const navItems = Array.from(document.querySelectorAll('.primary-nav .wp-block-navigation__container > .wp-block-navigation-item.has-child'));
    let closeTimer = null;

    function resetSubmenuBounds(menu) {
        if (!menu) return;
        menu.classList.remove('pks-submenu-scrollable');
        ['top', 'bottom', 'left', 'right', 'inset-inline-start', 'inset-inline-end', 'max-height', 'overflow-y'].forEach((prop) => {
            menu.style.removeProperty(prop);
        });
    }

    function fitSubmenuToViewport(parentLi, menu, isNested) {
        if (!parentLi || !menu || window.innerWidth <= 960) return;
        resetSubmenuBounds(menu);

        window.requestAnimationFrame(() => {
            if (!parentLi || !menu || window.innerWidth <= 960) return;
            const margin = 12;
            const vw = document.documentElement.clientWidth;
            const vh = document.documentElement.clientHeight;
            const parentRect = parentLi.getBoundingClientRect();
            const menuWidth = menu.offsetWidth || menu.getBoundingClientRect().width || 240;
            const menuHeight = menu.scrollHeight || menu.getBoundingClientRect().height || 180;
            if (menuHeight < 20) return;

            if (isNested) {
                const isRtlMenu = Boolean(parentLi.closest('.wp-block-navigation__container > .wp-block-navigation-item:nth-last-child(-n+2)'));
                const preferLeft = isRtlMenu;
                const canFitRight = parentRect.right + 6 + menuWidth <= vw - margin;
                const canFitLeft = parentRect.left - 6 - menuWidth >= margin;

                if (preferLeft) {
                    if (!canFitLeft && canFitRight) {
                        menu.style.setProperty('left', 'calc(100% + 6px)', 'important');
                        menu.style.setProperty('right', 'auto', 'important');
                    } else if (!canFitLeft && !canFitRight) {
                        const clampedLeft = Math.max(margin - parentRect.left, vw - margin - menuWidth - parentRect.left);
                        menu.style.setProperty('left', `${Math.round(clampedLeft)}px`, 'important');
                        menu.style.setProperty('right', 'auto', 'important');
                    }
                } else {
                    if (!canFitRight && canFitLeft) {
                        menu.style.setProperty('left', 'auto', 'important');
                        menu.style.setProperty('right', 'calc(100% + 6px)', 'important');
                    } else if (!canFitRight && !canFitLeft) {
                        const clampedLeft = Math.max(margin - parentRect.left, vw - margin - menuWidth - parentRect.left);
                        menu.style.setProperty('left', `${Math.round(clampedLeft)}px`, 'important');
                        menu.style.setProperty('right', 'auto', 'important');
                    }
                }

                let targetTop = parentRect.top - 4;
                if (targetTop + menuHeight > vh - margin) {
                    targetTop = Math.max(margin, vh - margin - menuHeight);
                }
                const relTop = targetTop - parentRect.top;
                menu.style.setProperty('top', `${Math.round(relTop)}px`, 'important');

                const availableHeight = vh - Math.max(margin, targetTop) - margin;
                if (menuHeight > availableHeight) {
                    menu.style.setProperty('max-height', `${Math.max(120, Math.floor(availableHeight))}px`, 'important');
                    menu.classList.add('pks-submenu-scrollable');
                }
            } else {
                const curRect = menu.getBoundingClientRect();
                if (curRect.right > vw - margin) {
                    const shift = (vw - margin) - curRect.right;
                    const currentLeft = parseFloat(window.getComputedStyle(menu).left) || 0;
                    const nextLeft = Math.max(margin - parentRect.left, currentLeft + shift);
                    menu.style.setProperty('left', `${Math.round(nextLeft)}px`, 'important');
                    menu.style.setProperty('right', 'auto', 'important');
                    menu.style.setProperty('inset-inline-start', `${Math.round(nextLeft)}px`, 'important');
                    menu.style.setProperty('inset-inline-end', 'auto', 'important');
                } else if (curRect.left < margin) {
                    const shift = margin - curRect.left;
                    const currentLeft = parseFloat(window.getComputedStyle(menu).left) || 0;
                    menu.style.setProperty('left', `${Math.round(currentLeft + shift)}px`, 'important');
                    menu.style.setProperty('right', 'auto', 'important');
                    menu.style.setProperty('inset-inline-start', `${Math.round(currentLeft + shift)}px`, 'important');
                    menu.style.setProperty('inset-inline-end', 'auto', 'important');
                }

                const availableHeight = vh - parentRect.bottom - margin;
                if (menuHeight > availableHeight && !menu.querySelector('.wp-block-navigation-item.has-child:not(.is-sub-collapsed)')) {
                    menu.style.setProperty('max-height', `${Math.max(140, Math.floor(availableHeight))}px`, 'important');
                    menu.classList.add('pks-submenu-scrollable');
                }
            }
        });
    }

    function setDesktopItemOpen(item, open) {
        item.classList.toggle('is-pks-open', open);
        const trig = item.querySelector(':scope > .wp-block-navigation-item__content');
        if (trig) trig.setAttribute('aria-expanded', open ? 'true' : 'false');
        const menu = item.querySelector(':scope > .wp-block-navigation__submenu-container');
        if (open && menu) {
            fitSubmenuToViewport(item, menu, false);
        } else if (!open && menu) {
            resetSubmenuBounds(menu);
        }
    }
    function collapseNestedSubmenus(scope, except) {
        const list = scope
            ? scope.querySelectorAll('.wp-block-navigation__submenu-container .wp-block-navigation-item.has-child')
            : document.querySelectorAll('.primary-nav .wp-block-navigation__submenu-container .wp-block-navigation-item.has-child');
        list.forEach((sub) => {
            if (except && sub === except) return;
            sub.classList.add('is-sub-collapsed');
            const nestedMenu = sub.querySelector(':scope > .wp-block-navigation__submenu-container');
            resetSubmenuBounds(nestedMenu);
            const b = sub.querySelector(':scope > .pks-sub-toggle');
            if (b) {
                b.setAttribute('aria-expanded', 'false');
                b.textContent = '▸';
            }
            const l = sub.querySelector(':scope > .wp-block-navigation-item__content');
            if (l) l.setAttribute('aria-expanded', 'false');
        });
    }
    function closeAllSubmenus(except) {
        navItems.forEach((item) => {
            if (item !== except) {
                setDesktopItemOpen(item, false);
                collapseNestedSubmenus(item, null);
            }
        });
    }
    navItems.forEach((item) => {
        const triggerEl = item.querySelector(':scope > .wp-block-navigation-item__content');
        if (triggerEl) {
            if (triggerEl.tagName === 'A') {
                triggerEl.setAttribute('href', '#');
            }
            triggerEl.setAttribute('role', 'button');
            triggerEl.setAttribute('aria-haspopup', 'true');
            triggerEl.setAttribute('aria-expanded', 'false');
            triggerEl.addEventListener('click', (e) => {
                e.preventDefault();
                if (window.innerWidth <= 960) return;
                e.stopPropagation();
                if (closeTimer) {
                    window.clearTimeout(closeTimer);
                    closeTimer = null;
                }
                const alreadyClickedOpen = item.dataset.pksClickOpen === '1' && item.classList.contains('is-pks-open');
                closeAllSubmenus(item);
                navItems.forEach((other) => { if (other !== item) delete other.dataset.pksClickOpen; });
                if (alreadyClickedOpen) {
                    delete item.dataset.pksClickOpen;
                    setDesktopItemOpen(item, false);
                } else {
                    item.dataset.pksClickOpen = '1';
                    setDesktopItemOpen(item, true);
                }
            });
            triggerEl.addEventListener('keydown', (e) => {
                if (e.key === ' ' || e.key === 'Enter') {
                    e.preventDefault();
                    triggerEl.click();
                } else if (e.key === 'Escape') {
                    delete item.dataset.pksClickOpen;
                    setDesktopItemOpen(item, false);
                }
            });
        }
        item.addEventListener('mouseenter', () => {
            if (window.innerWidth <= 960) return;
            if (closeTimer) {
                window.clearTimeout(closeTimer);
                closeTimer = null;
            }
            closeAllSubmenus(item);
            setDesktopItemOpen(item, true);
        });
        item.addEventListener('mouseleave', () => {
            if (window.innerWidth <= 960) return;
            delete item.dataset.pksClickOpen;
            closeTimer = window.setTimeout(() => {
                setDesktopItemOpen(item, false);
                collapseNestedSubmenus(item, null);
            }, 340);
        });
    });
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 960) return;
        if (!e.target.closest('.primary-nav .wp-block-navigation-item.has-child')) {
            navItems.forEach((item) => delete item.dataset.pksClickOpen);
            closeAllSubmenus(null);
        }
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            navItems.forEach((item) => delete item.dataset.pksClickOpen);
            closeAllSubmenus(null);
        }
    });

    /* Nested 3rd-level submenus (City Corp, Divisional, News, Notices, Member Guide, etc.): dropdown-only toggle on both desktop and mobile */
    document.querySelectorAll('.primary-nav .wp-block-navigation__submenu-container .wp-block-navigation-item.has-child').forEach((subParent) => {
        const subMenu = subParent.querySelector(':scope > .wp-block-navigation__submenu-container');
        if (!subMenu) return;
        const parentLink = subParent.querySelector(':scope > .wp-block-navigation-item__content');
        const parentLabel = parentLink ? parentLink.textContent.trim() : 'উপ-মেনু';
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'pks-sub-toggle';
        btn.setAttribute('aria-expanded', 'false');
        btn.setAttribute('aria-label', `${parentLabel} তালিকা দেখুন`);
        btn.textContent = '▸';
        subParent.classList.add('is-sub-collapsed');

        function setSubOpen(isOpen) {
            subParent.classList.toggle('is-sub-collapsed', !isOpen);
            btn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
            btn.textContent = isOpen ? '▾' : '▸';
            if (parentLink) parentLink.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
            if (isOpen) {
                fitSubmenuToViewport(subParent, subMenu, true);
            } else {
                resetSubmenuBounds(subMenu);
            }
        }

        function toggleSub(e) {
            e.preventDefault();
            e.stopPropagation();
            const willOpen = subParent.classList.contains('is-sub-collapsed');
            const topParent = subParent.closest('.wp-block-navigation__container > .wp-block-navigation-item');
            if (willOpen && topParent) collapseNestedSubmenus(topParent, subParent);
            setSubOpen(willOpen);
        }

        if (parentLink) {
            if (parentLink.tagName === 'A') {
                parentLink.setAttribute('href', '#');
            }
            parentLink.setAttribute('role', 'button');
            parentLink.setAttribute('aria-haspopup', 'true');
            parentLink.setAttribute('aria-expanded', 'false');
            parentLink.addEventListener('click', toggleSub);
            parentLink.addEventListener('keydown', (e) => {
                if (e.key === ' ' || e.key === 'Enter') {
                    toggleSub(e);
                }
            });
        }
        subParent.addEventListener('mouseenter', () => {
            if (window.innerWidth <= 960) return;
            const topParent = subParent.closest('.wp-block-navigation__container > .wp-block-navigation-item');
            if (topParent) collapseNestedSubmenus(topParent, subParent);
            fitSubmenuToViewport(subParent, subMenu, true);
        });
        subParent.addEventListener('focusin', () => {
            if (window.innerWidth <= 960) return;
            fitSubmenuToViewport(subParent, subMenu, true);
        });

        btn.addEventListener('click', toggleSub);
        subParent.insertBefore(btn, subMenu);
    });

    window.addEventListener('resize', () => {
        if (window.innerWidth <= 960) return;
        navItems.forEach((item) => {
            if (!item.classList.contains('is-pks-open')) return;
            const menu = item.querySelector(':scope > .wp-block-navigation__submenu-container');
            if (menu) fitSubmenuToViewport(item, menu, false);
            item.querySelectorAll('.wp-block-navigation__submenu-container .wp-block-navigation-item.has-child:not(.is-sub-collapsed)').forEach((subParent) => {
                const subMenu = subParent.querySelector(':scope > .wp-block-navigation__submenu-container');
                if (subMenu) fitSubmenuToViewport(subParent, subMenu, true);
            });
        });
    });

    /* Mobile Menu Button Upgrade (Unmistakable 3-bar Icon + মেনু/Menu Label) & Drawer Inline Accordions */
    const menuOpenBtns = Array.from(document.querySelectorAll('.primary-nav .wp-block-navigation__responsive-container-open'));
    const MENU_ICON_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><line x1="3.5" y1="6.5" x2="20.5" y2="6.5"/><line x1="3.5" y1="12" x2="20.5" y2="12"/><line x1="3.5" y1="17.5" x2="20.5" y2="17.5"/></svg>';
    function syncMenuBtnLang() {
        const isEn = document.documentElement.lang.startsWith('en');
        menuOpenBtns.forEach((btn) => {
            const lbl = btn.querySelector('[data-pks-menu-lbl]');
            if (lbl) lbl.textContent = isEn ? 'Menu' : 'মেনু';
            btn.setAttribute('aria-label', isEn ? 'Open main navigation menu' : 'প্রধান মেনু খুলুন');
        });
    }
    menuOpenBtns.forEach((btn) => {
        btn.innerHTML = `${MENU_ICON_SVG}<span class="pks-menu-btn-label" data-pks-menu-lbl>মেনু</span>`;
    });
    syncMenuBtnLang();
    document.addEventListener('pks:langchange', syncMenuBtnLang);

    const mobileNavDrawer = document.querySelector('.primary-nav .wp-block-navigation__responsive-container');
    const mobileNavCloseBtn = document.querySelector('.primary-nav .wp-block-navigation__responsive-container-close');
    if (mobileNavDrawer) {
        const topMobileItems = Array.from(mobileNavDrawer.querySelectorAll(':scope .wp-block-navigation__container > .wp-block-navigation-item.has-child'));
        topMobileItems.forEach((item) => {
            const subMenu = item.querySelector(':scope > .wp-block-navigation__submenu-container');
            if (!subMenu) return;
            const linkEl = item.querySelector(':scope > .wp-block-navigation-item__content');
            const lblText = linkEl ? linkEl.textContent.trim() : 'মেনু';
            const togBtn = document.createElement('button');
            togBtn.type = 'button';
            togBtn.className = 'pks-mnav-toggle';
            togBtn.setAttribute('aria-expanded', 'false');
            togBtn.setAttribute('aria-label', `${lblText} উপ-মেনু খুলুন`);
            togBtn.textContent = '▾';
            item.classList.add('is-mnav-collapsed');

            function toggleMobileAccordion(e) {
                e.preventDefault();
                e.stopPropagation();
                const willExpand = item.classList.contains('is-mnav-collapsed');
                topMobileItems.forEach((other) => {
                    other.classList.add('is-mnav-collapsed');
                    const ob = other.querySelector(':scope > .pks-mnav-toggle');
                    if (ob) {
                        ob.setAttribute('aria-expanded', 'false');
                        ob.textContent = '▾';
                    }
                    const ol = other.querySelector(':scope > .wp-block-navigation-item__content');
                    if (ol) ol.setAttribute('aria-expanded', 'false');
                });
                if (willExpand) {
                    item.classList.remove('is-mnav-collapsed');
                    togBtn.setAttribute('aria-expanded', 'true');
                    togBtn.textContent = '▴';
                    if (linkEl) linkEl.setAttribute('aria-expanded', 'true');
                }
            }

            togBtn.addEventListener('click', toggleMobileAccordion);
            if (linkEl) {
                linkEl.addEventListener('click', (e) => {
                    if (window.innerWidth > 960) return;
                    toggleMobileAccordion(e);
                });
            }

            item.insertBefore(togBtn, subMenu);
        });
    }

    if (mobileNavDrawer && mobileNavCloseBtn) {
        let pushedNavHistory = false;
        let closingFromPopstate = false;

        const closeMobileDrawer = () => {
            if (mobileNavDrawer.classList.contains('is-menu-open')) {
                mobileNavCloseBtn.click();
            }
        };

        const navObserver = new MutationObserver(() => {
            const isOpen = mobileNavDrawer.classList.contains('is-menu-open');
            if (isOpen && !pushedNavHistory) {
                try {
                    window.history.pushState({ pksNavDrawer: true }, '', window.location.href);
                    pushedNavHistory = true;
                } catch (e) {}
            } else if (!isOpen && pushedNavHistory) {
                pushedNavHistory = false;
                if (!closingFromPopstate && window.history.state && window.history.state.pksNavDrawer) {
                    try {
                        window.history.back();
                    } catch (e) {}
                }
                closingFromPopstate = false;
            }
        });
        navObserver.observe(mobileNavDrawer, { attributes: true, attributeFilter: ['class'] });

        window.addEventListener('popstate', () => {
            if (mobileNavDrawer.classList.contains('is-menu-open')) {
                closingFromPopstate = true;
                pushedNavHistory = false;
                closeMobileDrawer();
            }
        });

        window.addEventListener('resize', () => {
            if (window.innerWidth > 960 && mobileNavDrawer.classList.contains('is-menu-open')) {
                closeMobileDrawer();
            }
        });

        let mSwipeX = 0;
        let mSwipeY = 0;
        let mSwiping = false;
        mobileNavDrawer.addEventListener('touchstart', (e) => {
            if (!mobileNavDrawer.classList.contains('is-menu-open') || !e.touches.length) return;
            mSwipeX = e.touches[0].clientX;
            mSwipeY = e.touches[0].clientY;
            mSwiping = true;
        }, { passive: true });
        mobileNavDrawer.addEventListener('touchend', (e) => {
            if (!mSwiping || !mobileNavDrawer.classList.contains('is-menu-open') || !e.changedTouches.length) return;
            mSwiping = false;
            const dx = e.changedTouches[0].clientX - mSwipeX;
            const dy = e.changedTouches[0].clientY - mSwipeY;
            if (dx > 64 && Math.abs(dx) > Math.abs(dy) * 1.25) {
                closeMobileDrawer();
            }
        }, { passive: true });
    }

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

    const DISPLAY_ICON_SVG = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6z"/><circle cx="12" cy="12" r="2.75" stroke="currentColor"/></svg>';
    document.querySelectorAll('.pks-a11y-icon').forEach((el) => {
        el.innerHTML = DISPLAY_ICON_SVG;
    });

    const regFab = document.createElement('a');
    regFab.href = '/membership/';
    regFab.className = 'pks-reg-fab';
    regFab.setAttribute('aria-label', 'সদস্য নিবন্ধন ফর্ম (Member Registration)');
    regFab.setAttribute('title', 'সদস্য নিবন্ধন ফর্ম');
    regFab.innerHTML = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><line x1="19" y1="8" x2="19" y2="14"/><line x1="22" y1="11" x2="16" y2="11"/></svg><span class="pks-reg-fab-tip">সদস্য নিবন্ধন ফর্ম</span>';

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
          <h3>Print / Save PDF</h3>
          <button type="button" class="pks-a11y-mod" data-pks-print-trigger style="width:100%;justify-content:center;padding:0.55rem 0.9rem;font-weight:700;">🖨️ প্রিন্ট করুন</button>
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
    document.body.append(regFab, fab, drawer);

    // Notice Board 2-tab switcher (সমিতির নোটিশ / সরকারি নোটিশ)
    const noticeBnDigits = (n) => String(n).replace(/\d/g, (d) => '০১২৩৪৫৬৭৮৯'[Number(d)]);
    document.querySelectorAll('.pks-notice-board').forEach((board) => {
        const btns = board.querySelectorAll('.pks-ntab-btn[data-ntab]');
        const panels = board.querySelectorAll('.pks-notice-panel');
        if (!btns.length || !panels.length) return;

        // Sync real post count badge per tab (0 -> ০ if empty)
        btns.forEach((btn) => {
            const key = btn.getAttribute('data-ntab');
            const panel = board.querySelector(`.pks-notice-panel.is-panel-${key}`);
            const countEl = btn.querySelector('.pks-ntab-count');
            if (countEl) {
                const count = panel ? panel.querySelectorAll('.wp-block-post').length : 0;
                countEl.textContent = noticeBnDigits(count);
            }
        });

        const activateTab = (target) => {
            btns.forEach((b) => {
                const active = b.getAttribute('data-ntab') === target;
                b.classList.toggle('is-active', active);
                b.setAttribute('aria-selected', active ? 'true' : 'false');
            });
            panels.forEach((p) => {
                const match = p.classList.contains(`is-panel-${target}`);
                p.hidden = !match;
                p.classList.toggle('is-active', match);
                if (match) {
                    p.classList.add('is-revealed');
                    p.querySelectorAll('.pks-rev, .wp-block-post').forEach((el) => el.classList.add('is-revealed'));
                }
            });
        };

        activateTab('samiti');
        btns.forEach((btn) => {
            btn.addEventListener('click', () => activateTab(btn.getAttribute('data-ntab')));
        });
    });

    // Homepage Notice Card Beside Registration Form (সদস্য নিবন্ধন ফর্মের পাশে জরুরি নোটিশ কার্ড)
    const regInnerEl = document.querySelector('.pks-reg-section-inner');
    const heroSliderEl = document.querySelector('.pks-hero-slider');
    const noticeBoardEl = document.querySelector('.pks-hero-notice-source, .pks-notice-board');
    const noticeHostEl = regInnerEl || heroSliderEl;
    if (noticeHostEl && noticeBoardEl && !document.querySelector('.pks-hero-notice-pop')) {
        const collectItems = (sel) => Array.from(noticeBoardEl.querySelectorAll(`${sel} .wp-block-post`)).slice(0, 3).map((post) => {
            const a = post.querySelector('.wp-block-post-title a');
            const dt = post.querySelector('.wp-block-post-date time');
            return a ? { title: a.textContent.trim(), href: a.getAttribute('href'), date: dt ? dt.textContent.trim() : '' } : null;
        }).filter(Boolean);

        const samitiList = collectItems('.is-panel-samiti');
        const govtList = collectItems('.is-panel-govt');

        if (samitiList.length || govtList.length) {
            const pop = document.createElement('aside');
            pop.className = 'pks-hero-notice-pop';
            pop.setAttribute('aria-label', 'সর্বশেষ নোটিশ পপআপ');
            const renderList = (items) => items.map((it) =>
                `<li><a href="${escapeHtml(it.href)}"><span class="pks-hnp-dot" aria-hidden="true"></span><span class="pks-hnp-item-title">${escapeHtml(it.title)}</span><span class="pks-hnp-readbtn">বিস্তারিত →</span></a></li>`
            ).join('');

            pop.innerHTML =
                `<div class="pks-hnp-head">` +
                `<span class="pks-hnp-title">📢 জরুরি নোটিশ বোর্ড</span>` +
                `</div>` +
                `<div class="pks-hnp-tabs">` +
                `<button type="button" class="pks-hnp-tab is-active" data-hnp-tab="samiti">সমিতির নোটিশ</button>` +
                `<button type="button" class="pks-hnp-tab" data-hnp-tab="govt">সরকারি নোটিশ</button>` +
                `</div>` +
                `<ul class="pks-hnp-list is-active" data-hnp-list="samiti">${renderList(samitiList)}</ul>` +
                `<ul class="pks-hnp-list" data-hnp-list="govt" hidden>${renderList(govtList)}</ul>` +
                `<div class="pks-hnp-foot"><a href="/notices/">সকল নোটিশ দেখুন →</a></div>`;

            noticeHostEl.appendChild(pop);

            pop.querySelectorAll('[data-hnp-tab]').forEach((tabBtn) => {
                tabBtn.addEventListener('click', () => {
                    const key = tabBtn.getAttribute('data-hnp-tab');
                    pop.querySelectorAll('[data-hnp-tab]').forEach((b) => b.classList.toggle('is-active', b === tabBtn));
                    pop.querySelectorAll('[data-hnp-list]').forEach((ul) => {
                        ul.hidden = ul.getAttribute('data-hnp-list') !== key;
                    });
                });
            });
        }
    }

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
       3. Functional Live Bilingual Site Search (Header + Footer + WP REST + Index)
       ====================================================================== */
    const SEARCH_ALIASES = {
        gratuity: 'আনুতোষিক',
        pension: 'পেনশন',
        medical: 'চিকিৎসা',
        allowance: 'ভাতা',
        senior: 'প্রবীণ সিনিয়র',
        family: 'পারিবারিক',
        member: 'সদস্য মেম্বার',
        members: 'সদস্য',
        registration: 'নিবন্ধন রেজিস্ট্রেশন ফর্ম',
        form: 'ফর্ম রেজিস্ট্রেশন',
        demand: 'দফা দাবি',
        demands: 'দফা দাবি',
        notice: 'বিজ্ঞপ্তি নোটিশ',
        news: 'সংবাদ নিউজ',
        committee: 'কমিটি',
        executive: 'নির্বাহী',
        advisory: 'উপদেষ্টা',
        founder: 'ফাউন্ডার',
        district: 'জেলা',
        constitution: 'গঠনতন্ত্র',
        leaflet: 'লিফলেট',
        contact: 'যোগাযোগ কন্টাক্ট',
        whatsapp: 'হোয়াটসঅ্যাপ',
        gallery: 'গ্যালারি',
        photo: 'ফটো',
        video: 'ভিডিও',
        faq: 'জিজ্ঞাসা',
        benefit: 'বেনিফিট ফি',
        fee: 'ফি ১৫০০',
        ministry: 'মন্ত্রণালয়',
        hospital: 'চিকিৎসা',
        privacy: 'গোপনীয়তা',
        terms: 'শর্তাবলি',
        about: 'পরিচিতি এবাউট'
    };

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

    const SMART_ALIASES = {
        president: 'সভাপতি sovapoti sobhapoti',
        'সভাপতি': 'president sovapoti sobhapoti',
        sovapoti: 'সভাপতি president',
        secretary: 'সম্পাদক সাধারণ সম্পাদক sompadok',
        'সম্পাদক': 'secretary sompadok',
        'সাধারণ': 'general sadharon',
        advisor: 'উপদেষ্টা upodeshta',
        advisory: 'উপদেষ্টা পরিষদ',
        'উপদেষ্টা': 'advisor advisory upodeshta',
        founder: 'প্রতিষ্ঠাতা ফাউন্ডার protishthata',
        'প্রতিষ্ঠাতা': 'founder ফাউন্ডার',
        'ফাউন্ডার': 'founder প্রতিষ্ঠাতা',
        executive: 'নির্বাহী nirbahi',
        'নির্বাহী': 'executive committee nirbahi',
        coordinator: 'সমন্বয়ক somonnoyok',
        'সমন্বয়ক': 'coordinator somonnoyok',
        treasurer: 'অর্থ সম্পাদক finance',
        'অর্থ': 'finance treasurer',
        committee: 'কমিটি পরিষদ comittee komiti',
        'কমিটি': 'committee পরিষদ comittee',
        member: 'সদস্য সদ্যস্য মেম্বার sodossyo',
        members: 'সদস্যবৃন্দ সাধারণ সদস্য',
        'সদস্য': 'member members sodossyo',
        life: 'আজীবন ajibon',
        'আজীবন': 'life ajibon',
        female: 'নারী মহিলা বেগম মিসেস begum mrs lady woman',
        woman: 'নারী মহিলা বেগম মিসেস female',
        women: 'নারী মহিলা বেগম female',
        lady: 'নারী মহিলা বেগম female',
        'নারী': 'female woman lady মহিলা বেগম মিসেস',
        'মহিলা': 'female woman lady নারী বেগম মিসেস',
        male: 'পুরুষ মোঃ md purush man',
        man: 'পুরুষ মোঃ md male',
        'পুরুষ': 'male man মোঃ md',
        military: 'সামরিক সেনা নৌ বিমান army navy airforce',
        army: 'সামরিক সেনাবাহিনী military',
        navy: 'সামরিক নৌবাহিনী কমান্ডার military',
        'সামরিক': 'military army navy',
        civilian: 'বেসামরিক প্রকৌশলী সচিব প্রশাসন',
        'বেসামরিক': 'civilian',
        division: 'বিভাগ বিভাগীয় bivag',
        'বিভাগ': 'division divisional bivag',
        district: 'জেলা jela zila',
        'জেলা': 'district jela zila',
        dhaka: 'ঢাকা daka',
        'ঢাকা': 'dhaka daka',
        chattogram: 'চট্টগ্রাম চট্রগ্রাম chittagong ctg',
        chittagong: 'চট্টগ্রাম চট্রগ্রাম chattogram ctg',
        'চট্টগ্রাম': 'chattogram chittagong ctg',
        rajshahi: 'রাজশাহী rajshai',
        'রাজশাহী': 'rajshahi',
        khulna: 'খুলনা khulna',
        'খুলনা': 'khulna',
        sylhet: 'সিলেট silet silhet',
        'সিলেট': 'sylhet silhet',
        barishal: 'বরিশাল barisal borishal',
        barisal: 'বরিশাল barishal borishal',
        'বরিশাল': 'barishal barisal borishal',
        rangpur: 'রংপুর rongpur',
        'রংপুর': 'rangpur rongpur',
        mymensingh: 'ময়মনসিংহ ময়মনসিং mymensing',
        'ময়মনসিংহ': 'mymensingh mymensing',
        gazipur: 'গাজীপুর গাজিপুর',
        'গাজীপুর': 'gazipur',
        narayanganj: 'নারায়ণগঞ্জ নারায়নগঞ্জ',
        'নারায়ণগঞ্জ': 'narayanganj',
        cumilla: 'কুমিল্লা comilla',
        comilla: 'কুমিল্লা cumilla',
        'কুমিল্লা': 'cumilla comilla',
        bogura: 'বগুড়া bogra',
        bogra: 'বগুড়া bogura',
        'বগুড়া': 'bogura bogra',
        jashore: 'যশোর jessore',
        jessore: 'যশোর jashore',
        'যশোর': 'jashore jessore',
        tangail: 'টাঙ্গাইল tangail',
        'টাঙ্গাইল': 'tangail',
        noakhali: 'নোয়াখালী noakhali',
        'নোয়াখালী': 'noakhali',
        coxsbazar: 'কক্সবাজার coxs bazar',
        'কক্সবাজার': 'coxsbazar',
        city: 'সিটি কর্পোরেশন মহানগর',
        north: 'উত্তর uttor',
        south: 'দক্ষিণ dokkhin',
        'উত্তর': 'north uttor',
        'দক্ষিণ': 'south dokkhin',
        pension: 'পেনশন পেনশনার penson',
        'পেনশন': 'pension penson',
        gratuity: 'আনুতোষিক ৫০%',
        'আনুতোষিক': 'gratuity',
        medical: 'চিকিৎসা ভাতা স্বাস্থ্য',
        'চিকিৎসা': 'medical health'
    };

    function normalizeSmartText(str) {
        let s = String(str || '').toLowerCase().trim();
        // Bangla spelling normalization for typo tolerance
        s = s
            .replace(/[\u09BC\u09CD]/g, '') // nukta & hasanta
            .replace(/ী/g, 'ি')
            .replace(/ূ/g, 'ু')
            .replace(/[শষ]/g, 'স')
            .replace(/য/g, 'জ')
            .replace(/ণ/g, 'ন')
            .replace(/ড়/g, 'র')
            .replace(/ঢ়/g, 'র')
            .replace(/য়/g, 'অ')
            .replace(/ং/g, 'ঙ')
            .replace(/[ঁঃ]/g, '');
        // English phonetic normalization
        s = s
            .replace(/ph/g, 'f')
            .replace(/bh/g, 'v')
            .replace(/ee/g, 'i')
            .replace(/oo/g, 'u')
            .replace(/([a-z])\1+/g, '$1');
        return s.replace(/[^\p{L}\p{N}\s.-]/gu, ' ').replace(/\s+/g, ' ').trim();
    }

    function editDistance(a, b) {
        if (a === b) return 0;
        const m = a.length, n = b.length;
        if (!m) return n;
        if (!n) return m;
        if (Math.abs(m - n) > 2) return 99;
        const prev = new Array(n + 1);
        const curr = new Array(n + 1);
        for (let j = 0; j <= n; j++) prev[j] = j;
        for (let i = 1; i <= m; i++) {
            curr[0] = i;
            let rowMin = i;
            for (let j = 1; j <= n; j++) {
                const cost = a[i - 1] === b[j - 1] ? 0 : 1;
                curr[j] = Math.min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost);
                if (curr[j] < rowMin) rowMin = curr[j];
            }
            if (rowMin > 2) return 99;
            for (let j = 0; j <= n; j++) prev[j] = curr[j];
        }
        return prev[n];
    }

    const FEMALE_HINTS = /(বেগম|মিসেস|তাহমিনা|সালমা|রেহানা|রওশন|দিলরুবা|আক্তার|সুলতানা|খাতুন|পারভীন|নাসরিন|ফাতেমা|begum|mrs|tahmina|salma|rehana|rowshan|dilruba|akhter|sultana|khatun)/i;
    const DIV_BY_DIST = {
        'ঢাকা': 'ঢাকা বিভাগ', 'গাজীপুর': 'ঢাকা বিভাগ', 'নারায়ণগঞ্জ': 'ঢাকা বিভাগ', 'টাঙ্গাইল': 'ঢাকা বিভাগ',
        'নরসিংদী': 'ঢাকা বিভাগ', 'মুন্সীগঞ্জ': 'ঢাকা বিভাগ', 'মানিকগঞ্জ': 'ঢাকা বিভাগ', 'কিশোরগঞ্জ': 'ঢাকা বিভাগ',
        'ফরিদপুর': 'ঢাকা বিভাগ', 'গোপালগঞ্জ': 'ঢাকা বিভাগ', 'মাদারীপুর': 'ঢাকা বিভাগ', 'রাজবাড়ী': 'ঢাকা বিভাগ', 'শরীয়তপুর': 'ঢাকা বিভাগ',
        'চট্টগ্রাম': 'চট্টগ্রাম বিভাগ', 'কুমিল্লা': 'চট্টগ্রাম বিভাগ', 'কক্সবাজার': 'চট্টগ্রাম বিভাগ', 'নোয়াখালী': 'চট্টগ্রাম বিভাগ',
        'রাজশাহী': 'রাজশাহী বিভাগ', 'বগুড়া': 'রাজশাহী বিভাগ',
        'খুলনা': 'খুলনা বিভাগ', 'যশোর': 'খুলনা বিভাগ',
        'সিলেট': 'সিলেট বিভাগ', 'বরিশাল': 'বরিশাল বিভাগ', 'রংপুর': 'রংপুর বিভাগ', 'ময়মনসিংহ': 'ময়মনসিংহ বিভাগ'
    };

    let unifiedSearchData = null;
    let unifiedSearchPromise = null;

    async function getUnifiedSearchData() {
        if (unifiedSearchData) return unifiedSearchData;
        if (unifiedSearchPromise) return unifiedSearchPromise;

        unifiedSearchPromise = (async () => {
            const [indexItems, districtData] = await Promise.all([
                getSearchIndex(),
                fetch('/wp-json/pks/v1/district-members-static.json', { headers: { Accept: 'application/json' } })
                    .then((r) => (r.ok ? r.json() : fetch('/wp-json/pks/v1/district-members', { headers: { Accept: 'application/json' } }).then((r2) => (r2.ok ? r2.json() : null))))
                    .catch(() => fetch('/wp-json/pks/v1/district-members', { headers: { Accept: 'application/json' } }).then((r2) => (r2.ok ? r2.json() : null)).catch(() => null)),
            ]);

            const byUrl = new Map();
            const records = [];

            const addOrMerge = (rec) => {
                if (!rec || !rec.url) return;
                const key = rec.url.replace(/\/+$/, '') || '/';
                const existing = byUrl.get(key);
                if (existing) {
                    existing.avatar = existing.avatar || rec.avatar || '';
                    existing.name_en = existing.name_en || rec.name_en || '';
                    existing.mno = existing.mno || rec.mno || '';
                    existing.district = existing.district || rec.district || '';
                    existing.division = existing.division || rec.division || '';
                    existing.tier = existing.tier || rec.tier || '';
                    existing.service = existing.service || rec.service || '';
                    existing.roles = existing.roles && existing.roles.length ? existing.roles : (rec.roles || []);
                    existing.summary = existing.summary || rec.summary || '';
                    existing.gender = existing.gender || rec.gender || '';
                    existing._isMember = existing._isMember || rec._isMember;
                    return;
                }
                byUrl.set(key, rec);
                records.push(rec);
            };

            (indexItems || []).forEach((item) => {
                const isMember = (item.url || '').includes('/profile/') || /সদস্য|প্রোফাইল|প্রতিষ্ঠাতা|উপদেষ্টা|নির্বাহী|কমিটি/i.test(item.type || '');
                const fullText = `${item.title || ''} ${item.summary || ''}`;
                const gender = isMember ? (FEMALE_HINTS.test(fullText) ? 'নারী মহিলা female woman' : 'পুরুষ male man') : '';
                addOrMerge({
                    title: item.title || '',
                    name_en: '',
                    summary: item.summary || '',
                    type: item.type || 'পাতা',
                    url: item.url,
                    avatar: item.avatar || '',
                    mno: '',
                    district: '',
                    division: '',
                    tier: '',
                    service: '',
                    roles: [],
                    gender,
                    _isMember: isMember,
                    _cat: isMember ? 'members' : (/সংবাদ|নোটিশ|টিভি|নিউজ|news|notice/i.test(item.type || '') ? 'news' : 'docs'),
                });
            });

            if (districtData && districtData.districts) {
                Object.entries(districtData.districts).forEach(([distName, list]) => {
                    if (!Array.isArray(list)) return;
                    const divName = DIV_BY_DIST[distName] || '';
                    list.forEach((m) => {
                        const rolesStr = Array.isArray(m.roles) ? m.roles.join(' · ') : '';
                        const fullText = `${m.name_bn || ''} ${m.name_en || ''} ${rolesStr}`;
                        const gender = FEMALE_HINTS.test(fullText) ? 'নারী মহিলা female woman' : 'পুরুষ male man';
                        const summaryParts = [rolesStr, m.employer, m.present_addr, distName, divName, m.mno, m.service].filter(Boolean);
                        addOrMerge({
                            title: m.name_bn || m.name_en || 'সদস্য',
                            name_en: m.name_en || '',
                            summary: summaryParts.join(' · '),
                            type: m.tier || 'সদস্য',
                            url: m.url || '/general-members/',
                            avatar: m.avatar || '',
                            mno: m.mno || '',
                            district: distName,
                            division: divName,
                            tier: m.tier || '',
                            service: m.service || '',
                            roles: m.roles || [],
                            gender,
                            _isMember: true,
                            _cat: 'members',
                        });
                    });
                });
            }

            records.forEach((rec) => {
                const rawHay = `${rec.title} ${rec.name_en} ${rec.summary} ${rec.type} ${rec.district} ${rec.division} ${rec.tier} ${rec.service} ${rec.mno} ${rec.gender} ${(rec.roles || []).join(' ')} ${rec.url}`;
                rec._rawHay = rawHay.toLowerCase();
                rec._normHay = normalizeSmartText(rawHay);
                rec._normWords = Array.from(new Set(rec._normHay.split(' ').filter((w) => w.length >= 2)));
            });

            unifiedSearchData = records;
            return records;
        })();

        return unifiedSearchPromise;
    }

    function escapeHtml(s) {
        return String(s || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function highlightTerm(text, terms) {
        let safe = escapeHtml(text);
        const needles = Array.from(terms).filter((t) => t && t.length >= 2);
        if (!needles.length) return safe;
        const escaped = needles.map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|');
        if (!escaped) return safe;
        try {
            const re = new RegExp(`(${escaped})`, 'gi');
            safe = safe.replace(re, '<mark>$1</mark>');
        } catch (e) {}
        return safe;
    }

    // Full-Screen Smart Search Overlay
    let ssModal = null;
    let activeSearchCat = 'all';

    function ensureSmartSearchModal() {
        if (ssModal) return ssModal;
        ssModal = document.createElement('div');
        ssModal.id = 'pks-smart-search-modal';
        ssModal.className = 'pks-ss-modal';
        ssModal.setAttribute('role', 'dialog');
        ssModal.setAttribute('aria-modal', 'true');
        ssModal.setAttribute('aria-label', 'স্মার্ট অনুসন্ধান');
        ssModal.hidden = true;
        ssModal.innerHTML =
            '<div class="pks-ss-backdrop" data-ss-close></div>' +
            '<div class="pks-ss-shell">' +
            '<div class="pks-ss-top">' +
            '<div class="pks-ss-input-wrap">' +
            '<svg class="pks-ss-ico" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>' +
            '<input type="search" class="pks-ss-input" data-ss-input placeholder="নাম, পদবি, কমিটি, জেলা, বিভাগ, লিঙ্গ (নারী/পুরুষ) বা ভুল বানানেও খুঁজুন...">' +
            '<button type="button" class="pks-ss-clear" data-ss-clear hidden aria-label="মুছুন">✕</button>' +
            '</div>' +
            '<button type="button" class="pks-ss-close" data-ss-close>বন্ধ করুন (Esc)</button>' +
            '</div>' +
            '<div class="pks-ss-tabs" role="tablist">' +
            '<button type="button" class="pks-ss-tab is-active" data-ss-cat="all">সব ফলাফল</button>' +
            '<button type="button" class="pks-ss-tab" data-ss-cat="members">সদস্য ও কমিটি</button>' +
            '<button type="button" class="pks-ss-tab" data-ss-cat="docs">১০ দফা ও নথি</button>' +
            '<button type="button" class="pks-ss-tab" data-ss-cat="news">সংবাদ ও নোটিশ</button>' +
            '</div>' +
            '<div class="pks-ss-body" data-ss-body></div>' +
            '</div>';
        document.body.appendChild(ssModal);

        const ssInput = ssModal.querySelector('[data-ss-input]');
        const ssClear = ssModal.querySelector('[data-ss-clear]');

        ssModal.addEventListener('click', (e) => {
            if (e.target.closest('[data-ss-close]')) {
                closeSmartSearch();
                return;
            }
            const tab = e.target.closest('[data-ss-cat]');
            if (tab) {
                activeSearchCat = tab.dataset.ssCat || 'all';
                ssModal.querySelectorAll('[data-ss-cat]').forEach((t) => t.classList.toggle('is-active', t === tab));
                renderSmartSearch(ssInput.value);
                return;
            }
            const chip = e.target.closest('[data-ss-suggest]');
            if (chip) {
                ssInput.value = chip.dataset.ssSuggest || '';
                ssClear.hidden = !ssInput.value;
                renderSmartSearch(ssInput.value);
                ssInput.focus();
            }
        });

        ssClear.addEventListener('click', () => {
            ssInput.value = '';
            ssClear.hidden = true;
            renderSmartSearch('');
            ssInput.focus();
        });

        let timer = null;
        ssInput.addEventListener('input', () => {
            ssClear.hidden = !ssInput.value;
            clearTimeout(timer);
            timer = setTimeout(() => renderSmartSearch(ssInput.value), 90);
        });

        ssInput.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                closeSmartSearch();
                return;
            }
            const items = Array.from(ssModal.querySelectorAll('.pks-ss-item'));
            if (!items.length) return;
            const idx = items.findIndex((el) => el.classList.contains('is-kb-active'));
            if (e.key === 'ArrowDown') {
                e.preventDefault();
                items.forEach((el) => el.classList.remove('is-kb-active'));
                const next = items[(idx + 1) % items.length];
                next.classList.add('is-kb-active');
                next.scrollIntoView({ block: 'nearest' });
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                items.forEach((el) => el.classList.remove('is-kb-active'));
                const prev = items[(idx - 1 + items.length) % items.length];
                prev.classList.add('is-kb-active');
                prev.scrollIntoView({ block: 'nearest' });
            } else if (e.key === 'Enter' && idx >= 0) {
                e.preventDefault();
                items[idx].click();
            }
        });

        return ssModal;
    }

    function openSmartSearch(initialQuery = '') {
        const modal = ensureSmartSearchModal();
        const ssInput = modal.querySelector('[data-ss-input]');
        const ssClear = modal.querySelector('[data-ss-clear]');
        modal.hidden = false;
        document.documentElement.classList.add('pks-ss-open');
        ssInput.value = initialQuery;
        ssClear.hidden = !initialQuery;
        renderSmartSearch(initialQuery);
        setTimeout(() => ssInput.focus(), 30);
    }

    function closeSmartSearch() {
        if (!ssModal) return;
        ssModal.hidden = true;
        document.documentElement.classList.remove('pks-ss-open');
    }

    async function renderSmartSearch(query) {
        const modal = ensureSmartSearchModal();
        const bodyEl = modal.querySelector('[data-ss-body]');
        const rawQ = (query || '').trim();
        const qLow = rawQ.toLowerCase();

        if (!rawQ) {
            const suggestions = [
                'সভাপতি', 'সাধারণ সম্পাদক', 'উপদেষ্টা', 'প্রতিষ্ঠাতা',
                'ঢাকা', 'চট্টগ্রাম', 'গাজীপুর', 'আজীবন সদস্য',
                'নারী / মহিলা', 'সামরিক', '১০ দফা', 'পেনশনবিধি-১৯৯৪',
                'President', 'Dhaka', 'Female', 'Founder'
            ];
            bodyEl.innerHTML =
                `<div class="pks-ss-empty-intro">` +
                `<p class="pks-ss-hint">যেকোনো বাংলা বা ইংরেজি শব্দে খুঁজুন — নাম, পদবি, কমিটি, জেলা, বিভাগ, লিঙ্গ বা ভুল বানানেও সঠিক ফলাফল আসবে:</p>` +
                `<div class="pks-ss-chips">${suggestions.map((c) => `<button type="button" class="pks-ss-chip" data-ss-suggest="${escapeHtml(c)}">${escapeHtml(c)}</button>`).join('')}</div>` +
                `</div>`;
            return;
        }

        bodyEl.innerHTML = `<div class="pks-ss-loading">স্মার্ট অনুসন্ধান চলছে...</div>`;
        const records = await getUnifiedSearchData();

        const rawTokens = qLow.split(/\s+/).filter(Boolean);
        const expandedTerms = new Set(rawTokens);
        rawTokens.forEach((tok) => {
            if (SEARCH_ALIASES[tok]) SEARCH_ALIASES[tok].split(/\s+/).forEach((a) => expandedTerms.add(a));
            if (SMART_ALIASES[tok]) SMART_ALIASES[tok].split(/\s+/).forEach((a) => expandedTerms.add(a));
            const normTok = normalizeSmartText(tok);
            Object.entries(SMART_ALIASES).forEach(([k, val]) => {
                if (normalizeSmartText(k) === normTok) {
                    val.split(/\s+/).forEach((a) => expandedTerms.add(a));
                }
            });
        });

        const normTokens = rawTokens.map(normalizeSmartText).filter(Boolean);
        const normExpanded = Array.from(expandedTerms).map(normalizeSmartText).filter((t) => t.length >= 2);
        const normFullQ = normalizeSmartText(rawQ);

        const scored = [];
        records.forEach((rec) => {
            if (activeSearchCat !== 'all' && rec._cat !== activeSearchCat) return;
            let score = 0;

            if (rec._rawHay.includes(qLow)) score += 25;
            if (normFullQ && rec._normHay.includes(normFullQ)) score += 18;
            if (normalizeSmartText(rec.title).includes(normFullQ) || normalizeSmartText(rec.name_en).includes(normFullQ)) {
                score += 15;
            }

            // Expanded & normalized token matching
            normExpanded.forEach((term) => {
                if (rec._normHay.includes(term)) score += 5;
            });

            // Fuzzy typo tolerance per query token
            normTokens.forEach((nt) => {
                if (rec._normHay.includes(nt)) {
                    score += 8;
                    return;
                }
                const maxDist = nt.length >= 6 ? 2 : (nt.length >= 3 ? 1 : 0);
                if (maxDist > 0) {
                    let best = 99;
                    for (const w of rec._normWords) {
                        if (Math.abs(w.length - nt.length) > maxDist) continue;
                        const d = editDistance(nt, w);
                        if (d < best) best = d;
                        if (best === 1) break;
                    }
                    if (best <= maxDist) {
                        score += best === 1 ? 6 : 3;
                    }
                }
            });

            if (score > 0) {
                if (rec._isMember) score += 2;
                scored.push({ rec, score });
            }
        });

        scored.sort((a, b) => b.score - a.score);
        const top = scored.slice(0, 36);

        const countHtml = `<div class="pks-ss-meta"><span>"${escapeHtml(rawQ)}" — মোট <strong>${top.length}</strong>টি ফলাফল পাওয়া গেছে</span></div>`;
        if (!top.length) {
            bodyEl.innerHTML = countHtml + `<div class="pks-ss-nores">কোনো ফলাফল পাওয়া যায়নি। অন্য নাম, পদবি, জেলা বা ইংরেজি/বাংলা শব্দ দিয়ে চেষ্টা করুন।</div>`;
            return;
        }

        const cardsHtml = top.map(({ rec }) => {
            const titleHtml = highlightTerm(rec.title, expandedTerms);
            const enHtml = rec.name_en ? `<div class="pks-ss-en">${highlightTerm(rec.name_en, expandedTerms)}</div>` : '';
            const sumHtml = rec.summary ? `<div class="pks-ss-sum">${highlightTerm(rec.summary, expandedTerms)}</div>` : '';
            const avatarHtml = rec.avatar
                ? `<img class="pks-ss-ava" src="${escapeHtml(rec.avatar)}" alt="${escapeHtml(rec.title)}" loading="lazy">`
                : `<div class="pks-ss-ava is-placeholder">${rec._isMember ? '👤' : '📄'}</div>`;
            return `<a class="pks-ss-item ${rec._isMember ? 'is-member' : ''}" href="${escapeHtml(rec.url)}">` +
                avatarHtml +
                `<div class="pks-ss-info">` +
                `<div class="pks-ss-row-top"><span class="pks-ss-badge">${escapeHtml(rec.type)}</span>${rec.district ? `<span class="pks-ss-dist">${escapeHtml(rec.district)}</span>` : ''}</div>` +
                `<div class="pks-ss-title">${titleHtml}</div>` +
                enHtml +
                sumHtml +
                `</div>` +
                `</a>`;
        }).join('');

        bodyEl.innerHTML = countHtml + `<div class="pks-ss-grid">${cardsHtml}</div>`;
    }

    document.querySelectorAll('.wp-block-search').forEach((form) => {
        const input = form.querySelector('input[type="search"]');
        if (!input) return;

        input.addEventListener('focus', () => {
            openSmartSearch(input.value.trim());
        });
        input.addEventListener('click', () => {
            openSmartSearch(input.value.trim());
        });
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            openSmartSearch(input.value.trim());
        });
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && ssModal && !ssModal.hidden) {
            closeSmartSearch();
        }
    });

    /* ======================================================================
       4. Interactive Filter Pills (10 Demands & District Branches)
       ====================================================================== */
    document.querySelectorAll('[data-pks-filter-group]').forEach((group) => {
        const buttons = Array.from(group.querySelectorAll('.pks-filter-pill'));
        const advocacyShowcase = group.closest('.pks-advocacy-showcase');
        const container = advocacyShowcase || group.parentElement;
        const items = Array.from(container.querySelectorAll('.agenda-list .wp-block-post, .pks-branch-card'));
        if (!buttons.length || !items.length) return;

        buttons.forEach((btn) => {
            btn.addEventListener('click', () => {
                const filter = btn.dataset.filter;
                buttons.forEach((b) => b.classList.toggle('is-active', b === btn));
                items.forEach((el) => {
                    const match =
                        filter === 'all' ||
                        filter.split(',').some((kw) => el.textContent.toLowerCase().includes(kw.trim()));
                    if (advocacyShowcase) {
                        el.classList.toggle('pks-is-filtered-out', !match);
                    } else {
                        el.style.display = match ? '' : 'none';
                    }
                });
                if (advocacyShowcase) {
                    advocacyShowcase.dispatchEvent(new CustomEvent('pks:demandsfiltered'));
                }
            });
        });
    });

    /* ======================================================================
       5. Bangla-Default Bilingual Toggle (বাংলা <-> EN) + Dynamic Logo Swap + Hero Quick Reg
       ====================================================================== */
    const EN_MAP = {
        /* Navigation & Header Utility */
        'পরিচিতি ও নথি': 'About & Docs',
        'অর্গানাইজেশন সম্পর্কে': 'About the Organization',
        'এবাউট অর্গানাইজেশন': 'About the Organization',
        'রেজিস্ট্রেশন পেপার ও ডকুমেন্টস': 'Registration Documents',
        'গঠনতন্ত্র (Constitution)': 'Constitution',
        'লক্ষ্য': 'Aims',
        'উদ্দেশ্য': 'Objectives',
        'ভবিষ্যৎ কর্মপরিকল্পনা': 'Future Action Plan',
        'লক্ষ্য, উদ্দেশ্য ও ভবিষ্যৎ কর্মপরিকল্পনা': 'Mission, Vision & Future Plan',
        'সমঝোতা স্মারক (MOU)': 'MOU Partnerships',
        'মূল বাংলা লিফলেট (PDF)': 'Original Bengali Leaflet (PDF)',
        'কমিটি ও নেটওয়ার্ক': 'Committees & Network',
        'ফাউন্ডারস নামের তালিকা': 'Founders Directory',
        'নির্বাহী কমিটি (২০২৫–২০২৬)': 'Executive Committee (2025–2026)',
        'উপদেষ্টা কমিটি': 'Advisory Committee',
        'আওয়ার নেটওয়ার্ক: বিভাগীয় কমিটি': 'Our Network: Divisional Committees',
        'বিভাগীয় কমিটি (৮ বিভাগ)': 'Divisional Committees (8 Divisions)',
        'জেলা কমিটিসমূহ (৬৪ জেলা)': 'District Committees (64 Districts)',
        'সিটি কর্পোরেশন কমিটি': 'City Corporation Committees',
        'উত্তর সিটি কর্পোরেশন': 'North City Corporation',
        'দক্ষিণ সিটি কর্পোরেশন': 'South City Corporation',
        'কার্যক্রম ও ১০ দফা': '10 Demands',
        'দশ দফা দাবী': '10-Point Demands',
        'স্বতন্ত্র মন্ত্রণালয় ও Same Grade': 'Separate Ministry & Same Grade',
        '২৭ জুন জাতীয় পেনশন দিবস': '27 June National Pension Day',
        'কার্যক্রমসমূহ': 'Activities',
        'বার্ষিক পরিকল্পনা ও রেজুলুশন স্লট': 'Annual Plan & Resolutions',
        'সেবামূলক কাজ / সোশ্যাল ওয়ার্ক / হেলথ কেয়ার': 'Social Work & Healthcare',
        'স্বতন্ত্র মন্ত্রণালয় ও ২৭ জুন জাতীয় পেনশন দিবস': 'Dedicated Ministry & 27 June Pension Day',
        'সদস্যবৃন্দ ও ফর্ম': 'Members & Form',
        'মেম্বারদের নামের তালিকা ও প্রোফাইল': 'Members Name List & Profiles',
        'সাধারণ সদস্যদের জেলাভিত্তিক তালিকা': 'General Members Directory (By District)',
        'মেম্বার বেনিফিট ও ফি': 'Member Benefits & Fees',
        'সদস্য রেজিস্ট্রেশন ফর্ম': 'Member Registration Form',
        'সদস্যপদ নির্দেশিকা ও নিয়মাবলি': 'Membership Guide & Rules',
        'সংবাদ, নোটিশ ও গ্যালারি': 'News & Gallery',
        'সংবাদ ও নোটিশ': 'News & Notices',
        'গ্যালারি': 'Gallery',
        'নিউজ (News)': 'News',
        'টিভি নিউজ': 'TV News',
        'নিউজপেপার': 'Newspaper',
        'অনলাইন পোর্টাল': 'Online Portal',
        'নোটিশ বোর্ড': 'Notice Board',
        'ফটো গ্যালারি': 'Photo Gallery',
        'ভিডিও গ্যালারি': 'Video Gallery',
        'যোগাযোগ ও নীতিমালা': 'Contact & Legal',
        'যোগাযোগ ও কমিউনিটি': 'Contact & Community',
        'কন্টাক্ট ইনফরমেশন': 'Contact Information',
        'হোয়াটসঅ্যাপ কমিউনিটি': 'WhatsApp Community',
        'গোপনীয়তা নীতি (Privacy Policy)': 'Privacy Policy',
        'শর্তাবলি (Terms & Conditions)': 'Terms & Conditions',
        'সাধারণ জিজ্ঞাসা (FAQ)': 'Frequently Asked Questions',
        'নতুন সদস্য আবেদন': 'New Member Form',
        'রেজিস্ট্রেশন ফর্ম': 'Registration Form',
        'সদস্য তালিকা': 'Member List',
        'যোগাযোগ': 'Contact',
        'পড়ার সুবিধা': 'Display & Reading',
        'জেলা ও সিটি কর্পোরেশন কমিটি নেটওয়ার্ক': 'District & City Corporation Committee Network',
        'ন্যায্য দাবি ও ৫০% আনুতোষিক ফেরৎ': 'Fair Demands & 50% Gratuity Restoration',
        'জাতীয় পেনশন দিবস ও স্বতন্ত্র মন্ত্রণালয়': 'National Pension Day & Dedicated Ministry',
        'সর্বক্ষেত্রে Same Grade Same Pension নীতি': 'Same Grade Same Pension Policy Everywhere',
        'অধিকার ও সদস্যপদ প্রক্রিয়া': 'Rights & Membership Process',
        'সদস্য নিবন্ধন ফর্ম পূরণ করুন →': 'Complete Membership Registration →',
        'দশ দফা দাবি দেখুন →': 'Explore 10 Demands →',
        'নতুন সদস্য নিবন্ধন': 'New Member Registration',
        '১০ দফা ন্যায্য দাবি': '10-Point Fair Demands',
        '২৭ জুন জাতীয় পেনশন দিবস': '27 June National Pension Day',
        '৬৪+': '64+',
        '১০ দফা': '10 Points',
        '২০২৮': '2028',
        'সম্মানিত পেনশনার ভাই ও বোনেরা, আমাদের ন্যায্য আহ্বান': 'Respected Pensioner Brothers &amp; Sisters, <span class="pks-red-accent">Our Just Appeal</span>',
        'সারা জীবন শ্রম ও মেধা দিয়ে দেশ ও সমাজের সেবা করার পর শেষ বয়সে মর্যাদার সাথে বেঁচে থাকা প্রতিটি নাগরিকের মৌলিক অধিকার। কিন্তু বর্তমান পেনশন ব্যবস্থায় অমানবিক বৈষম্য, জটিলতা এবং বাজার দরের সাথে অসামঞ্জস্য ভাতার কারণে অবসরপ্রাপ্ত প্রবীণ নাগরিকগণ চরম মানবেতর জীবনযাপন করতেছেন।': 'After dedicating a lifetime of labor and intellect to the nation and society, living with dignity in old age is a fundamental right of every citizen. Yet due to inhumane disparities, administrative hurdles, and allowances mismatched with market prices, retired senior citizens are enduring severe hardship.',
        'মানবিক বিবেচনায় অবিলম্বে ৫০% কর্তনকৃত আনুতোষিক ফেরৎ, পেনশনবিধি-১৯৯৪ পুনরুদ্ধার এবং স্বতন্ত্র প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠার জন্য সদাশয় সরকারের প্রতি জোর দাবি জানাচ্ছি।': 'On humanitarian grounds, we strongly urge the Government to return the deducted 50% gratuity, reinstate Pension Rules-1994, and establish a dedicated Ministry for Senior Welfare.',
        'আমাদের কার্যপ্রক্রিয়া ও রোডম্যাপ': 'Our Action <span class="pks-red-accent">Process &amp; Roadmap</span>',
        'ধাপে ধাপে ৬৪ জেলার অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের ঐক্যবদ্ধ করে ন্যায্য পেনশন অধিকার ও প্রবীণ মর্যাদা প্রতিষ্ঠার সুস্পষ্ট কর্মপদ্ধতি।': 'A structured step-by-step roadmap uniting retired officers and staff across 64 districts to secure fair pension rights and senior dignity.',
        'অনলাইন সদস্যপদ গ্রহণ ও যাচাই': 'Online Membership Application & Verification',
        'মূল ৪-ধাপের অনলাইন ফর্মে নাম, দপ্তর, PPO/ePPO ও পাসপোর্ট ছবিসহ আবেদন এবং অ্যাডমিন অনুমোদনের মাধ্যমে পাবলিক প্রোফাইল প্রাপ্তি।': 'Apply via the official 4-step online form with name, office, PPO/ePPO, and photo to receive a verified public profile upon approval.',
        '১০ দফা ন্যায্য দাবিতে ঐক্যবদ্ধ হওয়া': 'Uniting Around the 10 Fair Demands',
        'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ, সর্বনিম্ন পেনশন ২০,০০০/- ও চিকিৎসা ভাতা ১৫,০০০/- টাকা আদায়ে সম্মিলিত সমর্থন।': 'Collective advocacy for returning the 50% gratuity, 20,000/- BDT minimum pension, and 15,000/- BDT medical allowance.',
        '৬৪ জেলা ও ৮ বিভাগীয় নেটওয়ার্ক': '64 District & 8 Divisional Network',
        'বিভাগ, জেলা ও সিটি কর্পোরেশন সমন্বয় কমিটির মাধ্যমে সারাদেশের পেনশনারদের স্থানীয় সমস্যা সমাধান ও যোগাযোগ।': 'Local coordination and issue resolution across all divisional, district, and city corporation committees nationwide.',
        '২৭ জুন জাতীয় পেনশন দিবস ও স্বাস্থ্যসেবা': '27 June National Pension Day & Healthcare',
        'প্রতি বছর ২৭ জুন পেনশন দিবস পালন, ফ্রি মেডিকেল ক্যাম্প, প্রবীণ পাঠাগার ও রেশন-যাতায়াত সুবিধা বাস্তবায়ন।': 'Annual observance of 27 June National Pension Day, free medical camps, senior libraries, and ration-transport privileges.',
        'জুলাই ২০২৮: Same Grade Same Pension': 'July 2028: Same Grade Same Pension',
        'স্বতন্ত্র প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠাসহ সামরিক ও বেসামরিক সর্বক্ষেত্রে সম-গ্রেড ও সম-পেনশন নীতি চালু।': 'Establishing a dedicated Senior Welfare Ministry and implementing uniform Same Grade Same Pension across military and civil services.',

        /* Hero Slides & Quick Reg Card */
        'পেনশনার কল্যাণ সমিতি, বাংলাদেশ · সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধনপ্রাপ্ত': 'Pensioners Welfare Association, Bangladesh · Registered by Dept. of Social Services',
        'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ চাই': 'Return the Deducted <span class="has-sky-color">50% Gratuity</span>',
        'ন্যায়ভিত্তিক, বৈষম্যহীন এবং মানবিক পেনশন নীতি প্রণয়নসহ পেনশনার ও দেশের প্রবীণ নাগরিকদের জন্য স্বতন্ত্র মন্ত্রণালয় প্রতিষ্ঠায় ঐক্যবদ্ধ হোন।': 'Unite for a fair, non-discriminatory, and humane pension policy and a dedicated Ministry for pensioners and senior citizens.',
        'দশ দফা দাবি দেখুন': 'Explore 10 Demands',
        'মূল লিফলেট (PDF)': 'Original Leaflet (PDF)',
        'স্থাপিত: ২০২৬ · ৬৪ জেলায় সাংগঠনিক বিস্তার': 'Established 2026 · Nationwide 64-District Network',
        'সর্বক্ষেত্রে Same Grade Same Pension ২০২৮': '<span class="has-sky-color">Same Grade Same Pension</span> Across All Services 2028',
        'প্রতি বছর ২৭ জুন জাতীয় পেনশন দিবস পালন ও পেনশনারদের ন্যায্য অধিকার প্রতিষ্ঠায় সারা বাংলাদেশের অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের সম্মিলিত উদ্যোগ।': 'A collective initiative of retired officers and staff across Bangladesh to observe 27 June as National Pension Day and secure pensioners’ fair rights.',
        'নিবন্ধন ফর্ম পূরণ করুন': 'Complete Registration Form',
        'নির্বাহী কমিটি ২০২৫–২৬': 'Executive Committee 2025–26',
        'পারিবারিক নিরাপত্তা ও প্রবীণ মর্যাদা': 'Family Security & Senior Citizens’ Dignity',
        'সর্বনিম্ন পেনশন ২০,০০০/- ও চিকিৎসা ভাতা ১৫,০০০/-': 'Minimum Pension 20,000/- & <span class="has-sky-color">Medical Allowance 15,000/-</span>',
        '২০ বছরের পারিবারিক পেনশন নিশ্চয়তা, ৬০+ বয়সে রেশন ও পরিবহন সুবিধা এবং বিশেষ চাহিদাসম্পন্ন সন্তানদের জন্য ৩ প্রজন্ম পর্যন্ত পেনশন দাবি।': '20-year family pension guarantee, ration and transport privileges at 60+, and 3-generation pension coverage for dependents with special needs.',
        'কার্যক্রম ও সেবামূলক কাজ': 'Activities & Social Work',
        'সদস্য নামের তালিকা': 'Member Directory',
        'সদস্য নিবন্ধন ফর্ম': 'Member Registration Form',
        'সিনিয়র-বান্ধব': 'Senior-Friendly',
        'ফর্মের প্রথম ধাপ অনুযায়ী প্রাথমিক তথ্য দিয়ে পরবর্তী ধাপে পূর্ণাঙ্গ আবেদন সম্পন্ন করুন।': 'Enter your initial details following Step 1 of the official form to continue.',
        '১. পেনশনভোগীর পূর্ণ নাম (বাংলা) *': '1. Full Name of Pensioner (Bangla) *',
        '২. পেনশনভোগীর পূর্ণ নাম (ইংরেজি) *': '2. Full Name of Pensioner (English) *',
        '৩. মোবাইল / হোয়াটসঅ্যাপ *': '3. Mobile / WhatsApp *',
        '৪. ই-মেইল ঠিকানা *': '4. Email Address *',
        '৫. বর্তমান ডাকযোগাযোগের ঠিকানা *': '5. Present Postal Address *',
        'পরবর্তী ধাপ ও পূর্ণ ফর্ম →': 'Continue to Full Form →',
        'অথবা সরাসরি দেখুন: সদস্য ফি ও সুবিধা (১,৫০০/-) · সদস্য নামের তালিকা': 'Or view directly: <a href="/member-benefits/">Member Benefits &amp; Fees (1,500/-)</a> · <a href="/general-members/">Member Name List</a>',

        /* Appeal & 3 Strategic Pillars */
        'লিফলেটের উদ্বোধনী আহ্বান · PENSIONERS WELFARE ASSOCIATION, BANGLADESH': 'Leaflet Opening Appeal · PENSIONERS WELFARE ASSOCIATION, BANGLADESH',
        'সম্মানিত পেনশনার ভাই ও বোনেরা, আসসালামু আলাইকুম': 'Respected Pensioner Brothers and Sisters, Assalamu Alaikum',
        'সারা জীবন শ্রম ও মেধা দিয়ে দেশ ও সমাজের সেবা করার পর শেষ বয়সে মর্যাদার সাথে বেঁচে থাকা প্রতিটি নাগরিকের মৌলিক অধিকার। কিন্তু বর্তমান পেনশন ব্যবস্থায় অমানবিক বৈষম্য, জটিলতা এবং বাজার দরের সাথে অসামঞ্জস্য ভাতার কারণে অবসরপ্রাপ্ত প্রবীণ নাগরিকগণ চরম মানবেতর জীবনযাপন করতেছেন। মানবিক বিবেচনায় অবিলম্বে আমাদের ন্যায্য অধিকার প্রতিষ্ঠা করার জন্য সদাশয় সরকারের প্রতি জোর দাবি জানাচ্ছি।': 'After dedicating a lifetime of labor and intellect to the nation and society, living with dignity in old age is a fundamental right of every citizen. Yet due to inhumane disparities, administrative hurdles, and allowances mismatched with market prices, retired senior citizens are enduring severe hardship. On humanitarian grounds, we strongly urge the Government to restore our rightful entitlements immediately.',
        'স্বতন্ত্র মন্ত্রণালয়': 'Dedicated Ministry',
        'পেনশনার ও প্রবীণ কল্যাণ মন্ত্রণালয় প্রতিষ্ঠা ও স্বচ্ছ হিসাব সংরক্ষণ': 'Establishment of a Ministry of Pensioners & Senior Welfare with transparent accounting',
        '২৭ জুন': '27 June',
        'প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” পালনের দাবি': 'Demand to observe 27 June every year as “National Pension Day”',
        'জুলাই ২০২৮': 'July 2028',
        'সর্বক্ষেত্রে (সামরিক/বেসামরিক) “Same Grade Same Pension” নীতি চালু': 'Implementation of “Same Grade Same Pension” across Military & Civil services',

        /* 10 Demands Grid & Showcase */
        'আমাদের ১০ দফা ন্যায্য দাবীসমূহ': 'Our 10-Point Charter of Fair Demands',
        'সকল ১০ দফা ও বিস্তারিত': 'All 10 Demands & Details',
        'স্লাইডার / সোয়াইপ': 'Slider / Swipe',
        'সংক্ষিপ্ত তালিকা': 'Compact List',
        'বক্স গ্রিড': 'Box Grid',
        'বিস্তারিত তালিকা': 'Detailed List',
        'পেনশনার কল্যাণ সমিতি, বাংলাদেশের মূল বাংলা লিফলেট থেকে গৃহীত ১০ দফা ন্যায্য দাবিসমূহ। নিচের ভিউয়িং স্টাইল ও বিষয়ভিত্তিক ফিল্টার ব্যবহার করে আপনার সুবিধামতো পড়ুন:': 'The 10-point charter of fair demands adopted from the official Bengali leaflet of Pensioners Welfare Association, Bangladesh. Use the viewing styles and topic filters below to read comfortably:',
        '← পূর্ববর্তী': '← Previous',
        'পরবর্তী →': 'Next →',
        'মোবাইল বা মাউসে বাম-ডানে সোয়াইপ করে অথবা নম্বর ট্যাপ করে সবগুলো দফা দেখুন': 'Swipe left/right or tap a demand number below to explore all 10 points',
        'বিস্তারিত পড়ুন →': 'Read Details →',
        '০১. পেনশনবিধিতে সংশোধন ও ন্যায্যতা প্রতিষ্ঠাকরণ': '01. Return of Deducted 50% Gratuity & 10-Year Reinstatement',
        '০১. ৫০% কর্তনকৃত আনুতোষিক ফেরৎ ও ১০ বছরে পুনর্বহাল': '01. Return of Deducted 50% Gratuity & 10-Year Reinstatement',
        'ক) ৫০% আনুতোষিক প্রাপ্তদের অর্থ ৫০% ফেরৎ বা ৫০% পেনশন বৃদ্ধি; খ) ১০০% উত্তোলনকারীদের ১০ বছরে পেনশন পুনর্বহাল; গ) ০১/০৭/২০১৭ থেকে ১০% কাটা বকেয়া ও দ্বিগুণ ভাতা।': '<strong>a)</strong> 50% gratuity refund or 50% pension increase; <strong>b)</strong> Reinstatement after 10 years for 100% commuters; <strong>c)</strong> 10% arrears since 01/07/2017 & double allowances.',
        '০২. পেনশনবিধি-১৯৯৪ পুনরায় চালুকরণ': '02. Reinstatement of Pension Rules-1994',
        'পেনশন কার্যক্রম সহজীকরণসহ ৫০% কিংবা ১০০% আনুতোষিক গ্রহণের স্বাধীন সিদ্ধান্ত চাকুরীরত অর্থের মালিকানা হিসাবে পেনশনারের উপর ছেড়ে দিতে হবে।': 'Simplify pension rules and restore retirees’ independent right to choose 50% or 100% commutation under Pension Rules-1994.',
        '০৩. আনুতোষিকের হার বৃদ্ধিকরণ (৩৫০/- টাকা)': '03. Raising Gratuity Rate (350/- BDT per Unit)',
        'বাজার মূল্যের সাথে সঙ্গতি রেখে আনুতোষিক নির্ধারণের হার প্রতি ১ টাকায় ২৩০/- টাকার পরিবর্তে কমপক্ষে ৩৫০/- টাকা হারে আনুতোষিক নির্ধারণ এবং মাসিক পেনশন নির্ধারণ পদ্ধতি পরিবর্তন করতে হবে।': 'Raise gratuity calculation from 230/- to at least 350/- BDT per unit to match living costs and update monthly pension formulas.',
        '০৪. সর্বনিম্ন পেনশন ২০ হাজার টাকা নির্ধারণ': '04. Minimum Monthly Pension of 20,000/- BDT',
        '৩০/০৬/২০১৭ তারিখের পূর্বের পেনশনারদের জমাকৃত আনুতোষিকের টাকার বর্তমান মূল্য অনুযায়ী ষাটোর্ধ (৬০) বছর বয়সী দুই সদস্যের পরিবার পরিচালনার জন্য বাড়ি ভাড়াসহ অন্যান্য খরচ মিটানোর প্রয়োজনে সর্বনিম্ন পেনশন ২০,০০০/- টাকা নির্ধারণ করতে হবে।': 'Fix minimum pension at 20,000/- BDT for 60+ two-member households based on pre-2017 gratuity value to cover housing and essentials.',
        '০৫. সিনিয়র সিটিজেন সুবিধা (৬০+ রেশন/ভাতা)': '05. Senior Citizen Privileges (60+ Ration / Allowance)',
        'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের মানবিক কারণে সিনিয়র সিটিজেন ঘোষণা করে দুই ইউনিট রেশন বা সমপরিমাণ ভাতা প্রদান করতে হবে।': 'Recognize all 60+ pensioners as Senior Citizens and provide two units of ration or equivalent allowance.',
        '০৬. পারিবারিক পেনশন ও ২০ বছরের নিশ্চয়তা': '06. Family Pension & 20-Year Guarantee',
        'পারিবারিক পেনশন কমপক্ষে ২০ বছর চালু রাখতে হবে, ২০ বছরের পূর্বে বিলুপ্ত করা যাবে না।': 'Family pension must remain guaranteed for at least 20 years and cannot be terminated earlier.',
        '০৭. বিশেষ ক্ষেত্রে তিন প্রজন্ম পর্যন্ত পেনশন': '07. Three-Generation Pension in Special Cases',
        'নেহায়েত মানবিক দিক বিবেচনা নিয়ে বিশেষ ক্ষেত্রে (বিশেষ চাহিদাসম্পন্ন সদস্যদের ক্ষেত্রে) তিন প্রজন্ম পর্যন্ত পেনশনের আওতায় আনতে হবে।': 'On humanitarian grounds, extend pension protection up to three generations for dependents with special needs.',
        '০৮. মৃত্যুজনিত সহায়তা ও চিকিৎসা ভাতা (১৫,০০০/-)': '08. Funeral Support & Medical Allowance (15,000/- BDT)',
        'মৃত্যুজনিত কারণে পেনশনারদের দাফন খরচ পরিশোধ এবং জটিল রোগের চিকিৎসার জন্য আর্থিক প্রিমিয়াম ভাতাসহ ৬৫ বছরের অধিক বয়সের পেনশনারদের চিকিৎসা ভাতা প্রতি মাসে সর্বনিম্ন ১৫,০০০/- টাকা করতে হবে।': 'Provide funeral support, chronic care coverage, and at least 15,000/- BDT monthly medical allowance for 65+ pensioners.',
        '০৯. দ্বিতীয় স্ত্রী/স্বামীর পেনশন': '09. Pension Coverage for Second Spouse',
        'পেনশনারদের স্ত্রী/স্বামীর মৃত্যুর পর দ্বিতীয় স্ত্রী/স্বামীকে রাষ্ট্রের স্বাধীন ও অসহায় নাগরিক হিসেবে পেনশনের আওতায় আনতে হবে।': 'Bring surviving second spouses into regular family pension protection as independent citizens.',
        '১০. প্রবীণ নাগরিকের বিশেষ মর্যাদা (৬০+)': '10. Special Senior Citizen Status & Priority (60+)',
        'ষাটোর্ধ (৬০) বছর বয়সী সকল পেনশনারদের “প্রবীণ নাগরিকের বিশেষ মর্যাদা” প্রদানপূর্বক ট্রেন, বাস ও চিকিৎসাকেন্দ্রসহ প্রয়োজনীয় ক্ষেত্রে বিশেষ সুবিধা প্রদান করতে হবে।': 'Grant Special Senior Citizen status at 60+ with priority access on trains, buses, and medical facilities.',

        /* Member List Section & Roster */
        'অনুমোদিত সদস্যদের নামের তালিকা': 'Directory of Approved Members',
        'অনুমোদিত সদস্যদের নামের তালিকা (সাধারণ ও আজীবন)': 'Approved Members Directory (General & Life)',
        'নির্বাহী কমিটির নামের তালিকা (২০২৫–২০২৬)': 'Executive Committee Directory (2025–2026)',
        'কেন্দ্রীয় নির্বাহী কমিটির তালিকা (২০২৫–২০২৬)': 'Central Executive Committee (2025–2026)',
        'কেন্দ্রীয় নির্বাহী পরিষদ · EXECUTIVE COMMITTEE': 'Central Executive Council · EXECUTIVE COMMITTEE',
        'পূর্ণাঙ্গ তালিকা ও প্রোফাইল': 'Full Directory & Profiles',
        'পূর্ণাঙ্গ ডিরেক্টরি': 'Full Directory',
        'প্রতিটি নামের ওপর ক্লিক করে সদস্যের বিস্তারিত পাবলিক প্রোফাইল দেখুন। (ভর্তি ফি ৫০০/- ও বার্ষিক ফি ১,০০০/-সহ মোট ১,৫০০/- টাকা নির্ধারিত; পূর্ণ তথ্য অ্যাডমিন যাচাইয়ের মাধ্যমে সংরক্ষিত থাকে।)': 'Click any member name to view their public profile. (Admission fee 500/- and annual fee 1,000/- total 1,500/-; sensitive credentials remain protected in admin review.)',
        'নিবন্ধিত ও যাচাইকৃত সদস্যবৃন্দ · VERIFIED DIRECTORY': 'Registered & Verified Members · VERIFIED DIRECTORY',
        'সাধারণ সদস্য ডিরেক্টরি · GENERAL MEMBERS BY DISTRICT': 'General Members Directory · BY DISTRICT',
        'নিবন্ধিত ও যাচাইকৃত সদস্যবৃন্দ': 'Registered & Verified Members',
        'অনুমোদিত সদস্যদের তালিকা': 'Approved Members Directory',
        'বিভাগ:': 'Division:',
        'জেলা:': 'District:',
        'জেলা (৬৪):': 'District (64):',
        'জেলা সার্চ:': 'Search District:',
        'চাকরি:': 'Service:',
        'প্রতি পাতায়:': 'Per Page:',
        'জেলা ফিল্টার:': 'Quick District Filter:',
        '✕ ফিল্টার মুছুন': '✕ Reset Filters',
        'সকল জেলা': 'All Districts',
        'কার্ড ভিউ': 'Card View',
        'স্তরভিত্তিক কার্ড': 'Hierarchy View',
        'কমপ্যাক্ট গ্রিড': 'Compact Grid',
        'প্রোফাইল দেখার ডিজাইন:': 'Profile View Style:',
        'ক্লাসিক কার্ড': 'Classic Card',
        'স্মার্ট আইডি কার্ড': 'Smart ID Card',
        'সারাংশ টেবিল ভিউ': 'Summary Table',
        'তালিকা': 'List View',
        'কোনো সদস্য খুঁজে পাওয়া যায়নি। অন্য নাম বা ফিল্টার চেষ্টা করুন।': 'No members found. Try a different name or filter.',
        'আজীবন সদস্য (Life Member)': 'Life Member',
        'সাধারণ সদস্য (General Member)': 'General Member',
        'সাধারণ সদস্য': 'General Member',
        'প্রোফাইল দেখুন →': 'View Profile →',
        'অফিসিয়াল বিজ্ঞপ্তি · NOTICE BOARD': 'Official Circulars · NOTICE BOARD',
        'অফিসিয়াল পরিপত্র ও বিজ্ঞপ্তি · NOTICE BOARD': 'Official Circulars · NOTICE BOARD',
        'সকল নোটিশ দেখুন →': 'All Notices →',
        'রেজিস্ট্রেশন ফর্ম পূরণ করুন': 'Fill Registration Form',
        'ঢাকা': 'Dhaka',
        'চট্টগ্রাম': 'Chattogram',
        'সিলেট': 'Sylhet',
        'রাজশাহী': 'Rajshahi',
        'খুলনা': 'Khulna',
        'রংপুর': 'Rangpur',
        'বরিশাল': 'Barishal',
        'মেম্বার বেনিফিট ও ফি': 'Member Benefits & Fees',

        /* Gallery, Annual Plan, WhatsApp Banner */
        'ফটো গ্যালারি, বাৎসরিক পরিকল্পনা ও কমিউনিটি': 'Photo Gallery, Annual Plan & Community',
        'সম্পূর্ণ ফটো গ্যালারি দেখুন →': 'View Full Photo Gallery →',
        'আরও ছবি ও সকল অ্যালবাম দেখুন →': 'See More Photos & All Albums →',
        'সম্পূর্ণ ফটো গ্যালারি (সকল অ্যালবাম) →': 'View Full Photo Gallery (All Albums) →',
        'সকল গ্যালারি দেখুন': 'View All Galleries',
        'সকল বিষয় (৯)': 'All Topics (9)',
        'মতবিনিময় ও দাবি (২)': 'Meetings & Demands (2)',
        'স্বাস্থ্য, শিক্ষা ও সমাজসেবা (৩)': 'Health, Education & Social Work (3)',
        'সাংস্কৃতিক, ক্রীড়া ও সম্মিলন (৪)': 'Cultural, Sports & Reunions (4)',
        'সাংস্কৃতিক ও সম্মিলন': 'Cultural & Reunions',
        'ক্রীড়া ও প্রবীণ ক্লাব': 'Sports & Senior Club',
        'স্বাস্থ্য ও ডিজিটাল সেবা': 'Health & Digital Service',
        'সমাজসেবা ও পাঠাগার': 'Social Work & Library',
        'পারিবারিক পেনশন': 'Family Pension',
        'আইনি সহায়তা ও নথি': 'Legal Aid & Docs',
        'বড় করে দেখুন →': 'View Large →',
        'বিস্তারিত পেজ →': 'Open Album Page →',
        '🔍 বড় ছবি': '🔍 Zoom Photo',
        '🔍 বড় করে দেখুন ও জুম করুন': '🔍 View Large & Zoom',
        '← ফটো গ্যালারিতে ফিরুন': '← Back to Photo Gallery',
        'মতবিনিময় সভা ও গ্যালারি': 'Seminars & Photo Gallery',
        'ঢাকাসহ দেশের বিভিন্ন জেলায় আয়োজিত সেমিনার, মতবিনিময় ও সাংগঠনিক কার্যক্রমের স্থিরচিত্র ও ভিডিও।': 'Photos and videos from seminars, consultations, and organizational events across Dhaka and all districts.',
        'বার্ষিক পরিকল্পনা ও রেজুলুশন': 'Annual Plan & Resolutions',
        '২০২৬–২০২৮ সাংগঠনিক রোডম্যাপ, রেজুলুশন স্লট, সমঝোতা স্মারক (MOU) ও সামাজিক স্বাস্থ্যসেবা কর্মসূচি।': 'Organizational roadmap 2026–2028, resolution slots, MOU partnerships, and social healthcare programs.',
        'বার্ষিক পরিকল্পনা': 'Annual Plan',
        'হোয়াটসঅ্যাপ কমিউনিটি ও সেবা': 'WhatsApp Community & Services',
        'সদস্যদের পারস্পরিক মতামত বিনিময় ও দ্রুত বার্তার জন্য অফিসিয়াল হোয়াটসঅ্যাপ কমিউনিটি ও স্বাস্থ্যসেবা।': 'Official WhatsApp Community and healthcare support for member coordination and instant announcements.',
        'সদস্যদের মতামত ও সরাসরি যোগাযোগ: WhatsApp Community': 'Direct Member Coordination: WhatsApp Community',
        'জটিল চ্যাট সিস্টেমের বদলে সহজে সবাই একসাথে মতামত শেয়ার ও জরুরি নোটিশ পেতে আমাদের হোয়াটসঅ্যাপ কমিউনিটিতে যুক্ত থাকুন।': 'Join our official WhatsApp Community for simple direct notices and collective discussion.',
        'কমিউনিটি বিস্তারিত →': 'Community Details →',

        /* FAQ & News/Notices */
        'সচরাচর জিজ্ঞাসিত প্রশ্ন (FAQ)': 'Frequently Asked Questions (FAQ)',
        'সদস্য নিবন্ধনের জন্য কী কী তথ্য ও ছবি প্রয়োজন এবং ফি কত?': 'What information, photos, and fees are required for membership registration?',
        'অফিসিয়াল ৪-ধাপের ফর্মে বাংলা ও ইংরেজি নাম, জন্ম তারিখ, NID নম্বর, রক্তের গ্রুপ, মোবাইল/হোয়াটসঅ্যাপ, চাকরির ধরন (Military/Civilian), অবসরকালীন পদবি ও PPO/ePPO নম্বর, উত্তরাধিকারীর তথ্য এবং ভর্তি ফি ৫০০/- ও বার্ষিক ১,০০০/-সহ মোট ১,৫০০/- টাকা পেমেন্ট তথ্য, ছবি ও স্বাক্ষর দিতে হয়।': 'The official 4-step form collects personal details (Bangla/English name, DOB, NID, blood group, mobile/WhatsApp), service history (Military/Civilian, PPO/ePPO, heir info), 1,500/- BDT fee payment details (500/- admission + 1,000/- annual), passport photo, and signature.',
        'ফর্মে দেওয়া আমার NID, PPO নম্বর ও মোবাইল নম্বর কি পাবলিকলি দেখাবে?': 'Will my NID, PPO/ePPO number, or personal phone be displayed publicly?',
        'না। শুধুমাত্র অ্যাডমিন প্যানেলে যাচাই ও অনুমোদনের জন্য সেগুলো গোপনীয়ভাবে সংরক্ষিত থাকে। পাবলিক সদস্য তালিকায় কেবল অনুমোদিত নাম, সদস্য নম্বর, জেলা, পদবি/দপ্তর ও প্রোফাইল ছবি দেখানো হয়।': 'No. Sensitive details are securely restricted to admin review only. Public directory profiles show only your approved name, member ID, district, designation/office, and photo.',
        '“Same Grade Same Pension” ও ২৭ জুন জাতীয় পেনশন দিবসের দাবিটি কী?': 'What are the “Same Grade Same Pension” & 27 June National Pension Day demands?',
        'মূল লিফলেট অনুযায়ী ২০২৮ সালের জুলাই মাসের মধ্যে সামরিক ও বেসামরিক সর্বক্ষেত্রে “Same Grade Same Pension” নীতি চালু করা এবং প্রতি বছর ২৭ জুনকে “জাতীয় পেনশন দিবস” ঘোষণা করার দাবি জানানো হয়েছে।': 'As stated in the official leaflet, the Association demands “Same Grade Same Pension” across military and civil services by July 2028 and recognition of 27 June as “National Pension Day”.',
        'গঠনতন্ত্র, রেজিস্ট্রেশন ডকুমেন্টস ও ফাউন্ডারদের তালিকা কোথায় পাওয়া যাবে?': 'Where can I find the Constitution, Registration Documents, and Founders List?',
        'ওপরের “পরিচিতি ও নথি” এবং “কমিটি ও নেটওয়ার্ক” মেনু থেকে গঠনতন্ত্র, রেজিস্ট্রেশন ডকুমেন্টস, ফাউন্ডারস নামের তালিকা, নির্বাহী কমিটি ২০২৫–২০২৬ ও উপদেষ্টা কমিটি দেখতে পারবেন।': 'Visit the “About & Docs” and “Committees & Network” menus above for Constitution, Registration Documents, Founders List, Executive Committee (2025–2026), and Advisory Committee.',
        /* News & Notice Board */
        'সর্বশেষ সংবাদ ও মিডিয়া (News)': 'Latest News & Media',
        'সব সংবাদ দেখুন →': 'View All News →',
        'নোটিশ বোর্ড (Notice Board)': 'Official Notice Board',
        'সর্বশেষ সংবাদ ও নোটিশ বোর্ড': 'Latest News & Notice Board',
        'সব সংবাদ': 'All News',
        'সাম্প্রতিক নোটিশসমূহ': 'Recent Notices',
        'কর্তনকৃত ৫০% আনুতোষিক ফেরৎ ও পেনশনবিধি সংশোধনের দাবি': 'Demand for Return of Deducted 50% Gratuity & Pension Rules Reform',
        '১০ দফা দাবির ১নং দফায় ৫০% আনুতোষিক ফেরৎ বা সমপরিমাণ বৃদ্ধি ও ১০ বছরে পেনশন পুনর্বহালের আহ্বান।': 'Point 1 of the 10 demands calls for 50% gratuity refund or pension increase and 10-year reinstatement.',
        'জুলাই ২০২৮-এর মধ্যে “Same Grade Same Pension” চালুর দাবি': 'Demand to Introduce “Same Grade Same Pension” by July 2028',
        'সামরিক ও বেসামরিক সর্বক্ষেত্রে সমগ্রেড সমপেনশন নীতি এবং স্বতন্ত্র মন্ত্রণালয় প্রতিষ্ঠার যৌক্তিকতা।': 'Uniform pension parity across military and civil services plus a dedicated Pensioners Ministry.',
        '৬৫+ বয়সের পেনশনারদের চিকিৎসা ভাতা ১৫,০০০/- করার দাবি': 'Demand to Raise Medical Allowance to 15,000/- for 65+ Pensioners',
        'জটিল রোগের প্রিমিয়াম ভাতা ও মৃত্যুজনিত দাফন সহায়তা পরিশোধে সমিতির অবস্থান।': 'Association position on chronic care allowances and funeral support for senior pensioners.',
        'বিজ্ঞপ্তি: ৪-ধাপের অনলাইন সদস্য নিবন্ধন ফর্ম চালু': 'Notice: Official 4-Step Online Member Registration Launched',
        'দেশের সকল জেলার অবসরপ্রাপ্ত কর্মকর্তা-কর্মচারীদের জন্য অনলাইন সদস্য ফর্ম ও ফি কাঠামো প্রকাশিত।': 'Online membership form and fee structure published for retired officers and staff across all districts.',
        'বিজ্ঞপ্তি: প্রতি বছর ২৭ জুন “জাতীয় পেনশন দিবস” পালন': 'Notice: Annual Observance of “National Pension Day” on 27 June',
        '৬৪ জেলা ও সিটি কর্পোরেশন কমিটির প্রস্তুতি ও আলোচনা সভার নির্দেশনা।': 'Guidance for all 64 district and city corporation committees to organize seminars and outreach.',
        'বিজ্ঞপ্তি: ২০২৫–২০২৬ নির্বাহী কমিটি ও বার্ষিক পরিকল্পনা': 'Notice: 2025–2026 Executive Committee & Annual Plan',
        'কেন্দ্রীয় ও উপদেষ্টা কমিটির সমন্বয় এবং বার্ষিক রেজুলুশন স্লট হালনাগাদ প্রসঙ্গে।': 'Coordination with central & advisory committees and updating annual resolution slots.',
        'Read more': 'Read more',
        'আরও পড়ুন': 'Read more',
        'বিস্তারিত পড়ুন': 'Read more',
        'বিস্তারিত দেখুন': 'View details',
        'খুঁজুন': 'Search',

        /* Membership Page & Wizard */
        'রেজিস্ট্রেশন ফর্ম · MEMBER REGISTRATION': 'Registration Form · MEMBER REGISTRATION',
        'সদস্য রেজিস্ট্রেশন ফর্ম (৪ ধাপ)': 'Member Registration Form (4 Steps)',
        'পেনশনার কল্যাণ সমিতি, বাংলাদেশের অফিসিয়াল ৪-ধাপের অনলাইন সদস্য নিবন্ধন ফর্ম।': 'Official 4-step online member registration form of Pensioners Welfare Association, Bangladesh.',
        'ধাপ ১': 'Step 1',
        'ব্যক্তিগত তথ্য: বাংলা/ইংরেজি নাম, NID, রক্ত ও ঠিকানা': 'Personal Info: Bangla/English Name, NID, Blood & Address',
        'ধাপ ২': 'Step 2',
        'চাকরিসংক্রান্ত: Military/Civilian, PPO ও উত্তরাধিকারী': 'Service Info: Military/Civilian, PPO & Legal Heir',
        'ধাপ ৩–৪': 'Steps 3–4',
        'সম্মতি, ১,৫০০/- ফি, ছবি, স্বাক্ষর ও ঘোষণা': 'Consent, 1,500/- Fee, Photo, Signature & Declaration',
        'অনলাইন সদস্য নিবন্ধন ফর্ম · OFFICIAL FORM': 'Online Member Registration Form · OFFICIAL FORM',
        'পেনশনার কল্যাণ সমিতি, বাংলাদেশ — সদস্য নিবন্ধন ফর্ম': 'Pensioners Welfare Association, Bangladesh — Registration Form',
        '১. ব্যক্তিগত তথ্য': '1. Personal Info',
        '২. চাকরিসংক্রান্ত তথ্য': '2. Service Info',
        '৩. সমিতি সংক্রান্ত তথ্য': '3. Association Info',
        '৪. তথ্য প্রদানের ঘোষণা': '4. Declaration & Submit',
        '← পূর্ববর্তী ধাপ': '← Previous Step',
        'পরবর্তী ধাপ →': 'Next Step →',
        'আবেদন জমা দিন (Submit)': 'Submit Application',

        /* Footer */
        'গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তর কর্তৃক নিবন্ধনপ্রাপ্ত': 'Registered by the Department of Social Services, Govt. of Bangladesh',
        'সর্বশেষ তথ্য জানুন': 'Stay Informed',
        '১০ দফা ন্যায্য দাবি, পেনশনবিধি-১৯৯৪, ২৭ জুন জাতীয় পেনশন দিবস ও ৬৪ জেলার সাংগঠনিক কার্যক্রমের নিয়মিত আপডেট অনুসরণ করুন।': 'Follow regular updates on our 10 demands, Pension Rules-1994, 27 June National Pension Day, and 64-district activities.',
        'গুরুত্বপূর্ণ লিংক': 'Quick Links',
        'যোগাযোগ ও দপ্তর': 'Contact & Secretariat',
        'আমাদের ১০ দফা দাবি': 'Our 10 Demands',
        'সদস্যদের নামের তালিকা ও প্রোফাইল': 'Members Name List & Profiles',
        'গঠনতন্ত্র ও রেজিস্ট্রেশন নথি': 'Constitution & Registration Docs',
        'বার্ষিক পরিকল্পনা ও রেজুলুশন': 'Annual Plan & Resolutions',
        'ফটো ও ভিডিও গ্যালারি': 'Photo & Video Gallery',
        'সেবামূলক কাজ ও হেলথ কেয়ার': 'Social Work & Healthcare',
        'সভাপতি: লেঃ কমান্ডার এসএম মনিরুল ইসলাম (অব: বি এন)মোবাইল: 01316-XXXXXX (ডেমো)': '<strong>President:</strong> Lt. Cdr. SM Monirul Islam (Retd. BN)<br>Mobile: 01316-XXXXXX (Demo)',
        'সাধারণ সম্পাদক: প্রকৌশলী এমএইচ রশিদমোবাইল: 01711-XXXXXX (ডেমো)': '<strong>General Secretary:</strong> Engr. MH Rashid<br>Mobile: 01711-XXXXXX (Demo)',
        'সাংগঠনিক ও অর্থ: 01718-XXXXXX / 01711-XXXXXX': '<strong>Organising & Finance:</strong> 01718-XXXXXX / 01711-XXXXXX',
        'পরিচিতি': 'About',
        'গঠনতন্ত্র': 'Constitution',
        'সাধারণ জিজ্ঞাসা': 'FAQ',
        'গোপনীয়তা নীতি': 'Privacy Policy',
        'শর্তাবলি': 'Terms',
        'পূর্ণাঙ্গ তালিকা দেখুন →': 'View Full Directory →',
        'হোয়াটসঅ্যাপ কমিউনিটিতে যোগ দিন': 'Join WhatsApp Community',
        'সদস্য হোন': 'Become a Member'
    };

    const langButtons = Array.from(document.querySelectorAll('[data-pks-lang]'));
    const textTargets = [];

    function collectTargets() {
        const selectors = [
            '.primary-nav a',
            '.primary-nav .wp-block-navigation-item__label',
            '.pks-header-membership-cta a',
            '.header-cta-pills a',
            '.pks-a11y-toggle [data-pks-t]',
            '.hero-content .eyebrow',
            '.hero-content h1',
            '.hero-content h2',
            '.hero-content p:not(.eyebrow)',
            '.hero-content .wp-block-button__link',
            '.subpage-cover-content .eyebrow',
            '.subpage-cover-content h1',
            '.subpage-cover-content p:not(.eyebrow)',
            '.pks-hero-form-card h2',
            '.pks-hero-form-badge',
            '.pks-hero-form-sub',
            '.pks-quick-form label',
            '.pks-quick-submit',
            '.pks-quick-note',
            '.section-band .eyebrow',
            '.section-band h2',
            '.section-band h3',
            '.section-band p',
            '.section-band li',
            '.section-heading .wp-block-button__link',
            '.section-band .wp-block-buttons .wp-block-button__link',
            '.pks-stat-card p',
            '.pks-crimson-ribbon-track span:not(.pks-crimson-ribbon-dot)',
            '.pks-crimson-stat-num',
            '.pks-crimson-stat-lbl',
            '.pks-process-pill',
            '.pks-process-body h3',
            '.pks-process-body p',
            '.pks-demand-num',
            '.pks-demand-card h3',
            '.pks-demand-card p',
            '.pks-demand-card a',
            '.pks-gallery-page-btn',
            '.pks-gallery-zoom-btn',
            '.pks-filter-pill',
            '.pks-gallery-title',
            '.pks-gallery-desc',
            '.pks-gallery-meta',
            '.pks-gallery-tag',
            '.pks-dmode-btn',
            '.pks-dnav-btn',
            '.pks-demands-swipe-hint',
            '.pks-roster-kicker',
            '.pks-roster-head h3',
            '.pks-roster-filter',
            '.pks-roster-view-btn',
            '.pks-roster-select-wrap label',
            '.pks-district-chips-label',
            '.pks-roster-reset',
            '.pks-profile-style-label',
            '.pks-profile-style-btn',
            '.pks-roster-count',
            '.pks-roster-empty',
            '.pks-tier-pill',
            '.pks-meta-chip',
            '.pks-table-profile-btn',
            '.pks-notice-eyebrow',
            '.pks-notice-board-head h3',
            '.pks-notice-all-link',
            '.resource-grid h3',
            '.resource-grid p',
            '.pks-whatsapp-banner h3',
            '.pks-whatsapp-banner p',
            '.pks-whatsapp-banner a',
            '.pks-faq-band h2',
            '.pks-faq-band summary',
            '.pks-faq-band p',
            '.cards .wp-block-post-title a',
            '.cards .wp-block-post-excerpt__excerpt',
            '.cards .wp-block-post-excerpt__more-link',
            '.agenda-list .wp-block-post-title a',
            '.agenda-list .wp-block-post-excerpt__excerpt',
            '.agenda-list .wp-block-post-excerpt__more-link',
            '.pks-notice-grid .wp-block-post-title a',
            '.pks-notice-grid .wp-block-post-excerpt__excerpt',
            '.pks-notice-grid .wp-block-post-excerpt__more-link',
            '.wp-block-search__button',
            '.pks-membership-head .eyebrow',
            '.pks-membership-head h2',
            '.pks-step-label',
            '.pks-actions button',
            '.pks-actions a',
            '.footer-bn-title',
            '.footer-main-cols h3',
            '.footer-main-cols p',
            '.footer-main-cols a',
            '.footer-cta-row .wp-block-button__link',
            '.footer-legal-links a'
        ];
        const seen = new Set();
        document.querySelectorAll(selectors.join(', ')).forEach((el) => {
            if (seen.has(el)) return;
            seen.add(el);
            if (!el.dataset.pksBnHtml) {
                el.dataset.pksBnHtml = el.innerHTML;
                el.dataset.pksBnText = el.textContent.replace(/\s+/g, ' ').trim();
            }
            textTargets.push(el);
        });
    }

    const bnDig = ['০', '১', '২', '৩', '৪', '৫', '৬', '৭', '৮', '৯'];
    const toEnDigits = (s) => String(s).replace(/[০-৯]/g, (d) => String(bnDig.indexOf(d)));
    const toBnDigits = (s) => String(s).replace(/\d/g, (d) => bnDig[Number(d)]);

    function translateDynamicEn(key) {
        if (EN_MAP[key]) return EN_MAP[key];
        let m = key.match(/^দফা ([\d০-৯]+)$/);
        if (m) return 'Point ' + toEnDigits(m[1]);
        m = key.match(/^মোট ([\d০-৯]+) জন সদস্য তালিকাভুক্ত.*$/);
        if (m) return 'Showing ' + toEnDigits(m[1]) + ' listed members';
        m = key.match(/^([\d০-৯]+) জন তালিকাভুক্ত$/);
        if (m) return toEnDigits(m[1]) + ' Listed';
        m = key.match(/^সকল \(([\d০-৯]+)\)$/);
        if (m) return 'All (' + toEnDigits(m[1]) + ')';
        m = key.match(/^আজীবন \(([\d০-৯]+)\)$/);
        if (m) return 'Life (' + toEnDigits(m[1]) + ')';
        m = key.match(/^সাধারণ সদস্য \(([\d০-৯]+)\)$/) || key.match(/^সাধারণ \(([\d০-৯]+)\)$/);
        if (m) return 'General (' + toEnDigits(m[1]) + ')';
        return null;
    }

    function syncOverlayHeaderOffset() {
        const covers = Array.from(document.querySelectorAll('.homepage-cover, .subpage-cover'));
        const header = document.querySelector('.wp-site-blocks > header');
        if (!covers.length || !header) return;
        if (window.innerWidth <= 960) {
            document.documentElement.style.removeProperty('--pks-header-h');
            covers.forEach((cover) => {
                cover.style.paddingTop = '';
                delete cover.dataset.pksSyncedPad;
            });
            return;
        }
        const headerH = Math.ceil(header.getBoundingClientRect().height);
        if (headerH > 50) {
            document.documentElement.style.setProperty('--pks-header-h', headerH + 'px');
            covers.forEach((cover) => {
                const minTop = cover.classList.contains('subpage-cover') ? headerH + 28 : headerH + 26;
                cover.style.setProperty('padding-top', minTop + 'px', 'important');
                cover.dataset.pksSyncedPad = '1';
            });
        }
    }

    function fitHeaderWordmark() {
        const titleEl = document.querySelector('.site-header .wp-block-site-title a');
        const subEl = document.querySelector('.site-header .brand-sub-name');
        const estdEl = document.querySelector('.site-header .brand-sub-estd');
        const estdLine1 = document.querySelector('.site-header .brand-estd-line1');
        if (!titleEl || !subEl) return;
        subEl.style.fontSize = '';
        subEl.style.letterSpacing = '';
        if (estdEl) {
            estdEl.style.fontSize = '';
            estdEl.style.maxWidth = '';
        }
        if (estdLine1) {
            estdLine1.style.whiteSpace = '';
        }
        if (window.innerWidth <= 960) return;

        const rawTitleW = titleEl.getBoundingClientRect().width;
        const targetW = Math.min(270, rawTitleW);
        if (!targetW || targetW < 80) return;

        const isBnSub = subEl.classList.contains('is-bn-sub') || /[\u0980-\u09FF]/.test(subEl.textContent);
        if (isBnSub) {
            subEl.style.letterSpacing = '0px';
        } else {
            subEl.style.fontSize = '10px';
            subEl.style.letterSpacing = '0px';
            const baseW = subEl.getBoundingClientRect().width;
            if (baseW) {
                let nextPx = Math.max(6.0, Math.min(10.5, 10 * (targetW / baseW)));
                subEl.style.fontSize = nextPx.toFixed(2) + 'px';
                const adjustedW = subEl.getBoundingClientRect().width;
                if (adjustedW > targetW) {
                    nextPx = Math.max(5.5, nextPx * (targetW / adjustedW));
                    subEl.style.fontSize = nextPx.toFixed(2) + 'px';
                }
            }
        }

        if (estdEl && estdLine1) {
            estdEl.style.maxWidth = targetW + 'px';
            estdEl.style.fontSize = '9px';
            estdLine1.style.whiteSpace = 'nowrap';
            const l1W = estdLine1.getBoundingClientRect().width;
            if (l1W > targetW) {
                let ePx = Math.max(5.8, Math.min(9.0, 9.0 * (targetW / l1W)));
                estdEl.style.fontSize = ePx.toFixed(2) + 'px';
                const adjL1 = estdLine1.getBoundingClientRect().width;
                if (adjL1 > targetW) {
                    ePx = Math.max(5.6, ePx * (targetW / adjL1));
                    estdEl.style.fontSize = ePx.toFixed(2) + 'px';
                }
            }
        }
    }

    function applyLanguage(lang) {
        if (!textTargets.length) collectTargets();
        document.documentElement.lang = lang === 'en' ? 'en-US' : 'bn';

        textTargets.forEach((el) => {
            if (lang === 'bn') {
                el.innerHTML = el.dataset.pksBnHtml;
                return;
            }
            const key = el.dataset.pksBnText;
            const translated = translateDynamicEn(key);
            if (translated) {
                if (translated.includes('<')) {
                    el.innerHTML = translated;
                } else {
                    el.textContent = translated;
                }
            }
        });

        document.querySelectorAll('.pks-quick-form input').forEach((input) => {
            if (!input.dataset.pksBnPh && input.placeholder) input.dataset.pksBnPh = input.placeholder;
            if (!input.dataset.pksBnPh) return;
            const phMap = {
                'যেমন: মোঃ মাহবুবুর রহমান': 'e.g. মোঃ মাহবুবুর রহমান',
                'যেমন: মিরপুর-১০, ঢাকা': 'e.g. Mirpur-10, Dhaka'
            };
            input.placeholder = lang === 'en' ? (phMap[input.dataset.pksBnPh] || input.dataset.pksBnPh) : input.dataset.pksBnPh;
        });

        const siteTitleLinks = document.querySelectorAll('.site-header .wp-block-site-title a, .footer-brand .wp-block-site-title a');
        siteTitleLinks.forEach((a) => {
            a.textContent = lang === 'en' ? 'Pensioners Welfare Association, Bangladesh' : 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ';
        });
        const taglineEl = document.querySelector('.site-header .brand-tagline');
        if (taglineEl) {
            const subName = document.createElement('span');
            subName.className = lang === 'en' ? 'brand-sub-name is-bn-sub' : 'brand-sub-name';
            subName.textContent = lang === 'en' ? 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ' : 'Pensioners Welfare Association, Bangladesh';
            const subEstd = document.createElement('span');
            subEstd.className = 'brand-sub-estd';
            subEstd.innerHTML = '<span class="brand-estd-line1">গণপ্রজাতন্ত্রী বাংলাদেশ সরকারের সমাজসেবা অধিদপ্তর</span><br><span class="brand-estd-line2">কর্তৃক নিবন্ধনপ্রাপ্ত</span>';
            taglineEl.replaceChildren(subName, subEstd);
        }

        const siteCfg = window.pksSiteConfig || {};
        const logoBn = siteCfg.logoBnUrl || '/wp-content/themes/pensioner-kallyan/assets/logo-bn.png';
        const logoEn = siteCfg.logoEnUrl || '/wp-content/themes/pensioner-kallyan/assets/logo.png';
        document.querySelectorAll('.site-header .wp-block-site-logo img, .footer-brand .wp-block-site-logo img').forEach((img) => {
            img.src = lang === 'en' ? logoEn : logoBn;
            img.removeAttribute('srcset');
        });

        document.querySelectorAll('.header-search-pill input[type="search"], .footer-search-pill input[type="search"]').forEach((input) => {
            if (!input.dataset.pksBnPlaceholder) input.dataset.pksBnPlaceholder = input.placeholder;
            input.placeholder = lang === 'en' ? 'Search demands, notices, members...' : input.dataset.pksBnPlaceholder;
        });

        document.querySelectorAll('.pks-roster-search').forEach((input) => {
            if (!input.dataset.pksBnPh && input.placeholder) input.dataset.pksBnPh = input.placeholder;
            if (input.dataset.pksBnPh) {
                input.placeholder = lang === 'en' ? 'Search name, office or ID...' : input.dataset.pksBnPh;
            }
        });

        langButtons.forEach((btn) => {
            const active = btn.dataset.pksLang === lang;
            btn.classList.toggle('is-active', active);
            btn.setAttribute('aria-pressed', active ? 'true' : 'false');
        });

        try {
            localStorage.setItem('pks_ui_lang', lang);
        } catch (e) {}

        document.dispatchEvent(new CustomEvent('pks:langchange', { detail: { lang } }));

        requestAnimationFrame(() => {
            fitHeaderWordmark();
            syncOverlayHeaderOffset();
        });
    }

    syncOverlayHeaderOffset();
    if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(() => {
            fitHeaderWordmark();
            syncOverlayHeaderOffset();
        });
    }
    window.addEventListener('resize', () => {
        fitHeaderWordmark();
        syncOverlayHeaderOffset();
    });

    if (langButtons.length) {
        const siteCfg = window.pksSiteConfig || {};
        langButtons.forEach((btn) => btn.addEventListener('click', () => applyLanguage(btn.dataset.pksLang)));
        let initLang = siteCfg.defaultLang || 'bn';
        try {
            const savedLang = localStorage.getItem('pks_ui_lang');
            if (savedLang === 'bn' || savedLang === 'en') initLang = savedLang;
        } catch (e) {}
        applyLanguage(initLang);
    }

    document.querySelectorAll('[data-pks-quick-reg]').forEach((form) => {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            const fd = new FormData(form);
            const payload = {
                name_bn: (fd.get('name_bn') || '').toString().trim(),
                name_en: (fd.get('name_en') || '').toString().trim(),
                mobile: (fd.get('mobile') || '').toString().trim(),
                email: (fd.get('email') || '').toString().trim(),
                present_address: (fd.get('present_address') || '').toString().trim()
            };
            try {
                sessionStorage.setItem('pks_prefill_reg', JSON.stringify(payload));
            } catch (err) {}
            window.location.href = '/membership/';
        });
    });

    document.querySelectorAll('[data-pks-roster]').forEach((roster) => {
        const filterBtns = Array.from(roster.querySelectorAll('[data-pks-roster-filter]'));
        const searchInput = roster.querySelector('[data-pks-roster-search]');
        const distSearchInput = roster.querySelector('[data-pks-district-search]');
        const divisionSelect = roster.querySelector('[data-pks-roster-division]');
        const districtSelect = roster.querySelector('[data-pks-roster-district]');
        const serviceSelect = roster.querySelector('[data-pks-roster-service]');
        const perPageSelect = roster.querySelector('[data-pks-roster-perpage]');
        const districtChips = Array.from(roster.querySelectorAll('[data-pks-district-chip]'));
        const resetBtn = roster.querySelector('[data-pks-roster-reset]');
        const pagerEl = roster.querySelector('[data-pks-roster-pager]');
        const rows = Array.from(roster.querySelectorAll('.pks-roster-row'));
        const countEl = roster.querySelector('[data-pks-roster-count]');
        const emptyEl = roster.querySelector('[data-pks-roster-empty]');

        const groupKey = roster.dataset.group || 'member';
        const defaultTier = roster.dataset.defaultTier || 'all';
        const defaultPerPage = roster.dataset.defaultPerpage || '12';
        let activeTier = defaultTier;
        let activeDivision = 'all';
        let activeDistrict = 'all';
        let activeService = 'all';
        let perPage = perPageSelect ? (perPageSelect.value === 'all' ? 0 : (parseInt(perPageSelect.value, 10) || 12)) : (parseInt(defaultPerPage, 10) || 12);
        let currentPage = 1;

        const supportsDivision = groupKey === 'member' || groupKey === 'district' || groupKey === 'divisional';
        const supportsPaging = groupKey === 'member' || groupKey === 'district';

        if (supportsDivision && divisionSelect) {
            try {
                const urlDiv = new URLSearchParams(window.location.search).get('division');
                if (urlDiv && Array.from(divisionSelect.options).some((opt) => opt.value === urlDiv)) {
                    activeDivision = urlDiv;
                    divisionSelect.value = urlDiv;
                }
            } catch (err) {}
        }
        if (districtSelect) {
            try {
                const urlDist = new URLSearchParams(window.location.search).get('district');
                if (urlDist && Array.from(districtSelect.options).some((opt) => opt.value === urlDist)) {
                    activeDistrict = urlDist;
                    districtSelect.value = urlDist;
                }
            } catch (err) {}
        }

        function syncDistrictControls(distQuery) {
            const dq = (distQuery || '').trim().toLowerCase();
            if (districtSelect) {
                Array.from(districtSelect.options).forEach((opt) => {
                    if (opt.value === 'all') {
                        opt.hidden = false;
                        return;
                    }
                    const divOk = activeDivision === 'all' || opt.dataset.div === activeDivision;
                    const optHay = (opt.value + ' ' + (opt.dataset.en || '') + ' ' + opt.textContent).toLowerCase();
                    const dqOk = !dq || optHay.includes(dq);
                    const ok = divOk && dqOk;
                    opt.hidden = !ok;
                    opt.disabled = !ok;
                });
                if (districtSelect.value !== activeDistrict) {
                    districtSelect.value = activeDistrict;
                }
            }
            districtChips.forEach((chip) => {
                const val = chip.dataset.pksDistrictChip || 'all';
                const divOk = val === 'all' || activeDivision === 'all' || chip.dataset.div === activeDivision;
                const dqOk = val === 'all' || !dq || chip.textContent.toLowerCase().includes(dq);
                chip.hidden = !(divOk && dqOk);
                const active = val === activeDistrict;
                chip.classList.toggle('is-active', active);
                chip.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
        }

        function syncTierButtons() {
            filterBtns.forEach((b) => {
                const active = (b.dataset.pksRosterFilter || 'all') === activeTier;
                b.classList.toggle('is-active', active);
                b.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
        }

        function renderPagination(totalMatched, totalPages, startIdx, endIdx) {
            if (!pagerEl) return;
            if (!supportsPaging || totalMatched === 0 || perPage === 0 || totalPages <= 1) {
                pagerEl.hidden = true;
                pagerEl.innerHTML = '';
                return;
            }
            pagerEl.hidden = false;
            const isEn = document.documentElement.lang.startsWith('en');
            const fmtNum = (n) => (isEn ? String(n) : toBnDigits(n));
            let html = `<button type="button" class="pks-page-btn" data-pks-page="${currentPage - 1}" ${currentPage <= 1 ? 'disabled' : ''}>‹ ${isEn ? 'Prev' : 'পূর্ববর্তী'}</button>`;
            html += '<div class="pks-page-nums">';
            for (let p = 1; p <= totalPages; p += 1) {
                if (totalPages > 7 && p > 2 && p < totalPages - 1 && Math.abs(p - currentPage) > 1) {
                    if (p === 3 || p === totalPages - 2) {
                        html += '<span class="pks-page-ellipsis">…</span>';
                    }
                    continue;
                }
                html += `<button type="button" class="pks-page-btn ${p === currentPage ? 'is-active' : ''}" data-pks-page="${p}" aria-current="${p === currentPage ? 'page' : 'false'}">${fmtNum(p)}</button>`;
            }
            html += '</div>';
            html += `<button type="button" class="pks-page-btn" data-pks-page="${currentPage + 1}" ${currentPage >= totalPages ? 'disabled' : ''}>${isEn ? 'Next' : 'পরবর্তী'} ›</button>`;
            html += `<span class="pks-page-summary">${isEn ? `Showing ${startIdx + 1}–${endIdx} of ${totalMatched} (Page ${currentPage}/${totalPages})` : `দেখানো হচ্ছে ${fmtNum(startIdx + 1)}–${fmtNum(endIdx)} / মোট ${fmtNum(totalMatched)} জন (পৃষ্ঠা ${fmtNum(currentPage)}/${fmtNum(totalPages)})`}</span>`;
            pagerEl.innerHTML = html;
        }

        function applyRosterFilters(scrollToTop) {
            const q = searchInput ? searchInput.value.trim().toLowerCase() : '';
            const dq = distSearchInput ? distSearchInput.value.trim().toLowerCase() : '';
            const isGeneral = groupKey === 'member';
            const matched = [];

            rows.forEach((row) => {
                const tierOk = !isGeneral || activeTier === 'all' || row.dataset.tier === activeTier;
                const divOk = !supportsDivision || activeDivision === 'all' || row.dataset.division === activeDivision;
                const distOk = !isGeneral || activeDistrict === 'all' || row.dataset.district === activeDistrict;
                const distSearchOk = !isGeneral || !dq || ((row.dataset.district || '') + ' ' + (row.dataset.distEn || '')).toLowerCase().includes(dq);
                const srvOk = !isGeneral || activeService === 'all' || row.dataset.service === activeService;
                const hay = (row.dataset.search || row.textContent || '').toLowerCase();
                const qOk = !q || hay.includes(q);
                const ok = tierOk && divOk && distOk && distSearchOk && srvOk && qOk;
                if (ok) {
                    matched.push(row);
                } else {
                    row.hidden = true;
                }
            });

            const totalMatched = matched.length;
            const effectivePerPage = supportsPaging ? perPage : 0;
            const totalPages = effectivePerPage > 0 ? Math.max(1, Math.ceil(totalMatched / effectivePerPage)) : 1;
            if (currentPage > totalPages) currentPage = totalPages;
            if (currentPage < 1) currentPage = 1;

            const startIdx = effectivePerPage > 0 ? (currentPage - 1) * effectivePerPage : 0;
            const endIdx = effectivePerPage > 0 ? Math.min(totalMatched, startIdx + effectivePerPage) : totalMatched;

            matched.forEach((row, idx) => {
                row.hidden = idx < startIdx || idx >= endIdx;
            });

            roster.querySelectorAll('[data-founder-tier-band]').forEach((band) => {
                const hasVisible = Array.from(band.querySelectorAll('.pks-roster-row')).some((r) => !r.hidden);
                band.hidden = !hasVisible;
            });

            if (emptyEl) emptyEl.hidden = totalMatched > 0;

            const isEn = document.documentElement.lang.startsWith('en');
            if (countEl) {
                if (totalMatched === 0) {
                    countEl.textContent = isEn ? '0 matching members found' : 'মোট ০ জন সদস্য পাওয়া গেছে';
                } else if (groupKey === 'committee') {
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} Executive Committee members`
                        : `মোট ${toBnDigits(totalMatched)} জন নির্বাহী কমিটির সদস্য তালিকাভুক্ত`;
                } else if (groupKey === 'founder') {
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} Founders`
                        : `মোট ${toBnDigits(totalMatched)} জন প্রতিষ্ঠাতা সদস্য তালিকাভুক্ত`;
                } else if (groupKey === 'advisory') {
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} Advisory Committee members`
                        : `মোট ${toBnDigits(totalMatched)} জন উপদেষ্টা পরিষদের সদস্য তালিকাভুক্ত`;
                } else if (groupKey === 'divisional') {
                    const divNote = activeDivision !== 'all' ? (isEn ? ` · ${activeDivision} Division` : ` · ${activeDivision} বিভাগ`) : '';
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} Divisional Committee coordinators${divNote}`
                        : `মোট ${toBnDigits(totalMatched)}টি বিভাগীয় কমিটির সমন্বয়ক তালিকাভুক্ত${divNote}`;
                } else if (groupKey === 'district') {
                    const divNote = activeDivision !== 'all' ? (isEn ? ` · ${activeDivision} Division` : ` · ${activeDivision} বিভাগ`) : '';
                    countEl.textContent = isEn
                        ? `Showing ${startIdx + 1}–${endIdx} of ${totalMatched} District coordinators${divNote}`
                        : `মোট ${toBnDigits(totalMatched)}টি জেলা কমিটির সমন্বয়ক তালিকাভুক্ত${divNote}${totalPages > 1 ? ` (পৃষ্ঠা ${toBnDigits(currentPage)}/${toBnDigits(totalPages)})` : ''}`;
                } else if (groupKey === 'citycorp') {
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} City Corporation committees`
                        : `মোট ${toBnDigits(totalMatched)}টি সিটি কর্পোরেশন কমিটির ইউনিট তালিকাভুক্ত`;
                } else if (groupKey === 'citycorp-north') {
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} North City Corporation members`
                        : `মোট ${toBnDigits(totalMatched)} জন উত্তর সিটি কর্পোরেশন কমিটির সদস্য ও সমন্বয়ক তালিকাভুক্ত`;
                } else if (groupKey === 'citycorp-south') {
                    countEl.textContent = isEn
                        ? `Showing ${totalMatched} South City Corporation members`
                        : `মোট ${toBnDigits(totalMatched)} জন দক্ষিণ সিটি কর্পোরেশন কমিটির সদস্য ও সমন্বয়ক তালিকাভুক্ত`;
                } else {
                    const contextParts = [];
                    if (activeDivision !== 'all') contextParts.push(activeDivision + (isEn ? ' Division' : ' বিভাগ'));
                    if (activeDistrict !== 'all') contextParts.push(activeDistrict + (isEn ? ' District' : ' জেলা'));
                    else if (dq) contextParts.push((isEn ? 'District: ' : 'জেলা সার্চ: ') + dq);
                    const ctxSuffix = contextParts.length ? ` · ${contextParts.join(' · ')}` : '';
                    countEl.textContent = isEn
                        ? `Showing ${startIdx + 1}–${endIdx} of ${totalMatched} members${ctxSuffix}`
                        : `মোট ${toBnDigits(totalMatched)} জন সদস্য তালিকাভুক্ত${ctxSuffix}${totalPages > 1 ? ` (পৃষ্ঠা ${toBnDigits(currentPage)}/${toBnDigits(totalPages)})` : ''}`;
                }
            }

            if (resetBtn) {
                const isDirty = activeTier !== defaultTier || activeDivision !== 'all' || activeDistrict !== 'all' || activeService !== 'all' || Boolean(q) || Boolean(dq);
                resetBtn.hidden = !isDirty;
            }

            syncDistrictControls(dq);
            renderPagination(totalMatched, totalPages, startIdx, endIdx);

            if (scrollToTop) {
                roster.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }
        }

        filterBtns.forEach((btn) => {
            btn.addEventListener('click', () => {
                activeTier = btn.dataset.pksRosterFilter || 'all';
                currentPage = 1;
                syncTierButtons();
                applyRosterFilters();
            });
        });

        if (divisionSelect) {
            divisionSelect.addEventListener('change', () => {
                activeDivision = divisionSelect.value || 'all';
                if (activeDistrict !== 'all' && districtSelect) {
                    const selectedOpt = Array.from(districtSelect.options).find((o) => o.value === activeDistrict);
                    if (selectedOpt && activeDivision !== 'all' && selectedOpt.dataset.div !== activeDivision) {
                        activeDistrict = 'all';
                    }
                }
                currentPage = 1;
                applyRosterFilters();
            });
        }

        if (districtSelect) {
            districtSelect.addEventListener('change', () => {
                activeDistrict = districtSelect.value || 'all';
                if (distSearchInput && activeDistrict === 'all') distSearchInput.value = '';
                currentPage = 1;
                applyRosterFilters();
            });
        }

        if (distSearchInput) {
            distSearchInput.addEventListener('input', () => {
                const raw = distSearchInput.value.trim();
                const lower = raw.toLowerCase();
                if (!raw) {
                    activeDistrict = 'all';
                } else if (districtSelect) {
                    const exactOpt = Array.from(districtSelect.options).find((o) => {
                        if (o.value === 'all') return false;
                        const aliases = (o.dataset.en || '').toLowerCase().split(/\s+/);
                        return o.value.toLowerCase() === lower || aliases.includes(lower);
                    });
                    activeDistrict = exactOpt ? exactOpt.value : 'all';
                }
                currentPage = 1;
                applyRosterFilters();
            });
        }

        districtChips.forEach((chip) => {
            chip.addEventListener('click', () => {
                activeDistrict = chip.dataset.pksDistrictChip || 'all';
                if (distSearchInput) distSearchInput.value = '';
                currentPage = 1;
                applyRosterFilters();
            });
        });

        if (serviceSelect) {
            serviceSelect.addEventListener('change', () => {
                activeService = serviceSelect.value || 'all';
                currentPage = 1;
                applyRosterFilters();
            });
        }

        if (perPageSelect) {
            perPageSelect.addEventListener('change', () => {
                const val = perPageSelect.value;
                perPage = val === 'all' ? 0 : (parseInt(val, 10) || 12);
                currentPage = 1;
                applyRosterFilters();
            });
        }

        if (resetBtn) {
            resetBtn.addEventListener('click', () => {
                activeTier = defaultTier;
                activeDivision = 'all';
                activeDistrict = 'all';
                activeService = 'all';
                if (searchInput) searchInput.value = '';
                if (distSearchInput) distSearchInput.value = '';
                if (divisionSelect) divisionSelect.value = 'all';
                if (districtSelect) districtSelect.value = 'all';
                if (serviceSelect) serviceSelect.value = 'all';
                currentPage = 1;
                syncTierButtons();
                applyRosterFilters();
            });
        }

        if (pagerEl) {
            pagerEl.addEventListener('click', (e) => {
                const btn = e.target.closest('[data-pks-page]');
                if (!btn || btn.disabled) return;
                const nextP = parseInt(btn.dataset.pksPage, 10);
                if (!Number.isNaN(nextP) && nextP >= 1) {
                    currentPage = nextP;
                    applyRosterFilters(true);
                }
            });
        }

        if (searchInput) {
            searchInput.addEventListener('input', () => {
                currentPage = 1;
                applyRosterFilters();
            });
        }

        document.addEventListener('pks:langchange', () => applyRosterFilters());
        syncTierButtons();
        applyRosterFilters();
    });

    /* 64-District Senior-Friendly 3-Step Hub (/branches/) with Server-Side REST Pagination */
    document.querySelectorAll('[data-pks-district-hub]').forEach((hub) => {
        const tabs = Array.from(hub.querySelectorAll('[data-hub-div]'));
        const tiles = Array.from(hub.querySelectorAll('[data-hub-dist]'));
        const coordPanels = Array.from(hub.querySelectorAll('[data-hub-coord-panel]'));
        const searchEl = hub.querySelector('[data-hub-search]');
        const clearBtn = hub.querySelector('[data-hub-clear]');
        const statusEl = hub.querySelector('[data-hub-status]');
        const emptyEl = hub.querySelector('[data-hub-empty]');
        const spotEl = hub.querySelector('[data-hub-spotlight]');
        const spotTitle = hub.querySelector('[data-spot-title]');
        const spotSub = hub.querySelector('[data-spot-sub]');
        const spotMembersLink = hub.querySelector('[data-spot-members-link]');
        const spotMembersLbl = hub.querySelector('[data-spot-members-lbl]');
        const spotApplyLink = hub.querySelector('[data-spot-apply-link]');
        const memTitle = hub.querySelector('[data-hub-mem-title]');
        const memNote = hub.querySelector('[data-hub-mem-note]');
        const memSearch = hub.querySelector('[data-hub-mem-search]');
        const memGrid = hub.querySelector('[data-hub-mem-grid]');
        const memPager = hub.querySelector('[data-hub-mem-pager]');
        const memEmpty = hub.querySelector('[data-hub-mem-empty]');
        const memEmptyTitle = hub.querySelector('[data-hub-empty-title]');
        const memEmptyApply = hub.querySelector('[data-hub-empty-apply]');

        const restUrl = hub.dataset.restUrl || '/wp-json/pks/v1/district-members';
        const hubMode = hub.dataset.hubMode || 'branches';
        const showDivisions = hub.dataset.showDivisions !== '0' && !hub.classList.contains('pks-dhub-no-divisions');
        const tierBtns = Array.from(hub.querySelectorAll('[data-hub-tier]'));
        let activeDiv = showDivisions ? (hub.dataset.defaultDivision || 'ঢাকা') : 'all';
        let activeDist = hub.dataset.defaultDistrict || (tiles[0] && tiles[0].dataset.hubDist) || 'ঢাকা';
        let activeTier = hub.dataset.defaultTier || 'all';
        let currentMemPage = 1;
        let currentMemQuery = '';
        let memAbort = null;
        let searchDebounce = null;
        const memCache = new Map();

        function createSvgIco(kind) {
            const span = document.createElement('span');
            span.className = 'pks-g-ico';
            span.setAttribute('aria-hidden', 'true');
            span.innerHTML = kind === 'id'
                ? '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M15 8h2M15 12h2M7 16h10"/></svg>'
                : '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>';
            return span;
        }

        function buildMemberCard(mem, distName) {
            const art = document.createElement('article');
            art.className = `pks-card-general ${mem.is_life ? 'is-life' : 'is-general'}`;

            const media = document.createElement('div');
            media.className = 'pks-g-media';
            const photoLink = document.createElement('a');
            photoLink.className = 'pks-g-photo';
            photoLink.href = mem.link || '#';
            photoLink.setAttribute('aria-label', mem.name_bn || '');
            if (mem.avatar_url) {
                const img = document.createElement('img');
                img.className = 'pks-roster-avatar-img';
                img.src = mem.avatar_url;
                img.alt = mem.name_bn || '';
                img.decoding = 'async';
                photoLink.appendChild(img);
            } else {
                const init = document.createElement('span');
                init.className = 'pks-roster-initials';
                init.textContent = (mem.name_bn || 'স').slice(0, 1);
                photoLink.appendChild(init);
            }
            const ribbon = document.createElement('span');
            ribbon.className = `pks-g-ribbon${mem.is_life ? ' is-life' : ''}`;
            ribbon.textContent = mem.tier || 'সদস্য';
            media.append(photoLink, ribbon);

            const body = document.createElement('div');
            body.className = 'pks-g-body';
            const h4 = document.createElement('h4');
            h4.className = 'pks-g-name';
            const nameLink = document.createElement('a');
            nameLink.className = 'pks-member-row-link';
            nameLink.href = mem.link || '#';
            nameLink.textContent = mem.name_bn || '';
            h4.appendChild(nameLink);
            body.appendChild(h4);

            if (mem.name_en) {
                const en = document.createElement('div');
                en.className = 'pks-g-en';
                en.textContent = mem.name_en;
                body.appendChild(en);
            }

            if (Array.isArray(mem.roles) && mem.roles.length) {
                const roleRow = document.createElement('div');
                roleRow.className = 'pks-card-roles';
                mem.roles.slice(0, 2).forEach((rl) => {
                    const rp = document.createElement('span');
                    rp.className = 'pks-role-pill';
                    rp.textContent = rl;
                    roleRow.appendChild(rp);
                });
                body.appendChild(roleRow);
            }

            const bio = document.createElement('p');
            bio.className = 'pks-g-bio';
            bio.textContent = mem.employer + (mem.present_addr ? ' · ' + mem.present_addr : '');
            body.appendChild(bio);

            const ul = document.createElement('ul');
            ul.className = 'pks-g-meta';
            const li1 = document.createElement('li');
            const s1 = document.createElement('span');
            s1.textContent = `সদস্য নং: ${mem.mno || ''}`;
            li1.append(createSvgIco('id'), s1);

            const li2 = document.createElement('li');
            const s2 = document.createElement('span');
            s2.textContent = `${distName} · ${mem.service || 'Civilian'}`;
            li2.append(createSvgIco('loc'), s2);

            ul.append(li1, li2);
            body.appendChild(ul);
            art.append(media, body);
            return art;
        }

        function renderMembersResponse(data, distName) {
            const members = Array.isArray(data.members) ? data.members : [];
            const total = Number(data.total || 0);
            const page = Number(data.page || 1);
            const totalPages = Math.max(1, Number(data.total_pages || 1));

            if (memTitle) {
                memTitle.textContent = `${distName} জেলার নিবন্ধিত সদস্যবৃন্দ (${toBnDigits(total)} জন)`;
            }
            if (spotSub) {
                if (showDivisions) {
                    const matchedTile = tiles.find((t) => t.dataset.hubDist === distName);
                    const divNm = (matchedTile && matchedTile.dataset.div) || (activeDiv === 'all' ? 'ঢাকা' : activeDiv);
                    spotSub.textContent = `${divNm} বিভাগ · নিবন্ধিত সদস্য: ${toBnDigits(total)} জন`;
                } else {
                    spotSub.textContent = `নিবন্ধিত সদস্য: ${toBnDigits(total)} জন`;
                }
            }
            if (memNote) {
                memNote.textContent = currentMemQuery
                    ? `“${currentMemQuery}” অনুযায়ী ${toBnDigits(total)} জন পাওয়া গেছে (প্রতি পাতায় ১২ জন)।`
                    : 'শত শত সদস্যের ভিড় এড়াতে প্রতি পাতায় ১২ জন করে সরাসরি সার্ভার থেকে লোড হচ্ছে।';
            }

            if (memGrid) {
                memGrid.innerHTML = '';
                members.forEach((m) => memGrid.appendChild(buildMemberCard(m, distName)));
            }

            if (memEmpty) {
                memEmpty.hidden = members.length > 0;
                if (memEmptyTitle) {
                    memEmptyTitle.textContent = currentMemQuery
                        ? `“${currentMemQuery}” অনুযায়ী ${distName} জেলায় কোনো সদস্য পাওয়া যায়নি`
                        : `${distName} জেলায় কোনো সদস্য পাওয়া যায়নি`;
                }
                if (memEmptyApply) {
                    memEmptyApply.href = `/membership/?district=${encodeURIComponent(distName)}`;
                }
            }

            if (memPager) {
                if (total === 0 || totalPages <= 1) {
                    memPager.hidden = true;
                    memPager.innerHTML = '';
                } else {
                    memPager.hidden = false;
                    const startN = (page - 1) * 12 + 1;
                    const endN = Math.min(page * 12, total);
                    let html = `<button type="button" class="pks-page-btn" data-hub-mpage="${page - 1}" ${page <= 1 ? 'disabled' : ''}>‹ পূর্ববর্তী</button>`;
                    html += '<div class="pks-page-nums">';
                    for (let p = 1; p <= totalPages; p += 1) {
                        if (totalPages > 7 && p > 2 && p < totalPages - 1 && Math.abs(p - page) > 1) {
                            if (p === 3 || p === totalPages - 2) html += '<span class="pks-page-ellipsis">…</span>';
                            continue;
                        }
                        html += `<button type="button" class="pks-page-btn ${p === page ? 'is-active' : ''}" data-hub-mpage="${p}">${toBnDigits(p)}</button>`;
                    }
                    html += '</div>';
                    html += `<button type="button" class="pks-page-btn" data-hub-mpage="${page + 1}" ${page >= totalPages ? 'disabled' : ''}>পরবর্তী ›</button>`;
                    html += `<span class="pks-page-summary">দেখানো হচ্ছে ${toBnDigits(startN)}–${toBnDigits(endN)} / মোট ${toBnDigits(total)} জন</span>`;
                    memPager.innerHTML = html;
                }
            }
        }

        const staticFallbackUrl = '/wp-json/pks/v1/district-members-static.json';
        let staticHubOnly = document.documentElement.dataset.pksStatic === '1' || /\.pages\.dev$/i.test(window.location.hostname);
        let staticHubPromise = null;

        async function loadStaticHubData() {
            if (!staticHubPromise) {
                staticHubPromise = fetch(staticFallbackUrl, { headers: { Accept: 'application/json' } })
                    .then((r) => {
                        if (!r.ok) throw new Error('HTTP ' + r.status);
                        return r.json();
                    });
            }
            return staticHubPromise;
        }

        async function queryStaticDistrict(distName, page, q, tier) {
            const payload = await loadStaticHubData();
            const rawList = (payload && payload.districts && payload.districts[distName]) || [];
            const qLow = (q || '').trim().toLowerCase();
            const filtered = rawList.filter((m) => {
                if (tier === 'life' && !m.is_life) return false;
                if (tier === 'general' && m.is_life) return false;
                if (!qLow) return true;
                const blob = [m.mno, m.name_bn, m.name_en, m.employer, m.present_addr, m.service, ...(Array.isArray(m.roles) ? m.roles : [])]
                    .filter(Boolean)
                    .join(' ')
                    .toLowerCase();
                return blob.includes(qLow);
            });
            const perPage = 12;
            const total = filtered.length;
            const totalPages = Math.max(1, Math.ceil(total / perPage));
            const safePage = Math.min(Math.max(1, page), totalPages);
            const start = (safePage - 1) * perPage;
            return {
                district: distName,
                total,
                page: safePage,
                per_page: perPage,
                total_pages: totalPages,
                members: filtered.slice(start, start + perPage),
            };
        }

        async function loadDistrictMembers(distName, page, q, tier = activeTier) {
            const cacheKey = `${distName}|${page}|${q}|${tier}`;
            if (memCache.has(cacheKey)) {
                renderMembersResponse(memCache.get(cacheKey), distName);
                return;
            }
            if (memNote) memNote.textContent = `${distName} জেলার সদস্য তথ্য লোড হচ্ছে...`;
            if (memAbort) memAbort.abort();
            memAbort = new AbortController();

            try {
                if (staticHubOnly) {
                    const staticData = await queryStaticDistrict(distName, page, q, tier);
                    memCache.set(cacheKey, staticData);
                    if (activeDist === distName && currentMemPage === page && currentMemQuery === q && activeTier === tier) {
                        renderMembersResponse(staticData, distName);
                    }
                    return;
                }
                const sep = restUrl.includes('?') ? '&' : '?';
                const url = `${restUrl}${sep}district=${encodeURIComponent(distName)}&page=${page}&per_page=12&q=${encodeURIComponent(q)}&tier=${encodeURIComponent(tier)}`;
                const res = await fetch(url, { signal: memAbort.signal, headers: { Accept: 'application/json' } });
                if (!res.ok) throw new Error('HTTP ' + res.status);
                const ct = res.headers.get('content-type') || '';
                if (!ct.includes('json')) throw new Error('Non-JSON REST response');
                const data = await res.json();
                memCache.set(cacheKey, data);
                if (activeDist === distName && currentMemPage === page && currentMemQuery === q && activeTier === tier) {
                    renderMembersResponse(data, distName);
                }
            } catch (err) {
                if (err && err.name === 'AbortError') return;
                staticHubOnly = true;
                try {
                    const staticData = await queryStaticDistrict(distName, page, q, tier);
                    memCache.set(cacheKey, staticData);
                    if (activeDist === distName && currentMemPage === page && currentMemQuery === q && activeTier === tier) {
                        renderMembersResponse(staticData, distName);
                    }
                } catch (staticErr) {
                    if (memNote) memNote.textContent = 'সদস্য তালিকা লোড করা যায়নি; নিচের বাটন থেকে পূর্ণ ডিরেক্টরি দেখুন।';
                }
            }
        }

        tierBtns.forEach((tBtn) => {
            tBtn.addEventListener('click', () => {
                activeTier = tBtn.dataset.hubTier || 'all';
                tierBtns.forEach((b) => {
                    const on = b === tBtn;
                    b.classList.toggle('is-active', on);
                    b.setAttribute('aria-pressed', on ? 'true' : 'false');
                });
                currentMemPage = 1;
                loadDistrictMembers(activeDist, currentMemPage, currentMemQuery, activeTier);
            });
        });

        if (memSearch) {
            memSearch.addEventListener('input', () => {
                window.clearTimeout(searchDebounce);
                searchDebounce = window.setTimeout(() => {
                    currentMemQuery = memSearch.value.trim();
                    currentMemPage = 1;
                    loadDistrictMembers(activeDist, currentMemPage, currentMemQuery);
                }, 200);
            });
        }

        if (memPager) {
            memPager.addEventListener('click', (e) => {
                const btn = e.target.closest('[data-hub-mpage]');
                if (!btn || btn.disabled) return;
                const np = parseInt(btn.dataset.hubMpage, 10);
                if (!Number.isNaN(np) && np >= 1) {
                    currentMemPage = np;
                    loadDistrictMembers(activeDist, currentMemPage, currentMemQuery);
                    if (spotEl) spotEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                }
            });
        }

        function selectDistrict(distName, scrollIntoView, skipFetch) {
            if (!distName) return;
            activeDist = distName;
            currentMemPage = 1;
            currentMemQuery = '';
            if (memSearch) memSearch.value = '';

            let matchedDiv = activeDiv === 'all' ? 'ঢাকা' : activeDiv;
            let memCount = '০';
            tiles.forEach((tile) => {
                const isSel = tile.dataset.hubDist === distName;
                tile.classList.toggle('is-selected', isSel);
                tile.setAttribute('aria-pressed', isSel ? 'true' : 'false');
                if (isSel) {
                    matchedDiv = tile.dataset.div || matchedDiv;
                    const mc = tile.querySelector('.pks-dhub-mcount');
                    if (mc) memCount = mc.textContent.replace(/[^০-৯0-9]/g, '') || '০';
                }
            });
            coordPanels.forEach((cp) => {
                cp.hidden = cp.dataset.hubCoordPanel !== distName;
            });
            if (spotTitle) spotTitle.textContent = hubMode === 'members' ? `${distName} জেলার সদস্য তালিকা` : `${distName} জেলা`;
            if (spotSub) {
                spotSub.textContent = showDivisions
                    ? `${matchedDiv} বিভাগ · নিবন্ধিত সদস্য: ${memCount} জন`
                    : `নিবন্ধিত সদস্য: ${memCount} জন`;
            }
            if (spotMembersLink) {
                spotMembersLink.href = (hubMode === 'members' ? '/branches/?district=' : '/general-members/?district=') + encodeURIComponent(distName);
            }
            if (spotMembersLbl) {
                spotMembersLbl.textContent = hubMode === 'members' ? `${distName} জেলার সমন্বয়ক ও কমিটি দেখুন →` : `পূর্ণ ডিরেক্টরিতে ${distName} জেলা দেখুন →`;
            }
            if (spotApplyLink) spotApplyLink.href = `/membership/?district=${encodeURIComponent(distName)}`;

            if (!skipFetch) {
                loadDistrictMembers(distName, 1, '');
            }
            if (scrollIntoView && spotEl) {
                const top = spotEl.getBoundingClientRect().top + window.scrollY - 108;
                window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
            }
        }

        function renderHub() {
            const q = searchEl ? searchEl.value.trim().toLowerCase() : '';
            if (clearBtn) clearBtn.hidden = !q;

            tabs.forEach((tab) => {
                const isOn = !q && tab.dataset.hubDiv === activeDiv;
                tab.classList.toggle('is-active', isOn);
                tab.setAttribute('aria-selected', isOn ? 'true' : 'false');
            });

            let shownCount = 0;
            const visibleTiles = [];
            tiles.forEach((tile) => {
                const dName = tile.dataset.hubDist || '';
                const dDiv = tile.dataset.div || '';
                const dEn = tile.dataset.en || '';
                const match = q
                    ? (dName + (showDivisions ? ' ' + dDiv : '') + ' ' + dEn).toLowerCase().includes(q)
                    : (!showDivisions || activeDiv === 'all' || dDiv === activeDiv);
                tile.hidden = !match;
                if (match) {
                    shownCount += 1;
                    visibleTiles.push(tile);
                }
            });

            if (emptyEl) emptyEl.hidden = shownCount > 0;
            if (statusEl) {
                if (q) {
                    statusEl.textContent = `“${searchEl.value.trim()}” অনুযায়ী ${toBnDigits(shownCount)}টি জেলা পাওয়া গেছে`;
                } else if (!showDivisions) {
                    statusEl.textContent = `সারা দেশের পূর্ণাঙ্গ ${toBnDigits(shownCount)}টি জেলা দেখানো হচ্ছে`;
                } else if (activeDiv === 'all') {
                    statusEl.textContent = `সব বিভাগের পূর্ণাঙ্গ ${toBnDigits(shownCount)}টি জেলা দেখানো হচ্ছে`;
                } else {
                    statusEl.textContent = `বর্তমানে ${activeDiv} বিভাগের ${toBnDigits(shownCount)}টি জেলা দেখানো হচ্ছে`;
                }
            }

            if (visibleTiles.length && !visibleTiles.some((t) => t.dataset.hubDist === activeDist)) {
                const preferred = visibleTiles.find((t) => t.classList.contains(hubMode === 'members' ? 'has-members' : 'has-coord')) || visibleTiles.find((t) => t.classList.contains('has-coord')) || visibleTiles[0];
                if (preferred) selectDistrict(preferred.dataset.hubDist, false, false);
            }
        }

        tabs.forEach((tab) => {
            tab.addEventListener('click', () => {
                if (searchEl) searchEl.value = '';
                activeDiv = tab.dataset.hubDiv || activeDiv;
                renderHub();
                const pool = activeDiv === 'all' ? tiles : tiles.filter((t) => t.dataset.div === activeDiv);
                const firstInDiv = pool.find((t) => t.classList.contains(hubMode === 'members' ? 'has-members' : 'has-coord')) || pool.find((t) => t.classList.contains('has-coord')) || pool[0];
                if (firstInDiv && firstInDiv.dataset.hubDist !== activeDist) {
                    selectDistrict(firstInDiv.dataset.hubDist, false, false);
                }
            });
        });

        tiles.forEach((tile) => {
            tile.addEventListener('click', () => {
                selectDistrict(tile.dataset.hubDist, true, false);
            });
        });

        if (searchEl) {
            searchEl.addEventListener('input', () => renderHub());
        }
        if (clearBtn && searchEl) {
            clearBtn.addEventListener('click', () => {
                searchEl.value = '';
                renderHub();
            });
        }

        let hasUrlOverride = false;
        try {
            const params = new URLSearchParams(window.location.search);
            const urlDiv = params.get('division');
            const urlDist = params.get('district');
            if (urlDist) {
                const targetTile = tiles.find((t) => t.dataset.hubDist === urlDist);
                if (targetTile) {
                    if (showDivisions) activeDiv = targetTile.dataset.div || activeDiv;
                    activeDist = targetTile.dataset.hubDist;
                    hasUrlOverride = true;
                }
            } else if (showDivisions && urlDiv && tabs.some((t) => t.dataset.hubDiv === urlDiv)) {
                activeDiv = urlDiv;
                hasUrlOverride = true;
            }
        } catch (err) {}

        renderHub();
        selectDistrict(activeDist, false, !hasUrlOverride);
    });

    /* Scrollable 495-Upazila Hub (/upazila-committees/) */
    document.querySelectorAll('[data-pks-upazila-hub]').forEach((uhub) => {
        const scrollBox = uhub.querySelector('.pks-uhub-scrollbox');
        const tiles = Array.from(uhub.querySelectorAll('[data-hub-upz-id]'));
        const searchEl = uhub.querySelector('[data-uhub-search]');
        const clearBtn = uhub.querySelector('[data-uhub-clear]');
        const statusEl = uhub.querySelector('[data-uhub-status]');
        const emptyEl = uhub.querySelector('[data-uhub-empty]');
        const spotEl = uhub.querySelector('[data-uhub-spotlight]');
        const spotTitle = uhub.querySelector('[data-uhub-spot-title]');
        const spotSub = uhub.querySelector('[data-uhub-spot-sub]');
        const memTitle = uhub.querySelector('[data-uhub-mem-title]');
        const memGrid = uhub.querySelector('[data-uhub-mem-grid]');
        const memEmpty = uhub.querySelector('[data-uhub-mem-empty]');
        const noteTitle = uhub.querySelector('[data-uhub-note-title]');
        const applyLink = uhub.querySelector('[data-uhub-apply-link]');
        const jsonEl = uhub.querySelector('[data-uhub-members-json]');
        let membersByUpz = {};
        try {
            if (jsonEl) membersByUpz = JSON.parse(jsonEl.textContent || '{}') || {};
        } catch (err) {}
        let activeUpzId = uhub.dataset.defaultUpazilaId || (tiles[0] && tiles[0].dataset.hubUpzId) || '';

        const normText = (s) => (s || '').normalize('NFC').replace(/\s+/g, ' ').trim().toLowerCase();

        function buildUpzMemberCard(mem) {
            const art = document.createElement('article');
            art.className = `pks-card-general ${mem.is_life ? 'is-life' : 'is-general'}`;

            const media = document.createElement('div');
            media.className = 'pks-g-media';
            const photoLink = document.createElement('a');
            photoLink.className = 'pks-g-photo';
            photoLink.href = mem.link || '#';
            photoLink.setAttribute('aria-label', mem.name_bn || '');
            if (mem.avatar_url) {
                const img = document.createElement('img');
                img.className = 'pks-roster-avatar-img';
                img.src = mem.avatar_url;
                img.alt = mem.name_bn || '';
                img.decoding = 'async';
                photoLink.appendChild(img);
            } else {
                const init = document.createElement('span');
                init.className = 'pks-roster-initials';
                init.textContent = (mem.name_bn || 'স').slice(0, 1);
                photoLink.appendChild(init);
            }
            const ribbon = document.createElement('span');
            ribbon.className = `pks-g-ribbon${mem.is_life ? ' is-life' : ''}`;
            ribbon.textContent = mem.tier || 'সদস্য';
            media.append(photoLink, ribbon);

            const body = document.createElement('div');
            body.className = 'pks-g-body';
            const h4 = document.createElement('h4');
            h4.className = 'pks-g-name';
            const nameLink = document.createElement('a');
            nameLink.className = 'pks-member-row-link';
            nameLink.href = mem.link || '#';
            nameLink.textContent = mem.name_bn || '';
            h4.appendChild(nameLink);
            body.appendChild(h4);

            if (mem.name_en) {
                const en = document.createElement('div');
                en.className = 'pks-g-en';
                en.textContent = mem.name_en;
                body.appendChild(en);
            }

            const bio = document.createElement('p');
            bio.className = 'pks-g-bio';
            bio.textContent = (mem.employer || '') + (mem.present_addr ? ' · ' + mem.present_addr : '');
            body.appendChild(bio);

            const ul = document.createElement('ul');
            ul.className = 'pks-g-meta';
            const li1 = document.createElement('li');
            const s1 = document.createElement('span');
            s1.textContent = `সদস্য নং: ${mem.mno || ''}`;
            li1.appendChild(s1);
            ul.appendChild(li1);
            body.appendChild(ul);
            art.append(media, body);
            return art;
        }

        function selectUpazila(upzId, scrollSpotIntoView) {
            const tile = tiles.find((t) => t.dataset.hubUpzId === upzId) || tiles[0];
            if (!tile) return;
            activeUpzId = tile.dataset.hubUpzId;
            const upzBn = tile.dataset.upzBn || '';
            const memList = Array.isArray(membersByUpz[activeUpzId]) ? membersByUpz[activeUpzId] : [];
            const cnt = Number(tile.dataset.upzMcount || memList.length || 0);

            tiles.forEach((t) => {
                const isSel = t.dataset.hubUpzId === activeUpzId;
                t.classList.toggle('is-selected', isSel);
                t.setAttribute('aria-pressed', isSel ? 'true' : 'false');
            });

            if (spotTitle) spotTitle.textContent = `${upzBn} উপজেলা কমিটি`;
            if (spotSub) spotSub.textContent = `নিবন্ধিত সদস্য: ${toBnDigits(cnt)} জন · উপজেলা পর্যায়ের সমন্বয় ও সদস্য সহায়তা পোর্টাল`;
            if (memTitle) memTitle.textContent = `${upzBn} উপজেলার নিবন্ধিত সদস্যবৃন্দ (${toBnDigits(cnt)} জন)`;
            if (applyLink) applyLink.href = `/membership/?upazila=${encodeURIComponent(upzBn)}`;

            if (memGrid) {
                memGrid.innerHTML = '';
                memList.forEach((m) => memGrid.appendChild(buildUpzMemberCard(m)));
                memGrid.hidden = memList.length === 0;
            }
            if (memEmpty) memEmpty.hidden = memList.length > 0;
            if (noteTitle) {
                noteTitle.textContent = `${upzBn} উপজেলায় এখনো কোনো নিবন্ধিত সদস্য নেই (০ জন)`;
            }

            if (scrollSpotIntoView && spotEl) {
                const top = spotEl.getBoundingClientRect().top + window.scrollY - 108;
                window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
            }
        }

        function filterUpazilas() {
            const rawQ = searchEl ? searchEl.value.trim() : '';
            const q = normText(rawQ).replace(/\s*উপজেলা\s*/g, '').trim();
            if (clearBtn) clearBtn.hidden = !rawQ;

            let shown = 0;
            tiles.forEach((tile) => {
                const bn = normText(tile.dataset.upzBn);
                const en = normText(tile.dataset.upzEn);
                const match = !q || bn.includes(q) || en.includes(q);
                tile.hidden = !match;
                if (match) shown += 1;
            });

            if (emptyEl) emptyEl.hidden = shown > 0;
            if (statusEl) {
                statusEl.textContent = rawQ
                    ? `“${rawQ}” অনুযায়ী ${toBnDigits(shown)}টি উপজেলা পাওয়া গেছে`
                    : `সারা দেশের মোট ${toBnDigits(shown)}টি উপজেলা দেখানো হচ্ছে`;
            }
            if (scrollBox && q) scrollBox.scrollTop = 0;
        }

        tiles.forEach((tile) => {
            tile.addEventListener('click', () => {
                selectUpazila(tile.dataset.hubUpzId, true);
            });
        });

        if (searchEl) {
            searchEl.addEventListener('input', () => filterUpazilas());
        }
        if (clearBtn && searchEl) {
            clearBtn.addEventListener('click', () => {
                searchEl.value = '';
                filterUpazilas();
                if (scrollBox) scrollBox.scrollTop = 0;
            });
        }

        filterUpazilas();
        if (activeUpzId) selectUpazila(activeUpzId, false);
    });

    /* Interactive 3D-Style 64-District Bangladesh Member Map ([pks_member_map]) */
    document.querySelectorAll('[data-pks-member-map]').forEach((mmap) => {
        const restUrl = mmap.dataset.restUrl || '/wp-json/pks/v1/district-members';
        const countsUrl = mmap.dataset.countsUrl || '/wp-json/pks/v1/member-map-counts';
        const countsEl = mmap.querySelector('[data-mmap-counts]');
        const stage = mmap.querySelector('[data-mmap-stage]');
        const viewportEl = mmap.querySelector('[data-mmap-viewport]');
        const svgEl = mmap.querySelector('[data-mmap-svg]');
        const tiltG = mmap.querySelector('[data-mmap-tilt]');
        const zoomLbl = mmap.querySelector('[data-mmap-zoom-lbl]');
        const paths = Array.from(mmap.querySelectorAll('[data-mmap-dist]'));
        const pins = Array.from(mmap.querySelectorAll('[data-mmap-pin]'));
        const searchEl = mmap.querySelector('[data-mmap-search]');
        const tierBtns = Array.from(mmap.querySelectorAll('[data-mmap-tier]'));
        const kpiMembers = mmap.querySelector('[data-mmap-kpi-members]');
        const kpiActive = mmap.querySelector('[data-mmap-kpi-active]');
        const toggle3dBtn = mmap.querySelector('[data-mmap-toggle-3d]');
        const togglePinsBtn = mmap.querySelector('[data-mmap-toggle-pins]');
        const zoomBtns = Array.from(mmap.querySelectorAll('[data-mmap-zoom]'));
        const tooltip = mmap.querySelector('[data-mmap-tooltip]');
        const drawerTitle = mmap.querySelector('[data-mmap-drawer-title]');
        const drawerCount = mmap.querySelector('[data-mmap-drawer-count]');
        const drawerStatus = mmap.querySelector('[data-mmap-drawer-status]');
        const drawerList = mmap.querySelector('[data-mmap-drawer-list]');
        const drawerEmpty = mmap.querySelector('[data-mmap-drawer-empty]');
        const emptyMsg = mmap.querySelector('[data-mmap-empty-msg]');
        const drawerSearch = mmap.querySelector('[data-mmap-member-search]');
        const applyLink = mmap.querySelector('[data-mmap-apply-link]');

        const toBnDigits = (val) => String(val).replace(/\d/g, (d) => '০১২৩৪৫৬৭৮৯'[d]);
        const geoW = Number((svgEl && svgEl.dataset.geoW) || 1120);
        const geoH = Number((svgEl && svgEl.dataset.geoH) || 1480);
        const halfW = geoW * 0.5;
        const halfH = geoH * 0.5;

        let payload = { counts: { all: {}, general: {}, life: {} }, totals: { all: { members: 0, active: 0 } } };
        try {
            if (countsEl) payload = JSON.parse(countsEl.textContent || '{}') || payload;
        } catch (err) {}

        const urlDistParam = new URLSearchParams(window.location.search).get('district') || '';
        const hasValidUrlDist = Boolean(urlDistParam && payload.counts && payload.counts.all && Object.prototype.hasOwnProperty.call(payload.counts.all, urlDistParam));
        let activeTier = 'all';
        let activeDist = hasValidUrlDist ? urlDistParam : (mmap.dataset.defaultDistrict || 'ঢাকা');
        let hasUserSelected = hasValidUrlDist;
        let dragMoved = false;
        let currentQuery = '';
        let abortCtrl = null;
        let searchTimer = null;
        const cache = new Map();

        let is3D = true;
        let zoom = 1;
        let scaleY = 0.92;
        let skewDeg = -2.5;
        let centerX = halfW;
        let centerY = halfH;
        let dragging = false;
        let dragStart = { x: 0, y: 0, cx: halfW, cy: halfH, sk: -2.5, sy: 0.92 };

        function projectPoint(rawX, rawY) {
            if (!is3D) return [rawX, rawY];
            const dx = rawX - halfW;
            const dy = rawY - halfH;
            const tanSk = Math.tan((skewDeg * Math.PI) / 180);
            return [halfW + dx + dy * tanSk, halfH + dy * scaleY];
        }

        function getViewBoxSize() {
            const rect = (viewportEl || stage).getBoundingClientRect();
            const vpW = Math.max(240, rect.width || 700);
            const vpH = Math.max(240, rect.height || 620);
            const vpAR = vpW / vpH;
            const effW = geoW * 1.10;
            const effH = geoH * 1.12;
            let vh = effH / zoom;
            let vw = vh * vpAR;
            if (vw < effW / zoom) {
                vw = effW / zoom;
                vh = vw / vpAR;
            }
            return { vw, vh, vpW, vpH };
        }

        function applyTransform() {
            const { vw, vh } = getViewBoxSize();
            const minCx = zoom <= 1.02 ? halfW - vw * 0.22 : vw * 0.12;
            const maxCx = zoom <= 1.02 ? halfW + vw * 0.22 : geoW - vw * 0.12;
            const minCy = zoom <= 1.02 ? halfH - vh * 0.18 : vh * 0.12;
            const maxCy = zoom <= 1.02 ? halfH + vh * 0.18 : geoH - vh * 0.12;
            centerX = Math.max(Math.min(minCx, maxCx), Math.min(Math.max(minCx, maxCx), centerX));
            centerY = Math.max(Math.min(minCy, maxCy), Math.min(Math.max(minCy, maxCy), centerY));
            const vx = centerX - vw * 0.5;
            const vy = centerY - vh * 0.5;

            if (stage) {
                stage.style.touchAction = zoom > 1.05 ? 'none' : 'pan-y';
            }

            if (tiltG) {
                tiltG.setAttribute(
                    'transform',
                    is3D
                        ? `translate(${halfW}, ${halfH}) scale(1, ${scaleY.toFixed(3)}) skewX(${skewDeg.toFixed(2)}) translate(${-halfW}, ${-halfH})`
                        : ''
                );
            }
            if (svgEl) {
                svgEl.setAttribute('viewBox', `${vx.toFixed(2)} ${vy.toFixed(2)} ${vw.toFixed(2)} ${vh.toFixed(2)}`);
            }
            if (zoomLbl) {
                zoomLbl.textContent = `${toBnDigits(zoom.toFixed(1))}×`;
            }
            pins.forEach((pin) => {
                const rawX = Number(pin.dataset.cx || 0);
                const rawY = Number(pin.dataset.cy || 0);
                const [tx, ty] = projectPoint(rawX, rawY);
                const leftPct = ((tx - vx) / vw) * 100;
                const topPct = ((ty - vy) / vh) * 100;
                pin.style.left = `${leftPct.toFixed(3)}%`;
                pin.style.top = `${topPct.toFixed(3)}%`;
                pin.dataset.outOfView = (leftPct < -4 || leftPct > 104 || topPct < -4 || topPct > 104) ? '1' : '0';
            });
        }

        function updateMapHeatmap() {
            const cMap = (payload.counts && payload.counts[activeTier]) || {};
            const totInfo = (payload.totals && payload.totals[activeTier]) || { members: 0, active: 0 };

            if (kpiMembers) kpiMembers.textContent = `${toBnDigits(totInfo.members || 0)} জন`;
            if (kpiActive) kpiActive.textContent = `${toBnDigits(totInfo.active || 0)} / ৬৪`;

            paths.forEach((p) => {
                const dn = p.dataset.mmapDist || '';
                const cnt = Number(cMap[dn] || 0);
                const dens = cnt >= 15 ? '3' : (cnt >= 4 ? '2' : (cnt >= 1 ? '1' : '0'));
                p.dataset.density = dens;
                p.setAttribute('aria-label', `${dn} জেলা: ${toBnDigits(cnt)} জন সদস্য`);
                p.classList.toggle('is-selected', hasUserSelected && dn === activeDist);
            });

            pins.forEach((pin) => {
                const dn = pin.dataset.mmapPin || '';
                const cnt = Number(cMap[dn] || 0);
                const cntEl = pin.querySelector('.pks-mmap-pin-cnt');
                if (cntEl) cntEl.textContent = toBnDigits(cnt);
                pin.classList.toggle('is-active-dist', cnt > 0);
                pin.classList.toggle('is-zero-dist', cnt === 0);
                pin.classList.toggle('is-hotspot', cnt >= 15);
                pin.classList.toggle('is-selected', hasUserSelected && dn === activeDist);
                pin.hidden = !showAllPins && cnt === 0 && dn !== activeDist;
                pin.title = `${dn} জেলা · ${toBnDigits(cnt)} জন`;
            });
        }

        const staticUrl = '/wp-json/pks/v1/district-members-static.json';
        let staticOnly = document.documentElement.dataset.pksStatic === '1' || /\.pages\.dev$/i.test(window.location.hostname);
        let staticPromise = null;

        function loadStaticJson() {
            if (!staticPromise) {
                staticPromise = fetch(staticUrl, { headers: { Accept: 'application/json' } }).then((r) => {
                    if (!r.ok) throw new Error('HTTP ' + r.status);
                    return r.json();
                });
            }
            return staticPromise;
        }

        async function queryStatic(distName, q, tier) {
            const data = await loadStaticJson();
            const raw = (data && data.districts && data.districts[distName]) || [];
            const qLow = (q || '').trim().toLowerCase();
            const filtered = raw.filter((m) => {
                if (tier === 'life' && !m.is_life) return false;
                if (tier === 'general' && m.is_life) return false;
                if (!qLow) return true;
                return [m.mno, m.name_bn, m.name_en, m.employer, m.present_addr].filter(Boolean).join(' ').toLowerCase().includes(qLow);
            });
            return { district: distName, total: filtered.length, members: filtered.slice(0, 60) };
        }

        function buildDrawerCard(mem) {
            const a = document.createElement('a');
            a.className = 'pks-mmap-mcard';
            a.href = mem.link || '#';

            const ava = document.createElement('span');
            ava.className = 'pks-mmap-mava';
            if (mem.avatar_url) {
                const img = document.createElement('img');
                img.src = mem.avatar_url;
                img.alt = mem.name_bn || '';
                img.decoding = 'async';
                ava.appendChild(img);
            } else {
                const init = document.createElement('span');
                init.textContent = (mem.name_bn || 'স').slice(0, 1);
                ava.appendChild(init);
            }

            const info = document.createElement('span');
            info.className = 'pks-mmap-minfo';
            const st = document.createElement('strong');
            st.textContent = mem.name_bn || '';
            info.appendChild(st);

            if (mem.name_en) {
                const sm = document.createElement('small');
                sm.textContent = mem.name_en;
                info.appendChild(sm);
            }

            const em = document.createElement('em');
            em.textContent = (mem.employer || '') + (mem.present_addr ? ' · ' + mem.present_addr : '');
            info.appendChild(em);

            const meta = document.createElement('span');
            meta.className = 'pks-mmap-mmeta';
            const tierSpan = document.createElement('span');
            tierSpan.className = `pks-mmap-mtier${mem.is_life ? ' is-life' : ''}`;
            tierSpan.textContent = mem.tier || 'সাধারণ সদস্য';
            const mnoSpan = document.createElement('span');
            mnoSpan.className = 'pks-mmap-mno';
            mnoSpan.textContent = mem.mno || '';
            meta.append(tierSpan, mnoSpan);
            info.appendChild(meta);

            const arr = document.createElement('span');
            arr.className = 'pks-mmap-marrow';
            arr.setAttribute('aria-hidden', 'true');
            arr.textContent = '›';

            a.append(ava, info, arr);
            return a;
        }

        function renderDrawer(data, distName) {
            const list = Array.isArray(data.members) ? data.members : [];
            const total = Number(data.total || 0);
            if (drawerTitle) drawerTitle.textContent = `${distName} জেলা`;
            if (drawerCount) drawerCount.textContent = `${toBnDigits(total)} জন নিবন্ধিত সদস্য`;
            if (drawerStatus) {
                drawerStatus.textContent = currentQuery
                    ? `“${currentQuery}” অনুযায়ী ${toBnDigits(total)} জন পাওয়া গেছে`
                    : `${distName} জেলার অনুমোদিত সদস্য তালিকা (${toBnDigits(total)} জন)`;
            }
            if (applyLink) applyLink.href = `/membership/?district=${encodeURIComponent(distName)}`;
            if (drawerList) {
                drawerList.innerHTML = '';
                list.forEach((m) => drawerList.appendChild(buildDrawerCard(m)));
                drawerList.hidden = list.length === 0;
            }
            if (drawerEmpty) {
                drawerEmpty.hidden = list.length > 0;
                if (emptyMsg) {
                    emptyMsg.textContent = currentQuery
                        ? `“${currentQuery}” অনুযায়ী ${distName} জেলায় কোনো সদস্য পাওয়া যায়নি`
                        : `${distName} জেলায় কোনো সদস্য পাওয়া যায়নি (০ জন)`;
                }
            }
        }

        async function loadDrawerMembers(distName, q, tier) {
            const key = `${distName}|${q}|${tier}`;
            if (cache.has(key)) {
                renderDrawer(cache.get(key), distName);
                return;
            }
            if (drawerStatus) drawerStatus.textContent = `${distName} জেলার সদস্য তথ্য লোড হচ্ছে...`;
            if (abortCtrl) abortCtrl.abort();
            abortCtrl = new AbortController();

            try {
                if (staticOnly) {
                    const res = await queryStatic(distName, q, tier);
                    cache.set(key, res);
                    if (activeDist === distName && currentQuery === q && activeTier === tier) renderDrawer(res, distName);
                    return;
                }
                const sep = restUrl.includes('?') ? '&' : '?';
                const url = `${restUrl}${sep}district=${encodeURIComponent(distName)}&page=1&per_page=60&q=${encodeURIComponent(q)}&tier=${encodeURIComponent(tier)}`;
                const r = await fetch(url, { signal: abortCtrl.signal, headers: { Accept: 'application/json' } });
                if (!r.ok) throw new Error('HTTP ' + r.status);
                const ct = r.headers.get('content-type') || '';
                if (!ct.includes('json')) throw new Error('Non-JSON');
                const data = await r.json();
                cache.set(key, data);
                if (activeDist === distName && currentQuery === q && activeTier === tier) renderDrawer(data, distName);
            } catch (err) {
                if (err && err.name === 'AbortError') return;
                staticOnly = true;
                try {
                    const res = await queryStatic(distName, q, tier);
                    cache.set(key, res);
                    if (activeDist === distName && currentQuery === q && activeTier === tier) renderDrawer(res, distName);
                } catch (e2) {
                    if (drawerStatus) drawerStatus.textContent = 'সদস্য তালিকা লোড করা যায়নি।';
                }
            }
        }

        function selectMapDistrict(distName, skipFetch, scrollDrawerOnMobile) {
            if (!distName) return;
            if (mmap.closest('[data-pks-home-map-modal]') && !skipFetch) {
                window.location.href = `/general-members/?district=${encodeURIComponent(distName)}`;
                return;
            }
            if (!skipFetch) hasUserSelected = true;
            activeDist = distName;
            currentQuery = '';
            if (drawerSearch) drawerSearch.value = '';
            const cMap = (payload.counts && payload.counts[activeTier]) || {};
            const cnt = Number(cMap[distName] || 0);

            if (drawerTitle) drawerTitle.textContent = `${distName} জেলা`;
            if (drawerCount) drawerCount.textContent = `${toBnDigits(cnt)} জন নিবন্ধিত সদস্য`;
            if (applyLink) applyLink.href = `/membership/?district=${encodeURIComponent(distName)}`;
            updateMapHeatmap();
            if (!skipFetch) loadDrawerMembers(distName, '', activeTier);
            if (scrollDrawerOnMobile && window.innerWidth <= 980) {
                const drawerEl = mmap.querySelector('[data-mmap-drawer]');
                if (drawerEl) {
                    const top = drawerEl.getBoundingClientRect().top + window.scrollY - 96;
                    window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
                }
            }
        }

        function showTooltip(e, distName) {
            if (!tooltip || !stage) return;
            const cMap = (payload.counts && payload.counts[activeTier]) || {};
            const cnt = Number(cMap[distName] || 0);
            tooltip.innerHTML = `<strong>${distName} জেলা</strong><span>${toBnDigits(cnt)} জন সদস্য · ক্লিক করে তালিকা দেখুন</span>`;
            tooltip.hidden = false;
            const rect = stage.getBoundingClientRect();
            const x = Math.min(Math.max(12, rect.width - 195), Math.max(12, e.clientX - rect.left + 12));
            const y = Math.min(Math.max(12, rect.height - 62), Math.max(12, e.clientY - rect.top - 48));
            tooltip.style.left = `${x}px`;
            tooltip.style.top = `${y}px`;
        }

        paths.forEach((p) => {
            p.addEventListener('click', () => selectMapDistrict(p.dataset.mmapDist, false, true));
            p.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    selectMapDistrict(p.dataset.mmapDist, false, true);
                }
            });
            p.addEventListener('mouseenter', (e) => showTooltip(e, p.dataset.mmapDist));
            p.addEventListener('mousemove', (e) => showTooltip(e, p.dataset.mmapDist));
            p.addEventListener('mouseleave', () => { if (tooltip) tooltip.hidden = true; });
        });

        pins.forEach((pin) => {
            pin.addEventListener('click', (e) => {
                e.stopPropagation();
                selectMapDistrict(pin.dataset.mmapPin, false, true);
            });
            pin.addEventListener('mousemove', (e) => showTooltip(e, pin.dataset.mmapPin));
            pin.addEventListener('mouseleave', () => { if (tooltip) tooltip.hidden = true; });
        });

        tierBtns.forEach((btn) => {
            btn.addEventListener('click', () => {
                activeTier = btn.dataset.mmapTier || 'all';
                tierBtns.forEach((b) => {
                    const on = b === btn;
                    b.classList.toggle('is-active', on);
                    b.setAttribute('aria-pressed', on ? 'true' : 'false');
                });
                updateMapHeatmap();
                loadDrawerMembers(activeDist, currentQuery, activeTier);
            });
        });

        if (searchEl) {
            searchEl.addEventListener('input', () => {
                const q = searchEl.value.trim().toLowerCase();
                if (!q) return;
                const match = paths.find((p) => {
                    const bn = (p.dataset.mmapDist || '').toLowerCase();
                    const en = (p.dataset.mmapEn || '').toLowerCase();
                    return bn.includes(q) || en.includes(q);
                });
                if (match) selectMapDistrict(match.dataset.mmapDist, false);
            });
        }

        if (drawerSearch) {
            drawerSearch.addEventListener('input', () => {
                window.clearTimeout(searchTimer);
                searchTimer = window.setTimeout(() => {
                    currentQuery = drawerSearch.value.trim();
                    loadDrawerMembers(activeDist, currentQuery, activeTier);
                }, 180);
            });
        }

        if (toggle3dBtn) {
            toggle3dBtn.addEventListener('click', () => {
                is3D = !is3D;
                mmap.classList.toggle('is-3d', is3D);
                toggle3dBtn.classList.toggle('is-active', is3D);
                toggle3dBtn.setAttribute('aria-pressed', is3D ? 'true' : 'false');
                applyTransform();
            });
        }

        if (togglePinsBtn) {
            togglePinsBtn.addEventListener('click', () => {
                showAllPins = !showAllPins;
                togglePinsBtn.classList.toggle('is-active', showAllPins);
                togglePinsBtn.setAttribute('aria-pressed', showAllPins ? 'true' : 'false');
                togglePinsBtn.textContent = showAllPins ? 'সকল ৬৪ সংখ্যা' : 'শুধু সক্রিয় জেলা';
                updateMapHeatmap();
            });
        }

        zoomBtns.forEach((zb) => {
            zb.addEventListener('click', () => {
                const act = zb.dataset.mmapZoom;
                if (act === 'in') {
                    zoom = Math.min(10.0, +(zoom * 1.4).toFixed(2));
                } else if (act === 'out') {
                    zoom = Math.max(0.85, +(zoom / 1.4).toFixed(2));
                    if (zoom <= 1.02) {
                        centerX = halfW;
                        centerY = halfH;
                    }
                } else {
                    zoom = 1;
                    scaleY = 0.92;
                    skewDeg = -2.5;
                    centerX = halfW;
                    centerY = halfH;
                }
                applyTransform();
            });
        });

        if (stage) {
            stage.addEventListener('wheel', (e) => {
                if (!e.ctrlKey) return;
                if (e.target.closest('.pks-mmap-drawer')) return;
                e.preventDefault();
                zoom = e.deltaY < 0
                    ? Math.min(10.0, +(zoom * 1.2).toFixed(2))
                    : Math.max(0.85, +(zoom / 1.2).toFixed(2));
                if (zoom <= 1.02) {
                    centerX = halfW;
                    centerY = halfH;
                }
                applyTransform();
            }, { passive: false });

            stage.addEventListener('pointerdown', (e) => {
                if (e.target.closest('button, a, input, [data-mmap-dist], [data-mmap-pin]')) return;
                dragging = true;
                dragMoved = false;
                dragStart = { x: e.clientX, y: e.clientY, cx: centerX, cy: centerY, sk: skewDeg, sy: scaleY };
                stage.classList.add('is-dragging');
            });
            window.addEventListener('pointermove', (e) => {
                if (!dragging) return;
                const dx = e.clientX - dragStart.x;
                const dy = e.clientY - dragStart.y;
                if (Math.hypot(dx, dy) > 5) dragMoved = true;
                const { vw, vh, vpW, vpH } = getViewBoxSize();
                centerX = dragStart.cx - dx * (vw / vpW);
                centerY = dragStart.cy - dy * (vh / vpH);
                applyTransform();
            });
            window.addEventListener('pointerup', () => {
                if (dragging) {
                    dragging = false;
                    stage.classList.remove('is-dragging');
                    window.setTimeout(() => { dragMoved = false; }, 60);
                }
            });
            window.addEventListener('pointercancel', () => {
                if (dragging) {
                    dragging = false;
                    dragMoved = false;
                    stage.classList.remove('is-dragging');
                }
            });
        }

        document.addEventListener('click', (e) => {
            if (!hasUserSelected || dragMoved) return;
            if (e.target.closest('[data-mmap-dist], [data-mmap-pin], [data-mmap-drawer], .pks-mmap-toolbar-row, .pks-mmap-top-controls, .pks-mmap-bottom-bar')) {
                return;
            }
            hasUserSelected = false;
            updateMapHeatmap();
        });

        function syncTierButtonCounts() {
            const totals = (payload && payload.totals) || {};
            tierBtns.forEach((btn) => {
                const t = btn.dataset.mmapTier || 'all';
                const cnt = totals[t] ? Number(totals[t].members || 0) : 0;
                const prefix = t === 'general' ? 'সাধারণ' : (t === 'life' ? 'আজীবন' : 'সকল');
                btn.textContent = `${prefix} (${toBnDigits(cnt)})`;
            });
        }

        async function refreshLiveCounts() {
            if (staticOnly || !countsUrl) return;
            try {
                const sep = countsUrl.includes('?') ? '&' : '?';
                const r = await fetch(`${countsUrl}${sep}_=${Date.now()}`, {
                    cache: 'no-store',
                    headers: { Accept: 'application/json' },
                });
                if (!r.ok) return;
                const ct = r.headers.get('content-type') || '';
                if (!ct.includes('json')) return;
                const fresh = await r.json();
                if (!fresh || !fresh.counts || !fresh.totals) return;
                if (JSON.stringify(fresh) !== JSON.stringify(payload)) {
                    payload = fresh;
                    cache.clear();
                    syncTierButtonCounts();
                    updateMapHeatmap();
                    loadDrawerMembers(activeDist, currentQuery, activeTier);
                }
            } catch (err) {}
        }

        window.addEventListener('resize', applyTransform);
        if (hasValidUrlDist) {
            const cMapInit = (payload.counts && payload.counts[activeTier]) || {};
            const cntInit = Number(cMapInit[activeDist] || 0);
            if (drawerTitle) drawerTitle.textContent = `${activeDist} জেলা`;
            if (drawerCount) drawerCount.textContent = `${toBnDigits(cntInit)} জন নিবন্ধিত সদস্য`;
            if (applyLink) applyLink.href = `/membership/?district=${encodeURIComponent(activeDist)}`;
            if (mmap.dataset.ssrDistrict !== activeDist) {
                if (drawerList) drawerList.innerHTML = '';
                loadDrawerMembers(activeDist, '', activeTier);
            }
            window.setTimeout(() => {
                const drawerEl = mmap.querySelector('[data-mmap-drawer]');
                const targetEl = (window.innerWidth <= 980 && drawerEl) ? drawerEl : mmap;
                if (targetEl) {
                    const top = targetEl.getBoundingClientRect().top + window.scrollY - 96;
                    window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
                }
            }, 80);
        }
        updateMapHeatmap();
        syncTierButtonCounts();
        applyTransform();
        window.requestAnimationFrame(applyTransform);

        if (!staticOnly) {
            refreshLiveCounts();
            document.addEventListener('visibilitychange', () => {
                if (document.visibilityState === 'visible') refreshLiveCounts();
            });
            window.setInterval(() => {
                if (document.visibilityState === 'visible') refreshLiveCounts();
            }, 25000);
        }
    });

    /* Homepage 3D Map Welcome Popup Modal */
    const homeMapModal = document.querySelector('[data-pks-home-map-modal]');
    if (homeMapModal) {
        const homeMapDialog = homeMapModal.querySelector('[data-pks-home-map-dialog]');
        const homeMapCloseBtn = homeMapModal.querySelector('[data-pks-home-map-close]');
        const closeHomeMapModal = () => {
            homeMapModal.hidden = true;
            document.documentElement.style.overflow = '';
        };
        document.documentElement.style.overflow = 'hidden';
        window.requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
        if (homeMapCloseBtn) {
            homeMapCloseBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                closeHomeMapModal();
            });
        }
        homeMapModal.addEventListener('click', (e) => {
            if (homeMapDialog && !homeMapDialog.contains(e.target)) {
                closeHomeMapModal();
            }
        });
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && !homeMapModal.hidden) {
                closeHomeMapModal();
            }
        });
    }

    /* Single Member / Committee Profile Editorial Split Hero Enhancements */
    if (document.body.classList.contains('single-pks_profile')) {
        const photoCol = document.querySelector('.profile-hero-photo-col');
        const mainImg = photoCol && photoCol.querySelector('.profile-passport-photo img');
        if (photoCol && mainImg && !photoCol.querySelector('.pks-profile-ghost')) {
            const ghost = document.createElement('img');
            ghost.className = 'pks-profile-ghost';
            ghost.src = mainImg.currentSrc || mainImg.src;
            ghost.alt = '';
            ghost.setAttribute('aria-hidden', 'true');
            photoCol.prepend(ghost);
        }

        const infoWrap = document.querySelector('[data-pks-profile-info]');
        const contentShell = document.querySelector('main.wp-block-group .content-shell');
        if (infoWrap && contentShell) {
            const serialChip = contentShell.querySelector('[data-pks-profile-serial-chip]');
            if (serialChip) {
                infoWrap.appendChild(serialChip);
            }
            const rolesWrap = contentShell.querySelector('[data-pks-profile-roles]');
            if (rolesWrap) {
                infoWrap.appendChild(rolesWrap);
            }
            const items = Array.from(contentShell.querySelectorAll('.wp-block-list li'));
            const bioPara = Array.from(contentShell.querySelectorAll('.pks-ice-card > p:not(.eyebrow)')).find((p) => !p.querySelector('em'));
            if (bioPara) {
                const bioP = document.createElement('p');
                bioP.className = 'pks-profile-bio-inline';
                bioP.textContent = bioPara.textContent.trim();
                infoWrap.appendChild(bioP);
            }
            if (items.length) {
                const ul = document.createElement('ul');
                ul.className = 'pks-profile-facts';
                items.forEach((li) => {
                    const cloneLi = document.createElement('li');
                    cloneLi.innerHTML = li.innerHTML;
                    ul.appendChild(cloneLi);
                });
                infoWrap.appendChild(ul);
                contentShell.classList.add('is-editorial-merged');
            }
        }

        const sigWrap = document.querySelector('[data-pks-profile-sig]');
        const titleNode = document.querySelector('.profile-hero-meta-col h1, .profile-hero-meta-col h2, .subpage-cover h1');
        const excerptNode = document.querySelector('.profile-hero-meta-col .wp-block-post-excerpt__excerpt, .subpage-cover .wp-block-post-excerpt__excerpt');
        if (sigWrap && titleNode) {
            const fullTitle = titleNode.textContent.trim();
            const fullSub = excerptNode ? excerptNode.textContent.trim() : '';
            const shortSub = fullSub.split('·')[0].trim();
            sigWrap.innerHTML = '';
            const nameEl = document.createElement('strong');
            nameEl.textContent = fullTitle;
            const roleEl = document.createElement('span');
            roleEl.textContent = '(' + (shortSub || 'পেনশনার কল্যাণ সমিতি, বাংলাদেশ') + ')';
            sigWrap.append(nameEl, roleEl);
        }
    }

    /* ======================================================================
       6. Interactive 10 Demands Showcase (Homepage + /our-advocacy/ Page)
       ====================================================================== */
    function initDemandShowcase(showcase, opts) {
        const allCards = Array.from(showcase.querySelectorAll(opts.cardsSelector));
        const modeBtns = Array.from(showcase.querySelectorAll('[data-dmode]'));
        const dotsWrap = showcase.querySelector('.pks-demands-dots');
        const prevBtn = showcase.querySelector('[data-pks-dprev]');
        const nextBtn = showcase.querySelector('[data-pks-dnext]');
        const countEl = showcase.querySelector('[data-pks-dcount]');
        const stage = showcase.querySelector(opts.stageSelector);
        if (!allCards.length) return;

        const bnMap = ['০', '১', '২', '৩', '৪', '৫', '৬', '৭', '৮', '৯'];
        const toBnNum = (n) => String(n).replace(/\d/g, (d) => bnMap[Number(d)]);
        const modeClasses = ['is-mode-carousel', 'is-mode-list', 'is-mode-grid', 'is-mode-detailed'];
        let currentMode = opts.defaultMode;
        let currentIdx = Math.max(0, allCards.findIndex((c) => c.classList.contains('is-current')));
        let dots = Array.from(showcase.querySelectorAll('[data-ddot]'));

        allCards.forEach((c, idx) => {
            if (idx % 2 === 1) c.classList.add('is-red-accent');
            if (idx === 0 && !c.classList.contains('is-list-open')) c.classList.add('is-list-open');
        });

        try {
            const savedMode = localStorage.getItem(opts.storageKey);
            if (savedMode && opts.allowedModes.includes(savedMode)) {
                currentMode = savedMode;
            }
        } catch (e) {}

        function visibleCards() {
            return allCards.filter((c) => !c.classList.contains('pks-is-filtered-out'));
        }

        function syncLabels() {
            const vis = visibleCards();
            const isEn = document.documentElement.lang.startsWith('en');
            if (countEl) {
                const pos = vis.length ? currentIdx + 1 : 0;
                const curStr = isEn ? String(pos) : toBnNum(pos);
                const totStr = isEn ? String(vis.length) : toBnNum(vis.length);
                countEl.textContent = `${curStr} / ${totStr}`;
            }
            dots.forEach((dot, i) => {
                const raw = String(i + 1).padStart(2, '0');
                dot.textContent = isEn ? raw : toBnNum(raw);
            });
        }

        function rebuildDynamicDots() {
            if (opts.staticDots || !dotsWrap) return;
            const vis = visibleCards();
            dotsWrap.innerHTML = '';
            const isEn = document.documentElement.lang.startsWith('en');
            dots = vis.map((_, i) => {
                const raw = String(i + 1).padStart(2, '0');
                const btn = document.createElement('button');
                btn.type = 'button';
                btn.className = 'pks-ddot' + (i === currentIdx ? ' is-active' : '');
                btn.dataset.ddot = String(i);
                btn.setAttribute('aria-label', 'দফা ' + toBnNum(raw));
                btn.setAttribute('aria-pressed', i === currentIdx ? 'true' : 'false');
                btn.textContent = isEn ? raw : toBnNum(raw);
                btn.addEventListener('click', () => setIndex(i));
                dotsWrap.appendChild(btn);
                return btn;
            });
        }

        function setIndex(nextIdx) {
            const vis = visibleCards();
            allCards.forEach((c) => c.classList.remove('is-current'));
            if (!vis.length) {
                currentIdx = 0;
                syncLabels();
                return;
            }
            currentIdx = ((nextIdx % vis.length) + vis.length) % vis.length;
            vis.forEach((c, i) => c.classList.toggle('is-current', i === currentIdx));
            dots.forEach((d, i) => {
                const active = i === currentIdx;
                d.classList.toggle('is-active', active);
                d.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
            syncLabels();
        }

        function setMode(mode) {
            currentMode = opts.allowedModes.includes(mode) ? mode : opts.defaultMode;
            modeClasses.forEach((cls) => showcase.classList.remove(cls));
            showcase.classList.add('is-mode-' + currentMode);
            modeBtns.forEach((b) => {
                const active = b.dataset.dmode === currentMode;
                b.classList.toggle('is-active', active);
                b.setAttribute('aria-selected', active ? 'true' : 'false');
            });
            try {
                localStorage.setItem(opts.storageKey, currentMode);
            } catch (e) {}
        }

        modeBtns.forEach((btn) => {
            btn.addEventListener('click', () => setMode(btn.dataset.dmode || opts.defaultMode));
        });

        if (prevBtn) prevBtn.addEventListener('click', () => setIndex(currentIdx - 1));
        if (nextBtn) nextBtn.addEventListener('click', () => setIndex(currentIdx + 1));
        if (opts.staticDots) {
            dots.forEach((dot) => {
                dot.addEventListener('click', () => setIndex(Number(dot.dataset.ddot || 0)));
            });
        }

        /* List mode row click-to-expand accordion with smooth height/opacity animation */
        allCards.forEach((card) => {
            let anim = null;
            card.addEventListener('click', (e) => {
                if (currentMode !== 'list') return;
                if (e.target.closest('.wp-block-post-excerpt__more-link')) return;
                const titleLink = e.target.closest('.wp-block-post-title a');
                if (titleLink && card.classList.contains('is-list-open')) return;
                if (e.target.closest('a') && !titleLink) return;
                if (titleLink) e.preventDefault();

                const isOpening = !card.classList.contains('is-list-open');
                if (anim) {
                    anim.cancel();
                    anim = null;
                }

                const startH = card.offsetHeight;
                const bodyEls = Array.from(card.querySelectorAll(opts.bodySelector));
                if (isOpening) {
                    card.classList.add('is-list-open');
                    const endH = card.scrollHeight;
                    bodyEls.forEach((el) => {
                        el.animate(
                            [{ opacity: 0 }, { opacity: 1 }],
                            { duration: 280, delay: 40, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'backwards' }
                        );
                    });
                    if (endH > startH) {
                        card.style.overflow = 'hidden';
                        anim = card.animate(
                            [{ height: startH + 'px' }, { height: endH + 'px' }],
                            { duration: 300, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
                        );
                        anim.onfinish = anim.oncancel = () => {
                            card.style.height = '';
                            card.style.overflow = '';
                            anim = null;
                        };
                    }
                } else {
                    bodyEls.forEach((el) => {
                        el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 150, easing: 'ease-out' });
                    });
                    card.classList.remove('is-list-open');
                    const endH = card.scrollHeight;
                    card.classList.add('is-list-open');
                    card.style.overflow = 'hidden';
                    anim = card.animate(
                        [{ height: startH + 'px' }, { height: endH + 'px' }],
                        { duration: 250, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
                    );
                    anim.onfinish = () => {
                        card.classList.remove('is-list-open');
                        card.style.height = '';
                        card.style.overflow = '';
                        anim = null;
                    };
                    anim.oncancel = () => {
                        card.style.height = '';
                        card.style.overflow = '';
                        anim = null;
                    };
                }
            });
        });

        /* Touch & pointer horizontal swipe on card deck in Carousel mode */
        if (stage) {
            let startX = 0;
            let startY = 0;
            let tracking = false;
            const onStart = (x, y, target) => {
                if (currentMode !== 'carousel') return;
                if (target && target.closest && target.closest('a, button')) return;
                startX = x;
                startY = y;
                tracking = true;
            };
            const onEnd = (x, y) => {
                if (!tracking || currentMode !== 'carousel') return;
                tracking = false;
                const dx = x - startX;
                const dy = y - startY;
                if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.1) {
                    setIndex(dx < 0 ? currentIdx + 1 : currentIdx - 1);
                }
            };
            stage.addEventListener('pointerdown', (e) => {
                if (e.pointerType === 'touch') return;
                onStart(e.clientX, e.clientY, e.target);
            });
            stage.addEventListener('pointerup', (e) => {
                if (e.pointerType === 'touch') return;
                onEnd(e.clientX, e.clientY);
            });
            stage.addEventListener('touchstart', (e) => {
                if (e.touches && e.touches[0]) onStart(e.touches[0].clientX, e.touches[0].clientY, e.target);
            }, { passive: true });
            stage.addEventListener('touchend', (e) => {
                if (e.changedTouches && e.changedTouches[0]) onEnd(e.changedTouches[0].clientX, e.changedTouches[0].clientY);
            }, { passive: true });
        }

        showcase.addEventListener('keydown', (e) => {
            if (currentMode !== 'carousel') return;
            if (e.key === 'ArrowLeft') setIndex(currentIdx - 1);
            if (e.key === 'ArrowRight') setIndex(currentIdx + 1);
        });

        showcase.addEventListener('pks:demandsfiltered', () => {
            currentIdx = 0;
            rebuildDynamicDots();
            setIndex(0);
        });

        document.addEventListener('pks:langchange', syncLabels);
        rebuildDynamicDots();
        setMode(currentMode);
        setIndex(currentIdx);
    }

    document.querySelectorAll('[data-pks-demands-showcase]').forEach((showcase) => {
        initDemandShowcase(showcase, {
            cardsSelector: '.pks-demand-card',
            stageSelector: '.pks-demand-stage',
            storageKey: 'pks_demands_mode',
            defaultMode: 'carousel',
            allowedModes: ['carousel', 'list', 'grid'],
            staticDots: true,
            bodySelector: 'p, a',
        });
    });

    document.querySelectorAll('.pks-advocacy-showcase').forEach((showcase) => {
        initDemandShowcase(showcase, {
            cardsSelector: '.agenda-list .wp-block-post',
            stageSelector: '.agenda-list .wp-block-post-template',
            storageKey: 'pks_advocacy_mode',
            defaultMode: 'grid',
            allowedModes: ['grid', 'carousel', 'list', 'detailed'],
            staticDots: false,
            bodySelector: '.wp-block-post-excerpt',
        });
    });

    /* Modern Multi-Photo Album Gallery, Leaflet/Poster Pinch-Zoom & Accessible Lightbox */
    const galleryFilters = document.querySelector('[data-pks-gallery-filters]');
    const galleryGrids = Array.from(document.querySelectorAll('[data-pks-lightbox-grid]'));
    const leafletImgs = Array.from(document.querySelectorAll('main .wp-block-image img[src*="leaflet"], main img.pks-leaflet-img'));
    document.querySelectorAll('main a[href$=".pdf"]').forEach((pdfLink) => {
        pdfLink.setAttribute('target', '_blank');
        pdfLink.setAttribute('rel', 'noopener');
    });
    if (galleryGrids.length || leafletImgs.length) {
        const bnDigAlbum = ['০', '১', '২', '৩', '৪', '৫', '৬', '৭', '৮', '৯'];
        const toBnAlbum = (n) => String(n).replace(/\d/g, (d) => bnDigAlbum[Number(d)]);

        const lb = document.createElement('div');
        lb.className = 'pks-lightbox';
        lb.hidden = true;
        lb.setAttribute('role', 'dialog');
        lb.setAttribute('aria-modal', 'true');
        lb.setAttribute('aria-label', 'Photo gallery viewer');
        lb.innerHTML = `
          <div class="pks-lightbox-dialog">
            <div class="pks-lightbox-img-wrap" data-lb-wrap>
              <img src="" alt="">
              <button type="button" class="pks-lightbox-zoom-pill" data-lb-zoom>🔍 জুম ২x</button>
            </div>
            <div class="pks-lightbox-side">
              <button type="button" class="pks-lightbox-close" aria-label="Close">✕</button>
              <span class="pks-gallery-meta" data-lb-meta></span>
              <h3 class="pks-gallery-title" data-lb-title></h3>
              <p class="pks-gallery-desc" data-lb-desc></p>
              <div class="pks-lb-thumbs" data-lb-thumbs hidden></div>
              <div class="pks-lightbox-nav">
                <button type="button" data-lb-prev>← পূর্ববর্তী</button>
                <span data-lb-counter style="font-size:0.84rem;font-weight:700;color:#4B5851;"></span>
                <button type="button" data-lb-next>পরবর্তী →</button>
              </div>
            </div>
          </div>`;
        document.body.appendChild(lb);

        const lbWrap = lb.querySelector('[data-lb-wrap]');
        const lbImg = lb.querySelector('.pks-lightbox-img-wrap img');
        const lbZoomBtn = lb.querySelector('[data-lb-zoom]');
        const lbMeta = lb.querySelector('[data-lb-meta]');
        const lbTitle = lb.querySelector('[data-lb-title]');
        const lbDesc = lb.querySelector('[data-lb-desc]');
        const lbThumbs = lb.querySelector('[data-lb-thumbs]');
        const lbCounter = lb.querySelector('[data-lb-counter]');
        let lbItems = [];
        let lbIdx = 0;

        function setLbZoom(zoomed) {
            if (!lbWrap || !lbZoomBtn) return;
            lbWrap.classList.toggle('is-zoomed', zoomed);
            const isEn = document.documentElement.lang.startsWith('en');
            lbZoomBtn.textContent = zoomed
                ? (isEn ? '🔍 Reset 1x' : '🔍 স্বাভাবিক ১x')
                : (isEn ? '🔍 Zoom 2x' : '🔍 জুম ২x');
        }

        if (lbZoomBtn) {
            lbZoomBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                setLbZoom(!lbWrap.classList.contains('is-zoomed'));
            });
        }
        if (lbImg) {
            lbImg.addEventListener('click', () => setLbZoom(!lbWrap.classList.contains('is-zoomed')));
        }
        if (lbWrap) {
            let lbTouchX = 0;
            let lbTouchY = 0;
            lbWrap.addEventListener('touchstart', (e) => {
                if (e.touches && e.touches.length === 1) {
                    lbTouchX = e.touches[0].clientX;
                    lbTouchY = e.touches[0].clientY;
                }
            }, { passive: true });
            lbWrap.addEventListener('touchend', (e) => {
                if (lbWrap.classList.contains('is-zoomed')) return;
                if (e.changedTouches && e.changedTouches[0]) {
                    const dx = e.changedTouches[0].clientX - lbTouchX;
                    const dy = e.changedTouches[0].clientY - lbTouchY;
                    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.15) {
                        renderLightbox(dx < 0 ? lbIdx + 1 : lbIdx - 1);
                    }
                }
            }, { passive: true });
        }

        function renderLightbox(index) {
            if (!lbItems.length) return;
            setLbZoom(false);
            lbIdx = (index + lbItems.length) % lbItems.length;
            const item = lbItems[lbIdx];
            lbImg.src = item.src;
            lbImg.alt = item.alt;
            lbMeta.textContent = item.meta;
            lbTitle.textContent = item.title;
            lbDesc.textContent = item.desc;
            const isEn = document.documentElement.lang.startsWith('en');
            lbCounter.textContent = isEn
                ? `${lbIdx + 1} / ${lbItems.length}`
                : `${toBnAlbum(lbIdx + 1)} / ${toBnAlbum(lbItems.length)}`;
            if (lbThumbs) {
                Array.from(lbThumbs.querySelectorAll('.pks-album-thumb')).forEach((b, i) => {
                    b.classList.toggle('is-active', i === lbIdx);
                });
            }
        }

        function openLightbox(items, startIdx) {
            lbItems = items;
            if (lbThumbs) {
                if (items.length > 1) {
                    lbThumbs.innerHTML = items.map((it, i) =>
                        `<button type="button" class="pks-album-thumb${i === startIdx ? ' is-active' : ''}" data-lb-t="${i}" aria-label="Photo ${i + 1}"><img src="${it.src}" alt=""></button>`
                    ).join('');
                    Array.from(lbThumbs.querySelectorAll('[data-lb-t]')).forEach((b) => {
                        b.addEventListener('click', () => renderLightbox(Number(b.dataset.lbT || 0)));
                    });
                    lbThumbs.hidden = false;
                } else {
                    lbThumbs.innerHTML = '';
                    lbThumbs.hidden = true;
                }
            }
            renderLightbox(startIdx || 0);
            lb.hidden = false;
        }

        function markMixedAspect(imgEl) {
            if (!imgEl || !imgEl.naturalWidth || !imgEl.naturalHeight) return;
            const ratio = imgEl.naturalWidth / imgEl.naturalHeight;
            /* Preserve portrait (tall) & ultra-wide photos completely inside fixed 4:3 frame */
            imgEl.classList.toggle('is-portrait-safe', ratio < 0.94 || ratio > 2.15);
        }

        galleryGrids.forEach((galleryGrid) => {
            const cards = Array.from(galleryGrid.querySelectorAll('.pks-gallery-card'));
            if (galleryFilters && galleryGrid === galleryGrids[0]) {
                const filterBtns = Array.from(galleryFilters.querySelectorAll('[data-gfilter]'));
                filterBtns.forEach((btn) => {
                    btn.addEventListener('click', () => {
                        const cat = btn.dataset.gfilter || 'all';
                        filterBtns.forEach((b) => b.classList.toggle('is-active', b === btn));
                        cards.forEach((c) => {
                            c.hidden = cat !== 'all' && c.dataset.gcat !== cat;
                        });
                    });
                });
            }

            cards.forEach((card) => {
                const stage = card.querySelector('.pks-album-stage');
                const imgs = Array.from(stage ? stage.querySelectorAll('img') : card.querySelectorAll('.pks-gallery-media img'));
                const thumbs = Array.from(card.querySelectorAll('.pks-album-thumb'));
                const prevA = card.querySelector('[data-album-prev]');
                const nextA = card.querySelector('[data-album-next]');
                const badgeEl = card.querySelector('[data-album-badge]');
                let slideIdx = 0;

                imgs.forEach((imgEl) => {
                    if (imgEl.complete) markMixedAspect(imgEl);
                    else imgEl.addEventListener('load', () => markMixedAspect(imgEl));
                });

                function setAlbumSlide(idx) {
                    if (!imgs.length) return;
                    slideIdx = (idx + imgs.length) % imgs.length;
                    imgs.forEach((im, i) => im.classList.toggle('is-slide-active', i === slideIdx));
                    thumbs.forEach((tb, i) => tb.classList.toggle('is-active', i === slideIdx));
                    if (badgeEl) {
                        const isEn = document.documentElement.lang.startsWith('en');
                        badgeEl.textContent = isEn
                            ? `${slideIdx + 1} / ${imgs.length} Photos`
                            : `${toBnAlbum(slideIdx + 1)} / ${toBnAlbum(imgs.length)} ছবি`;
                    }
                }

                if (prevA) prevA.addEventListener('click', (e) => { e.stopPropagation(); setAlbumSlide(slideIdx - 1); });
                if (nextA) nextA.addEventListener('click', (e) => { e.stopPropagation(); setAlbumSlide(slideIdx + 1); });
                thumbs.forEach((tb) => {
                    tb.addEventListener('click', (e) => {
                        e.stopPropagation();
                        setAlbumSlide(Number(tb.dataset.albumThumb || 0));
                    });
                });

                if (stage && imgs.length > 1) {
                    let sx = 0;
                    let sy = 0;
                    stage.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'touch') { sx = e.clientX; sy = e.clientY; } });
                    stage.addEventListener('pointerup', (e) => {
                        if (e.pointerType === 'touch') return;
                        const dx = e.clientX - sx;
                        const dy = e.clientY - sy;
                        if (Math.abs(dx) > 38 && Math.abs(dx) > Math.abs(dy) * 1.15) {
                            e.stopPropagation();
                            setAlbumSlide(dx < 0 ? slideIdx + 1 : slideIdx - 1);
                        }
                    });
                    stage.addEventListener('touchstart', (e) => {
                        if (e.touches && e.touches[0]) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }
                    }, { passive: true });
                    stage.addEventListener('touchend', (e) => {
                        if (e.changedTouches && e.changedTouches[0]) {
                            const dx = e.changedTouches[0].clientX - sx;
                            const dy = e.changedTouches[0].clientY - sy;
                            if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.15) {
                                e.stopPropagation();
                                setAlbumSlide(dx < 0 ? slideIdx + 1 : slideIdx - 1);
                            }
                        }
                    }, { passive: true });
                }

                card.querySelectorAll('.pks-album-stage, [data-pks-zoom]').forEach((trigger) => {
                    trigger.addEventListener('click', () => {
                        const meta = (card.querySelector('.pks-gallery-meta') || {}).textContent || '';
                        const title = (card.querySelector('.pks-gallery-title') || {}).textContent || '';
                        const desc = (card.querySelector('.pks-gallery-desc') || {}).textContent || '';
                        if (imgs.length > 1) {
                            const items = imgs.map((im) => ({ src: im.src, alt: im.alt, meta, title, desc }));
                            openLightbox(items, slideIdx);
                        } else {
                            const visibleCards = cards.filter((c) => !c.hidden);
                            const items = visibleCards.map((vc) => {
                                const vim = vc.querySelector('.pks-album-stage img, .pks-gallery-media img');
                                return {
                                    src: vim ? vim.src : '',
                                    alt: vim ? vim.alt : '',
                                    meta: (vc.querySelector('.pks-gallery-meta') || {}).textContent || '',
                                    title: (vc.querySelector('.pks-gallery-title') || {}).textContent || '',
                                    desc: (vc.querySelector('.pks-gallery-desc') || {}).textContent || ''
                                };
                            });
                            openLightbox(items, Math.max(0, visibleCards.indexOf(card)));
                        }
                    });
                });
            });
        });

        lb.querySelector('.pks-lightbox-close').addEventListener('click', () => { lb.hidden = true; });
        lb.querySelector('[data-lb-prev]').addEventListener('click', () => renderLightbox(lbIdx - 1));
        lb.querySelector('[data-lb-next]').addEventListener('click', () => renderLightbox(lbIdx + 1));
        lb.addEventListener('click', (e) => {
            if (e.target === lb) lb.hidden = true;
        });
        document.addEventListener('keydown', (e) => {
            if (lb.hidden) return;
            if (e.key === 'Escape') lb.hidden = true;
            if (e.key === 'ArrowLeft') renderLightbox(lbIdx - 1);
            if (e.key === 'ArrowRight') renderLightbox(lbIdx + 1);
        });

        /* Interactive Tap-to-Zoom & Swipeable Poster Lightbox for Leaflet Pages */
        if (leafletImgs.length) {
            const leafletItems = leafletImgs.map((img, i) => ({
                src: img.currentSrc || img.src,
                alt: img.alt || `লিফলেট পাতা ${i + 1}`,
                meta: 'অফিসিয়াল বাংলা লিফলেট · OFFICIAL LEAFLET',
                title: img.alt || `মূল বাংলা লিফলেট — পাতা ${toBnAlbum(i + 1)}`,
                desc: 'ভালোভাবে পড়ার জন্য জুম বাটনে ট্যাপ করুন বা দুই আঙুলে পিন্চ-জুম করুন। ডান/বামে সোয়াইপ করে পাতা পরিবর্তন করুন।',
            }));
            leafletImgs.forEach((img, idx) => {
                const figure = img.closest('.wp-block-image') || img.parentElement;
                if (!figure || figure.classList.contains('pks-leaflet-frame')) return;
                figure.classList.add('pks-leaflet-frame');
                const bar = document.createElement('div');
                bar.className = 'pks-leaflet-zoom-bar';
                bar.innerHTML = `<span class="pks-leaflet-zoom-hint">লিফলেট পাতা ${toBnAlbum(idx + 1)} — বড় করে পড়তে ট্যাপ করুন</span><button type="button" class="pks-gallery-zoom-btn">🔍 পোস্টার বড় করে দেখুন</button>`;
                figure.appendChild(bar);
                const openLeafletAt = () => {
                    openLightbox(leafletItems, idx);
                    setLbZoom(window.innerWidth <= 680);
                };
                img.addEventListener('click', openLeafletAt);
                const zBtn = bar.querySelector('button');
                if (zBtn) zBtn.addEventListener('click', openLeafletAt);
            });
        }
    }

    /* ======================================================================
       7. Smooth FAQ Accordion Animation + Scroll-to-Top Floating Button
       ====================================================================== */
    document.querySelectorAll('.wp-block-details').forEach((details) => {
        const summary = details.querySelector('summary');
        if (!summary) return;
        let activeAnim = null;

        summary.addEventListener('click', (e) => {
            e.preventDefault();
            if (activeAnim) {
                activeAnim.cancel();
                activeAnim = null;
            }
            const styles = window.getComputedStyle(details);
            const padBottom = parseFloat(styles.paddingBottom) || 0;
            const startH = details.offsetHeight;

            if (details.open) {
                const endH = summary.offsetHeight + parseFloat(styles.paddingTop || 0) + padBottom;
                details.style.overflow = 'hidden';
                activeAnim = details.animate(
                    [{ height: startH + 'px' }, { height: endH + 'px' }],
                    { duration: 280, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
                );
                activeAnim.onfinish = () => {
                    details.open = false;
                    details.style.height = '';
                    details.style.overflow = '';
                    activeAnim = null;
                };
            } else {
                details.style.overflow = 'hidden';
                details.style.height = startH + 'px';
                details.open = true;
                window.requestAnimationFrame(() => {
                    const endH = details.scrollHeight;
                    activeAnim = details.animate(
                        [{ height: startH + 'px' }, { height: endH + 'px' }],
                        { duration: 300, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' }
                    );
                    activeAnim.onfinish = () => {
                        details.style.height = '';
                        details.style.overflow = '';
                        activeAnim = null;
                    };
                });
            }
        });
    });

    /* Universal Smart Previous-Page Back Bar (All Subpages, Profiles, Demands, News, Archives) */
    const isLandingHome =
        (document.body.classList.contains('home') ||
            window.location.pathname === '/' ||
            window.location.pathname === '/index.html') &&
        !window.location.search.includes('s=');
    const mainEl = document.querySelector('main');

    if (!isLandingHome && mainEl && !document.querySelector('.pks-back-bar')) {
        const curPath = window.location.pathname;
        let refPath = '';
        let hasSameOriginRef = false;
        if (document.referrer) {
            try {
                const refUrl = new URL(document.referrer);
                if (refUrl.origin === window.location.origin && refUrl.href !== window.location.href) {
                    hasSameOriginRef = true;
                    refPath = refUrl.pathname;
                }
            } catch (e) {}
        }

        let fallbackHref = '/';
        if (curPath.startsWith('/demand/')) {
            fallbackHref = '/our-advocacy/';
        } else if (curPath.startsWith('/profile/founder-')) {
            fallbackHref = '/founders/';
        } else if (curPath.startsWith('/profile/advisor-')) {
            fallbackHref = '/advisory-committee/';
        } else if (curPath.startsWith('/profile/div-')) {
            fallbackHref = '/divisional-committees/';
        } else if (curPath.startsWith('/profile/dist-')) {
            fallbackHref = '/branches/';
        } else if (curPath.startsWith('/profile/cc-')) {
            fallbackHref = '/city-corporation-committees/';
        } else if (curPath.startsWith('/profile/member-')) {
            fallbackHref = '/general-members/';
        } else if (curPath.startsWith('/profile/')) {
            if (document.querySelector('a[href*="/founders/"]')) fallbackHref = '/founders/';
            else if (document.querySelector('a[href*="/advisory-committee/"]')) fallbackHref = '/advisory-committee/';
            else if (document.querySelector('a[href*="/divisional-committees/"]')) fallbackHref = '/divisional-committees/';
            else if (document.querySelector('a[href*="/branches/"]')) fallbackHref = '/branches/';
            else fallbackHref = '/committee/';
        } else if (curPath.startsWith('/updates/')) {
            fallbackHref = '/news/';
        }

        const routeNames = {
            '/': ['হোমপেজ', 'Home'],
            '/founders/': ['ফাউন্ডারস নামের তালিকা', 'Founders Directory'],
            '/committee/': ['নির্বাহী কমিটি (২০২৫–২০২৬)', 'Executive Committee (2025–2026)'],
            '/advisory-committee/': ['উপদেষ্টা কমিটি', 'Advisory Committee'],
            '/city-corporation-committees/': ['সিটি কর্পোরেশন কমিটি', 'City Corporation Committees'],
            '/north-city-corporation/': ['উত্তর সিটি কর্পোরেশন', 'North City Corporation'],
            '/south-city-corporation/': ['দক্ষিণ সিটি কর্পোরেশন', 'South City Corporation'],
            '/our-advocacy/': ['আমাদের ১০ দফা ন্যায্য দাবীসমূহ', '10-Point Fair Demands'],
            '/general-members/': ['সাধারণ সদস্যদের তালিকা', 'General Members Directory'],
            '/members/': ['সদস্য তালিকা', 'Members Directory'],
            '/news/': ['সংবাদ ও মিডিয়া', 'News & Media'],
            '/notices/': ['নোটিশ বোর্ড', 'Notice Board'],
            '/photo-gallery/': ['ফটো গ্যালারি', 'Photo Gallery'],
        };

        const backBar = document.createElement('nav');
        backBar.className = 'pks-back-bar alignfull';
        backBar.setAttribute('aria-label', 'পূর্ববর্তী পাতায় ফেরার নেভিগেশন');
        backBar.innerHTML =
            '<div class="pks-back-bar-inner">' +
            '<div class="pks-back-actions">' +
            '<button type="button" class="pks-back-btn" data-pks-back-btn></button>' +
            '<a class="pks-back-home-link" href="/" data-pks-back-home></a>' +
            '</div>' +
            '</div>';

        const coverAnchor = mainEl.querySelector('.subpage-cover, .profile-hero-banner');
        if (coverAnchor) {
            coverAnchor.insertAdjacentElement('afterend', backBar);
        } else {
            mainEl.insertAdjacentElement('afterbegin', backBar);
        }

        const backBtn = backBar.querySelector('[data-pks-back-btn]');
        const homeLink = backBar.querySelector('[data-pks-back-home]');

        function syncBackBarLang() {
            const isEn = document.documentElement.lang.startsWith('en');
            const targetPath = hasSameOriginRef ? refPath : fallbackHref;
            if (backBtn) {
                backBtn.textContent = isEn ? '← Back to Previous Page' : '← আগের পাতায় ফিরুন';
            }
            if (homeLink) {
                homeLink.textContent = isEn ? '🏠 Home' : '🏠 হোমপেজ';
                homeLink.style.display = targetPath === '/' ? 'none' : '';
            }
        }
        syncBackBarLang();
        document.addEventListener('pks:langchange', syncBackBarLang);

        function goBackAction() {
            if (hasSameOriginRef && window.history.length > 1) {
                window.history.back();
            } else {
                window.location.href = fallbackHref;
            }
        }

        if (backBtn) {
            backBtn.addEventListener('click', goBackAction);
        }

        // Smartphone right-swipe gesture on subpages to return to previous page
        let swStartX = 0;
        let swStartY = 0;
        let swActive = false;
        document.addEventListener('touchstart', (e) => {
            if (!e.touches || e.touches.length !== 1) return;
            const tgt = e.target;
            if (tgt && tgt.closest && tgt.closest('input, textarea, select, .pks-hero-slider, .pks-demand-stage, .pks-dhub, .wp-block-navigation__responsive-container.is-menu-open, .pks-ss-modal:not([hidden]), .pks-a11y-drawer:not([hidden])')) {
                swActive = false;
                return;
            }
            swStartX = e.touches[0].clientX;
            swStartY = e.touches[0].clientY;
            swActive = true;
        }, { passive: true });
        document.addEventListener('touchend', (e) => {
            if (!swActive || !e.changedTouches || !e.changedTouches[0]) return;
            swActive = false;
            const dx = e.changedTouches[0].clientX - swStartX;
            const dy = Math.abs(e.changedTouches[0].clientY - swStartY);
            if (dx >= 90 && dy <= 55 && Math.abs(dx) > dy * 1.8) {
                goBackAction();
            }
        }, { passive: true });
    }

    const scrollBtn = document.createElement('button');
    scrollBtn.type = 'button';
    scrollBtn.className = 'pks-scroll-top';
    scrollBtn.setAttribute('aria-label', 'উপরে যান');
    scrollBtn.innerHTML = '↑ <span data-pks-scroll-label>উপরে</span>';
    document.body.appendChild(scrollBtn);

    function syncScrollBtnLang() {
        const lbl = scrollBtn.querySelector('[data-pks-scroll-label]');
        const isEn = document.documentElement.lang.startsWith('en');
        if (lbl) lbl.textContent = isEn ? 'Top' : 'উপরে';
        scrollBtn.setAttribute('aria-label', isEn ? 'Scroll to top' : 'উপরে যান');
    }
    syncScrollBtnLang();
    document.addEventListener('pks:langchange', syncScrollBtnLang);

    function toggleScrollBtn() {
        scrollBtn.classList.toggle('is-visible', window.scrollY > 340);
    }
    window.addEventListener('scroll', toggleScrollBtn, { passive: true });
    toggleScrollBtn();

    scrollBtn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    /* Bottom-of-Page Share Bar on every non-homepage page (হোমপেজ বাদে সব পেজের নিচে শেয়ার বাটন) */
    if (!isLandingHome && mainEl && !document.querySelector('[data-pks-page-share]')) {
        const pageUrl = window.location.href;
        const pageTitle = document.title;
        const encPageUrl = encodeURIComponent(pageUrl);
        const encPageTitle = encodeURIComponent(pageTitle);
        const shareWrap = document.createElement('section');
        shareWrap.className = 'pks-page-share-wrap alignwide';
        shareWrap.setAttribute('data-pks-page-share', '1');
        shareWrap.innerHTML =
            '<div class="pks-profile-share pks-page-share-bar" data-pks-share data-pks-share-url="' + escapeHtml(pageUrl) + '" data-pks-share-title="' + escapeHtml(pageTitle) + '">' +
            '<span class="pks-share-label" data-pks-share-label data-bn="এই পাতাটি শেয়ার করুন:" data-en="Share this page:">এই পাতাটি শেয়ার করুন:</span>' +
            '<div class="pks-share-actions">' +
            '<a class="pks-share-btn is-whatsapp" href="https://wa.me/?text=' + encPageTitle + '%20' + encPageUrl + '" target="_blank" rel="noopener noreferrer" data-bn="হোয়াটসঅ্যাপ" data-en="WhatsApp"><span class="pks-share-btn-txt">হোয়াটসঅ্যাপ</span></a>' +
            '<a class="pks-share-btn is-facebook" href="https://www.facebook.com/sharer/sharer.php?u=' + encPageUrl + '" target="_blank" rel="noopener noreferrer" data-bn="ফেসবুক" data-en="Facebook"><span class="pks-share-btn-txt">ফেসবুক</span></a>' +
            '<button type="button" class="pks-share-btn is-copy" data-pks-share-copy data-bn="লিংক কপি" data-en="Copy Link"><span class="pks-share-btn-txt">লিংক কপি</span></button>' +
            '<button type="button" class="pks-share-btn is-native pks-card-btn-share" data-share-url="' + escapeHtml(pageUrl) + '" data-share-title="' + escapeHtml(pageTitle) + '" data-bn="শেয়ার (সব প্ল্যাটফর্ম)" data-en="Share (All)"><span class="pks-share-btn-txt">শেয়ার (সব প্ল্যাটফর্ম)</span></button>' +
            '</div>' +
            '<span class="pks-share-feedback" data-pks-share-feedback hidden></span>' +
            '</div>';
        mainEl.appendChild(shareWrap);
    } else if (isLandingHome && mainEl && !document.querySelector('[data-pks-page-share]')) {
        const homePrint = document.createElement('section');
        homePrint.className = 'pks-page-share-wrap pks-home-print-wrap alignwide';
        homePrint.setAttribute('data-pks-page-share', 'home');
        homePrint.innerHTML =
            '<div class="pks-profile-share pks-page-share-bar" data-pks-share>' +
            '<div class="pks-share-actions"></div>' +
            '</div>';
        mainEl.appendChild(homePrint);
    }

    // Older contact pages may still contain the demo form until their blocks are refreshed.
    document.querySelectorAll('[data-pks-contact-slot], [data-pks-contact-form]').forEach((element) => {
        if (!element.isConnected) return;
        const link = document.createElement('a');
        link.href = 'mailto:info@pensionerkallyansamiti.org';
        link.textContent = 'ইমেইল খুলুন';
        element.replaceChildren(link);
        if (element.matches('form')) element.replaceWith(link);
    });

    /* Single Profile Share Bar (WhatsApp, Facebook, Copy Link & Native Share) */
    (function initProfileShareBars() {
        const shareBars = Array.from(document.querySelectorAll('[data-pks-share]'));
        if (!shareBars.length) return;

        function fallbackCopy(text) {
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.setAttribute('readonly', '');
            ta.style.position = 'fixed';
            ta.style.top = '-9999px';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            let ok = false;
            try {
                ok = document.execCommand('copy');
            } catch (e) {
                ok = false;
            }
            document.body.removeChild(ta);
            return ok;
        }

        function showFeedback(bar, msgBn, msgEn) {
            const fb = bar.querySelector('[data-pks-share-feedback]');
            if (!fb) return;
            const isEn = document.documentElement.lang.startsWith('en');
            fb.textContent = isEn ? msgEn : msgBn;
            fb.hidden = false;
            clearTimeout(bar._pksFeedbackTimer);
            bar._pksFeedbackTimer = setTimeout(() => {
                fb.hidden = true;
                fb.textContent = '';
            }, 2600);
        }

        function copyText(text, bar, copyBtn) {
            const onCopied = () => {
                if (copyBtn) copyBtn.classList.add('is-copied');
                const isPageBar = bar.classList.contains('pks-page-share-bar');
                showFeedback(
                    bar,
                    isPageBar ? '✓ পেজের লিংক কপি হয়েছে!' : '✓ প্রোফাইল লিংক কপি হয়েছে!',
                    isPageBar ? '✓ Page link copied!' : '✓ Profile link copied!'
                );
                clearTimeout(bar._pksBtnTimer);
                bar._pksBtnTimer = setTimeout(() => {
                    if (copyBtn) copyBtn.classList.remove('is-copied');
                }, 2600);
            };
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(text).then(onCopied).catch(() => {
                    if (fallbackCopy(text)) onCopied();
                });
            } else if (fallbackCopy(text)) {
                onCopied();
            }
        }

        function syncShareLang() {
            const isEn = document.documentElement.lang.startsWith('en');
            shareBars.forEach((bar) => {
                bar.setAttribute('aria-label', isEn ? 'Share Profile' : 'প্রোফাইল শেয়ার');
                const lbl = bar.querySelector('[data-pks-share-label]');
                if (lbl) {
                    const txt = isEn ? lbl.getAttribute('data-en') : lbl.getAttribute('data-bn');
                    if (txt) lbl.textContent = txt;
                }
                bar.querySelectorAll('.pks-share-btn').forEach((btn) => {
                    const txt = isEn ? btn.getAttribute('data-en') : btn.getAttribute('data-bn');
                    const span = btn.querySelector('.pks-share-btn-txt');
                    if (span && txt) span.textContent = txt;
                });
            });
        }

        shareBars.forEach((bar) => {
            const url = bar.getAttribute('data-pks-share-url') || window.location.href;
            const title = bar.getAttribute('data-pks-share-title') || document.title;
            const text = bar.getAttribute('data-pks-share-text') || title;
            const copyBtn = bar.querySelector('[data-pks-share-copy]');
            const nativeBtn = bar.querySelector('[data-pks-share-native]');

            if (nativeBtn && typeof navigator.share === 'function') {
                nativeBtn.hidden = false;
                nativeBtn.addEventListener('click', () => {
                    navigator.share({ title, text, url }).catch((err) => {
                        if (err && err.name !== 'AbortError') {
                            copyText(url, bar, copyBtn);
                        }
                    });
                });
            }

            if (copyBtn) {
                copyBtn.addEventListener('click', () => {
                    copyText(url, bar, copyBtn);
                });
            }

            const actionsBox = bar.querySelector('.pks-share-actions');
            if (actionsBox && !bar.querySelector('[data-pks-print-trigger]')) {
                const pBtn = document.createElement('button');
                pBtn.type = 'button';
                pBtn.className = 'pks-share-btn is-print';
                pBtn.setAttribute('data-pks-print-trigger', '');
                pBtn.setAttribute('data-bn', 'প্রিন্ট করুন');
                pBtn.setAttribute('data-en', 'Print');
                pBtn.innerHTML = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg><span class="pks-share-btn-txt">প্রিন্ট করুন</span>';
                actionsBox.appendChild(pBtn);
            }
        });

        syncShareLang();
        document.addEventListener('pks:langchange', syncShareLang);
    })();

    /* Clean Bottom Print Engine (Printer handles paper size natively via OS dialog) */
    (function initOrgPrintControls() {
        let styleTag = document.getElementById('pks-print-page-rule');
        if (!styleTag) {
            styleTag = document.createElement('style');
            styleTag.id = 'pks-print-page-rule';
            document.head.appendChild(styleTag);
        }
        styleTag.textContent = '@page { margin: 14mm 14mm 15mm; }';

        function ensureLetterhead() {
            if (!mainEl) return null;
            let lh = document.querySelector('.pks-print-letterhead');
            if (!lh) {
                const logoEl = document.querySelector('.brand img, .custom-logo');
                const logoSrc = (logoEl && logoEl.src) || '/wp-content/themes/pensioner-kallyan/assets/logo.png';
                const headingEl = mainEl.querySelector('h1, .pks-pdf-doc-title, h2');
                const pageHeading = (headingEl && headingEl.textContent.trim()) || document.title.split('–')[0].trim();
                lh = document.createElement('div');
                lh.className = 'pks-print-letterhead';
                lh.innerHTML =
                    '<img src="' + escapeHtml(logoSrc) + '" alt="" class="pks-print-lh-logo">' +
                    '<div class="pks-print-lh-text">' +
                    '<strong>পেনশনার কল্যাণ সমিতি, বাংলাদেশ</strong>' +
                    '<span class="pks-print-lh-sub">pensionerkallyansamiti.org · কেন্দ্রীয় ও সারাদেশব্যাপী প্রবীণ কল্যাণ নেটওয়ার্ক</span>' +
                    '<span class="pks-print-lh-doc" data-pks-lh-doc>' + escapeHtml(pageHeading) + '</span>' +
                    '</div>' +
                    '<div class="pks-print-lh-meta" data-pks-lh-meta></div>';
                mainEl.insertAdjacentElement('afterbegin', lh);
            }
            const metaEl = lh.querySelector('[data-pks-lh-meta]');
            if (metaEl) {
                const d = new Date();
                const dateStr = d.toLocaleDateString('bn-BD', { year: 'numeric', month: 'long', day: 'numeric' });
                metaEl.innerHTML = '<span>তারিখ: ' + escapeHtml(dateStr) + '</span>';
            }
            return lh;
        }

        ensureLetterhead();

        window.pksTriggerPrint = function () {
            ensureLetterhead();
            if (drawer && !drawer.hidden) {
                drawer.hidden = true;
                fab.setAttribute('aria-expanded', 'false');
            }
            window.print();
        };

        document.addEventListener('click', (e) => {
            const trigger = e.target && e.target.closest ? e.target.closest('[data-pks-print-trigger]') : null;
            if (!trigger) return;
            e.preventDefault();
            window.pksTriggerPrint();
        });

        window.addEventListener('beforeprint', ensureLetterhead);
    })();

    /* Smart Smooth Re-triggering Scroll Reveal Animations */
    (function initScrollReveals() {
        if (!('IntersectionObserver' in window)) return;
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

        const targets = Array.from(document.querySelectorAll(
            'main .section-band, main .pks-crimson-stats-band, main .pks-process-timeline-band, main .pks-faq-band'
        ));
        if (!targets.length) return;

        const directions = ['pks-rev-up', 'pks-rev-right', 'pks-rev-up', 'pks-rev-left'];
        targets.forEach((el, idx) => {
            if (el.querySelector('.pks-dhub')) {
                el.classList.add('pks-rev', 'pks-rev-up');
            } else {
                el.classList.add('pks-rev', directions[idx % directions.length]);
            }
            const r = el.getBoundingClientRect();
            if (r.top < window.innerHeight * 0.85 && r.bottom > 60) {
                el.classList.add('is-revealed');
            }
        });

        document.documentElement.classList.add('pks-anim-ready');

        const io = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                const el = entry.target;
                if (entry.isIntersecting) {
                    el.classList.add('is-revealed');
                } else {
                    el.classList.remove('is-revealed');
                }
            });
        }, {
            threshold: 0,
            rootMargin: '-60px 0px -16% 0px',
        });

        targets.forEach((el) => io.observe(el));
    })();

    (function initCompactRosterPages() {
        if (document.querySelector('main .homepage-cover')) return;
        const container = document.querySelector('main .pks-roster') || document.querySelector('main .pks-dhub');
        if (!container) return;
        const coverHeading = document.querySelector('main .subpage-cover h1');
        const headEl = container.querySelector('.pks-roster-head, .pks-dhub-head');
        if (coverHeading && headEl && !headEl.querySelector('.pks-roster-page-title')) {
            const h1 = document.createElement('h1');
            h1.className = 'pks-roster-page-title';
            h1.textContent = coverHeading.textContent.trim();
            headEl.insertBefore(h1, headEl.firstChild);
        }

        const sectionBand = container.closest('.section-band');
        if (sectionBand && !sectionBand.querySelector('.pks-member-stats-bar')) {
            const toBn = (n) => String(n).replace(/\d/g, (d) => '০১২৩৪৫৬৭৮৯'[d]);
            const path = window.location.pathname;
            const rowCount = container.querySelectorAll('.pks-roster-row, .pks-card-general').length;

            let card1Num = rowCount > 0 ? `${toBn(rowCount)} জন` : '৬৪ জেলা';
            let card1Label = 'তালিকাভুক্ত সদস্য';
            if (path.includes('/founders')) {
                card1Label = 'মূল প্রতিষ্ঠাতা সদস্য';
            } else if (path.includes('/committee')) {
                card1Label = 'কেন্দ্রীয় নির্বাহী সদস্য';
            } else if (path.includes('/advisory-committee')) {
                card1Label = 'উপদেষ্টা পরিষদ সদস্য';
            } else if (path.includes('/divisional-committees')) {
                card1Num = '৮ বিভাগ';
                card1Label = 'বিভাগীয় সমন্বয় কমিটি';
            } else if (path.includes('/branches')) {
                card1Num = '৬৪ জেলা';
                card1Label = 'জেলা শাখা নেটওয়ার্ক';
            } else if (path.includes('/upazila-committees')) {
                card1Num = '৪৯৫ উপজেলা';
                card1Label = 'উপজেলা কমিটি নেটওয়ার্ক';
            } else if (path.includes('city-corporation')) {
                card1Label = 'সিটি কর্পোরেশন প্রতিনিধি';
            } else if (path.includes('/general-members')) {
                card1Num = 'সদস্য তালিকা';
                card1Label = 'জেলাভিত্তিক সদস্য ডিরেক্টরি';
            }

            const icons = {
                users: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
                map: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
                shield: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
                doc: '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
            };

            const hideDivisions = container.classList.contains('pks-dhub-no-divisions');
            const isUpazilaHub = container.classList.contains('pks-uhub') || path.includes('/upazila-committees');
            const card2Stat = isUpazilaHub
                ? { num: 'সারা দেশ', label: 'উপজেলা পর্যায়ের নেটওয়ার্ক', tone: 'is-green', icon: icons.map }
                : (path.includes('/branches')
                    ? { num: '৪৯৫ উপজেলা', label: 'দেশব্যাপী সাংগঠনিক বিস্তার', tone: 'is-green', icon: icons.map }
                    : { num: '৬৪ জেলা', label: 'দেশব্যাপী সাংগঠনিক বিস্তার', tone: 'is-green', icon: icons.map });
            const card3Stat = (hideDivisions || isUpazilaHub)
                ? { num: isUpazilaHub ? 'সমন্বিত ঐক্য' : 'সারা দেশ', label: 'সামরিক ও বেসামরিক ঐক্য', tone: 'is-dark', icon: icons.shield }
                : { num: '৮ বিভাগ', label: 'সামরিক ও বেসামরিক ঐক্য', tone: 'is-dark', icon: icons.shield };
            const c1Num = container.dataset.statC1Num || card1Num;
            const c1Lbl = container.dataset.statC1Lbl || card1Label;
            const c2Num = container.dataset.statC2Num || card2Stat.num;
            const c2Lbl = container.dataset.statC2Lbl || card2Stat.label;
            const c3Num = container.dataset.statC3Num || card3Stat.num;
            const c3Lbl = container.dataset.statC3Lbl || card3Stat.label;
            const isGeneralMembersPage = path.includes('/general-members');
            const stats = isGeneralMembersPage
                ? [
                    { num: '৬৪টি জেলা', label: 'জেলা — সদস্যযুক্ত জেলা (ডেমো)', tone: 'is-green', icon: icons.map },
                    { num: c1Num, label: 'সদস্য — মোট নিবন্ধিত সদস্য', tone: 'is-red', icon: icons.users },
                    { num: '৬৪টি কমিটি', label: 'কমিটি — মোট অনুমোদিত কমিটি (ডেমো)', tone: 'is-dark', icon: icons.shield },
                ]
                : [
                    { num: c1Num, label: c1Lbl, tone: 'is-red', icon: icons.users },
                    { num: c2Num, label: c2Lbl, tone: 'is-green', icon: icons.map },
                    { num: c3Num, label: c3Lbl, tone: 'is-dark', icon: icons.shield },
                    { num: '১০ দফা', label: 'ন্যায্য পেনশন ও মর্যাদা দাবি', tone: 'is-red', icon: icons.doc },
                ];

            const bar = document.createElement('div');
            bar.className = `pks-member-stats-bar alignwide${stats.length === 3 ? ' pks-mstats-3col' : ''}`;
            bar.setAttribute('aria-label', 'সদস্য ও সংগঠনের পরিসংখ্যান');
            bar.innerHTML = stats.map((s) =>
                `<div class="pks-mstat-card ${s.tone}">` +
                `<div class="pks-mstat-icon">${s.icon}</div>` +
                `<div class="pks-mstat-body">` +
                `<div class="pks-mstat-num">${s.num}</div>` +
                `<div class="pks-mstat-lbl">${s.label}</div>` +
                `</div>` +
                `</div>`
            ).join('');

            const mmap = sectionBand.querySelector('.pks-mmap');
            if (isGeneralMembersPage && mmap) {
                const mmapHost = mmap.closest('.wp-block-shortcode') || mmap;
                mmapHost.parentNode.insertBefore(bar, mmapHost);
            } else {
                container.parentNode.insertBefore(bar, container);
            }
        }
    })();

    (function initMemberCardActions() {
        const cardSelector = 'article.pks-roster-row, article.pks-card-general, article.pks-dhub-lead';

        function enhanceCards() {
            document.querySelectorAll(cardSelector).forEach((card) => {
                if (card.dataset.pksActionsDone === '1') return;
                const link = card.querySelector('a[href*="/profile/"]') || card.querySelector('a[href]');
                if (!link) return;

                const href = link.getAttribute('href');
                if (!href) return;

                const nameEl = card.querySelector('.pks-exec-name, .pks-bdg-name, .pks-flt-name, .pks-g-name, h3, h4, .pks-member-row-link');
                const imgEl = card.querySelector('img[alt]');
                const title = (nameEl ? nameEl.textContent : (imgEl ? imgEl.getAttribute('alt') : '') || 'সদস্য প্রোফাইল').trim();

                card.querySelectorAll('.pks-flt-bar, .pks-bdg-tag, .pks-card-actions').forEach((el) => el.remove());

                const actions = document.createElement('div');
                actions.className = 'pks-card-actions';

                const profileBtn = document.createElement('a');
                profileBtn.className = 'pks-card-btn pks-card-btn-profile';
                profileBtn.href = href;
                profileBtn.textContent = 'প্রোফাইল দেখুন';

                const shareBtn = document.createElement('button');
                shareBtn.type = 'button';
                shareBtn.className = 'pks-card-btn pks-card-btn-share';
                shareBtn.dataset.shareUrl = href;
                shareBtn.dataset.shareTitle = title;
                shareBtn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg><span>শেয়ার</span>';

                actions.appendChild(profileBtn);
                actions.appendChild(shareBtn);
                card.appendChild(actions);
                card.dataset.pksActionsDone = '1';
            });
        }

        function openShareModal(fullUrl, title) {
            let modal = document.getElementById('pks-share-modal');
            if (!modal) {
                modal = document.createElement('div');
                modal.id = 'pks-share-modal';
                modal.className = 'pks-share-modal';
                modal.setAttribute('role', 'dialog');
                modal.setAttribute('aria-modal', 'true');
                modal.setAttribute('aria-label', 'প্রোফাইল শেয়ার করুন');
                modal.innerHTML =
                    '<div class="pks-share-backdrop" data-pks-share-close></div>' +
                    '<div class="pks-share-dialog">' +
                    '<div class="pks-share-head">' +
                    '<h3 class="pks-share-heading" data-pks-share-heading>শেয়ার করুন</h3>' +
                    '<button type="button" class="pks-share-close" data-pks-share-close aria-label="বন্ধ করুন">✕</button>' +
                    '</div>' +
                    '<div class="pks-share-grid">' +
                    '<a class="pks-share-opt is-wa" data-share-net="wa" target="_blank" rel="noopener">WhatsApp</a>' +
                    '<a class="pks-share-opt is-fb" data-share-net="fb" target="_blank" rel="noopener">Facebook</a>' +
                    '<a class="pks-share-opt is-tg" data-share-net="tg" target="_blank" rel="noopener">Telegram</a>' +
                    '<a class="pks-share-opt is-x" data-share-net="x" target="_blank" rel="noopener">X / Twitter</a>' +
                    '<a class="pks-share-opt is-mail" data-share-net="mail">ই-মেইল</a>' +
                    '<button type="button" class="pks-share-opt is-copy" data-pks-copy-link>লিংক কপি করুন</button>' +
                    '</div>' +
                    '</div>';
                document.body.appendChild(modal);

                modal.addEventListener('click', (e) => {
                    if (e.target.closest('[data-pks-share-close]') || !e.target.closest('.pks-share-dialog')) {
                        modal.classList.remove('is-open');
                        return;
                    }
                    const copyBtn = e.target.closest('[data-pks-copy-link]');
                    if (copyBtn) {
                        const url = modal.dataset.currentUrl || window.location.href;
                        const done = () => {
                            copyBtn.textContent = 'কপি হয়েছে ✓';
                            setTimeout(() => { copyBtn.textContent = 'লিংক কপি করুন'; }, 1800);
                        };
                        if (navigator.clipboard && navigator.clipboard.writeText) {
                            navigator.clipboard.writeText(url).then(done).catch(() => {
                                prompt('লিংকটি কপি করুন:', url);
                            });
                        } else {
                            prompt('লিংকটি কপি করুন:', url);
                        }
                    }
                });
            }

            modal.dataset.currentUrl = fullUrl;
            const encUrl = encodeURIComponent(fullUrl);
            const encTitle = encodeURIComponent(title);
            const heading = modal.querySelector('[data-pks-share-heading]');
            if (heading) heading.textContent = title;

            modal.querySelector('[data-share-net="wa"]').href = 'https://wa.me/?text=' + encTitle + '%20' + encUrl;
            modal.querySelector('[data-share-net="fb"]').href = 'https://www.facebook.com/sharer/sharer.php?u=' + encUrl;
            modal.querySelector('[data-share-net="tg"]').href = 'https://t.me/share/url?url=' + encUrl + '&text=' + encTitle;
            modal.querySelector('[data-share-net="x"]').href = 'https://twitter.com/intent/tweet?url=' + encUrl + '&text=' + encTitle;
            modal.querySelector('[data-share-net="mail"]').href = 'mailto:?subject=' + encTitle + '&body=' + encTitle + '%0A' + encUrl;

            modal.classList.add('is-open');
        }

        document.addEventListener('click', (e) => {
            const btn = e.target.closest('.pks-card-btn-share');
            if (!btn) return;
            e.preventDefault();
            e.stopPropagation();
            const rawUrl = btn.dataset.shareUrl || window.location.href;
            const fullUrl = new URL(rawUrl, window.location.origin).href;
            const title = btn.dataset.shareTitle || document.title;

            if (navigator.share) {
                navigator.share({ title, text: title, url: fullUrl }).catch((err) => {
                    if (err && err.name !== 'AbortError') {
                        openShareModal(fullUrl, title);
                    }
                });
            } else {
                openShareModal(fullUrl, title);
            }
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                const modal = document.getElementById('pks-share-modal');
                if (modal) modal.classList.remove('is-open');
            }
        });

        enhanceCards();
        const obs = new MutationObserver(() => enhanceCards());
        obs.observe(document.body, { childList: true, subtree: true });
    })();
})();
