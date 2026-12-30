import type { Meta, StoryObj } from '@storybook/vue3-vite';
import { ref } from 'vue';
import ReButton from './ReButton.vue';
import ReDialog from './ReDialog.vue';

const meta = {
  title: 'UI/ReDialog',
  component: ReDialog,
  args: { label: 'Command palette', closeLabel: 'Close', open: false },
  render: (args) => ({
    components: { ReDialog, ReButton },
    setup: () => ({ args, open: ref(false) }),
    template: `<ReButton variant="primary" @click="open = true">Open dialog</ReButton>
      <ReDialog v-bind="args" v-model:open="open"><p class="p-6">Escape or a click outside closes it.</p></ReDialog>`,
  }),
} satisfies Meta<typeof ReDialog>;

export default meta;
export const Default: StoryObj<typeof meta> = {};
