import type { Meta, StoryObj } from '@storybook/vue3-vite';
import ReEmpty from './ReEmpty.vue';

const meta = {
  title: 'UI/ReEmpty',
  component: ReEmpty,
  args: { icon: 'inbox', title: 'All caught up', text: 'Nothing new in your inbox.' },
  render: (args) => ({ components: { ReEmpty }, setup: () => ({ args }), template: '<ReEmpty v-bind="args" />' }),
} satisfies Meta<typeof ReEmpty>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};
