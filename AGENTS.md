# Working in this repo

This repo holds Ethan Rogers' public agent skills. Each plugin is a folder at the top of the repo and stands on its own,
with its own README and tests. The catalog at `.claude-plugin/marketplace.json` lists every plugin
and its skills.

## Adding a skill

1. Put it in an existing plugin if it shares code or purpose with one; otherwise create
   `<name>/` at the top of the repo with `.claude-plugin/plugin.json` and `skills/<skill>/SKILL.md`.
2. Add it to the catalog: the plugin entry with a `category`, and the skill path in its `skills` list.
3. Add a row to the README table for its category.
4. Run `node --test tests/*.test.mjs`. If Claude Code is installed, also run `claude plugin validate .`.

## Skills that belong to a tool

A skill that is the agent half of one of my tools (Anywhere's `anywhere` skill, for example) lives in
that tool's repo, where the tool builds and ships it. The catalog links to it with a `git-subdir`
source, `strict: false` and its `skills` list, instead of copying it here.

## Writing skills

- A skill teaches a process. It never imposes a visual style, a voice or one person's taste on the
  user's work.
- Keep `SKILL.md` short enough to read in one go. Put detail in `references/` and link to it.
- The `description` says when to use the skill, in under 1024 characters. It decides when the skill
  fires, so name the situations, not just the topic.
- Skill names are lowercase with hyphens and match their folder.
- Plain language, sentence case, no em dashes.
- Plugins carry no `version`, so installs follow the latest commit.

## Testing a plugin

Each plugin's tests run from its own folder (see `.github/workflows/`). CI for a plugin only runs
when files in that plugin change.
