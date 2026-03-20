

document.addEventListener('DOMContentLoaded', () => {

    // ─── Scroll Reveal Animation ───
    const revealElements = document.querySelectorAll('.sv-reveal, .sv-reveal-left, .sv-reveal-right, .sv-reveal-scale');

    const revealObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                revealObserver.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -60px 0px'
    });

    revealElements.forEach(el => revealObserver.observe(el));


    // ─── Navbar Scroll Effect ───
    const navbar = document.querySelector('.sv-navbar');
    if (navbar) {
        let lastScroll = 0;
        window.addEventListener('scroll', () => {
            const currentScroll = window.pageYOffset;

            if (currentScroll > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }

            lastScroll = currentScroll;
        });
    }


    // ─── Mobile Menu Toggle ───
    const mobileToggle = document.querySelector('.sv-mobile-toggle');
    const mobileMenu = document.querySelector('.sv-mobile-menu');

    if (mobileToggle && mobileMenu) {
        mobileToggle.addEventListener('click', () => {
            mobileToggle.classList.toggle('active');
            mobileMenu.classList.toggle('active');
            document.body.style.overflow = mobileMenu.classList.contains('active') ? 'hidden' : '';
        });

        // Close on link click
        mobileMenu.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                mobileToggle.classList.remove('active');
                mobileMenu.classList.remove('active');
                document.body.style.overflow = '';
            });
        });
    }


    // ─── Dashboard Sidebar Toggle (Mobile) ───
    const sidebarToggle = document.querySelector('.sv-sidebar-toggle');
    const sidebar = document.querySelector('.sv-sidebar');

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            if (window.innerWidth <= 768) {
                if (!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
                    sidebar.classList.remove('open');
                }
            }
        });
    }


    // ─── Smooth Counter Animation ───
    const counters = document.querySelectorAll('[data-count]');
    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const target = parseInt(entry.target.getAttribute('data-count'));
                let current = 0;
                const increment = target / 60;
                const suffix = entry.target.getAttribute('data-suffix') || '';

                const updateCounter = () => {
                    if (current < target) {
                        current += increment;
                        entry.target.textContent = Math.ceil(current).toLocaleString() + suffix;
                        requestAnimationFrame(updateCounter);
                    } else {
                        entry.target.textContent = target.toLocaleString() + suffix;
                    }
                };

                updateCounter();
                counterObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });

    counters.forEach(counter => counterObserver.observe(counter));


    // ─── Auto-dismiss alerts ───
    const alerts = document.querySelectorAll('.sv-alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 400);
        }, 5000);
    });


    // ─── File input label update ───
    const fileInputs = document.querySelectorAll('.sv-file-input');
    fileInputs.forEach(input => {
        input.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) {
                const label = input.closest('.sv-form-group')?.querySelector('.sv-file-label');
                if (label) {
                    label.textContent = file.name;
                }
            }
        });
    });


    // ─── Smooth page transitions (hero elements stagger) ───
    const heroElements = document.querySelectorAll('.sv-hero-content > *');
    heroElements.forEach((el, i) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = `opacity 0.6s cubic-bezier(0.16, 1, 0.3, 1) ${i * 0.1 + 0.2}s, transform 0.6s cubic-bezier(0.16, 1, 0.3, 1) ${i * 0.1 + 0.2}s`;

        requestAnimationFrame(() => {
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        });
    });


    // ─── Hero mockup entrance ───
    const heroVisual = document.querySelector('.sv-hero-visual');
    if (heroVisual) {
        heroVisual.style.opacity = '0';
        heroVisual.style.transform = 'translateY(50px) scale(0.95)';
        heroVisual.style.transition = 'opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.6s, transform 0.8s cubic-bezier(0.16, 1, 0.3, 1) 0.6s';

        requestAnimationFrame(() => {
            heroVisual.style.opacity = '1';
            heroVisual.style.transform = 'translateY(0) scale(1)';
        });
    }


    // ─── Parallax on hero shapes ───
    const shapes = document.querySelectorAll('.sv-float-shape');
    if (shapes.length > 0) {
        window.addEventListener('scroll', () => {
            const scrollY = window.pageYOffset;
            shapes.forEach((shape, i) => {
                const speed = 0.03 * (i + 1);
                shape.style.transform = `translateY(${scrollY * speed}px)`;
            });
        });
    }


    // ─── Form field focus animation ───
    const inputs = document.querySelectorAll('.sv-input');
    inputs.forEach(input => {
        const group = input.closest('.sv-form-group');
        if (group) {
            input.addEventListener('focus', () => group.classList.add('focused'));
            input.addEventListener('blur', () => group.classList.remove('focused'));
        }
    });

});