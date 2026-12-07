tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['Inter', 'system-ui', 'sans-serif'],
            display: ['Plus Jakarta Sans', 'Inter', 'system-ui', 'sans-serif'],
          },
          boxShadow: {
            'card': '0 20px 50px -12px rgba(15, 23, 42, 0.08)',
            'glow': '0 10px 25px -5px rgba(79, 70, 229, 0.35)',
          }
        }
      }
    };

document.addEventListener('DOMContentLoaded', () => {
      if (window.lucide) {
        window.lucide.createIcons();
      }

      // -------------------- TRẠNG THÁI ỨNG DỤNG --------------------
      const authWorkspace = document.getElementById('auth-workspace');
      const initialTab = authWorkspace?.dataset?.initialTab
        || (window.location.hash === '#register' || new URLSearchParams(window.location.search).get('tab') === 'register' ? 'register' : 'login');

      const state = {
        activeTab: initialTab,
        registerRole: document.getElementById('reg-role')?.value || 'TUTOR',
      };

      // -------------------- TRUY XUẤT PHẦN TỬ DOM --------------------
      const authenticatedPreview = document.getElementById('authenticated-preview');

      const tabLogin = document.getElementById('tab-login');
      const tabRegister = document.getElementById('tab-register');
      const tabIndicator = document.getElementById('tab-indicator');
      const panelLogin = document.getElementById('panel-login');
      const panelRegister = document.getElementById('panel-register');

      const fillSampleBtn = document.getElementById('fill-sample-btn');
      const loginForm = document.getElementById('login-form');
      const registerForm = document.getElementById('register-form');

      const roleCards = document.querySelectorAll('.role-card');
      const regCodeLabel = document.getElementById('reg-code-label');
      const regCodeInput = document.getElementById('reg-code');

      const regPasswordInput = document.getElementById('reg-password');
      const strengthLabel = document.getElementById('strength-label');
      const strengthBars = [
        document.getElementById('strength-bar-1'),
        document.getElementById('strength-bar-2'),
        document.getElementById('strength-bar-3'),
      ];

      const forgotModal = document.getElementById('forgot-modal');
      const forgotForm = document.getElementById('forgot-form');
      const termsModal = document.getElementById('terms-modal');

      // -------------------- 1. TỰ ĐỘNG BLUR INPUT KHI BẤM RA VÙNG NỀN TRỐNG --------------------
      document.addEventListener('mousedown', (e) => {
        const activeEl = document.activeElement;
        if (
          activeEl &&
          (activeEl.tagName === 'INPUT' || activeEl.tagName === 'TEXTAREA' || activeEl.tagName === 'SELECT')
        ) {
          // Chỉ giữ focus nếu người dùng bấm trực tiếp vào chính ô input/select, nhãn label hợp lệ hoặc nút ẩn/hiện mật khẩu
          const clickedInteractiveInput = e.target.closest(
            'input, textarea, select, label[for], [data-toggle-password]'
          );
          if (!clickedInteractiveInput) {
            activeEl.blur();
          }
        }
      });

      // Ngăn chặn hành vi kéo chọn văn bản trên các phần tử không phải ô nhập liệu trong khung auth
      authWorkspace?.addEventListener('selectstart', (e) => {
        if (e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
          e.preventDefault();
        }
      });

      // -------------------- 2. HỆ THỐNG THÔNG BÁO TOAST --------------------
      function showToast(title, message, type = 'success') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');

        const styles = {
          success: {
            bg: 'bg-white border-emerald-200',
            iconBg: 'bg-emerald-100 text-emerald-600',
            icon: 'check-circle-2',
          },
          info: {
            bg: 'bg-white border-indigo-200',
            iconBg: 'bg-indigo-100 text-indigo-600',
            icon: 'info',
          },
          error: {
            bg: 'bg-white border-rose-200',
            iconBg: 'bg-rose-100 text-rose-600',
            icon: 'alert-circle',
          }
        };

        const current = styles[type] || styles.info;

        toast.className = `pointer-events-auto flex items-start gap-3 p-4 rounded-2xl border shadow-xl ${current.bg} animate-fade-up transition-all duration-300`;
        toast.innerHTML = `
          <div class="w-8 h-8 rounded-xl ${current.iconBg} flex items-center justify-center shrink-0 mt-0.5">
            <i data-lucide="${current.icon}" class="w-4 h-4"></i>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-bold text-slate-900">${title}</p>
            <p class="text-xs text-slate-500 mt-0.5 leading-relaxed">${message}</p>
          </div>
          <button type="button" class="text-slate-400 hover:text-slate-600 p-1" aria-label="Đóng thông báo">
            <i data-lucide="x" class="w-3.5 h-3.5"></i>
          </button>
        `;

        container.appendChild(toast);
        if (window.lucide) window.lucide.createIcons();

        const removeToast = () => {
          toast.style.opacity = '0';
          toast.style.transform = 'translateY(-8px)';
          setTimeout(() => toast.remove(), 250);
        };

        toast.querySelector('button').addEventListener('click', removeToast);
        setTimeout(removeToast, 4500);
      }

      // -------------------- 3. TIỆN ÍCH HIỂN THỊ / XÓA LỖI VALIDATION --------------------
      function setFieldError(inputId, errorId, message) {
        const input = document.getElementById(inputId);
        const errorEl = document.getElementById(errorId);

        if (message) {
          if (input) {
            input.classList.remove('border-slate-200', 'focus:border-indigo-600');
            input.classList.add('border-rose-500', 'bg-rose-50/30', 'animate-shake');
            setTimeout(() => input.classList.remove('animate-shake'), 350);
          }
          if (errorEl) {
            errorEl.innerHTML = `<i data-lucide="alert-circle" class="w-3.5 h-3.5 shrink-0"></i><span>${message}</span>`;
            errorEl.classList.remove('hidden');
            if (window.lucide) window.lucide.createIcons();
          }
        } else {
          if (input) {
            input.classList.remove('border-rose-500', 'bg-rose-50/30');
            input.classList.add('border-slate-200', 'focus:border-indigo-600');
          }
          if (errorEl) {
            errorEl.textContent = '';
            errorEl.classList.add('hidden');
          }
        }
      }

      const watchedInputs = [
        ['login-identifier', 'error-login-identifier'],
        ['login-password', 'error-login-password'],
        ['reg-fullname', 'error-reg-fullname'],
        ['reg-university', 'error-reg-university'],
        ['reg-code', 'error-reg-code'],
        ['reg-email', 'error-reg-email'],
        ['reg-password', 'error-reg-password'],
        ['reg-confirm-password', 'error-reg-confirm-password'],
        ['reg-terms', 'error-reg-terms'],
        ['forgot-email', 'error-forgot-email'],
      ];

      watchedInputs.forEach(([inputId, errorId]) => {
        const el = document.getElementById(inputId);
        if (!el) return;
        const eventName = el.tagName === 'SELECT' || el.type === 'checkbox' ? 'change' : 'input';
        el.addEventListener(eventName, () => setFieldError(inputId, errorId, ''));
      });

      // -------------------- 4. CHUYỂN TAB & CÔ LẬP TAB ẨN BẰNG DISPLAY:NONE + INERT --------------------
      function switchTab(targetTab) {
        if (document.activeElement && document.activeElement.blur) {
          document.activeElement.blur();
        }
        state.activeTab = targetTab;

        if (targetTab === 'login') {
          tabIndicator.style.transform = 'translateX(0%)';
          tabLogin.setAttribute('aria-selected', 'true');
          tabLogin.classList.replace('text-slate-600', 'text-indigo-700');
          tabLogin.classList.replace('font-semibold', 'font-bold');

          tabRegister.setAttribute('aria-selected', 'false');
          tabRegister.classList.replace('text-indigo-700', 'text-slate-600');
          tabRegister.classList.replace('font-bold', 'font-semibold');

          panelLogin.classList.remove('hidden');
          panelLogin.removeAttribute('inert');

          panelRegister.classList.add('hidden');
          panelRegister.setAttribute('inert', '');
        } else {
          tabIndicator.style.transform = 'translateX(100%)';
          tabRegister.setAttribute('aria-selected', 'true');
          tabRegister.classList.replace('text-slate-600', 'text-indigo-700');
          tabRegister.classList.replace('font-semibold', 'font-bold');

          tabLogin.setAttribute('aria-selected', 'false');
          tabLogin.classList.replace('text-indigo-700', 'text-slate-600');
          tabLogin.classList.replace('font-bold', 'font-semibold');

          panelRegister.classList.remove('hidden');
          panelRegister.removeAttribute('inert');

          panelLogin.classList.add('hidden');
          panelLogin.setAttribute('inert', '');
        }
      }

      tabLogin?.addEventListener('click', () => switchTab('login'));
      tabRegister?.addEventListener('click', () => switchTab('register'));
      if (state.activeTab === 'register') {
        switchTab('register');
      }

      // -------------------- 5. CHUYỂN ĐỔI VAI TRÒ (GIA SƯ / PHỤ HUYNH) --------------------
      const regRoleInput = document.getElementById('reg-role');
      const tutorFields = document.getElementById('tutor-fields');

      function setRegisterRole(role) {
        state.registerRole = role;
        if (regRoleInput) regRoleInput.value = role;

        roleCards.forEach((card) => {
          const isSelected = card.dataset.role === role;
          const iconBox = card.querySelector('div:first-child');
          const subText = card.querySelector('div:last-child div:last-child');

          if (isSelected) {
            card.classList.remove('border-slate-200', 'bg-white', 'text-slate-700');
            card.classList.add('border-indigo-600', 'bg-indigo-50/70', 'text-indigo-900');
            iconBox?.classList.remove('bg-slate-100', 'text-slate-600');
            iconBox?.classList.add('bg-indigo-600', 'text-white');
            subText?.classList.remove('text-slate-500');
            subText?.classList.add('text-indigo-700/80');
          } else {
            card.classList.remove('border-indigo-600', 'bg-indigo-50/70', 'text-indigo-900');
            card.classList.add('border-slate-200', 'bg-white', 'text-slate-700');
            iconBox?.classList.remove('bg-indigo-600', 'text-white');
            iconBox?.classList.add('bg-slate-100', 'text-slate-600');
            subText?.classList.remove('text-indigo-700/80');
            subText?.classList.add('text-slate-500');
          }
        });

        const isTutor = role === 'TUTOR' || role === 'student';
        if (tutorFields) {
          tutorFields.classList.toggle('hidden', !isTutor);
        }
        if (regCodeLabel && regCodeInput) {
          if (isTutor) {
            regCodeLabel.innerHTML = 'Mã sinh viên <span class="text-rose-500">*</span>';
            regCodeInput.placeholder = 'VD: 22T1020891';
          } else {
            regCodeLabel.innerHTML = 'Mã định danh <span class="text-slate-400">(Không bắt buộc)</span>';
            regCodeInput.placeholder = 'Không bắt buộc với Phụ huynh';
          }
        }
        setFieldError('reg-code', 'error-reg-code', '');
      }

      roleCards.forEach((card) => {
        card.addEventListener('click', () => setRegisterRole(card.dataset.role));
      });
      setRegisterRole(state.registerRole);

      // -------------------- 6. ẨN / HIỆN MẬT KHẨU --------------------
      document.querySelectorAll('[data-toggle-password]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const targetId = btn.getAttribute('data-toggle-password');
          const input = document.getElementById(targetId);
          if (!input) return;

          const isPassword = input.type === 'password';
          input.type = isPassword ? 'text' : 'password';
          btn.innerHTML = isPassword
            ? '<i data-lucide="eye-off" class="w-4 h-4 text-indigo-600"></i>'
            : '<i data-lucide="eye" class="w-4 h-4"></i>';
          if (window.lucide) window.lucide.createIcons();
        });
      });

      // -------------------- 7. ĐO ĐỘ MẠNH MẬT KHẨU --------------------
      function evaluatePasswordStrength(password) {
        if (!password) {
          strengthLabel.textContent = 'Chưa nhập';
          strengthLabel.className = 'font-bold text-slate-400';
          strengthBars.forEach((bar) => (bar.className = 'rounded-full bg-slate-200 transition-colors duration-300'));
          return 0;
        }

        let score = 0;
        if (password.length >= 8) score++;
        if (/[A-Z]/.test(password) && /[a-z]/.test(password)) score++;
        if (/[0-9]/.test(password) && /[^A-Za-z0-9]/.test(password)) score++;
        if (score === 0) score = 1;

        strengthBars.forEach((bar) => (bar.className = 'rounded-full bg-slate-200 transition-colors duration-300'));

        if (score === 1) {
          strengthLabel.textContent = 'Yếu';
          strengthLabel.className = 'font-bold text-rose-600';
          strengthBars[0].classList.replace('bg-slate-200', 'bg-rose-500');
        } else if (score === 2) {
          strengthLabel.textContent = 'Trung bình';
          strengthLabel.className = 'font-bold text-amber-600';
          strengthBars[0].classList.replace('bg-slate-200', 'bg-amber-500');
          strengthBars[1].classList.replace('bg-slate-200', 'bg-amber-500');
        } else {
          strengthLabel.textContent = 'Mạnh';
          strengthLabel.className = 'font-bold text-emerald-600';
          strengthBars[0].classList.replace('bg-slate-200', 'bg-emerald-500');
          strengthBars[1].classList.replace('bg-slate-200', 'bg-emerald-500');
          strengthBars[2].classList.replace('bg-slate-200', 'bg-emerald-500');
        }
        return score;
      }

      regPasswordInput.addEventListener('input', (e) => {
        evaluatePasswordStrength(e.target.value);
      });

      // -------------------- 8. ĐIỀN THỬ DỮ LIỆU MẪU --------------------
      fillSampleBtn?.addEventListener('click', () => {
        if (state.activeTab === 'login') {
          document.getElementById('login-identifier').value = 'giasu_dung';
          document.getElementById('login-password').value = 'Password123@';
          setFieldError('login-identifier', 'error-login-identifier', '');
          setFieldError('login-password', 'error-login-password', '');
          showToast('Đã điền dữ liệu Đăng nhập mẫu', 'Nhấn "Đăng nhập hệ thống" để tiếp tục.', 'info');
        } else {
          const isTutor = state.registerRole === 'TUTOR' || state.registerRole === 'student';
          document.getElementById('reg-fullname').value = isTutor ? 'Trần Hoàng Minh Khôi' : 'Chị Nguyễn Thị Mai';
          if (document.getElementById('reg-username')) {
            document.getElementById('reg-username').value = isTutor ? 'giasu_khoi' : 'phuhuynh_mai';
          }
          if (document.getElementById('reg-phone')) {
            document.getElementById('reg-phone').value = '0912345678';
          }
          if (isTutor) {
            const uniSel = document.getElementById('reg-university');
            if (uniSel && uniSel.options.length > 1) uniSel.selectedIndex = 1;
            document.getElementById('reg-code').value = '23T1020891';
            document.getElementById('reg-email').value = '23t1020891@husc.edu.vn';
          } else {
            document.getElementById('reg-email').value = 'phmai@gmail.com';
          }
          document.getElementById('reg-password').value = 'SinhVienHue#2026';
          document.getElementById('reg-confirm-password').value = 'SinhVienHue#2026';
          document.getElementById('reg-terms').checked = true;

          evaluatePasswordStrength('SinhVienHue#2026');
          watchedInputs.forEach(([inId, errId]) => setFieldError(inId, errId, ''));
          showToast('Đã điền dữ liệu Đăng ký mẫu', 'Tất cả thông tin hợp lệ đã sẵn sàng.', 'info');
        }
      });

      // -------------------- 9. HIỂN THỊ THẺ ĐIỆN TỬ SAU XÁC THỰC --------------------
      function showAuthenticatedScreen(userData) {
        if (document.activeElement && document.activeElement.blur) {
          document.activeElement.blur();
        }
        const words = userData.fullname.trim().split(/\s+/);
        const initials = words.length >= 2
          ? (words[0][0] + words[words.length - 1][0]).toUpperCase()
          : userData.fullname.slice(0, 2).toUpperCase();

        document.getElementById('preview-avatar').textContent = initials;
        document.getElementById('preview-fullname').textContent = userData.fullname;
        document.getElementById('preview-email').textContent = userData.email;
        document.getElementById('preview-role-badge').textContent =
          userData.role === 'lecturer' ? 'Giảng viên Đại học Huế' : 'Sinh viên Đại học Huế';
        document.getElementById('preview-code-title').textContent =
          userData.role === 'lecturer' ? 'Mã cán bộ' : 'Mã sinh viên';
        document.getElementById('preview-code').textContent = userData.code;
        document.getElementById('preview-university').textContent = userData.university;
        document.getElementById('preview-method').textContent = userData.method;

        authWorkspace.classList.add('hidden');
        authWorkspace.setAttribute('inert', '');

        authenticatedPreview.classList.remove('hidden');
        authenticatedPreview.removeAttribute('inert');
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }

      function handleLogout() {
        authenticatedPreview.classList.add('hidden');
        authenticatedPreview.setAttribute('inert', '');

        authWorkspace.classList.remove('hidden');
        authWorkspace.removeAttribute('inert');
        showToast('Đã đăng xuất', 'Hẹn gặp lại bạn trên UniConnect — Kết nối Sinh viên Huế!', 'info');
      }

      document.getElementById('logout-btn')?.addEventListener('click', handleLogout);
      document.getElementById('back-to-auth-btn')?.addEventListener('click', handleLogout);

      // -------------------- 10. XỬ LÝ SUBMIT FORM ĐĂNG NHẬP --------------------
      loginForm?.addEventListener('submit', (e) => {
        const identifier = document.getElementById('login-identifier').value.trim();
        const password = document.getElementById('login-password').value;

        let isValid = true;

        if (!identifier) {
          setFieldError('login-identifier', 'error-login-identifier', 'Vui lòng nhập tên đăng nhập, Email hoặc Mã sinh viên.');
          isValid = false;
        } else if (identifier.length < 3) {
          setFieldError('login-identifier', 'error-login-identifier', 'Thông tin đăng nhập phải có ít nhất 3 ký tự.');
          isValid = false;
        }

        if (!password) {
          setFieldError('login-password', 'error-login-password', 'Vui lòng nhập mật khẩu.');
          isValid = false;
        } else if (password.length < 6) {
          setFieldError('login-password', 'error-login-password', 'Mật khẩu phải có tối thiểu 6 ký tự.');
          isValid = false;
        }

        if (!isValid) {
          e.preventDefault();
          return;
        }

        // Nếu form có action POST về Flask server thì gửi trực tiếp lên server
        if (loginForm.getAttribute('action')) {
          return;
        }

        e.preventDefault();

        const submitBtn = document.getElementById('login-submit-btn');
        const originalHTML = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = `
          <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
          </svg>
          <span>Đang xác thực...</span>
        `;

        setTimeout(() => {
          submitBtn.disabled = false;
          submitBtn.innerHTML = originalHTML;
          if (window.lucide) window.lucide.createIcons();

          const isEmail = identifier.includes('@');
          const isLecturer = identifier.toUpperCase().startsWith('CB');

          showToast('Đăng nhập thành công!', 'Chào mừng bạn đến với cổng UniConnect Huế.', 'success');
          showAuthenticatedScreen({
            fullname: isLecturer ? 'ThS. Phạm Quốc Bảo' : 'Nguyễn Văn An',
            email: isEmail ? identifier : `${identifier.toLowerCase()}@husc.edu.vn`,
            code: isEmail ? '22T1020456' : identifier.toUpperCase(),
            university: 'ĐH Khoa học - ĐHH (HUSC)',
            role: isLecturer ? 'lecturer' : 'student',
            method: 'Tài khoản UniConnect Huế'
          });
        }, 750);
      });

      // -------------------- 11. XỬ LÝ ĐĂNG NHẬP NHANH SSO --------------------
      document.querySelectorAll('[data-sso]').forEach((btn) => {
        btn.addEventListener('click', () => {
          const provider = btn.getAttribute('data-sso');
          showToast(`Đang kết nối ${provider}...`, 'Xác thực một chạm qua hệ thống định danh Đại học Huế.', 'info');

          setTimeout(() => {
            showToast('Đăng nhập SSO thành công!', `Đã liên kết tài khoản qua ${provider}.`, 'success');
            showAuthenticatedScreen({
              fullname: 'Lê Nguyễn Bảo Trâm',
              email: 'tram.lnb@hce.edu.vn',
              code: '22K4030312',
              university: 'ĐH Kinh tế - ĐHH (HCE)',
              role: 'student',
              method: `Đăng nhập nhanh qua ${provider}`
            });
          }, 650);
        });
      });

      // -------------------- 12. XỬ LÝ SUBMIT FORM ĐĂNG KÝ --------------------
      registerForm?.addEventListener('submit', (e) => {
        const fullname = document.getElementById('reg-fullname').value.trim();
        const university = document.getElementById('reg-university')?.value || '';
        const code = document.getElementById('reg-code')?.value.trim() || '';
        const email = document.getElementById('reg-email').value.trim();
        const password = document.getElementById('reg-password').value;
        const confirmPassword = document.getElementById('reg-confirm-password').value;
        const termsAccepted = document.getElementById('reg-terms').checked;
        const isTutor = state.registerRole === 'TUTOR' || state.registerRole === 'student';

        let isValid = true;
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!fullname || fullname.length < 3) {
          setFieldError('reg-fullname', 'error-reg-fullname', 'Vui lòng nhập họ và tên đầy đủ (tối thiểu 3 ký tự).');
          isValid = false;
        }

        if (isTutor && !university) {
          setFieldError('reg-university', 'error-reg-university', 'Vui lòng chọn Trường / Khoa trực thuộc.');
          isValid = false;
        }

        if (isTutor && (!code || code.length < 5)) {
          setFieldError('reg-code', 'error-reg-code', 'Vui lòng nhập Mã sinh viên hợp lệ (tối thiểu 5 ký tự).');
          isValid = false;
        }

        if (!email || !emailRegex.test(email)) {
          setFieldError('reg-email', 'error-reg-email', 'Vui lòng nhập địa chỉ Email hợp lệ.');
          isValid = false;
        }

        if (!password || password.length < 6) {
          setFieldError('reg-password', 'error-reg-password', 'Mật khẩu phải có tối thiểu 6 ký tự.');
          isValid = false;
        }

        if (!confirmPassword) {
          setFieldError('reg-confirm-password', 'error-reg-confirm-password', 'Vui lòng nhập lại mật khẩu xác nhận.');
          isValid = false;
        } else if (password !== confirmPassword) {
          setFieldError('reg-confirm-password', 'error-reg-confirm-password', 'Mật khẩu xác nhận không trùng khớp.');
          isValid = false;
        }

        if (!termsAccepted) {
          setFieldError('reg-terms', 'error-reg-terms', 'Bạn cần đồng ý với Điều khoản dịch vụ để hoàn tất đăng ký.');
          isValid = false;
        }

        if (!isValid) {
          e.preventDefault();
          showToast('Vui lòng kiểm tra lại', 'Một số thông tin đăng ký chưa hợp lệ.', 'error');
          return;
        }

        // Nếu form có action POST về Flask server thì gửi trực tiếp lên server
        if (registerForm.getAttribute('action')) {
          return;
        }

        e.preventDefault();

        const submitBtn = document.getElementById('register-submit-btn');
        const originalHTML = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = `
          <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
          </svg>
          <span>Đang tạo tài khoản...</span>
        `;

        setTimeout(() => {
          submitBtn.disabled = false;
          submitBtn.innerHTML = originalHTML;
          if (window.lucide) window.lucide.createIcons();

          showToast('Đăng ký thành công!', `Chào mừng ${fullname} gia nhập UniConnect Huế.`, 'success');
          showAuthenticatedScreen({
            fullname,
            email,
            code: code.toUpperCase(),
            university,
            role: state.registerRole,
            method: 'Đăng ký mới trên UniConnect Huế'
          });
        }, 800);
      });

      // -------------------- 13. CÔ LẬP NỀN KHI MỞ MODAL (INERT + POINTER-EVENTS-NONE) --------------------
      function setBackgroundLocked(locked) {
        if (locked) {
          authWorkspace?.setAttribute('inert', '');
          authWorkspace?.classList.add('pointer-events-none');
          authenticatedPreview?.setAttribute('inert', '');
          authenticatedPreview?.classList.add('pointer-events-none');
        } else {
          if (authWorkspace && !authWorkspace.classList.contains('hidden')) {
            authWorkspace.removeAttribute('inert');
            authWorkspace.classList.remove('pointer-events-none');
          }
          if (authenticatedPreview && !authenticatedPreview.classList.contains('hidden')) {
            authenticatedPreview.removeAttribute('inert');
            authenticatedPreview.classList.remove('pointer-events-none');
          }
        }
      }

      function toggleForgotModal(show) {
        if (show) {
          if (document.activeElement && document.activeElement.blur) {
            document.activeElement.blur();
          }
          setBackgroundLocked(true);
          forgotModal.classList.remove('hidden');
          forgotModal.removeAttribute('inert');
          setTimeout(() => document.getElementById('forgot-email').focus(), 50);
        } else {
          forgotModal.classList.add('hidden');
          forgotModal.setAttribute('inert', '');
          setFieldError('forgot-email', 'error-forgot-email', '');
          setBackgroundLocked(false);
        }
      }

      function toggleTermsModal(show) {
        if (show) {
          if (document.activeElement && document.activeElement.blur) {
            document.activeElement.blur();
          }
          setBackgroundLocked(true);
          termsModal.classList.remove('hidden');
          termsModal.removeAttribute('inert');
        } else {
          termsModal.classList.add('hidden');
          termsModal.setAttribute('inert', '');
          setBackgroundLocked(false);
        }
      }

      document.getElementById('open-forgot-modal').addEventListener('click', () => toggleForgotModal(true));
      document.getElementById('close-forgot-modal').addEventListener('click', () => toggleForgotModal(false));
      document.getElementById('cancel-forgot-btn').addEventListener('click', () => toggleForgotModal(false));

      // Bấm ra vùng tối bên ngoài modal chỉ đóng modal, tuyệt đối không chạm nền dưới
      forgotModal.addEventListener('mousedown', (e) => {
        if (e.target === forgotModal) {
          e.preventDefault();
          e.stopPropagation();
          toggleForgotModal(false);
        }
      });

      forgotForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const email = document.getElementById('forgot-email').value.trim();
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        if (!email || !emailRegex.test(email)) {
          setFieldError('forgot-email', 'error-forgot-email', 'Vui lòng nhập địa chỉ Email hợp lệ.');
          return;
        }

        toggleForgotModal(false);
        document.getElementById('forgot-email').value = '';
        showToast(
          'Đã gửi liên kết khôi phục!',
          `Hướng dẫn đặt lại mật khẩu đã được gửi tới ${email}.`,
          'success'
        );
      });

      document.getElementById('open-terms-modal').addEventListener('click', () => toggleTermsModal(true));
      document.getElementById('close-terms-modal').addEventListener('click', () => toggleTermsModal(false));
      document.getElementById('accept-terms-btn').addEventListener('click', () => {
        document.getElementById('reg-terms').checked = true;
        setFieldError('reg-terms', 'error-reg-terms', '');
        toggleTermsModal(false);
      });

      termsModal.addEventListener('mousedown', (e) => {
        if (e.target === termsModal) {
          e.preventDefault();
          e.stopPropagation();
          toggleTermsModal(false);
        }
      });

      document.getElementById('footer-help-btn').addEventListener('click', () => {
        showToast(
          'Hỗ trợ Sinh viên Huế',
          'Liên hệ Ban Công tác Sinh viên ĐHH hoặc email hotro@uniconnect-hue.edu.vn.',
          'info'
        );
      });

      // Đóng modal bằng phím Escape
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
          if (!forgotModal.classList.contains('hidden')) toggleForgotModal(false);
          if (!termsModal.classList.contains('hidden')) toggleTermsModal(false);
        }
      });
    });
