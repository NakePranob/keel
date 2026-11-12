# Agent guidance

- A feature lives in `src/features/<name>/` with an `index.ts` that is its only public surface. Copy `.conventions/templates/feature/` for a new one; never write one from scratch.
- Other features import only `../<feature>/index.ts`. `src/shared/` never imports a feature.
- Money is integer satang (`docs/adr/0002-money.md`).
- `npm run check` must pass. Rules: `.conventions/rules.json`; decisions: `docs/adr/`.
