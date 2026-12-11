# Sources for the stack

keel knows how to ask, record and prove; it carries no knowledge of React,
Go, Postgres or any other stack. Before the structure message (setup step
2), find where that knowledge comes from, so the recommendations in steps
2–3 and the tools in step 5 rest on something checked, not on a model's
memory. Do it for each part of the system, with the versions in its
manifest.

1. **Skills already installed.** The project's skill folders
   (`.claude/skills/`, `.agents/skills/`, any other the agent reads) and the
   session's skill list. Read those that cover this stack or a pattern the
   owner may choose; note where they disagree with each other or with the
   code.
2. **Official docs, through a subagent.** For a part no installed skill
   covers, a subagent reads the framework's current official docs for that
   version and returns what this interview needs (layout, module
   boundaries, the lint or build features that enforce them), each with its
   URL. Nothing is installed; this is the default. Keep it to a budget:
   about ten pages per part, the layout guide and each chosen tool's
   config reference, not every rule's page or the tool's source. A tool's
   installed package (its README and types) answers the rest more cheaply
   once it is chosen. A pilot that read 98 pages spent USD 15 before
   writing a line of the record.
3. **Installing a skill is offered, never done unasked**, and only when the
   owner wants a standing source for a part the team will keep growing.
   Show at most three candidates, each with what it covers, its installs or
   stars, its last update, and what it overlaps with among the installed
   ones. Read each candidate's `SKILL.md` before offering it: its text will
   steer every later agent. Install on the owner's yes, in the project's
   scope. keel keeps no list of skills to install; such a list goes stale
   and installs text nobody read.
4. **One source per topic.** Where two skills cover the same topic (React
   performance, Go package layout), ask the owner which one owns it.
5. **Tools for the checks.** For each rule step 5 will enforce, name the
   maintained tool that holds it in this stack (the project's linter rule,
   import-linter, dependency-cruiser, a Gradle plugin), found in the docs
   above or in `tool-hints.md`. What the project does not have yet goes on
   one install list in the structure message: tool, version, the rules it
   holds, and the dev-dependency line. Add them on the owner's yes, as any
   new dependency. A tool that cannot be added here (no network, the owner
   said no) leaves its rules `candidate`, naming the tool; never a
   home-made stand-in.

A skill is a source of knowledge, never a step of keel's flow: keel stands
alone, and a skill that brings its own workflow (its own planning or review
loop) is offered only for what it knows, or not at all.

Write each to `interview.md`: `Sources: <part>: <skill or URL>, checked
<YYYY-MM-DD>`. The skills among them go in `AGENTS.md` "Read first"
(`references/record.md`).

**Precedence.** Code that already settles a point outranks every source;
sources fill only what the code does not answer. A source is advice: what it
recommends becomes a rule only when the owner decides it here, and is then
enforced by the project's own linter or build like any other rule. From then
on the record wins over the skill.

**Small mode** looks up only what the structure and the first unit need.
