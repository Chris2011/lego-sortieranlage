import { useEventListener } from '@vueuse/core';
import { computed, ref, shallowRef } from 'vue';
import type { AppError } from '@/shared/errors';
import { LISTS, problemsOf, toDraft, toPi, type ConfigDraft, type PiConfig } from './rules';
import { loadRules, saveRules } from './rulesApi';

/** The rules being edited: load from the Pi, change the draft, save or go back to the saved state. */
export function useRules() {
  const stored = shallowRef<PiConfig>();
  const draft = ref<ConfigDraft>();
  const error = shallowRef<AppError>();
  const busy = ref(false);
  const saved = ref(false);

  const dirty = computed(
    () =>
      !!stored.value &&
      !!draft.value &&
      JSON.stringify(toPi(draft.value, stored.value)) !== JSON.stringify(toPi(toDraft(stored.value), stored.value)),
  );
  const valid = computed(() => !!draft.value && LISTS.every((list) => draft.value![list].every((rule) => problemsOf(rule).length === 0)));

  async function load() {
    busy.value = true;
    const result = await loadRules();
    busy.value = false;
    error.value = result.ok ? undefined : result.error;
    if (result.ok) {
      stored.value = result.value;
      draft.value = toDraft(result.value);
    }
  }

  async function save() {
    if (!draft.value || !stored.value || !valid.value || busy.value) {
      return;
    }
    busy.value = true;
    const result = await saveRules(toPi(draft.value, stored.value));
    busy.value = false;
    error.value = result.ok ? undefined : result.error;
    saved.value = result.ok;
    if (result.ok) {
      stored.value = result.value;
    }
  }

  function discard() {
    if (stored.value) {
      draft.value = toDraft(stored.value);
      error.value = undefined;
    }
  }

  useEventListener(window, 'beforeunload', (event) => {
    if (dirty.value) {
      event.preventDefault();
    }
  });

  return { draft, error, busy, saved, dirty, valid, load, save, discard };
}
