import { buildDataUrl } from '../dataLoader.js';

function escapeHtml(str) {
  return String(str ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function formatVerificationLabel(src) {
  if (src === 'appendix_g_and_python') return 'Đáp án Sách (Appendix G) + Python kiểm chứng';
  if (src === 'slide_and_python') return 'Slide Giảng viên + Python kiểm chứng';
  if (src === 'python_scipy') return 'Lời giải AI + Python/SciPy kiểm chứng';
  return 'Đã kiểm chứng';
}

export function renderQuestionCardHtml(
  question,
  { mode = 'chapter', index = 1, total = 1, isRevealed = false } = {}
) {
  const isRandomHidden = mode === 'random' && !isRevealed;
  const sourceBadgeClass = question.source === 'slide' ? 'badge badge-slide' : 'badge';
  const sourceTypeText = question.source === 'slide' ? 'Slide Giảng viên' : 'Sách Doane';

  const headerBadges = isRandomHidden
    ? `<span class="badge">Câu ${index} / ${total}</span>
       ${question.isHard ? '<span class="badge badge-hard">* Khó</span>' : ''}
       <span class="badge badge-muted">Đã ẩn chương để tự nhận diện dạng bài</span>`
    : `${mode === 'random' ? `<span class="badge">Câu ${index} / ${total}</span>` : ''}
       <span class="badge">Chapter ${escapeHtml(question.chapter)}</span>
       <span class="${sourceBadgeClass}">${escapeHtml(question.sourceLabel || sourceTypeText)}</span>
       ${question.sectionTopic ? `<span class="badge badge-muted">${escapeHtml(question.sectionTopic)}</span>` : ''}
       ${question.isHard ? '<span class="badge badge-hard">* Khó</span>' : ''}`;

  const figureHtml = question.figure
    ? `<img class="question-figure" src="${escapeHtml(buildDataUrl(question.figure))}" alt="Hình minh họa cho ${escapeHtml(question.sourceLabel || question.id)}" loading="lazy" />`
    : '';

  const sol = question.solution || {};
  const formulas = Array.isArray(sol.formulasLatex) && sol.formulasLatex.length > 0
    ? `<div class="formulas-box">
         <div class="formulas-label">Công thức sử dụng</div>
         ${sol.formulasLatex.map((f) => `<div>$$${f}$$</div>`).join('')}
       </div>`
    : '';

  const diagram = sol.diagramSvg
    ? `<div class="diagram-box">${sol.diagramSvg}</div>`
    : '';

  const formattedFinal = sol.finalAnswerLatex
    ? (sol.finalAnswerLatex.includes('$') ? sol.finalAnswerLatex : `$${sol.finalAnswerLatex}$`)
    : '';

  const finalAns = formattedFinal
    ? `<div class="final-answer-box">
         <div>
           <div class="final-label">Kết quả cuối cùng</div>
           <div>${formattedFinal}</div>
         </div>
         <span class="verification-tag">${escapeHtml(formatVerificationLabel(sol.verificationSource))}</span>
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
