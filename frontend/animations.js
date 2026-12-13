/* ============================================================
   LAB INVENTORY — animations.js
   Smooth scroll-reveal, counters, hover effects, page transitions,
   typing effect, parallax sidebar, ripple buttons, toast system
   ============================================================ */

(function () {
  'use strict';

  /* ───────────────────────────────────────────
     1. PAGE LOAD — fade in body
  ─────────────────────────────────────────── */
  document.documentElement.style.opacity = '0';
  document.documentElement.style.transition = 'opacity .5s ease';
  window.addEventListener('DOMContentLoaded', () => {
    requestAnimationFrame(() => {
      document.documentElement.style.opacity = '1';
    });
  });

  /* ───────────────────────────────────────────
     2. SCROLL-REVEAL (IntersectionObserver)
     Adds .anim-visible when element enters viewport
  ─────────────────────────────────────────── */
  const REVEAL_STYLE = document.createElement('style');
  REVEAL_STYLE.textContent = `
    /* -- Scroll reveal base -- */
    .anim-reveal {
      opacity: 0;
      transform: translateY(32px);
      transition: opacity .6s cubic-bezier(.4,0,.2,1),
                  transform .6s cubic-bezier(.4,0,.2,1);
    }
    .anim-reveal.from-left  { transform: translateX(-40px); }
    .anim-reveal.from-right { transform: translateX(40px); }
    .anim-reveal.from-scale { transform: scale(.92); }
    .anim-reveal.anim-visible {
      opacity: 1 !important;
      transform: none !important;
    }

    /* -- Stagger children: each child gets an extra delay -- */
    .anim-stagger > * { transition-delay: calc(var(--i, 0) * .08s); }

    /* -- Counter pulse -- */
    @keyframes counterPop {
      0%   { transform: scale(1); }
      50%  { transform: scale(1.18); }
      100% { transform: scale(1); }
    }
    .anim-pop { animation: counterPop .4s cubic-bezier(.4,0,.2,1); }

    /* -- Card hover lift -- */
    .anim-lift {
      transition: transform .25s cubic-bezier(.4,0,.2,1),
                  box-shadow .25s cubic-bezier(.4,0,.2,1) !important;
    }
    .anim-lift:hover {
      transform: translateY(-6px) !important;
      box-shadow: 0 12px 36px rgba(109,40,217,.22) !important;
    }

    /* -- Ripple effect -- */
    .anim-ripple { position: relative; overflow: hidden; }
    .anim-ripple .ripple-circle {
      position: absolute;
      border-radius: 50%;
      background: rgba(255,255,255,.35);
      transform: scale(0);
      animation: rippleAnim .55s ease-out forwards;
      pointer-events: none;
    }
    @keyframes rippleAnim {
      to { transform: scale(4); opacity: 0; }
    }

    /* -- Sidebar nav glow on hover -- */
    .nav-item {
      transition: background .22s, color .22s, padding-left .22s !important;
    }
    .nav-item:hover {
      padding-left: 28px !important;
    }

    /* -- Typing cursor -- */
    .typing-cursor {
      display: inline-block;
      width: 2px;
      height: 1em;
      background: currentColor;
      margin-left: 2px;
      vertical-align: text-bottom;
      animation: cursorBlink .7s step-end infinite;
    }
    @keyframes cursorBlink {
      50% { opacity: 0; }
    }

    /* -- Smooth status badge shimmer -- */
    .badge {
      position: relative;
      overflow: hidden;
    }
    .badge::after {
      content: '';
      position: absolute;
      top: 0; left: -100%; width: 100%; height: 100%;
      background: linear-gradient(90deg, transparent, rgba(255,255,255,.35), transparent);
      animation: shimmer 2.5s ease infinite;
    }
    @keyframes shimmer {
      0%   { left: -100%; }
      50%  { left: 100%; }
      100% { left: 100%; }
    }

    /* -- Floating label on focus -- */
    .form-group { position: relative; }
    .form-control:focus + .form-label,
    .form-control:not(:placeholder-shown) + .form-label {
      /* this only works if label comes after input; keep as enhancement */
    }

    /* -- Toast (notification) -- */
    .anim-toast-container {
      position: fixed;
      top: 80px; right: 24px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      z-index: 9999;
      pointer-events: none;
    }
    .anim-toast {
      pointer-events: auto;
      background: #fff;
      border-radius: 12px;
      padding: 14px 20px;
      box-shadow: 0 8px 32px rgba(109,40,217,.18);
      display: flex; align-items: center; gap: 10px;
      font-size: .84rem; font-weight: 500;
      color: #1e1b4b;
      border-left: 4px solid #7c3aed;
      animation: toastIn .4s cubic-bezier(.4,0,.2,1) forwards;
      max-width: 360px;
    }
    .anim-toast.out { animation: toastOut .35s ease forwards; }
    .anim-toast i { font-size: 1.1rem; color: #7c3aed; flex-shrink: 0; }
    @keyframes toastIn {
      from { opacity: 0; transform: translateX(60px); }
      to   { opacity: 1; transform: translateX(0); }
    }
    @keyframes toastOut {
      to { opacity: 0; transform: translateX(60px) scale(.95); }
    }

    /* -- Pulse ring on notification badge -- */
    .topbar-icon-btn .badge {
      animation: pulseRing 2s ease infinite;
    }
    @keyframes pulseRing {
      0%   { box-shadow: 0 0 0 0 rgba(239,68,68,.5); }
      70%  { box-shadow: 0 0 0 8px rgba(239,68,68,0); }
      100% { box-shadow: 0 0 0 0 rgba(239,68,68,0); }
    }

    /* -- Smooth table row hover -- */
    .data-table tbody tr {
      transition: background .2s ease, transform .2s ease;
    }
    .data-table tbody tr:hover {
      background: #f5f3ff !important;
      transform: scale(1.005);
    }

    /* -- SVG chart draw animation -- */
    .anim-draw {
      stroke-dasharray: 1000;
      stroke-dashoffset: 1000;
      animation: drawLine 1.5s ease forwards;
    }
    @keyframes drawLine {
      to { stroke-dashoffset: 0; }
    }

    /* -- Sidebar mobile slide -- */
    @media (max-width: 768px) {
      .sidebar {
        transform: translateX(-100%);
        transition: transform .35s cubic-bezier(.4,0,.2,1);
        display: flex !important;
      }
      .sidebar.sidebar-open {
        transform: translateX(0);
      }
    }

    /* -- Progress bar fill animation -- */
    .prog-fill, .cat-bar-fill {
      animation: barGrow .8s cubic-bezier(.4,0,.2,1) forwards;
      transform-origin: left;
    }
    @keyframes barGrow {
      from { transform: scaleX(0); }
      to   { transform: scaleX(1); }
    }
  `;
  document.head.appendChild(REVEAL_STYLE);

  /* ───────────────────────────────────────────
     3. AUTO-TAG elements for reveal on load
  ─────────────────────────────────────────── */
  window.addEventListener('DOMContentLoaded', () => {
    // Tag cards, tables, chart cards, form cards, stat cards, etc.
    const selectors = [
      '.stat-card', '.chart-card', '.table-card', '.info-card',
      '.form-card', '.hero-card', '.detail-hero', '.detail-section',
      '.equip-card', '.kpi-card', '.insight-card',
      '.filters-bar', '.page-header',
    ];
    document.querySelectorAll(selectors.join(',')).forEach((el, i) => {
      // Only hide/reveal elements that are currently visible in layout;
      // hidden workspaces (shown later by JS) stay visible once displayed.
      if (el.offsetParent !== null) {
        el.classList.add('anim-reveal');
        el.style.setProperty('--i', i);
      }
    });

    window.revealVisibleCards = function () {
      document.querySelectorAll('.anim-reveal:not(.anim-visible)').forEach((el) => {
        if (el.offsetParent !== null) {
          el.classList.add('anim-visible');
        }
      });
    };

    // Add lift to hoverable cards
    document.querySelectorAll(
      '.stat-card, .kpi-card, .equip-card, .info-card'
    ).forEach(el => el.classList.add('anim-lift'));

    // Add ripple to buttons
    document.querySelectorAll('.btn').forEach(el => el.classList.add('anim-ripple'));

    // Stagger stat-card grids
    document.querySelectorAll('.stats-grid, .kpi-row').forEach(el => el.classList.add('anim-stagger'));

    initObserver();
    initRipple();
    initCountUp();
    initTyping();
    initToastContainer();
    initSidebarMobile();
    initActiveNavHighlight();
    initScrollTopBtn();
    initTopbarSearch();
  });

  /* ───────────────────────────────────────────
     4. INTERSECTION OBSERVER — reveal on scroll
  ─────────────────────────────────────────── */
  function initObserver() {
    if (!('IntersectionObserver' in window)) {
      // Fallback: show everything
      document.querySelectorAll('.anim-reveal').forEach(el => el.classList.add('anim-visible'));
      return;
    }

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('anim-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });

    document.querySelectorAll('.anim-reveal').forEach(el => observer.observe(el));
  }

  /* ───────────────────────────────────────────
     5. RIPPLE EFFECT on .btn clicks
  ─────────────────────────────────────────── */
  function initRipple() {
    document.addEventListener('click', (e) => {
      const btn = e.target.closest('.anim-ripple');
      if (!btn) return;
      const rect = btn.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height) * 2;
      const x = e.clientX - rect.left - size / 2;
      const y = e.clientY - rect.top  - size / 2;
      const circle = document.createElement('span');
      circle.className = 'ripple-circle';
      Object.assign(circle.style, {
        width:  size + 'px',
        height: size + 'px',
        left:   x + 'px',
        top:    y + 'px',
      });
      btn.appendChild(circle);
      circle.addEventListener('animationend', () => circle.remove());
    });
  }

  /* ───────────────────────────────────────────
     6. COUNT-UP ANIMATION for .stat-card-value, .kpi-value
  ─────────────────────────────────────────── */
  function initCountUp() {
    const els = document.querySelectorAll('.stat-card-value, .kpi-value');
    if (!els.length) return;

    // Watch for content changes via MutationObserver
    els.forEach(el => {
      const mo = new MutationObserver(() => {
        if (el._counting) return;
        const raw = el.textContent.trim();
        const num = parseInt(raw, 10);
        if (isNaN(num) || num <= 0) return;
        if (el.dataset.countedValue === String(num)) return;
        el.dataset.countedValue = String(num);
        el._counting = true;
        animateCount(el, 0, num, 600);
      });
      mo.observe(el, { childList: true, characterData: true, subtree: true });
    });
  }

  function animateCount(el, from, to, duration) {
    const start = performance.now();
    const step = (now) => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      // ease-out quad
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
     7. TYPING EFFECT for page title <h1>
  ─────────────────────────────────────────── */
  function initTyping() {
    const h1 = document.querySelector('.page-header h1');
    if (!h1 || h1.dataset.typed) return;
    h1.dataset.typed = '1';
    const text = h1.textContent;
    h1.textContent = '';
    h1.style.minHeight = '1.8em';

    const cursor = document.createElement('span');
    cursor.className = 'typing-cursor';

    let i = 0;
    function typeChar() {
      if (i < text.length) {
        h1.textContent = text.substring(0, i + 1);
        h1.appendChild(cursor);
        i++;
        setTimeout(typeChar, 40 + Math.random() * 30);
      } else {
        // Remove cursor after a delay
        setTimeout(() => cursor.remove(), 1500);
      }
    }
    typeChar();
  }

  /* ───────────────────────────────────────────
     8. TOAST NOTIFICATION SYSTEM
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
      success: 'fa-solid fa-circle-check',
      danger:  'fa-solid fa-circle-xmark',
      warning: 'fa-solid fa-triangle-exclamation',
      info:    'fa-solid fa-circle-info',
    };
    const colors = {
      success: '#16a34a',
      danger:  '#dc2626',
      warning: '#ca8a04',
      info:    '#7c3aed',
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

    // Auto-dismiss
    setTimeout(() => {
      toast.classList.add('out');
      toast.addEventListener('animationend', () => toast.remove());
    }, 3500);
  };

  /* ───────────────────────────────────────────
     9. SIDEBAR MOBILE TOGGLE
  ─────────────────────────────────────────── */
  function initSidebarMobile() {
    // Create hamburger button (only visible on mobile)
    if (document.getElementById('mobile-menu-btn')) return;
    const btn = document.createElement('button');
    btn.id = 'mobile-menu-btn';
    Object.assign(btn.style, {
      display: 'none',
      position: 'fixed',
      bottom: '20px', left: '20px',
      zIndex: '200',
      width: '48px', height: '48px',
      borderRadius: '50%',
      background: 'linear-gradient(135deg,#5b21b6,#7c3aed)',
      border: 'none',
      color: '#fff',
      fontSize: '1.2rem',
      boxShadow: '0 4px 20px rgba(109,40,217,.4)',
      cursor: 'pointer',
      transition: 'transform .2s',
    });
    btn.innerHTML = '<i class="fa-solid fa-bars"></i>';
    document.body.appendChild(btn);

    // Show button on mobile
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
        ? '<i class="fa-solid fa-xmark"></i>'
        : '<i class="fa-solid fa-bars"></i>';
    });

    // Close on nav click
    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', () => {
        const sidebar = document.querySelector('.sidebar');
        if (sidebar) sidebar.classList.remove('sidebar-open');
      });
    });
  }

  /* ───────────────────────────────────────────
     10. ACTIVE NAV HIGHLIGHTING
  ─────────────────────────────────────────── */
  function initActiveNavHighlight() {
    const currentPage = window.location.pathname.split('/').pop() || 'dashboard.html';
    document.querySelectorAll('.nav-item').forEach(item => {
      const href = item.getAttribute('href');
      if (href === currentPage) {
        item.classList.add('active');
      } else if (item.classList.contains('active') && href !== currentPage) {
        // Keep the hardcoded active if it matches
      }
    });
  }

  /* ───────────────────────────────────────────
     11. SCROLL-TO-TOP BUTTON
  ─────────────────────────────────────────── */
  function initScrollTopBtn() {
    const btn = document.createElement('button');
    btn.id = 'scroll-top-btn';
    Object.assign(btn.style, {
      position: 'fixed',
      bottom: '20px', right: '20px',
      zIndex: '150',
      width: '42px', height: '42px',
      borderRadius: '50%',
      background: 'linear-gradient(135deg,#7c3aed,#a855f7)',
      border: 'none',
      color: '#fff',
      fontSize: '1rem',
      boxShadow: '0 4px 16px rgba(109,40,217,.3)',
      cursor: 'pointer',
      opacity: '0',
      transform: 'translateY(20px)',
      transition: 'opacity .3s, transform .3s',
      display: 'grid',
      placeItems: 'center',
    });
    btn.innerHTML = '<i class="fa-solid fa-arrow-up"></i>';
    document.body.appendChild(btn);

    const content = document.querySelector('.page-content');
    if (content) {
      content.addEventListener('scroll', () => {
        const show = content.scrollTop > 300;
        btn.style.opacity = show ? '1' : '0';
        btn.style.transform = show ? 'translateY(0)' : 'translateY(20px)';
      });
    }
    // Also listen on window scroll
    window.addEventListener('scroll', () => {
      const show = window.scrollY > 300;
      btn.style.opacity = show ? '1' : '0';
      btn.style.transform = show ? 'translateY(0)' : 'translateY(20px)';
    });

    btn.addEventListener('click', () => {
      if (content) content.scrollTo({ top: 0, behavior: 'smooth' });
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  /* ───────────────────────────────────────────
     12. SMOOTH PAGE TRANSITIONS (links)
  ─────────────────────────────────────────── */
  window.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('a[href$=".html"]').forEach(link => {
      link.addEventListener('click', (e) => {
        const href = link.getAttribute('href');
        if (!href || href.startsWith('http') || href.startsWith('#')) return;
        e.preventDefault();
        document.documentElement.style.opacity = '0';
        setTimeout(() => {
          window.location.href = href;
        }, 280);
      });
    });
  });

  /* ───────────────────────────────────────────
     13. TOPBAR SEARCH — redirect to equipment-list.html?q=...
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
