<script setup>
import { useI18n } from 'vue-i18n';

defineProps({
  items: { type: Array, required: true },
  activeId: { type: String, default: null },
});
const emit = defineEmits(['select']);
const { t, locale } = useI18n();

const when = (ms) => {
  const d = new Date(ms);
  const sameDay = d.toDateString() === new Date().toDateString();
  return new Intl.DateTimeFormat(
    locale.value,
    sameDay ? { hour: '2-digit', minute: '2-digit' } : { day: 'numeric', month: 'short' },
  ).format(d);
};
</script>

<template>
  <div v-if="!items.length" class="pa-6 text-center text-medium-emphasis">{{ t('inbox.empty') }}</div>
  <v-list v-else lines="two" density="comfortable" class="py-0">
    <v-list-item
      v-for="c in items"
      :key="c.id"
      :active="c.id === activeId"
      color="primary"
      @click="emit('select', c.id)"
    >
      <v-list-item-title class="font-weight-medium">{{ c.customerName }}</v-list-item-title>
      <v-list-item-subtitle>{{ c.lastMessage }}</v-list-item-subtitle>
      <template #append>
        <span class="text-caption text-medium-emphasis">{{ when(c.updatedAt) }}</span>
      </template>
    </v-list-item>
  </v-list>
</template>
