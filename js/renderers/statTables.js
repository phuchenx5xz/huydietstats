function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function buildCurveSvg(mode) {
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

  if (mode === 't') {
    const xCrit = toX(1.75).toFixed(1);
    return `
      <div class="z-guide-box">
        <svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" class="z-guide-svg" role="img" aria-label="Student t upper tail area alpha">
          <path d="${shadePath(1.75, zMax)}" fill="var(--accent-fill, rgba(37, 99, 235, 0.28))" />
          <polyline points="${curvePts.join(' ')}" fill="none" stroke="currentColor" stroke-width="1.6" />
          <line x1="${x0}" y1="${yBase}" x2="${x1}" y2="${yBase}" stroke="currentColor" stroke-width="1.1" />
          <line x1="${xZero}" y1="${yBase}" x2="${xZero}" y2="${toY(0).toFixed(1)}" stroke="currentColor" stroke-width="1" stroke-dasharray="3,3" opacity="0.6" />
          <line x1="${xCrit}" y1="${yBase}" x2="${xCrit}" y2="${toY(1.75).toFixed(1)}" stroke="currentColor" stroke-width="1.3" />
          <text x="${xZero}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" fill="currentColor">0</text>
          <text x="${xCrit}" y="${yBase + 15}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">t</text>
          <text x="${toX(2.45).toFixed(1)}" y="${yBase - 14}" text-anchor="middle" font-size="10.5" font-weight="600" fill="currentColor">α (1-tail)</text>
          <text x="${w / 2}" y="15" text-anchor="middle" font-size="11" font-weight="600" fill="currentColor">Appendix D: Student's t Critical Values</text>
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

function renderBinomialGrid(binomData, selectedN = '10') {
  const nKey = binomData.tables[selectedN] ? selectedN : binomData.ns[0];
  const rows = binomData.tables[nKey] || [];
  const nOptions = binomData.ns
    .map((n) => `<option value="${escapeHtml(n)}" ${n === nKey ? 'selected' : ''}>n = ${escapeHtml(n)}</option>`)
    .join('');

  return `
    <div class="filter-row" style="margin-bottom: 8px;">
      <div class="control-group">
        <label for="binom-n-select">Chọn số phép thử (n):</label>
        <select id="binom-n-select" data-table-control="binom-n">${nOptions}</select>
      </div>
      <span class="table-caption" style="margin: 0;">Appendix A — Xác suất nhị thức <strong>P(X = x)</strong> (Ví dụ: n = 10, π = .30, x = 3 → <strong>.2668</strong>).</span>
    </div>
    <div class="stat-table-scroll">
      <table class="stat-lookup-table">
        <thead>
          <tr><th>x \\ π</th>${binomData.pis.map((p) => `<th>${escapeHtml(p)}</th>`).join('')}</tr>
        </thead>
        <tbody>
          ${rows
            .map(
              (r) =>
                `<tr><th>${escapeHtml(r.x)}</th>${r.vals.map((v) => `<td>${escapeHtml(v)}</td>`).join('')}</tr>`
            )
            .join('')}
        </tbody>
      </table>
    </div>
  `;
}

function renderPoissonGrid(poissonData, selectedGroupIdx = 0) {
  const groups = poissonData.groups || [];
  const idx = selectedGroupIdx >= 0 && selectedGroupIdx < groups.length ? selectedGroupIdx : 0;
  const grp = groups[idx];
  const options = groups
    .map((g, i) => `<option value="${i}" ${i === idx ? 'selected' : ''}>λ từ ${escapeHtml(g.label)}</option>`)
    .join('');

  return `
    <div class="filter-row" style="margin-bottom: 8px;">
      <div class="control-group">
        <label for="poisson-grp-select">Chọn khoảng λ:</label>
        <select id="poisson-grp-select" data-table-control="poisson-group">${options}</select>
      </div>
      <span class="table-caption" style="margin: 0;">Appendix B — Xác suất Poisson <strong>P(X = x | λ)</strong> (Example: <strong>P(X = 3 | λ = 2.3) = .2033</strong>).</span>
    </div>
    <div class="stat-table-scroll">
      <table class="stat-lookup-table">
        <thead>
          <tr><th>x \\ λ</th>${grp.lambdas.map((l) => `<th>${escapeHtml(l)}</th>`).join('')}</tr>
        </thead>
        <tbody>
          ${grp.rows
            .map(
              (r) =>
                `<tr><th>${escapeHtml(r.x)}</th>${r.vals.map((v) => `<td>${escapeHtml(v)}</td>`).join('')}</tr>`
            )
            .join('')}
        </tbody>
      </table>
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
      ${buildCurveSvg(mode)}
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
    <div class="z-header-row">
      ${buildCurveSvg('t')}
      <p class="table-caption">Appendix D — Giá trị tới hạn <strong>t<sub>α, df</sub></strong> cho từng bậc tự do <strong>d.f.</strong> (1 đến 50, 55–100, 120 và ∞) đúng chuẩn giáo trình Doane.</p>
    </div>
    <div class="stat-table-scroll">
      <table class="stat-lookup-table">
        <thead>
          <tr>
            <th>Confidence Level</th>
            ${tTable.confLevels.map((c) => `<th>${escapeHtml(c)}</th>`).join('')}
          </tr>
          <tr>
            <th>Two-Tailed (α)</th>
            ${tTable.twoTailAlphas.map((a) => `<th>${escapeHtml(a)}</th>`).join('')}
          </tr>
          <tr>
            <th>d.f. \\ One-Tailed (α)</th>
            ${tTable.oneTailAlphas.map((a) => `<th>${escapeHtml(a)}</th>`).join('')}
          </tr>
        </thead>
        <tbody>${bodyRows}</tbody>
      </table>
    </div>
  `;
}

export function renderStatTablesModalHtml(
  tablesData,
  activeTab = 'z-half',
  { binomN = '10', poissonGroup = 2 } = {}
) {
  if (!tablesData) return '';

  const quickBar = (tablesData.zTable?.quickCritical || [])
    .map(
      (q) =>
        `<span class="quick-crit-item"><strong>${escapeHtml(q.conf)}</strong>: z = ${escapeHtml(q.z)}</span>`
    )
    .join('');

  let contentHtml = '';
  if (activeTab === 'binom') {
    contentHtml = renderBinomialGrid(tablesData.binomial, binomN);
  } else if (activeTab === 'poisson') {
    contentHtml = renderPoissonGrid(tablesData.poisson, poissonGroup);
  } else if (activeTab === 'z-half') {
    contentHtml = renderZGrid(
      tablesData.zTable.half,
      tablesData.zTable.columns,
      'Appendix C-1 — Diện tích từ 0 đến z: <strong>P(0 ≤ Z ≤ z)</strong> (z từ 0.00 đến 3.79).',
      'z-half'
    );
  } else if (activeTab === 'z-neg') {
    contentHtml = renderZGrid(
      tablesData.zTable.negative,
      tablesData.zTable.columns,
      'Appendix C-2 (trái) — Diện tích tích lũy <strong>P(Z ≤ z)</strong> cho <strong>z ≤ 0</strong> (z từ -3.79 đến 0.00).',
      'z-neg'
    );
  } else if (activeTab === 'z-pos') {
    contentHtml = renderZGrid(
      tablesData.zTable.positive,
      tablesData.zTable.columns,
      'Appendix C-2 (phải) — Diện tích tích lũy <strong>P(Z ≤ z)</strong> cho <strong>z ≥ 0</strong> (z từ 0.00 đến 3.79).',
      'z-pos'
    );
  } else {
    contentHtml = renderTGrid(tablesData.tTable);
  }

  return `
    <div class="modal-backdrop" data-action="close-tables" role="dialog" aria-modal="true" aria-label="Bảng tra thống kê Appendix A–D">
      <div class="modal-dialog" data-modal-dialog="true">
        <div class="modal-header">
          <div>
            <h2 class="modal-title">Bảng tra Thống kê — Doane Appendix A–D</h2>
            <div class="quick-crit-bar">${quickBar}</div>
          </div>
          <button type="button" class="btn btn-outline" data-action="close-tables" aria-label="Đóng bảng tra">
            Đóng (Esc)
          </button>
        </div>

        <div class="mode-tabs modal-tabs" role="tablist">
          <button type="button" class="tab-btn ${activeTab === 'binom' ? 'active' : ''}" data-action="set-table-tab" data-tab="binom">
            A: Binomial
          </button>
          <button type="button" class="tab-btn ${activeTab === 'poisson' ? 'active' : ''}" data-action="set-table-tab" data-tab="poisson">
            B: Poisson
          </button>
          <button type="button" class="tab-btn ${activeTab === 'z-half' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-half">
            C-1: Z (0 ≤ z ≤ Z)
          </button>
          <button type="button" class="tab-btn ${activeTab === 'z-neg' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-neg">
            C-2: Z (z ≤ 0)
          </button>
          <button type="button" class="tab-btn ${activeTab === 'z-pos' ? 'active' : ''}" data-action="set-table-tab" data-tab="z-pos">
            C-2: Z (z ≥ 0)
          </button>
          <button type="button" class="tab-btn ${activeTab === 't' ? 'active' : ''}" data-action="set-table-tab" data-tab="t">
            D: Student's t
          </button>
        </div>

        <div class="modal-body">
          ${contentHtml}
        </div>
      </div>
    </div>
  `;
}
