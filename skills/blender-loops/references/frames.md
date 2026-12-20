# Directing the reference frames

Write the story as a chain of physical changes before asking for images. For example, a drop hanging on a glass feeder reflects a tiny brass eye. The lens pulls back as the bird drinks. A gear winds, the wings catch air, the bird shifts aside and a fresh bead fills the frame. The handoff between beads gives the cut a reason.

## Get the frames

When Codex provides image generation, use its native image tool. In Claude Code or another agent, use the companion `generate-image` in this plugin. Locate its installed directory, usually the sibling of this skill. Read its SKILL.md. Set IMG to that directory. Work in the film's asset folder. Verify each source or generated image visually before using it.

```sh
python3 "$IMG/scripts/doctor.py"
uv run "$IMG/scripts/generate.py" "$HERO" --backend codex --size 1920x1080 --out hero.png --json
uv run "$IMG/scripts/generate.py" "$CLOSE" --backend codex --ref hero.png --size 1920x1080 --out close.png --json
```

Use the requested aspect and the paths returned in JSON. The first job is a new image. For the next, describe exactly what changes, such as moving to an oblique macro angle, and what must stay fixed. Check that the silhouette, wear marks and light are compatible. Use an approved frame as the source of truth when another view invents features. Keep the prompt and the chosen output. Individual skill installs may omit the sibling. If the Codex path is unavailable, use supplied assets or flag the missing dependency and continue with a labeled blockout when useful. Do not switch to paid image providers or large local downloads without permission.

A useful prompt has a camera position, one physical event suspended at a precise instant, an identifiable object, a scale cue, one motivated light and consequences for nearby materials. For instance, try the following if it fits the brief.

> A frame from a live-action macro shoot at a greenhouse feeder. At left a chipped glass capillary holds a single scarlet bead. At right a clockwork hummingbird has just touched it. The bead stretches from the rolled glass lip to the ivory tip of its bill. A tiny red reflection on the bill and an inverted window in the liquid. Scratches cut across the tarnished brass brow. Overcast skylight from upper left, deep wet green foliage several metres behind. Side view, feeder tip and eye in the focal plane. No lettering.

The reference describes light and shape. If a surface needs a texture, request the material separately under flat diffuse light with no perspective or baked shadows. Keep roughness, normals and displacement in data color space. Use generated skies on distant geometry where appropriate. Never paint moving highlights into the base color.

## Render a set of anchors

Set LOOP to this skill's directory. From a saved scene, run the following with the frame numbers of your beats. Choose a new output folder. Use a real object name for the optional track. The percentage and sample overrides are useful for blocking. Remove them for an approval render.

```sh
blender -b --disable-autoexec shot.blend --python-exit-code 1 -P "$LOOP/scripts/render_proofs.py" -- --out proof --frames 1 72 144 145 --percent 50 --samples 4 --track "Feeder tip"
```

This example tests a 144-frame loop. The extra proof is the virtual return. Read `proofs.json` for the camera transform, lens and projected object origin. An empty attached to a contact point can make a more useful landmark than a mesh origin. Coordinates refer to the full camera frame before compositor or crop transforms. An object can be behind the lens or outside the frame. Compare the rendered shape too. The script mutes file output nodes for the proof run, leaves the saved scene alone and expects a camera-based shot.

## Correct the framing before polishing

With a mesh as the track, read `track.mesh_box` for the projected left, top, width and height in frame fractions. These are the evaluated vertices of that object alone, before cropping or occlusion. Children and separate instances are excluded. Empty meshes and meshes crossing the near plane return null. Use a visible part whose edges you can identify in the reference.

For example, a brass wheel in a concept spans 46% of the picture height. If the first render shows 18%, the wheel needs about 2.6 times the projected height. Compare its center and width too. If the horizon is already right, test a dolly along the viewing direction and correct the aim. If the wheel looks round where it should read as an ellipse, adjust the relative viewing angle. Changing the focal length affects every object and can lose the environment. Render and measure again before working on the patina. Use this ratio to guide the next test. Keep the physical dimensions of the instrument fixed.

After matching the hero, check the adjacent action and return. A correction that works at one instant can send the bottom of the instrument out of frame as the camera moves. Keep a before and after pair with a short note on any remaining mismatch.

## Compare

The optional crop is a common rectangle in normalized x, y, width, height from the top left. Use matching aspect ratios. Read the sheet and the original crops, including where the two views disagree. The tool lays out evidence for human or model inspection. It gives no realism score.

```sh
uv run "$LOOP/scripts/proof_sheet.py" --pair contact ref/contact.png proof/frame_0072.png --pair wide ref/wide.png proof/frame_0144.png --crop 0.33,0.30,0.32,0.32 --out comparison.png
```

If the highlights align but the shape feels toy-sized, compare the lens height, depth of field, object thickness, rate of motion and scale cues. If the macro is right and the wide is weak, the missing evidence may be in the environment or cast light. Revisit the failed view before adding another shot.
