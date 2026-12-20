import { createI18n } from 'vue-i18n';
import en from '../i18n/en.json';
import sw from '../i18n/sw.json';
import fr from '../i18n/fr.json';
import { load, save } from '../storage.js';

export const LOCALES = [
  { code: 'en', label: 'EN' },
  { code: 'sw', label: 'SW' },
  { code: 'fr', label: 'FR' },
];

function detect() {
  const saved = load('desk.lang');
  if (LOCALES.some((l) => l.code === saved)) return saved;
  const guess = (navigator.language || 'en').slice(0, 2).toLowerCase();
  return LOCALES.some((l) => l.code === guess) ? guess : 'en';
}

export const i18n = createI18n({
  legacy: false,
  locale: detect(),
  fallbackLocale: 'en',
  messages: { en, sw, fr },
});

export function setLocale(code) {
  i18n.global.locale.value = code;
  save('desk.lang', code);
  document.documentElement.lang = code;
}
