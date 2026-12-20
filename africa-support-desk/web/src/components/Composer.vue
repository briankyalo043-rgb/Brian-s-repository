<script setup>
import { useI18n } from 'vue-i18n';
import { mdiSend } from '@mdi/js';

const model = defineModel({ type: String, default: '' });
defineProps({
  disabled: Boolean,
  loading: Boolean,
  placeholder: { type: String, default: '' },
});
const emit = defineEmits(['send']);
const { t } = useI18n();

function onKey(e) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    emit('send');
  }
}
</script>

<template>
  <div class="composer">
    <slot name="actions" />
    <v-textarea
      v-model="model"
      :placeholder="placeholder"
      :disabled="disabled"
      rows="1"
      max-rows="5"
      auto-grow
      variant="outlined"
      density="comfortable"
      hide-details
      maxlength="2000"
      @keydown="onKey"
    />
    <v-btn
      color="primary"
      icon
      :disabled="disabled || !model.trim()"
      :loading="loading"
      :aria-label="t('common.send')"
      @click="emit('send')"
    >
      <v-icon :icon="mdiSend" />
    </v-btn>
  </div>
</template>

<style scoped>
.composer {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  padding: 8px 12px calc(8px + env(safe-area-inset-bottom));
  border-top: 1px solid rgba(var(--v-border-color), var(--v-border-opacity));
  background: rgb(var(--v-theme-surface));
}
</style>
