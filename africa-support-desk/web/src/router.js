import { createRouter, createWebHistory } from 'vue-router';
import { load } from './storage.js';

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/inbox' },
    { path: '/login', component: () => import('./views/LoginView.vue') },
    { path: '/inbox/:id?', component: () => import('./views/InboxView.vue'), meta: { agent: true } },
    // The page you embed on a customer's website (in an iframe) or share as a link.
    { path: '/chat/:businessId', component: () => import('./views/WidgetView.vue') },
    { path: '/:pathMatch(.*)*', redirect: '/inbox' },
  ],
});

router.beforeEach((to) => {
  if (to.meta.agent && !load('desk.agent')) return { path: '/login', query: { next: to.fullPath } };
});

export default router;
