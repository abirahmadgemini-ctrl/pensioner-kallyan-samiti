document.querySelectorAll('[data-pks-membership]').forEach(function (root) {
    const steps = Array.from(root.querySelectorAll('[data-step]'));
    const indicators = Array.from(root.querySelectorAll('[data-step-indicator]'));
    const flow = root.querySelector('[data-flow]');
    const back = root.querySelector('[data-back]');
    const next = root.querySelector('[data-next]');
    const complete = root.querySelector('[data-complete]');
    const review = root.querySelector('[data-review]');
    const errorBox = root.querySelector('[data-error]');
    const finished = root.querySelector('[data-finished]');
    const finishedHeading = root.querySelector('[data-finished-heading]');
    const refCodeEl = root.querySelector('[data-ref-code]');
    const finalSummary = root.querySelector('[data-final-summary]');
    const printBtn = root.querySelector('[data-print]');
    const resetBtn = root.querySelector('[data-reset]');
    const ajaxUrl = root.dataset.ajaxUrl;
    const nonce = root.dataset.nonce;
    const DRAFT_KEY = 'pks_membership_draft_v2';
    const DRAFT_MAX_AGE_MS = 7 * 24 * 60 * 60 * 1000;
    // Sensitive fields are never written to localStorage, so a shared
    // computer cannot leak them after the applicant leaves.
    const DRAFT_EXCLUDE = new Set(['nid', 'ppo_number', 'dob', 'mobile', 'email', 'email_top', 'heir_mobile', 'payment_sender', 'present_address', 'permanent_address', 'pks_website_hp']);
    try { localStorage.removeItem('pks_membership_draft_v1'); } catch (e) {}
    let current = 0;

    function saveDraft() {
        try {
            const data = { step: current, savedAt: Date.now(), fields: {}, checks: {} };
            flow.querySelectorAll('input, select, textarea').forEach((field) => {
                if (!field.name && field.type !== 'checkbox') return;
                if (field.type === 'file' || field.type === 'hidden') return;
                if (DRAFT_EXCLUDE.has(field.name)) return;
                if (field.type === 'radio') {
                    if (field.checked) data.fields[field.name] = field.value;
                } else if (field.type === 'checkbox') {
                    const key = field.name || '__consent';
                    data.checks[key] = Boolean(field.checked);
                } else {
                    data.fields[field.name] = field.value;
                }
            });
            localStorage.setItem(DRAFT_KEY, JSON.stringify(data));
        } catch (e) {}
    }

    function clearDraft() {
        try {
            localStorage.removeItem(DRAFT_KEY);
        } catch (e) {}
    }

    function restoreDraft() {
        try {
            const raw = localStorage.getItem(DRAFT_KEY);
            if (!raw) return 0;
            const data = JSON.parse(raw);
            if (!data || !data.savedAt || (Date.now() - data.savedAt) > DRAFT_MAX_AGE_MS) {
                clearDraft();
                return 0;
            }
            if (data && data.fields) {
                Object.keys(data.fields).forEach((name) => {
                    const val = data.fields[name];
                    const matches = Array.from(flow.querySelectorAll(`[name="${CSS.escape(name)}"]`));
                    if (!matches.length) return;
                    if (matches[0].type === 'radio') {
                        const hit = matches.find((r) => r.value === val);
                        if (hit) hit.checked = true;
                    } else if (matches[0].type !== 'file') {
                        matches[0].value = val;
                    }
                });
            }
            if (data && data.checks) {
                Object.keys(data.checks).forEach((key) => {
                    const el = key === '__consent'
                        ? flow.querySelector('.pks-consent input[type="checkbox"]')
                        : flow.querySelector(`input[type="checkbox"][name="${CSS.escape(key)}"]`);
                    if (el) el.checked = Boolean(data.checks[key]);
                });
            }
            const s = Number(data && data.step);
            return Number.isInteger(s) && s >= 0 && s < steps.length ? s : 0;
        } catch (e) {
            return 0;
        }
    }

    // Pre-fill from homepage hero registration card (sessionStorage or URL query params)
    try {
        // Prefill only from sessionStorage; personal data must never travel
        // in the URL query string (browser history / server logs).
        const stored = JSON.parse(sessionStorage.getItem('pks_prefill_reg') || 'null') || {};
        ['name_bn', 'name_en', 'mobile', 'email', 'present_address'].forEach((k) => {
            const val = stored[k] || '';
            if (!val) return;
            const fields = Array.from(flow.querySelectorAll(`[name="${k}"]`));
            if (fields.length > 1 && fields[0].type === 'radio') {
                const match = fields.find((f) => f.value === val);
                if (match) match.checked = true;
            } else if (fields[0]) {
                fields[0].value = val;
            }
        });
        sessionStorage.removeItem('pks_prefill_reg');
    } catch (e) {}

    function updateIndicators(step) {
        const bnNums = ['১', '২', '৩', '৪'];
        indicators.forEach((ind, index) => {
            const num = ind.querySelector('.pks-step-num');
            ind.classList.toggle('is-done', index < step);
            if (index < step) {
                ind.removeAttribute('aria-current');
                if (num) num.textContent = '✓';
            } else if (index === step) {
                ind.setAttribute('aria-current', 'step');
                if (num) num.textContent = bnNums[index] || String(index + 1);
            } else {
                ind.removeAttribute('aria-current');
                if (num) num.textContent = bnNums[index] || String(index + 1);
            }
        });
    }

    function show(step) {
        current = step;
        steps.forEach((item, index) => {
            item.hidden = index !== step;
        });
        updateIndicators(step);
        back.hidden = step === 0;
        next.hidden = step === steps.length - 1;
        complete.hidden = step !== steps.length - 1;
        if (errorBox) errorBox.hidden = true;
        saveDraft();
        steps[step].querySelector('legend').focus();
        root.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function validate() {
        return Array.from(steps[current].querySelectorAll('input, select, textarea')).every((field) => {
            if (field.type === 'tel' || field.name === 'nid' || field.name === 'ppo_number' || field.name === 'payment_sender' || field.name === 'heir_mobile') {
                field.value = field.value.trim().replace(/[০-৯]/g, (d) => String(d.charCodeAt(0) - 2534));
            }
            if (field.type === 'tel') {
                field.value = field.value.replace(/[\s-]+/g, '');
            } else if (field.type === 'text' || field.tagName === 'TEXTAREA') {
                field.value = field.value.trim();
            }
            return field.reportValidity();
        });
    }

    function populateSummary(target) {
        target.replaceChildren();
        const seenRadio = new Set();
        root.querySelectorAll('[data-review-label]').forEach((field) => {
            if (field.type === 'radio') {
                if (seenRadio.has(field.name)) return;
                const checked = root.querySelector(`input[type="radio"][name="${field.name}"]:checked`);
                if (!checked) return;
                seenRadio.add(field.name);
                const label = document.createElement('dt');
                const value = document.createElement('dd');
                label.textContent = field.dataset.reviewLabel;
                value.textContent = checked.value;
                target.append(label, value);
                return;
            }
            if (!field.value) return;
            const label = document.createElement('dt');
            const value = document.createElement('dd');
            label.textContent = field.dataset.reviewLabel;
            value.textContent = field.value;
            target.append(label, value);
        });
    }

    next.addEventListener('click', function () {
        if (!validate()) return;
        if (review && current === steps.length - 2) {
            populateSummary(review);
        }
        show(current + 1);
    });

    back.addEventListener('click', () => show(current - 1));

    complete.addEventListener('click', async function () {
        if (!validate()) return;
        if (errorBox) errorBox.hidden = true;

        const originalLabel = complete.textContent;
        complete.disabled = true;
        complete.textContent = 'জমা হচ্ছে...';

        try {
            const formData = new FormData(flow);
            formData.append('action', 'pks_submit_membership');
            formData.append('nonce', nonce);

            const res = await fetch(ajaxUrl, { method: 'POST', body: formData });
            const contentType = res.headers.get('content-type') || '';
            const payload = contentType.includes('application/json') ? await res.json() : null;

            if ((!res.ok && (res.status === 404 || res.status === 405)) || !payload) {
                // Never fake success: on the static site there is no WordPress
                // backend, so the application was NOT received. Keep the form
                // and the saved draft so nothing the applicant typed is lost.
                saveDraft();
                if (errorBox) {
                    errorBox.textContent = 'দুঃখিত, অনলাইন আবেদন এই মুহূর্তে জমা নেওয়া যাচ্ছে না — আপনার আবেদনটি এখনো জমা হয়নি। আপনার পূরণ করা তথ্য এই ব্রাউজারে সংরক্ষিত আছে; অনুগ্রহ করে কিছুক্ষণ পরে আবার চেষ্টা করুন অথবা সমিতির দপ্তরে যোগাযোগ করুন।';
                    errorBox.hidden = false;
                    errorBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
                return;
            }

            if (!res.ok || !payload.success) {
                const msg = (payload && payload.data && payload.data.message) ? payload.data.message : 'জমা দেওয়া যায়নি, দয়া করে আবার চেষ্টা করুন।';
                if (errorBox) {
                    errorBox.textContent = msg;
                    errorBox.hidden = false;
                }
                return;
            }

            populateSummary(finalSummary);
            if (refCodeEl && payload.data.reference) refCodeEl.textContent = payload.data.reference;
            if (finishedHeading && payload.data.message) finishedHeading.textContent = payload.data.message;
            clearDraft();
            flow.hidden = true;
            finished.hidden = false;
            finished.focus();
        } catch (err) {
            if (errorBox) {
                errorBox.textContent = 'নেটওয়ার্ক ত্রুটি, অনুগ্রহ করে আবার চেষ্টা করুন।';
                errorBox.hidden = false;
            }
        } finally {
            complete.disabled = false;
            complete.textContent = originalLabel;
        }
    });

    if (printBtn) printBtn.addEventListener('click', () => window.print());

    if (resetBtn) {
        resetBtn.addEventListener('click', function () {
            clearDraft();
            flow.reset();
            if (review) review.replaceChildren();
            finalSummary.replaceChildren();
            finished.hidden = true;
            flow.hidden = false;
            show(0);
        });
    }

    flow.addEventListener('input', saveDraft);
    flow.addEventListener('change', saveDraft);

    flow.hidden = false;
    const restoredStep = restoreDraft();
    if (restoredStep > 0) {
        steps.forEach((item, index) => {
            item.hidden = index !== restoredStep;
        });
        current = restoredStep;
        back.hidden = restoredStep === 0;
        next.hidden = restoredStep === steps.length - 1;
        complete.hidden = restoredStep !== steps.length - 1;
    }
    updateIndicators(current);
});
