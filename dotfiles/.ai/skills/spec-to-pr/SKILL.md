---
name: spec-to-pr
description: Implement a spec, open a draft PR, and run fresh-context review and fix cycles until only pedantic feedback remains. Use only when invoked directly.
argument-hint: "<spec-path-or-text> [docs-folder]"
disable-model-invocation: true
---

# Spec to PR

You are the **implementor**. You build the spec, open a draft PR, then run a review loop against fresh-context **reviewer** subagents until the PR is clean enough that a human reviewer sees only design questions. Lint, tests, and minor issues get resolved before a person looks at it.

## Arguments

- **Spec** (required): a file path or inline text. If `$ARGUMENTS` is empty, ask for it and stop.
- **Docs folder** (optional): a directory of standards, ADRs, or guides the code must follow. Confirm it exists. If absent, the reviewer works from the repo's own conventions and the strict lint alone.

## Authorization

Invoking this skill authorizes, for this branch only: create a branch, make signed commits, push, and create one **draft** PR with `gh`. Everything else still needs explicit permission: mark the PR ready, request reviewers, comment or review on GitHub, merge.

## The strict gate

New and changed lines meet the tightest style bar. Untouched code keeps the repo's existing standard, because the project does not follow the strict bar yet.

For Go, run both:

```bash
golangci-lint run ./...
golangci-lint run --config <skill-dir>/assets/golangci-strict.yml --new-from-merge-base=origin/<base> ./...
```

- The first is the repo's own config, the same check CI runs. It must stay green.
- The second is the **strict gate**. `--new-from-merge-base` reports only issues on lines the branch changed. If the repo has `.golangci.strict.yml` at its root, use it instead of the bundled asset, since it carries repo-specific overrides.
- Fix issues by editing the code. Use `//nolint:<linter> // <reason>` only when the spec or an existing wire contract forces the pattern, such as a `json` tag that must match an external API.
- Format only the lines you touched. Running a formatter across a whole file adds unrelated churn to the diff, unless the repo already formats with that tool.

For other languages, apply the same idea: run the repo's linters as configured, then run them at their strictest available settings and fix only the findings on changed lines.

The gate also includes the full test suite and a build. Run tests with the race detector where the language supports it (`go test -race ./...`).

## Step 1: Prepare

1. Read the spec and every file in the docs folder.
2. Find the base branch: `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`. Run `git fetch origin <base>`.
3. If on the base branch, create a branch per the AGENTS.md naming rules.
4. Create a scratch directory outside the repo for the **ledger**, a Markdown file that records every review cycle: findings, how you resolved each one, and any declines with reasons.

## Step 2: Implement

Build the spec in full and follow the docs folder. Write tests for every new behavior. Done means every requirement in the spec maps to code and a test, and the strict gate is green.

Commit with messages per AGENTS.md, then push.

## Step 3: Open the draft PR

Write the title and body per the `pr-create-auto` skill's rules, then create the PR with `gh pr create --draft`. Record the PR number.

## Step 4: Review loop

A **cycle** is one review followed by its fixes. Cycle numbers start at 1. The cycle budget is 10.

For each cycle:

1. **Settle the tree.** Make sure all work is committed and pushed, and the working tree is clean.
2. **Dispatch the reviewer.** Spawn a new general-purpose subagent every cycle, so it has no memory of earlier cycles. Build its prompt from [`reviewer-prompt.md`](reviewer-prompt.md). Fill in only the PR number, base branch, docs folder path, and strict config path. Never pass the spec, the ledger, earlier findings, or your own reasoning. The reviewer judges the PR the way a human would see it.
3. **Record** the findings in the ledger under the cycle number.
4. **Branch on the result:**
   - **No findings**: the loop ends. Go to Step 6 with the verdict `clean`.
   - **Findings, budget left**: fix every finding, including nits. Re-run the strict gate, commit, push, and start the next cycle.
   - **Findings on the last cycle of the budget**: do not fix them yet. Go to Step 5.

**Declines.** Decline a finding only when the fix would break the spec or a rule in the docs folder. Write the reason in the ledger. A fresh reviewer can raise the same finding again. Decline it again with the same reason, and let the auditor judge it.

## Step 5: Audit

Spawn a fresh general-purpose subagent as the **auditor**. Build its prompt from [`auditor-prompt.md`](auditor-prompt.md), with the last cycle's findings, the ledger, the spec, the docs folder path, and the PR number.

The auditor returns `READY` or `NOT_READY`, with a list of findings it considers substantive.

- **READY**: go to Step 6 with the verdict `audited`.
- **NOT_READY**: ask the user with the question tool. Show the substantive findings, then offer two options: continue up to 5 more cycles, or stop here. If the user continues, fix the last cycle's findings, add 5 to the cycle budget, and return to Step 4. When the new budget runs out with findings, audit again. If the user stops, go to Step 6 with the verdict `stopped`.

## Step 6: Report

Leave the PR as a draft. Tell the user:

- The PR URL, and the verdict: `clean`, `audited`, or `stopped`.
- The number of cycles run.
- For `audited`: the remaining pedantic findings, which you left unfixed.
- For `stopped`: the substantive findings that remain.
- All declines, with reasons.
- The ledger path.
