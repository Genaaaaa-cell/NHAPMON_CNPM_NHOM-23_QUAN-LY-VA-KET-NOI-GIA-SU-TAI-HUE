// ==========================================================================
// SCRUM-35: JAVASCRIPT VALIDATE FORM ĐĂNG NHẬP & ĐĂNG KÝ PHÍA CLIENT
// (Tương thích 100% với giao diện UniConnect Huế - web/index.html)
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        // Dùng capture: true để kiểm tra dữ liệu TRƯỚC khi script gốc của trang chạy
        form.addEventListener('submit', function (e) {
            let isValid = true;

            // 1. Dọn dẹp thông báo lỗi & viền đỏ cũ
            form.querySelectorAll('.js-error-msg').forEach(el => el.remove());
            form.querySelectorAll('input, select').forEach(el => {
                el.style.borderColor = '';
            });

            // 2. Kiểm tra các ô Input đang hiển thị
            const inputs = form.querySelectorAll('input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"])');
            inputs.forEach(input => {
                if (input.offsetParent === null) return; // Bỏ qua ô thuộc tab đang ẩn

                const val = input.value.trim();
                const type = input.type;
                const labelText = (input.closest('div')?.parentElement?.innerText || input.placeholder || input.id || '').toLowerCase();

                // Kiểm tra rỗng
                if (!val) {
                    showError(input, 'Vui lòng nhập đầy đủ thông tin này.');
                    isValid = false;
                    return;
                }

                // Trường hợp ô "Email sinh viên / Mã sinh viên" (Form Đăng nhập)
                if (labelText.includes('mã sinh viên') && labelText.includes('email')) {
                    const isEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val);
                    const isStudentId = /^[a-zA-Z0-9]{6,15}$/.test(val);
                    if (!isEmail && !isStudentId) {
                        showError(input, 'Vui lòng nhập đúng Email hoặc Mã sinh viên (6–15 ký tự).');
                        isValid = false;
                    }
                    return;
                }

                // Trường hợp ô "Email" thuần túy (Form Đăng ký / Quên mật khẩu)
                if (type === 'email' || (labelText.includes('email') && !labelText.includes('mã sinh viên'))) {
                    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!emailRegex.test(val)) {
                        showError(input, 'Email không đúng định dạng (vd: 22t1020456@husc.edu.vn).');
                        isValid = false;
                    }
                }

                // Kiểm tra độ dài Mật khẩu
                if (type === 'password' && !labelText.includes('xác nhận') && !labelText.includes('nhập lại')) {
                    if (val.length < 6) {
                        showError(input, 'Mật khẩu phải có tối thiểu 6 ký tự.');
                        isValid = false;
                    }
                }
            });

            // 3. Kiểm tra Dropdown "Trường trực thuộc" (nếu đang hiển thị ở Form Đăng ký)
            const selects = form.querySelectorAll('select');
            selects.forEach(select => {
                if (select.offsetParent === null) return;
                if (!select.value || select.selectedIndex === 0) {
                    showError(select, 'Vui lòng chọn Trường / Khoa trực thuộc.');
                    isValid = false;
                }
            });

            // 4. Kiểm tra khớp mật khẩu ở Form Đăng ký
            const visiblePasswords = Array.from(form.querySelectorAll('input[type="password"]')).filter(el => el.offsetParent !== null);
            if (visiblePasswords.length >= 2) {
                if (visiblePasswords[0].value !== visiblePasswords[1].value) {
                    showError(visiblePasswords[1], 'Mật khẩu xác nhận không trùng khớp.');
                    isValid = false;
                }
            }

            // 5. Kiểm tra Checkbox "Đồng ý điều khoản" ở Form Đăng ký
            const checkboxes = form.querySelectorAll('input[type="checkbox"]');
            checkboxes.forEach(cb => {
                if (cb.offsetParent === null) return;
                const parentText = (cb.parentElement?.innerText || '').toLowerCase();
                if (parentText.includes('điều khoản') && !cb.checked) {
                    showError(cb, 'Bạn cần đồng ý với Điều khoản dịch vụ để đăng ký.');
                    isValid = false;
                }
            });

            // 6. Nếu có bất kỳ lỗi nào -> Chặn đứng việc gửi form và không cho script khác chạy tiếp
            if (!isValid) {
                e.preventDefault();
                e.stopImmediatePropagation();
            }
            // Nếu isValid === true: Cho phép script gốc của index.html chạy bình thường!
        }, true);
    });

    function showError(element, message) {
        element.style.borderColor = '#ef4444';
        const errorSpan = document.createElement('p');
        errorSpan.className = 'js-error-msg';
        errorSpan.style.color = '#ef4444';
        errorSpan.style.fontSize = '0.78rem';
        errorSpan.style.marginTop = '4px';
        errorSpan.style.fontWeight = '500';
        errorSpan.textContent = message;

        // Đặt thông báo lỗi ngay bên dưới khung input/select/checkbox
        const container = element.closest('.relative') || element.parentElement;
        container.appendChild(errorSpan);
    }
});
