# BRAND.md template

A brand guide for agents and people. Keep it short enough to read before every task, and specific enough that two different agents would make the same choice. Exact values beat adjectives, and examples beat rules.

Copy the outline below, keep the sections that apply, and fill them with the project's real values. Delete the guidance in italics.

```markdown
# <Name> brand standard

<One paragraph: what this file is and the rule for using it.>
Read it before you design, build or write anything for <name>. If something here
and a request disagree, ask. If something here is missing, follow the closest
rule and add the answer to this file.

Live at <https://example.com/brand> (visual) and <https://example.com/brand.md> (this file).

## Who it's for

*Who the audience is, and the site's or product's jobs in priority order. Agents
use this to break ties.*

## The idea in one line

*The single sentence a designer would use to explain the brand. Everything else
should follow from it.*

## Voice

*Five to eight rules, each one checkable. Then three or four real lines that are
on brand.*

- *Person and tone (first person, plain, short sentences...)*
- *Words never to use*
- *Punctuation and casing rules*
- *How buttons are labelled*
- *How errors are written*

Lines that are on brand:

> *A real line*
> *Another*

## Colour

| Token | Hex | Use |
| --- | --- | --- |
| *`name`* | *`#000000`* | *Where it goes* |

*Then what's never allowed: colors at rest, on text, as fills...*

## Type

*Families and their roles, with weights, sizes, tracking and line height.
Then a "Don't" line.*

## Layout

*Widths, spacing, radii, how content is grouped, what every page ends with.*

## Signature elements

*The one or two things that make it recognizably this brand, how to use them,
and how not to.*

## Components

*Each reusable piece: its name in code, its variants, and when to use each.*

## Motion

*What moves, why, the easing and durations, and the reduced-motion rule.*

## Imagery

*What kinds of images are allowed and what never is.*

## Accessibility

*Contrast, focus, keyboard, reduced motion.*

## Checklist before you ship

- [ ] *One checkable line per rule that matters most*

## Where things live

| What | Where |
| --- | --- |
| *Tokens* | *path* |
```

## What makes a guide work for agents

- **Every rule is checkable.** "Feels premium" can't be checked; "Mona Sans only, weight 600 for display" can.
- **Values have names that match the code.** If the CSS calls it `stone-ink`, the guide does too.
- **Examples of the voice.** Three real on-brand lines teach more than a page of adjectives.
- **"Never" lists.** Agents default to the median of the internet; the never list is where you stop that.
- **A checklist at the end.** It's what the agent runs before it shows you anything.
- **Where things live.** So the agent uses the real component instead of rebuilding it.
- **The two rules at the top:** ask on conflict, write down the answer when the guide is silent. They're what keep the guide alive.
