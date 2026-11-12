# How AI coding agents follow or drift from codebase conventions, and what keeps them consistent

Scope note: research done 2026-11-11. Labels used below: **[EVIDENCE]** means a measured result from a study or a vendor eval; **[VENDOR GUIDANCE]** means official docs or blog advice with no measurement; **[PRACTITIONER]** means a write-up or opinion. Most academic items are 2025–2026 arXiv preprints, and peer-review status is noted where known.

## 1. What do the vendors and the agents.md spec recommend about conventions, instruction files, skills, and deterministic checks?

### Takeaway
All the major vendors now say the same thing. Keep the always-loaded instruction file short and limited to what the agent cannot learn from the code: commands, non-obvious decisions, and misleading spots. Put procedures in skills, rules or nested files that load on demand. Anything that must always or never happen goes into deterministic checks (hooks, linters, CI), not prose. Anthropic and OpenAI say this most strongly. OpenAI's Codex team enforced its architecture with custom linters and structural tests, and used AGENTS.md only as a map.

### Cited Findings

**Anthropic: Claude Code best-practices docs** [VENDOR GUIDANCE]
- The docs split instructions into two kinds. Non-deterministic ones are the prompt, CLAUDE.md and skills, where "there's no *guarantee* that it'll follow your instructions". Deterministic ones are hooks, deny rules and managed settings, which "Claude Code applies ... every time" — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Section heading: "Enforce the rules that can't have exceptions". The docs add that if something has to happen every time, it should be "a hook, a deny rule, or a managed setting. `CLAUDE.md` is for guidelines, and Claude is allowed to decide a guideline doesn't apply." — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Heuristic: if you keep adding emphasis to a CLAUDE.md line and Claude still misses it, the line belongs in a hook. The reverse also holds: a hook that only enforces a preference should be deleted — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Keep the enforced set small: "If you ever find yourself at forty of them, most are probably preferences." Their example of a rule that stays in CLAUDE.md is `Prefer named exports`, because it has exceptions — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- What belongs in CLAUDE.md: the commands that confirm work (test, typecheck, lint, and running a single test); "Places where the code is misleading: an old pattern that's everywhere but that new code must not copy"; "Decisions that aren't in the repo"; and "Anything you've had to correct twice already" — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Test before writing anything down: "Could it find this by reading the code? Would it actually go and look? If both are yes, leave it out." The docs also say current models will "find your file layout, your conventions, your test framework" by reading code — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Under "What you can stop doing": "Describe your architecture and file layout in CLAUDE.md — Claude reads the repo itself." Also: ALL-CAPS or IMPORTANT emphasis "mostly makes Claude over-apply the rule". If a rule can't bend, use a hook; if a line gets lost, shorten the file — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- A typecheck line in CLAUDE.md "works most of the time, not every time". To enforce it, use a `Stop` hook that exits 2 and returns the compiler output to Claude. The harness overrides the hook after 8 consecutive blocks — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- Team procedures belong in skills. A skill's full text loads only when relevant, so "A long release procedure sitting in a skill doesn't weigh on your unrelated bug fix." "The CLAUDE.md rule applies to skills too: only write down what Claude can't find on its own." — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)

**Anthropic: Claude Code memory docs** [VENDOR GUIDANCE]
- Target size is "under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." Instructions for one part of the code go in path-scoped `.claude/rules/` files with `paths:` frontmatter. `@imports` do not reduce context cost — [Claude Code memory](https://code.claude.com/docs/en/memory)
- CLAUDE.md "is delivered as a user message after the system prompt ... there's no guarantee of strict compliance, especially for vague or conflicting instructions." Memory is "context, not enforced configuration" — [Claude Code memory](https://code.claude.com/docs/en/memory)
- "If two instructions contradict each other, Claude may pick one arbitrarily". The fix is a periodic review, or `/doctor prompt-audit` to find outdated or conflicting lines and references to files that don't exist — [Claude Code memory](https://code.claude.com/docs/en/memory)

**OpenAI: Codex** [VENDOR GUIDANCE + self-reported case study]
- Codex builds the AGENTS.md chain from the global file, then the repo root down to the current directory, with at most one file per directory. Files closer to the work "override earlier guidance because they appear later in the combined prompt". `AGENTS.override.md` takes priority within a directory. The combined size is capped by `project_doc_max_bytes` (default 32 KiB), and anything past the cap is truncated — [Codex AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- The same guide says to keep rules concise, describe the behaviour to flag plus the exception, and "Reserve formatting and lint checks for CI rather than instructions." — [Codex AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- OpenAI's "Harness engineering" post (Ryan Lopopolo, Feb 11 2026) reports about 1M lines over 5 months with no hand-written code. That figure is self-reported. The team first tried "one big AGENTS.md" and it failed, partly because one large file can't be checked mechanically. They moved to a short AGENTS.md of about 100 lines that serves as a table of contents into a structured `docs/` system of record — [OpenAI, Harness engineering](https://openai.com/index/harness-engineering/) (the original returned 403; content verified through secondary summaries: [ignorance.ai](https://www.ignorance.ai/p/the-emerging-harness-engineering), [yage.ai survey](https://yage.ai/share/harness-engineering-survey-en-20260312.html))
- From the same post, per secondary summaries:
  - Layered architecture (Types → Config → Repo → Service → Runtime → UI) with dependency direction enforced by custom linters that Codex wrote.
  - Structural tests block layer violations before merge.
  - Lint error messages are written to work as remediation instructions for the agent.
  - Dedicated linters and CI jobs check that the docs are current and cross-linked.
  — [ignorance.ai](https://www.ignorance.ai/p/the-emerging-harness-engineering); [yage.ai](https://yage.ai/share/harness-engineering-survey-en-20260312.html)

**agents.md spec** [VENDOR GUIDANCE]
- Suggested sections are build and test commands, code style, security, and commit/PR conventions. "The closest AGENTS.md to the edited file wins; explicit user chat prompts override everything." Agents run the programmatic checks listed in the file and try to fix failures before they finish — [agents.md](https://agents.md/)

**GitHub Copilot** [VENDOR GUIDANCE]
- Repo-wide instructions live in `.github/copilot-instructions.md`. Path-specific `*.instructions.md` files use `applyTo` globs, and both sets apply together. AGENTS.md files are supported anywhere in the repo, and the nearest one takes precedence. Precedence order is personal, then repository, then organization, but all sets are sent. GitHub advises avoiding conflicting instruction sets — [GitHub Docs: repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)
- GitHub's onboarding prompt for generating instructions caps them at 2 pages. It asks for validated bootstrap, build, test, run and lint steps plus a description of CI, and tells the agent to "trust the instructions" and search only when they are incomplete or wrong — [GitHub Docs](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)

**Cursor** [VENDOR GUIDANCE]
- Rules should be "focused, actionable, and scoped" and under 500 lines. Rule types are Always, Auto-attached by glob, Agent-requested by description, and Manual.
- "Reference files instead of copying them" to keep rules from going stale, and add a rule only once the agent repeats a mistake.
- Don't copy a full style guide; use a linter instead. Nested AGENTS.md files are supported, and the more specific one wins.
— [Cursor rules docs](https://cursor.com/docs/context/rules)

**Sourcegraph/Amp** [VENDOR GUIDANCE]
- Amp reads AGENTS.md for "codebase structure, build/test commands, and conventions". It merges files from the current directory, its parents and its subtrees, and falls back to AGENT.md or CLAUDE.md — [Amp AGENTS.md docs](https://ampcode.com/docs/customize/agents-md); [Amp news](https://ampcode.com/news/AGENT.md). I found no Amp blog post with specific guidance on linters or deterministic checks.

**Factory** [PRACTITIONER, vendor blog]
- Prose guidance "does not cause builds to fail, allowing drift to accumulate quietly". AGENTS.md is the "why" and the linter is the "how" and the guarantee: "Achieving 'lint green' becomes the definition of 'Done'."
- Rule categories in agent-focused lint sets: grep-ability (e.g. named exports), glob-ability (predictable file layout), architectural boundaries (no cross-layer imports), security, test placement, observability, and doc signals.
- Factory has an LLM draft each ESLint rule together with its tests and autofix. No quantitative results are reported.
— [Factory, Using linters to direct agents (Alvin Sng, 2025-09-05)](https://factory.com/using-linters-to-direct-agents)

**Thoughtworks Technology Radar** [PRACTITIONER, influential]
- "Agent instruction bloat" is on the Caution ring (April 2026 and Nov 2026 editions). Advice: "convert any instructions you can into deterministic hooks or checks", re-test instructions with each new model ("progression testing"), use progressive disclosure, and prefer hand-written files over LLM-generated ones. The Radar cites Anthropic removing more than 80% of Claude Code's system prompt for its latest models without measurable loss. That claim comes through the Radar; I did not see a primary source for it — [Thoughtworks Radar](https://www.thoughtworks.com/radar/techniques/agent-instruction-bloat)

### Inferences
- The proposed setup maps cleanly onto current vendor guidance:
  - Decisions recorded by the owner (ADRs plus rules.json) are the "decisions that aren't in the repo" category.
  - CI checks are the deterministic tier.
  - Skills that hold only the procedure follow "team procedures go in skills; only write what Claude can't find."
- OpenAI's harness post is the closest public precedent for "owner decisions → machine-checkable rules → linters and structural tests with agent-readable error messages". It is a self-reported case study, not a controlled comparison.
- Vendors disagree on whether conventions belong in the always-loaded file. Anthropic says to leave out what can be read from code. GitHub's generator asks for a fuller onboarding doc of up to 2 pages. The academic evidence in section 2 favours Anthropic's minimal stance.

### Gaps
- I could not fetch OpenAI's harness post directly (HTTP 403). The ~100-line figure, the layering and the linter details come from consistent secondary summaries.
- Cursor and Copilot publish no measurements of how well their rules or instructions are followed.

## 2. Is there evidence that agents copy nearby patterns, that inconsistent codebases cause inconsistent output, that enforced checks beat written instructions, and that adherence decays as instructions grow?

### Takeaway
There is real but uneven evidence.
- **Instruction counts:** following decays measurably as the number of simultaneous instructions grows (IFScale).
- **Within a session:** compliance decays as the session goes on (McMillan 2026).
- **Context files:** they give little or no task benefit and cost 20%+ more (ETH, ICLR 2026).
- **Inferred conventions:** agents get much worse as structural or convention constraints pile up, especially in convention-heavy frameworks (Constraint Decay 2026).
- **Copying repo patterns:** reported by OpenAI ("agents replicate patterns that already exist, good or bad"), but not isolated in a controlled study.
- **Checks vs prose:** no controlled head-to-head study exists. The case rests on vendor docs and on agent PRs needing style and lint fixes in review.

### Cited Findings

**Instruction-count decay**
- **IFScale (Distyl AI, arXiv 2507.11538, NeurIPS 2025)** [EVIDENCE]: tests 500 keyword-inclusion instructions across 20 frontier models. The best model reached only 68% accuracy at 500 instructions. The paper reports three decay patterns (threshold, linear, exponential) and a bias toward earlier instructions. Reasoning models hold up better but vary more at high density — [IFScale on Hugging Face](https://huggingface.co/papers/2507.11538); [NeurIPS 2025](https://neurips.cc/virtual/2025/122417)
  - Caveat: the task is report writing, not coding.

**File structure vs in-session decay**
- **McMillan, "Instruction Adherence in Coding Agent Configuration Files" (arXiv 2605.10039, May 2026)** [EVIDENCE, preprint, single author]
  - Setup: 1,650 Claude Code sessions, 16,050 function-level observations, two TypeScript codebases, Sonnet 4.6 with an Opus 4.6 cross-check.
  - File size, instruction position, file architecture, and contradictions in adjacent config files had no detectable effect. For size and contradiction, Bayes factors (BF10 0.05–0.10) support a true null.
  - The largest effect was within a session: each additional function generated meant about 5.6% lower odds of compliance (OR 0.944), non-monotonic. This replicated on a second codebase and model.
  - Caveat: the target was a single trivial annotation.
  — [arXiv 2605.10039](https://arxiv.org/abs/2605.10039v1)

**Do context files help at all?**
- **Gloaguen, Mündler, Müller, Raychev, Vechev (ETH/LogicStar), "Evaluating AGENTS.md" (arXiv 2602.11988, ICLR 2026)** [EVIDENCE]
  - Setup: Claude Code (Sonnet 4.5), Codex (GPT-5.2, GPT-5.1 mini) and Qwen Code on SWE-bench Lite plus a new AGENTbench of repos that already have developer-written context files.
  - Context files generally did not raise success rates and raised inference cost by more than 20%.
  - Agents follow the instructions well, but repository overviews don't help.
  - Context files are useful for "non-standard coding practices".
  — [arXiv 2602.11988](https://arxiv.org/abs/2602.11988)
  - Secondary summaries add that LLM-generated files cut success by about 0.5–3%, that developer-written files added about +4%, and that generated files helped only when the repo's own docs were removed, so they mostly duplicate existing docs — [themoonlight review](https://www.themoonlight.io/review/evaluating-agentsmd-are-repository-level-context-files-helpful-for-coding-agents); [the-decoder](https://the-decoder.com/context-files-for-coding-agents-often-dont-help-and-may-even-hurt-performance/)
  - Counterpoint: Lulla et al. (2026) reportedly found AGENTS.md is associated with lower runtime and token use. I saw this only second-hand — [search summary via allstacks](https://allstacks.com/blog/agents-md-files-the-research-says-youre-probably-doing-them-wrong)

**Inferred conventions and constraint load**
- **Dente, Satriani, Papotti, "Constraint Decay" (arXiv 2605.06445, May 2026, rev. Sep 2026)** [EVIDENCE]
  - Setup: 80 greenfield and 20 feature tasks across 8 web frameworks under a fixed API contract, scored by end-to-end tests plus static verifiers of structure.
  - Going from baseline to fully specified structural requirements (architecture pattern, database, ORM) costs 27.28 points of assertion pass rate on average.
  - Mid-tier models do well in Flask but much worse in convention-heavy FastAPI and Django.
  - The leading cause is data-layer defects such as query composition and ORM violations.
  - The authors argue that standard benchmarks reward "functionally correct but structurally arbitrary" code.
  — [arXiv 2605.06445](https://arxiv.org/abs/2605.06445)

**Copying existing patterns, good or bad**
- **OpenAI harness post** [self-reported observation]: agents replicate patterns that already exist in the repo, good or bad, and drift is inevitable. The team spent about 20% of its time (Fridays) cleaning "AI slop" until it encoded "golden principles" in the repo and ran recurring background Codex tasks that scan for deviations and open fix PRs — [yage.ai survey](https://yage.ai/share/harness-engineering-survey-en-20260312.html); [ignorance.ai](https://www.ignorance.ai/p/the-emerging-harness-engineering)
- **Anthropic's docs imply the same behaviour.** They tell you to document "an old pattern that's everywhere but that new code must not copy", and their example prompt is "follow the pattern in HotDogWidget.php" — [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- **"LLMs are Bug Replicators" (arXiv 2503.11082, 2025)** [EVIDENCE, adjacent]: on bug-prone Defects4J completion contexts, 44.44% of LLM bugs were identical to the historical bug (GPT-4o: 82.61%), and the correct-to-buggy ratio was about 1:1. GPT-4 accuracy fell from 29.85% to 12.27% in bug-prone contexts per press coverage — [arXiv 2503.11082](https://arxiv.org/html/2503.11082v1); [The Register](https://www.theregister.com/2025/03/19/llms_buggy_code/)
  - Caveat: this measures replication of buggy patterns from context and memory in code completion, not an agent copying a sibling module.
- **Gu et al., "What to Retrieve for Effective RAG Code Generation?" (arXiv 2503.20589, ICSE 2026)** [EVIDENCE]: in-context code and API information help significantly, but retrieved similar code "often introduces noise, degrading results by up to 15%". Showing a near-but-not-matching example can mislead — [arXiv 2503.20589](https://arxiv.org/abs/2503.20589v1)

**Do enforced checks catch what instructions miss?**
- **Agentic pull requests on GitHub** [EVIDENCE]: 50 of 226 modified agentic PRs got style-related revisions in review, such as naming conventions, formatting and linter warnings the tools missed — [On the Use of Agentic Coding (ResearchGate)](https://www.researchgate.net/publication/395649563_On_the_Use_of_Agentic_Coding_An_Empirical_Study_of_Pull_Requests_on_GitHub)
- **Vercel agent evals (Jan 27 2026)** [EVIDENCE, vendor eval]: on Next.js 16 API tasks with build, lint and test pass as the metric, the baseline scored 53%. Adding project-specific info lifted results: the AGENTS.md docs index reached 100%. Full table in section 3 — [Vercel blog](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)

### Inferences
- **Copying the nearest example:** two things support it. The decisive in-context weight of existing code is consistent with the RAG and bug-replicator results, and OpenAI and Anthropic say it directly. So an inconsistent codebase where two patterns coexist is likely to yield inconsistent output depending on which file the agent reads first. This is an inference; no controlled study with an inconsistent and a consistent repo was found.
- **Reading ETH and McMillan together:** the size of the instruction file matters less than (a) whether its content is non-redundant and non-standard, and (b) how far into a long session the agent is. Deterministic end-of-turn or CI checks fit (b) well, because they don't decay with session length.
- **Constraint Decay:** the paper suggests static structural verifiers are needed. Functional tests alone let structurally arbitrary code pass, which supports architecture tests or archrules in CI as distinct from unit tests.

### Gaps
- There is no controlled study comparing "rule in instructions" against "same rule as linter/CI check" on agent compliance or final code quality. The superiority of checks rests on mechanism (they don't depend on the model's choice), vendor guidance and practitioner reports.
- There is no direct measurement of "first pattern read wins" in agentic (multi-file, tool-using) settings.
- Most items are preprints. IFScale is NeurIPS 2025, ETH is ICLR 2026, and Gu et al. is ICSE 2026; McMillan, Constraint Decay, and Xu and Wu (section 4) are not yet peer-reviewed.

## 3. Best practices for agent skills: size, progressive disclosure, scripts vs prose, evals, description and trigger optimization, multiple languages and frameworks

### Takeaway
Anthropic's guidance:
- Keep SKILL.md under 500 lines, with references one level deep.
- Push deterministic or fragile steps into bundled scripts that are run, not read.
- Match the "degree of freedom" to how fragile the task is.
- Build evals before writing docs, at least 3 scenarios tested across models.
- Treat the description as the trigger and make it a little "pushy", because Claude undertriggers.
- For several frameworks, use one overview file with per-domain reference files loaded on demand.

Vercel's eval is the main caution: skills went unused in 56% of cases. Knowledge that must always apply can't depend on a skill being triggered.

### Cited Findings

**Size and structure**
- Keep the SKILL.md body under 500 lines and split content into separate files as it nears that size — [Anthropic skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Only add context Claude doesn't already have: "Does this paragraph justify its token cost?" The examples given are about 50 tokens for a concise version and about 150 for a verbose one — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

**Progressive disclosure**
- Metadata is always loaded, the body loads on trigger, and bundled files load as needed. Anthropic calls this "the core design principle that makes Agent Skills flexible and scalable" — [Anthropic engineering, Equipping agents with Agent Skills (Oct 16 2025)](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)
- Keep references one level deep from SKILL.md. Claude may only partly read nested references, previewing them with `head -100`.
- Reference files over 100 lines should start with a table of contents.
— [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

**Degrees of freedom, scripts vs prose**
- High freedom (prose) suits work where several approaches are valid. Medium freedom (pseudocode or templates) suits work with a preferred pattern. Low freedom ("Run exactly this script ... Do not modify the command") suits fragile work where consistency is critical. The guide's image is "Narrow bridge with cliffs" vs "open field" — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Utility scripts "are more reliable than generated code", save tokens, and "Ensure consistency across uses". "Prefer scripts for deterministic operations." Say whether Claude should run a script or read it as reference. Scripts should handle errors ("Solve, don't defer") and avoid "voodoo constants" — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Feedback loops: "Run validator → fix errors → repeat ... greatly improves output quality." Use plan-validate-execute with verbose validator errors that name available alternatives — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Avoid offering too many options. Give a default with an escape hatch. Use consistent terminology — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

**Multiple domains or frameworks**
- Pattern 2, "Domain-specific organization": SKILL.md is the overview and navigation, and `reference/<domain>.md` holds each domain, "to avoid loading irrelevant context". Organize directories by domain or feature and name files descriptively — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Pattern 3 is conditional details: the base workflow is inline, with links out to variant-specific files — [same](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

**Evals**
- "Create evaluations BEFORE writing extensive documentation." Run without the skill to find gaps, write 3 scenarios, measure a baseline, write minimal instructions, then iterate. Test with Haiku, Sonnet and Opus. Use a Claude-A (author) / Claude-B (user) loop, and watch for skipped reference files, over-reliance on one file, and rules that get ignored — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Anthropic's skill-creator skill:
  - It runs with-skill vs baseline benchmarks.
  - Its analyst pass flags "non-discriminating" assertions (those that pass regardless of the skill) and flaky evals.
  - It optimizes descriptions with 20 trigger queries mixing should-trigger and should-not-trigger cases.
  — local copy of Anthropic's `skill-creator/SKILL.md` (anthropics/skills, installed at `~/.claude/skills/synced/.../skill-creator/SKILL.md`)

**Description and triggering**
- The description is "critical for skill selection" among potentially 100+ skills. Write it in third person and include both what the skill does and when to use it, with concrete trigger terms, in at most 1,024 characters — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- skill-creator: "currently Claude has a tendency to 'undertrigger' skills ... make the skill descriptions a little bit 'pushy'". All "when to use" information goes in the description, not the body — local `skill-creator/SKILL.md` (anthropics/skills)

**Vercel evals: skills vs a passive AGENTS.md index (Jan 2026)** [EVIDENCE, vendor eval, one framework]
- Pass rates by setup:
  - Baseline: 53%
  - Skill (default): 53%
  - Skill plus explicit "use the skill" instructions: 79%
  - Compressed 8 KB docs index in AGENTS.md: 100%
- The skill was never invoked in 56% of cases.
- Wording mattered. "Must invoke the skill" made agents anchor on the docs' patterns and miss project context; "Explore project first, then invoke skill" did better.
- Vercel concludes that passive context wins for general framework knowledge and that skills fit "vertical, action-specific workflows" the user triggers, like an upgrade.
— [Vercel blog](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)

### Inferences
- "Skills hold only the procedure" is consistent with Anthropic (procedures in skills) and with Vercel (skills suit vertical workflows). The binding conventions themselves shouldn't live only in a skill: if the skill doesn't trigger, the rule is invisible. The CI check is what makes a missed trigger harmless.
- A skill that scaffolds and implements across several stacks or languages should follow Pattern 2: one navigation SKILL.md plus a per-stack reference file. Fragile generation steps should be low-freedom scripts, not prose.
- Vercel's anchoring finding suggests a skill should tell the agent to read the target project, including its ADRs and rules.json, before following generic procedure steps.

### Gaps
- Anthropic's 500-line figure is guidance, not a published measurement.
- I found no public eval data on how skill size relates to adherence.
- I found no vendor guidance written specifically for multi-language or multi-framework skills beyond the domain-organization pattern.

## 4. How do agents behave when guidance contradicts the code, and what about "documentation as code" and keeping AGENTS.md short with pointers to sources of truth?

### Takeaway
The strongest new evidence (Xu and Wu, Oct 2026) shows agents side with the instruction file over the existing code about 90% of the time, even when they notice the conflict. One sentence that gives the code precedence flips that to about 91% following the code. Stale or conflicting guidance is therefore actively harmful, not neutral. Vendors respond with short pointer files, nearest-file precedence, periodic audits, and (OpenAI) linters that keep the docs themselves current.

### Cited Findings

**Xu and Wu, "Stale Instruction Files Override the Code in Coding Agents: A One-Sentence Fix" (arXiv 2610.30571, Oct 22 2026)** [EVIDENCE, preprint]
- Setup: 40 Python projects where the instruction file asked for one convention and the code used another (e.g. print vs logging). Claude Code and Codex CLI each added a feature; 320 runs in total.
- Without a precedence sentence, 90.1% of choices followed the stale file and 4.2% followed the code.
- Claude Code noted the conflict in 79 of 80 runs and still followed the file.
- Codex rewrote existing code to match the file in 20 of 80 runs, breaking the project's own tests in 17 of those.
- With one user-level sentence giving existing code precedence, 91.4% followed the code, rewrites stopped, and the test pass rate went from 89.4% to 100%.
- Proposed mechanism: the instruction file arrives as an instruction, while code arrives as tool output, which models are trained to rank lower.
- Limits: small synthetic Python projects, two agents, unattended single tasks.
— [arXiv 2610.30571](https://arxiv.org/abs/2610.30571)

**Partial contrast: McMillan (2026)**
- Contradictions in adjacent configuration files had no detectable effect on compliance with a trivial annotation (BF10 0.05–0.10 supporting a null). That was file-vs-file conflict, not file-vs-code — [arXiv 2605.10039](https://arxiv.org/abs/2605.10039v1)

**Vendor positions on conflicts**
- Anthropic: conflicting instructions mean "Claude may pick one arbitrarily". A user rule and a project rule don't override each other, so keep them consistent. `/doctor prompt-audit` finds stale references and contradictions — [Claude Code memory](https://code.claude.com/docs/en/memory)
- agents.md, Codex, Cursor and Copilot all say the nearest file to the edited code wins, and chat prompts override files — [agents.md](https://agents.md/); [Codex guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md); [Cursor rules](https://cursor.com/docs/context/rules); [GitHub Docs](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)
- GitHub's generator prompt tells the agent to "trust the instructions" and search only if they are incomplete or wrong, which leans toward file over code — [GitHub Docs](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions)

**Documentation as code, short pointer files**
- OpenAI harness: a short AGENTS.md (about 100 lines) acts as a map pointing to a structured `docs/` system of record. Dedicated linters and CI jobs check that the docs are current, cross-linked and well-formed. Recurring "doc-gardening" or garbage-collection agent runs open fix PRs for deviations — [ignorance.ai](https://www.ignorance.ai/p/the-emerging-harness-engineering); [yage.ai](https://yage.ai/share/harness-engineering-survey-en-20260312.html)
- Cursor: "Reference files instead of copying them" so rules don't go stale — [Cursor rules](https://cursor.com/docs/context/rules)
- Anthropic skills: avoid time-sensitive information and keep deprecated patterns in an "Old patterns" section — [Anthropic skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Thoughtworks: instruction files grow "long, conflicting, and outdated". Re-test them with every model and delete what is no longer needed — [Thoughtworks Radar](https://www.thoughtworks.com/radar/techniques/agent-instruction-bloat)

### Inferences
- For the proposed setup, Xu and Wu cut both ways:
  - Recorded rules (ADR plus rules.json) will dominate the code wherever they disagree. That is what you want when the code is legacy, and harmful when the rule is stale.
  - So the rules need a freshness check: CI that verifies the code complies, plus a check that every rule still points at real paths and symbols. That keeps rule and code from silently diverging.
  - Agents should be told explicitly which side wins in each direction:
    - The code wins when a doc is stale.
    - The rule wins for a recorded owner decision, with the legacy code flagged as "don't copy".
- The loan-management AGENTS.md line "When code, a comment and a document disagree, the code is what the system does today. Say so and name the mismatch" is close to Xu and Wu's one-sentence fix. Per that paper it should measurably reduce rewrites toward stale docs. This is an inference; the exact wording wasn't tested.
- "rules.json enforced in CI" addresses the main weakness of docs-as-instructions. A rule that fails a build can't drift silently, and Factory's "lint green = done" and OpenAI's structural tests are working examples.

### Gaps
- Xu and Wu's exact precedence sentence wasn't visible on the abstract page, and I didn't review the full text.
- The study doesn't cover TypeScript or Go, monorepos, or longer multi-step tasks.
- I found no study on agents' behaviour when an ADR conflicts with the code, as opposed to an instruction file conflicting with the code.
