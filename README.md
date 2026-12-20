# Skills

The skills I use to get better work out of AI agents, all in one place. They work with Claude Code, Codex, Cursor, Gemini CLI, OpenCode and any agent that reads [Agent Skills](https://agentskills.io). Free and MIT licensed.

[Check the seven SEO examples](benchmarks/seo-family/README.md)

## Benchmarks

[See the original 12-skill scorecard](benchmarks/results/README.md) or [reproduce the benchmark](benchmarks/README.md). [Cross-model testing](benchmarks/cross-model-testing/README.md) has a separate pilot. The first run compares 135 decision cases with no guide, the published guide and the candidate guide. It also checks skill descriptions and runs eight SEO and traffic tool scenarios against pinned commits.

## Install

Pick the skills you want with the [skills CLI](https://github.com/vercel-labs/skills):

```sh
npx skills add ethanplusai/skills
```

Or install one directly:

```sh
npx skills add ethanplusai/skills --skill on-brand
```

`design-taste` and `memory` live in their tools' own repos, so with the skills CLI install them from there: `npx skills add ethanplusai/designtaste` and `npx skills add ethanplusai/anywhere`.

In Claude Code, run the line for the plugin you want. The SEO plugin groups the seven specialists with SEObird. Launch and Conductor tools share files within their respective groups.

```sh
/plugin install seo --marketplace ethanplusai/skills
/plugin install design-taste --marketplace ethanplusai/skills
/plugin install on-brand --marketplace ethanplusai/skills
/plugin install website-launch --marketplace ethanplusai/skills
/plugin install generate-image --marketplace ethanplusai/skills
/plugin install blender --marketplace ethanplusai/skills
/plugin install memory --marketplace ethanplusai/skills
/plugin install cross-model-testing --marketplace ethanplusai/skills
/plugin install conductor --marketplace ethanplusai/skills
```

## The skills

### Design

| Skill | What it does |
| --- | --- |
| `design-taste` | Inspiration-led design: every font, color and layout choice comes from real reference sites, found through [DesignTaste](https://designtaste.wtf) or given by you. It pulls a site's real styles out of the browser, clones the whole page or just the piece you like, makes it about your product, and writes the BRAND.md that keeps later work on brand. It lives in [ethanplusai/designtaste](https://github.com/ethanplusai/designtaste) and also connects the DesignTaste MCP. |
| `on-brand` | Keeps everything your agent makes on brand. It finds the brand guide, follows it exactly, checks its work against it, keeps it current, and writes one with you when there isn't one. |

### Launch

| Skill | What it does |
| --- | --- |
| `pre-launch` | A launch gate for a website's repo: the checks that must pass before it goes live. |
| `launch-audit` | A read-only audit of a staging or live site: links, SEO, accessibility, forms, performance, redirects and more. |
| `post-launch` | Cutover checks, a 30-day technical watch and an eight-week plan for first traffic. Choose communities, plan demos and measure branded searches and early rankings with Search Console exports. |

These three share one engine, so install them together. See [the website-launch guide](docs/website-launch/README.md).

### SEO

Pick one tool for a specific job. Use `seobird-seo` for a broader investigation or install the `seo` plugin for the full set. Each focused skill includes its own dependencies from this repository.

```sh
npx skills add ethanplusai/skills --skill ai-visibility
```

| Skill | What it does |
| --- | --- |
| [`seo-audit`](skills/seo-audit/SKILL.md) | Check which pages search engines can index. |
| [`programmatic-seo`](skills/programmatic-seo/SKILL.md) | Decide which rows deserve a search page. |
| [`ai-visibility`](skills/ai-visibility/SKILL.md) | Separate mentions, recommendations and citations. |
| [`search-console`](skills/search-console/SKILL.md) | Turn query exports into page-level decisions. |
| [`traffic-recovery`](skills/traffic-recovery/SKILL.md) | Explain a click loss with matched page evidence. |
| [`first-traffic`](skills/first-traffic/SKILL.md) | Plan and measure early visits to a new site. |
| [`keyword-research`](skills/keyword-research/SKILL.md) | Find and validate demand before writing a page. |
| `seo` plugin · [`seobird-seo`](skills/seobird-seo/SKILL.md) | Gets your site found on Google and in AI answers. It finds which pages explain a traffic drop, turns Search Console data into page decisions, checks whether ChatGPT, Claude and Perplexity can read and cite you, plans programmatic pages, and writes search pages that convert, with every number tied to where it came from. It's [SEObird](https://seobird.ai)'s own skill, named `seobird-seo`; this repo ships a copy of it. It works on its own with a Search Console export or a public page; SEObird adds the weekly loop. |

### Images and film

| Skill | What it does |
| --- | --- |
| `generate-image` | Generates real images for what you're building (heroes, product shots, illustrations, textures) from inside your agent. See [the generate-image guide](docs/generate-image/README.md). |
| [`blender`](skills/blender/SKILL.md) | Direct photoreal stills, environments, animated shots and short films. Start from a story and reference art, then match the camera, surfaces and lighting in Blender. Includes its own copy of the image CLI. [Compare agents on three briefs](skills/blender/references/trial.md). |

### Memory

| Skill | What it does |
| --- | --- |
| `memory` | Gives all your agents one memory. It captures ideas, decisions and next steps from what you say, files each on the right page in [Anywhere](https://anywr.ai), saves ideas mid-task without breaking your focus, and brings the right things back when you start work or finish a task. It's Anywhere's own skill (named `anywhere` once installed), kept in the [Anywhere repo](https://github.com/ethanplusai/anywhere/tree/main/skill) and linked from here. |

### Development

Install the Conductor helpers with their base skill. For example, `npx skills add ethanplusai/skills --skill conductor conductor-digest`.


| Skill | What it does |
| --- | --- |
| `cross-model-testing` | Compare model or skill changes against a baseline. Score paired attempts offline and inspect regressions, missing trials and failures. |
| `conductor` | Lets one coding-agent session see, read, steer and start your other Claude Code and Codex sessions. |
| `conductor-worktree` | Starts a new agent on its own git worktree and branch. |
| `conductor-digest` | A one-screen summary of every agent session on your machine. |
| `conductor-watch` | Waits for another session to finish or say something. |

See [the conductor guide](docs/conductor/README.md).

More are on the way: writing, and thinking and planning.

## Try the SEO skill

Give the agent a Search Console Queries export and ask, “Which comparisons and long questions deserve a closer look? Show me one change I could verify this week.” The skill can shortlist queries locally with Python. To identify the right page, filter to the exact query in Search Console and export Pages. Two independent exports cannot tell you which URL served a query.

For a traffic drop, supply Pages exports for two matched periods. For a programmatic site, supply a sample of the dataset including sparse and duplicate rows. Keyword research uses `uv` and Python 3.10 or later. Run `skills/seobird-seo/scripts/research/seo status` to see provider availability without buying data.

## Tools they use

Three of these skills are the agent half of tools I build:

- **[DesignTaste](https://designtaste.wtf)**: a hand-picked gallery of standout websites with an open MCP server. `design-taste` is its skill. Its plugin connects the MCP for you; there's no account or key.
- **[SEObird](https://seobird.ai)**: a weekly SEO and AI-search loop for your own sites, where your coding agents propose and make changes and you approve each one. `seo` is its standalone skill and needs no account.
- **[Anywhere](https://anywr.ai)**: shared project memory for every agent you use, in Claude, ChatGPT, Codex and others. `memory` keeps it. Run it free on your computer or use the hosted version, then connect it ([how](https://github.com/ethanplusai/anywhere/blob/main/docs/install-for-agents.md)).

## How it's laid out

```
skills/<name>/SKILL.md              every skill, with its references and scripts
.claude-plugin/marketplace.json     the catalog: which skills make up each plugin
tests/                              tests, one folder per plugin
docs/                               longer guides for the bigger plugins
```

## Where these came from

Some of these started as their own repos, which now point here: [website-launch-skills](https://github.com/ethanplusai/website-launch-skills), [generate-image-skill](https://github.com/ethanplusai/generate-image-skill) and [conductor](https://github.com/ethanplusai/conductor). Their full commit history came with them. `memory` replaces my older [claude-ideas](https://github.com/ethanplusai/claude-ideas) command.

For AI visibility, ask the skill to score a reviewed panel of assistant answers. The [offline calculator](skills/seobird-seo/references/panel-input.md) reports mentions, recommendations and links to your own sites separately, with failed attempts excluded from rates. The [access review](skills/seobird-seo/references/ai-visibility.md) checks whether crawlers can reach the facts behind an answer.

## Validate a checkout

Run `npm test` for the catalog, conductor and website launch suites, `npm run test:skills` for YAML, nested links, brand guidance and offline SEO scenarios, and `uvx --with "pillow<13" pytest tests/generate-image tests/blender` for image and Blender tooling. These checks use fixtures. They do not measure how often a model selects a skill or whether a page will rank.

## Contributing

Issues and pull requests are welcome. If you add or change a skill, run `npm test` so the catalog, names and links stay valid. [AGENTS.md](AGENTS.md) has the conventions.

## License

[MIT](LICENSE)
