# 0001 Feature boundaries

Status: accepted
Tools: node:test on node 24.18.0, checked 2026-11-12 from `node --version`

Each feature lives in `src/features/<name>` and other features use it only through its `index.ts`; `src/shared` never imports a feature. New features are copied from `.conventions/templates/feature`. Enforced by `src/boundaries.test.ts` in `npm run check`.
