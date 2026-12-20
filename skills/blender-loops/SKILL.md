---
name: blender-loops
description: "Direct and build cinematic Blender animations from a brief, reference stills or an existing scene. Use for photoreal Blender shots, seamless 3D loops, matching generated key art in motion, fixing shots that feel synthetic, or cutting real Blender passes into a breakdown reel. For a standalone image request use generate-image."
---

# Blender loops

Keep the user's art direction and the parts they already like. If they ask for concepts, stop at concepts. If they ask for a film, work through the render, revision and playback checks. Record what tools actually ran.

## Find the shot

1. Describe one event in a sentence. Name what the viewer first believes, the physical action that reveals something new, and how that action gets back to the opening. If the event would disappear when the camera stops, give the subject a cause and a response of its own.
2. Turn it into a short beat sheet. Give each beat a frame, shot size, focal subject, screen position, motion, light change and sound cue. Put the reset on the sheet. For a non-looping shot use the requested ending. Preserve locked sections exactly.
3. Get visual evidence before building detail. Use the supplied art when it exists. Otherwise generate a high quality hero frame, inspect it, then use it as the identity reference for the opening, extreme angle or reset where the build could fail. Make only the views the shot needs. See [art direction and image tools](references/frames.md). Show real alternatives when choosing a direction together. If the user delegates the choice, select one and move forward.

## Build against the evidence

- Measure the frame. Measure the hero width and height as fractions of the picture in both the target and the first proof. Correct the largest framing error before shading. Record the silhouette, two or three landmark coordinates as fractions of frame width and height, horizon, key direction, shadow softness, brightest patch, scale cue and the material detail visible at the nearest approach. Resolve contradictions between generated views with a single plausible object and lens path.
- Block the complete move in Blender at low cost. Scrub the occlusions, check the silhouette against the target and verify foreground, subject and background separate in motion. Animate real geometry wherever contour, contact, parallax, reflection or shadow changes. Use projection only on surfaces and angles where it holds. Check the reverse side. For a hybrid shot, see [asset separation and projection](references/rebuild.md).
- Save a versioned scene. Render the hero, closest and most difficult frames early. Put each next to its own target with [the comparison tool](references/frames.md). Inspect the images at shot size and inspect a full resolution crop. Write down the largest visible mismatch and what in the scene caused it. Fix that first, rerender the same frame, then check its neighbors. Keep the better version. Repeat for the next visible failure.
- Inspect motion separately. Play a short wedge across the fastest part and a quiet part at delivery speed. Check speed, specular crawl, texture swim, denoising instability and focus. Ask where the defect is if useful. Preserve good camera motion when the problem is surface shimmer. See [physical detail and troubleshooting](references/build.md).

## Finish

Render the agreed frames at the target resolution. Estimate the cost from a representative frame, manage temporary storage and protect previous takes. Reopen the saved scene and verify packed or relative assets. For a loop, check one virtual frame beyond the cut in Blender, then decode and watch the exported boundary with sound. Follow [motion, audio and export](references/finish.md) for the exact frame convention, seam check and optional breakdown edit.

Deliver the playable film and editable scene when requested. State the actual duration, size, tools and verification, which elements used generated imagery, what was finished outside Blender and any visible limitations. Label proofs as proofs. Keep review labels out of final footage.

For a controlled model comparison, use [the shared brief and scoring procedure](references/trial.md).
