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

// ==========================================================================
// HUEUNI - ADMIN DASHBOARD: TABS (TUTORS / TUITION / FEEDBACKS)
// ==========================================================================
document.addEventListener("DOMContentLoaded", function () {
  var root = document.querySelector("[data-admin-root]");
  var tabTutors = document.getElementById("tab-btn-tutors");
  var tabTuition = document.getElementById("tab-btn-tuition");
  var tabFeedbacks = document.getElementById("tab-btn-feedbacks");
  var panelTutors = document.getElementById("panel-tutors");
  var panelTuition = document.getElementById("panel-tuition");
  var panelFeedbacks = document.getElementById("panel-feedbacks");
  var filterPills = document.getElementById("tutor-filter-pills");
  var tbody = document.getElementById("feedbacks-tbody");
  var refreshBtn = document.getElementById("btn-refresh-feedbacks");
  var badgeCount = document.getElementById("feedback-badge-count");
  var msgBox = document.getElementById("feedbacks-status-msg");

  if (!tabFeedbacks || !panelFeedbacks || !tbody) return;
  var csrfToken = tabFeedbacks.getAttribute("data-csrf-token") || "";
  var feedbacksLoaded = false;

  function showMsg(type, text) {
    if (!msgBox) return;
    msgBox.className = type === "success" ? "alert alert-success" : "alert alert-danger";
    msgBox.innerHTML = '<div class="alert-body"><span>' + (type === "success" ? "\u2705" : "\u26a0\ufe0f") + "</span><span></span></div>";
    msgBox.querySelector("span:last-child").textContent = text;
  }

  function escapeHtml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function statusBadge(st) {
    var u = String(st || "NEW").toUpperCase();
    if (u === "RESOLVED") return '<span class="badge badge-success">\u2713 RESOLVED</span>';
    if (u === "READ") return '<span class="badge badge-primary">\ud83d\udc41 READ</span>';
    return '<span class="badge badge-warning">\u25cf NEW</span>';
  }

  function loadFeedbacks() {
    tbody.innerHTML = '<tr><td colspan="4" class="px-4 py-6 text-center text-slate-500">\u0110ang t\u1ea3i danh s\u00e1ch ph\u1ea3n h\u1ed3i...</td></tr>';
    return fetch("/api/contact", { headers: { "Accept": "application/json" } })
      .then(function (resp) {
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        return resp.json();
      })
      .then(function (rows) {
        if (!Array.isArray(rows) || rows.length === 0) {
          tbody.innerHTML = '<tr><td colspan="4" class="px-4 py-8 text-center text-slate-500">Ch\u01b0a c\u00f3 ph\u1ea3n h\u1ed3i n\u00e0o.</td></tr>';
          if (badgeCount) badgeCount.textContent = "0";
          return;
        }

        var newCount = rows.filter(function (r) {
          return String(r.status || "NEW").toUpperCase() === "NEW";
        }).length;
        if (badgeCount) badgeCount.textContent = String(newCount);

        tbody.innerHTML = rows.map(function (r) {
          var fid = r.id != null ? r.id : r.feedback_id;
          var st = String(r.status || "NEW").toUpperCase();
          var created = r.created_at ? new Date(r.created_at).toLocaleString("vi-VN") : "";
          return (
            '<tr class="hover:bg-slate-50/80 transition align-top" data-feedback-row="' + fid + '">' +
              '<td class="px-4 py-3.5">' +
                '<div class="font-bold text-slate-900">' + escapeHtml(r.sender_name || r.full_name) + "</div>" +
                '<div class="text-xs text-slate-500">' + escapeHtml(r.sender_email || r.email) + "</div>" +
                '<div class="text-[11px] text-slate-400 mt-0.5">' + escapeHtml(created) + "</div>" +
              "</td>" +
              '<td class="px-4 py-3.5 max-w-md">' +
                '<div class="text-xs font-semibold text-blue-700 mb-1">' + escapeHtml(r.subject || r.category) + "</div>" +
                '<div class="text-sm text-slate-700 whitespace-pre-wrap">' + escapeHtml(r.message) + "</div>" +
              "</td>" +
              '<td class="px-4 py-3.5">' + statusBadge(st) + "</td>" +
              '<td class="px-4 py-3.5 text-right whitespace-nowrap">' +
                '<div class="inline-flex items-center gap-1.5">' +
                  '<button type="button" class="px-2.5 py-1 rounded-lg text-xs font-semibold border border-blue-200 bg-blue-50 hover:bg-blue-100 text-blue-700" data-fb-action="READ" data-fb-id="' + fid + '"' + (st === "READ" ? " disabled" : "") + '>\u0110\u00e1nh d\u1ea5u READ</button>' +
                  '<button type="button" class="px-2.5 py-1 rounded-lg text-xs font-semibold border border-emerald-200 bg-emerald-50 hover:bg-emerald-100 text-emerald-700" data-fb-action="RESOLVED" data-fb-id="' + fid + '"' + (st === "RESOLVED" ? " disabled" : "") + ">RESOLVED</button>" +
                "</div>" +
              "</td>" +
            "</tr>"
          );
        }).join("");

        tbody.querySelectorAll("[data-fb-action]").forEach(function (btn) {
          btn.addEventListener("click", function () {
            var fid = btn.getAttribute("data-fb-id");
            var nextStatus = btn.getAttribute("data-fb-action");
            btn.disabled = true;
            fetch("/api/contact/" + fid + "/status", {
              method: "PATCH",
              headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": csrfToken
              },
              body: JSON.stringify({ status: nextStatus })
            })
              .then(function (res) {
                return res.json().catch(function () { return {}; }).then(function (data) {
                  return { ok: res.ok, data: data };
                });
              })
              .then(function (out) {
                if (!out.ok) {
                  showMsg("error", out.data.error || "C\u1eadp nh\u1eadt tr\u1ea1ng th\u00e1i th\u1ea5t b\u1ea1i.");
                  btn.disabled = false;
                  return;
                }
                showMsg("success", out.data.message || "\u0110\u00e3 c\u1eadp nh\u1eadt tr\u1ea1ng th\u00e1i.");
                loadFeedbacks();
              })
              .catch(function () {
                showMsg("error", "L\u1ed7i k\u1ebft n\u1ed1i khi c\u1eadp nh\u1eadt tr\u1ea1ng th\u00e1i.");
                btn.disabled = false;
              });
          });
        });
      })
      .catch(function () {
        tbody.innerHTML = '<tr><td colspan="4" class="px-4 py-6 text-center text-rose-600">Kh\u00f4ng th\u1ec3 t\u1ea3i ph\u1ea3n h\u1ed3i t\u1eeb m\u00e1y ch\u1ee7.</td></tr>';
      });
  }

  function setTabButtonState(btn, isActive) {
    if (!btn) return;
    btn.classList.toggle("admin-tab-active", isActive);
    btn.classList.toggle("admin-tab-idle", !isActive);
    btn.setAttribute("aria-selected", isActive ? "true" : "false");
  }

  function showTab(which) {
    setTabButtonState(tabTutors, which === "tutors");
    setTabButtonState(tabTuition, which === "tuition");
    setTabButtonState(tabFeedbacks, which === "feedbacks");

    if (panelTutors) panelTutors.classList.toggle("hidden", which !== "tutors");
    if (filterPills) filterPills.classList.toggle("hidden", which !== "tutors");
    if (panelTuition) panelTuition.classList.toggle("hidden", which !== "tuition");
    if (panelFeedbacks) panelFeedbacks.classList.toggle("hidden", which !== "feedbacks");

    if (which === "feedbacks" && !feedbacksLoaded) {
      feedbacksLoaded = true;
      loadFeedbacks();
    }
  }

  tabFeedbacks.addEventListener("click", function () {
    showTab("feedbacks");
  });

  if (tabTutors) {
    tabTutors.addEventListener("click", function (e) {
      e.preventDefault();
      showTab("tutors");
    });
  }

  if (tabTuition) {
    tabTuition.addEventListener("click", function (e) {
      e.preventDefault();
      showTab("tuition");
    });
  }

  if (root && root.getAttribute("data-active-tab") === "feedbacks") {
    showTab("feedbacks");
  }

  if (refreshBtn) {
    refreshBtn.addEventListener("click", function () {
      feedbacksLoaded = true;
      loadFeedbacks();
    });
  }
});