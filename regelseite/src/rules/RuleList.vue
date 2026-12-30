<script setup lang="ts">
import { useI18n } from 'vue-i18n';
import { ReButton, ReIcon } from '@/shared/ui';
import { MAX_RULES, newRule, type RuleDraft } from './rules';
import RuleItem from './RuleItem.vue';

/** One ordered rule list: the first rule that fits decides. */
const rules = defineModel<RuleDraft[]>({ required: true });
const { title, hint } = defineProps<{ title: string; hint: string }>();
const { t } = useI18n();

function move(index: number, step: -1 | 1) {
  const [rule] = rules.value.splice(index, 1);
  if (rule) {
    rules.value.splice(index + step, 0, rule);
  }
}
</script>

<template>
  <section class="flex flex-col gap-3" :aria-label="title">
    <div>
      <h2 class="text-xl font-semibold">{{ title }}</h2>
      <p class="opacity-70">{{ hint }}</p>
    </div>
    <ol class="flex flex-col gap-3">
      <RuleItem
        v-for="(rule, i) in rules"
        :key="rule.id"
        v-model="rules[i]!"
        :first="i === 0"
        :last="i === rules.length - 1"
        @move="move(i, $event)"
        @remove="rules.splice(i, 1)"
      />
    </ol>
    <div>
      <ReButton :disabled="rules.length >= MAX_RULES" @click="rules.push(newRule(t('rules.newName')))"
        ><ReIcon name="plus" />{{ t('rules.add') }}</ReButton
      >
    </div>
  </section>
</template>
