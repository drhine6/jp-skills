# Before/after images

The image answers one question for a reviewer: what did this PR change on screen? It is drawn on
a scratch page, not captured on the real pages, because most states that show the component
(pending requests, errors, admin-only views) last under a second or need data you should not
write.

## The scratch route

- Put it under an untracked path that sorts last and cannot collide with a real route, for
  example `zz-shots/`. Confirm with `git status` that it is untracked, and never stage it.
- `assets/frame.tsx` gives `Shot` (page frame, freezes animation, covers the app shell and dev
  overlays) and `Row` (label, note, background, before, after). It assumes React and Tailwind.
  For another stack, write the same two pieces; the contract is what matters.
- One page per PR, at `zz-shots/pr-<number>/`. The title is the PR number and title.

## Rows

- One row per group of call sites that look the same. Name the files and the count in the note,
  so the reviewer can see coverage: the notes across all rows should add up to the PR's
  call-site count.
- **Before** is the old markup, copied from the base branch (`git show <base>:<path>`), with the
  old imports. If the old dependency has been removed in a later PR, check out the image from
  the PR's own branch or keep a copy of the old markup in the scratch page.
- **After** is the new markup from the PR's head.
- Use the real wrapper: the actual button component with its real variant and classes, the real
  input, the real card color. Set the row background to what the element sits on.
- Draw the state the element has while it shows. Read the call site: if the button is
  `disabled={loading}`, draw it disabled. Check for global rules too (a stylesheet that sets
  `button:disabled { opacity: .5 }` changes every row).
- A PR that claims no visual change still gets an image. Identical columns are the evidence.

## Capture

`scripts/capture.sh <url> <out.png> [height] [width]` runs headless Chrome at 2x. Height is not
automatic; pick one that fits and look at the result. Animation is frozen by the frame, so say
in the PR that a rotating element is shown in one pose.

Use a dev server this run started, on a port that is not someone else's. Stop it afterward.

## Check each image yourself

- Both columns render in every row. An empty cell usually means a missing import or a collapsed
  element, and a collapsed element in the Before column may be a real bug the PR fixes.
- Nothing is cut off at the bottom.
- No framework error overlay or dev badge.
- Sizes match what the code says. When a class and a library's inline style disagree, the image
  shows which one wins; trust the image and say so.

## Publish

`scripts/publish_images.sh <branch> <file>...` puts the images on a branch that holds only
images, built with git plumbing so the working tree and current branch are untouched. It adds a
commit on top of the branch if it exists and never force-pushes. Reference an image as:

    https://github.com/<owner>/<repo>/blob/<branch>/<file>.png?raw=true

This works for private repositories, for viewers who can see the repo. The branch is temporary:
the report tells the user to delete it when the stack is merged or closed. If the repo forbids
extra branches, ask where images should go instead.

## The Screenshots section

    ## Screenshots

    ![Before and after for #<n>](<url>)

    - <what changed, one line>
    - <what to look at closely>
    - <what is approximated: placeholder labels, merged call sites, stand-in backgrounds>

    The image is not taken on the real pages. A scratch page (not committed) draws the old
    markup and the new markup side by side, with the same classes and in the state each element
    has while it shows. Animation is frozen for the capture.

Insert it above the repo's PR footer, and keep the rest of the description as it was.
