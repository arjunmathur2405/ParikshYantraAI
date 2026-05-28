const API = 'http://localhost:5000/api';

// ── Token helpers ──────────────────────────
const getToken  = () => localStorage.getItem('educheck_token');
const getUser   = () => JSON.parse(localStorage.getItem('educheck_user') || '{}');
const setAuth   = (token, user) => {
  localStorage.setItem('educheck_token', token);
  localStorage.setItem('educheck_user', JSON.stringify(user));
};
const clearAuth = () => {
  localStorage.removeItem('educheck_token');
  localStorage.removeItem('educheck_user');
};

// ── Redirect if not logged in ──────────────
function requireAuth() {
  if (!getToken()) { window.location.href = '/index.html'; }
}

// ── Redirect if already logged in ─────────
function redirectIfLoggedIn() {
  if (getToken()) { window.location.href = '/dashboard.html'; }
}

// ── API fetch wrapper ──────────────────────
async function apiFetch(endpoint, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...options.headers };
  const token   = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  // Don't set Content-Type for FormData (browser sets it with boundary)
  if (options.body instanceof FormData) delete headers['Content-Type'];

  const res  = await fetch(API + endpoint, { ...options, headers });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Something went wrong');
  return data;
}

// ── Toast notification ─────────────────────
function showToast(msg, type = '') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.className = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.className   = `toast show ${type}`;
  setTimeout(() => t.classList.remove('show'), 3000);
}

// ── Logout ─────────────────────────────────
function logout() {
  clearAuth();
  window.location.href = '/index.html';
}

// ── Set navbar user info ───────────────────
function initNavbar() {
  const user   = getUser();
  const avatar = document.getElementById('nav-avatar');
  const name   = document.getElementById('nav-name');
  if (avatar) avatar.textContent = (user.name || 'U')[0].toUpperCase();
  if (name)   name.textContent   = user.name || '';
}

// ── Format date ────────────────────────────
function fmtDate(iso) {
  return new Date(iso).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' });
}
