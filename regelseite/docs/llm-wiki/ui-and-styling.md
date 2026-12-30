---
title: UI and styling
sources: [docs/adr/002-own-ui-library.md, src/app/styles.css, src/shared/ui/index.ts, test/unit/uiLibrary.test.ts]
updated: 2026-12-30
---

# UI and styling

Tailwind CSS 4 with **daisyUI 5** (CSS only) and the own library `src/shared/ui/` (`Re*`), imported from `@/shared/ui` ([ADR-002](../adr/002-own-ui-library.md)). The library imports nothing from the app and knows nothing about Regelseite: texts come in as props or slots.

## The `Re*` library

| Component | Use for |
| --- | --- |
| `ReButton` | the base button: `variant` default, primary, success, error, ghost, outline, bare; `size` xs–lg; `to` router link, `href` link |
| `ReIconButton` | icon-only button; `label` required (name + tooltip) |
| `ReInput`, `ReTextarea`, `ReSelect`, `ReToggle` | form controls, all `v-model` |
| `ReDialog` | modal on native `<dialog>`, `v-model:open` |
| `ReCard`, `ReAlert`, `ReBadge` | surface; message box (`role` alert for errors, status otherwise); status label |
| `ReEmpty` | empty state: icon, title, one sentence, optional action |
| `ReIcon` | an icon by name from `src/shared/ui/icons.ts`; unknown names fall back to `circle`. Decorative unless `label` is given |

## Rules

- **Outside `src/shared/ui/` there are no raw `<button>`, `<input>`, `<select>`, `<textarea>` and no daisyUI component classes (`btn`, `card`, `menu` …).** `test/unit/uiLibrary.test.ts` fails on one. Missing a building block? Add a `Re*` component.
- Library components build on one base per control: `ReButton` (every raw `<button>`) and `ReInput` (every raw `<input>`).
- Clickables that only look different use `ReButton` with `variant="bare"`. Anything that navigates is a link, never a button with a click handler.
- Small components, one job each. Controls with a fixed layout take props; add a slot only when a real caller needs free content.
- Classes per prop come from maps with full class names (`VARIANTS[variant]` in `src/shared/ui/ReButton.vue`), never built as `btn-${variant}`: Tailwind only finds full names.
- Icons only through `ReIcon` and the one list in `src/shared/ui/icons.ts`.
- Every library component has a story next to it (`src/shared/ui/ReButton.stories.ts`), one per variant; `npm run storybook` shows both themes. The guard test checks the story exists.

## Colours and themes

- Themes `regelseite-light` and `regelseite-dark` in `src/app/styles.css`; `data-theme` on `<html>` is set by `src/settings/settings.ts`. `dark:` follows the chosen theme.
- Use theme names only: `bg-base-100/200/300`, `text-base-content`, `text-primary`, `text-error` … Never hex or Tailwind palette colours in components. Muted text is `opacity-70`.
- Motion: short and soft, 150–250 ms ease-out; `prefers-reduced-motion` switches it off (`src/app/styles.css`).

## Layout

- Mobile first. Check at 375 px: no horizontal page scroll; wide tables scroll inside their own box.
- Targets at least 24 px (WCAG 2.2 AA), main actions on phones 44 px.
- Nothing may jump: reserve room for messages and details that appear.
