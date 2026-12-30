<script setup lang="ts">
import ReInput from './ReInput.vue';

/** On/off switch with its visible label: a ReInput checkbox with the switch look and the `switch` role. */
const model = defineModel<boolean>({ required: true });
const { label, disabled = false } = defineProps<{ label: string; disabled?: boolean }>();
</script>

<template>
  <label class="inline-flex cursor-pointer items-center gap-2">
    <ReInput v-model="model" type="checkbox" role="switch" class="toggle toggle-sm toggle-primary" :disabled="disabled" />
    <span class="text-sm">{{ label }}</span>
  </label>
</template>
