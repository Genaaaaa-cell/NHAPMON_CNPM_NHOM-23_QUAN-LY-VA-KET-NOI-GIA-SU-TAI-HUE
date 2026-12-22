// ==========================================================================
// HUEUNI GLOBAL UI: TAILWIND CONFIG, BRAND INFO, NAVBAR MENU & FLASH ALERTS
// ==========================================================================
window.HUEUNI_BRAND = {
    name: 'HueUni',
    supportEmail: 'hotro@hueuni-tutor.vn',
    hotline: '0234 3888 999',
};

if (window.tailwind) {
    window.tailwind.config = {
        theme: {
            extend: {
                colors: {
                    primary: '#1e40af',
                    secondary: '#0d9488',
                },
                fontFamily: {
                    sans: ['Inter', 'system-ui', 'sans-serif'],
                    display: ['Plus Jakarta Sans', 'Inter', 'system-ui', 'sans-serif'],
                },
                boxShadow: {
                    card: '0 20px 50px -12px rgba(15, 23, 42, 0.08)',
                    glow: '0 10px 25px -5px rgba(79, 70, 229, 0.35)',
                },
            },
        },
    };
}

document.addEventListener('DOMContentLoaded', () => {
    // 1. Dong/mo menu nguoi dung tren Navbar
    const userMenuToggles = document.querySelectorAll('[data-user-menu-toggle], #user-menu-btn, .user-menu-toggle');
    userMenuToggles.forEach((btn) => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const targetSelector = btn.getAttribute('data-user-menu-toggle');
            const menu = targetSelector
                ? document.querySelector(targetSelector)
                : btn.parentElement?.querySelector('[data-user-menu], #user-menu-dropdown, .user-menu-dropdown');
            if (menu) {
                menu.classList.toggle('hidden');
                const expanded = !menu.classList.contains('hidden');
                btn.setAttribute('aria-expanded', String(expanded));
            }
        });
    });

    // Dong menu nguoi dung khi click ra ngoai
    document.addEventListener('click', (e) => {
        if (!e.target.closest('[data-user-menu], #user-menu-dropdown, .user-menu-dropdown')) {
            document.querySelectorAll('[data-user-menu], #user-menu-dropdown, .user-menu-dropdown').forEach((menu) => {
                menu.classList.add('hidden');
            });
        }
    });

    // 2. Dong/mo menu dieu huong (overlay sheet cuon muot) tren thiet bi di dong
    const mobileMenuToggle = document.querySelector('[data-mobile-menu-toggle], #mobile-menu-toggle, .mobile-menu-toggle');
    const navbarCollapse = document.querySelector('[data-navbar-collapse], #navbar-collapse, .navbar-collapse');
    let mobileBackdrop = null;

    if (mobileMenuToggle && navbarCollapse) {
        mobileBackdrop = document.createElement('div');
        mobileBackdrop.className = 'mobile-menu-backdrop';
        mobileBackdrop.setAttribute('aria-hidden', 'true');
        document.body.appendChild(mobileBackdrop);
    }

    const setMobileMenuState = (isOpen) => {
        if (!mobileMenuToggle || !navbarCollapse) return;
        navbarCollapse.classList.toggle('is-open', isOpen);
        document.body.classList.toggle('mobile-menu-open', isOpen);
        mobileBackdrop?.classList.toggle('is-open', isOpen);
        mobileMenuToggle.setAttribute('aria-expanded', String(isOpen));
        mobileMenuToggle.setAttribute('aria-label', isOpen ? 'Đóng menu điều hướng' : 'Mở menu điều hướng');
        mobileMenuToggle.textContent = isOpen ? '✕' : '☰';
    };

    if (mobileMenuToggle && navbarCollapse) {
        setMobileMenuState(false);

        window.addEventListener('pageshow', () => {
            setMobileMenuState(false);
        });

        mobileMenuToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            const isOpen = !navbarCollapse.classList.contains('is-open');
            setMobileMenuState(isOpen);
        });

        mobileBackdrop?.addEventListener('click', () => {
            setMobileMenuState(false);
        });

        // Dong menu mobile khi bam ra ngoai thanh navbar
        document.addEventListener('click', (e) => {
            if (
                navbarCollapse.classList.contains('is-open') &&
                !e.target.closest('.navbar')
            ) {
                setMobileMenuState(false);
            }
        });

        // Dong menu mobile khi nhan phim Escape
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && navbarCollapse.classList.contains('is-open')) {
                setMobileMenuState(false);
            }
        });

        // Dong menu mobile khi chon mot lien ket dieu huong
        navbarCollapse.querySelectorAll('a.nav-link, a.dropdown-item, a.nav-auth-btn').forEach((link) => {
            link.addEventListener('click', () => {
                setMobileMenuState(false);
            });
        });

        // Khi phong to len desktop (> 992px), tu dong reset trang thai icon & khoa cuon
        window.addEventListener('resize', () => {
            if (window.innerWidth > 992 && navbarCollapse.classList.contains('is-open')) {
                setMobileMenuState(false);
            }
        });
    }

    // 3. Tu dong an thong bao flash() sau 4 giay
    const flashAlerts = document.querySelectorAll('.alert, [data-flash-alert], .flash-message');
    flashAlerts.forEach((alertEl) => {
        setTimeout(() => {
            alertEl.classList.add('is-hiding');
            alertEl.style.opacity = '0';
            setTimeout(() => alertEl.remove(), 400);
        }, 4000);
    });
});
