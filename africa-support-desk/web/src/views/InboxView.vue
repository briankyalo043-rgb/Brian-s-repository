<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useDisplay } from 'vuetify';
import { useI18n } from 'vue-i18n';
import { mdiArrowLeft, mdiBellOutline, mdiCheckCircleOutline, mdiLogout, mdiRobotOutline } from '@mdi/js';
import { useAuth } from '../stores/auth.js';
import { useInbox } from '../stores/inbox.js';
import ConversationList from '../components/ConversationList.vue';
import MessageThread from '../components/MessageThread.vue';
import Composer from '../components/Composer.vue';
import LangSwitch from '../components/LangSwitch.vue';
import LiveChip from '../components/LiveChip.vue';

const { t } = useI18n();
const auth = useAuth();
const inbox = useInbox();
const route = useRoute();
const router = useRouter();
const { smAndDown } = useDisplay();

const tab = ref('waiting');
const text = ref('');
const aiDrafted = ref(false);
const sending = ref(false);
const drafting = ref(false);
const snack = reactive({ show: false, text: '' });

const items = computed(() => inbox[tab.value]);
const showList = computed(() => !smAndDown.value || !route.params.id);
const showThread = computed(() => !smAndDown.value || Boolean(route.params.id));

const toast = (message) => {
  snack.text = message;
  snack.show = true;
};

// ---------------------------------------------------------------- alerts for new chats

const canAlert = ref(typeof Notification !== 'undefined' && Notification.permission === 'default');

function enableAlerts() {
  Notification.requestPermission().then(() => {
    canAlert.value = Notification.permission === 'default';
  });
}

function onNewChat(conv) {
  try {
    if (typeof Notification !== 'undefined' && Notification.permission === 'granted' && document.hidden) {
      new Notification(t('inbox.newChat'), { body: `${conv.customerName}: ${conv.lastMessage ?? ''}`, tag: conv.id });
    }
  } catch {
    /* some mobile browsers refuse constructed notifications */
  }
}

// ---------------------------------------------------------------- lifecycle

onMounted(async () => {
  auth.activate();
  try {
    await inbox.start({ onNewChat });
    if (route.params.id) await inbox.open(String(route.params.id));
  } catch {
    toast(t('widget.error'));
  }
});

onBeforeUnmount(() => inbox.stop());

watch(
  () => route.params.id,
  (id) => inbox.open(id ? String(id) : null),
);

watch(text, (v) => {
  if (!v.trim()) aiDrafted.value = false;
});

// Show the tab that matches the chat you opened.
watch(
  () => inbox.active?.status,
  (status) => {
    if (status === 'claimed' && inbox.isMine) tab.value = 'mine';
    else if (status === 'resolved') tab.value = 'resolved';
    else if (status === 'unclaimed') tab.value = 'waiting';
  },
);

// ---------------------------------------------------------------- actions

const select = (id) => router.push(`/inbox/${id}`);
const back = () => router.push('/inbox');

function signOut() {
  inbox.stop();
  auth.logout();
  router.replace('/login');
}

async function run(fn, failMessage) {
  try {
    await fn();
  } catch (err) {
    toast(err.code === 'already_claimed' ? t('inbox.alreadyClaimed') : failMessage);
  }
}

const claim = () => run(() => inbox.claim(), t('widget.error'));
const release = () => run(() => inbox.release(), t('widget.error'));
const resolve = () =>
  run(async () => {
    await inbox.resolve();
    back();
  }, t('widget.error'));

async function send() {
  const body = text.value.trim();
  if (!body || sending.value) return;
  sending.value = true;
  try {
    await inbox.send(body, aiDrafted.value);
    text.value = '';
    aiDrafted.value = false;
  } catch (err) {
    toast(err.code === 'claim_first' ? t('inbox.claimToReply') : t('widget.error'));
  } finally {
    sending.value = false;
  }
}

async function draft() {
  drafting.value = true;
  try {
    const out = await inbox.draft();
    text.value = out.draft;
    // Only label a reply "AI-assisted" when a model really wrote the draft.
    aiDrafted.value = out.provider === 'model';
    if (out.error) toast(t('inbox.aiFailed'));
  } catch {
    toast(t('inbox.aiFailed'));
  } finally {
    drafting.value = false;
  }
}
</script>

<template>
  <v-app-bar density="comfortable" color="surface" flat border="b">
    <v-app-bar-title class="text-primary font-weight-bold">{{ auth.agent?.name }}</v-app-bar-title>
    <LiveChip :state="inbox.live" class="mr-2" />
    <v-btn v-if="canAlert" icon variant="text" :aria-label="t('inbox.enableAlerts')" @click="enableAlerts">
      <v-icon :icon="mdiBellOutline" />
    </v-btn>
    <LangSwitch class="mr-2" />
    <v-btn icon variant="text" :aria-label="t('common.signOut')" @click="signOut">
      <v-icon :icon="mdiLogout" />
    </v-btn>
  </v-app-bar>

  <v-main class="inbox-main">
    <div class="layout">
      <section v-show="showList" class="list">
        <v-tabs v-model="tab" grow color="primary">
          <v-tab value="waiting">
            {{ t('inbox.waiting') }}
            <v-badge v-if="inbox.waiting.length" inline color="secondary" :content="inbox.waiting.length" />
          </v-tab>
          <v-tab value="mine">{{ t('inbox.mine') }}</v-tab>
          <v-tab value="resolved">{{ t('inbox.resolved') }}</v-tab>
        </v-tabs>
        <div class="list-scroll">
          <ConversationList :items="items" :active-id="inbox.activeId" @select="select" />
        </div>
      </section>

      <section v-show="showThread" class="pane">
        <template v-if="inbox.active">
          <div class="pane-head">
            <v-btn v-if="smAndDown" icon variant="text" size="small" @click="back">
              <v-icon :icon="mdiArrowLeft" />
            </v-btn>
            <div class="flex-grow-1">
              <div class="font-weight-medium">{{ inbox.active.customerName }}</div>
              <div v-if="inbox.active.agentName" class="text-caption text-medium-emphasis">
                {{ t('inbox.claimedBy', { name: inbox.active.agentName }) }}
              </div>
            </div>
            <v-btn v-if="inbox.active.status === 'unclaimed'" color="primary" size="small" @click="claim">
              {{ t('inbox.claim') }}
            </v-btn>
            <template v-else-if="inbox.isMine">
              <v-btn variant="outlined" size="small" class="mr-2" @click="release">{{ t('inbox.release') }}</v-btn>
              <v-btn color="primary" size="small" :prepend-icon="mdiCheckCircleOutline" @click="resolve">
                {{ t('inbox.resolve') }}
              </v-btn>
            </template>
          </div>

          <MessageThread :messages="inbox.messages" viewer="agent" />

          <div v-if="aiDrafted" class="draft-hint text-caption">
            <v-icon :icon="mdiRobotOutline" size="14" color="ai" /> {{ t('inbox.aiDraftHint') }}
          </div>
          <Composer
            v-model="text"
            :disabled="!inbox.isMine"
            :loading="sending"
            :placeholder="inbox.isMine ? t('inbox.typeReply') : t('inbox.claimToReply')"
            @send="send"
          >
            <template #actions>
              <v-btn
                v-if="inbox.isMine && inbox.aiEnabled"
                icon
                variant="tonal"
                color="ai"
                :loading="drafting"
                :aria-label="t('inbox.aiDraft')"
                :title="t('inbox.aiDraft')"
                @click="draft"
              >
                <v-icon :icon="mdiRobotOutline" />
              </v-btn>
            </template>
          </Composer>
        </template>
        <div v-else class="empty text-medium-emphasis">{{ t('inbox.pick') }}</div>
      </section>
    </div>
  </v-main>

  <v-snackbar v-model="snack.show" timeout="4000">{{ snack.text }}</v-snackbar>
</template>

<style scoped>
.inbox-main {
  height: 100dvh;
  min-height: 0;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}
.layout {
  flex: 1;
  min-height: 0;
  display: flex;
}
.list {
  width: 340px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: rgb(var(--v-theme-surface));
  border-right: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
}
.list > .v-tabs {
  flex: 0 0 auto;
}
.list-scroll {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
}
.pane {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}
.pane-head {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgb(var(--v-theme-surface));
  border-bottom: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
}
.draft-hint {
  padding: 4px 12px;
  background: rgba(var(--v-theme-ai), 0.08);
}
.empty {
  margin: auto;
}
@media (max-width: 959px) {
  .list {
    width: 100%;
    border-right: 0;
  }
}
</style>
