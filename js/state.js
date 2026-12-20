const THEME_KEY = 'stat_practice_theme';

export function loadTheme(storage = globalThis.localStorage) {
  try {
    const saved = storage?.getItem(THEME_KEY);
    return saved === 'light' || saved === 'dark' ? saved : 'light';
  } catch {
    return 'light';
  }
}

export function saveTheme(theme, storage = globalThis.localStorage) {
  const normalized = theme === 'light' ? 'light' : 'dark';
  try {
    storage?.setItem(THEME_KEY, normalized);
  } catch {
    // Ignore storage quota / privacy mode errors
  }
  return normalized;
}

export function createStore(initialState = {}) {
  let state = {
    theme: 'light',
    subjectId: 'statistics-for-business',
    mode: 'chapter', // 'chapter' | 'random'
    selectedChapter: 5,
    sourceFilter: 'all', // 'all' | 'doane' | 'slide'
    hardOnly: false,
    randomCount: 15, // 10 | 15 | 20
    randomQuestions: [],
    revealedIds: new Set(),
    ...initialState,
  };
  const listeners = new Set();

  return {
    getState() {
      return state;
    },
    setState(patch) {
      const next = typeof patch === 'function' ? patch(state) : { ...state, ...patch };
      state = next;
      for (const fn of listeners) {
        fn(state);
      }
    },
    subscribe(fn) {
      listeners.add(fn);
      return () => listeners.delete(fn);
    },
  };
}
