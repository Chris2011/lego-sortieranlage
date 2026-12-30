import type { Meta, StoryObj } from '@storybook/vue3-vite';
import ReIconButton from './ReIconButton.vue';

const meta = {
  title: 'UI/ReIconButton',
  component: ReIconButton,
  argTypes: { size: { control: 'select', options: ['xs', 'sm', 'md'] } },
  args: { label: 'Settings', size: 'md' },
  render: (args) => ({ components: { ReIconButton }, setup: () => ({ args }), template: '<ReIconButton v-bind="args">⚙️</ReIconButton>' }),
} satisfies Meta<typeof ReIconButton>;

export default meta;
export const Default: StoryObj<typeof meta> = {};
