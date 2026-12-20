<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { mdiInformationOutline } from '@mdi/js';
import { api, setToken } from '../api.js';
import { createLive } from '../realtime.js';
import { load, save } from '../storage.js';
import MessageThread from '../components/MessageThread.vue';
import Composer from '../components/Composer.vue';
import LangSwitch from '../components/LangSwitch.vue';

const { t, locale } = useI18n();
const route = useRoute();
const businessId = String(route.params.businessId);
const storeKey = `desk.customer.${businessId}`;

const phase = ref('loading'); // loading | name | ready | missing | error
const business = ref(null);
const name = ref('');
const messages = ref([]);
const text = ref('');
const sending = ref(false);
const live = ref('connecting');
const failed = ref(false);

let centrifugoUrl = '';
let conversationId = null;
let realtime = null;
let pollTimer = null;

const last = computed(() => messages.value.at(-1));
const closed = computed(() => last.value?.sender === 'system' && last.value.body === 'chat_resolved');
const waitingForAgent = computed(
  () => messages.value.length > 0 && !messages.value.some((m) => m.sender !== 'customer'),
);

function merge(list) {
  const seen = new Map(messages.value.map((m) => [m.id, m]));
  for (const m of list) seen.set(m.id, m);
  messages.value = [...seen.values()].sort((a, b) => a.createdAt - b.createdAt);
}

async function refresh() {
  if (!conversationId) return;
  merge((await api(`/conversations/${conversationId}/messages`)).messages);
}

async function connect() {
  try {
    realtime = createLive(centrifugoUrl);
    await realtime.start((state) => {
      live.value = state;
    });
    realtime.subscribe(`conv_${conversationId}`, {
      onData: (d) => d.type === 'message' && merge([d.message]),
      onSubscribed: () => refresh().catch(() => {}),
    });
  } catch (err) {
    console.warn('Live updates unavailable, refreshing every few seconds instead', err);
  }
  // Mobile networks drop. If live updates are not connected we simply ask again every few seconds.
  pollTimer = setInterval(() => {
    if (live.value !== 'connected') refresh().catch(() => {});
  }, 8000);
}

async function begin({ token, customerName }) {
  const data = await api('/widget/session', {
    method: 'POST',
    body: { businessId, name: customerName, token, lang: locale.value },
  });
  setToken(data.token);
  save(storeKey, data.token);
  conversationId = data.conversation.id;
  messages.value = data.messages;
  phase.value = 'ready';
  await connect();
}

onMounted(async () => {
  try {
    const config = await api('/config');
    business.value = config.businesses.find((b) => b.id === businessId) ?? null;
    if (!business.value) {
      phase.value = 'missing';
      return;
    }
    centrifugoUrl = config.centrifugoUrl;
    const saved = load(storeKey);
    if (saved) await begin({ token: saved });
    else phase.value = 'name';
  } catch {
    phase.value = 'error';
  }
});

onBeforeUnmount(() => {
  clearInterval(pollTimer);
  realtime?.stop();
});

async function startChat() {
  failed.value = false;
  try {
    await begin({ customerName: name.value });
  } catch {
    failed.value = true;
  }
}

async function send() {
  const body = text.value.trim();
  if (!body || sending.value) return;
  sending.value = true;
  failed.value = false;
  try {
    const data = await api(`/conversations/${conversationId}/messages`, { method: 'POST', body: { text: body } });
    merge([data.message]);
    text.value = '';
  } catch {
    failed.value = true;
  } finally {
    sending.value = false;
  }
}
</script>

<template>
  <v-main class="widget-main">
    <template v-if="phase === 'loading'">
      <div class="center"><v-progress-circular indeterminate color="primary" /></div>
    </template>

    <div v-else-if="phase === 'missing'" class="center text-medium-emphasis">{{ t('widget.unknownBusiness') }}</div>
    <div v-else-if="phase === 'error'" class="center text-medium-emphasis">{{ t('widget.error') }}</div>

    <template v-else>
      <header class="head">
        <div class="text-subtitle-1 font-weight-bold">{{ t('widget.title', { business: business.name }) }}</div>
        <LangSwitch />
      </header>

      <div class="disclosure text-caption">
        <v-icon :icon="mdiInformationOutline" size="16" /> {{ t('widget.disclosure') }}
      </div>

      <form v-if="phase === 'name'" class="name-form" @submit.prevent="startChat">
        <v-text-field
          v-model="name"
          :label="t('widget.yourName')"
          :placeholder="t('widget.namePlaceholder')"
          variant="outlined"
          maxlength="60"
          autocomplete="name"
        />
        <v-alert v-if="failed" type="error" variant="tonal" density="compact" class="mb-3">
          {{ t('widget.error') }}
        </v-alert>
        <v-btn type="submit" color="primary" block size="large">{{ t('widget.start') }}</v-btn>
      </form>

      <template v-else>
        <MessageThread :messages="messages" viewer="customer" />
        <div v-if="waitingForAgent" class="note text-caption">{{ t('widget.waiting') }}</div>
        <div v-if="closed" class="note text-caption">{{ t('widget.resolvedBanner') }}</div>
        <div v-if="failed" class="note text-caption text-error">{{ t('widget.error') }}</div>
        <Composer v-model="text" :loading="sending" :placeholder="t('widget.typeMessage')" @send="send" />
      </template>
    </template>
  </v-main>
</template>

<style scoped>
.widget-main {
  height: 100dvh;
  min-height: 0;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  max-width: 640px;
  margin: 0 auto;
  width: 100%;
}
.center {
  margin: auto;
}
.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 10px 12px;
  background: rgb(var(--v-theme-primary));
  color: rgb(var(--v-theme-on-primary));
}
.head :deep(.v-btn-toggle) {
  background: rgb(var(--v-theme-surface));
}
.disclosure {
  padding: 6px 12px;
  background: rgba(var(--v-theme-ai), 0.08);
}
.name-form {
  padding: 16px 12px;
}
.note {
  padding: 4px 12px;
  text-align: center;
  opacity: 0.75;
}
</style>
