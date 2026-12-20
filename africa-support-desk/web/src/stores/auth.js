import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { api, setToken, setUnauthorizedHandler } from '../api.js';
import { load, save } from '../storage.js';

function restore() {
  try {
    return JSON.parse(load('desk.agent') ?? 'null');
  } catch {
    return null;
  }
}

export const useAuth = defineStore('auth', () => {
  const session = ref(restore());
  if (session.value) setToken(session.value.token);

  const agent = computed(() => session.value?.agent ?? null);
  const signedIn = computed(() => Boolean(session.value));

  async function login(email, password) {
    const data = await api('/auth/login', { method: 'POST', body: { email, password } });
    session.value = data;
    setToken(data.token);
    save('desk.agent', JSON.stringify(data));
  }

  /** Make sure API calls use the agent token (the customer page swaps it). */
  function activate() {
    setToken(session.value?.token ?? null);
  }

  function logout() {
    session.value = null;
    setToken(null);
    save('desk.agent', null);
  }

  // An expired token sends the agent back to the login page.
  setUnauthorizedHandler(() => {
    logout();
    window.location.assign('/login');
  });

  return { agent, signedIn, login, logout, activate };
});
