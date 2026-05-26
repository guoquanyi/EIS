let allTeachers = [];
let currentUser = null;
let activeEntryMode = 'course';

function setProtectedVisible(visible) {
  const block = document.getElementById('protectedContent');
  block.style.display = visible ? 'block' : 'none';
}

function updateEntryUI() {
  const courseBtn = document.getElementById('entryCourseBtn');
  const mentorBtn = document.getElementById('entryMentorBtn');
  const hint = document.getElementById('entryHint');
  const title = document.getElementById('teacherListTitle');
  const courseSearchInput = document.getElementById('courseSearchInput');

  if (activeEntryMode === 'course') {
    courseBtn.className = 'btn';
    mentorBtn.className = 'btn secondary';
    hint.textContent = '课程评价：选择老师后，填写课程名称、自己均分、课程评价和课程难度。';
    title.textContent = '课程评价老师列表';
    courseSearchInput.style.display = 'block';
  } else {
    courseBtn.className = 'btn secondary';
    mentorBtn.className = 'btn';
    hint.textContent = '导师评价：选择老师后，填写导师相关评价。';
    title.textContent = '导师评价老师列表';
    courseSearchInput.style.display = 'none';
    courseSearchInput.value = '';
  }
}

async function fetchJSON(url, options) {
  const merged = {
    cache: 'no-store',
    ...options,
  };
  const res = await fetch(url, merged);
  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.error || '请求失败');
  }
  return data;
}

function isAdmin() {
  return !!currentUser && currentUser.role === 'admin';
}

function setAdminInfoVisible(visible) {
  document.getElementById('adminInfoBtn').style.display = visible ? 'inline-block' : 'none';
  if (!visible) {
    document.getElementById('adminInfoDrawer').style.display = 'none';
  }
}

async function loadCurrentUser() {
  const data = await fetchJSON('/api/auth/me');
  currentUser = data.user;
  const status = document.getElementById('authStatus');
  const adminPanel = document.getElementById('adminPanel');

  if (!currentUser) {
    status.textContent = '请先登录，登录后才可查看教师评价与提交评价。';
    adminPanel.style.display = 'none';
    setProtectedVisible(false);
    setAdminInfoVisible(false);
    return false;
  }

  status.textContent = `当前登录：${currentUser.username}（${isAdmin() ? '管理员' : '普通用户'}）`;
  setProtectedVisible(true);
  adminPanel.style.display = isAdmin() ? 'block' : 'none';
  setAdminInfoVisible(isAdmin());
  return true;
}

async function loadOverview() {
  const data = await fetchJSON('/api/overview');

  const top = data.top_teacher
    ? `${data.top_teacher.name} (${data.top_teacher.avg_score} 分)`
    : '暂无';

  document.getElementById('overview').innerHTML = `
    <div class="metric"><div>教师总数</div><div class="value">${data.teacher_count}</div></div>
    <div class="metric"><div>评价总数</div><div class="value">${data.review_count}</div></div>
    <div class="metric"><div>平台均分</div><div class="value">${data.avg_overall_score ?? '暂无'}</div></div>
    <div class="metric"><div>当前高分教师</div><div class="value" style="font-size:16px;">${top}</div></div>
  `;
}

function adminTeacherControls(teacherId) {
  if (!isAdmin() || activeEntryMode !== 'course') {
    return '';
  }
  return `
    <div class="row-gap" style="margin-top:8px;">
      <button class="btn danger" data-delete-teacher="${teacherId}" type="button">删除老师</button>
    </div>
  `;
}

function renderTeachers(list) {
  const root = document.getElementById('teacherList');
  const countHint = document.getElementById('teacherCountHint');
  countHint.textContent = `当前显示 ${list.length} 位老师（总计 ${allTeachers.length} 位）`;

  if (!list.length) {
    root.innerHTML = '<p class="small">未找到匹配老师</p>';
    return;
  }

  const enterLabel = activeEntryMode === 'course' ? '进入课程评价' : '进入导师评价';
  root.innerHTML = list.map(t => `
    <article class="teacher-card">
      <h3>${t.name}</h3>
      <div class="meta">${t.department || ''}</div>
      <div class="meta">评价数：${t.review_count}</div>
      <div class="meta">均分：${t.avg_score ?? '暂无'}</div>
      ${activeEntryMode === 'course' ? `<div class="small">已有课程：${(t.course_names_list || []).slice(0, 3).join('、') || '暂无'}</div>` : ''}
      <p><a href="/teacher.html?id=${t.id}&mode=${activeEntryMode}"><button class="btn">${enterLabel}</button></a></p>
      ${adminTeacherControls(t.id)}
    </article>
  `).join('');

  if (isAdmin() && activeEntryMode === 'course') {
    document.querySelectorAll('[data-delete-teacher]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const teacherId = btn.getAttribute('data-delete-teacher');
        if (!confirm('确认删除该老师？该老师的评价也会被删除。')) {
          return;
        }
        try {
          await fetchJSON(`/api/admin/teachers/${teacherId}`, { method: 'DELETE' });
          await Promise.all([loadTeachers(), loadOverview()]);
        } catch (err) {
          alert(err.message);
        }
      });
    });
  }
}

function populateDepartmentFilter() {
  const select = document.getElementById('deptFilter');
  const departments = Array.from(new Set(allTeachers.map(t => t.department).filter(Boolean)));
  select.innerHTML = '<option value="">全部部门</option>' + departments.map(d => `<option value="${d}">${d}</option>`).join('');
}

function applyTeacherFilters() {
  const key = document.getElementById('searchInput').value.trim();
  const dept = document.getElementById('deptFilter').value;
  const courseKey = document.getElementById('courseSearchInput').value.trim();

  const filtered = allTeachers.filter(t => {
    const matchName = !key || t.name.includes(key);
    const matchDept = !dept || t.department === dept;
    if (activeEntryMode !== 'course' || !courseKey) {
      return matchName && matchDept;
    }
    const courses = t.course_names_list || [];
    const matchCourse = courses.some(c => c.includes(courseKey));
    return matchName && matchDept && matchCourse;
  });

  renderTeachers(filtered);
}

async function loadTeachers() {
  const data = await fetchJSON('/api/teachers');
  allTeachers = (data.teachers || []).map(t => ({
    ...t,
    course_names_list: (t.course_names || '')
      .split(',')
      .map(x => x.trim())
      .filter(Boolean),
  }));
  populateDepartmentFilter();
  applyTeacherFilters();
}

function bindFilters() {
  const input = document.getElementById('searchInput');
  const select = document.getElementById('deptFilter');
  const courseInput = document.getElementById('courseSearchInput');
  input.addEventListener('input', applyTeacherFilters);
  select.addEventListener('change', applyTeacherFilters);
  courseInput.addEventListener('input', applyTeacherFilters);
}

function bindEntrySwitch() {
  const courseBtn = document.getElementById('entryCourseBtn');
  const mentorBtn = document.getElementById('entryMentorBtn');

  courseBtn.addEventListener('click', () => {
    activeEntryMode = 'course';
    updateEntryUI();
    applyTeacherFilters();
  });

  mentorBtn.addEventListener('click', () => {
    activeEntryMode = 'mentor';
    updateEntryUI();
    applyTeacherFilters();
  });

  updateEntryUI();
}

function renderDrawerReviews(list) {
  const root = document.getElementById('drawerReviewList');
  if (!list.length) {
    root.innerHTML = '<p class="small">暂无评价信息</p>';
    return;
  }

  root.innerHTML = list.map(r => `
    <article class="review-item ${r.is_suspicious ? 'suspicious' : ''}">
      <div class="review-head">
        <strong>${r.teacher_name}</strong>
        <span class="badge">${r.review_type === 'course' ? '课程' : '导师'} 评价</span>
      </div>
      <div class="small">${r.course_name ? `课程：${r.course_name} | ` : ''}${r.nickname} | ${r.created_at}</div>
      <p>${r.comment}</p>
      <div class="small">综合分 ${r.overall_score}${r.self_grade != null ? ` | 自己均分 ${r.self_grade}` : ''}${r.is_suspicious ? ' | 当前状态：黄标存疑' : ''}</div>
      <div class="row-gap" style="margin-top:8px;">
        <button class="btn danger" data-admin-delete-review="${r.id}" type="button">删除</button>
        <button class="btn warn" data-admin-flag-review="${r.id}" data-flagged="${r.is_suspicious}" type="button">${r.is_suspicious ? '取消黄标' : '黄标（存疑）'}</button>
      </div>
    </article>
  `).join('');

  document.querySelectorAll('[data-admin-delete-review]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const reviewId = btn.getAttribute('data-admin-delete-review');
      if (!confirm('确认删除这条评价吗？')) {
        return;
      }
      try {
        await fetchJSON(`/api/admin/reviews/${reviewId}`, { method: 'DELETE' });
        await Promise.all([loadAdminReviewFeed(), loadOverview(), loadTeachers()]);
      } catch (err) {
        alert(err.message);
      }
    });
  });

  document.querySelectorAll('[data-admin-flag-review]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const reviewId = btn.getAttribute('data-admin-flag-review');
      const currentlyFlagged = btn.getAttribute('data-flagged') === '1';
      try {
        await fetchJSON(`/api/admin/reviews/${reviewId}/flag`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ flagged: !currentlyFlagged })
        });
        await loadAdminReviewFeed();
      } catch (err) {
        alert(err.message);
      }
    });
  });
}

async function loadAdminReviewFeed() {
  if (!isAdmin()) {
    return;
  }
  const data = await fetchJSON('/api/admin/reviews/recent');
  renderDrawerReviews(data.reviews || []);
}

function bindAdminInfoDrawer() {
  const btn = document.getElementById('adminInfoBtn');
  const drawer = document.getElementById('adminInfoDrawer');
  const closeBtn = document.getElementById('closeDrawerBtn');

  btn.addEventListener('click', async () => {
    if (!isAdmin()) {
      return;
    }
    drawer.style.display = 'block';
    await loadAdminReviewFeed();
  });

  closeBtn.addEventListener('click', () => {
    drawer.style.display = 'none';
  });
}

function bindAuthForms() {
  const loginForm = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');
  const logoutBtn = document.getElementById('logoutBtn');
  const authMsg = document.getElementById('authMsg');

  loginForm.addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData(loginForm);
    const payload = Object.fromEntries(fd.entries());
    authMsg.textContent = '登录中...';
    try {
      await fetchJSON('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      authMsg.textContent = '登录成功';
      const ok = await loadCurrentUser();
      if (ok) {
        await Promise.all([loadOverview(), loadTeachers()]);
      }
    } catch (err) {
      authMsg.textContent = err.message;
    }
  });

  registerForm.addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData(registerForm);
    const payload = Object.fromEntries(fd.entries());
    authMsg.textContent = '注册中...';
    try {
      await fetchJSON('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      authMsg.textContent = '注册成功，请用普通用户登录';
      registerForm.reset();
    } catch (err) {
      authMsg.textContent = err.message;
    }
  });

  logoutBtn.addEventListener('click', async () => {
    authMsg.textContent = '退出中...';
    try {
      await fetchJSON('/api/auth/logout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}'
      });
      authMsg.textContent = '已退出登录';
      await loadCurrentUser();
      document.getElementById('teacherList').innerHTML = '';
      document.getElementById('overview').innerHTML = '';
      document.getElementById('teacherCountHint').textContent = '';
      document.getElementById('drawerReviewList').innerHTML = '';
      allTeachers = [];
    } catch (err) {
      authMsg.textContent = err.message;
    }
  });
}

function bindAdminForm() {
  const form = document.getElementById('addTeacherForm');
  const msg = document.getElementById('adminMsg');

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData(form);
    const payload = Object.fromEntries(fd.entries());
    msg.textContent = '提交中...';
    try {
      await fetchJSON('/api/admin/teachers', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      msg.textContent = '增补成功';
      form.reset();
      await loadTeachers();
      await loadOverview();
    } catch (err) {
      msg.textContent = err.message;
    }
  });
}

async function main() {
  bindAuthForms();
  bindFilters();
  bindEntrySwitch();
  bindAdminInfoDrawer();
  bindAdminForm();
  const ok = await loadCurrentUser();
  if (ok) {
    await Promise.all([loadOverview(), loadTeachers()]);
  }
}

main().catch(err => {
  alert(err.message || '加载失败');
});
