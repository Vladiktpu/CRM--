let allUsers = [];

async function initUsers() {
  if (!requireAuth()) return;
  await loadCurrentUser();
  if (currentUser.role_name !== 'Администратор') { window.location.href = '/applications'; return; }
  await loadUsers();
  const roles = await api.get('/roles');
  const sel = document.getElementById('modal-urole');
  sel.innerHTML = '';
  roles.forEach(r => { const o = document.createElement('option'); o.value = r.role_id; o.textContent = r.role_name; sel.appendChild(o); });
}

async function loadUsers() {
  try { allUsers = await api.get('/users'); renderUsers(); }
  catch (e) { showToast(e.message, 'error'); }
}

function renderUsers() {
  const tbody = document.querySelector('#users-table tbody');
  tbody.innerHTML = '';
  allUsers.forEach(u => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${u.user_id}</td><td>${u.full_name}</td><td>${u.login}</td><td>${u.role_name}</td><td>${u.is_active ? 'Активен' : 'Отключен'}</td>
      <td><button class="btn btn-sm btn-secondary" onclick="editUser(${u.user_id})">✏️</button>
      <button class="btn btn-sm btn-danger" onclick="deleteUser(${u.user_id})">🗑️</button></td>`;
    tbody.appendChild(tr);
  });
}

let editingUserId = null;
function openUserModal(user = null) {
  editingUserId = user ? user.user_id : null;
  document.getElementById('umodal-title').textContent = user ? 'Редактировать пользователя' : 'Новый пользователь';
  document.getElementById('modal-uname').value = user ? user.full_name : '';
  document.getElementById('modal-ulogin').value = user ? user.login : '';
  document.getElementById('modal-upass').value = '';
  document.getElementById('modal-urole').value = user ? user.role_id : '';
  document.getElementById('modal-uactive').checked = user ? user.is_active : true;
  document.getElementById('modal-overlay-user').classList.add('open');
}
function closeUserModal() { document.getElementById('modal-overlay-user').classList.remove('open'); editingUserId = null; }

async function saveUser() {
  const data = {
    full_name: document.getElementById('modal-uname').value.trim(),
    login: document.getElementById('modal-ulogin').value.trim(),
    password: document.getElementById('modal-upass').value,
    role_id: parseInt(document.getElementById('modal-urole').value),
    is_active: document.getElementById('modal-uactive').checked
  };
  if (!editingUserId && !data.password) { showToast('Укажите пароль', 'error'); return; }
  try {
    if (editingUserId) {
      const payload = { ...data }; if (!payload.password) delete payload.password;
      await api.put(`/users/${editingUserId}`, payload); showToast('Пользователь обновлен');
    } else { await api.post('/users', data); showToast('Пользователь создан'); }
    closeUserModal(); loadUsers();
  } catch (e) { showToast(e.message, 'error'); }
}

async function editUser(id) { const u = allUsers.find(x => x.user_id === id); if (u) openUserModal(u); }
async function deleteUser(id) {
  if (!confirm('Удалить пользователя?')) return;
  try { await api.delete(`/users/${id}`); showToast('Пользователь удален'); loadUsers(); }
  catch (e) { showToast(e.message, 'error'); }
}

document.addEventListener('DOMContentLoaded', initUsers);
