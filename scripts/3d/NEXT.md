# Where things stand

Done
- 13 languages published (it es fr de pt zh ja ko ru hi ar id tr).
- White rigged body with 17 muscle zones: `dist/models/body.glb`, zone order in `body.json`.
- 2D pose tracking works on the exercise photos (`track.py`).

Next
1. Pose the rig from the two photos of an exercise (start with Barbell_Curl and Bodyweight_Squat), interpolate between them, bake a short loop.
2. Export the animation into the glb and build a three.js viewer page that reads primary and secondary muscles from the dataset and lights them (orange, secondary lighter).
3. Render WebP loops with the Workbench engine (EEVEE is far too slow without a GPU).
4. Pilot of about 20 simple exercises, then the rest.
5. Second review pass on zh ja ko ru hi ar id tr. Right-to-left handling for Arabic on the landing page.
6. Rename the project and detach from the fork, keeping credit to yuhonas and Ollie Jennings.
