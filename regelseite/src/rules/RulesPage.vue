<script setup lang="ts">
import { computed } from 'vue';
import { useI18n } from 'vue-i18n';
import { useSettings } from '@/settings/settings';
import { errorText } from '@/shared/i18n/i18n';
import { ReAlert, ReButton, ReIcon, ReIconButton, ReSelect } from '@/shared/ui';
import RuleList from './RuleList.vue';
import { LISTS } from './rules';
import { useRules } from './useRules';

const { t } = useI18n();
const settings = useSettings();
const { draft, error, busy, saved, dirty, valid, load, save, discard } = useRules();
const modes = computed(() => (['auto', 'regeln'] as const).map((value) => ({ value, label: t(`rules.modes.${value}`) })));
const status = computed(() => {
  if (!valid.value) {
    return t('rules.invalid');
  }
  if (dirty.value) {
    return t('rules.unsaved');
  }
  return saved.value ? t('rules.saved') : '';
});

void load();
</script>

<template>
  <div class="flex flex-col gap-8">
    <header class="flex items-start justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold">{{ t('rules.title') }}</h1>
        <p class="opacity-70">{{ t('rules.lead') }}</p>
      </div>
      <ReIconButton :label="settings.dark ? t('rules.lightTheme') : t('rules.darkTheme')" @click="settings.toggleTheme()">
        <ReIcon :name="settings.dark ? 'sun' : 'moon'" />
      </ReIconButton>
    </header>

    <ReAlert v-if="error" tone="error">
      {{ errorText(error) }}
      <template v-if="!draft" #actions>
        <ReButton size="sm" :disabled="busy" @click="load()">{{ t('rules.retry') }}</ReButton>
      </template>
    </ReAlert>
    <p v-if="!draft && busy" role="status">{{ t('rules.loading') }}</p>

    <template v-if="draft">
      <section class="flex flex-col items-start gap-2">
        <h2 class="text-xl font-semibold">{{ t('rules.mode') }}</h2>
        <ReSelect v-model="draft.mode" :options="modes" :label="t('rules.mode')" />
        <p class="opacity-70">{{ t(`rules.modeHint.${draft.mode}`) }}</p>
      </section>

      <template v-if="draft.mode === 'regeln'">
        <RuleList
          v-for="list in LISTS"
          :key="list"
          v-model="draft[list]"
          :title="t(`rules.lists.${list}`)"
          :hint="t(`rules.listHint.${list}`)"
        />
      </template>

      <footer class="sticky bottom-0 -mx-4 flex flex-wrap items-center gap-3 border-t border-base-300 bg-base-100 px-4 py-3">
        <p class="basis-full text-sm sm:flex-1 sm:basis-auto" role="status">{{ status }}</p>
        <ReButton variant="ghost" :disabled="!dirty || busy" @click="discard()">{{ t('rules.discard') }}</ReButton>
        <ReButton variant="primary" :disabled="!dirty || !valid || busy" @click="save()">{{ t('rules.save') }}</ReButton>
      </footer>
    </template>
  </div>
</template>
