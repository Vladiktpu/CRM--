let currentUser = null;

async function loadCurrentUser() {
  try {
    currentUser = await api.get('/auth/me');
    document.querySelectorAll('.user-name').forEach(el => el.textContent = currentUser.full_name);
    document.querySelectorAll('.user-role').forEach(el => el.textContent = currentUser.role_name);
    if (currentUser.role_name === 'Администратор') {
      document.querySelectorAll('.admin-only').forEach(el => el.classList.remove('hidden'));
    }
    if (currentUser.role_name === 'Менеджер') {
      document.querySelectorAll('.manager-hide').forEach(el => el.classList.add('hidden'));
    }
  } catch (e) {
    api.removeToken();
    window.location.href = '/login';
  }
}

function logout() {
  api.removeToken();
  window.location.href = '/login';
}

function requireAuth() {
  if (!api.getToken()) {
    window.location.href = '/login';
    return false;
  }
  return true;
}

document.addEventListener('DOMContentLoaded', () => {
  if (document.querySelector('.btn-logout')) {
    document.querySelector('.btn-logout').addEventListener('click', logout);
  }
});
