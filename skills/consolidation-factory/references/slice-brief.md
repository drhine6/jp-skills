# Slice brief

The pilot (Step 6) fills in this template once. Each lane gets the filled template plus its own
ticket block. A lane must be able to finish from this brief alone: it cannot see the
principal's chat.

```
You own {{TICKET}} in the {{PROGRAM}} consolidation program (epic {{EPIC}}).
Run `jp-pipeline` on it with: target {{BASE_REF}}, don't merge, verify-mode {{VERIFY_MODE}},
review deferred to the factory-wide review.

Charter (do not reinterpret):
  Home:       {{HOME}}
  Violation:  {{PATTERNS}} in {{GLOBS}}
  Exempt:     {{EXEMPT}}
  Touched-file rules: {{repo rules that trigger on modifying a file, and the charter's answer:
                       e.g. "markup-only changes do not count as significant; do not refactor data loading"}}

Your slice:
  Area:       {{AREA}}
  Files:      {{FILE_LIST from census JSON, with site counts}}
  Primitives you may use: {{PRIMITIVES with import paths}}
  Mapping:    {{old value -> variant table rows that apply to this area}}
  Expected visual change: {{none | list}}
  Depends on: {{tickets / branches}}

Setup in a fresh worktree:
  {{install command}}
  {{build any workspace packages the app needs}}
  base ref is {{BASE_REF}}; branch name is the ticket's gitBranchName.

Steps:
  1. {{codemod command, if any}}; commit its output alone ("codemod: <name>"). Then fix the
     remaining sites by hand, using only the primitives above, in a separate commit.
  2. Move placement (margin, position) to the parent primitive's props, never to a wrapper div with classes.
  3. Update tests that select by class to select by role or data-testid.
  4. Ratchet: {{fence: add "<area glob>" to CLEAN in eslint.config.mjs | baseline: run census --tighten}}.
  5. Run the census for your files; it must report 0 for every file you own.
  6. Visual safety net: {{screenshot test command}}; it must pass unchanged unless the slice's
     expected change names the route, and then update only that route's baseline.
  7. Evidence: {{before/after steps from the pilot}}. Put the image and 3–5 notes under
     "## Screenshots" in the PR description.
  8. {{format command}}; run `git status` after each commit and commit any formatter output.
  9. Open the PR as ready against {{BASE_REF}} with title "{{TITLE_FORMAT}}".

Stop conditions (report, do not work around):
  - A site needs a look no primitive variant gives -> NEEDS_DECISION: primitive gap <what, where, how many sites>.
  - A file in your list is already changed by another open PR -> BLOCKED: overlap <PR>.
  - The change would alter behavior, not only markup -> NEEDS_DECISION: behavior <what>.

End with the jp-dark-factory outcome block, plus two lines:
  census:   <file count> files, <before> -> <after> sites
  gaps:     <primitive gaps, or none>
```
