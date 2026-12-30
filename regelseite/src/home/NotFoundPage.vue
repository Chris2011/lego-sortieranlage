<script setup lang="ts">
import { useI18n } from 'vue-i18n';
import { ReButton } from '@/shared/ui';

const { t } = useI18n();
</script>

<template>
  <section class="flex flex-col items-start gap-4">
    <h1 class="text-2xl font-semibold">{{ t('notFound.title') }}</h1>
    <ReButton to="/">{{ t('notFound.home') }}</ReButton>
  </section>
</template>
