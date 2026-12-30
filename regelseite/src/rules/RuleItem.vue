<script setup lang="ts">
import { computed, useId } from 'vue';
import { useI18n } from 'vue-i18n';
import { ReBadge, ReButton, ReCard, ReIcon, ReIconButton, ReInput, ReSelect } from '@/shared/ui';
import { BOXES, COLOURS, MAX_NAME, matchesEverything, problemsOf, SHAPES, type Colour, type RuleDraft } from './rules';
import StudRangeField from './StudRangeField.vue';

const rule = defineModel<RuleDraft>({ required: true });
const { first, last } = defineProps<{ first: boolean; last: boolean }>();
defineEmits<{ move: [step: -1 | 1]; remove: [] }>();
const { t } = useI18n();
const nameId = useId();

const problems = computed(() => problemsOf(rule.value));
const boxOptions = computed(() => BOXES.map((value) => ({ value, label: t('rules.box', { n: value }) })));
const shapeOptions = computed(() => ['' as const, ...SHAPES].map((value) => ({ value, label: t(`rules.shapes.${value || 'any'}`) })));

function toggleColour(colour: Colour) {
  const chosen = rule.value.colours;
  rule.value.colours = chosen.includes(colour) ? chosen.filter((c) => c !== colour) : [...chosen, colour];
}
</script>

<template>
  <ReCard as="li">
    <div class="flex flex-wrap items-end gap-3">
      <div class="min-w-48 flex-1">
        <label :for="nameId" class="mb-1 block text-sm opacity-70">{{ t('rules.name') }}</label>
        <ReInput :id="nameId" v-model="rule.name" :maxlength="MAX_NAME" :aria-invalid="problems.includes('name')" />
      </div>
      <ReSelect v-model="rule.box" :options="boxOptions" :label="t('rules.boxLabel', { name: rule.name })" />
      <div class="flex">
        <ReIconButton :label="t('rules.up', { name: rule.name })" :disabled="first" @click="$emit('move', -1)"
          ><ReIcon name="up"
        /></ReIconButton>
        <ReIconButton :label="t('rules.down', { name: rule.name })" :disabled="last" @click="$emit('move', 1)"
          ><ReIcon name="down"
        /></ReIconButton>
        <ReIconButton :label="t('rules.remove', { name: rule.name })" @click="$emit('remove')"><ReIcon name="delete" /></ReIconButton>
      </div>
    </div>

    <div class="flex flex-wrap items-end gap-x-6 gap-y-3">
      <div>
        <span class="mb-1 block text-sm opacity-70" aria-hidden="true">{{ t('rules.shape') }}</span>
        <ReSelect v-model="rule.shape" :options="shapeOptions" :label="t('rules.shape')" />
      </div>
      <StudRangeField v-model="rule.length" :label="t('rules.length')" :invalid="problems.includes('length')" />
      <StudRangeField v-model="rule.width" :label="t('rules.width')" :invalid="problems.includes('width')" />
    </div>

    <div role="group" :aria-label="t('rules.colours')" class="flex flex-wrap items-center gap-2">
      <span class="text-sm opacity-70" aria-hidden="true">{{ t('rules.colours') }}</span>
      <ReButton
        v-for="colour in COLOURS"
        :key="colour"
        size="sm"
        :variant="rule.colours.includes(colour) ? 'primary' : 'outline'"
        :aria-pressed="rule.colours.includes(colour)"
        @click="toggleColour(colour)"
      >
        {{ t(`rules.colour.${colour}`) }}
      </ReButton>
      <ReBadge v-if="rule.colours.length === 0">{{ t('rules.anyColour') }}</ReBadge>
    </div>

    <p v-for="problem in problems" :key="problem" class="text-sm text-error" role="alert">{{ t(`rules.problems.${problem}`) }}</p>
    <p v-if="matchesEverything(rule)" class="text-sm opacity-70">{{ t(last ? 'rules.everything' : 'rules.everythingBlocks') }}</p>
  </ReCard>
</template>
