# T2 · Git Basics and Your Site

**Async, about 60 minutes** · Checked at the start of **C2** · **Milestone: your site is live**

## Goal

Understand what Git tracks and how, make commits you can explain, and publish the first version of your portfolio at `https://<username>.github.io`.

## Skip if

You use `status`, `add`, `commit`, `diff`, `log`, `branch`, `switch`, `push` and `pull` daily. Do sections 3 and 4 only.

## 1. The model in one picture

```
working folder  --git add-->  staging area  --git commit-->  history (local)  --git push-->  GitHub
                <------------------------------------------------- git pull ----------------
```

- A **commit** is a snapshot of the staged files plus a message, an author and a parent. It has an ID (a hash like `3f2a9c1`).
- A **branch** is a movable name pointing at a commit. `main` is just the default branch.
- A **remote** (usually `origin`) is another copy of the repository, here on GitHub.

## 2. Practise on a throwaway repo

```bash
mkdir -p ~/code/tier0/git-practice && cd ~/code/tier0/git-practice
git init
echo "# Practice" > README.md
git status                     # README.md is "untracked"
git add README.md
git status                     # now "to be committed"
git commit -m "Add README"
echo "More text" >> README.md
git diff                       # what changed and is not staged yet
git add -p                     # stage piece by piece (y/n): use this to review your own changes
git commit -m "Describe the practice repo"
git log --oneline --graph      # history

git switch -c feature/notes    # new branch and switch to it
echo "notes" > notes.md && git add notes.md && git commit -m "Add notes"
git switch main                # notes.md disappears: it lives on the other branch
git merge feature/notes        # bring it in
git branch -d feature/notes    # delete the merged branch
```

**Undo, safely:**

| Situation | Command |
|---|---|
| Throw away unstaged edits to a file | `git restore file` |
| Unstage a file (keep the edits) | `git restore --staged file` |
| Fix the last commit message (not pushed yet) | `git commit --amend` |
| Undo a pushed commit | `git revert <id>` (a new commit that reverses it; history stays honest) |

Avoid `git push --force` on shared branches. It rewrites history other people have.

**`.gitignore`** lists what Git must never track: `.env`, `.venv/`, `__pycache__/`, build output. Add it in the first commit, before secrets can sneak in.

**Good commit messages:** imperative, specific, under about 60 characters. "Add projects section" beats "updates". One logical change per commit.

## 3. Create your site repository

1. Open the template link your mentor sends, click **Use this template > Create a new repository**.
2. Owner: **you**. Repository name: exactly `<your-username>.github.io` (lower case). **Public** (required for Pages on a free account).
3. Clone it with SSH (the green **Code** button, **SSH** tab):

```bash
cd ~/code
git clone git@github.com:<username>/<username>.github.io.git
cd <username>.github.io
code .
```

4. **Settings > Pages > Build and deployment:** Source **Deploy from a branch**, branch `main`, folder `/ (root)`, **Save**.

## 4. Make it yours

Preview locally: `python3 -m http.server 8000`, then open `http://localhost:8000` (`Ctrl+C` to stop).

Edit `index.html`: replace every `Your Name`, `your-username` and `TODO`. Then commit in small steps:

```bash
git add index.html
git commit -m "Add my name, headline and links"
# ... edit the About section ...
git commit -am "Write About section"      # -a stages files Git already tracks
git push
```

Within a minute or two the **Actions** tab shows a "pages build and deployment" run; when it is green, open `https://<username>.github.io`. Change one colour in `style.css` (`--accent`), push, and watch it update.

## Security note

The site is public forever (Git history and web archives keep copies). No phone number, no home address, no student ID, nothing from an employer that is not already public. Use the `noreply` commit email from T0 if you do not want your email in public history.

## Done when

- [ ] `https://<username>.github.io` shows your name, headline, About and links.
- [ ] Your repo has at least 4 commits with clear messages.
- [ ] `git log --oneline` reads like a short story of what you did.

## Be ready to answer

1. What is the difference between `git add` and `git commit`? Between `commit` and `push`?
2. You committed a file with a secret but have not pushed. What do you do? And if you had pushed?
3. What does a branch actually point at?
