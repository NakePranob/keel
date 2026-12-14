# Smell baseline

The Standards pass carries this list even when the project documents no
coding standard. It is a starting set, not a law: the project's own rule
always wins, and every item here is a `judgement`, never a hard violation.
Skip anything a check already enforces and the diff passes.

Name a smell only when the hunk shows it. Cite the file and line, say what
the code does, and give the shortest fix. Do not report a smell you cannot
point at.

## The list

**Mysterious Name.** A function, variable or type whose name does not say
what it does or holds. Fix: rename it. If no honest name comes, the design
is still unclear and the name is the symptom, not the problem.

**Duplicated Code.** The same logic shape appears in more than one hunk or
file in the change. Fix: extract the shared shape and call it from both
places. Before extracting, run the deletion test: if removing the copy does
not concentrate the logic anywhere, delete it instead of wrapping it.

**Long Parameter List.** A signature that carries more arguments than a
reader can hold, usually fields that travel together. Fix: group the fields
into one type, or pass the object that already owns them.

**Feature Envy.** A method that reaches into another object's data more than
its own. Fix: move the method onto the data it envies.

**Data Clumps.** The same few fields or parameters keep appearing together.
Fix: bundle them into one type and pass that.

**Primitive Obsession.** A string or number stands in for a domain concept
that deserves its own type (an id, an amount, a status). Fix: give the
concept a small type that makes the invalid value unrepresentable.

**Repeated Switches.** The same switch or if-cascade on the same type recurs
across the change. Fix: one map both sites share, or polymorphism when the
variants really are open.

**Shotgun Surgery.** One logical change forces scattered edits across many
files in the diff. Fix: gather what changes together into one module.

**Divergent Change.** One file or module is edited for several unrelated
reasons. Fix: split it so each module changes for one reason.

**Speculative Generality.** Abstraction, parameters or hooks added for needs
the spec does not have. Fix: delete it and inline back until a real need
shows.

**Message Chains.** Long `a.b().c().d()` navigation the caller should not
depend on. Fix: hide the walk behind one method on the first object.

**Middle Man.** A class or function that mostly delegates onward. Fix: cut
it and call the real target directly.

**Refused Bequest.** A subclass or implementer ignores or overrides most of
what it inherits. Fix: drop the inheritance and use composition.

**Dead Code.** A function, branch, export or file the change leaves with no
caller. Fix: delete it. A search that finds no caller is evidence; say what
you searched.

**Narrative Comment.** A comment that explains code which should be renamed
or restructured, or that narrates what the next line does. Fix: change the
code, then delete the comment. A comment that records a constraint the code
cannot express is not this smell.

**Overlong Comment.** True and needed, but the one fact the next editor must
know sits among history, ticket numbers and steps of reasoning. Fix: keep the
fact, drop the rest; git and the ADR have it. Several separate facts may need
several lines: judge by what would be lost, not by length. Comments of the same
kind elsewhere in the repo do not endorse it.

## Two rules that bind the list

- **The repo overrides.** A documented project standard, ADR, model unit or
  recorded exception wins. Where it endorses something this list would flag,
  do not report it.
- **Always a judgement call.** Label it `judgement` and say why it matters
  here. A smell that no rule covers still never becomes `must`.
