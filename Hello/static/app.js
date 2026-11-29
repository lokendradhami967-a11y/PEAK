document.addEventListener('DOMContentLoaded', () => {
    // 1. Graceful scroll-reveal animation for elements marked with [data-reveal]
    const revealEls = document.querySelectorAll('[data-reveal]');
    if ('IntersectionObserver' in window && revealEls.length) {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('is-visible');
                        // Animate each element once
                        observer.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.1 }
        );
        revealEls.forEach((el) => observer.observe(el));
    } else {
        revealEls.forEach((el) => el.classList.add('is-visible'));
    }

    // 2. Floating toast notifications rendered in the bottom-right container
    const toastContainer = document.getElementById('peak-toast-container');
    window.showPeakToast = (message, isError = false) => {
        if (!toastContainer) return;
        const toast = document.createElement('div');
        toast.className = 'peak-toast';
        const iconClass = isError ? 'bi-exclamation-circle text-danger' : 'bi-check2-circle text-gold';
        toast.innerHTML = `<i class="bi ${iconClass} fs-5"></i><span>${message}</span>`;
        toastContainer.appendChild(toast);

        // Fade out and clean up after 3 seconds
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(8px)';
            toast.style.transition = 'all 0.25s ease';
            setTimeout(() => toast.remove(), 260);
        }, 3000);
    };

    // 3. Intercept Add-to-Cart forms for instant AJAX updates without page reload
    document.querySelectorAll('.js-add-to-cart').forEach((form) => {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const submitBtn = form.querySelector('button[type="submit"]');
            const originalHtml = submitBtn ? submitBtn.innerHTML : '';
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Adding';
            }

            try {
                const formData = new FormData(form);
                const res = await fetch(form.action, {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'Accept': 'application/json',
                    },
                });
                const data = await res.json();

                if (res.ok && data.ok) {
                    // Sync both desktop and mobile navbar bag badges and trigger pulse
                    document.querySelectorAll('.peak-cart-count').forEach((badge) => {
                        badge.textContent = data.cart_count;
                        badge.classList.remove('bump');
                        void badge.offsetWidth;
                        badge.classList.add('bump');
                    });
                    window.showPeakToast(data.message || 'Added to your bag.');
                    if (submitBtn) {
                        submitBtn.innerHTML = '<i class="bi bi-check2 me-1"></i> Added';
                        setTimeout(() => {
                            submitBtn.innerHTML = originalHtml;
                            submitBtn.disabled = false;
                        }, 1100);
                    }
                } else {
                    window.showPeakToast(data.message || 'Unable to add item.', true);
                    if (submitBtn) {
                        submitBtn.innerHTML = originalHtml;
                        submitBtn.disabled = false;
                    }
                }
            } catch (err) {
                // Fall back to standard browser form POST if fetch fails
                form.submit();
            }
        });
    });

    // 4. Interactive -/+ quantity steppers on Product Detail and Cart pages
    document.querySelectorAll('.js-qty-stepper').forEach((wrapper) => {
        const input = wrapper.querySelector('input[type="number"]');
        const dec = wrapper.querySelector('[data-step="-1"]');
        const inc = wrapper.querySelector('[data-step="1"]');
        if (!input) return;

        const updateVal = (delta) => {
            const min = parseInt(input.min || '1', 10);
            const max = parseInt(input.max || '99', 10);
            const curr = parseInt(input.value || '1', 10);
            const next = Math.min(max, Math.max(min, curr + delta));
            input.value = next;

            // Auto-submit when used inside the Shopping Cart page
            if (wrapper.dataset.autosubmit === 'true') {
                const form = wrapper.closest('form');
                if (form) form.submit();
            }
        };

        if (dec) dec.addEventListener('click', () => updateVal(-1));
        if (inc) inc.addEventListener('click', () => updateVal(1));
    });
});
