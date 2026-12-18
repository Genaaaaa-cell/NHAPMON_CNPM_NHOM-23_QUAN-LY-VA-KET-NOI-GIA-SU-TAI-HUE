// ==========================================================================
// HUEUNI - ADMIN DASHBOARD (STUDENT CARD LIGHTBOX PREVIEW)
// ==========================================================================
document.addEventListener('DOMContentLoaded', () => {
  const modal = document.getElementById('card-lightbox-modal');
  const modalImg = document.getElementById('card-lightbox-img');
  const modalError = document.getElementById('card-lightbox-error');
  const modalTitle = document.getElementById('lightbox-title');
  const modalMeta = document.getElementById('lightbox-meta');
  const closeBtn = document.getElementById('card-lightbox-close');

  // Xử lý fallback cho ảnh thumbnail bị thiếu file trên đĩa (vd dữ liệu seed)
  document.querySelectorAll('[data-thumb-img]').forEach((img) => {
    const showFallback = () => {
      img.classList.add('hidden');
      const fallback = img.parentElement?.querySelector('[data-thumb-fallback]');
      if (fallback) fallback.classList.remove('hidden');
    };
    img.addEventListener('error', showFallback);
    if (img.complete && img.naturalWidth === 0) {
      showFallback();
    }
  });

  if (!modal || !modalImg) return;

  function openModal({ src, name, studentId, university }) {
    if (modalTitle) modalTitle.textContent = `Thẻ sinh viên — ${name || 'Gia sư'}`;
    if (modalMeta) {
      const parts = [];
      if (studentId) parts.push(`Mã SV: ${studentId}`);
      if (university) parts.push(university);
      modalMeta.textContent = parts.join(' • ');
    }

    modalError?.classList.add('hidden');
    modalImg.classList.remove('hidden');
    modalImg.src = src;
    modal.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  }

  function closeModal() {
    modal.classList.add('hidden');
    modalImg.src = '';
    document.body.style.overflow = '';
  }

  modalImg.addEventListener('error', () => {
    modalImg.classList.add('hidden');
    modalError?.classList.remove('hidden');
  });

  document.querySelectorAll('[data-card-preview-btn]').forEach((btn) => {
    btn.addEventListener('click', () => {
      openModal({
        src: btn.getAttribute('data-img-src') || '',
        name: btn.getAttribute('data-tutor-name') || '',
        studentId: btn.getAttribute('data-student-id') || '',
        university: btn.getAttribute('data-university') || '',
      });
    });
  });

  closeBtn?.addEventListener('click', closeModal);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !modal.classList.contains('hidden')) {
      closeModal();
    }
  });
});
