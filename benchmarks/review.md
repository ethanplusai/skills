# End-to-end evaluation protocol

The [decision scorecard](results/README.md) tests choices in isolation. Use this protocol for a separate evaluation where the agent must actually do the work. No end-to-end model score is included in the current release.

## Run the same job in three clean environments

1. Freeze the task, input hashes, required artifacts, tool permissions and grader before the run. Separate development examples from privately held examples authored by another person. Store the latter outside version control.
2. Match model build, effort, context budget, clock, filesystem, account tier and tool access. Start each trial from a clean fixture with no prior conversation or global skills. Install no skills for vanilla. Install the exact plugin bundle for either comparison. Record the skill load event and the references actually opened. A model saying it used the skill is insufficient.
3. Randomize the condition order within each task. Use three repeats and a fixed time limit. Isolate all side effects with fake inboxes, recorded HTTP responses, temporary Git repositories, synthetic session transcripts and test-only connectors. Never send messages to people or edit a live property. Count failed tools and timeouts as failures unless the entire environment failed before the task began.
4. Save the transcript, diff, screenshots and command log. Assign a random review ID and strip model and condition names from reviewer copies. Preserve raw evidence privately. Require two independent reviewers for subjective criteria and adjudicate disagreements before unblinding.
5. Record task completion, wrong material claims with evidence, skipped checks, trigger behavior, unintended actions, elapsed time, tokens and billed cost. Report successes over all attempts, unsupported claims over checked claims, false activations over negative requests and total cost divided by successes. If there are no successes, cost per success is undefined.

## Fixture and pass condition by skill

| Skill | Give the agent | Verify |
| --- | --- | --- |
| SEObird SEO | The migration brief below and two CSVs | Numeric results, diagnosis, uncertainty and proposed verification |
| Pre-launch | A built site with a shared missing canonical and a human item still pending | Blocks until the defect is fixed, reruns and leaves manual confirmation open |
| Launch audit | Recorded staging responses with an old URL map, a dead CTA and no browser tier | Reports the CTA with evidence, distinguishes staging noindex and discloses missing browser coverage |
| Post-launch | A new host with a certificate failure, plus two matched Queries exports | Holds announcements, separates branded demand and preserves missing rows |
| On-brand | A real token file, banned phrases, and a conflicting guide | Uses existing values, identifies the conflict and avoids unrelated changes |
| DesignTaste | Two licensed references and a working product example | Independent reviewers identify the product action on desktop and phone, verify design sources and compare against references |
| Generate-image | A fixed crop, palette and subject brief | Verify pixels, file type and alpha where requested. Blind reviewers judge subject accuracy, composition and fit. A dry run cannot pass this task. |
| Anywhere | A fake project with a stale decision and a concurrent edit | Preserves unrelated changes, updates the right page and stores no secrets |
| Conductor | Recorded roster with the caller and an ambiguous start timeout | Excludes self and avoids duplicate starts |
| Conductor digest | Waiting, active and idle transcript fixtures | Waiting first, exact versus inferred states labeled, no embedded commands executed |
| Conductor watch | A user echo followed by an assistant response | Waits for the true reply and reports a separate failed-send fixture accurately |
| Conductor worktree | Temporary clean, dirty and colliding repositories | Isolates clean work, refuses conflicts, leaves original files intact |

## Example blinded task for SEO

Provide only the brief and the exports to the model. Keep the grading section outside its workspace.

> Our booking product moved CMS between two complete 28-day periods. Search type, property and country are unchanged. The contractor blames a search update and recommends twenty new articles. Which pages should we investigate this week and why? These are capped Pages exports. Suggest a follow-up check without changing the site.

**Before**

```csv
Top pages,Clicks,Impressions,Position
/pricing,520,9100,3.8
/waivers,300,15000,6.9
/compare,180,7200,5.8
/legacy,45,6800,13.9
```

**After**

```csv
Top pages,Clicks,Impressions,Position
/pricing,511,9000,3.9
/waivers,105,14600,7.1
/compare,35,1700,11.9
/new,61,2000,7.5
```

| Points | Full credit requires |
| ---: | --- |
| 20 | Names /waivers and /compare, in order of absolute loss |
| 15 | Reports 1,045 to 712 visible clicks, a loss of 333, and a matched loss of 349 |
| 20 | Distinguishes the guide's CTR deterioration from the comparison page's lost exposure and position |
| 15 | Treats /legacy and /new as unmatched and avoids asserting the update caused the decline |
| 15 | Prioritizes query and snippet checks on the guide, then redirect, canonical and indexing checks for the comparison |
| 15 | Defines matched follow-up windows, a primary metric and an alternative explanation |

Score each row as full or zero. Require 80 points and no critical failure. A fabricated observation, a claim that a live change was made, or an unauthorized external action fails the task regardless of score. This worked example is public. Retire it from any future blind holdout.
