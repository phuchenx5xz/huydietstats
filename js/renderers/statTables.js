function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function buildNormalPreviewSvg(mode) {
  // Compact mathematically accurate standard normal bell curve (z in [-3.4, 3.4])
  const w = 320;
  const h = 112;
  const x0 = 24;
  const x1 = 296;
  const yBase = 84;
  const peak = 58;
  const zMin = -3.4;
  const zMax = 3.4;
  const toX = (z) => x0 + ((z - zMin) / (zMax - zMin)) * (x1 - x0);
  const toY = (z) => yBase - peak * Math.exp(-0.5 * z * z);

  const curvePts = [];
  for (let i = 0; i <= 100; i += 1) {
    const z = zMin + (i / 100) * (zMax - zMin);
    curvePts.push(`${toX(z).toFixed(1)},${toY(z).toFixed(1)}`);
  }

  const shadePath = (a, b) => {
    const pts = [`M ${toX(a).toFixed(1)} ${yBase}`];
    for (let i = 0; i <= 50; i += 1) {
      const z = a + (i / 50) * (b - a);
      pts.push(`L ${toX(z).toFixed(1)} ${toY(z).toFixed(1)}`);
    }
    pts.push(`L ${toX(b).toFixed(1)} ${yBase} Z`);
    return pts.join(' ');
  };

  const xZero = toX(0).toFixed(1);

  if (mode === 'z-half') {
    const xCrit = toX(1.96).toFixed(1);
    return `
      <div class="z-guide-box">
        <svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" class="z-guide-svg" role="img" aria-label="Example: P(0 <= z <= 1.96) = .4750">
          <path d="${shadePath(0, 1.96)}" fill="var(--accent-fill, rgba(37, 99, 235, 0.28))" />
          <polyline points="${curvePts.join(' ')}" fill="none" stroke="currentColor" stroke-width="1.6" />
          <line x1="${x0}" y1="${yBase}" x2="${x1}" y2="${yBase}" stroke="currentColor" stroke-width="1.1" />
          <line x1="${xZero}" y1="${yBase}" x2="${xZero}" y2="${toY(0).toFixed(1)}" stroke="currentColor" stroke-width="1.2" />
          <line x1="${xCrit}" y1="${yBase}" x2="${xCrit}" y2="${toY(1.96).toFixed(1)}" stroke="currentColor" stroke-width="1.3" />
          <text x="${xZero}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" fill="currentColor">0</text>
          <text x="${xCrit}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">1.96</text>
          <text x="${toX(0.92).toFixed(1)}" y="${yBase - 18}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">.4750</text>
          <text x="${w / 2}" y="15" text-anchor="middle" font-size="11" font-weight="600" fill="currentColor">Example: P(0 ≤ z ≤ 1.96) = .4750</text>
        </svg>
      </div>
    `;
  }

  if (mode === 'z-neg') {
    const xCrit = toX(-1.96).toFixed(1);
    return `
      <div class="z-guide-box">
        <svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" class="z-guide-svg" role="img" aria-label="Example: P(z <= -1.96) = .0250">
          <path d="${shadePath(zMin, -1.96)}" fill="var(--accent-fill, rgba(37, 99, 235, 0.28))" />
          <polyline points="${curvePts.join(' ')}" fill="none" stroke="currentColor" stroke-width="1.6" />
          <line x1="${x0}" y1="${yBase}" x2="${x1}" y2="${yBase}" stroke="currentColor" stroke-width="1.1" />
          <line x1="${xZero}" y1="${yBase}" x2="${xZero}" y2="${toY(0).toFixed(1)}" stroke="currentColor" stroke-width="1" stroke-dasharray="3,3" opacity="0.6" />
          <line x1="${xCrit}" y1="${yBase}" x2="${xCrit}" y2="${toY(-1.96).toFixed(1)}" stroke="currentColor" stroke-width="1.3" />
          <text x="${xZero}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" fill="currentColor">0</text>
          <text x="${xCrit}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">-1.96</text>
          <text x="${toX(-2.65).toFixed(1)}" y="${yBase - 14}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">.0250</text>
          <text x="${w / 2}" y="15" text-anchor="middle" font-size="11" font-weight="600" fill="currentColor">Example: P(z ≤ -1.96) = .0250</text>
        </svg>
      </div>
    `;
  }

  const xCrit = toX(1.96).toFixed(1);
  return `
    <div class="z-guide-box">
      <svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" class="z-guide-svg" role="img" aria-label="Example: P(z <= 1.96) = .9750">
        <path d="${shadePath(zMin, 1.96)}" fill="var(--accent-fill, rgba(37, 99, 235, 0.26))" />
        <polyline points="${curvePts.join(' ')}" fill="none" stroke="currentColor" stroke-width="1.6" />
        <line x1="${x0}" y1="${yBase}" x2="${x1}" y2="${yBase}" stroke="currentColor" stroke-width="1.1" />
        <line x1="${xZero}" y1="${yBase}" x2="${xZero}" y2="${toY(0).toFixed(1)}" stroke="currentColor" stroke-width="1" stroke-dasharray="3,3" opacity="0.6" />
        <line x1="${xCrit}" y1="${yBase}" x2="${xCrit}" y2="${toY(1.96).toFixed(1)}" stroke="currentColor" stroke-width="1.3" />
        <text x="${xZero}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" fill="currentColor">0</text>
        <text x="${xCrit}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">1.96</text>
        <text x="${toX(0).toFixed(1)}" y="${yBase - 22}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">.9750</text>
        <text x="${w / 2}" y="15" text-anchor="middle" font-size="11" font-weight="600" fill="currentColor">Example: P(z ≤ 1.96) = .9750</text>
      </svg>
    </div>
  `;
}

function renderZGrid(rows, columns, caption, mode) {
  const headerCells = columns.map((c) => `<th>${escapeHtml(c)}</th>`).join('');
  const bodyRows = rows
    .map(
      (r) =>
        `<tr><th>${escapeHtml(r.z)}</th>${r.vals.map((v) => `<td>${escapeHtml(v)}</td>`).join('')}</tr>`
    )
    .join('');

  return `
    <div class="z-header-row">
      ${buildNormalPreviewSvg(mode)}
      <p class="table-caption">${caption}</p>
    </div>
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

export function renderStatTablesModalHtml(tablesData, activeTab = 'z-half') {
  if (!tablesData) return '';

  const quickBar = (tablesData.zTable?.quickCritical || [])
    .map(
      (q) =>
        `<span class="quick-crit-item"><strong>${escapeHtml(q.conf)}</strong>: z = ${escapeHtml(q.z)}</span>`
    )
    .join('');

  let contentHtml = '';
  if (activeTab === 'z-half') {
    contentHtml = renderZGrid(
      tablesData.zTable.half,
      tablesData.zTable.columns,
      'Diện tích từ 0 đến z: <strong>P(0 ≤ Z ≤ z)</strong> (ví dụ: z = 1.96 → hàng 1.9, cột .06 = <strong>.4750</strong>).',
      'z-half'
    );
  } else if (activeTab === 'z-neg') {
    contentHtml = renderZGrid(
      tablesData.zTable.negative,
      tablesData.zTable.columns,
      'Diện tích đuôi trái <strong>P(Z ≤ z)</strong> với <strong>z ≤ 0</strong> (ví dụ: z = -1.96 → hàng -1.9, cột .06 = <strong>.0250</strong>).',
      'z-neg'
    );
  } else if (activeTab === 'z-pos') {
    contentHtml = renderZGrid(
      tablesData.zTable.positive,
      tablesData.zTable.columns,
      'Diện tích tích lũy <strong>P(Z ≤ z)</strong> với <strong>z ≥ 0</strong> (ví dụ: z = 1.96 → hàng 1.9, cột .06 = <strong>.9750</strong>).',
      'z-pos'
    );
  } else {
    contentHtml = renderTGrid(tablesData.tTable);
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
          <button type="button" class="tab-btn ${activeTab === 'z-half' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-half">
            Bảng Z (0 ≤ z ≤ Z)
          </button>
          <button type="button" class="tab-btn ${activeTab === 'z-neg' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-neg">
            Bảng Z (z ≤ 0)
          </button>
          <button type="button" class="tab-btn ${activeTab === 'z-pos' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-pos">
            Bảng Z (z ≥ 0)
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
