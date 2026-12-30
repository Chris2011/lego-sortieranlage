import type { Meta, StoryObj } from '@storybook/vue3-vite';
import ReAlert from './ReAlert.vue';

const meta = {
  title: 'UI/ReAlert',
  component: ReAlert,
  argTypes: { tone: { control: 'select', options: ['info', 'success', 'error', 'inverse'] } },
  args: { tone: 'info', icon: 'ℹ️' },
  render: (args) => ({
    components: { ReAlert },
    setup: () => ({ args }),
    template: '<ReAlert v-bind="args">Saved in this browser.</ReAlert>',
  }),
} satisfies Meta<typeof ReAlert>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Info: Story = {};
export const Success: Story = { args: { tone: 'success', icon: '✅' } };
export const Failure: Story = { args: { tone: 'error', icon: '⚠️' } };
export const Inverse: Story = { args: { tone: 'inverse', icon: '✓' } };
