# PR description template

Use this output pattern after rendering and checking relative file paths. Avoid invented details; every behavior claim should match the actual diff.

```markdown
## What changed
[One or two sentences; what changed compared with before?]

## How it works
![Animated walkthrough of <feature>](./docs/pr-visual/animation.gif)

[View the animated SVG](./docs/pr-visual/diagram.svg) · [Static PNG](./docs/pr-visual/preview.png)

1. **[Step 1]** — [Short explanation].
2. **[Step 2]** — [Short explanation].
3. **[Step 3]** — [Short explanation].

## Review focus
- [Most important changed logic and file:line]
- [Edge case, error condition, or compatibility issue to check]

## Scope and uncertainty
[State if the diagram is illustrative, what code is not visible in the diff, and important inferred behavior. Do not claim an execution trace unless actual traces were supplied.]
```

The rendered files are local output only. If relative paths aren't yet committed or hosted, use placeholder paths and tell the user how to copy them into the repository. Do not imply files were already committed or that a PR was modified. Avoid excessive descriptions: animation + a few short steps should be enough.
