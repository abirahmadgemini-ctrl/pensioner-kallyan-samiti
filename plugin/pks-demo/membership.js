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
    let current = 0;

    function updateIndicators(step) {
        indicators.forEach((ind, index) => {
            const num = ind.querySelector('.pks-step-num');
            ind.classList.toggle('is-done', index < step);
            if (index < step) {
                ind.removeAttribute('aria-current');
                if (num) num.textContent = '✓';
            } else if (index === step) {
                ind.setAttribute('aria-current', 'step');
                if (num) num.textContent = String(index + 1);
            } else {
                ind.removeAttribute('aria-current');
                if (num) num.textContent = String(index + 1);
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
        next.hidden = step === 2;
        complete.hidden = step !== 2;
        if (errorBox) errorBox.hidden = true;
        steps[step].querySelector('legend').focus();
    }

    function validate() {
        return Array.from(steps[current].querySelectorAll('input, select, textarea')).every(field => {
            if (field.type === 'tel') {
                field.value = field.value.trim().replace(/[০-৯]/g, digit => String(digit.charCodeAt(0) - 2534)).replace(/[\s-]+/g, '');
            }
            if (field.type === 'text' || field.tagName === 'TEXTAREA') {
                field.value = field.value.trim();
            }
            return field.reportValidity();
        });
    }

    function populateSummary(target) {
        target.replaceChildren();
        root.querySelectorAll('[data-review-label]').forEach(field => {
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
        if (current === 1) {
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
        complete.textContent = 'Submitting...';

        try {
            const formData = new FormData(flow);
            formData.append('action', 'pks_submit_membership');
            formData.append('nonce', nonce);

            const res = await fetch(ajaxUrl, { method: 'POST', body: formData });
            const contentType = res.headers.get('content-type') || '';
            const payload = contentType.includes('application/json') ? await res.json() : null;

            if ((!res.ok && (res.status === 404 || res.status === 405)) || !payload) {
                populateSummary(finalSummary);
                if (refCodeEl) {
                    refCodeEl.textContent = 'PKS-PREVIEW-' + String(Math.floor(1000 + Math.random() * 9000));
                }
                if (finishedHeading) {
                    finishedHeading.textContent = 'Application preview ready! On the live WordPress site this submits directly to Pending Requests for admin approval.';
                }
                flow.hidden = true;
                finished.hidden = false;
                finished.focus();
                return;
            }

            if (!res.ok || !payload.success) {
                const msg = (payload && payload.data && payload.data.message) ? payload.data.message : 'Unable to submit right now. Please try again.';
                if (errorBox) {
                    errorBox.textContent = msg;
                    errorBox.hidden = false;
                }
                return;
            }

            populateSummary(finalSummary);
            if (refCodeEl && payload.data.reference) {
                refCodeEl.textContent = payload.data.reference;
            }
            if (finishedHeading && payload.data.message) {
                finishedHeading.textContent = payload.data.message;
            }
            flow.hidden = true;
            finished.hidden = false;
            finished.focus();
        } catch (err) {
            if (errorBox) {
                errorBox.textContent = 'Network error while sending application. Please try again.';
                errorBox.hidden = false;
            }
        } finally {
            complete.disabled = false;
            complete.textContent = originalLabel;
        }
    });

    if (printBtn) {
        printBtn.addEventListener('click', () => window.print());
    }

    if (resetBtn) {
        resetBtn.addEventListener('click', function () {
            flow.reset();
            review.replaceChildren();
            finalSummary.replaceChildren();
            finished.hidden = true;
            flow.hidden = false;
            show(0);
        });
    }

    flow.hidden = false;
    updateIndicators(0);
});
