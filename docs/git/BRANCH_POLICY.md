# Git Branch Standards Guide



## Table of Contents
1. [Introduction](#introduction)
2. [Branch naming conventions](#branch-naming-conventions)
3. [Branch usage rules](#branch-usage-rules)
4. [Pull request process](#pull-request-process)
5. [Enabling local checks](#enabling-local-checks)
6. [Summary](#summary)



## Introduction

This document defines the standards to follow when creating, using, and merging branches in our project.  
Good branch conventions improve collaboration, prevent conflicts, and ensure a clean Git history.



## Branch naming conventions

- **Language**: English only
- **Format**: kebab-case for the descriptive part (lowercase letters and numbers, words separated by single hyphens)
- **Overall format**: <type>/<description>
  - `type` must be one of the keywords listed in `.github/keywords.txt` (for example: `feat`, `fix`, `docs`, `chore`, ...)
  - `description` must be kebab-case and must not be empty
- **Special branches**: `main` and `dev` exist but are protected, do not push or commit directly to them.

Important: branch names are validated by the script `.github/scripts/check_branch`.  
If the name does not match the required format, CI (GitHub Actions) will fail and/or local hooks can block the push.


### Allowed examples

✅ `feat/add-login-flow`  
✅ `fix/login-typo`  
✅ `docs/api-spec`  
✅ `chore/update-dependencies`  


### Disallowed examples

❌ `userAuth` (not kebab-case and missing type)  
❌ `feature-for-user-authentication` (missing type prefix)  
❌ `fix the issue with login` (full sentence / spaces)  
❌ `feat/InvalidCase` (contains uppercase)



## Branch usage rules

- No direct commits or pushes on `main` or `dev`.
  - These branches are protected by policy: direct commits should not be made.
  - If someone pushes directly, GitHub Actions in this repository are configured to detect and fail or (depending on the workflow) automatically revert the push. In any case, a push to `main`/`dev` that doesn't follow the workflow will be rejected by automation or must be fixed by a maintainer.

- Every work must be done on a feature/fix branch following the `<type>/<description>` kebab-case rule.

- The canonical flow is:
  1. Create a branch from `dev` (or from the appropriate base branch): `git checkout -b feat/my-feature`
  2. Work and commit on that branch
  3. Open a Pull Request targeting `dev`

- Enforcement:
  - A server-side prevention is not available without changing repository settings; therefore we enforce rules using:
    - `.github/scripts/check_branch` ran by GitHub Actions (CI will fail the push/PR if the branch name is invalid)
    - Optional client hook (contributors should enable `.github/hooks/pre-push`) to block accidental pushes locally
    - GitHub Actions workflows that will reject or revert direct pushes to `main` if they happen

- Where to check the allowed `type` keywords: `.github/keywords.txt`.
  - Keep that file up to date; the `check_branch` script reads it to validate the `type` portion.



## Pull request process

When opening a pull request (PR), follow these rules:

1. Title
   Must follow the format:

   merge: "<branch-to-merge>" into "<target-branch>"

   Example:
   `merge: "feat/add-login-flow" into "dev"`

2. Description
   Provide either:
   - The list of commits from the branch, OR
   - A detailed summary of the changes introduced.
   A template is available in `.github/pull_request_template.md`.

3. Metadata
   - Add the correct labels
   - Specify the milestone impacted
   - Link the PR to the relevant GitHub Project with every field filled in
   - If related issues exist, link them

4. Assignees & Reviews
   - Assign yourself to the PR
   - The PR must receive at least one peer review before merging in preference Nicolas TORO

5. After merging
   - The branch must be deleted
   - The merge commit must use the same title and description as the PR



## Enabling local checks

To help contributors avoid CI failures, provide and enable a local pre-push hook:

- Add the `.githooks/pre-push` script to the repo and configure locally with:

```sh
git config core.hooksPath .githooks
```

- The hook should block pushes to `main`/`dev` and enforce the `<type>/<description>` kebab-case pattern locally.



## Summary

- Branch names = `<type>/<description>` where `type` is from `.github/keywords.txt` and `description` is kebab-case (lowercase, numbers, hyphens only).
- No direct commits/pushes to `main` or `dev` — CI will fail or automation will revert; local hooks are recommended to prevent accidental pushes.
- Use PRs, follow the title/description/metadata rules, get reviews, and delete branches after merging.
