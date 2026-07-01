let allApplications = [];
let coursesList = [];
let sourcesList = [];
let statusesList = [];
let usersList = [];

async function initApplications() {
  if (!requireAuth()) return;
  await loadCurrentUser();
  await Promise.all([loadDictionaries(), loadApplications()]);
  setupFilters();
  document.getElementById('btn-create').onclick = () => openModal();
  document.getElementById('btn-reset').onclick = resetFilters;
}

async function loadDictionaries() {
  [coursesList, sourcesList, statusesList, usersList] = await Promise.all([
    api.get('/courses'), api.get('/sources'), api.get('/statuses'), api.get('/users')
  ]);
  fillSelect('filter-status', statusesList, 'status_id', 'status_name');
  fillSelect('filter-source', sourcesList, 'source_id', 'source_name');
  fillSelect('filter-manager', usersList, 'user_id', 'full_name');
  fillSelect('modal-course', coursesList, 'course_id', 'course_name');
  fillSelect('modal-source', sourcesList, 'source_id', 'source_name');
  fillSelect('modal-status', statusesList, 'status_id', 'status_name');
  fillSelect('modal-manager', usersList, 'user_id', 'full_name');
}

function fillSelect(id, items, valKey, textKey) {
  const sel = document.getElementById(id);
  if (!sel) return;
  sel.innerHTML = '<option value="">Все</option>';
  items.forEach(it => {
    const opt = document.createElement('option');
    opt.value = it[valKey]; opt.textContent = it[textKey];
    sel.appendChild(opt);
  });
}

async function loadApplications() {
  const params = new URLSearchParams();
  const search = document.getElementById('filter-search')?.value.trim();
  if (search) params.append('search', search);
  const status = document.getElementById('filter-status')?.value;
  if (status) params.append('status_id', status);
  const subject = document.getElementById('filter-subject')?.value.trim();
  if (subject) params.append('subject', subject);
  const source = document.getElementById('filter-source')?.value;
  if (source) params.append('source_id', source);
  const manager = document.getElementById('filter-manager')?.value;
  if (manager) params.append('manager_id', manager);
  if (document.getElementById('filter-overdue')?.checked) params.append('overdue_only', 'true');
  params.append('sort_by', document.getElementById('sort-by')?.value || 'created_at');
  params.append('sort_order', document.getElementById('sort-order')?.value || 'desc');
  try {
    allApplications = await api.get(`/applications?${params.toString()}`);
    renderTable();
  } catch (e) { showToast(e.message, 'error'); }
}

function renderTable() {
  const tbody = document.querySelector('#apps-table tbody');
  tbody.innerHTML = '';
  if (!allApplications.length) {
    tbody.innerHTML = '<tr><td colspan="14" style="text-align:center;padding:24px;">Нет заявок</td></tr>';
    return;
  }
  const today = new Date().toISOString().split('T')[0];
  allApplications.forEach(app => {
    const tr = document.createElement('tr');
    const isOverdue = app.next_contact_date < today && app.status_name !== 'Записан на курс' && app.status_name !== 'Отказ';
    let rowClass = '';
    if (app.status_name === 'Новая') rowClass = 'status-new';
    else if (app.status_name === 'Ожидает звонка') rowClass = 'status-waiting';
    else if (app.status_name === 'Записан на курс') rowClass = 'status-success';
    else if (app.status_name === 'Отказ') rowClass = 'status-reject';
    if (isOverdue) rowClass = 'status-overdue';
    tr.className = rowClass;
    tr.innerHTML = `
      <td>${app.application_id}</td><td>${app.created_at}</td><td>${app.student_full_name}</td><td>${app.grade}</td>
      <td>${app.phone}</td><td>${app.email || '-'}</td><td>${app.course_name || '-'}</td><td>${app.source_name || '-'}</td>
      <td><span class="badge badge-${getStatusClass(app.status_name)}">${app.status_name}</span></td>
      <td>${app.manager_name || '-'}</td><td>${app.next_contact_date}</td><td>${app.comment || '-'}</td>
      <td>
        <button class="btn btn-sm btn-secondary" onclick="editApp(${app.application_id})">✏️</button>
        ${currentUser.role_name !== 'Менеджер' ? `<button class="btn btn-sm btn-danger" onclick="deleteApp(${app.application_id})">🗑️</button>` : ''}
      </td>`;
    tbody.appendChild(tr);
  });
}

function getStatusClass(name) {
  const map = { 'Новая':'new','В работе':'default','Ожидает звонка':'waiting','Записан на курс':'success','Отказ':'reject','Просрочена':'overdue' };
  return map[name] || 'default';
}

function setupFilters() {
  ['filter-search','filter-status','filter-subject','filter-source','filter-manager','filter-overdue','sort-by','sort-order'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('change', loadApplications);
  });
  const s = document.getElementById('filter-search');
  if (s) { let t; s.addEventListener('input', () => { clearTimeout(t); t = setTimeout(loadApplications, 300); }); }
}

function resetFilters() {
  document.getElementById('filter-search').value = '';
  document.getElementById('filter-status').value = '';
  document.getElementById('filter-subject').value = '';
  document.getElementById('filter-source').value = '';
  document.getElementById('filter-manager').value = '';
  document.getElementById('filter-overdue').checked = false;
  loadApplications();
}

let editingId = null;
function openModal(app = null) {
  editingId = app ? app.application_id : null;
  document.getElementById('modal-title').textContent = app ? 'Редактировать заявку' : 'Новая заявка';
  document.getElementById('modal-student').value = app ? app.student_full_name : '';
  document.getElementById('modal-grade').value = app ? app.grade : '';
  document.getElementById('modal-parent').value = app ? (app.parent_full_name || '') : '';
  document.getElementById('modal-phone').value = app ? app.phone : '';
  document.getElementById('modal-email').value = app ? (app.email || '') : '';
  document.getElementById('modal-course').value = app ? app.course_id : '';
  document.getElementById('modal-source').value = app ? app.source_id : '';
  document.getElementById('modal-status').value = app ? app.status_id : (statusesList.find(s => s.status_name === 'Новая')?.status_id || '');
  document.getElementById('modal-manager').value = app ? (app.manager_id || '') : '';
  document.getElementById('modal-next-contact').value = app ? app.next_contact_date : '';
  document.getElementById('modal-comment').value = app ? (app.comment || '') : '';
  document.getElementById('modal-overlay').classList.add('open');
}
function closeModal() { document.getElementById('modal-overlay').classList.remove('open'); editingId = null; }

async function saveApp() {
  const data = {
    student_full_name: document.getElementById('modal-student').value.trim(),
    grade: parseInt(document.getElementById('modal-grade').value),
    parent_full_name: document.getElementById('modal-parent').value.trim() || null,
    phone: document.getElementById('modal-phone').value.trim(),
    email: document.getElementById('modal-email').value.trim() || null,
    course_id: parseInt(document.getElementById('modal-course').value),
    source_id: parseInt(document.getElementById('modal-source').value),
    status_id: parseInt(document.getElementById('modal-status').value),
    manager_id: document.getElementById('modal-manager').value ? parseInt(document.getElementById('modal-manager').value) : null,
    next_contact_date: document.getElementById('modal-next-contact').value,
    comment: document.getElementById('modal-comment').value.trim() || null
  };
  try {
    if (editingId) { await api.put(`/applications/${editingId}`, data); showToast('Заявка обновлена'); }
    else { await api.post('/applications', data); showToast('Заявка создана'); }
    closeModal(); loadApplications();
  } catch (e) { showToast(e.message, 'error'); }
}

async function editApp(id) { const app = allApplications.find(a => a.application_id === id); if (app) openModal(app); }
async function deleteApp(id) {
  if (!confirm(`Удалить заявку №${id}?`)) return;
  try { await api.delete(`/applications/${id}`); showToast('Заявка удалена'); loadApplications(); }
  catch (e) { showToast(e.message, 'error'); }
}

document.addEventListener('DOMContentLoaded', initApplications);
