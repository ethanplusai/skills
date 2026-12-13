# Ledgerleaf • DesignTaste trial

Open index.html locally. Compare with [the first attempt](../ledgerleaf/index.html). Both are fictional invoice review demos with the same supplier names, numbers, initial amounts, price and CSV. The example has one known duplicate. No matching engine, uploads or payments are involved. The planter and soil split is illustrative.

## Human test, still unscored

Randomize which page a reviewer sees first. After five seconds hide the page and ask which invoice repeats and how much would leave the export. Then let the reviewer exclude it, download the file and restore both entries. Record the first answer, seconds to correct download, errors and which version they would use and why. Answer key after the task — Fernway Supply L-204, $480 removed, $720 remaining. No human preference or conversion result is recorded yet.

## Procedure

Used the [DesignTaste source](https://github.com/ethanplusai/designtaste/tree/968f7f53205d66b278c8a26c9287be43c35b6910/skills/design-taste) and its extract-style.mjs on both pages and the four sites below. The connector rejected authentication, so the public gallery supplied the references. This is a guided redesign with a revised brief and feedback, separate from the historical model scores. It cannot isolate the effect of skill instructions.

- [Ramp](https://designtaste.wtf/sites/ramp/) paired a short headline with a vivid action. Put the dollar change beside the decision.
- [Mercury](https://designtaste.wtf/sites/mercury/) anchored the scene with a desk. Use actual sample invoices as the focal object and keep them visible on mobile.
- [Attio](https://designtaste.wtf/sites/attio/) brought the interface into the opening screen. Pull the ledger up to the first divider.
- [Stripe](https://designtaste.wtf/sites/stripe/) used a diagonal sweep to guide attention. Tilt the sheets in opposite directions.

The first study obscured a total. Left-align both totals and check hit targets on each number. The dotted background initially overflowed on phones. Reduce its extent. Keep the original leaf, system type, Georgia and lime button on paper. Switch white display text on a dark photograph to ink on paper. At 1440px the headline grew from 80px to 103px. The top of the export total moved from 1263 to 802px at 1440px and from 1309 to 716px at 390px in local Chrome. These are layout measurements only.

## Replay

With Playwright available to Node and Google Chrome installed, run `node test.cjs` here. Optionally pass an existing temporary directory for screenshots. This is a local browser test separate from CI. At 320, 390, 768, 900, 1280 and 1440px check overflow, readable match locations, keyboard exclusion and restoration, original row count, totals and all three CSV downloads. Fail on script errors and HTTP requests. See [brand specimens](brand/index.html) for the interactive standard. This is an offline fixture with no hosted routes.
