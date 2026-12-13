/* ============================================================
   LAB INVENTORY — animations.js
   Functional UI helpers: toast notifications, mobile sidebar,
   active nav highlighting, scroll-to-top, topbar search,
   and stabilized stat counter updates.
   ============================================================ */

(function () {
  'use strict';

  const STYLE = document.createElement('style');
  STYLE.textContent = `
    /* -- Toast notifications -- */
    .anim-toast-container {
      position: fixed;
      top: 76px; right: 24px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      z-index: 9999;
      pointer-events: none;
    }
    .anim-toast {
      pointer-events: auto;
      background: #FFFFFF;
      border: 1px solid #E2E8F0;
      border-radius: 8px;
      padding: 12px 16px;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
      display: flex; align-items: center; gap: 10px;
      font-size: 0.84rem; font-weight: 500;
      color: #0F172A;
      border-left: 4px solid #2563EB;
      animation: toastIn 0.2s ease forwards;
      max-width: 360px;
    }
    .anim-toast.out { animation: toastOut 0.2s ease forwards; }
    .anim-toast i { font-size: 1.05rem; color: #2563EB; flex-shrink: 0; }
    @keyframes toastIn {
      from { opacity: 0; transform: translateX(24px); }
      to   { opacity: 1; transform: translateX(0); }
    }
    @keyframes toastOut {
      to { opacity: 0; transform: translateX(24px); }
    }

    /* -- Sidebar mobile slide -- */
    @media (max-width: 768px) {
      .sidebar {
        transform: translateX(-100%);
        transition: transform 0.25s ease;
        display: flex !important;
      }
      .sidebar.sidebar-open {
        transform: translateX(0);
      }
    }
  `;
  document.head.appendChild(STYLE);

  window.addEventListener('DOMContentLoaded', () => {
    window.revealVisibleCards = function () {};

    initCountUp();
    initToastContainer();
    initSidebarMobile();
    initActiveNavHighlight();
    initScrollTopBtn();
    initTopbarSearch();
  });

  /* ───────────────────────────────────────────
     1. STABILIZED COUNT-UP for .stat-card-value, .kpi-value
  ─────────────────────────────────────────── */
  function initCountUp() {
    const els = document.querySelectorAll('.stat-card-value, .kpi-value');
    if (!els.length) return;

    els.forEach(el => {
      const mo = new MutationObserver(() => {
        if (el._counting) return;
        const raw = el.textContent.trim();
        const num = parseInt(raw, 10);
        if (isNaN(num) || num <= 0) return;
        if (el.dataset.countedValue === String(num)) return;
        el.dataset.countedValue = String(num);
        el._counting = true;
        animateCount(el, 0, num, 450);
      });
      mo.observe(el, { childList: true, characterData: true, subtree: true });
    });
  }

  function animateCount(el, from, to, duration) {
    const start = performance.now();
    const step = (now) => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const ease = 1 - (1 - progress) * (1 - progress);
      const current = Math.round(from + (to - from) * ease);
      el.textContent = current;
      if (progress < 1) {
        requestAnimationFrame(step);
      } else {
        el.textContent = to;
        setTimeout(() => { el._counting = false; }, 0);
      }
    };
    requestAnimationFrame(step);
  }

  /* ───────────────────────────────────────────
     2. TOAST NOTIFICATION SYSTEM
     Usage: window.labToast('Equipment saved!', 'success')
  ─────────────────────────────────────────── */
  function initToastContainer() {
    if (document.getElementById('anim-toast-container')) return;
    const c = document.createElement('div');
    c.id = 'anim-toast-container';
    c.className = 'anim-toast-container';
    document.body.appendChild(c);
  }

  window.labToast = function (message, type = 'info') {
    const container = document.getElementById('anim-toast-container');
    if (!container) return;
    const icons = {
      success: 'bi bi-check-circle-fill',
      danger:  'bi bi-x-circle-fill',
      warning: 'bi bi-exclamation-triangle-fill',
      info:    'bi bi-info-circle-fill',
    };
    const colors = {
      success: '#16A34A',
      danger:  '#DC2626',
      warning: '#D97706',
      info:    '#2563EB',
    };
    const toast = document.createElement('div');
    toast.className = 'anim-toast';
    toast.style.borderLeftColor = colors[type] || colors.info;
    const icon = document.createElement('i');
    icon.className = icons[type] || icons.info;
    icon.style.color = colors[type] || colors.info;
    const text = document.createElement('span');
    text.textContent = message;
    toast.append(icon, text);
    container.appendChild(toast);

    setTimeout(() => {
      toast.classList.add('out');
      toast.addEventListener('animationend', () => toast.remove());
    }, 3500);
  };

  /* ───────────────────────────────────────────
     3. SIDEBAR MOBILE TOGGLE
  ─────────────────────────────────────────── */
  function initSidebarMobile() {
    if (document.getElementById('mobile-menu-btn')) return;
    const btn = document.createElement('button');
    btn.id = 'mobile-menu-btn';
    btn.setAttribute('aria-label', 'Toggle navigation');
    Object.assign(btn.style, {
      display: 'none',
      position: 'fixed',
      bottom: '20px', left: '20px',
      zIndex: '200',
      width: '44px', height: '44px',
      borderRadius: '8px',
      background: '#0F172A',
      border: '1px solid #334155',
      color: '#FFFFFF',
      fontSize: '1.2rem',
      boxShadow: '0 4px 12px rgba(15, 23, 42, 0.2)',
      cursor: 'pointer',
    });
    btn.innerHTML = '<i class="bi bi-list"></i>';
    document.body.appendChild(btn);

    const mq = window.matchMedia('(max-width: 768px)');
    function handleMQ(e) {
      btn.style.display = e.matches ? 'grid' : 'none';
      btn.style.placeItems = 'center';
    }
    mq.addEventListener('change', handleMQ);
    handleMQ(mq);

    btn.addEventListener('click', () => {
      const sidebar = document.querySelector('.sidebar');
      if (!sidebar) return;
      sidebar.classList.toggle('sidebar-open');
      btn.innerHTML = sidebar.classList.contains('sidebar-open')
        ? '<i class="bi bi-x-lg"></i>'
        : '<i class="bi bi-list"></i>';
    });

    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => {
        const sidebar = document.querySelector('.sidebar');
        if (sidebar) sidebar.classList.remove('sidebar-open');
      });
    });
  }

  /* ───────────────────────────────────────────
     4. ACTIVE NAV HIGHLIGHTING
  ─────────────────────────────────────────── */
  function initActiveNavHighlight() {
    const currentPage = window.location.pathname.split('/').pop() || 'dashboard.html';
    document.querySelectorAll('.nav-item').forEach(item => {
      const href = item.getAttribute('href');
      if (href === currentPage) {
        item.classList.add('active');
      }
    });
  }

  /* ───────────────────────────────────────────
     5. SCROLL-TO-TOP BUTTON
  ─────────────────────────────────────────── */
  function initScrollTopBtn() {
    const btn = document.createElement('button');
    btn.id = 'scroll-top-btn';
    btn.setAttribute('aria-label', 'Scroll to top');
    Object.assign(btn.style, {
      position: 'fixed',
      bottom: '20px', right: '20px',
      zIndex: '150',
      width: '40px', height: '40px',
      borderRadius: '8px',
      background: '#2563EB',
      border: 'none',
      color: '#FFFFFF',
      fontSize: '1rem',
      boxShadow: '0 2px 8px rgba(15, 23, 42, 0.18)',
      cursor: 'pointer',
      opacity: '0',
      transform: 'translateY(12px)',
      transition: 'opacity 0.2s ease, transform 0.2s ease',
      display: 'grid',
      placeItems: 'center',
    });
    btn.innerHTML = '<i class="bi bi-arrow-up"></i>';
    document.body.appendChild(btn);

    const content = document.querySelector('.page-content');
    if (content) {
      content.addEventListener('scroll', () => {
        const show = content.scrollTop > 300;
        btn.style.opacity = show ? '1' : '0';
        btn.style.transform = show ? 'translateY(0)' : 'translateY(12px)';
      });
    }
    window.addEventListener('scroll', () => {
      const show = window.scrollY > 300;
      btn.style.opacity = show ? '1' : '0';
      btn.style.transform = show ? 'translateY(0)' : 'translateY(12px)';
    });

    btn.addEventListener('click', () => {
      if (content) content.scrollTo({ top: 0, behavior: 'smooth' });
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  /* ───────────────────────────────────────────
     6. TOPBAR SEARCH — redirect to equipment-list.html?q=...
  ─────────────────────────────────────────── */
  function initTopbarSearch() {
    document.querySelectorAll('.topbar-search input').forEach((input) => {
      if (input.id === 'top-search' || input.id === 'user-search') return;
      input.addEventListener('keydown', (e) => {
        if (e.key !== 'Enter') return;
        e.preventDefault();
        const q = input.value.trim();
        window.location.href = `equipment-list.html?q=${encodeURIComponent(q)}`;
      });
    });
  }

})();
