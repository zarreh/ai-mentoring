# T0 · Setup

**Async, about 45 minutes** · Checked at the start of **C2**

## Goal

A machine that can do everything in Tier 0: a terminal with Git, GitHub reachable over SSH with two-factor authentication on, `uv` for Python projects, and VS Code connected to it all.

## Skip if

`git --version`, `uv --version` and `ssh -T git@github.com` all work, and your GitHub account has two-factor authentication on. Then just do **Done when**.

## 1. Windows only: WSL

Professional Python, Docker and `make` work best on Linux. On Windows, use **WSL** (Windows Subsystem for Linux) for all Tier 0 work.

1. Open PowerShell **as Administrator**: `wsl --install` (installs Ubuntu). Restart when asked.
2. Open **Ubuntu** from the Start menu and create a Linux user name and password.
3. Update it: `sudo apt update && sudo apt upgrade -y`
4. In VS Code, install the **WSL** extension. From the Ubuntu terminal, `code .` opens VS Code connected to Linux (bottom-left shows `WSL: Ubuntu`).

Keep your projects inside Linux (`~/code/...`), not under `/mnt/c/...`: it is much faster. The course notebooks can stay where they already work.

macOS: use the **Terminal** app. Install the developer tools when prompted (`xcode-select --install`).

## 2. Tools

```bash
# Ubuntu / WSL
sudo apt install -y git make curl
# macOS: git and make come with the developer tools

curl -LsSf https://astral.sh/uv/install.sh | sh     # uv: Python versions, environments, packages
# close and reopen the terminal, then:
git --version && make --version | head -1 && uv --version
```

Tell Git who you are (this goes into every commit, so use the email on your GitHub account or GitHub's private `noreply` address from **Settings > Emails**):

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

## 3. GitHub account

1. Create an account at [github.com](https://github.com) if you do not have one. Pick a professional user name: it becomes your site address (`<username>.github.io`).
2. **Turn on two-factor authentication:** Settings > Password and authentication. Use an authenticator app. Save the recovery codes somewhere safe.
3. Add a profile photo, your name and a one-line bio. Recruiters look.
4. Students: apply for the **GitHub Student Developer Pack** ([education.github.com](https://education.github.com)) with your university email. Everyone can also use **Copilot Free** (Settings > Copilot).

## 4. SSH key

An SSH key lets your machine prove who it is to GitHub without a password.

```bash
ssh-keygen -t ed25519 -C "you@example.com"     # Enter for the default file; choose a passphrase
cat ~/.ssh/id_ed25519.pub                      # the PUBLIC key: safe to share
```

Copy the line it prints. On GitHub: **Settings > SSH and GPG keys > New SSH key**, paste, save. Then:

```bash
ssh -T git@github.com      # type "yes" the first time; expect "Hi <username>! You've successfully authenticated"
```

## Security note

`id_ed25519` (no `.pub`) is your **private** key. It never leaves your machine: never paste it anywhere, never commit it. If you think it leaked, delete the key on GitHub and make a new one.

## Done when

- [ ] `git --version`, `make --version` and `uv --version` print versions.
- [ ] `ssh -T git@github.com` greets you by name.
- [ ] Two-factor authentication is on.
- [ ] Your GitHub user name is sent to your mentor.

## Be ready to answer

1. What is the difference between `id_ed25519` and `id_ed25519.pub`?
2. Why does your commit email matter?
3. (Windows) Where do your project files live, and why there?
