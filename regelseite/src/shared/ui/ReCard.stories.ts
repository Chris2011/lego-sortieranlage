import type { Meta, StoryObj } from '@storybook/vue3-vite';
import ReCard from './ReCard.vue';

const meta = {
  title: 'UI/ReCard',
  component: ReCard,
  argTypes: { as: { control: 'select', options: ['div', 'li', 'section', 'article'] } },
  args: { as: 'div' },
  render: (args) => ({
    components: { ReCard },
    setup: () => ({ args }),
    template: '<ReCard v-bind="args"><p class="p-4">Card content</p></ReCard>',
  }),
} satisfies Meta<typeof ReCard>;

export default meta;
export const Default: StoryObj<typeof meta> = {};
