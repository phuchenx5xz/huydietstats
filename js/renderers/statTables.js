function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function renderZGrid(rows, columns, caption) {
  const headerCells = columns.map((c) => `<th>${escapeHtml(c)}</th>`).join('');
  const bodyRows = rows
    .map(
      (r) =>
        `<tr><th>${escapeHtml(r.z)}</th>${r.vals.map((v) => `<td>${escapeHtml(v)}</td>`).join('')}</tr>`
    )
    .join('');

  return `
    <p class="table-caption">${caption}</p>
    <div class="stat-table-scroll">
      <table class="stat-lookup-table">
        <thead>
          <tr><th>z</th>${headerCells}</tr>
        </thead>
        <tbody>${bodyRows}</tbody>
      </table>
    </div>
  `;
}

function renderTGrid(tTable) {
  const bodyRows = tTable.rows
    .map(
      (r) =>
        `<tr><th>${escapeHtml(r.df)}</th>${r.vals.map((v) => `<td>${escapeHtml(v)}</td>`).join('')}</tr>`
    )
    .join('');

  return `
    <p class="table-caption">Giá trị tới hạn <strong>t<sub>α, df</sub></strong> (diện tích đuôi phải = α). Dùng cột tương ứng với mức tin cậy (2 đuôi) hoặc mức ý nghĩa 1 đuôi.</p>
    <div class="stat-table-scroll">
      <table class="stat-lookup-table">
        <thead>
          <tr>
            <th>Độ tin cậy (CI)</th>
            ${tTable.confLevels.map((c) => `<th>${escapeHtml(c)}</th>`).join('')}
          </tr>
          <tr>
            <th>1 đuôi (α)</th>
            ${tTable.oneTailAlphas.map((a) => `<th>${escapeHtml(a)}</th>`).join('')}
          </tr>
          <tr>
            <th>df \\ 2 đuôi (α)</th>
            ${tTable.twoTailAlphas.map((a) => `<th>${escapeHtml(a)}</th>`).join('')}
          </tr>
        </thead>
        <tbody>${bodyRows}</tbody>
      </table>
    </div>
  `;
}

export function renderStatTablesModalHtml(tablesData, activeTab = 'z-pos') {
  if (!tablesData) return '';

  const quickBar = (tablesData.zTable?.quickCritical || [])
    .map(
      (q) =>
        `<span class="quick-crit-item"><strong>${escapeHtml(q.conf)}</strong>: z = ${escapeHtml(q.z)}</span>`
    )
    .join('');

  let contentHtml = '';
  if (activeTab === 'z-neg') {
    contentHtml = renderZGrid(
      tablesData.zTable.negative,
      tablesData.zTable.columns,
      'Diện tích tích lũy <strong>P(Z ≤ z)</strong> cho các giá trị <strong>z ≤ 0</strong> (ví dụ: z = -1.96 → hàng -1.9, cột .06 = 0.0250).'
    );
  } else if (activeTab === 't') {
    contentHtml = renderTGrid(tablesData.tTable);
  } else {
    contentHtml = renderZGrid(
      tablesData.zTable.positive,
      tablesData.zTable.columns,
      'Diện tích tích lũy <strong>P(Z ≤ z)</strong> cho các giá trị <strong>z ≥ 0</strong> (ví dụ: z = 1.96 → hàng 1.9, cột .06 = 0.9750).'
    );
  }

  return `
    <div class="modal-backdrop" data-action="close-tables" role="dialog" aria-modal="true" aria-label="Bảng tra Z và t">
      <div class="modal-dialog" data-modal-dialog="true">
        <div class="modal-header">
          <div>
            <h2 class="modal-title">Bảng tra Thống kê (Z &amp; t)</h2>
            <div class="quick-crit-bar">${quickBar}</div>
          </div>
          <button type="button" class="btn btn-outline" data-action="close-tables" aria-label="Đóng bảng tra">
            Đóng (Esc)
          </button>
        </div>

        <div class="mode-tabs modal-tabs" role="tablist">
          <button type="button" class="tab-btn ${activeTab === 'z-pos' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-pos">
            Bảng Z (z ≥ 0)
          </button>
          <button type="button" class="tab-btn ${activeTab === 'z-neg' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-neg">
            Bảng Z (z ≤ 0)
          </button>
          <button type="button" class="tab-btn ${activeTab === 't' ? 'active' : ''}" data-action="set-table-tab" data-tab="t">
            Bảng t (Student's t)
          </button>
        </div>

        <div class="modal-body">
          ${contentHtml}
        </div>
      </div>
    </div>
  `;
}
