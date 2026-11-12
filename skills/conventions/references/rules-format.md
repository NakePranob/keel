# `.conventions/rules.json`

One file per independently built half. `prove.py` reads `check` and `rules`;
add-unit and change-unit read `units` and `templates`. Other keys are free:
the project may add what its own checks read.

```json
{
  "version": 1,
  "check": ["make", "check"],
  "shared": "../docs/adr/0004-error-body.md",
  "units": {
    "kind": "module",
    "at": "services/{name}",
    "shared": ["lib/"],
    "wiring": ["cmd/server/wiring.go"]
  },
  "templates": [{"name": "lean-module", "dir": ".conventions/templates/lean-module", "like": "services/tag"}],
  "rules": [
    {
      "id": "no-cross-module-import",
      "statement": "A service never imports another service; it declares an interface and wiring passes the implementation.",
      "adr": "docs/adr/0002-layout.md",
      "enforcer": {"tool": "golangci-lint depguard", "version": "2.1.6", "docs": "https://golangci-lint.run/...", "at": ".golangci.yml"},
      "violation": [
        {"path": "services/tag/zz_probe.go", "content": "package tag\n\nimport _ \"example.com/shop/services/order\"\n"}
      ],
      "legal": [
        {"path": "services/tag/zz_probe.go", "content": "package tag\n\nimport _ \"example.com/shop/lib/httpx\"\n"}
      ],
      "exceptions": [{"path": "services/legacy/", "reason": "ADR-0007, removed by 2027-Q1"}]
    },
    {"id": "tenant-filter", "notApplicable": "single company, ADR-0001"},
    {"id": "audit", "open": "who changed what is undecided: QUESTIONS.md Q2"}
  ]
}
```

- `check`: the one command CI runs, as an argv list (or a shell string).
- `rules[].id`: kebab-case, printed by the enforcer on failure.
- `violation` / `legal`: written by the owner's confirmation in step 2, each
  file alone into a scratch copy. Use a probe-looking name (`zz_probe`) so a
  leftover is obvious.
- `exceptions`: existing code the owner chose to keep; each needs a reason
  that points to an ADR. A rule turned off has `notApplicable`, never a
  silent skip.
- `notApplicable` means the decision does not apply to this project (no
  tenants, no audit trail by design). `open` means it applies but is not
  decided yet; prove.py lists it as open, and the report names it. Never put
  an undecided topic under `notApplicable`.
- Bump `version` only when a key changes meaning.
