# Close the cycle

For N frames at rate r, time runs from 0 up to but excluding N/r. In Blender set the range to 1 through N and evaluate phase as `(frame - 1) / N`. A 12 s loop at 24 fps has 288 delivered frames. Use 289 to test the return, then leave it out of the movie.

- A rotating part can make an integer number of turns at linear angular speed. For a curved path, use periodic coordinates or match both tangents and speed at the cut. Evaluate before the start and after the end for shutter samples. If using keyframes, extend their interpolation beyond the range. Do not put a zero-speed hold at each end unless the action calls for it.
- Compare frame 1 with N+1 for camera transform, focus, exposure, lights, objects, materials, shadows and particle state. Check the change across N to 1 against the adjacent changes, including direction. Simulations need preroll and a matching cycle, or a visually motivated reset. A sheet blowing across a lens can hide a traveling ship returning to its start. The sheet, light and lens motion still have to match.
- Place room tone, physical cues and any score on the same timebase. Anchor the sound to contact, motion or a light event. Give contrasting spaces different acoustics. Wrap reverb tails across the boundary. Trim to the nearest whole sample count for the exact video duration. Then check the decoded mix for a click or padding. Repeating a whole number of musical bars helps when the music is rhythmic.
- Preserve a high quality master. Match the color transform used for approval, signal the encoded color space correctly and check decoded frames against proofs. Test start, end, a fast action and a shadow-heavy frame.

Run the checker from this skill's directory with the actual delivery values. It needs Python 3, ffmpeg and ffprobe.

```sh
python3 scripts/check_loop.py film.mp4 --frames 288 --fps 24 --size 1920x1080
```

Read errors and warnings. Check the presence of sound when promised. A large seam relative to neighboring motion can point to a jump. An unusually small one can indicate a duplicated first frame. Still passages, hard impacts and quiet audio can make ratios misleading. Review two or three continuous passes in a player, including one muted. Watch a fixed detail at the cut. Report what you could actually inspect. Neither a low score nor a matching transform proves realism.

## When a breakdown is requested

Plan a timecoded edit with each source, exact frame, in point, length and cue. Make the audience care about the finished image first. Match the camera and pose into a real Blender viewport or pass. Reveal the useful craft, such as bare contours, bevels, material separation, local light, volume, then the finished shot. Let individual changes read. Vary the reveal with the problem the shot solved. Leave enough time to see the result in motion.

Use actual captures or matching rendered passes. Show relevant projection maps and external compositing and identify reconstructed breakdowns in the handoff. Do not present staged UI as a recording of a live session. Use the user's title and music preferences. If the reel loops, divide one source clip across the head and tail on consecutive frames and verify that boundary too.
