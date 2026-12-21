---
name: blender
description: "Direct and build photoreal Blender stills, products, environments, characters, cinematic shots and short films. Use for Blender art direction, storyboards, generating reference images for a 3D build, matching a photograph, fixing synthetic lighting or materials, animation, sound and render breakdowns. A brief or concept request can stop at visual development."
---

# Blender

Start by deciding what the viewer should notice, then what makes it believable. Respect the user's style, format and degree of creative control. Preserve approved elements, including camera movement. Work to the requested deliverable. A still can tell a complete story.

## Direct the image

1. **Choose the moment.** In one sentence describe the subject, what just happened or is about to happen, and the visible evidence. For a product, identify the quality the picture should demonstrate. For an environment, decide what left a trace. For motion, decide what changes, why and what stays with the viewer at the end. Use [story and shot design](references/direction.md) for examples, coverage and continuity.
2. **Make visual targets.** Inspect the user's images first. When the look is open, generate a strong photographic reference before investing in detail. In Codex use native image generation when available. In other agents this skill includes a self-contained image CLI that can use the user's Codex sign-in and other backends. See [reference generation and comparison](references/frames.md). Show real choices if the user wants to direct. When delegated, choose the direction with the clearest visual idea and continue.
3. **Turn art into decisions.** Mark the silhouette, subject size and center, horizon, foreground overlap, brightest patch, key direction, shadow softness and one familiar size cue. Pick the feature the viewer should recognize and the evidence that makes it believable. A portrait may depend on the eyes, a mechanism on the gap and highlight between two moving parts. For film, get additional reference views for meaningful changes of scale, action or angle. Carry identity, construction, weather and light between views. Correct physically contradictory references before modeling.

## Build the scene and earn the detail

- **Block in Blender.** Match the render aspect, camera height and perspective with simple geometry at real scale. Test where objects touch and what the camera can see around them. Compare a neutral render with the target. Correct the largest framing error while the scene is cheap to change.
- **Prove the subject first.** At viewing size, point to the action or defining feature without explaining it. Compare a close crop with the target. Can you see the form, the material and how the parts meet? If the crop fails, fix the subject or its light before detailing the set. If the crop works but the full image fails, look for competing highlights, overlap, scale or misplaced focus.
- **Diagnose ambiguous defects before a rebuild.** Describe what looks wrong in one frame. Pick two plausible causes and predict how a [single reversible test](references/build.md) would distinguish them. Inspect the matched renders before directing the fix. Restore the scene, make the smallest supported change and verify it in the finished shot. If you only have pictures, give the artist the test and conditional next steps. Keep the cause provisional.
- **Stage the light.** Test what receives each source, what it reflects and what it occludes. Preserve the intended darkness. Use a shaped reflection or local bounce to describe a surface that disappears. Use [photographic realism and diagnosis](references/build.md) for glass, people, scale, fog, contact and render defects.
- **Make the important surfaces physical.** Model anything that must change contour, cast a moving shadow, catch a reflection or reveal a hidden side. Use [asset separation and projection](references/rebuild.md) when photographic elements are appropriate. Respect requests for entirely modeled work. Never pass a generated still off as a Blender render.
- **Direct motion only when called for.** Block the full action and edit before polishing. Review the most revealing angle and the fastest motion. A shot can hold still while the subject changes. Match the timing of contact, response, light and sound.

## Prove it before delivery

Keep the strongest verified scene. Before changing it, name the visible defect and what must survive. [Compare the target, previous render and candidate](references/frames.md) at the same moments, including the end of the action. Check the subject crop and the full picture separately. If a revision loses an approved feature or breaks the action, recover the working version and isolate the change. Only promote a revision after seeing the result. If you cannot inspect it, identify it as unverified.

Render at the requested size and verify the actual files. Reopen the saved scene with its assets. For a still, inspect the final image after export. For a film, review picture, cuts and sound at playback speed. See [finishing and delivery](references/finish.md) for stills, video, sound and optional breakdowns. Return the requested work with a brief account of generated assets, external finishing, checks performed and remaining visible issues. Label studies and previews accurately.

For a controlled comparison of agents, use the [shared briefs and evaluation procedure](references/trial.md).
