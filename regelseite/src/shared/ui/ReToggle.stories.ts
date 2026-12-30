import type { Meta, StoryObj } from '@storybook/vue3-vite';
import { ref } from 'vue';
import ReToggle from './ReToggle.vue';

const meta = {
  title: 'UI/ReToggle',
  component: ReToggle,
  args: { label: 'Show scale', modelValue: true },
  render: (args) => ({
    components: { ReToggle },
    setup: () => ({ args, on: ref(true) }),
    template: '<ReToggle v-bind="args" v-model="on" /><p class="mt-2 text-sm">Value: {{ on }}</p>',
  }),
} satisfies Meta<typeof ReToggle>;

export default meta;
export const Default: StoryObj<typeof meta> = {};
/** Off and not to be switched, e.g. when the device lacks what it needs (say why next to it). */
export const Disabled: StoryObj<typeof meta> = { args: { disabled: true } };
