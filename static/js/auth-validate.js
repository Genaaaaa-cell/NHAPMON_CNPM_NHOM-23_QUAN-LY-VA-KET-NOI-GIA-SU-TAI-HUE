// ==========================================================================
// SCRUM-65/66: UNIFIED AUTH UI & VALIDATION (HUEUNI - LOGIN & REGISTER)
// Hop nhat luong tuong tac (mat khau, tab, vai tro, modal) & validate 1 dong loi
// ==========================================================================
document.addEventListener('DOMContentLoaded', () => {
  if (window.__HUEUNI_AUTH_INIT__) return;
  window.__HUEUNI_AUTH_INIT__ = true;

  const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  const PHONE_REGEX = /^(0|\+84)[35789]\d{8}$/;
  const USERNAME_REGEX = /^[a-zA-Z0-9._-]{3,30}$/;

  const authWorkspace = document.getElementById('auth-workspace');
  const tabLogin = document.getElementById('tab-login');
  const tabRegister = document.getElementById('tab-register');
  const tabIndicator = document.getElementById('tab-indicator');
  const panelLogin = document.getElementById('panel-login');
  const panelRegister = document.getElementById('panel-register');
  const loginForm = document.getElementById('login-form');
  const registerForm = document.getElementById('register-form');
  const forgotForm = document.getElementById('forgot-form');
  const forgotModal = document.getElementById('forgot-modal');
  const termsModal = document.getElementById('terms-modal');
  const fillSampleBtn = document.getElementById('fill-sample-btn');
  const demoAccountButtons = document.getElementById('demo-account-buttons');
  const regRoleInput = document.getElementById('reg-role');
  const tutorFields = document.getElementById('tutor-fields');
  const regUniversity = document.getElementById('reg-university');
  const regCodeLabel = document.getElementById('reg-code-label');
  const regCodeInput = document.getElementById('reg-code');
  const regPasswordInput = document.getElementById('reg-password');
  const regConfirmInput = document.getElementById('reg-confirm-password');
  const strengthLabel = document.getElementById('strength-label');
  const strengthBars = [
    document.getElementById('strength-bar-1'),
    document.getElementById('strength-bar-2'),
    document.getElementById('strength-bar-3'),
  ];
  const roleCards = document.querySelectorAll('.role-card[data-role]');

  const initialTab =
    authWorkspace?.dataset?.initialTab ||
    (window.location.hash === '#register' || new URLSearchParams(window.location.search).get('tab') === 'register'
      ? 'register'
      : 'login');

  const state = {
    activeTab: initialTab === 'register' ? 'register' : 'login',
    registerRole: (regRoleInput?.value || 'TUTOR').toUpperCase(),
  };

  function refreshIcons() {
    if (window.lucide && typeof window.lucide.createIcons === 'function') {
      window.lucide.createIcons();
    }
  }
  refreshIcons();

  // -------------------- 1. THONG BAO TOAST NHE --------------------
  function showToast(title, message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const palette = {
      success: { bg: 'bg-white border-emerald-200', iconBg: 'bg-emerald-100 text-emerald-600', icon: 'check-circle-2' },
      error: { bg: 'bg-white border-rose-200', iconBg: 'bg-rose-100 text-rose-600', icon: 'alert-circle' },
      info: { bg: 'bg-white border-indigo-200', iconBg: 'bg-indigo-100 text-indigo-600', icon: 'info' },
    }[type] || { bg: 'bg-white border-indigo-200', iconBg: 'bg-indigo-100 text-indigo-600', icon: 'info' };

    const toast = document.createElement('div');
    toast.className = `pointer-events-auto flex items-start gap-3 p-4 rounded-2xl border shadow-xl ${palette.bg} animate-fade-up transition-all duration-300`;

    const iconWrap = document.createElement('div');
    iconWrap.className = `w-8 h-8 rounded-xl ${palette.iconBg} flex items-center justify-center shrink-0 mt-0.5`;
    iconWrap.innerHTML = `<i data-lucide="${palette.icon}" class="w-4 h-4"></i>`;

    const body = document.createElement('div');
    body.className = 'flex-1 min-w-0';
    const titleEl = document.createElement('p');
    titleEl.className = 'text-sm font-bold text-slate-900';
    titleEl.textContent = title;
    const msgEl = document.createElement('p');
    msgEl.className = 'text-xs text-slate-500 mt-0.5 leading-relaxed';
    msgEl.textContent = message;
    body.append(titleEl, msgEl);

    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'text-slate-400 hover:text-slate-600 p-1';
    closeBtn.setAttribute('aria-label', 'Đóng thông báo');
    closeBtn.innerHTML = '<i data-lucide="x" class="w-3.5 h-3.5"></i>';

    toast.append(iconWrap, body, closeBtn);
    container.appendChild(toast);
    refreshIcons(toast);

    const removeToast = () => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(-8px)';
      setTimeout(() => toast.remove(), 250);
    };
    closeBtn.addEventListener('click', removeToast);
    setTimeout(removeToast, 4000);
  }

  // -------------------- 2. HIEN THI / XOA 1 DONG LOI DUY NHAT --------------------
  function getErrorElement(input) {
    if (!input) return null;
    if (input.id) {
      const dedicated = document.getElementById(`error-${input.id}`);
      if (dedicated) return dedicated;
    }
    const wrapper = input.closest('.relative')?.parentElement || input.parentElement;
    return wrapper?.querySelector('.auth-error-msg') || null;
  }

  function setFieldError(input, message) {
    if (!input) return;
    const wrapper = input.closest('.relative')?.parentElement || input.parentElement;
    wrapper?.querySelectorAll('.js-error-msg').forEach((el) => el.remove());

    const errorEl = getErrorElement(input);
    if (message) {
      input.classList.remove('border-slate-200', 'focus:border-indigo-600');
      input.classList.add('border-rose-500', 'bg-rose-50/30', 'is-invalid');
      input.setAttribute('aria-invalid', 'true');

      if (errorEl) {
        errorEl.innerHTML = '';
        const icon = document.createElement('i');
        icon.setAttribute('data-lucide', 'alert-circle');
        icon.className = 'w-3.5 h-3.5 shrink-0';
        const span = document.createElement('span');
        span.textContent = message;
        errorEl.append(icon, span);
        errorEl.classList.remove('hidden');
        refreshIcons(errorEl);
      }
    } else {
      input.classList.remove('border-rose-500', 'bg-rose-50/30', 'is-invalid', 'animate-shake');
      input.classList.add('border-slate-200', 'focus:border-indigo-600');
      input.removeAttribute('aria-invalid');
      if (errorEl) {
        errorEl.textContent = '';
        errorEl.classList.add('hidden');
      }
    }
  }

  function clearFormErrors(form) {
    if (!form) return;
    form.querySelectorAll('input, select, textarea').forEach((el) => setFieldError(el, ''));
  }

  // -------------------- 3. AN / HIEN MAT KHAU (CHI GAN 1 LAN DUY NHAT) --------------------
  document.querySelectorAll('[data-toggle-password]').forEach((btn) => {
    if (btn.dataset.toggleBound === 'true') return;
    btn.dataset.toggleBound = 'true';

    btn.addEventListener('mousedown', (e) => {
      e.preventDefault();
    });

    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('data-toggle-password');
      const input = document.getElementById(targetId);
      if (!input) return;

      const showText = input.type === 'password';
      input.type = showText ? 'text' : 'password';
      btn.setAttribute('aria-pressed', String(showText));
      btn.setAttribute('aria-label', showText ? 'Ẩn mật khẩu' : 'Hiện mật khẩu');
      btn.innerHTML = showText
        ? '<i data-lucide="eye-off" class="w-4 h-4 text-indigo-600"></i>'
        : '<i data-lucide="eye" class="w-4 h-4"></i>';
      refreshIcons(btn);
    });
  });

  // -------------------- 4. CHUYEN TAB DANG NHAP / DANG KY --------------------
  function switchTab(targetTab) {
    const isLogin = targetTab !== 'register';
    state.activeTab = isLogin ? 'login' : 'register';
    demoAccountButtons?.classList.toggle('hidden', !isLogin);
    fillSampleBtn?.classList.toggle('hidden', isLogin);

    if (document.activeElement && typeof document.activeElement.blur === 'function') {
      document.activeElement.blur();
    }

    if (tabIndicator) {
      tabIndicator.style.transform = isLogin ? 'translateX(0%)' : 'translateX(100%)';
    }

    if (tabLogin && tabRegister) {
      tabLogin.setAttribute('aria-selected', String(isLogin));
      tabLogin.classList.toggle('text-indigo-700', isLogin);
      tabLogin.classList.toggle('font-bold', isLogin);
      tabLogin.classList.toggle('text-slate-600', !isLogin);
      tabLogin.classList.toggle('font-semibold', !isLogin);

      tabRegister.setAttribute('aria-selected', String(!isLogin));
      tabRegister.classList.toggle('text-indigo-700', !isLogin);
      tabRegister.classList.toggle('font-bold', !isLogin);
      tabRegister.classList.toggle('text-slate-600', isLogin);
      tabRegister.classList.toggle('font-semibold', isLogin);
    }

    if (panelLogin && panelRegister) {
      panelLogin.classList.toggle('hidden', !isLogin);
      panelRegister.classList.toggle('hidden', isLogin);
      if (isLogin) {
        panelLogin.removeAttribute('inert');
        panelRegister.setAttribute('inert', '');
      } else {
        panelRegister.removeAttribute('inert');
        panelLogin.setAttribute('inert', '');
      }
    }
  }

  tabLogin?.addEventListener('click', () => switchTab('login'));
  tabRegister?.addEventListener('click', () => switchTab('register'));
  switchTab(state.activeTab);

  // -------------------- 5. CHON VAI TRO GIA SU / PHU HUYNH --------------------
  function setRegisterRole(role) {
    let normalized = (role || 'TUTOR').toUpperCase();
    if (normalized === 'PARENTS') normalized = 'PARENT';
    state.registerRole = normalized;
    if (regRoleInput) regRoleInput.value = normalized;

    roleCards.forEach((card) => {
      const selected = (card.dataset.role || '').toUpperCase() === normalized;
      const iconBox = card.querySelector('div:first-child');
      const subText = card.querySelector('div:last-child div:last-child');

      card.setAttribute('aria-pressed', String(selected));
      card.classList.toggle('border-indigo-600', selected);
      card.classList.toggle('bg-indigo-50/70', selected);
      card.classList.toggle('text-indigo-900', selected);
      card.classList.toggle('border-slate-200', !selected);
      card.classList.toggle('bg-white', !selected);
      card.classList.toggle('text-slate-700', !selected);

      iconBox?.classList.toggle('bg-indigo-600', selected);
      iconBox?.classList.toggle('text-white', selected);
      iconBox?.classList.toggle('bg-slate-100', !selected);
      iconBox?.classList.toggle('text-slate-600', !selected);

      subText?.classList.toggle('text-indigo-700/80', selected);
      subText?.classList.toggle('text-slate-500', !selected);
    });

    const isTutor = normalized === 'TUTOR';
    if (tutorFields) {
      tutorFields.classList.toggle('hidden', !isTutor);
    }
    if (regUniversity) {
      regUniversity.required = isTutor;
      if (!isTutor) setFieldError(regUniversity, '');
    }
    if (regCodeInput) {
      regCodeInput.required = isTutor;
      if (!isTutor) setFieldError(regCodeInput, '');
    }
    if (regCodeLabel) {
      regCodeLabel.innerHTML = isTutor
        ? 'Mã sinh viên <span class="text-rose-500">*</span>'
        : 'Mã định danh <span class="text-slate-400">(Không bắt buộc)</span>';
    }
  }

  roleCards.forEach((card) => {
    card.addEventListener('click', () => setRegisterRole(card.dataset.role));
  });
  setRegisterRole(state.registerRole);

  // -------------------- 6. DO DO MANH MAT KHAU --------------------
  function evaluatePasswordStrength(password) {
    if (!strengthLabel || strengthBars.some((b) => !b)) return;
    strengthBars.forEach((bar) => {
      bar.className = 'rounded-full bg-slate-200 transition-colors duration-300';
    });

    if (!password) {
      strengthLabel.textContent = 'Chưa nhập';
      strengthLabel.className = 'font-bold text-slate-400';
      return;
    }

    let score = 0;
    if (password.length >= 6) score++;
    if (/[A-Z]/.test(password) && /[a-z]/.test(password)) score++;
    if (/[0-9]/.test(password) && (password.length >= 8 || /[^A-Za-z0-9]/.test(password))) score++;
    if (score === 0) score = 1;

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
      strengthBars.forEach((bar) => bar.classList.replace('bg-slate-200', 'bg-emerald-500'));
    }
  }

  regPasswordInput?.addEventListener('input', (e) => {
    evaluatePasswordStrength(e.target.value);
    if (regConfirmInput && regConfirmInput.value) {
      validateField(regConfirmInput);
    }
  });

  // -------------------- 7. LUONG VALIDATE HOP NHAT --------------------
  function isVisible(el) {
    return Boolean(el && !el.disabled && !el.closest('.hidden') && !el.closest('[inert]'));
  }

  function getValidationMessage(input) {
    if (!isVisible(input)) return '';
    const id = input.id || '';
    const val = (input.value || '').trim();

    if (input.type === 'checkbox') {
      if (id === 'reg-terms' && !input.checked) {
        return 'Bạn cần đồng ý với Điều khoản & Bảo mật để đăng ký.';
      }
      return '';
    }

    if (input.tagName === 'SELECT') {
      if (input.required && !val) {
        return 'Vui lòng chọn Trường / Khoa trực thuộc ĐH Huế.';
      }
      return '';
    }

    switch (id) {
      case 'login-identifier': {
        if (!val) return 'Vui lòng nhập tên đăng nhập, Email hoặc Mã sinh viên.';
        const cleanPhone = val.replace(/\s+/g, '');
        if (!EMAIL_REGEX.test(val) && !PHONE_REGEX.test(cleanPhone) && !USERNAME_REGEX.test(val)) {
          return 'Vui lòng nhập đúng tên đăng nhập, Email, SĐT hoặc Mã SV (tối thiểu 3 ký tự).';
        }
        return '';
      }
      case 'login-password':
        if (!val) return 'Vui lòng nhập mật khẩu.';
        if (input.value.length < 6) return 'Mật khẩu phải có tối thiểu 6 ký tự.';
        return '';

      case 'reg-fullname':
        if (!val) return 'Vui lòng nhập họ và tên.';
        if (val.length < 3) return 'Họ và tên phải có tối thiểu 3 ký tự.';
        return '';

      case 'reg-username':
        if (!val) return 'Vui lòng nhập tên đăng nhập.';
        if (!USERNAME_REGEX.test(val)) return 'Tên đăng nhập gồm 3–30 ký tự (chữ, số, ., _, -).';
        return '';

      case 'reg-email':
      case 'forgot-email':
        if (!val) return 'Vui lòng nhập địa chỉ Email.';
        if (!EMAIL_REGEX.test(val)) return 'Email không đúng định dạng (VD: an@husc.edu.vn).';
        return '';

      case 'reg-phone': {
        if (!val) return 'Vui lòng nhập số điện thoại.';
        if (!PHONE_REGEX.test(val.replace(/\s+/g, ''))) {
          return 'Số điện thoại không hợp lệ (VD: 0912345678).';
        }
        return '';
      }
      case 'reg-code':
        if (state.registerRole === 'TUTOR') {
          if (!val) return 'Vui lòng nhập Mã sinh viên.';
          if (val.length < 5) return 'Mã sinh viên phải có tối thiểu 5 ký tự.';
        }
        return '';

      case 'reg-password':
        if (!input.value) return 'Vui lòng nhập mật khẩu.';
        if (input.value.length < 6) return 'Mật khẩu phải có tối thiểu 6 ký tự.';
        if (!/[a-zA-Z]/.test(input.value) || !/\d/.test(input.value)) {
          return 'Mật khẩu cần có ít nhất 1 chữ cái và 1 chữ số.';
        }
        return '';

      case 'reg-confirm-password':
        if (!input.value) return 'Vui lòng nhập lại mật khẩu xác nhận.';
        if (regPasswordInput && input.value !== regPasswordInput.value) {
          return 'Mật khẩu xác nhận không trùng khớp.';
        }
        return '';

      default:
        if (input.required && !val) return 'Vui lòng nhập đầy đủ thông tin này.';
        return '';
    }
  }

  function validateField(input) {
    const msg = getValidationMessage(input);
    setFieldError(input, msg);
    return !msg;
  }

  function validateForm(form) {
    if (!form) return true;
    const fields = form.querySelectorAll('input:not([type="hidden"]):not([type="file"]), select');
    let firstInvalid = null;
    let isValid = true;

    fields.forEach((field) => {
      if (field.id === 'remember-me') return;
      if (!validateField(field)) {
        isValid = false;
        if (!firstInvalid) firstInvalid = field;
      }
    });

    if (firstInvalid) firstInvalid.focus();
    return isValid;
  }

  function bindFormValidation(form, onValidWithoutAction) {
    if (!form) return;
    const fields = form.querySelectorAll('input:not([type="hidden"]):not([type="file"]), select');

    fields.forEach((field) => {
      if (field.id === 'remember-me') return;
      const isChoice = field.tagName === 'SELECT' || field.type === 'checkbox';

      if (isChoice) {
        field.addEventListener('change', () => validateField(field));
      } else {
        field.addEventListener('blur', () => {
          field.dataset.touched = 'true';
          validateField(field);
        });
        field.addEventListener('input', () => {
          if (field.dataset.touched === 'true' || field.classList.contains('is-invalid')) {
            validateField(field);
          }
        });
      }
    });

    form.addEventListener('submit', (e) => {
      fields.forEach((field) => {
        field.dataset.touched = 'true';
      });
      if (!validateForm(form)) {
        e.preventDefault();
        showToast('Vui lòng kiểm tra lại', 'Một số thông tin chưa hợp lệ.', 'error');
        return;
      }
      if (onValidWithoutAction) {
        onValidWithoutAction(e);
      }
    });
  }

  bindFormValidation(loginForm);
  bindFormValidation(registerForm);
  bindFormValidation(forgotForm, (e) => {
    if (forgotForm?.getAttribute('action')) return;
    e.preventDefault();
    const email = document.getElementById('forgot-email')?.value.trim() || '';
    toggleModal(forgotModal, false);
    if (forgotForm) forgotForm.reset();
    showToast('Đã gửi yêu cầu khôi phục!', `Hướng dẫn đặt lại mật khẩu đã được gửi tới ${email}.`, 'success');
  });

  // -------------------- 8. HIEN THI LOI TRA VE TU SERVER --------------------
  const serverErrorBox = document.querySelector('[data-server-errors]');
  if (serverErrorBox) {
    try {
      const errors = JSON.parse(serverErrorBox.getAttribute('data-server-errors') || '{}');
      const activeForm = state.activeTab === 'register' ? registerForm : loginForm;
      Object.entries(errors).forEach(([fieldName, msg]) => {
        const field =
          activeForm?.querySelector(`[name="${fieldName}"], #${fieldName}`) ||
          document.querySelector(`[name="${fieldName}"], #${fieldName}`);
        if (field && msg) {
          field.dataset.touched = 'true';
          setFieldError(field, msg);
        }
      });
    } catch (_) {}
  }
  // -------------------- 9. DIEN DU LIEU MAU & MODAL --------------------
  const demoAccounts = {
    admin: 'admin',
    giasu: 'giasu',
    phuhuynh: 'phuhuynh',
  };

  demoAccountButtons?.querySelectorAll('[data-demo-account]').forEach((button) => {
    button.addEventListener('click', () => {
      const account = demoAccounts[button.dataset.demoAccount];
      if (!account) return;

      const idInput = document.getElementById('login-identifier');
      const pwInput = document.getElementById('login-password');

      if (!idInput || !pwInput) return;

      idInput.value = account;
      pwInput.value = 'Password123@';

      clearFormErrors(loginForm);
      showToast('Đã điền tài khoản mẫu', `Tài khoản: ${account}`, 'info');
    });
  });

  fillSampleBtn?.addEventListener('click', () => {
    if (state.activeTab !== 'register') return;

    const isTutor = state.registerRole === 'TUTOR';
    const setVal = (id, val) => {
      const el = document.getElementById(id);
      if (el) el.value = val;
    };

    setVal('reg-fullname', isTutor ? 'Trần Hoàng Minh Khôi' : 'Chị Nguyễn Thị Mai');
    setVal('reg-username', isTutor ? 'giasu_khoi' : 'phuhuynh_mai');
    setVal('reg-phone', '0912345678');
    setVal('reg-email', isTutor ? '23t1020891@husc.edu.vn' : 'phmai@gmail.com');

    if (isTutor) {
      if (regUniversity && regUniversity.options.length > 1) regUniversity.selectedIndex = 1;
      setVal('reg-code', '23T1020891');
    }

    setVal('reg-password', 'SinhVienHue#2026');
    setVal('reg-confirm-password', 'SinhVienHue#2026');

    const termsCb = document.getElementById('reg-terms');
    if (termsCb) termsCb.checked = true;

    evaluatePasswordStrength('SinhVienHue#2026');
    clearFormErrors(registerForm);
    showToast('Đã điền dữ liệu Đăng ký mẫu', 'Tất cả thông tin hợp lệ đã sẵn sàng.', 'info');
  });

  function setBackgroundLocked(locked) {
    if (!authWorkspace) return;
    if (locked) {
      authWorkspace.setAttribute('inert', '');
      authWorkspace.classList.add('pointer-events-none');
    } else {
      authWorkspace.removeAttribute('inert');
      authWorkspace.classList.remove('pointer-events-none');
    }
  }

  function toggleModal(modal, show) {
    if (!modal) return;
    if (show) {
      if (document.activeElement && typeof document.activeElement.blur === 'function') {
        document.activeElement.blur();
      }
      setBackgroundLocked(true);
      modal.classList.remove('hidden');
      modal.removeAttribute('inert');
      const firstInput = modal.querySelector('input');
      if (firstInput) setTimeout(() => firstInput.focus(), 50);
    } else {
      modal.classList.add('hidden');
      modal.setAttribute('inert', '');
      clearFormErrors(modal.querySelector('form'));
      setBackgroundLocked(false);
    }
  }

  document.getElementById('open-forgot-modal')?.addEventListener('click', () => toggleModal(forgotModal, true));
  document.getElementById('close-forgot-modal')?.addEventListener('click', () => toggleModal(forgotModal, false));
  document.getElementById('cancel-forgot-btn')?.addEventListener('click', () => toggleModal(forgotModal, false));
  forgotModal?.addEventListener('mousedown', (e) => {
    if (e.target === forgotModal) toggleModal(forgotModal, false);
  });

  document.getElementById('open-terms-modal')?.addEventListener('click', () => toggleModal(termsModal, true));
  document.getElementById('close-terms-modal')?.addEventListener('click', () => toggleModal(termsModal, false));
  document.getElementById('accept-terms-btn')?.addEventListener('click', () => {
    const termsCb = document.getElementById('reg-terms');
    if (termsCb) {
      termsCb.checked = true;
      setFieldError(termsCb, '');
    }
    toggleModal(termsModal, false);
  });
  termsModal?.addEventListener('mousedown', (e) => {
    if (e.target === termsModal) toggleModal(termsModal, false);
  });

  document.getElementById('footer-help-btn')?.addEventListener('click', () => {
    const brand = window.HUEUNI_BRAND || { name: 'HueUni', supportEmail: 'hotro@hueuni-tutor.vn', hotline: '0234 3888 999' };
    showToast(`Hỗ trợ ${brand.name}`, `Liên hệ email ${brand.supportEmail} hoặc hotline ${brand.hotline}.`, 'info');
  });

  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    if (forgotModal && !forgotModal.classList.contains('hidden')) toggleModal(forgotModal, false);
    if (termsModal && !termsModal.classList.contains('hidden')) toggleModal(termsModal, false);
  });
});
