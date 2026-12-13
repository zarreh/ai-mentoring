# T3 · GitHub Collaboration

**Live session (Session 2), 60 minutes, all three of you** · **Milestone: your site changes only through reviewed pull requests**

## Goal

Work the way engineering teams do: issues, branches, pull requests, code review, protected `main`, and resolving merge conflicts without panic.

## Before the session (10 minutes)

- Your mentor added you to `tier0-practice`. Accept the invitation (email or github.com/notifications).
- Clone it: `git clone git@github.com:<mentor>/tier0-practice.git`
- On **your site repo**: **Settings > Collaborators > Add people**: the other two mentees and your mentor.

## Session plan

| Min | Block |
|---|---|
| 0-10 | The pull request flow, on screen |
| 10-25 | Round 1: everyone opens a PR in `tier0-practice`, reviews another one, merges |
| 25-45 | Round 2: the merge-conflict drill |
| 45-55 | Protect `main` on your own site; your first site PR |
| 55-60 | Review rotation and homework |

## 1. The flow

```
issue  ->  branch  ->  commits  ->  push  ->  pull request  ->  review  ->  (fix)  ->  approve  ->  merge  ->  delete branch
```

```bash
git switch main && git pull                  # always start from the latest main
git switch -c sam/add-night-shift            # branch name: who/what
# ... edit, commit ...
git push -u origin sam/add-night-shift       # -u: remember where this branch lives; later just `git push`
```

GitHub then offers **Compare & pull request**. Title: what it does. Description: why, and how you checked it. Link an issue with `Closes #3` so merging closes it.

**Reviewing** (Files changed tab): click a line's `+` to comment; use **Insert a suggestion** to propose exact text the author can apply with one click. Finish with **Review changes > Comment / Approve / Request changes**.

**Merging:** prefer **Squash and merge** for small PRs (one clean commit on `main`). Then **Delete branch**, and locally: `git switch main && git pull && git branch -d <branch>`.

## 2. Round 1: a clean PR

In `tier0-practice`, each of you: open an issue "Add <your name> as lead for <shift>", branch, fill one row of `shift_roster.md`, push, open a PR, request a review from the next person in the rotation. Review, approve, merge.

## 3. Round 2: the merge-conflict drill

A conflict happens when two branches change **the same lines** and Git cannot know which to keep.

1. Everyone, from the latest `main`: create a branch and edit **the same line**: the "Handover happens..." note in `shift_roster.md`. Write a different rule each.
2. All push and open PRs. The first one merges cleanly. The others now show **This branch has conflicts**.
3. Resolve locally:

```bash
git switch main && git pull
git switch <your-branch>
git merge main                    # CONFLICT (content): Merge conflict in shift_roster.md
```

The file now contains:

```
<<<<<<< HEAD
- Handover happens 10 minutes before shift end, in person.
=======
- Handover happens 15 minutes before shift end, with a written log.
>>>>>>> main
```

Edit it into the text you actually want (usually combining both), delete the three marker lines, then:

```bash
git add shift_roster.md
git commit                        # completes the merge
git push                          # the PR updates and is mergeable again
```

VS Code's merge editor (**Resolve in Merge Editor**) does the same with buttons. Talk to the other author when in doubt: conflicts are a people problem first.

## 4. Protect `main` on your site

On **your** `<username>.github.io`: **Settings > Rules > Rulesets > New ruleset > New branch ruleset** (on some accounts the menu reads **Settings > Rulesets**).

- Name: `protect main`. Enforcement status: **Active**.
- Target branches: **Include default branch**.
- Rules: **Restrict deletions**, **Block force pushes**, **Require a pull request before merging** with **Required approvals: 1**.
- Save. Leave the bypass list empty, so the rule applies to you as well.

Test it: `git push` straight to `main` is now rejected. From here on every site change goes through a PR reviewed by your rotation partner.

## Homework

This homework is the start of [Project 1](../projects/P1_Portfolio.md). Make its milestones into issues.

1. Open an issue on your own site: "Add a Skills section". Fix it in a branch, open a PR, get it reviewed and merged.
2. Review your partner's PR with at least one specific comment.
3. Open one more PR of your choice (projects, typo, colours) and take it through review.

## Security note

Collaborators with write access can push branches to your repo: only add people you know. Never approve a PR you did not read: you share responsibility for what you approve.

## Done when

- [ ] Two PRs merged on your site, each approved by someone else.
- [ ] You resolved a merge conflict yourself.
- [ ] A direct push to your `main` is rejected.

## Be ready to answer

1. Why can't two people just push to `main`?
2. What exactly is a merge conflict, and when does Git *not* produce one?
3. What did your reviewer catch, or what did you catch in theirs?
