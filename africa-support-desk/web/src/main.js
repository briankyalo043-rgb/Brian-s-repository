import { createApp } from 'vue';
import { createPinia } from 'pinia';
import App from './App.vue';
import router from './router.js';
import vuetify from './plugins/vuetify.js';
import { i18n } from './plugins/i18n.js';
import './style.css';

createApp(App).use(createPinia()).use(router).use(vuetify).use(i18n).mount('#app');
