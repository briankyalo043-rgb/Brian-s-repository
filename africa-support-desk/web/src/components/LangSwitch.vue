<script setup>
import { useI18n } from 'vue-i18n';
import { LOCALES, setLocale } from '../plugins/i18n.js';

const { locale, t } = useI18n();
</script>

<template>
  <v-btn-toggle
    :model-value="locale"
    mandatory
    density="compact"
    variant="outlined"
    divided
    color="primary"
    :aria-label="t('common.language')"
    @update:model-value="setLocale"
  >
    <v-btn v-for="l in LOCALES" :key="l.code" :value="l.code" size="small">{{ l.label }}</v-btn>
  </v-btn-toggle>
</template>
