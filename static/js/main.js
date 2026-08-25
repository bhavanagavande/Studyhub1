// =========================================================
// STUDY HUB — main.js
// Scroll-reveal animations, navbar shrink, live validation,
// favorite button micro-interaction.
// =========================================================

document.addEventListener('DOMContentLoaded', function () {

    // ---- Light / Dark mode toggle ----
    const themeBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeToggleIcon');
    const applyIcon = () => {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        if (themeIcon) themeIcon.className = isDark ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
    };
    applyIcon();
    if (themeBtn) {
        themeBtn.addEventListener('click', function () {
            const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            if (isDark) {
                document.documentElement.removeAttribute('data-theme');
                localStorage.setItem('studyhub-theme', 'light');
            } else {
                document.documentElement.setAttribute('data-theme', 'dark');
                localStorage.setItem('studyhub-theme', 'dark');
            }
            applyIcon();
        });
    }

    // ---- Toast notifications: auto-dismiss + manual close ----
    document.querySelectorAll('.app-toast').forEach(function (toast, index) {
        const dismiss = () => {
            toast.classList.add('toast-hide');
            setTimeout(() => toast.remove(), 300);
        };
        const timer = setTimeout(dismiss, 4500 + index * 150);
        const closeBtn = toast.querySelector('.toast-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function () {
                clearTimeout(timer);
                dismiss();
            });
        }
    });

    // ---- Scroll progress bar ----
    const progressBar = document.createElement('div');
    progressBar.className = 'scroll-progress';
    document.body.appendChild(progressBar);
    window.addEventListener('scroll', function () {
        const scrollTop = window.scrollY;
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;
        progressBar.style.width = pct + '%';
    });

    // ---- Back to top button ----
    const backToTop = document.createElement('button');
    backToTop.className = 'back-to-top';
    backToTop.innerHTML = '<i class="fa-solid fa-arrow-up"></i>';
    backToTop.setAttribute('aria-label', 'Back to top');
    document.body.appendChild(backToTop);
    window.addEventListener('scroll', function () {
        backToTop.classList.toggle('show', window.scrollY > 400);
    });
    backToTop.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // ---- Animated counters (stat numbers with data-count) ----
    const counters = document.querySelectorAll('.stat-number[data-count]');
    if (counters.length) {
        const animateCounter = (el) => {
            const target = parseInt(el.dataset.count, 10) || 0;
            const duration = 1200;
            const start = performance.now();
            const step = (now) => {
                const progress = Math.min((now - start) / duration, 1);
                const eased = 1 - Math.pow(1 - progress, 3);
                el.textContent = Math.floor(eased * target);
                if (progress < 1) {
                    requestAnimationFrame(step);
                } else {
                    el.textContent = target;
                }
            };
            requestAnimationFrame(step);
        };
        if ('IntersectionObserver' in window) {
            const counterObserver = new IntersectionObserver((entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        animateCounter(entry.target);
                        counterObserver.unobserve(entry.target);
                    }
                });
            }, { threshold: 0.4 });
            counters.forEach((el) => counterObserver.observe(el));
        } else {
            counters.forEach(animateCounter);
        }
    }

    // ---- Button ripple effect ----
    document.querySelectorAll('.btn-primary-glow, .btn-outline-primary-glow, .btn-outline-primary-glass').forEach((btn) => {
        btn.addEventListener('click', function (e) {
            const rect = this.getBoundingClientRect();
            const ripple = document.createElement('span');
            const size = Math.max(rect.width, rect.height);
            ripple.className = 'ripple';
            ripple.style.width = ripple.style.height = size + 'px';
            ripple.style.left = (e.clientX - rect.left - size / 2) + 'px';
            ripple.style.top = (e.clientY - rect.top - size / 2) + 'px';
            this.appendChild(ripple);
            setTimeout(() => ripple.remove(), 600);
        });
    });

    // ---- Highlight active nav link based on current path ----
    const currentPath = window.location.pathname;
    document.querySelectorAll('.navbar .nav-link').forEach((link) => {
        try {
            const linkPath = new URL(link.href).pathname;
            if (linkPath === currentPath) link.classList.add('active');
        } catch (e) { /* ignore malformed hrefs like # */ }
    });

    // ---- Fade-up reveal on scroll ----
    const revealEls = document.querySelectorAll('.fade-up');
    if ('IntersectionObserver' in window && revealEls.length) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('in-view');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.15 });
        revealEls.forEach((el) => observer.observe(el));
    } else {
        revealEls.forEach((el) => el.classList.add('in-view'));
    }

    // ---- Navbar background intensifies on scroll ----
    const navbar = document.querySelector('.navbar-glass');
    if (navbar) {
        window.addEventListener('scroll', function () {
            if (window.scrollY > 30) {
                navbar.style.background = 'rgba(255,255,255,0.9)';
                navbar.style.boxShadow = '0 6px 28px rgba(37,99,235,0.15)';
            } else {
                navbar.style.background = 'rgba(255,255,255,0.65)';
                navbar.style.boxShadow = '0 4px 24px rgba(37,99,235,0.08)';
            }
        });
    }

    // ---- Bootstrap client-side validation styling ----
    const forms = document.querySelectorAll('form.needs-validation');
    forms.forEach((form) => {
        form.addEventListener('submit', (event) => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // ---- Auto-dismiss alerts after a few seconds ----
    document.querySelectorAll('.alert').forEach((alert) => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 6000);
    });

    // ---- Favorite heart micro animation ----
    document.querySelectorAll('.favorite-btn').forEach((btn) => {
        btn.addEventListener('click', function () {
            this.classList.add('active', 'pop');
            setTimeout(() => this.classList.remove('pop'), 400);
        });
    });

    // ---- Live search debounce on material search inputs ----
    const searchInput = document.querySelector('input[name="q"]');
    if (searchInput && searchInput.form && searchInput.form.dataset.autosubmit === 'true') {
        let debounceTimer;
        searchInput.addEventListener('input', function () {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => searchInput.form.submit(), 600);
        });
    }
});
