// ==========================================================================
// HUEUNI - TUTOR DETAIL DISTANCE (GPS / AREA SELECTOR)
// ==========================================================================
document.addEventListener('DOMContentLoaded', () => {
  const formEl = document.getElementById('detail-distance-form');
  const areaEl = document.getElementById('detail-area');
  const latEl = document.getElementById('detail-lat');
  const lonEl = document.getElementById('detail-lon');
  const btnGps = document.getElementById('btn-detail-gps');
  const statusEl = document.getElementById('detail-gps-status');

  if (!formEl) return;

  if (areaEl && latEl && lonEl) {
    areaEl.addEventListener('change', () => {
      latEl.value = '';
      lonEl.value = '';
      if (statusEl) statusEl.textContent = '';
    });
  }

  if (btnGps && latEl && lonEl) {
    btnGps.addEventListener('click', () => {
      if (!navigator.geolocation) {
        if (statusEl) statusEl.textContent = 'Trình duyệt không hỗ trợ định vị GPS.';
        return;
      }
      if (statusEl) statusEl.textContent = 'Đang lấy tọa độ GPS hiện tại...';
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          latEl.value = pos.coords.latitude.toFixed(5);
          lonEl.value = pos.coords.longitude.toFixed(5);
          if (areaEl) areaEl.value = '';
          if (statusEl) statusEl.textContent = 'Đã lấy tọa độ GPS, đang tính khoảng cách...';
          formEl.submit();
        },
        () => {
          if (statusEl) {
            statusEl.textContent = 'Không lấy được GPS; bạn có thể chọn khu vực tại Huế ở trên.';
          }
        },
        { enableHighAccuracy: true, timeout: 8000 }
      );
    });
  }
});
