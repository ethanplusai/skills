---
name: design-with-taste
description: Inspiration-led design. Find a reference site the person loves, recreate its design system and layout faithfully (its exact fonts, colors, type scale, spacing, components and section structure), then fill it with their content and customize it. Use whenever you design, redesign or restyle anything visual (a website, landing page, app screen, component, portfolio, email or deck), whenever the person shares an inspiration link or says "make it look like X" or "in the style of X", when they want something "better", "more creative" or "impressive", or give you creative control. Covers finding references through the DesignTaste MCP, extracting a live site's real styles with a script, rebuilding to match, comparing the result with the reference by the numbers and by eye, and checking in at the right moments.
---

# Design with taste

Agents design generic things because they design from memory, which is an average of everything they have seen. Designers with taste start from a piece of work they admire and get very close to it before they make it their own.

This skill works the same way. **The goal is to recreate the inspiration**: its fonts, colors, type scale, spacing, components, imagery and the order and layout of its sections, closely enough that anyone who knows the reference recognizes the style at a glance. Then you fill it with the person's content and customize it. The quality comes from the reference, so the closer you get to it, the better the result.

The style is always one the person chose or approved. This skill never brings a look of its own.

The loop:

1. Find the inspiration, and check in
2. Extract its design system from the live site
3. Recreate it with their content
4. Compare with the reference until it matches
5. Customize
6. Show it, then go further
7. Write the system down

Do all of it for a new design or a redesign. For a small change to an existing site, the person's own site is the reference: extract its system (step 2) and match it.

## 1. Find the inspiration, and check in

**Use what they gave you first.** A link they sent, a site they named, a `dt_...` DesignTaste moodboard (read it with `get_saved_list`), or their current site if they like it. If they named one site, that is the anchor; skip the search.

**Otherwise find candidates with the DesignTaste MCP**, a curated gallery of standout sites (`https://designtaste.wtf/api/mcp/`):

- `search_sites` with words from the brief, a `category` and a visual `tag`; `find_similar_sites` from a site they like.
- `get_site` with `include_image: true` to see each one, and read its `observation`, `lesson` and `caution` notes.
- Prefer sites close to their product in kind (a shop for a shop, a developer tool for a developer tool). The structure transfers much better than the mood.

See [references/designtaste-mcp.md](references/designtaste-mcp.md) for search recipes and connecting the server.

**Check in.** For a new design or a redesign, show 3 to 6 candidates with one line each on why it fits, make a moodboard with `create_saved_list`, and ask which one to build from. End your turn and wait: their pick is the most important decision in the whole job.

If they're away or said not to ask, pick the anchor yourself, say which and why at the top of your report, and carry on. Never skip having an anchor.

**One anchor.** Everything gets built from one reference site. You may borrow one component from a second site, built in the anchor's style. Mixing several systems is how designs go back to generic.

## 2. Extract its design system

Don't eyeball the style from a screenshot. Read the real values out of the live site:

```bash
node <skill-dir>/scripts/extract-style.mjs https://anchor.example --out refs/anchor
```

It scrolls the page in a browser and writes `style.md` and `style.json`. These list:

- every font with its weights, where the files come from, and whether it's on Google Fonts;
- the type scale (size, weight, line height, tracking and color of every text style, largest first);
- background, text and border colors by share of the page;
- the button styles, radii, shadows and content width;
- the CSS variables;
- each section's height, background, column count and how much of it is image.

It also saves `full.png`, one-screen crops `screen-01.png` onward, and `phone.png`. It needs Playwright. If the site blocks automation or you can't run it, see [references/recreating-a-design.md](references/recreating-a-design.md) for the in-browser snippets and the screenshot-only route.

Look at every crop, then write the spec. This is the contract for the build:

```
Anchor: <site and url>
Fonts: <family and weights per role: display, body, mono, labels> (original, or the free match and why)
Type scale: <each role: size / weight / line height / tracking / case>
Colors: <hex per role: page, surface, ink, muted ink, borders, accent, button>
Layout: <content width, side margin, grid, section spacing, radii, shadows>
Components: <nav, buttons, cards, tags, inputs: exact styles>
Imagery: <what kind, how big, how cropped, how much of each screen>
Sections: <the anchor's sections in order, each mapped to the person's content>
Motion: <what moves, how, and when>
```

**Fonts.** Use the same font when it's free (Google Fonts, or open source) or when the person has a license. When it's commercial, pick the closest free match by setting a line of the anchor's text in two or three candidates next to the original crop and choosing by eye. Match the proportions, x-height and weight, not just the category.

## 3. Recreate it with their content

Build the anchor's page, section by section, with the person's content in it:

- Same section order and the same layout inside each section: columns, alignment, where the headline sits, how big the image is.
- The exact type scale, colors, spacing, radii, buttons and borders from the spec, set up as CSS variables first.
- The same kind of imagery at the same size and crop. Use their own photos or product screenshots, otherwise generate images (for example with the `generate-image` skill) or use licensed stock labeled as a stand-in. For software, build the real interface at the anchor's fidelity. Never draw a product in CSS where the anchor uses a photograph.
- Where their content needs a section the anchor doesn't have, build it from the anchor's own components. Where the anchor has a section they have nothing for, drop it rather than invent content.

**What you recreate and what you don't.** Recreate the design: system, layout, components and the feel of the imagery. Never take the brand or the content: their logo or wordmark, their written copy, their photos and illustrations, and font files you have no license for. If the person asks for a literal copy ("headline and all"), build the design and write copy for their product in the same rhythm and length.

## 4. Compare with the reference until it matches

Run the extractor on your own page and compare the two:

```bash
node <skill-dir>/scripts/extract-style.mjs index.html --out refs/build
node <skill-dir>/scripts/extract-style.mjs --compare refs/anchor/style.json refs/build/style.json
```

It lines the two up: fonts, type scale rank by rank, nearest colors, content width, radii and sections. It ends with a list of gaps. Then put each of your screens next to the anchor's crop at the same width, in one image, and list what still differs by eye: "their hero image fills 60% of the screen, mine 35%", "their nav is 60px tall with 14px links, mine is 80px with 16px".

Fix everything, rerun the compare, and look again. Do at least two passes. You're done when the numbers line up and someone who knows the anchor would say yours is built on the same system. A version that is "inspired by" but drifts on type size, weight, spacing or color is the failure this step exists to catch.

Then check the craft: phone and tablet widths, hover and focus states, reduced motion, nothing wrapping badly, and how the share image crops.

## 5. Customize

Only now change the system, and only where the person needs it: their brand color or logo, their own photography, something they asked for, or one signature moment that comes from their product. Each change uses the anchor's language: their accent goes where the anchor's accent was, at the same weight. List every departure from the anchor in your report.

**Check in before a big change.** If you'd drop something they had (a font, an art style, a section) or change their brand, say it in three lines and let them react first.

## 6. Show it, then go further

- Lead with the anchor you built from and the page, with screenshots or a preview link, next to the anchor.
- List **Decisions for you**: substituted fonts, stand-in images, invented details, departures from the anchor.
- Say what you couldn't verify.
- Offer three to six concrete ideas for a further pass, and which you'd do first.

When they react, take it literally. "I love X" means use X in more places. "This feels off" with a screenshot means look at exactly that spot first. "Closer to the reference" means another compare pass.

## 7. Write the system down

Once it settles, save the spec where future work will find it, usually `DESIGN.md` at the project root or the project's design system. Include the anchor and its URL, fonts, tokens, components, imagery rules and a short "never do" list. If the project has an `AGENTS.md` or `CLAUDE.md`, add one line pointing to it. Ask before creating files in a project with its own conventions.

## Words the person can use

- **"Make it look like <site>."** That site is the anchor. Start at step 2.
- **"Use my list dt_..."** Pick the anchor from that moodboard.
- **"Closer."** Run another compare pass in step 4.
- **"Go further."** Build the best ideas from step 6.
