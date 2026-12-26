# Choosing what a part is built with

The framework, libraries and tools of one part: setup steps 1 and 2, and any
later question about them. This file is how to choose; `sources.md` is where to
check. keel recommends no product of its own.

## 1. See the whole work first

List what this part must do by the time people use it, not only what its first
unit does: from the request, the README, specs and tickets, the code, and the
system it replaces. What none of them says, ask the owner in one question: what
comes after the first unit?

From that list, name the **jobs**: work that more than one unit will repeat, or
that is hard to keep right by hand. Writing the code is work too: what keeps it
in one format, finds mistakes before a person does, runs the tests, shows a
change while it is being made, and starts the next unit.

**Now or later.** The known work needs it → propose it now, with everything
else, however far off its first use is: a tool that arrives after the code it
should have shaped means writing that code twice. Nothing known needs it →
`Later` in `QUESTIONS.md`. Every proposal names the work that needs it; "in
case" is not a need.

Putting off what a thing will be, or how it will look, does not put off what it
is written with: the first unit settles that just by being written. It is a job
like the others, proposed now, with a tool that leaves the rest open.

## 2. Fill each job

Take the first that fits, after checking it at its source for the versions in
use:

1. what the language, the framework or an installed dependency already does;
2. a maintained library or tool;
3. code written here: the job is small and will stay small, or it is what the
   product is about. Say so, so that nobody takes it for an oversight.

A framework is chosen the same way: two or three that fit the whole list, and
none at all as one of the options.

## 3. When there is code already

What is installed stays, unless the known work shows where it fails. Look for:

- a job done by hand that 1 or 2 above would do;
- two tools doing one job;
- an installed tool that units go around.

For each, propose to keep, to wrap behind one entry, or to replace, with the
number of places that would change. Working, tested and still enough for the
known work → keep. When replacing is right, the owner decides now, so that new
code uses the new one from today, and `refactor` moves the old code one tool at
a time.

A format for the whole repo is one commit of its own, while no other branch is
open. Branches open → only the files each change touches, until they land.

## 4. Propose it in one message

One table for the whole set, so that the owner can take it all or correct it
line by line; packages that only work together share a line:

| Job | Known work that needs it | Proposed | Instead of | Cost to keep, and to leave |
|---|---|---|---|---|

Every row names a tool, or says `written here`. A row left empty, or waiting for
the work that needs it, brings back the day this table is there to prevent:
write your best proposal, say what could change it, and let the owner correct it.

Under it: what goes to `Later` and why; the versions, where they are pinned for
every machine and CI, and who updates them and when.

Nobody there to answer → the table goes to `QUESTIONS.md`, and whole into the
report: a file named in passing is not a proposal the owner has seen.

A yes settles the choice, and is the yes to install it: at once when it shapes
every unit, else with the first unit that uses it. Until then the "Built with"
line in `AGENTS.md` names it. A line the owner refuses is answered too: record
what does the job instead. A line left without an answer is an open question that
blocks the work it names (`record.md`, "What counts as agreed").
