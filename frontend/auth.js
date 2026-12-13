/* ============================================================
   LAB INVENTORY — auth.js
   Common API helper, authentication guard, role-based UI,
   and safe DOM text rendering.
   ============================================================ */

/**
 * Wrapper around fetch() using relative URLs (cookie-based auth).
 * Handles 401 (redirect to login.html) and 403 (Access Denied alert).
 */
async function api(url, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  const res = await fetch(url, {
    ...options,
    headers,
  });

  if (res.status === 401 && !location.pathname.endsWith('login.html')) {
    location.href = 'login.html';
    return null;
  }

  if (res.status === 403) {
    if (typeof window.labToast === 'function') {
      window.labToast('Access denied: insufficient permissions.', 'danger');
    } else {
      alert('Access denied: insufficient permissions.');
    }
    return null;
  }

  return res;
}

/**
 * Verifies current session via GET /api/auth/me.
 * Redirects to login.html on 401.
 * Updates navbar user info, logout button, and role-based UI visibility.
 * Returns { id, username, role } or null.
 */
async function requireLogin() {
  const res = await api('/api/auth/me');
  if (!res || !res.ok) return null;

  const user = await res.json(); // { id, username, role }
  applyAuthUI(user);
  return user;
}

/**
 * Populates navbar user info safely with textContent,
 * wires logout buttons, and hides admin-only elements for employees.
 */
function applyAuthUI(user) {
  if (!user) return;

  // Navbar user display (using textContent to prevent XSS)
  const nameEl = document.getElementById('nav-username') || document.querySelector('.topbar-user .user-name');
  const roleEl = document.getElementById('nav-userrole') || document.querySelector('.topbar-user .user-role');
  const avatarEl = document.getElementById('nav-avatar') || document.querySelector('.topbar-user .avatar');

  if (nameEl) nameEl.textContent = user.username || 'User';
  if (roleEl) roleEl.textContent = user.role === 'admin' ? 'Administrator' : 'Employee';
  if (avatarEl && user.username) {
    avatarEl.textContent = user.username.charAt(0).toUpperCase();
  }

  // Role-based visibility: hide admin-only elements for non-admin
  const isAdmin = user.role === 'admin';
  document.querySelectorAll('[data-admin-only]').forEach((el) => {
    el.style.display = isAdmin ? '' : 'none';
  });

  // Wire logout buttons
  document.querySelectorAll('[data-logout-btn]').forEach((btn) => {
    if (btn.dataset.logoutBound) return;
    btn.dataset.logoutBound = '1';
    btn.addEventListener('click', async (e) => {
      e.preventDefault();
      await logout();
    });
  });
}

/**
 * Logs out via POST /api/auth/logout and redirects to login.html.
 */
async function logout() {
  try {
    await fetch('/api/auth/logout', { method: 'POST' });
  } catch (_) {
    // Redirect regardless
  }
  location.href = 'login.html';
}
