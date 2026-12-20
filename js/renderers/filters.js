function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

export function renderControlsHtml(state, chaptersWithStatus = [], visibleCount = 0) {
  const isChapter = state.mode === 'chapter';
  const chapterOptions = chaptersWithStatus
    .map((ch) => {
      const countLabel = ch.available ? `${ch.questions.length} câu` : 'Đang cập nhật';
      const selected = Number(state.selectedChapter) === Number(ch.chapter) ? 'selected' : '';
      return `<option value="${ch.chapter}" ${selected}>Chapter ${ch.chapter} (${escapeHtml(ch.lecture)}): ${escapeHtml(ch.title)} — ${countLabel}</option>`;
    })
    .join('');

  const countOptions = [10, 15, 20]
    .map(
      (n) =>
        `<option value="${n}" ${Number(state.randomCount) === n ? 'selected' : ''}>${n} câu</option>`
    )
    .join('');

  return `
    <div class="mode-tabs" role="tablist">
      <button type="button" class="tab-btn ${isChapter ? 'active' : ''}" data-action="set-mode" data-mode="chapter">
        Bài tập theo chương
      </button>
      <button type="button" class="tab-btn ${!isChapter ? 'active' : ''}" data-action="set-mode" data-mode="random">
        Luyện ngẫu nhiên (10–20 câu)
      </button>
    </div>

    <div class="filter-row">
      ${
        isChapter
          ? `<div class="control-group">
              <label for="chapter-select">Chương:</label>
              <select id="chapter-select" data-control="chapter">${chapterOptions}</select>
            </div>`
          : `<div class="control-group">
              <label for="random-count-select">Số lượng:</label>
              <select id="random-count-select" data-control="random-count">${countOptions}</select>
              <button type="button" class="btn btn-primary" data-action="reroll-random">
                Bốc bộ câu hỏi mới
              </button>
            </div>`
      }

      <div class="control-group">
        <label for="source-select">Nguồn:</label>
        <select id="source-select" data-control="source">
          <option value="all" ${state.sourceFilter === 'all' ? 'selected' : ''}>Tất cả (Sách + Slide)</option>
          <option value="doane" ${state.sourceFilter === 'doane' ? 'selected' : ''}>Sách Doane</option>
          <option value="slide" ${state.sourceFilter === 'slide' ? 'selected' : ''}>Slide Giảng viên</option>
        </select>
      </div>

      <div class="control-group">
        <label>
          <input type="checkbox" data-control="hard-only" ${state.hardOnly ? 'checked' : ''} />
          Chỉ câu khó (*)
        </label>
      </div>
    </div>

    <div class="summary-bar">
      <span>
        ${
          isChapter
            ? `Đang hiển thị <strong>${visibleCount}</strong> câu hỏi.`
            : `Bộ luyện trộn lẫn: <strong>${visibleCount}</strong> câu từ tất cả các chương (nhãn Chương được ẩn tới khi bấm Xem đáp án).`
        }
      </span>
      ${
        visibleCount > 0
          ? `<button type="button" class="btn btn-outline" data-action="collapse-all">Thu gọn tất cả đáp án</button>`
          : ''
      }
    </div>
  `;
}
