import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { filterEligibleQuestions, drawRandomQuestions } from '../js/utils/randomizer.js';
import { renderQuestionCardHtml } from '../js/renderers/questionCard.js';
import { renderControlsHtml } from '../js/renderers/filters.js';
import { buildDataUrl } from '../js/dataLoader.js';
import { loadTheme, saveTheme } from '../js/state.js';

const samplePool = Array.from({ length: 8 }, (_, i) => ({
  id: `ch05-q${i + 1}`,
  chapter: 5 + (i % 2),
  source: i % 2 === 0 ? 'doane' : 'slide',
  sourceLabel: `Doane 5.${60 + i}`,
  sectionTopic: 'Bayes Theorem',
  isHard: i < 3,
  requiresExternalData: i === 7,
  questionHtml: '<p>Find $P(A)$ when bonus is <span class="currency">$</span>500.</p>',
  figure: null,
  solution: {
    verificationSource: 'appendix_g_and_python',
    formulasLatex: ['P(A) = 0.5'],
    stepsHtml: '<p>Áp dụng công thức...</p>',
    finalAnswerLatex: '\\$ 1,370',
    diagramSvg: i < 3 ? '<svg viewBox="0 0 100 50"><path stroke="currentColor"/></svg>' : null,
  },
}));

test('drawRandomQuestions clamps to eligible pool and excludes external-data items', () => {
  const eligible = filterEligibleQuestions(samplePool, { source: 'all', hardOnly: false });
  assert.equal(eligible.length, 7);
  assert.equal(eligible.some((q) => q.requiresExternalData), false);

  const drawn = drawRandomQuestions(eligible, 15);
  assert.equal(drawn.length, 7);
  assert.equal(new Set(drawn.map((q) => q.id)).size, 7);
  assert.deepEqual(drawRandomQuestions([], 10), []);
});

test('random mode hides chapter and topic spoilers until answer is revealed, without verification or source clutter', () => {
  const collapsedHtml = renderQuestionCardHtml(samplePool[0], {
    mode: 'random',
    index: 1,
    total: 15,
    isRevealed: false,
  });
  assert.equal(collapsedHtml.includes('Chapter 5'), false);
  assert.equal(collapsedHtml.includes('Bayes Theorem'), false);
  assert.equal(collapsedHtml.includes('Bài 5.60'), false);

  const revealedHtml = renderQuestionCardHtml(samplePool[0], {
    mode: 'random',
    index: 1,
    total: 15,
    isRevealed: true,
  });
  assert.equal(revealedHtml.includes('Chapter 5'), true);
  assert.equal(revealedHtml.includes('Bài 5.60'), true);
  assert.equal(revealedHtml.includes('data-latex="\\$ 1,370"'), true);
  assert.equal(revealedHtml.includes('Python/SciPy'), false);
  assert.equal(revealedHtml.includes('Appendix G'), false);
  assert.equal(revealedHtml.includes('<svg'), true);
});

test('controls omit source selector and attribution cites Doane & Seward textbook', () => {
  const controlsHtml = renderControlsHtml({ mode: 'chapter', selectedChapter: 5, hardOnly: false, randomCount: 15 }, [], 56);
  assert.equal(controlsHtml.includes('data-control="source"'), false);
  const indexHtml = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  assert.equal(indexHtml.includes('David P. Doane'), true);
  assert.equal(indexHtml.includes('Final Exam Prep'), false);
});

test('theme defaults to dark and persists changes', () => {
  const mem = new Map();
  const storage = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, v) };
  assert.equal(loadTheme(storage), 'dark');
  saveTheme('light', storage);
  assert.equal(loadTheme(storage), 'light');
});

test('relative URLs are preserved for GitHub Pages project subpaths', () => {
  assert.equal(buildDataUrl('/data/subjects.json'), './data/subjects.json');
  assert.equal(buildDataUrl('data/subjects.json'), './data/subjects.json');
  const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  assert.equal(/href="\/[^/]/.test(html), false);
  assert.equal(/src="\/[^/]/.test(html), false);
});
