---
name: design-with-taste
description: How to design like a person with taste instead of an average of the internet. Use whenever you design, redesign or restyle anything visual (a website, landing page, app screen, component, portfolio, email or deck), and whenever the person shares inspiration links, says they want something "better", "more creative" or "impressive", or gives you creative control. Covers raising your own bar, finding references with the person through the DesignTaste MCP, studying real sites by looking at them, checking in at the right moments, and checking your work with your own eyes.
---

# Design with taste

Agents design generic things for two reasons. They design from memory, which is an average of everything they have seen, and they stop at the first version that works. People with taste do the opposite. They look at real work they admire, they notice exactly what makes it good, and they keep going after it works.

This skill puts you in that loop. It is not a visual style. Nothing here should make your work look like DesignTaste, like this skill's author, or like any house look. The result should look like it belongs to the person you are working with, and it should be better than either of you expected.

The loop:

1. Set the bar
2. Find out what they like, with real examples, and stop to check in
3. Work from one anchor reference
4. Build to the anchor's system
5. Compare it with the anchor, side by side
6. Show it, then go further
7. Write the taste down

Do all of it for a new design or a redesign. For a small change (one button, one section), do 3 to 5 at the scale of the change and skip the rest.

## 1. Set the bar

The person who wrote this skill got his best results by telling the agent things like: *"I want you to genuinely impress me. Try to even impress yourself. Make it 100 times better than you normally would. Literally 100 times better."* That sounds like hype. It works because it changes what the agent is aiming at. Hold yourself to that without being told:

- **The references are the bar.** Your page should sit next to the best reference you found without looking like the amateur in the room. If it would not, it isn't done, however clever it is.
- **Your first idea is the median.** Before you design, write one line describing the obvious version: the layout and look anyone would produce from this brief. That is the thing to beat, not the plan.
- **Name the signature moment before you build.** Every memorable design has one thing someone would screenshot and send to a friend: often a photograph, a type treatment or a layout decision, sometimes an interaction. Decide what yours is and where it lives. A gadget (a draggable widget, an object drawn in CSS) is not a signature moment unless the references would do it too.
- **Spend boldness in one place.** One loud idea, everything else quiet and exact. Ambition is not clutter. Ten effects read as a template; one perfect effect reads as taste.
- **Craft is part of the bar.** Alignment, optical centering, consistent baselines in numbers, hover and focus states, empty and error states, loading, mobile, reduced motion, how a share image crops in a text message. Most "wow" is a hundred small things that are right.
- **Creative control means use it.** If the person hands you the wheel, make real decisions (new type, new art direction, cutting something that no longer fits) and tell them what you decided and why. Don't ask permission for each move.
- **When the person pushes, swing bigger.** "Go further", "impress me", "that's cool, what else?" are literal requests for bolder ideas, not more polish on the same idea.

## 2. Find out what they like

Taste is personal, so start from the person, not from you. Reactions to concrete examples are worth far more than adjectives, so get examples in front of them early.

**Gather what you already have.** Links they sent, their current site or product, brand files in the repo (`BRAND.md`, `DESIGN.md`, a design system, tokens), and anything they said they love or hate. Write a short taste brief for yourself:

```
Making: <what it is, who it's for, what it must do>
Loves: <specific things, in their words, with the source>
Hates: <specific things, in their words>
Must keep: <brand, content, features that stay>
Open: <what they've left to you>
```

**Ask only what you can't work out.** If they gave no references, ask one short question: which sites or apps do they wish theirs felt like, and what do they dislike about the current one. Don't run a questionnaire.

**Find references with the DesignTaste MCP.** DesignTaste is a curated gallery of standout websites with an open MCP server (`https://designtaste.wtf/api/mcp/`). Use it to turn the brief into real examples:

- `search_sites` with the brief's words, a `category` and a visual `tag` (Dark, Minimal, Editorial, Typography, Motion, 3D, Playful and others).
- `find_similar_sites` from a site they named that's in the catalog, or from tags.
- `get_site` with `include_image: true` to see a screenshot, and read its `observation` and, where present, its `lesson` and `caution` notes. The lesson says what to take; the caution says how copying it goes wrong.
- `get_saved_list` if they give you a `dt_...` moodboard ID. That is their taste, already curated.

See [references/designtaste-mcp.md](references/designtaste-mcp.md) for tool details, search recipes, and what to do when the MCP isn't connected.

**Check in: "Is this what you mean?"** Before you build anything big, show 4 to 8 references grouped into 2 or 3 distinct directions, with one line each on what you'd take from it. Make a shareable moodboard with `create_saved_list` so they can open it in a browser and look properly. Ask one question: which direction, or which pieces from each. Their answer tells you more than any description.

This check-in is a stop. For a new design or a redesign, end your turn after it and wait for their answer. Don't build first and ask afterwards: a finished page anchors them to your guess.

If they've said they're away or don't want questions, still find and study references (steps 2 and 3); only skip the wait. Pick the direction yourself from those references, say which and why at the top of your work, and carry on. Building from memory is the failure this skill exists to prevent, and "don't ask me anything" doesn't change that.

## 3. Work from one anchor reference

Agents fail here by glancing at a few thumbnails and then designing from memory. A thumbnail shows you the mood. The quality lives in measurements, imagery and restraint you can only see at full size.

**Pick an anchor.** From the references, choose the one site whose quality you are going to match, ideally one close to the person's product in kind (a shop for a shop, a tool for a tool), not just in mood. Add at most one secondary reference for a specific technique. Say which you chose.

**Look at the whole page at full size.**

- Open the live site in a real browser if you have one: scroll it, hover, resize to phone width. See [references/studying-live-sites.md](references/studying-live-sites.md).
- Otherwise open its `imageUrl`, the tall full-page capture, in a browser and read it in screen-sized crops from top to bottom. A plain HTTP fetch of DesignTaste images can be blocked by bot protection; a browser gets through.
- Never work from the 640×400 thumbnail alone.

**Write the anchor's system down, measured.** Before any code, fill this in from what you see:

```
Anchor: <site>, and why it fits
Grid: <max width, columns, outer margins, gutter>
Type: <family style, sizes for display / heading / body / label in px, weights, tracking, case>
Color: <background, text, accent, how much of the page each covers>
Imagery: <what kind (photography, product shots, 3D, screenshots), how big, how cropped, how much of each screen is image>
Rhythm: <section heights, space between sections, how dense each screen is>
Restraint: <what it leaves out: borders, shadows, effects, copy>
Take: <the 2 or 3 things you are taking>
```

**Get real imagery.** Most standout sites are standout because of their images. Match what the anchor does:

1. Use the person's own photos, product shots or screenshots if there are any.
2. Otherwise generate images with an image model, for example the `generate-image` skill, art-directed to match the anchor's imagery notes.
3. Otherwise use licensed stock (such as Unsplash), chosen and cropped with care, and say it's a stand-in.

Never stand in a CSS drawing or an SVG illustration of the product where the anchor uses photography. For a software product, the real interface is the imagery, built at the same fidelity as the anchor's.

**Take techniques, never identities.** Take the measurements, the mechanisms and the principles. Don't copy logos, wordmarks, copy, illustrations, photography or a whole layout. Combine the anchor with a technique from the secondary reference to make something neither has.

## 4. Build to the anchor's system

Write the direction down before you code: type, color, layout, imagery, the signature moment, motion and what reduced motion does, and what you're leaving out on purpose. Start from the anchor's measured system, then make it the person's: their content, their product, their brand. If any part of the direction could have come from any similar prompt, change that part.

**Check in before a big change, not after.** If the direction drops something they had (an art style, a font, a section), changes the brand, or would be expensive to undo, say it in three lines and let them react. Otherwise build, and list those choices under "Decisions for you" when you show it.

Build with their real content. Placeholder text hides layout problems and makes everything look generic.

## 5. Compare it with the anchor, side by side

You haven't finished when it compiles, or when it has no bugs. You've finished when it holds up next to the anchor.

- Screenshot your page at the anchor's width and put each of your screens next to the matching crop of the anchor, in one image if you can.
- List every gap, concretely: "their display type is 64px at weight 400, mine is 96px at 800", "their hero is 80% photograph, mine is a drawn object on a flat color", "they have three things on this screen, I have nine".
- Fix the gaps and compare again. Do at least two full passes. Stop only when a designer seeing both side by side would not pick yours as the weaker one.
- Then check the craft: phone and tablet widths, hover and focus states, icons that aren't centered, numbers that don't line up, one word wrapping onto its own line, dark mode if it exists, and how the share image crops.

## 6. Show it, then go further

When you show the work:

- Lead with what you built and the signature moment, with screenshots or a preview link.
- List **Decisions for you**: choices they might disagree with, each in a line.
- Say what you couldn't verify, such as a browser you didn't test or motion a screenshot can't show.

Then offer the further pass without being asked. List three to six concrete ideas that would push it further, each a sentence, and say which you'd do first. The person behind this skill kept asking "what other cool stuff could we add?", and the answers to that question produced the best parts of the work. Ask it for them.

When they react, take it literally and move fast. "I love X" means find more places X belongs. "This feels off" with a screenshot means look at exactly that spot first.

## 7. Write the taste down

Taste that only lives in a conversation is lost next session. Once the direction has settled, record it where future work will find it, usually a `BRAND.md` or `DESIGN.md` at the project root, or the project's existing design system. Include the type, colors, spacing, the signature elements and how they work, voice rules if you touched copy, the references that shaped it, and a short "never do" list. If the project has an agent instructions file (`AGENTS.md`, `CLAUDE.md`), add one line pointing to it.

Ask before creating new files in a project with its own conventions.

## Words the person can use

If the person seems unsure how to steer you, tell them these work:

- **"Go further."** Run the further pass in section 6 and build the best ideas.
- **"Show me options."** Go back to section 2 and show directions as references.
- **"Impress me."** Re-read section 1 and make a bolder bet.
- **"Use my list dt_..."** Use that DesignTaste moodboard as the brief.
