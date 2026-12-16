# The ratchet

The ratchet makes the census total unable to grow. It lands as the program's first PR, before
any migration, and it tightens with every slice. Pick the strongest form the repo can enforce
in CI today.

## 1. Find out what CI actually enforces

Before choosing, answer these from the repo, not from memory:

- Which packages run lint in CI, and on which events (PR, push to main)? A rule in a package CI
  does not lint is advice.
- Does CI run type checking? Closed primitive props are enforced by the type checker, which
  often runs where lint does not.
- Can a PR add a new CI step, or does the repo want CI changes in their own PR?

Write the answer into the charter as `Ratchet: <form>, enforced in CI: <y/n>`.

## 2. Forms, strongest first

### Type lock (always, for primitives)

Primitives have no `className`, `style` or `sx` prop. A caller that passes one fails type
checking. This locks the inside of the home; it does not stop raw DOM elements outside it.

### Fence (lint error inside clean directories)

The rule is an error only in a list of directories that are already clean. Each migration PR
adds its directory. New feature directories are added at creation, so new code starts clean.

ESLint flat config sketch for a no-className rule (adapt to the repo's config and plugins):

```js
// eslint.config.mjs
const CLEAN = [
  'src/app/(auth)/admin/(admin)/payouts/**',   // added by INF-xxxx
  // each migration PR appends its area here
];

export default [
  // ...existing config
  {
    files: CLEAN,
    rules: {
      'react/forbid-dom-props': ['error', { forbid: ['className', 'style'] }],
      'react/forbid-component-props': ['error', { forbid: ['className', 'style', 'sx'] }],
      'no-restricted-imports': ['error', {
        paths: [{ name: 'clsx', message: 'Compose primitives from components/ui instead.' }],
        patterns: [{ group: ['@mui/*'], message: 'Use the shared component from components/ui.' }],
      }],
    },
  },
];
```

For a table program the fence rule is usually `no-restricted-syntax` on the JSX element name
plus `no-restricted-imports` on the grid library:

```js
'no-restricted-syntax': ['error', {
  selector: "JSXOpeningElement[name.name='table']",
  message: 'Use <DataTable> from components/ui.',
}],
'no-restricted-imports': ['error', { patterns: [{ group: ['@mui/x-data-grid*'], message: 'Use <DataTable>.' }] }],
```

### Baseline (census in CI)

When lint cannot express the rule, or lint does not run in CI for that package, commit the
baseline and check it:

```bash
# wave 0, once
python3 <skill>/scripts/census.py <charter args> --baseline consolidation/<slug>.baseline.json --write-baseline
# CI step, every PR
python3 scripts/consolidation/census.py <charter args> --baseline consolidation/<slug>.baseline.json --check
# every migration PR, before commit
python3 scripts/consolidation/census.py <charter args> --baseline consolidation/<slug>.baseline.json --tighten
```

Copy `census.py` into the repo (for example `scripts/consolidation/census.py`) so CI does not
depend on this skill being installed. The baseline is per file, so a slice that removes
violations in one file cannot hide new ones in another.

## 3. Prove it

In the ratchet PR's description, show both:

1. The check failing on a deliberate new violation in a scratch commit (paste the failing
   output, then drop the commit).
2. The check passing on the tree as it is.

Then confirm the CI job ran on the PR itself. If it did not run, the ratchet is not enforced:
say so in the report and name the smallest change that would enforce it.

## 4. The final lock

When the census reaches zero: turn the rule into an error for the whole package (fence list
and baseline file deleted), keep the home exempt, delete the codemods, and keep the type lock.
Prove the final rule against one real pre-migration snippet taken from git history.
