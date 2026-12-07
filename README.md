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

`memory` lives in the Anywhere repo and `seo` in the SEObird repo, so with the skills CLI install them from there: `npx skills add ethanplusai/anywhere` and `npx skills add ethanplusai/seobird --skill seobird-seo`.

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

These three share one engine, so install them together. See [website-launch](website-launch).

### SEO

| Skill | What it does |
| --- | --- |
| `seo` | Gets your site found on Google and in AI answers. It finds which pages explain a traffic drop, turns Search Console data into page decisions, checks whether ChatGPT, Claude and Perplexity can read and cite you, plans programmatic pages, and writes search pages that convert, with every number tied to where it came from. It's [SEObird](https://seobird.ai)'s own skill (named `seobird-seo` once installed), kept in the [SEObird repo](https://github.com/ethanplusai/seobird/tree/main/skills/seobird-seo) and linked from here. It works on its own with a Search Console export or a public page; SEObird adds the weekly loop. |

### Images

| Skill | What it does |
| --- | --- |
| `generate-image` | Generates real images for what you're building (heroes, product shots, illustrations, textures) from inside your agent. See [generate-image](generate-image). |

### Memory

| Skill | What it does |
| --- | --- |
| `memory` | Gives all your agents one memory. It captures ideas, decisions and next steps from what you say, files each on the right page in [Anywhere](https://anywr.ai), saves ideas mid-task without breaking your focus, and brings the right things back when you start work or finish a task. It's Anywhere's own skill (named `anywhere` once installed), kept in the [Anywhere repo](https://github.com/ethanplusai/anywhere/tree/main/skill) and linked from here. |

### Development

| Skill | What it does |
| --- | --- |
| `conductor` | Lets one coding-agent session see, read, steer and start your other Claude Code and Codex sessions. |
| `conductor-worktree` | Starts a new agent on its own git worktree and branch. |
| `conductor-digest` | A one-screen summary of every agent session on your machine. |
| `conductor-watch` | Waits for another session to finish or say something. |

See [conductor](conductor).

More are on the way: writing, and thinking and planning.

## Tools they use

Three of these skills are the agent half of tools I build:

- **[DesignTaste](https://designtaste.wtf)**: a hand-picked gallery of standout websites with an open MCP server. `design-with-taste` uses it to find references with you. Its plugin connects the MCP for you; there's no account or key.
- **[SEObird](https://seobird.ai)**: a weekly SEO and AI-search loop for your own sites, where your coding agents propose and make changes and you approve each one. `seo` is its standalone skill and needs no account.
- **[Anywhere](https://anywr.ai)**: shared project memory for every agent you use, in Claude, ChatGPT, Codex and others. `memory` keeps it. Run it free on your computer or use the hosted version, then connect it ([how](https://github.com/ethanplusai/anywhere/blob/main/docs/install-for-agents.md)).

## How it's laid out

```
.claude-plugin/marketplace.json     the catalog: every plugin and its skills
<plugin>/                           one folder per plugin, e.g. on-brand/
  .claude-plugin/plugin.json        Claude Code plugin manifest
  skills/<skill>/SKILL.md           the skill itself, plus its references and scripts
  README.md, tests, ...             anything else that plugin needs
```

Each plugin folder stands on its own. Skills that share code live in the same plugin, so they always install together.

## Where these came from

Some of these started as their own repos, which now point here: [website-launch-skills](https://github.com/ethanplusai/website-launch-skills), [generate-image-skill](https://github.com/ethanplusai/generate-image-skill) and [conductor](https://github.com/ethanplusai/conductor). Their full commit history came with them. `memory` replaces my older [claude-ideas](https://github.com/ethanplusai/claude-ideas) command.

## Contributing

Issues and pull requests are welcome. If you add or change a skill, run `node --test tests/*.test.mjs` so the catalog, names and links stay valid. [AGENTS.md](AGENTS.md) has the conventions.

## License

[MIT](LICENSE)
