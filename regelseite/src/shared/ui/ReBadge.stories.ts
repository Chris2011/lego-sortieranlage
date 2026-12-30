import type { Meta, StoryObj } from '@storybook/vue3-vite';
import ReBadge from './ReBadge.vue';

const meta = {
  title: 'UI/ReBadge',
  component: ReBadge,
  argTypes: { tone: { control: 'select', options: ['neutral', 'success', 'error', 'primary'] } },
  args: { tone: 'neutral' },
  render: (args) => ({ components: { ReBadge }, setup: () => ({ args }), template: '<ReBadge v-bind="args">active</ReBadge>' }),
} satisfies Meta<typeof ReBadge>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Neutral: Story = {};
export const Success: Story = { args: { tone: 'success' } };
export const Failure: Story = { args: { tone: 'error' } };
export const Primary: Story = { args: { tone: 'primary' } };
