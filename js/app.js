import { createStore, loadTheme, saveTheme } from './state.js';
import { buildDataUrl, loadSubjects, loadSubjectMeta, loadAvailableChapters } from './dataLoader.js';
import { filterEligibleQuestions, drawRandomQuestions } from './utils/randomizer.js';
import { renderControlsHtml } from './renderers/filters.js';
import { renderQuestionCardHtml } from './renderers/questionCard.js';
import { renderStatTablesModalHtml } from './renderers/statTables.js';

const store = createStore({ theme: loadTheme() });
let chaptersCache = [];
let tablesCache = null;
let tablesModalOpen = false;
let activeTableTab = 'z-half';
let selectedBinomN = '10';
let selectedPoissonGroup = 2;

function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  const btn = document.getElementById('theme-toggle');
  if (btn) {
    btn.textContent = theme === 'dark' ? 'Light Mode' : 'Dark Mode';
  }
}

function typesetMath(container) {
  if (!container) return;

  if (typeof globalThis.katex?.render === 'function') {
    const directNodes = container.querySelectorAll('[data-latex]');
    for (const el of directNodes) {
      const latex = el.getAttribute('data-latex') || '';
      globalThis.katex.render(latex, el, {
        displayMode: el.classList.contains('katex-block'),
        throwOnError: false,
        output: 'html',
      });
    }
  }

  if (typeof globalThis.renderMathInElement === 'function') {
    globalThis.renderMathInElement(container, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '$', right: '$', display: false },
      ],
      ignoredClasses: ['currency', 'katex-block', 'katex-inline'],
      throwOnError: false,
      output: 'html',
    });
  }
}

function getAllLoadedQuestions() {
  return chaptersCache.flatMap((ch) => (ch.available ? ch.questions : []));
}

function rollRandomPool(state) {
  const eligible = filterEligibleQuestions(getAllLoadedQuestions(), {
    source: 'all',
    hardOnly: state.hardOnly,
    excludeExternal: true,
  });
  return drawRandomQuestions(eligible, state.randomCount);
}

function renderApp() {
  const state = store.getState();
  applyTheme(state.theme);

  const controlsRoot = document.getElementById('controls-root');
  const questionsRoot = document.getElementById('questions-root');
  if (!controlsRoot || !questionsRoot) return;

  let visibleQuestions = [];
  if (state.mode === 'chapter') {
    const chObj = chaptersCache.find((c) => Number(c.chapter) === Number(state.selectedChapter));
    if (!chObj || !chObj.available) {
      controlsRoot.innerHTML = renderControlsHtml(state, chaptersCache, 0);
      questionsRoot.innerHTML = `<div class="status-box">Chương này đang được cập nhật dữ liệu. Vui lòng chọn chương khác.</div>`;
      return;
    }
    visibleQuestions = filterEligibleQuestions(chObj.questions, {
      source: 'all',
      hardOnly: state.hardOnly,
      excludeExternal: false,
    });
  } else {
    visibleQuestions = state.randomQuestions;
  }

  controlsRoot.innerHTML = renderControlsHtml(state, chaptersCache, visibleQuestions.length);

  if (visibleQuestions.length === 0) {
    questionsRoot.innerHTML = `<div class="status-box">Không có câu hỏi nào khớp với bộ lọc hiện tại.</div>`;
    return;
  }

  if (state.mode === 'chapter') {
    let lastTopic = null;
    const chunks = [];
    for (let i = 0; i < visibleQuestions.length; i += 1) {
      const q = visibleQuestions[i];
      const topic = (q.sectionTopic || 'Exercises').replace(/\s*\(Slide L\d+\)\s*$/i, '');
      if (topic !== lastTopic) {
        lastTopic = topic;
        chunks.push(`<h2 class="topic-heading">${topic}</h2>`);
      }
      chunks.push(
        renderQuestionCardHtml(q, {
          mode: 'chapter',
          index: i + 1,
          total: visibleQuestions.length,
          isRevealed: state.revealedIds.has(q.id),
        })
      );
    }
    questionsRoot.innerHTML = chunks.join('');
  } else {
    questionsRoot.innerHTML = visibleQuestions
      .map((q, idx) =>
        renderQuestionCardHtml(q, {
          mode: 'random',
          index: idx + 1,
          total: visibleQuestions.length,
          isRevealed: state.revealedIds.has(q.id),
        })
      )
      .join('');
  }

  typesetMath(questionsRoot);
}

function renderTablesModal() {
  const root = document.getElementById('tables-modal-root');
  if (!root) return;
  if (!tablesModalOpen || !tablesCache) {
    root.innerHTML = '';
    return;
  }
  root.innerHTML = renderStatTablesModalHtml(tablesCache, activeTableTab, {
    binomN: selectedBinomN,
    poissonGroup: selectedPoissonGroup,
  });
}

async function openTablesModal() {
  if (!tablesCache) {
    const res = await fetch(buildDataUrl('./data/tables.json'));
    if (res.ok) {
      tablesCache = await res.json();
    }
  }
  tablesModalOpen = true;
  renderTablesModal();
}

function bindEvents() {
  const themeBtn = document.getElementById('theme-toggle');
  themeBtn?.addEventListener('click', () => {
    const cur = store.getState().theme;
    const next = saveTheme(cur === 'dark' ? 'light' : 'dark');
    store.setState({ theme: next });
  });

  const tablesBtn = document.getElementById('tables-toggle');
  tablesBtn?.addEventListener('click', () => {
    openTablesModal();
  });

  const tablesRoot = document.getElementById('tables-modal-root');
  tablesRoot?.addEventListener('click', (e) => {
    const tabBtn = e.target.closest('[data-action="set-table-tab"]');
    if (tabBtn) {
      activeTableTab = tabBtn.dataset.tab || 'z-pos';
      renderTablesModal();
      return;
    }
    const closeBtn = e.target.closest('[data-action="close-tables"]');
    if (closeBtn && (e.target === closeBtn || closeBtn.tagName === 'BUTTON')) {
      tablesModalOpen = false;
      renderTablesModal();
    }
  });

  tablesRoot?.addEventListener('change', (e) => {
    const ctrl = e.target?.dataset?.tableControl;
    if (ctrl === 'binom-n') {
      selectedBinomN = e.target.value;
      renderTablesModal();
    } else if (ctrl === 'poisson-group') {
      selectedPoissonGroup = Number(e.target.value);
      renderTablesModal();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && tablesModalOpen) {
      tablesModalOpen = false;
      renderTablesModal();
    }
  });

  const controlsRoot = document.getElementById('controls-root');
  controlsRoot?.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const action = btn.dataset.action;
    if (action === 'set-mode') {
      const nextMode = btn.dataset.mode === 'random' ? 'random' : 'chapter';
      const cur = store.getState();
      if (nextMode === cur.mode) return;
      const nextRandom =
        nextMode === 'random' && cur.randomQuestions.length === 0
          ? rollRandomPool(cur)
          : cur.randomQuestions;
      store.setState({
        mode: nextMode,
        randomQuestions: nextRandom,
        revealedIds: new Set(),
      });
    } else if (action === 'reroll-random') {
      const cur = store.getState();
      store.setState({
        randomQuestions: rollRandomPool(cur),
        revealedIds: new Set(),
      });
    } else if (action === 'collapse-all') {
      store.setState({ revealedIds: new Set() });
    }
  });

  controlsRoot?.addEventListener('change', (e) => {
    const target = e.target;
    const control = target.dataset.control;
    if (!control) return;
    const cur = store.getState();
    if (control === 'chapter') {
      store.setState({
        selectedChapter: Number(target.value),
        revealedIds: new Set(),
      });
    } else if (control === 'random-count') {
      const nextState = { ...cur, randomCount: Number(target.value) };
      store.setState({
        randomCount: nextState.randomCount,
        randomQuestions: rollRandomPool(nextState),
        revealedIds: new Set(),
      });
    } else if (control === 'hard-only') {
      const nextState = { ...cur, hardOnly: Boolean(target.checked) };
      store.setState({
        hardOnly: nextState.hardOnly,
        randomQuestions: cur.mode === 'random' ? rollRandomPool(nextState) : cur.randomQuestions,
        revealedIds: new Set(),
      });
    }
  });

  const questionsRoot = document.getElementById('questions-root');
  questionsRoot?.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action="toggle-answer"]');
    if (!btn) return;
    const id = btn.dataset.id;
    if (!id) return;
    const cur = store.getState();
    const nextSet = new Set(cur.revealedIds);
    if (nextSet.has(id)) {
      nextSet.delete(id);
    } else {
      nextSet.add(id);
    }
    store.setState({ revealedIds: nextSet });
  });
}

async function init() {
  applyTheme(store.getState().theme);
  store.subscribe(renderApp);
  bindEvents();

  try {
    const subjects = await loadSubjects();
    const activeSubject = subjects[0];
    if (!activeSubject) {
      throw new Error('Chưa khai báo môn học trong data/subjects.json');
    }
    const titleEl = document.getElementById('subject-title');
    const subEl = document.getElementById('subject-subtitle');
    if (titleEl) titleEl.textContent = activeSubject.title;
    if (subEl && activeSubject.subtitle) subEl.textContent = activeSubject.subtitle;

    const subjectSelect = document.getElementById('subject-select');
    if (subjectSelect && subjects.length > 1) {
      subjectSelect.hidden = false;
      subjectSelect.innerHTML = subjects
        .map((s) => `<option value="${s.id}">${s.title}</option>`)
        .join('');
    }

    const meta = await loadSubjectMeta(activeSubject.metaPath);
    chaptersCache = await loadAvailableChapters(meta.chapters || []);
    const firstAvailable = chaptersCache.find((c) => c.available) || chaptersCache[0];

    store.setState({
      subjectId: activeSubject.id,
      selectedChapter: firstAvailable ? firstAvailable.chapter : 5,
    });
  } catch (err) {
    const questionsRoot = document.getElementById('questions-root');
    if (questionsRoot) {
      questionsRoot.innerHTML = `<div class="status-box">Không thể tải dữ liệu: ${err.message}</div>`;
    }
  }

  window.addEventListener('load', () => {
    typesetMath(document.getElementById('questions-root'));
  });
}

if (typeof document !== 'undefined') {
  init();
}
