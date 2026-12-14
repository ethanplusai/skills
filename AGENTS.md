# Working in this repo

This repo holds Ethan Rogers' public agent skills. Every skill is a folder in `skills/`. The catalog
at `.claude-plugin/marketplace.json` groups them into plugins: each entry has `source: "./"`,
`strict: false` and the list of skills it installs.

## Adding a skill

1. Create `skills/<name>/SKILL.md`, with `references/` and `scripts/` beside it if it needs them.
2. Add it to the catalog: to an existing plugin's `skills` list if it shares code or purpose with
   one, otherwise as a new plugin entry with a `category`.
3. Add a row to the README table for its category.
4. Put tests in `tests/<plugin>/` and run `npm test`. If Claude Code is installed, also run
   `claude plugin validate .`.

## Skills that belong to a tool

A skill that is the agent half of one of my tools lives in that tool's repo.

- If the tool's repo is public (Anywhere's `anywhere` skill, DesignTaste's `design-taste` skill), the catalog links to it with a
  `git-subdir` source, `strict: false` and its `skills` list.
- If it is private (SEObird's `seobird-seo` skill), this repo ships a copy. Edit the skill in the
  tool's repo, then run `scripts/sync-seobird.sh /path/to/seobird` and commit the result. Never edit
  `skills/seobird-seo` here.

## Writing skills

- A skill teaches a process. It never imposes a visual style, a voice or one person's taste on the
  user's work.
- Keep `SKILL.md` short enough to read in one go. Put detail in `references/` and link to it.
- The `description` says when to use the skill, in under 1024 characters. It decides when the skill
  fires, so name the situations, not just the topic.
- Skill names are lowercase with hyphens and match their folder.
- Plain language, sentence case, no em dashes.
- Plugins carry no `version`, so installs follow the latest commit.
- Skills in one plugin may import each other's scripts (the launch skills do), so they must install
  together.

## Tests

- `npm test` runs the catalog, conductor and website-launch suites.
- `uvx --with "pillow<13" pytest tests/generate-image` runs the generate-image suite.
- `npm run gen:checks` regenerates `docs/website-launch/checks.md` after a launch check changes.

## Standalone SEO resources

After changing a shared SEO helper, syncing SEObird, or changing the first-traffic CSV reader, run `python3 scripts/pack-seo.py` and review the generated diff. Each specialist must work without siblings. The package tests check for drift. Keep past benchmark prompts replayable at their original revision and publish new trials separately when instructions change.
