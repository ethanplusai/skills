# Checking work against a brand guide

Quick checks to run before you show anything. Adapt the patterns to the project's guide and stack. Run them on the files you changed, not the whole repo, so you only see your own drift.

## Copy

Search what you wrote for the guide's banned words, adding the usual agent tells unless the guide allows them:

```sh
grep -niE "seamless|unlock|supercharge|revolutioni[sz]e|game-?chang|elevate|effortless|leverage|cutting-edge|delve" <files>
```

Punctuation and casing the guide forbids, for example em dashes and Title Case headings or buttons:

```sh
grep -n "—" <files>
```

Then read each heading, button and error message against the voice rules. Buttons say what happens; errors say what went wrong and what to do next.

## Colors

Find raw color values in the code you wrote, then check each one is a token in the guide:

```sh
grep -noE "#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|oklch\([^)]*\)" <files>
```

Any value that matches a token should use the token's name instead. Any value that matches nothing is either a mistake or a new decision that belongs in the guide.

## Type

```sh
grep -noE "font-family:[^;]*|fontFamily[^,}]*" <files>
```

Only the brand's families should appear, through the project's font variables or classes.

## Components

Look for new buttons, cards, inputs or modals you styled by hand. If the brand has one, use it. Search the guide's "Components" and "Where things live" sections for the name.

## Visual

Screenshot the result at phone and desktop widths and compare it side by side with a page the owner considers most on brand. Check spacing, radii, how many colors are visible at rest, how many buttons sit together, and whether the signature element is used the way the guide says.

## Report it

End your summary with a short line such as:

> Brand check: copy, colors, type and components checked against BRAND.md. One new token added (`stone-warn`) and recorded in the guide.
