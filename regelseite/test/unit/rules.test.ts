import { flushPromises, mount } from '@vue/test-utils';
import { createPinia } from 'pinia';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { newRule, problemsOf, toDraft, toPi, type PiConfig } from '@/rules/rules';
import RulesPage from '@/rules/RulesPage.vue';
import { i18n } from '@/shared/i18n/i18n';
// the file the Pi starts with
import shipped from '../../../pi/regeln.json';

const config = shipped as PiConfig;
const ownRules: PiConfig = { ...config, modus: 'regeln' };

const answer = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });

async function mountPage(fetchMock: typeof fetch) {
  vi.stubGlobal('fetch', fetchMock);
  const page = mount(RulesPage, { global: { plugins: [createPinia(), i18n] } });
  await flushPromises();
  const button = (name: string) => page.findAll('button').find((b) => b.text() === name || b.attributes('aria-label') === name)!;
  return { page, button };
}

afterEach(() => vi.unstubAllGlobals());

describe('rule conversion', () => {
  it('gives back the shipped file unchanged', () => {
    expect(toPi(toDraft(config), config)).toEqual(config);
  });

  it('opens a half-filled range on the other side and leaves empty conditions out', () => {
    const rule = { ...newRule(' Long '), length: { from: 8, to: '' as const } };
    expect(toPi({ mode: 'regeln', groesse: [rule], farbe: [] }, config).groesse).toEqual([{ name: 'Long', kiste: 6, laenge: [8, 16] }]);
  });

  it.each([
    [{ name: ' ' }, ['name']],
    [{ length: { from: 5, to: 2 } }, ['length']],
    [{ width: { from: 1.5, to: '' as const } }, ['width']],
    [{ width: { from: '' as const, to: 17 } }, ['width']],
    [{}, []],
  ])('finds the problems of %j', (change, problems) => {
    expect(problemsOf({ ...newRule('x'), ...change })).toEqual(problems);
  });
});

describe('RulesPage', () => {
  it('hides the own rules while the machine decides', async () => {
    const { page } = await mountPage(vi.fn(async () => answer(config)));
    expect(page.findAll('li')).toHaveLength(0);
    await page.get('select').setValue('regeln');
    expect(page.findAll('li')).toHaveLength(config.groesse.length + config.farbe.length);
  });

  it('moves a rule and saves the new order', async () => {
    const fetchMock = vi.fn(async (_url: unknown, init?: RequestInit) => answer(init?.body ? JSON.parse(String(init.body)) : ownRules));
    const { page, button } = await mountPage(fetchMock as typeof fetch);
    expect(button('Save').attributes('disabled')).toBeDefined();

    await button(`Move ${config.groesse[0]!.name} down`).trigger('click');
    await button('Save').trigger('click');
    await flushPromises();

    const sent = JSON.parse(String(fetchMock.mock.calls[1]![1]!.body)) as PiConfig;
    expect(sent.groesse.map((r) => r.name).slice(0, 2)).toEqual([config.groesse[1]!.name, config.groesse[0]!.name]);
    expect(page.text()).toContain('Saved');
    expect(button('Save').attributes('disabled')).toBeDefined();
  });

  it('keeps the changes when the Pi refuses them', async () => {
    const fetchMock = vi.fn(async (_url: unknown, init?: RequestInit) => (init?.body ? answer({ fehler: 'nope' }, 400) : answer(ownRules)));
    const { page, button } = await mountPage(fetchMock as typeof fetch);
    await button('Add rule').trigger('click');
    await button('Save').trigger('click');
    await flushPromises();
    expect(page.get('[role=alert]').text()).toContain('nope');
    expect(page.text()).toContain('Changes not saved yet');
  });

  it('does not save an impossible range', async () => {
    const { page, button } = await mountPage(vi.fn(async () => answer(ownRules)));
    await page.get('input[type=number]').setValue('99');
    expect(page.text()).toContain('Long side: whole numbers');
    expect(button('Save').attributes('disabled')).toBeDefined();
  });

  it.each([
    ['no connection', async () => Promise.reject(new TypeError('failed'))],
    ['an answer that is no JSON', async () => new Response('<html>')],
  ])('says that the Pi does not answer: %s', async (_name, fetchMock) => {
    const { page, button } = await mountPage(vi.fn(fetchMock));
    expect(page.get('[role=alert]').text()).toContain('server.py');
    expect(button('Try again').exists()).toBe(true);
  });
});
