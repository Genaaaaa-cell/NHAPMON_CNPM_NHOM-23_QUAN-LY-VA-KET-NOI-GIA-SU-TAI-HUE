// ==========================================================================
// SCRUM-52: AUTH-VALIDATE.JS (REALTIME VALIDATION, TOGGLE PASS, TAB & ROLE)
// ==========================================================================
document.addEventListener('DOMContentLoaded', () => {
    const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    const PHONE_REGEX = /^(0|\+84)[3|5|7|8|9][0-9]{8}$/;
    const USER_CODE_REGEX = /^[a-zA-Z0-9._-]{3,30}$/;

    function showError(input, message) {
        clearError(input);
        if (!input) return;
        input.style.borderColor = '#ef4444';
        input.classList.add('is-invalid');

        const err = document.createElement('p');
        err.className = 'js-error-msg';
        err.style.color = '#ef4444';
        err.style.fontSize = '0.78rem';
        err.style.marginTop = '4px';
        err.style.fontWeight = '500';
        err.textContent = message;

        const container = input.closest('.relative') || input.parentElement;
        if (container) container.appendChild(err);
    }

    function clearError(input) {
        if (!input) return;
        input.style.borderColor = '';
        input.classList.remove('is-invalid');
        const container = input.closest('.relative') || input.parentElement;
        if (container) {
            container.querySelectorAll('.js-error-msg').forEach((el) => el.remove());
        }
    }

    // 1. Nut an / hien mat khau (Tranh gan trung neu login.js da gan)
    document.querySelectorAll('[data-toggle-password]').forEach((btn) => {
        if (btn.dataset.authBound) return;
        btn.dataset.authBound = 'true';
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-toggle-password');
            const input = document.getElementById(targetId);
            if (!input) return;
            input.type = input.type === 'password' ? 'text' : 'password';
        });
    });

    // 2. Chuyen doi muot tab Dang nhap / Dang ky (ho tro data-auth-tab)
    document.querySelectorAll('[data-auth-tab]').forEach((tabBtn) => {
        tabBtn.addEventListener('click', () => {
            const target = tabBtn.getAttribute('data-auth-tab');
            document.querySelectorAll('[data-auth-panel]').forEach((panel) => {
                panel.classList.toggle('hidden', panel.getAttribute('data-auth-panel') !== target);
            });
        });
    });

    // 3. Chon vai tro (Phu huynh / Gia su)
    document.querySelectorAll('[data-select-role], .role-card[data-role]').forEach((card) => {
        card.addEventListener('click', () => {
            const roleVal = card.getAttribute('data-select-role') || card.getAttribute('data-role');
            const roleInput = document.querySelector('input[name="role"], #reg-role');
            if (roleInput && roleVal) roleInput.value = roleVal;
        });
    });

    // 4. Hien thi thong bao loi tra ve tu Server (data-server-errors JSON hoac ?error=...)
    const serverErrorBox = document.querySelector('[data-server-errors]');
    if (serverErrorBox) {
        try {
            const errors = JSON.parse(serverErrorBox.getAttribute('data-server-errors') || '{}');
            Object.entries(errors).forEach(([fieldName, msg]) => {
                const field = document.querySelector(`[name="${fieldName}"], #${fieldName}`);
                if (field && msg) showError(field, msg);
            });
        } catch (_) {}
    }

    // 5. Kiem tra hop le tung truong (Realtime + Submit)
    function validateField(input, form) {
        if (!input || input.offsetParent === null) return true;
        const val = input.value.trim();
        const type = input.type;
        const idName = `${input.id} ${input.name}`.toLowerCase();
        const label = (input.closest('div')?.parentElement?.innerText || input.placeholder || '').toLowerCase();

        if (!val) {
            showError(input, 'Vui long nhap day du thong tin nay.');
            return false;
        }

        // Kiem tra So dien thoai
        if (type === 'tel' || idName.includes('phone') || idName.includes('sdt')) {
            if (!PHONE_REGEX.test(val.replace(/\s+/g, ''))) {
                showError(input, 'So dien thoai khong hop le (VD: 0912345678).');
                return false;
            }
        }

        // Kiem tra Email thuan tuy
        if (type === 'email' || (idName.includes('email') && !idName.includes('identifier'))) {
            if (!EMAIL_REGEX.test(val)) {
                showError(input, 'Email khong dung dinh dang (VD: 22t1020456@husc.edu.vn).');
                return false;
            }
        }

        // Kiem tra o Dang nhap (Email / SDT / Ten dang nhap / Ma SV)
        if (idName.includes('identifier')) {
            const cleanVal = val.replace(/\s+/g, '');
            if (!EMAIL_REGEX.test(val) && !PHONE_REGEX.test(cleanVal) && !USER_CODE_REGEX.test(val)) {
                showError(input, 'Vui long nhap dung Email, SDT hoac Ma sinh vien.');
                return false;
            }
        }

        // Kiem tra Mat khau toi thieu 6 ky tu
        if (type === 'password' && !idName.includes('confirm') && !label.includes('xác nhận')) {
            if (val.length < 6) {
                showError(input, 'Mat khau phai co toi thieu 6 ky tu.');
                return false;
            }
        }

        // Kiem tra Xac nhan mat khau
        if (type === 'password' && (idName.includes('confirm') || label.includes('xác nhận'))) {
            const passInputs = Array.from(form.querySelectorAll('input[type="password"]')).filter((el) => el.offsetParent !== null);
            if (passInputs.length >= 2 && passInputs[0].value !== val) {
                showError(input, 'Mat khau xac nhan khong trung khop.');
                return false;
            }
        }

        clearError(input);
        return true;
    }

    document.querySelectorAll('form').forEach((form) => {
        const inputs = form.querySelectorAll('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]):not([type="file"])');

        // Realtime validation ngay khi nguoi dung go
        inputs.forEach((input) => {
            input.addEventListener('input', () => validateField(input, form));
            input.addEventListener('blur', () => validateField(input, form));
        });

        // Chan submit neu du lieu khong hop le
        form.addEventListener('submit', (e) => {
            let isValid = true;
            inputs.forEach((input) => {
                if (!validateField(input, form)) isValid = false;
            });

            form.querySelectorAll('select').forEach((sel) => {
                if (sel.offsetParent !== null && sel.hasAttribute('required') && (!sel.value || sel.selectedIndex === 0)) {
                    showError(sel, 'Vui lòng chọn Trường / Khoa trực thuộc.');
                    isValid = false;
                }
            });

            form.querySelectorAll('input[type="checkbox"]').forEach((cb) => {
                if (cb.offsetParent !== null && (cb.id === 'reg-terms' || (cb.parentElement?.innerText || '').toLowerCase().includes('điều khoản')) && !cb.checked) {
                    showError(cb, 'Ban can dong y voi Dieu khoan dich vu de dang ky.');
                    isValid = false;
                }
            });

            if (!isValid) {
                e.preventDefault();
                e.stopImmediatePropagation();
            }
        }, true);
    });
});
