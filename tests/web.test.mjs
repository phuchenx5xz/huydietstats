import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { filterEligibleQuestions, drawRandomQuestions } from '../js/utils/randomizer.js';
import { renderQuestionCardHtml } from '../js/renderers/questionCard.js';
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
    finalAnswerLatex: 'P(A) = 0.5',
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

test('random mode hides chapter and topic spoilers until answer is revealed', () => {
  const collapsedHtml = renderQuestionCardHtml(samplePool[0], {
    mode: 'random',
    index: 1,
    total: 15,
    isRevealed: false,
  });
  assert.equal(collapsedHtml.includes('Chapter 5'), false);
  assert.equal(collapsedHtml.includes('Bayes Theorem'), false);
  assert.equal(collapsedHtml.includes('Doane 5.60'), false);

  const revealedHtml = renderQuestionCardHtml(samplePool[0], {
    mode: 'random',
    index: 1,
    total: 15,
    isRevealed: true,
  });
  assert.equal(revealedHtml.includes('Chapter 5'), true);
  assert.equal(revealedHtml.includes('Doane 5.60'), true);
  assert.equal(revealedHtml.includes('<svg'), true);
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
