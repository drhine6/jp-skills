---
name: consolidation-factory
description: Use when a codebase-wide consolidation or cleanup goal is too big for one PR or one component — "move all CSS into components/ui", "no className outside the design system", "one reusable table for the whole admin dashboard", "kill every MUI import", "one fetch client", "replace all hand-rolled modals", "dedupe our forms". Turns the goal into a measurable invariant, counts every violation with a census script, grows the shared primitives first, lands a ratchet so the count can only go down, files a Linear epic of small slices after the user approves, then runs the slices in parallel dark-factory style and opens reviewed PRs with before/after evidence for the user to merge. Use it even when the user only names the end state ("project no CSS", "we should have one table") and not the process, and for any multi-week cleanup program that needs to survive across sessions.
---

# Consolidation Factory

## Overview

A consolidation goal says where something must live and where it must not. This skill turns
that sentence into a number, makes the number unable to go up, and then drives it to zero in
small, reviewable PRs run in parallel.

**CHARTER → CENSUS → PRIMITIVES → PLAN → RATCHET → PILOT → FAN-OUT → REPORT → (next wave)**

The user decides four things, and nothing else: the charter, the primitive API, the plan, and
any finding that changes scope. Everything between those gates runs without asking. The user
merges every PR.

This skill owns the program: the invariant, the count, the order and the lock. It borrows the
rest. A borrowed skill that is not installed is not a blocker: do the step directly and say so.

| Need | Use |
|---|---|
| One component with several forms (a single winner to pick) | `consolidate-component`, as a sub-run |
| One ticket end to end in a worktree | `jp-pipeline` with `don't merge` |
| Parallel ticket fan-out mechanics, context firewall, outcome schema | `jp-dark-factory` §3, §4, §8 |
| Ticket wording | `jp-filing-agent-tasks` |
| Ship verdict per PR | `jp-pr-review-toolkit` |
| Before/after images | `consolidate-component`'s `references/before-after.md`, `scripts/capture.sh` |
| Proof in the running app | the repo's `verify-*` skill, else `jp-smoke-test` |
| The final lint lock | `jp-correct` |

## When to use, and when not

Size the job before you pick a tool. The census (Step 2) gives the real number; until then,
estimate from a quick search and say it is an estimate.

| Tier | Signal | Tool |
|---|---|---|
| S | One component, under ~150 sites, one winner to choose | `consolidate-component` directly |
| M | One pattern, ~5–40 files, one epic, 1–3 waves (e.g. admin tables) | this skill, one epic |
| L | A rule over the whole app, hundreds of files (e.g. no CSS outside `components/ui`) | this skill, a **program**: one epic per milestone, many sessions |

Do not use it for a redesign (what the thing looks like changes everywhere; design first),
for a single bug, or when the user wants only an audit (`jp-code-quality-audit`).

## Non-negotiable constraints

1. **The invariant is a check a machine can run.** "Cleaner CSS" is not a charter.
   "`className=` appears in no `.tsx` file outside `components/ui`, stories and tests excepted"
   is. If you cannot write the census pattern, the charter is not done.
2. **Primitives before migrations.** A slice that needs a primitive that does not exist will
   invent a local one, and the program then creates the mess it exists to remove. Every
   primitive gap found in the census is its own ticket in an earlier wave than its callers.
3. **Closed APIs.** Shared primitives take named variants and nothing else: no `className`, no
   `style`, no `sx`, no exported class recipe. A look the variants cannot express is a new
   variant, decided once at the primitive. This is the whole lock for a no-CSS program: if
   primitives accept `className`, the className just moves one level down. (See
   `consolidate-component` constraint 2 for why a UI kit's own convention does not override this.)
4. **The ratchet lands before the migration.** The first merged PR of the program makes the
   count unable to grow. Without it, the team adds violations as fast as the factory removes
   them, and the number never reaches zero.
5. **Replace, do not wrap.** A shared component that renders the old one keeps the old one
   alive, and the lock can never land.
6. **Every slice is small enough to read.** About 25 files per PR, and about 150 sites edited by
   hand. Codemod output does not count toward the site limit: it lands as its own commit, which
   the reviewer checks as mechanical (the codemod plus a sample), and the hand edits come after
   it in a separate commit. A flat site ceiling would turn a whole-app program into hundreds of
   PRs that nobody can schedule. Split by product area, never by violation type across the app:
   a reviewer can judge "the payouts pages" but not "200 margin classes".
7. **Every visible change carries a before/after image.** Zero-visual-change PRs say so and show
   one image that proves it.
8. **Context firewall.** The principal reads census output, plans and outcome blocks, never
   file bodies or diffs. `jp-dark-factory` §3 applies verbatim.
9. **The user merges.** Open PRs as ready, reviewed, green, with evidence. Never run
   `gh pr merge`. Never force-push a shared branch.
10. **The repo's rules win** (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`): branch base, stacked
    PR convention, PR title format, ticket labels, whether local builds are wanted. They never
    override constraint 3. Watch for rules that trigger on *touching* a file ("a file you modify
    significantly must also move to useQuery / the new form library / typed converters"). Decide
    in the charter whether a markup-only slice counts as significant, and write the answer into
    every brief; otherwise each lane decides alone and some slices become refactors.

## Step 1 — CHARTER (gate 1)

1. Snapshot git state; note unrelated dirty files as excluded. Read the repo's rules
   (constraint 10). If the work maps to a Linear project, read its description too.
2. Write the charter, six lines, and show it:

   ```
   Goal:        <one sentence, the user's words>
   Home:        <where the thing may live, e.g. apps/web-app/src/components/ui>
   Violation:   <regex(es) the census counts>, in <file globs>
   Exempt:      <stories, tests, generated files, vendored code — each with a reason>
   Done:        <census total = 0 and the lock rule is an error in CI>
   Not in scope:<what this program will not change, e.g. visual redesign, native apps>
   ```

3. Name the edge cases that decide the scope, and propose an answer for each. For a no-CSS
   program these are: `className` passed through to a primitive (violation), `cn()`/`clsx`
   recipes outside the home (violation), CSS files owned by a vendored editor such as tiptap
   (move with the editor, or exempt), layout (needs layout primitives — see Step 3). For a
   table program: read-only lists rendered as tables, tables inside modals, MUI DataGrid
   (violation), CSV export, server-side pagination. Also answer the touched-file rule question
   from constraint 10.
4. **Stop** for the user's approval of the charter. Every later decision is checked against it.

## Step 2 — CENSUS

Run `scripts/census.py` with the charter's patterns. It prints totals and a per-area table and
writes JSON. Example for no CSS:

```bash
python3 <skill>/scripts/census.py --root apps/web-app/src --include '*.tsx' \
  --home components/ui --exclude '*.stories.tsx' --exclude '*.test.tsx' \
  --pattern 'className=' --group-depth 2 --json <scratch>/census.json
```

The regex count is the progress number, not the inventory. For the inventory, fan out
read-only agents, one per lens, over the census's top areas:

- **By pattern cluster:** which recurring shapes produce the violations (e.g. `flex flex-col
  gap-4` 900 times, card chrome 300 times, page headings 150 times). Each cluster with a
  stable meaning is a primitive candidate.
- **By existing primitive:** what the home already offers, and which callers bypass it. Also
  search the *whole target app* by name and by role (`tooltip`, `role="tooltip"`, `collapse`,
  `aria-expanded`) for a house component that lives outside the home. A working component in
  `src/components/tooltip.tsx` is the default winner: move it into the home and close it, rather
  than adding a second one beside it.
- **By library:** third-party components that do the same job, every import path included.
- **By precedent:** another app or package in the monorepo that already solved this (an admin
  app with its own data table, a design-system package, a sibling app's layout primitives).
  Search the whole repo, not only the target app. A working precedent is the default starting
  point for the primitive API, and copying it is cheaper than designing one.
- **By test:** tests that select by class or library internals; they break silently.

Output one table of clusters: cluster, sites, areas, the primitive that would absorb it (new or
existing), and whether moving it changes pixels. Record the census total and the date in the
charter. This is the baseline every later report compares against.

## Step 3 — PRIMITIVES (gate 2)

The shared API decides the cost of every later slice, so it is designed once, here.

1. From the cluster table, propose the primitive set: names, closed props, defaults, and the
   mapping from old values to variants with a site count per row. Mark every collapse (two old
   values become one) and every pixel change.
2. **Close the existing primitives, too.** Count how many components already in the home accept
   `className`/`style` and how many callers pass it. Closing them belongs in the primitive wave,
   before any migration: if they stay open until the end, every migration slice uses the
   passthrough (`<Button className="mt-4 w-full">`) and the final wave has to touch every
   migrated file again. Map existing passthrough uses to new variants in the same table.
3. For a no-CSS program, layout is most of the count. Propose layout primitives explicitly
   (`Stack`, `Inline`, `Grid`, `Container`, `Spacer`, or the kit's existing equivalents) with
   spacing taken from the design scale, not raw pixels. Text styles (`Heading`, `Text` with
   `tone` and `size`) usually come second.
4. For a single-component goal inside the program (the admin table), run `consolidate-component`
   Steps 2–3 as a sub-run to pick the winner, and bring its decision back here. For a table,
   the API usually covers: column definitions, sort, filter/search, pagination (client and
   server), empty and loading states, row actions, row link, selection, CSV export.
5. Rewrite three real call sites from different areas against the proposed API and show them.
   A primitive that makes those call sites longer or more awkward is wrong.
6. **Stop** for the user's approval of the API and the mapping.

## Step 4 — PLAN (gate 3) and filing

1. Cut the work into slices:
   - **Wave 0 — ratchet and safety net** (Step 5). Zero visual change.
   - **Wave 1 — primitives.** One ticket per new primitive or small group, each with stories,
     plus the tickets that close existing primitives and migrate their passthrough callers.
   - **Wave 2 — pilot.** One slice (Step 6).
   - **Waves 3+ — migrations,** one ticket per product area, under the size ceiling, ordered so
     that no two open PRs touch the same file. When a file must be touched twice, stack the
     second ticket on the first.
   - **Last — lock.** The lint rule as an error, plus stragglers.
2. For a tier-L program, group waves into milestones of about 10–20 tickets. File one epic per
   milestone, not one epic of 300 tickets; only the current milestone's tickets need full
   detail. Later milestones are one line each until they come up.
3. For each ticket state: area, file list (from the census JSON), sites, primitives used,
   expected visual change, what cannot be verified live, and dependencies.
   Size the program in tickets, PRs, sites and waves, never in days or weeks. Agent throughput
   and review speed are unknown at plan time, and a calendar guess becomes the number everyone
   remembers. If the user asks for a schedule, name what it depends on (how fast PRs are merged)
   instead of a date.
4. **Stop** for approval of the plan. Then file it in Linear with `jp-filing-agent-tasks`:
   an epic whose description holds the charter, the baseline census, the primitive API and the
   wave table; one child ticket per slice with `blocks`/`blockedBy` relations. Follow any
   labels the repo or Linear project requires. The epic description is the program's durable
   state: a later session resumes from it and from a fresh census, never from this chat.

## Step 5 — RATCHET (wave 0)

Read `references/ratchet.md`. In short: pick the strongest lock the repo can enforce in CI now,
land it as the first PR, and make it tighten as slices land.

- **Fence** (preferred where lint runs in CI): the lint rule is an error inside a list of clean
  directories; each migration PR adds its directory to the list. New directories start inside
  the fence.
- **Baseline** (when lint cannot express the rule or does not run in CI): commit the census
  baseline and run `census.py --check` in CI. Each migration PR runs `--tighten`, so the
  baseline only shrinks.

Prove the ratchet fails on a deliberate new violation and passes on the current tree, and
confirm the CI job actually runs on PRs. A ratchet CI does not run is not a ratchet; say so.

**Visual safety net.** Per-PR before/after images prove what a slice meant to change; they do
not catch what it changed by accident on a page nobody captured. When the program moves pixels
on many pages and the repo has no visual regression tests, add screenshot tests (Playwright
`toHaveScreenshot` or the repo's equivalent) for the key routes of each area in wave 0, with
their baselines taken from the current tree. A slice whose expected change is "none" must pass
them unchanged; a slice with an expected change updates only the baselines it names. If the
routes need auth or seeded data the repo cannot provide in CI, run them locally per slice and
say so. Skip this for a tier-M job whose every page is covered by the slices' own images.

## Step 6 — PILOT

Before fanning out, run one migration slice end to end yourself, through a sub-run of
`jp-pipeline` (`don't merge`), on the area that best exercises the new primitives. The pilot
proves the primitives, the codemod (if any), the evidence harness, the ratchet update and the
PR shape. Write what it learned into a **slice runbook** (Step 7's brief) that later lanes copy
verbatim: the exact commands, the codemod invocation, the ratchet update, the evidence steps,
the PR template. Fix the primitives in their own PR if the pilot shows a gap, and only then fan
out. A factory distributes a path that is already known; it cannot discover one in parallel.

## Step 7 — FAN-OUT

Run each wave with `jp-dark-factory`'s mechanics: one sub-orchestrator per ticket, each running
`jp-pipeline` with `don't merge`, the bounded outcome schema, live capacity checks, and a cross-
queue review with `jp-pr-review-toolkit` before the user is told a PR is ready. Two changes from
`jp-dark-factory`:

- **No merges by the factory.** `AUTO_MERGE=false` always. The wave ends at ready PRs.
- **The next wave starts on merged code.** A wave whose tickets depend on an unmerged wave
  stacks its PRs on those branches (the repo's stacked-PR convention), or waits. Say which.

Each lane's brief is the slice runbook plus the ticket. Read `references/slice-brief.md` for
the template. It must name the base ref, the install and format commands, the primitives the
slice may use, the ratchet update, the evidence steps, and the rule that **a missing primitive
is a stop, not a local workaround**: the lane reports `NEEDS_DECISION: primitive gap <what>`.
Three lanes reporting the same gap means the primitive wave was incomplete; park the wave, file
the primitive ticket, and resume after it lands (`jp-dark-factory` §8b).

Codemods: when a cluster has more than about 15 mechanical sites, the pilot writes a codemod
and keeps it in the repo until the last slice that uses it. Lanes run it, then fix the rest by
hand. A codemod that changes pixels is wrong; its output must be a zero-visual-change diff
unless the mapping table says otherwise.

## Step 8 — REPORT, and the next wave

After each wave, rerun the census and report in counts, never dates:

```
Program: <goal>          Epic: <ID>          Milestone: <n of m>
Census:  <baseline> → <now>   (−<n> this wave)   Ratchet: <fence|baseline>, enforced in CI: <y/n>
PRs ready for you to merge:
| PR | Area | Sites removed | Visual change | Review | CI |
Blocked / needs decision: <one line each>
Primitive gaps found: <list, with filed ticket IDs>
Next wave: <tickets>, starts when <PRs> are merged
```

Update the epic description's census line and wave table. Then end the turn: the user merges.
On the next invocation ("continue project no CSS"), resume from the epic and a fresh census;
tighten the ratchet if merged PRs did not already; start the next ready wave.

When the census reaches zero, the lock wave turns the rule into an error everywhere, removes the
baseline or fence list, deletes the codemods, and the epic closes after the user merges it.

## Common mistakes

- **Migrating before the primitives exist.** Lanes invent local helpers, each slightly
  different, and the program multiplies the thing it removes.
- **Closing the existing primitives last.** Every slice in between leans on the open
  passthrough, and the closing wave has to revisit every migrated file.
- **Designing a primitive the monorepo already has.** Search sibling apps and packages first.
- **Looking for existing primitives only inside the home.** The house tooltip or modal often
  lives one folder up, outside `components/ui`, and a new primitive beside it is a duplicate.
- **Estimating in weeks.** Report and plan in tickets, PRs and sites.
- **Primitives that accept `className`.** The count drops to zero and nothing is consolidated;
  the classes moved into props one level down.
- **Landing the ratchet last.** The team adds violations during the months the factory works.
- **Slicing by violation type ("all margins") instead of by area.** Every PR touches every
  page, nothing can be reviewed, and every PR conflicts with every other.
- **One 300-ticket epic.** Nobody can read it, and the tickets for month three are stale by the
  time they run. File a milestone at a time.
- **Trusting the regex count as the inventory.** It counts `className=`; it does not find the
  `cn()` recipe exported from a feature folder or the MUI `sx` prop. Search by lens.
- **Fanning out before the pilot.** Every lane finds the same missing primitive and parks.
- **Reporting activity.** "12 lanes running" is not progress; census delta and ready PRs are.
- **Treating tiptap or other vendored CSS like house CSS.** Decide once in the charter: move
  it with its owner or exempt it with a reason.
- **Merging, or asking to merge.** The user merges. Report ready PRs and stop.
- **Leaving scratch routes, preview servers or codemods behind** after their last use.

## Framework tail

Before finishing, read `../jp-cleanup/SKILL.md` (relative to this skill's repo directory; fallback `$JP_SKILLS_REPO/skills/jp-cleanup/SKILL.md`) and follow it.
