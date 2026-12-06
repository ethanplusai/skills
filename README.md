# Skills

The skills I use to get better work out of AI agents, all in one place. They work with Claude Code, Codex, Cursor, Gemini CLI, OpenCode and any agent that reads [Agent Skills](https://agentskills.io). Free and MIT licensed.

## Install

Pick the skills you want with the [skills CLI](https://github.com/vercel-labs/skills):

```sh
npx skills add ethanplusai/skills
```

Or install one directly:

```sh
npx skills add ethanplusai/skills --skill on-brand
```

In Claude Code, add the catalog once, then install plugins by name:

```sh
/plugin marketplace add ethanplusai/skills
/plugin install design-with-taste@ethanplus
```

## The skills

### Design

| Skill | What it does |
| --- | --- |
| `design-with-taste` | Makes your agent design like a person with taste. It raises its own bar, finds references with you through [DesignTaste](https://designtaste.wtf), studies real sites by looking at them, and checks its work with screenshots before showing you. The plugin also connects the DesignTaste MCP. |
| `on-brand` | Keeps everything your agent makes on brand. It finds the brand guide, follows it exactly, checks its work against it, keeps it current, and writes one with you when there isn't one. |

### Launch

| Skill | What it does |
| --- | --- |
| `pre-launch` | A launch gate for a website's repo: the checks that must pass before it goes live. |
| `launch-audit` | A read-only audit of a staging or live site: links, SEO, accessibility, forms, performance, redirects and more. |
| `post-launch` | Cutover checks on launch day, then a 30-day watch. |

These three share one engine, so install them together. See [plugins/website-launch](plugins/website-launch).

### Images

| Skill | What it does |
| --- | --- |
| `generate-image` | Generates real images for what you're building (heroes, product shots, illustrations, textures) from inside your agent. See [plugins/generate-image](plugins/generate-image). |

### Planning

| Skill | What it does |
| --- | --- |
| `ideas` | Captures an idea mid-task without breaking your focus, and brings it back when it's relevant. See [plugins/ideas](plugins/ideas). |

### Development

| Skill | What it does |
| --- | --- |
| `conductor` | Lets one coding-agent session see, read, steer and start your other Claude Code and Codex sessions. |
| `conductor-worktree` | Starts a new agent on its own git worktree and branch. |
| `conductor-digest` | A one-screen summary of every agent session on your machine. |
| `conductor-watch` | Waits for another session to finish or say something. |

See [plugins/conductor](plugins/conductor).

More are on the way: writing, SEO, launch QA, and thinking and planning.

## How it's laid out

```
.claude-plugin/marketplace.json     the catalog: every plugin and its skills
plugins/<plugin>/
  .claude-plugin/plugin.json        Claude Code plugin manifest
  skills/<skill>/SKILL.md           the skill itself, plus its references and scripts
  README.md, tests, ...             anything else that plugin needs
```

Each plugin folder stands on its own. Skills that share code live in the same plugin, so they always install together.

## Where these came from

Some of these started as their own repos, which now point here: [website-launch-skills](https://github.com/ethanplusai/website-launch-skills), [generate-image-skill](https://github.com/ethanplusai/generate-image-skill), [claude-ideas](https://github.com/ethanplusai/claude-ideas) and [conductor](https://github.com/ethanplusai/conductor). Their full commit history came with them.

## Contributing

Issues and pull requests are welcome. If you add or change a skill, run `node --test tests/*.test.mjs` so the catalog, names and links stay valid. [AGENTS.md](AGENTS.md) has the conventions.

## License

[MIT](LICENSE)
