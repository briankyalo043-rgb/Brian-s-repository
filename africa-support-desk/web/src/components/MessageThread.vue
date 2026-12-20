<script setup>
import { nextTick, ref, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import { mdiRobotOutline } from '@mdi/js';

const props = defineProps({
  messages: { type: Array, required: true },
  // Whose screen this is: 'agent' or 'customer'. Their own messages sit on the right.
  viewer: { type: String, required: true },
});

const { t, locale } = useI18n();
const box = ref(null);

const time = (ms) =>
  new Intl.DateTimeFormat(locale.value, { hour: '2-digit', minute: '2-digit' }).format(ms);

watch(
  () => props.messages.length,
  async () => {
    await nextTick();
    box.value?.scrollTo({ top: box.value.scrollHeight });
  },
  { immediate: true },
);
</script>

<template>
  <div ref="box" class="thread" role="log" aria-live="polite">
    <template v-for="m in messages" :key="m.id">
      <div v-if="m.sender === 'system'" class="note">
        {{ t(`thread.system.${m.body}`, { name: m.senderName }) }}
      </div>
      <div v-else class="row" :class="{ mine: m.sender === viewer }">
        <div class="bubble" :class="{ mine: m.sender === viewer }">
          <div class="meta">
            <strong>{{ m.senderName }}</strong>
            <span>{{ time(m.createdAt) }}</span>
          </div>
          <div class="text">{{ m.body }}</div>
          <v-chip
            v-if="m.aiAssisted"
            class="mt-1"
            size="x-small"
            color="ai"
            variant="tonal"
            :prepend-icon="mdiRobotOutline"
          >
            {{ t('thread.aiAssisted') }}
          </v-chip>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.thread {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.row {
  display: flex;
}
.row.mine {
  justify-content: flex-end;
}
.bubble {
  max-width: min(80%, 520px);
  padding: 8px 12px;
  border-radius: 14px;
  background: rgb(var(--v-theme-surface));
  border: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
}
.bubble.mine {
  background: rgba(var(--v-theme-primary), 0.12);
  border-color: rgba(var(--v-theme-primary), 0.25);
}
.meta {
  display: flex;
  gap: 8px;
  font-size: 0.72rem;
  opacity: 0.7;
}
.text {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.note {
  align-self: center;
  font-size: 0.75rem;
  opacity: 0.65;
  padding: 2px 10px;
}
</style>
