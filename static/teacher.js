const params = new URLSearchParams(window.location.search);
const teacherId = params.get('id');
const mode = params.get('mode') === 'mentor' ? 'mentor' : 'course';
let currentUser = null;
let allReviews = [];
let visibleCount = 10;

if (!teacherId) {
  alert('缺少教师 ID');
  window.location.href = '/';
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

async function loadCurrentUser() {
  const data = await fetchJSON('/api/auth/me');
  currentUser = data.user;
  const status = document.getElementById('authStatus');
  if (!currentUser) {
    status.textContent = '未登录。请回首页登录后再提交评价或互动留言。';
    return false;
  }
  status.textContent = `当前登录：${currentUser.username}（${currentUser.role === 'admin' ? '管理员' : '普通用户'}）`;
  return true;
}

function setupEntryModeUI() {
  const reviewTypeInput = document.getElementById('reviewTypeInput');
  const entryModeText = document.getElementById('entryModeText');
  const switchEntryLink = document.getElementById('switchEntryLink');
  const courseNameWrap = document.getElementById('courseNameWrap');
  const selfGradeWrap = document.getElementById('selfGradeWrap');
  const courseNameInput = document.getElementById('courseNameInput');
  const selfGradeInput = document.getElementById('selfGradeInput');
  const teachingWrap = document.getElementById('teachingScoreWrap');
  const workloadWrap = document.getElementById('workloadScoreWrap');
  const teachingInput = document.querySelector('input[name="teaching_score"]');
  const workloadInput = document.querySelector('input[name="workload_score"]');
  const overallLabelText = document.getElementById('overallScoreLabelText');
  const difficultyLabelText = document.getElementById('difficultyScoreLabelText');

  reviewTypeInput.value = mode;

  if (mode === 'course') {
    entryModeText.textContent = '当前入口：课程评价';
    switchEntryLink.href = `/teacher.html?id=${teacherId}&mode=mentor`;
    switchEntryLink.textContent = '切换到导师评价入口';
    courseNameWrap.style.display = 'block';
    selfGradeWrap.style.display = 'block';
    courseNameInput.required = true;
    selfGradeInput.required = true;
    teachingWrap.style.display = 'none';
    workloadWrap.style.display = 'none';
    teachingInput.required = false;
    workloadInput.required = false;
    teachingInput.value = '';
    workloadInput.value = '';
    overallLabelText.textContent = '课程评价（1-5）';
    difficultyLabelText.textContent = '课程难度（1-5）';
  } else {
    entryModeText.textContent = '当前入口：导师评价';
    switchEntryLink.href = `/teacher.html?id=${teacherId}&mode=course`;
    switchEntryLink.textContent = '切换到课程评价入口';
    courseNameWrap.style.display = 'none';
    selfGradeWrap.style.display = 'none';
    courseNameInput.required = false;
    selfGradeInput.required = false;
    courseNameInput.value = '';
    selfGradeInput.value = '';
    teachingWrap.style.display = 'block';
    workloadWrap.style.display = 'block';
    teachingInput.required = true;
    workloadInput.required = true;
    overallLabelText.textContent = '综合评分（1-5）';
    difficultyLabelText.textContent = '课程难度匹配度（1-5）';
  }
}

async function loadTeacher() {
  const data = await fetchJSON(`/api/teachers/${teacherId}`);
  document.getElementById('teacherName').textContent = data.teacher.name;
  document.getElementById('teacherDept').textContent = data.teacher.department || '';
}

function statsBlock(label, value) {
  return `<div class="metric"><div>${label}</div><div class="value">${value ?? '暂无'}</div></div>`;
}

async function loadStats() {
  const data = await fetchJSON(`/api/teachers/${teacherId}/stats`);
  const s = data.summary || {};
  const dist = (data.distribution || []).map(x => `${x.score}分: ${x.count}`).join(' | ');
  const trend = (data.trend || []).map(x => `${x.month}: ${x.avg_score}(${x.count})`).join(' ; ') || '暂无';
  const keywords = (data.keywords || []).map(k => `${k.word}(${k.count})`).join('、') || '暂无';

  document.getElementById('statsArea').innerHTML = `
    <div class="overview-grid">
      ${statsBlock('评价总数', s.review_count ?? 0)}
      ${statsBlock('课程评价数', s.course_review_count ?? 0)}
      ${statsBlock('导师评价数', s.mentor_review_count ?? 0)}
      ${statsBlock('课程入口均分(0-100)', s.avg_course_self_grade)}
      ${statsBlock('综合均分', s.avg_overall)}
      ${statsBlock('教学均分', s.avg_teaching)}
      ${statsBlock('负担均分', s.avg_workload)}
      ${statsBlock('难度均分', s.avg_difficulty)}
      ${statsBlock('互评留言数', data.engagement?.feedback_count ?? 0)}
      ${statsBlock('互评平均分', data.engagement?.avg_feedback_score)}
    </div>
    <p class="small">评分分布：${dist}</p>
    <p class="small">近月趋势：${trend}</p>
    <p class="small">高频关键词：${keywords}</p>
  `;
}

function feedbackForm(reviewId) {
  return `
    <form class="form-grid" data-feedback-form="${reviewId}">
      <label>打分（1-5）<input class="input" type="number" min="1" max="5" name="score" required /></label>
      <label>匿名昵称（可选）<input class="input" name="nickname" placeholder="默认使用账号名" /></label>
      <label class="span-2">留言<textarea class="input" rows="2" name="message" required></textarea></label>
      <button class="btn secondary span-2" type="submit">提交留言与打分</button>
    </form>
    <div class="small" id="feedback-msg-${reviewId}"></div>
    <div id="feedback-list-${reviewId}" class="stack" style="margin-top:8px;"></div>
  `;
}

async function loadFeedback(reviewId) {
  const data = await fetchJSON(`/api/reviews/${reviewId}/feedback`);
  const root = document.getElementById(`feedback-list-${reviewId}`);
  if (!root) return;

  if (!data.feedback.length) {
    root.innerHTML = '<div class="small">暂无留言互动</div>';
    return;
  }

  root.innerHTML = data.feedback.map(f => `
    <div class="feedback-item">
      <div class="review-head">
        <strong>${f.nickname}</strong>
        <span class="badge">互动分 ${f.score}</span>
      </div>
      <p>${f.message}</p>
      <div class="small">${f.created_at}</div>
    </div>
  `).join('');
}

function reviewTypeLabel(review) {
  if (review.review_type === 'course') {
    return `课程评价：${review.course_name || '未命名课程'} | 自己均分 ${review.self_grade ?? '暂无'}`;
  }
  return '导师评价';
}

function scoreLine(review) {
  if (review.review_type === 'course') {
    return `课程评价 ${review.overall_score} | 课程难度 ${review.difficulty_score}`;
  }
  return `教学 ${review.teaching_score} | 负担 ${review.workload_score} | 难度 ${review.difficulty_score}`;
}

function adminDeleteButton(reviewId) {
  if (!currentUser || currentUser.role !== 'admin') {
    return '';
  }
  return `<button class="btn danger" data-delete-review="${reviewId}" type="button">删除评价</button>`;
}

function getFilteredReviews() {
  const sort = document.getElementById('reviewSort').value;
  const keyword = document.getElementById('reviewKeyword').value.trim();

  const filtered = allReviews.filter(r => {
    const modeMatch = r.review_type === mode;
    const keywordMatch = !keyword || r.comment.includes(keyword) || (r.course_name || '').includes(keyword) || r.nickname.includes(keyword);
    return modeMatch && keywordMatch;
  });

  filtered.sort((a, b) => {
    if (sort === 'score_desc') return b.overall_score - a.overall_score;
    if (sort === 'score_asc') return a.overall_score - b.overall_score;
    return String(b.created_at).localeCompare(String(a.created_at));
  });

  return filtered;
}

async function renderReviews() {
  const root = document.getElementById('reviewList');
  const countHint = document.getElementById('reviewCountHint');
  const loadMoreBtn = document.getElementById('loadMoreBtn');
  const filtered = getFilteredReviews();
  const displayList = filtered.slice(0, visibleCount);

  countHint.textContent = `${mode === 'course' ? '课程评价' : '导师评价'}：筛选后 ${filtered.length} 条，当前展示 ${displayList.length} 条`;
  loadMoreBtn.style.display = filtered.length > visibleCount ? 'inline-block' : 'none';

  if (!displayList.length) {
    root.innerHTML = '<p class="small">暂无符合条件的评价。</p>';
    return;
  }

  root.innerHTML = displayList.map(r => `
    <article class="review-item">
      <div class="review-head">
        <strong>${r.nickname}</strong>
        <span class="badge">综合 ${r.overall_score} 分</span>
      </div>
      <div class="small">${reviewTypeLabel(r)}</div>
      <p>${r.comment}</p>
      <div class="small">${scoreLine(r)}</div>
      <div class="small">互评数 ${r.feedback_count} | 互评均分 ${r.feedback_avg_score ?? '暂无'} | ${r.created_at}</div>
      <p>${adminDeleteButton(r.id)}</p>
      ${feedbackForm(r.id)}
    </article>
  `).join('');

  for (const r of displayList) {
    await loadFeedback(r.id);
  }

  document.querySelectorAll('[data-feedback-form]').forEach(form => {
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const reviewId = form.getAttribute('data-feedback-form');
      const fd = new FormData(form);
      const payload = Object.fromEntries(fd.entries());
      payload.score = Number(payload.score);
      const msg = document.getElementById(`feedback-msg-${reviewId}`);
      msg.textContent = '提交中...';

      try {
        await fetchJSON(`/api/reviews/${reviewId}/feedback`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        msg.textContent = '提交成功';
        form.reset();
        await fetchReviews();
        await loadStats();
      } catch (err) {
        msg.textContent = err.message;
      }
    });
  });

  document.querySelectorAll('[data-delete-review]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const reviewId = btn.getAttribute('data-delete-review');
      if (!confirm('确认删除这条评价吗？')) return;
      try {
        await fetchJSON(`/api/admin/reviews/${reviewId}`, { method: 'DELETE' });
        await fetchReviews();
        await loadStats();
      } catch (err) {
        alert(err.message);
      }
    });
  });
}

async function fetchReviews() {
  const data = await fetchJSON(`/api/teachers/${teacherId}/reviews`);
  allReviews = data.reviews || [];
  await renderReviews();
}

function bindReviewControls() {
  document.getElementById('reviewSort').addEventListener('change', async () => {
    visibleCount = 10;
    await renderReviews();
  });

  document.getElementById('reviewKeyword').addEventListener('input', async () => {
    visibleCount = 10;
    await renderReviews();
  });

  document.getElementById('loadMoreBtn').addEventListener('click', async () => {
    visibleCount += 10;
    await renderReviews();
  });
}

function bindReviewForm() {
  const form = document.getElementById('reviewForm');
  const msg = document.getElementById('reviewMsg');

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData(form);
    const payload = Object.fromEntries(fd.entries());
    payload.overall_score = Number(payload.overall_score);
    payload.difficulty_score = Number(payload.difficulty_score);

    if (mode === 'course') {
      payload.self_grade = Number(payload.self_grade);
      delete payload.teaching_score;
      delete payload.workload_score;
    } else {
      payload.teaching_score = Number(payload.teaching_score);
      payload.workload_score = Number(payload.workload_score);
    }

    msg.textContent = '提交中...';
    try {
      await fetchJSON(`/api/teachers/${teacherId}/reviews`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      msg.textContent = '提交成功，感谢反馈';
      form.reset();
      visibleCount = 10;
      setupEntryModeUI();
      await fetchReviews();
      await loadStats();
    } catch (err) {
      msg.textContent = err.message;
    }
  });
}

async function main() {
  const ok = await loadCurrentUser();
  if (!ok) {
    alert('请先登录');
    window.location.href = '/';
    return;
  }

  setupEntryModeUI();
  await loadTeacher();
  bindReviewControls();
  bindReviewForm();
  await loadStats();
  await fetchReviews();
}

main().catch(err => {
  alert(err.message || '加载失败');
});
