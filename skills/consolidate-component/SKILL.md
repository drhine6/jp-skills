---
name: consolidate-component
description: Use when one UI component (spinner, button, modal, avatar, badge, toast, empty state, icon, input) exists in several hand-rolled or library forms across a codebase and should become one shared component — inventory every implementation, let the user pick the winner from a side-by-side prototype, migrate all call sites in small stacked PRs, review each PR, attach before/after screenshots to each PR, and lock the result with a lint rule. Use it for "consolidate our X", "dedupe the X components", "we have five different X", "replace the library X with ours", or "one shared X".
---

# Consolidate a UI component

## Overview

One component, many implementations, one winner. The sequence is fixed:
**INTAKE -> INVENTORY -> CHOOSE -> PLAN -> MIGRATE -> EVIDENCE -> REVIEW -> LOCK -> REPORT**.

The user decides three things and nothing else: which variant wins, whether the plan is right,
and what to do with a finding that changes scope. Everything between those gates runs without
asking.

This skill owns the order, the gates and the before/after evidence. It borrows the rest:

| Need | Use |
|---|---|
| Find every implementation | jpstack `how`, the repo's code graph if it has one, or search subagents |
| Plan as a reviewable page | the user's plan skill if one is installed, else a short plan in chat |
| Tickets and PRs | `jp-filing-agent-tasks`, the repo's own PR conventions |
| Prove a change in the running app | the repo's own verify skill (`verify-*`), else `jp-smoke-test` |
| Ship verdict per PR | `jp-pr-review-toolkit` |
| Make the old forms impossible | `jp-correct` |

A borrowed skill that is not installed is not a blocker. Do that step directly and say so in the
report.

## When to Use

- The same visual element is built three or more ways: copied markup, a library component, a
  local wrapper, inline classes.
- A library component should be replaced by a house one (or the reverse).
- When NOT to use: a single duplicate pair (just delete one); a redesign of what the component
  looks like everywhere (design work first, then this); a non-visual utility (use `jp-pipeline`).

## Non-negotiable constraints

1. **The first PR changes nothing visible.** It only merges byte-identical copies and deletes
   dead code. Its before/after image must be identical. This proves the harness and the stack
   before any pixel moves. Diff the copies before you promise this: two status maps that look
   alike often differ in one case, and merging them is then a visible change that belongs in a
   later PR. When nothing is truly identical, say so and make PR 1 the shared component.
2. **The API is closed.** The shared component offers a fixed set of variants (size, tone,
   variant) and nothing else: no `className`, no `style`, no exported class recipe. The goal is
   less entropy, and a style passthrough hands every caller the freedom that created the mess.
   Margin and position are the parent's job. A look the variants cannot express is a new
   variant, decided once, not a one-off class. A UI kit's own convention of passing `className`
   through does not override this.
3. **Replace, do not wrap.** A wrapper that renders the old thing keeps the old thing alive and
   the lint rule can never land. Migrate callers, then delete the legacy form (jpstack
   **principle-migrate-callers-then-delete-legacy-apis**).
4. **Every PR is small enough to read.** About 40 call sites or 25 files is the ceiling. Split
   by product area, not by file count.
5. **Every visible change carries an image.** No PR in the stack is ready until its before/after
   image is in its description.
6. **The repo's rules win.** Read `AGENTS.md` / `CLAUDE.md` / `CONTRIBUTING.md` at intake for
   branch model, PR title format, type and lint rules, and whether local builds and tests are
   wanted. If the repo says CI is the gate, do not run local builds. The one thing they do not
   override is constraint 2.
7. **Scratch never ships.** Prototype pages and screenshot pages are untracked and removed
   before the run ends. Dev servers this run started are stopped.

## Flow

### Step 1 - INTAKE

1. Snapshot git state. Record unrelated dirty files as excluded.
2. Read the repo's rules (constraint 6). Note the verify skill, the dev-server command and port,
   how stacked PRs are expected to work, and which packages CI actually lints. A lint rule in a
   package CI skips is advice, not enforcement, and the report must say so.
3. Name the component in one sentence and what counts as an instance. "Anything that spins to
   show loading" is a better boundary than a component name, because the hand-rolled copies do
   not share a name.

### Step 2 - INVENTORY

Fan out read-only search agents, one per lens, and merge the results:

- **By name:** imports and JSX usages of every known component name.
- **By shape:** the markup or classes that produce the look without a component (an animation
  class, a border trick, an inline SVG path).
- **By library:** the third-party component and every import path it has, including deep paths.
- **By test:** tests and mocks that find the element by class, role or library name. These break
  silently in the migration and are part of the call-site count.

Output one table: implementation, file count, call-site count, sizes used, colors used, the
backgrounds it sits on, and whether it has an accessible name. Group visually identical
implementations. Dead code (defined, never rendered) is listed separately; it goes in the
first PR.

### Step 3 - CHOOSE (gate 1)

1. Build a scratch prototype page that renders each candidate at every size found in the
   inventory, on every background found in the inventory, side by side. Include the candidate
   the design system or UI kit already ships; it is usually the right default.
2. Propose the target API with real call sites rewritten against it, closed as constraint 2
   says. Turn the inventory into scales: every size in use maps to one of a few named sizes,
   every color to one of a few named tones. Show the mapping as a table, old value to new
   variant with the site count, and mark each collapse (two old values that become one) and
   each value that changes on screen. Give the component a default for every variant and an
   accessible name by default. Where the element nearly always lives inside another shared
   component (a spinner in a button), propose that the parent owns it (`<Button loading>`), so
   the caller makes no choice at all.
3. Count the call sites that pass placement classes (margin, position, display). Each one needs
   its parent changed or a wrapper added; that count is part of the cost.
4. Show the page, the API and the mapping. Recommend one. **Stop for the user's pick** of the
   shape and their approval of the scales.

### Step 4 - PLAN (gate 2)

Write the PR stack and **stop for approval**:

1. **PR 1, zero visual change.** Merge identical copies, delete dead code.
2. **PR 2, the shared component.** Add it and migrate the copies PR 1 merged.
3. **Migration PRs.** One per product area, each under the size ceiling. Order them so that two
   PRs never touch the same file; when a file must be touched twice, stack the second PR on the
   first instead of branching both from the same base. Check this from the inventory before
   opening anything, because re-stacking open PRs is the expensive mistake.
4. **Lock PR, last.** The lint rule plus any stragglers it finds.

For each PR state: scope, call-site count, expected visual change, and what is not verifiable
live. One ticket per PR if the repo tracks work in tickets.

### Step 5 - MIGRATE

Per PR, in stack order:

1. Above about 15 mechanical call sites, write a codemod and keep it in the PR that introduces
   it; delete it in the last PR that uses it. Below that, edit by hand.
2. **Map every call site to the approved scale.** Each old size and color becomes the variant
   the gate-1 table names for it. Do not carry an old value across as a one-off class "to keep
   the diff faithful": the component has no way to accept one, and keeping it is what the
   consolidation exists to stop. The image shows the reviewer what moved. Move placement classes
   to the parent or a wrapper in the same PR.
3. Fix tests and mocks in the same PR as the call sites they cover. Prefer queries by role and
   accessible name over class names.
4. Commit per unit, push, open the PR against its stack base using the repo's title format.
   After each commit run `git status`: a commit hook that formats may leave rewritten files
   behind. Commit those before pushing, or CI fails on formatting.
5. Verify in the mode the repo wants (constraint 6). When a fix lands on a lower PR, merge it
   forward through the stack. Do not force-push a shared stack.

Use one implementer per PR. Independent PRs (no shared files, same base) may run in parallel
subagents; stacked ones run in order.

### Step 6 - EVIDENCE

Do this for each PR **before** review, so that what the image reveals is fixed in the PR that
caused it. Read `references/before-after.md` for the full method. In short:

1. Copy `assets/frame.tsx` (or write the equivalent for the repo's framework) into an untracked
   scratch route. Add one page per PR with one row per visually distinct group of call sites.
2. Each row draws the old markup and the new markup with the real classes, **in the state the
   element has while it shows**: a spinner's button is usually disabled, an error input is
   invalid, a toast has its variant. Put it on the real background, inside the real parent
   markup (the row, the card, the flex container), with the longest real content. A component
   that changes its own size or wrapping breaks the layout around it, and only the parent shows
   that.
3. Capture with `scripts/capture.sh`. Look at every image yourself. Both sides render, nothing
   is cut off, no error overlay.
4. Run the contrast sweep below.
5. Publish with `scripts/publish_images.sh` and add a `## Screenshots` section to the PR
   description: the image, three to five notes on what to look for, and one paragraph saying how
   the image was made and what it does not prove.
6. When a later commit changes what a PR looks like, redo that PR's image. A stale image is
   worse than none.

Fan out one subagent per one or two PRs for steps 1 to 3. Check every image yourself afterward;
a subagent's "looks fine" is not evidence.

**Contrast sweep.** Any PR that changes a default color, or moves an element onto a new color,
gets every distinct background from the inventory as its own row. Flag each pair that is hard to
see and fix it in that PR: a white or inherited color on saturated buttons, the text color on
tinted ones. An element that was already hard to see before the change is reported, and fixed
only if it is in scope.

### Step 7 - REVIEW

Run `jp-pr-review-toolkit` on each PR with the plan entry and the image as the task source.
Clear must-fix items in the PR they belong to and merge forward. A finding that changes scope
(a new implementation the inventory missed, a behavior difference between variants) is **gate
3**: stop and ask.

### Step 8 - LOCK

The closed API is the first lock: with no `className` prop, the type checker rejects a one-off
style on the shared component, and type checking usually runs in CI when lint does not. Then
hand `jp-correct` the list of old forms and have it ban each at the highest level that works:

- the library import, by every import path;
- the hand-rolled shape, by its telltale class or attribute, with the shared component's own
  file exempt.

Prove each rule fails on a real pre-migration snippet and passes on the migrated tree. Then
check whether CI runs lint for that package. If it does not, say so and name the smallest change
that would enforce it; do not present an unenforced rule as a guarantee.

### Step 9 - REPORT

One table, one row per PR: link, call sites, visual change in one line, review verdict, CI
state. Then:

- what the images revealed and where it was fixed;
- what was not verified live and why;
- whether the lock is enforced in CI;
- how to remove the image branch once the stack is merged or closed.

## Common mistakes

- Starting with the migration and making the images at the end. Findings then land in the wrong
  PR, or after review.
- Drawing every element in its resting state. Disabled and pending styles change most of what
  the reviewer sees.
- Changing the default color and checking it only on white.
- Giving the shared component a `className` prop because the UI kit does. Every caller then
  picks its own size and color again, and one of them picks badly.
- Fixing a contrast or size problem at a call site. Fix it in the variant, once.
- Putting free text of unknown length (a name, a reason, a note) into a component built for a
  short fixed label. If the component does not wrap, the text runs out of its container. Keep
  the fixed word in the component and the free text beside it, and let the parent row wrap.
- Dropping a text transform with the old classes. A label that was uppercase or capitalized by
  CSS shows its raw stored text after the move. List these in the gate-1 table and decide once
  whether the component gets a closed option for it.
- Fanning the migration out to parallel workers in fresh worktrees without saying which commit
  to start from and how to format. A new worktree may start on the default branch and has no
  installed packages, so the commit hook cannot format; name the base ref and the formatter
  command in the brief.
- Branching two PRs from the same base when they share a file.
- Counting call sites by component name and missing the copies that have no name.
- Quoting a size for the job before the inventory. A quick text search can undercount inline
  copies several times over.
- Leaving test mocks of the old library component in place; they pass and test nothing.
- Wrapping the old component in the new name and calling it consolidated.
- Committing the scratch route, or leaving the dev server running.
- Calling a lint rule a guarantee when CI does not lint that package.
- Presenting a rebuilt image as a capture of the real page. Say how it was made.

## Framework tail

Before finishing, read `../jp-cleanup/SKILL.md` (relative to this skill's repo directory; fallback `$JP_SKILLS_REPO/skills/jp-cleanup/SKILL.md`) and follow it.
