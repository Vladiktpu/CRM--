let allCourses = [];

async function initCourses() {
  if (!requireAuth()) return;
  await loadCurrentUser();
  await loadCourses();
  if (currentUser.role_name === 'Администратор') {
    document.getElementById('btn-create-course').classList.remove('hidden');
  }
}

async function loadCourses() {
  try { allCourses = await api.get('/courses'); renderCourses(); }
  catch (e) { showToast(e.message, 'error'); }
}

function renderCourses() {
  const tbody = document.querySelector('#courses-table tbody');
  tbody.innerHTML = '';
  if (!allCourses.length) { tbody.innerHTML = '<tr><td colspan="9" style="text-align:center;padding:24px;">Нет курсов</td></tr>'; return; }
  allCourses.forEach(c => {
    const tr = document.createElement('tr');
    const noSeats = c.free_seats === 0;
    tr.innerHTML = `
      <td>${c.course_name}</td><td>${c.subject}</td><td>${c.exam_type}</td><td>${c.grade}</td>
      <td>${c.format}</td><td>${c.price} ₽</td><td>${c.start_date}</td>
      <td class="${noSeats ? 'no-seats' : ''}">${c.free_seats}</td>
      <td class="admin-only hidden">
        <button class="btn btn-sm btn-secondary" onclick="editCourse(${c.course_id})">✏️</button>
        <button class="btn btn-sm btn-danger" onclick="deleteCourse(${c.course_id})">🗑️</button>
      </td>`;
    tbody.appendChild(tr);
  });
}

let editingCourseId = null;
function openCourseModal(course = null) {
  editingCourseId = course ? course.course_id : null;
  document.getElementById('cmodal-title').textContent = course ? 'Редактировать курс' : 'Новый курс';
  document.getElementById('modal-cname').value = course ? course.course_name : '';
  document.getElementById('modal-csubject').value = course ? course.subject : '';
  document.getElementById('modal-ctype').value = course ? course.exam_type : 'ОГЭ';
  document.getElementById('modal-cgrade').value = course ? course.grade : '';
  document.getElementById('modal-cformat').value = course ? course.format : 'Онлайн';
  document.getElementById('modal-cprice').value = course ? course.price : '';
  document.getElementById('modal-cstart').value = course ? course.start_date : '';
  document.getElementById('modal-cseats').value = course ? course.free_seats : '';
  document.getElementById('modal-overlay-course').classList.add('open');
}
function closeCourseModal() { document.getElementById('modal-overlay-course').classList.remove('open'); editingCourseId = null; }

async function saveCourse() {
  const data = {
    course_name: document.getElementById('modal-cname').value.trim(),
    subject: document.getElementById('modal-csubject').value.trim(),
    exam_type: document.getElementById('modal-ctype').value,
    grade: parseInt(document.getElementById('modal-cgrade').value),
    format: document.getElementById('modal-cformat').value,
    price: parseFloat(document.getElementById('modal-cprice').value),
    start_date: document.getElementById('modal-cstart').value,
    free_seats: parseInt(document.getElementById('modal-cseats').value),
    is_active: true
  };
  try {
    if (editingCourseId) { await api.put(`/courses/${editingCourseId}`, data); showToast('Курс обновлен'); }
    else { await api.post('/courses', data); showToast('Курс создан'); }
    closeCourseModal(); loadCourses();
  } catch (e) { showToast(e.message, 'error'); }
}

async function editCourse(id) { const c = allCourses.find(x => x.course_id === id); if (c) openCourseModal(c); }
async function deleteCourse(id) {
  if (!confirm('Удалить курс?')) return;
  try { await api.delete(`/courses/${id}`); showToast('Курс удален'); loadCourses(); }
  catch (e) { showToast(e.message, 'error'); }
}

document.addEventListener('DOMContentLoaded', initCourses);
