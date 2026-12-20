import 'vuetify/styles';
import { createVuetify } from 'vuetify';
// Inline SVG icons: nothing extra to download.
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg';

export default createVuetify({
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        dark: false,
        colors: {
          primary: '#0B6E4F',
          secondary: '#F2A900',
          ai: '#7B5CFF',
          background: '#F5F6F2',
          surface: '#FFFFFF',
        },
      },
    },
  },
  defaults: {
    VBtn: { variant: 'flat', rounded: 'lg' },
    VCard: { rounded: 'lg' },
  },
});
