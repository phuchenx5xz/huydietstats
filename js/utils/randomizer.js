export function filterEligibleQuestions(
  questions,
  { source = 'all', hardOnly = false, excludeExternal = true } = {}
) {
  if (!Array.isArray(questions)) return [];
  return questions.filter((q) => {
    if (!q) return false;
    if (excludeExternal && q.requiresExternalData) return false;
    if (source !== 'all' && q.source !== source) return false;
    if (hardOnly && !q.isHard) return false;
    return true;
  });
}

export function drawRandomQuestions(questions, count = 15, rng = Math.random) {
  if (!Array.isArray(questions) || questions.length === 0 || count <= 0) {
    return [];
  }
  const copy = questions.slice();
  const limit = Math.min(count, copy.length);
  for (let i = 0; i < limit; i += 1) {
    const j = i + Math.floor(rng() * (copy.length - i));
    const tmp = copy[i];
    copy[i] = copy[j];
    copy[j] = tmp;
  }
  return copy.slice(0, limit);
}
