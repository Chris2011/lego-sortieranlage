/** Wire format of `pi/regeln.json`; the German names belong to the Pi program (pi/regeln.py checks the same limits). */
export interface PiRule {
  name: string;
  kiste: number;
  form?: Shape;
  laenge?: [number, number];
  breite?: [number, number];
  farbe?: Colour[];
}
export interface PiConfig {
  modus: 'auto' | 'regeln';
  band_mm_s: number;
  vorschub_mm: number;
  groesse: PiRule[];
  farbe: PiRule[];
}

export const SHAPES = ['rechteck', 'rund', 'sonst'] as const;
export const COLOURS = ['rot', 'orange', 'gelb', 'gruen', 'blau', 'violett', 'weiss', 'grau', 'schwarz'] as const;
export const BOXES = ['1', '2', '3', '4', '5', '6'] as const;
export const LISTS = ['groesse', 'farbe'] as const;
export const MAX_STUDS = 16;
export const MAX_NAME = 60;
export const MAX_RULES = 50;

export type Shape = (typeof SHAPES)[number];
export type Colour = (typeof COLOURS)[number];
export type Box = (typeof BOXES)[number];

/** An empty number field gives ''. */
export type Studs = number | '';
export interface StudRange {
  from: Studs;
  to: Studs;
}

/** A rule as the form edits it: every condition is there, an empty one means "any". */
export interface RuleDraft {
  id: number;
  name: string;
  box: Box;
  shape: Shape | '';
  length: StudRange;
  width: StudRange;
  colours: Colour[];
}
export interface ConfigDraft {
  mode: PiConfig['modus'];
  groesse: RuleDraft[];
  farbe: RuleDraft[];
}

let lastId = 0;

export function newRule(name: string): RuleDraft {
  return { id: ++lastId, name, box: '6', shape: '', length: { from: '', to: '' }, width: { from: '', to: '' }, colours: [] };
}

function toDraftRule(rule: PiRule): RuleDraft {
  const range = (r?: [number, number]): StudRange => ({ from: r?.[0] ?? '', to: r?.[1] ?? '' });
  return {
    id: ++lastId,
    name: rule.name,
    box: String(rule.kiste) as Box,
    shape: rule.form ?? '',
    length: range(rule.laenge),
    width: range(rule.breite),
    colours: [...(rule.farbe ?? [])],
  };
}

export function toDraft(config: PiConfig): ConfigDraft {
  return { mode: config.modus, groesse: config.groesse.map(toDraftRule), farbe: config.farbe.map(toDraftRule) };
}

const isAny = (range: StudRange) => range.from === '' && range.to === '';
/** A half-filled range is open on the other side. */
const bounds = (range: StudRange): [number, number] => [range.from === '' ? 1 : range.from, range.to === '' ? MAX_STUDS : range.to];

function toPiRule(rule: RuleDraft): PiRule {
  return {
    name: rule.name.trim(),
    kiste: Number(rule.box),
    ...(rule.shape && { form: rule.shape }),
    ...(!isAny(rule.length) && { laenge: bounds(rule.length) }),
    ...(!isAny(rule.width) && { breite: bounds(rule.width) }),
    ...(rule.colours.length > 0 && { farbe: [...rule.colours] }),
  };
}

/** `base` keeps what the page does not edit (belt speed and step). */
export function toPi(draft: ConfigDraft, base: PiConfig): PiConfig {
  return { ...base, modus: draft.mode, groesse: draft.groesse.map(toPiRule), farbe: draft.farbe.map(toPiRule) };
}

export const matchesEverything = (rule: RuleDraft) => !rule.shape && isAny(rule.length) && isAny(rule.width) && rule.colours.length === 0;

export type RuleProblem = 'name' | 'length' | 'width';

export function problemsOf(rule: RuleDraft): RuleProblem[] {
  const problems: RuleProblem[] = [];
  const name = rule.name.trim();
  if (!name || name.length > MAX_NAME) {
    problems.push('name');
  }
  for (const side of ['length', 'width'] as const) {
    const [from, to] = bounds(rule[side]);
    if (![from, to].every((n) => Number.isInteger(n) && n >= 1 && n <= MAX_STUDS) || from > to) {
      problems.push(side);
    }
  }
  return problems;
}
