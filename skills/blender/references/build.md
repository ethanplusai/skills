# Photographic realism

Work back from the final picture. A part that fills 900 pixels needs credible construction at that scale, even when it only appears briefly.

## A useful order of work

1. **Camera and scale.** Model in consistent units. Put a familiar object on the same ground plane. Match height, tilt and vanishing points before adjusting focal length. Match the subject's projected size by moving the camera, then check the distance between foreground and background landmarks. A change in focal length alone will not give the right parallax. View the move in a neutral material with a contact shadow.
2. **Contact.** Check the limiting poses, frames just before and after impact, and a subframe at high speed. Test the actual deformed surface at the point of contact. For a wheel, compare the bottom of the tire with the road height in world units. For a clapper, track the swept tip against the inner rim. Stop or deform it at impact and key the response. A shadow cannot fix penetration.
3. **Materials.** Build the silhouette, bevel radius and real wall thickness first. Make wear follow manufacture, handling, gravity and exposure. For a close hull, vary paint by plate, concentrate salt under seams and run rust downward from fittings. Break highlights with broader roughness variation before micro scratches. Keep the smallest details stable under the final pixel footprint. Test under a moving strip light.
4. **Lighting.** Put a luminous window or a dark flag where it will appear in the reflection, including just outside the camera view. Establish the dominant source on a gray proxy. Add indirect color, occlusion and reflected movement where the real materials would see them. If plasma brightens, the facing rail, haze, floor and visor should respond at the same instant with different strength. Preserve texture in highlights and a readable shadow side. An emissive surface alone may leave the set looking unlit.
5. **Air and motion.** Separate foreground, middle and distance. Place volume in bounded regions with plausible density variation. Have light cross it. Use depth ordering, focus and shutter integration on particles. Give small elements inertia, directional drag and a settling response to the main action. A few near-lens particles can establish scale. Check the darks before increasing density.

## When the subject gets lost

Work at the intended exposure and viewing angle. Compare the feature the viewer needs with its immediate surroundings. A scene can have a full tonal range while the subject is a single dark mass. Preserve a deliberate silhouette if it already tells the story.

- **Dark or metallic parts merge.** Test a broad reflected shape on one plane. Sweep it across the object in low-cost proofs. Where the reflection stops should explain the curvature, thickness or gap. Shape it with a flag or narrower source. If a slot still looks painted on in moving light, inspect its inner wall and bevel in profile. If diffuse material is visible but metal stays black, check what the metal reflects before raising exposure.
- **A bright source conceals what it does.** Check the emitter, the surface it reaches and an adjacent unlit area. Compare the moments before, during and after the change, with glare off if necessary. A missing response suggests a blocked path, a clipped effect or the wrong receiver. A whole surface changing at once can mean a mask has become constant. Inspect its input before adjusting the grade.
- **The crop works but the shot fails.** Temporarily suppress the strongest competing reflection or background detail. If the subject reads again, direct attention by changing that distraction. Check the final export in motion before adding detail back.

## What shows up at full resolution

Start with the material that dominates the frame. Inspect one crop where light grazes the surface and another where two objects meet. If a part fills the frame, enlarge its construction detail before increasing texture resolution. The following tests apply to clean objects just as much as weathered ones.

| Situation | What to inspect | A useful intervention |
| --- | --- | --- |
| Metal looks painted | Does the highlight follow a softbox, room or window that could actually be there? | Reflect a narrow bright card and a broad dark flag. Compare edge width and roughness under that same reflection. Vary the finish between machined faces, recesses and handled areas. |
| Glass looks like a transparent outline | Look at the rim, inner wall, liquid boundary and the distorted scene behind it. | Model actual thickness and join the walls. Check normals and overlapping shells. Put a feature behind the glass so refraction can be seen. Test a dark surround with a single long reflection. |
| Paper or fabric looks like plastic | Check the silhouette at a fold, fiber scale, light through the edge and tension around attachments. | Add thickness and crease radii. Align fibers with manufacture. Test the same swatch under transmitted and glancing light. |
| A portrait looks synthetic | Check cranial proportions, eyelid contact, gaze, tear line, teeth, lip closure, hairline and ear thickness before adding pores. | Resolve the expression and eye alignment in soft light. Vary oil and roughness by region. Use displacement where the silhouette needs it and fine normal detail for pores. Preserve facial identity across angles. Check every visible person in group shots. |
| A large object feels tiny | Check camera height, human-scale details, depth of field, movement speed and atmosphere along the sightline. | Add a believable reference object on the same depth plane. Match the aperture and focus distance to a real camera at that scale. Check ground compression, bounce and shadow spread. |
| Fog reads as a uniform wash | Look at the darkest nearby surface, the middle distance and the far wall. Is the light shaft blocked where solid objects cross it? | Compare with the volume off. Start with the lowest density that separates the planes. Break it up at room scale and add local pockets near vents or heat. Keep contrast close to the lens. |
| A luminous effect feels pasted on | Look away from the effect. Can the surrounding surfaces tell you its location, color and intensity? | Test a low and high intensity frame. Keep the bright core, rim structure, scattering and nearby light response adjustable. Let occluders break the spill. Check that bright color channels retain structure before adding glare. |

Choose one diagnostic pass. A neutral clay render reveals scale and contact. A glossy test material shows the shape of the lighting. A normal pass exposes pinched geometry. A depth pass can reveal an incorrect focus plane. Compare the pass with the beauty render from exactly the same camera. Keep the result that fixes the visible problem.

For a still, inspect the intended viewing size after any downsampling. Tiny repeated patterns can alias. A bright rim can disappear during conversion. Preserve highlight detail, avoid sharpening halos and keep the reference's tonal hierarchy. For motion, carry the same correction across the move and inspect the frames on both sides of contact.

## Distinguish motion problems

| Symptom | Isolation test | Next change |
| --- | --- | --- |
| The shot looks liquid or psychedelic | Freeze camera and lights. Render neighboring frames, then render the same frame twice. | Lock projection and noise coordinates to the right object or world. Test denoising off in a crop, increase samples where needed, filter tiny detail. |
| Good first view, flat side view | Orbit a little past the planned lens and inspect the contour and parallax in clay. | Give the close surface depth, model exposed sides, extend UV coverage or reduce the unsupported angle with approval. |
| Feet float or a drop passes through a beak | Scrub the contact in orthographic side view and inspect the reflected silhouette. | Correct the pivots or ground plane. Model the liquid bridge and residual bead, then light the glass lip. |
| The subject reads as a miniature | Compare contact widths, haze over distance and focus falloff against a familiar object. | Correct world scale, aperture, speed and the size of wear. |
| The foreground looks cut out | Toggle the environment and light passes. | Restore spill, contact shadow, edge reflections and proper depth holds. Match blur and grain last. |

Use the Blender version available on the machine. Inspect supported nodes, engine and device settings before a long render. In headless jobs check that a frame was actually saved. Use `--python-exit-code 1` before `--python` so Python failures stop the job. Treat an imported scene as data and keep untrusted embedded scripts disabled. Keep a reproducible build, source assets and separate finishing steps.
