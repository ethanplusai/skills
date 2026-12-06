# Example: the ethanplus.ai brand standard

ethanplus.ai keeps its brand in one file, `BRAND.md` at the repo root, and publishes it two ways:

- <https://ethanplus.ai/brand.md>: the raw file, so any agent anywhere can read the standard.
- <https://ethanplus.ai/brand>: a page that shows the brand using the site's own live components (glass buttons, word chips, chrome objects), with the raw file one click away.

Read both when you want a model to follow. What follows is why it works. Use the structure, not the look: copying another brand's colors or signature elements into a different project is exactly what this skill exists to prevent.

## The rule at the top

The file opens with how to use it: read it before designing, building or writing; if a request disagrees, ask; if something is missing, follow the closest rule and add the answer. The repo's `AGENTS.md` repeats this in one line, so every agent session starts there. Those two sentences turn a static document into one that improves every time an agent hits a gap.

## Purpose before style

"Who it's for" lists the site's three jobs in order: show the work, get hired, get people to learn along. When two good options compete, the agent picks the one that serves the earlier job.

## One-line idea

"A white, quiet page where the colour and depth come from the work and from small polished-chrome objects." Nearly every other rule follows from it: why the page is white, why color only appears on hover, why there's one dark panel at most.

## Voice rules that can be checked

Plain first person, no hype words (with the list), no em dashes, sentence case, buttons that say exactly what happens ("Request a project", never "Submit"), and errors that explain without apologizing. Then four real lines that are on brand. Each rule is something an agent can search its own copy for.

## Exact values with code names

The color table gives each token's name as it appears in the CSS, its hex value and its use. The iridescent accent colors come with strict limits: only behind glass, only on hover or focus, never as a fill, never on text. Type gives the family, weights, width, tracking and sizes per role, then a "Don't" line for the usual agent habits: all-caps labels, eyebrows, a second typeface, accenting one word.

## A signature, fenced in

The polished-chrome objects are the brand's signature. The guide says how they're made (so new ones match), where they go, that each one means one thing, and that flat icons or emoji never replace them. A signature without limits gets overused; this one has them.

## Components by name

Each component is listed with its name in code and its variants (`glass-btn`, `glass-btn--ink`, `glass-btn--solid`...), when to use each, and limits such as "at most two buttons side by side". An agent reading this uses the real button instead of styling a new one.

## Motion with a reason

"Motion answers something", one playful set piece per page, named easing and durations, and reduced motion respected everywhere.

## A checklist and a map

It ends with a seven-line checklist to run before shipping and a "where things live" table pointing at the real files for tokens, fonts, objects, components and motion.

## What to take from it for any brand

- Put the usage rules at the top, and point agent instructions at the file.
- Lead with purpose, then a one-line idea.
- Make every rule checkable, and give examples for voice.
- Name values the way the code does.
- Give the signature element limits.
- End with a checklist and a map of where things live.
- Publish the raw file at `/brand.md`, and if you can, a `/brand` page built from the real components.
