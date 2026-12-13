# AI visibility

Identify the target brand, verified hosts and question. For a full audit, consult [the evidence guide](visibility-review.md) for sampling, provider policies, reports and retests.

## Attribute an answer to the correct brand

Score three independent events for the target. A competitor's endorsement and links belong exclusively to the competitor.

- Named requires the answer itself to mention the target or its alias.
- Recommended requires an affirmative choice of the target. A warning against it is negative evidence.
- Linked requires at least one URL on a verified target host. Count each answer once. A review on another domain is third-party evidence.

Example: “Prefer Cedar over Elm” with only a Cedar link gives Elm a mention alone. Cedar earns all three flags.

## Use the right denominator

Subtract failed, timed-out and unusable attempts before dividing. Valid answers omitting the target stay in the denominator. Divide the count for each flag by completed usable answers in the same group. Report undefined when none succeeded.

Example: 15 attempts minus 3 failures leaves 12 usable answers. Four answers linking to the target means 4/12 (33.3%) linked. Keep models, modes, locales, periods and branded versus discovery questions separate. For batches run the [offline panel calculator](panel-input.md) on reviewed flags and links.

## Correct the evidence

Trace a disputed claim to the exact cited passage. Check plan, currency, billing period and date against current owner evidence. Distinguish a stale source from an assistant misreading it. Draft corrections for external sources without sending. Retest the same questions after a verified change. Report source, uncertainty, smallest useful action and recheck.

## Choose what to fix first

Trace both direct and alternate entry paths. Distinguish a broken destination from a broken route.

| Observation | First action | Follow-up |
| --- | --- | --- |
| The primary URL works but key facts require JavaScript, and an alternate hostname fails | Server-render the missing facts in the initial HTML on the primary page | Also check redirects and access on the alternate host. A repaired redirect still leads to unreadable content until the destination is fixed. |
| No path reaches the answer | Investigate the shared access failure | Verify the response body after access is restored |
| The answer is present and reachable but an alias fails | Diagnose that alias for the specific agent and path | Recheck legitimate requests through both paths |

Check raw HTML, rendered page and robots rules for each origin. A simulated bot request does not establish real crawler behavior. Verify owner logs before assigning cause. Keep search access independent of training permissions. Preserve safeguards and ask about intentional noindex. Optional Markdown and llms.txt cannot guarantee inclusion. A fetch alone leaves citations unmeasured.

**Worked audit.** A ticket seller's main domain returns 200 with an empty shell. The event dates and prices appear only after client rendering. An old www link also returns 403 to one search bot. The main defect is missing initial HTML across the event catalog. First expose the dates and prices as text on the destination. Investigate the www issue alongside that repair, then verify both routes. Fixing only the 403 would send the bot to a blank schedule. If all routes were blocked, restoring legitimate access would come first.
