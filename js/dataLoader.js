export function buildDataUrl(relativePath) {
  if (!relativePath) return '';
  const trimmed = String(relativePath).trim();
  if (/^https?:\/\//i.test(trimmed)) return trimmed;
  if (trimmed.startsWith('./')) return trimmed;
  if (trimmed.startsWith('/')) return `.${trimmed}`;
  return `./${trimmed}`;
}

export async function loadSubjects(fetchFn = globalThis.fetch) {
  const res = await fetchFn(buildDataUrl('./data/subjects.json'));
  if (!res.ok) {
    throw new Error(`Failed to load subjects.json (${res.status})`);
  }
  return res.json();
}

export async function loadSubjectMeta(metaPath, fetchFn = globalThis.fetch) {
  const res = await fetchFn(buildDataUrl(metaPath));
  if (!res.ok) {
    throw new Error(`Failed to load subject metadata (${res.status})`);
  }
  return res.json();
}

export async function loadAvailableChapters(chaptersMeta, fetchFn = globalThis.fetch) {
  const entries = await Promise.all(
    chaptersMeta.map(async (ch) => {
      try {
        const res = await fetchFn(buildDataUrl(ch.file));
        if (!res.ok) {
          return { ...ch, available: false, questions: [] };
        }
        const questions = await res.json();
        return {
          ...ch,
          available: Array.isArray(questions) && questions.length > 0,
          questions: Array.isArray(questions) ? questions : [],
        };
      } catch {
        return { ...ch, available: false, questions: [] };
      }
    })
  );
  return entries;
}
