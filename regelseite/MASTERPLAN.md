# Regelseite – master plan

Rules page for the LEGO sorting plant: decide in the browser which part goes into which box.

## 1. Goal

The owner of the sorting plant decides in the browser which part goes into which box, without editing `pi/regeln.json`. Done: rules can be loaded, changed, ordered and saved on the Pi, on phone and desktop, in German and English.

## 2. Architecture

- Package by feature ([ADR-001](docs/adr/001-package-by-feature.md)), own UI library `Re*` ([ADR-002](docs/adr/002-own-ui-library.md)), tooling ([ADR-003](docs/adr/003-tooling.md)).
- Rules for code: [docs/llm-wiki/](docs/llm-wiki/README.md).

## 3. Status

### Phase 1 – first usable version

- [x] Project created with create-web-stack (2026-12-30)
- [x] Describe the goal in section 1
- [x] Rules page with `pi/server.py` (2026-12-30)
- [ ] Try it on the real Pi

## 4. Log

Newest first: date, what, notes.

- 2026-12-30: Rules page built. The draft in `src/rules/rules.ts` is the form; the German names are the wire format of the Pi.
- 2026-12-30: Project created with create-web-stack.
