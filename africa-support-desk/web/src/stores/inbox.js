import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { api } from '../api.js';
import { createLive } from '../realtime.js';
import { useAuth } from './auth.js';

const POLL_MS = 10_000;

const byTime = (a, b) => a.createdAt - b.createdAt;

export const useInbox = defineStore('inbox', () => {
  const auth = useAuth();

  const conversations = ref([]);
  const activeId = ref(null);
  const messages = ref([]);
  const live = ref('connecting');
  const aiEnabled = ref(false);

  let realtime = null;
  let pollTimer = null;
  let newChatHandler = () => {};

  const active = computed(() => conversations.value.find((c) => c.id === activeId.value) ?? null);
  const waiting = computed(() => conversations.value.filter((c) => c.status === 'unclaimed'));
  const mine = computed(() =>
    conversations.value.filter((c) => c.status === 'claimed' && c.agentId === auth.agent?.id),
  );
  const resolved = computed(() => conversations.value.filter((c) => c.status === 'resolved'));
  const isMine = computed(() => active.value?.status === 'claimed' && active.value?.agentId === auth.agent?.id);

  // ---------------------------------------------------------------- state helpers

  function upsert(conv) {
    const i = conversations.value.findIndex((c) => c.id === conv.id);
    if (i === -1) {
      conversations.value.push(conv);
      if (conv.status === 'unclaimed') newChatHandler(conv);
    } else if (conversations.value[i].updatedAt <= conv.updatedAt) {
      conversations.value[i] = conv;
    }
    conversations.value.sort((a, b) => b.updatedAt - a.updatedAt);
  }

  function mergeMessages(list) {
    const seen = new Map(messages.value.map((m) => [m.id, m]));
    for (const m of list) seen.set(m.id, m);
    messages.value = [...seen.values()].sort(byTime);
  }

  // ---------------------------------------------------------------- loading

  async function refreshList() {
    const data = await api('/conversations');
    const known = new Set(conversations.value.map((c) => c.id));
    conversations.value = data.conversations;
    if (known.size) {
      for (const c of data.conversations) if (!known.has(c.id) && c.status === 'unclaimed') newChatHandler(c);
    }
  }

  async function refreshMessages() {
    if (!activeId.value) return;
    const data = await api(`/conversations/${activeId.value}/messages`);
    mergeMessages(data.messages);
  }

  async function open(id) {
    if (activeId.value && activeId.value !== id) realtime?.unsubscribe(`conv_${activeId.value}`);
    activeId.value = id;
    messages.value = [];
    if (!id) return;
    try {
      await refreshMessages();
    } catch {
      activeId.value = null;
      return;
    }
    realtime?.subscribe(`conv_${id}`, {
      onData: (d) => d.type === 'message' && mergeMessages([d.message]),
      onSubscribed: () => refreshMessages().catch(() => {}),
    });
  }

  // ---------------------------------------------------------------- realtime

  async function start({ onNewChat } = {}) {
    newChatHandler = onNewChat ?? (() => {});
    await refreshList();
    const config = await api('/config');
    aiEnabled.value = config.aiEnabled;

    realtime = createLive(config.centrifugoUrl);
    try {
      await realtime.start((state) => {
        live.value = state;
      });
    } catch (err) {
      // No realtime? The polling below keeps the inbox usable.
      console.warn('Live updates unavailable, falling back to refresh every few seconds', err);
      live.value = 'disconnected';
    }
    realtime.subscribe(`inbox_${auth.agent.businessId}`, {
      onData: (d) => d.type === 'conversation' && upsert(d.conversation),
      onSubscribed: () => refreshList().catch(() => {}),
    });
    if (activeId.value) await open(activeId.value);

    // If live updates are down (flaky network, server restart) we keep refreshing every few seconds.
    pollTimer = setInterval(() => {
      if (live.value === 'connected') return;
      refreshList().catch(() => {});
      refreshMessages().catch(() => {});
    }, POLL_MS);
  }

  function stop() {
    clearInterval(pollTimer);
    realtime?.stop();
    realtime = null;
    activeId.value = null;
    messages.value = [];
    conversations.value = [];
  }

  // ---------------------------------------------------------------- actions

  async function act(action) {
    const data = await api(`/conversations/${activeId.value}/${action}`, { method: 'POST' });
    upsert(data.conversation);
    await refreshMessages();
  }

  async function claim() {
    try {
      await act('claim');
    } catch (err) {
      if (err.code === 'already_claimed') await refreshList();
      throw err;
    }
  }

  const release = () => act('release');
  const resolve = () => act('resolve');

  async function send(text, aiAssisted) {
    const data = await api(`/conversations/${activeId.value}/messages`, {
      method: 'POST',
      body: { text, aiAssisted },
    });
    mergeMessages([data.message]);
    upsert(data.conversation);
  }

  async function draft() {
    return api(`/conversations/${activeId.value}/ai-draft`, { method: 'POST' });
  }

  return {
    conversations, active, activeId, messages, live, aiEnabled,
    waiting, mine, resolved, isMine,
    start, stop, open, claim, release, resolve, send, draft,
  };
});
