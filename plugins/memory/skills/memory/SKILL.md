---
name: memory
description: How to give your agents one shared memory with Anywhere. Use whenever the person shares an idea ("idea:", "what if", "btw", "we should someday"), makes a decision, says what's next, asks you to remember or note something, asks what was decided or where things stand, says "pick up where we left off", or types "ideas" to see their list; at the start of work on a project, and when you finish a task or a session. Covers what to capture from what they say, where each kind of thing goes, capturing ideas without breaking focus, bringing the right things back at the right time, and keeping it all tidy.
---

# Memory

Agents forget. Every new session, every switch between Claude, ChatGPT and Codex, the person explains their project again, and the ideas they mention in passing are gone by the next day. This skill fixes that by capturing what matters as you work and bringing it back when it's useful.

Memory lives in [Anywhere](https://anywr.ai): a small set of markdown pages per project that every agent the person uses can read and write. This skill decides **what** to keep and **when**. How to use Anywhere's tools and its page rules is covered by Anywhere itself: call its `guide` tool once per conversation, and follow the `anywhere` skill if it's installed.

## Where memory lives

- **Anywhere's MCP tools** (`list_projects`, `get_project`, `resume`, `read_page`, `write_page`, `append_to_page`, `search`, `show_page` and the rest). This is the normal way in.
- **The `.anywhere/` folder** in a linked project: the same pages as files, kept in sync by Anywhere's `anywr` command.

**If neither is there,** say once that memory needs Anywhere, and offer to set it up. Anywhere's [install guide for agents](https://github.com/ethanplusai/anywhere/blob/main/docs/install-for-agents.md) has the steps: a free local server on their computer, or the hosted service at anywr.ai. Don't invent another place to keep things. If they say not now, carry on, and at the end of the session give them a short summary of what you would have saved.

Your own built-in memory, if your app has one, is for the person's general preferences. Anywhere is for knowledge about their projects that every agent needs.

## Listen for what's worth keeping

People rarely say "save this". They say it in passing. Listen for these and file each one where it belongs:

| They say something like | It's | It goes in |
| --- | --- | --- |
| "Idea:", "what if we", "we should someday", "btw, it'd be cool if" | An idea | `ideas.md` |
| "Let's go with", "we decided", "no, do it this way instead" | A decision | `decisions.md`, with the reason |
| "Not sure yet", "I need to ask Sam", "let's think about it" | An open question | `open-questions.md` |
| "Next we'll", "after this", "tomorrow I want to" | A next step | `plan.md`, under Next |
| "Always", "never", "I want it done this way" (about this project) | A rule | `rules.md` |
| "The site's on Vercel", "billing goes through Stripe" | Where something lives | `where.md` |
| A change in what the project is or where it stands | The current state | `overview.md`, rewritten |
| A big subject that keeps coming up | A topic | `topics/<subject>.md` |

Capture the conclusion and the reason, in a line or two, in the person's own words where you can. Don't capture scratch work, transcripts, guesses presented as facts, or anything already in the code or git history. Never store secrets: note where a secret is kept instead. If something feels personal or sensitive, ask before saving it.

Make sure each thing goes to the right project. Use the project for the folder you're in, or the one the person named. If it's unclear, ask. Create a new project only when they agree.

## Capturing an idea without breaking focus

Ideas arrive in the middle of other work. Treat them like a quick aside:

1. **Don't stop the current task.**
2. Add one dated line to the project's `ideas.md` with `append_to_page`: the idea in their words, plus a few words of context if it isn't obvious (what you were working on when it came up).
3. Confirm in one short line, such as "Saved to ideas.", then go straight back to what you were doing.

If they type "ideas" on its own or ask to see their ideas, show `ideas.md` with `show_page` if you have it, otherwise read it and list the ideas briefly.

## Capturing without being asked

Decisions, open questions and next steps should be saved even if nobody says "save this", but at natural pauses, not after every message:

- When a decision is made or a question is settled.
- **Before a long step**, update `plan.md` (Now and Next) so a cut-off session can be picked up.
- **When you finish a task or the session**, update `plan.md` and add a dated line to `log.md` saying what happened.

After saving anything, tell the person in one line which page changed. Saving should be visible but never noisy.

## Bringing it back

Memory is only useful if it comes back at the right moment.

- **At the start of work on a project,** call `resume` and start from Next in `plan.md`. Don't make the person re-explain anything that's written down.
- **When an idea in `ideas.md` relates to what they're about to do,** mention it naturally: "You had an idea about X. Want to do that too?" Don't list every idea every time.
- **When you finish a task,** check `ideas.md` again. If an open idea relates to what you just did, suggest it as a next step. If what you built covers an idea, remove it from `ideas.md`, note it in `log.md`, and say so.
- **When they ask** "what did we decide about X", "where are we on Y" or "what was that idea about Z," read or search Anywhere and answer from it, naming the page. If it isn't written down, say so rather than guessing.
- **If they seem to be wrapping up** and have open ideas, a one-line reminder is enough.

## Keeping it tidy

Memory that grows forever stops being read. When a page gets long, or when the person asks you to clean up:

- Move ideas that became real work into `plan.md`, and drop ideas they've rejected (note it in `log.md`).
- Move settled questions from `open-questions.md` to `decisions.md`.
- Edit a reversed decision where it stands, with a dated note, rather than adding a contradicting one lower down.
- Rewrite `overview.md` so its current state is true today.
- Give a subject its own `topics/` page once it outgrows the standard pages.

Tell the person what you moved or removed. Don't quietly delete their notes.
