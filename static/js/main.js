// ==========================================================================
// SCRUM-51: GLOBAL UI INTERACTIONS (NAVBAR USER MENU & AUTO-HIDE FLASH ALERTS)
// ==========================================================================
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

    // 2. Dong/mo menu dieu huong tren thiet bi di dong
    const mobileMenuToggle = document.querySelector('[data-mobile-menu-toggle], #mobile-menu-toggle, .mobile-menu-toggle');
    const navbarCollapse = document.querySelector('[data-navbar-collapse], #navbar-collapse, .navbar-collapse');
    if (mobileMenuToggle && navbarCollapse) {
        mobileMenuToggle.addEventListener('click', () => {
            const isOpen = navbarCollapse.classList.toggle('is-open');
            mobileMenuToggle.setAttribute('aria-expanded', String(isOpen));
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
