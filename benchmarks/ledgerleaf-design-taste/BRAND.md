# Ledgerleaf

Read this before changing the demo. [Live specimens](brand/index.html) use the same source as the sample.

## Audience

A bookkeeper deciding whether a repeated invoice belongs in a CSV. Show the match first, the effect on the total next, and the data that leaves the page last.

## Idea

**Place two tipped paper invoices on a warm desk and mark the matching numbers in lime.**

## Voice

Use sentence case. Name the supplier and dollar amount. Label the action and its inverse. Avoid claims about automatic detection or actual savings.

- One invoice. Two entries.
- Exclude repeat
- Keep both
- Original entries unchanged

## Color

| Token | Hex | Use |
| --- | --- | --- |
| Ink | #122e36 | Headings, logo outline, secondary button |
| Paper | #f8f6f0 | Canvas |
| Lime | #bde269 | Leaf and primary action |
| Muted | #546568 | Supporting copy |
| Stamp | #ae402e | Duplicate on the second sheet only |

## Type

Georgia 400, 60–103px/.96, -.068em for the statement, italic only on the second line. On phones use 54–76px. Georgia 32–48px/1.12 for section titles, down to 24px on small phones. System UI 16–20px/1.5 for copy and 650 for actions. Monospace 11px with .1em tracking for labels. Keep amounts tabular.

## Layout and signature

Center 86% up to 1200px. Keep supporting text within 385px. Start with a 49/51 split and stack below 761px. Use 8px corners on buttons, straight rules around the ledger and pricing at the foot. Keep the .slip pair at -10 and +9 degrees. Both highlighted identifiers and totals must be readable. The stamp belongs to the repeat.

## Components and motion

The .logo keeps the tilted leaf. #toggle reverses exclusion, #total reflects the included sum and #export downloads current rows. Buttons lift 2px on hover. On exclusion the sheets shift for 450ms ease and the repeat fades to 72% over 400ms. No idle animation. With reduced motion all changes are immediate.

## Imagery and access

Use the original inline fern and printed sample line items only. The illustration scales on phones. Keep the data in a readable table, mark the excluded amount with text and a line, announce changes, preserve dark ink over lime and show a 3px focus ring.

## Review

- [ ] Both L-204 marks visible
- [ ] Both $480 totals visible
- [ ] Keyboard toggle and undo
- [ ] $720 with two exported rows
- [ ] $1,200 restored with three exported rows
- [ ] No network or horizontal scroll

## Files and references

Tokens, fonts, motion, components and data live in index.html. Run test.cjs for the browser checks. See README.md for reference links and the rationale for each choice.
