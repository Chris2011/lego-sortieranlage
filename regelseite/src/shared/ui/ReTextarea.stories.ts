import type { Meta, StoryObj } from '@storybook/vue3-vite';
import { ref } from 'vue';
import ReTextarea from './ReTextarea.vue';

const meta = {
  title: 'UI/ReTextarea',
  component: ReTextarea,
  args: { rows: 2, modelValue: '' },
  render: (args) => ({
    components: { ReTextarea },
    setup: () => ({ args, text: ref('') }),
    template: '<ReTextarea v-bind="args" v-model="text" placeholder="Ask something…" aria-label="Message" />',
  }),
} satisfies Meta<typeof ReTextarea>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};
/** Taller, for longer texts. */
export const Tall: Story = { args: { rows: 5 } };
