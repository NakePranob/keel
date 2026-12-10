Labels: build
Status: done

# `correct` — a behavioural probe replaces the source file

**What to build:** the pilot found that `correct` step 3 said "the smallest
file that still shows it" but not that a behavioural probe replaces the real
source file. A new test file alone cannot make a behaviour wrong, so the first
probe in the pilot proved nothing.

**Blocked by:** None

**Done when:**
- [x] step 3 says the probe replaces the source file
- [x] step 3 says the test must name the rule id and the file, so `prove` sees it
- [x] the sentence was exercised in the same pilot after the edit

## Result

Done 2026-12-09, found during `docs/pilot-correct-2026-12-09.md`.
