import type { Meta, StoryObj } from '@storybook/vue3-vite';
import ReIcon from './ReIcon.vue';

const meta = {
  title: 'UI/ReIcon',
  component: ReIcon,
  args: { name: 'check', size: 24 },
  render: (args) => ({ components: { ReIcon }, setup: () => ({ args }), template: '<ReIcon v-bind="args" />' }),
} satisfies Meta<typeof ReIcon>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Default: Story = {};
