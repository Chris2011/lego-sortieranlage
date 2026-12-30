<script setup lang="ts">
import { useI18n } from 'vue-i18n';
import { ReInput } from '@/shared/ui';
import { MAX_STUDS, type StudRange } from './rules';

/** "From – to" in studs; empty means any. */
const range = defineModel<StudRange>({ required: true });
const { label, invalid } = defineProps<{ label: string; invalid: boolean }>();
const { t } = useI18n();
</script>

<template>
  <fieldset>
    <legend class="mb-1 text-sm opacity-70">{{ label }}</legend>
    <div class="flex items-center gap-2">
      <ReInput
        v-for="end in ['from', 'to'] as const"
        :key="end"
        v-model="range[end]"
        type="number"
        min="1"
        :max="MAX_STUDS"
        class="max-w-24"
        :placeholder="t(`rules.${end}`)"
        :aria-label="`${label}, ${t(`rules.${end}`)}`"
        :aria-invalid="invalid"
      />
    </div>
  </fieldset>
</template>
