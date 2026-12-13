# T6 · AI-Assisted Coding

**Async, about 60 minutes** · Workflow practised live at **Session 5**, checked at **Session 6** · **Milestone: your Fridge Chef twist merged through review, spec in the PR**

## Goal

Use an AI coding assistant like a senior engineer uses a fast junior colleague: you write the spec, it drafts, you review and test, and you remain responsible for every line that merges.

## The tools

| Tool | Where it runs | Good at |
|---|---|---|
| **GitHub Copilot** (Free tier; students may qualify for more via GitHub Education) | VS Code: inline completions, chat, agent mode | Small edits while you type, quick questions |
| **Claude Code** | Terminal or VS Code; reads and edits the whole repo, runs commands | Multi-file changes, running tests until green, explaining a codebase |
| **OpenAI Codex** | Terminal, IDE or cloud | Similar agentic workflow |

Use one you have access to; the workflow is the same. Plans and limits change often: check each tool's current pricing page.

## The workflow: spec, plan, generate, review, test

1. **Spec.** Write what you want before asking. A good spec fits in ten lines:

   ```
   Feature: tag filter on the projects section.
   - Above the cards, one button per distinct tag across all projects, plus "All".
   - Clicking a tag shows only cards with that tag; "All" shows everything.
   - Plain HTML/CSS + at most 30 lines of vanilla JavaScript in the template. No libraries.
   - build.py collects the tag list (sorted, unique) and passes it to the template.
   - Add a test in tests/test_build.py that the rendered page contains one button per tag.
   - Done when `make check` passes and it works with JavaScript disabled (all cards visible).
   ```

2. **Plan.** Ask the assistant for a plan first ("Read build.py and the template. Propose a plan, do not edit yet."). Correct the plan. This is where most mistakes are cheapest to fix.
3. **Generate** in small steps, on a branch.
4. **Review** every line as if a stranger wrote it (one did). Can you explain it? Is anything there you did not ask for: a new dependency, a CDN link, changed tests, deleted checks?
5. **Test.** `make check`, then look at it in the browser. If the assistant changed a test to make it pass, that is a red flag, not a fix.

## Give it the project's rules: `AGENTS.md`

Copy `starters/AGENTS.md` into your Fridge Chef repo and adapt it. Assistants read it at the start of every session: commands to run, what not to touch, how "done" is defined. Claude Code reads `CLAUDE.md`; put `@AGENTS.md` in it (or copy the text) so both work.

## Exercise: your Fridge Chef twist

Pick **one** twist from the [brief](../projects/P2_Fridge_Chef.md) (or propose your own), write its spec as an issue, and build it with an assistant. An example spec:

```
Feature: "use it first".
- In the ingredient list, each item has a checkbox "expiring soon".
- The recipe must use every checked item, or say which one it could not use and why.
- recipe.py receives the checked names; the prompt marks them; code verifies they appear in the recipe.
- Add tests with a fake model: a recipe that skips a checked item is flagged.
- Done when `make check` passes and the flag shows in the UI.
```

Open a PR. In the description (add a "Spec" section to your PR template): paste the spec, list what you changed in the assistant's output and why. Your reviewer checks the code **and** the spec: does the code do what was asked, and only that?

## Security and integrity

- Never paste secrets, `.env` contents or private data into an assistant.
- Read every command an agent wants to run before you allow it, especially anything with `rm`, `git push`, `curl` or `sudo`.
- No AI-written code merges without a test and a human review. In interviews and at work you must be able to explain any code you submit.

## Done when

- [ ] The feature is merged, with the spec and your changes described in the PR.
- [ ] `AGENTS.md` is in your Fridge Chef repo.
- [ ] `make check` still passes, with at least one new test.

## Be ready to answer

1. What did the assistant get wrong or add that you did not ask for, and how did you notice?
2. Why write the spec before the prompt?
3. Walk through one function it wrote, line by line.
