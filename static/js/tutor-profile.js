// ==========================================================================
// HUEUNI - TUTOR PROFILE & STUDENT CARD UPLOAD PREVIEW / VALIDATION
// ==========================================================================
document.addEventListener('DOMContentLoaded', () => {
  const ALLOWED_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.webp'];
  const MAX_SIZE_BYTES = 2 * 1024 * 1024; // 2 MB

  const fileInput = document.getElementById('student_card_image');
  const uploadForm = document.getElementById('student-card-upload-form');
  const previewImg = document.getElementById('card-preview-img');
  const previewEmpty = document.getElementById('card-preview-empty');
  const fileMeta = document.getElementById('card-file-meta');
  const errorBox = document.getElementById('card-upload-error');
  const submitBtn = document.getElementById('card-upload-submit');

  if (!fileInput || !uploadForm) return;

  let activeObjectUrl = null;
  const initialPreviewSrc = previewImg?.getAttribute('data-initial-src') || '';

  if (previewImg) {
    const showEmptyFallback = () => {
      previewImg.classList.add('hidden');
      previewEmpty?.classList.remove('hidden');
    };
    previewImg.addEventListener('error', showEmptyFallback);
    if (initialPreviewSrc && previewImg.complete && previewImg.naturalWidth === 0) {
      showEmptyFallback();
    }
  }

  function formatBytes(bytes) {
    if (bytes >= 1024 * 1024) {
      return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
    }
    return `${Math.max(1, Math.round(bytes / 1024))} KB`;
  }

  function showError(msg) {
    if (!errorBox) return;
    if (msg) {
      errorBox.textContent = `⚠️ ${msg}`;
      errorBox.classList.remove('hidden');
    } else {
      errorBox.textContent = '';
      errorBox.classList.add('hidden');
    }
  }

  function restoreInitialPreview() {
    if (activeObjectUrl) {
      URL.revokeObjectURL(activeObjectUrl);
      activeObjectUrl = null;
    }
    if (previewImg && initialPreviewSrc) {
      previewImg.src = initialPreviewSrc;
      previewImg.classList.remove('hidden');
      previewEmpty?.classList.add('hidden');
    } else {
      previewImg?.classList.add('hidden');
      previewEmpty?.classList.remove('hidden');
    }
  }

  function validateSelectedFile(file) {
    if (!file) {
      return { ok: false, error: 'Vui lòng chọn tệp ảnh thẻ sinh viên để tải lên.' };
    }
    const name = (file.name || '').toLowerCase();
    const dotIdx = name.lastIndexOf('.');
    const ext = dotIdx >= 0 ? name.slice(dotIdx) : '';

    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      return {
        ok: false,
        error: `Định dạng tệp "${ext || 'không xác định'}" không hợp lệ. Chỉ chấp nhận .jpg, .jpeg, .png, .webp.`,
      };
    }
    if (file.size === 0) {
      return { ok: false, error: 'Tệp tải lên bị rỗng. Vui lòng chọn ảnh hợp lệ.' };
    }
    if (file.size > MAX_SIZE_BYTES) {
      return {
        ok: false,
        error: `Dung lượng ảnh (${formatBytes(file.size)}) vượt quá giới hạn tối đa 2MB.`,
      };
    }
    return { ok: true, error: '' };
  }

  fileInput.addEventListener('change', () => {
    const file = fileInput.files && fileInput.files[0];
    if (!file) {
      showError('');
      if (fileMeta) fileMeta.textContent = '';
      restoreInitialPreview();
      if (submitBtn) submitBtn.disabled = false;
      return;
    }

    const result = validateSelectedFile(file);
    if (!result.ok) {
      showError(result.error);
      if (fileMeta) fileMeta.textContent = `Đã chọn: ${file.name} (${formatBytes(file.size)})`;
      restoreInitialPreview();
      return;
    }

    showError('');
    if (fileMeta) {
      fileMeta.textContent = `Sẵn sàng tải lên: ${file.name} (${formatBytes(file.size)})`;
    }

    if (activeObjectUrl) {
      URL.revokeObjectURL(activeObjectUrl);
    }
    activeObjectUrl = URL.createObjectURL(file);
    if (previewImg) {
      previewImg.src = activeObjectUrl;
      previewImg.classList.remove('hidden');
    }
    previewEmpty?.classList.add('hidden');
  });

  uploadForm.addEventListener('submit', (e) => {
    const file = fileInput.files && fileInput.files[0];
    const result = validateSelectedFile(file);
    if (!result.ok) {
      e.preventDefault();
      showError(result.error);
    }
  });
});
