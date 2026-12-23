# Structure checks

Part of `checks.md`: the model unit and the structure rules.

## The unit others copy

Every later unit copies one, so this is the strongest rule a project has. It
is a real unit, named on the "Copy a new one from" line of Structure. The
project's own check builds and tests it like any other code, so it cannot rot.

- **The project has units** → name the best one. If none shows everything a
  unit does here (each pack lists them under "The model unit shows"), name the
  closest and say in the same line what to take from elsewhere.
- **No code yet, or a pattern the owner chose that no unit has** → write one
  small example unit in the place units live, with one of each thing a unit
  does, tested and wired like a real one. Get its shape from the sources of
  setup step 1 and show the owner the layout first; where a source disagrees
  with the owner, the owner wins. Once a real unit shows the same things,
  point the line there and delete the example.
- **The project already keeps templates** (a generator, a template folder) →
  name that, and make sure the check compiles and tests them; many tools skip
  a dot folder (`tool-hints.md`).

Run the example's tests five times in a row: a flaky one makes every copy
flaky. Then read it against the ADRs. A unit that contradicts one (names,
column case, error codes) is copied faithfully into every later unit. A layer
folder with no file is a name, not a boundary: give each at least one.

## Structure rules

Consider these for every project. The ones it wants get a check, or a row
until they have one; one it turns down is named in the report, and needs no
record unless it passes `adr.md`.

| Name | Rule | An example it must refuse |
|---|---|---|
| `known-places` | Every file lives in a unit, shared code, wiring, migrations or tests. | a file in a new top folder |
| `unit-shape` | A unit has only the folders the model unit has. | a new folder inside a unit |
| `no-cycles` | No import path returns to its start. | two files importing each other |
| `shared-no-unit-import` | Shared code never imports a unit. | a shared file importing a unit |
| `public-surface` | Another unit is entered only through its entry file. | an import of an inner file |
| `layer-<name>` | What this layer may import, for a layered or hexagonal unit. | the domain importing the database client |

A layered unit gets one rule per layer, so a failure names the edge.
