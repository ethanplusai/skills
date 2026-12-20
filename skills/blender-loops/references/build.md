# What survives a moving camera

Work backwards from the most revealing frame. A prop that fills 900 pixels on one beat is a hero asset even if it is usually in the distance.

## A useful order of work

1. **Camera and scale.** Model in consistent units. Put a familiar object on the same ground plane. Match height, tilt and vanishing points before adjusting focal length. Match the subject's projected size by moving the camera, then check the distance between foreground and background landmarks. A change in focal length alone will not give the right parallax. View the move in a neutral material with a contact shadow.
2. **Contact.** Check the limiting poses, frames just before and after impact, and a subframe at high speed. Test the actual deformed surface at the point of contact. For a wheel, compare the bottom of the tire with the road height in world units. For a clapper, track the swept tip against the inner rim. Stop or deform it at impact and key the response. A shadow cannot fix penetration.
3. **Materials.** Build the silhouette, bevel radius and real wall thickness first. Make wear follow manufacture, handling, gravity and exposure. For a close hull, vary paint by plate, concentrate salt under seams and run rust downward from fittings. Break highlights with broader roughness variation before micro scratches. Keep the smallest details stable under the final pixel footprint. Test under a moving strip light.
4. **Lighting.** Put something outside the reflection ray, such as a luminous window and dark flags. Establish the dominant source on a gray proxy. Add indirect color, occlusion and reflected movement where the real materials would see them. If plasma brightens, the facing rail, haze, floor and visor should respond at the same instant with different strength. Preserve texture in highlights and a readable shadow side. An emissive surface alone may leave the set looking unlit.
5. **Air and motion.** Separate foreground, middle and distance. Place volume in bounded regions with plausible density variation. Have light cross it. Use depth ordering, focus and shutter integration on particles. Give small elements inertia, directional drag and a settling response to the main action. A few near-lens particles can establish scale. Check the darks before increasing density.

## Distinguish motion problems

| Symptom | Isolation test | Next change |
| --- | --- | --- |
| The shot looks liquid or psychedelic | Freeze camera and lights. Render neighboring frames, then render the same frame twice. | Lock projection and noise coordinates to the right object or world. Test denoising off in a crop, increase samples where needed, filter tiny detail. |
| Good first view, flat side view | Orbit a little past the planned lens and inspect the contour and parallax in clay. | Give the close surface depth, model exposed sides, extend UV coverage or reduce the unsupported angle with approval. |
| Feet float or a drop passes through a beak | Scrub the contact in orthographic side view and inspect the reflected silhouette. | Correct the pivots or ground plane. Model the liquid bridge and residual bead, then light the glass lip. |
| The subject reads as a miniature | Compare contact widths, haze over distance and focus falloff against a familiar object. | Correct world scale, aperture, speed and the size of wear. |
| The foreground looks cut out | Toggle the environment and light passes. | Restore spill, contact shadow, edge reflections and proper depth holds. Match blur and grain last. |

Use the Blender version available on the machine. Inspect supported nodes, engine and device settings before a long render. In headless jobs check that a frame was actually saved. Use `--python-exit-code 1` before `--python` so Python failures stop the job. Treat an imported scene as data and keep untrusted embedded scripts disabled. Keep a reproducible build, source assets and separate finishing steps.
