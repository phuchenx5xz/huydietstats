import { buildDataUrl } from '../dataLoader.js';

function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function formatQuestionBadgeLabel(question) {
  const raw = String(question.sourceLabel || '').trim();
  if (!raw) return `Chapter ${question.chapter}`;
  if (raw.startsWith('Doane ')) {
    return `Bài ${raw.slice('Doane '.length)}`;
  }
  const dashIdx = raw.indexOf('–');
  if (raw.startsWith('Slide ') && dashIdx !== -1) {
    return raw.slice(dashIdx + 1).trim();
  }
  return raw;
}

export function renderQuestionCardHtml(
  question,
  { mode = 'chapter', index = 1, total = 1, isRevealed = false } = {}
) {
  const isRandomHidden = mode === 'random' && !isRevealed;
  const itemLabel = formatQuestionBadgeLabel(question);

  const headerBadges = isRandomHidden
    ? `<span class="badge">Câu ${index} / ${total}</span>
       ${question.isHard ? '<span class="badge badge-hard">* Khó</span>' : ''}
       <span class="badge badge-muted">Đã ẩn chương để tự nhận diện dạng bài</span>`
    : `${mode === 'random' ? `<span class="badge">Câu ${index} / ${total}</span>` : ''}
       <span class="badge">Chapter ${escapeHtml(question.chapter)}</span>
       <span class="badge">${escapeHtml(itemLabel)}</span>
       ${question.sectionTopic ? `<span class="badge badge-muted">${escapeHtml(question.sectionTopic)}</span>` : ''}
       ${question.isHard ? '<span class="badge badge-hard">* Khó</span>' : ''}`;

  const figureHtml = question.figure
    ? `<img class="question-figure" src="${escapeHtml(buildDataUrl(question.figure))}" alt="Hình minh họa cho ${escapeHtml(itemLabel)}" loading="lazy" />`
    : '';

  const sol = question.solution || {};
  const formulas =
    Array.isArray(sol.formulasLatex) && sol.formulasLatex.length > 0
      ? `<div class="formulas-box">
           <div class="formulas-label">Công thức sử dụng</div>
           ${sol.formulasLatex
             .map((f) => `<div class="katex-block" data-latex="${escapeHtml(f)}">$${escapeHtml(f)}$</div>`)
             .join('')}
         </div>`
      : '';

  const diagram = sol.diagramSvg ? `<div class="diagram-box">${sol.diagramSvg}</div>` : '';

  const finalAns = sol.finalAnswerLatex
    ? `<div class="final-answer-box">
         <div>
           <div class="final-label">Kết quả cuối cùng</div>
           <div class="katex-inline" data-latex="${escapeHtml(sol.finalAnswerLatex)}">$${escapeHtml(sol.finalAnswerLatex)}$</div>
         </div>
       </div>`
    : '';

  const solutionPanel = isRevealed
    ? `<div class="solution-panel">
         ${formulas}
         <div class="solution-steps">${sol.stepsHtml || ''}</div>
         ${diagram}
         ${finalAns}
       </div>`
    : '';

  return `
    <article class="question-card" data-question-id="${escapeHtml(question.id)}">
      <div class="card-header">
        <div class="badges">${headerBadges}</div>
      </div>
      <div class="question-body">
        ${question.questionHtml || ''}
        ${figureHtml}
      </div>
      <div class="card-actions">
        <button
          type="button"
          class="btn ${isRevealed ? 'btn-outline' : 'btn-primary'}"
          data-action="toggle-answer"
          data-id="${escapeHtml(question.id)}"
          aria-expanded="${isRevealed ? 'true' : 'false'}"
        >
          ${isRevealed ? 'Ẩn đáp án' : 'Xem đáp án'}
        </button>
      </div>
      ${solutionPanel}
    </article>
  `;
}
