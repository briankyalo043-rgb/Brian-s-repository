<script setup>
import { ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useI18n } from 'vue-i18n';
import { useAuth } from '../stores/auth.js';
import LangSwitch from '../components/LangSwitch.vue';

const { t } = useI18n();
const auth = useAuth();
const route = useRoute();
const router = useRouter();

const email = ref('');
const password = ref('');
const busy = ref(false);
const failed = ref(false);

async function submit() {
  busy.value = true;
  failed.value = false;
  try {
    await auth.login(email.value, password.value);
    const next = typeof route.query.next === 'string' && route.query.next.startsWith('/') ? route.query.next : '/inbox';
    router.replace(next);
  } catch {
    failed.value = true;
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <v-main class="d-flex align-center justify-center">
    <v-card width="380" max-width="94vw" class="pa-6" elevation="2">
      <div class="d-flex justify-space-between align-center mb-4">
        <div>
          <div class="text-h6">{{ t('login.title') }}</div>
          <div class="text-body-2 text-medium-emphasis">{{ t('login.subtitle') }}</div>
        </div>
        <LangSwitch />
      </div>
      <v-form @submit.prevent="submit">
        <v-text-field
          v-model="email"
          :label="t('login.email')"
          type="email"
          autocomplete="username"
          variant="outlined"
          required
        />
        <v-text-field
          v-model="password"
          :label="t('login.password')"
          type="password"
          autocomplete="current-password"
          variant="outlined"
          required
        />
        <v-alert v-if="failed" type="error" variant="tonal" density="compact" class="mb-3">
          {{ t('login.error') }}
        </v-alert>
        <v-btn type="submit" color="primary" block size="large" :loading="busy">{{ t('login.submit') }}</v-btn>
      </v-form>
    </v-card>
  </v-main>
</template>
