<script setup>
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';

const props = defineProps({ state: { type: String, required: true } });
const { t } = useI18n();
const ok = computed(() => props.state === 'connected');
</script>

<template>
  <v-chip size="small" :color="ok ? 'success' : 'warning'" variant="tonal" label>
    {{ ok ? t('inbox.live') : t('inbox.reconnecting') }}
  </v-chip>
</template>
