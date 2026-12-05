# 3D body tools (work in progress)

Experiments for animated exercise renders and a web viewer.

- `zones.py` loads the base body (Quaternius Universal Base Characters, Superhero Male, CC0), strips hair, eyes and textures, paints it white and lights the chosen muscle groups. Run with Blender's Python (`pip install bpy`): `BASE_MODEL=path/to/Superhero_Male_FullBody.gltf python3 -I scripts/3d/zones.py "chest,biceps" out`.
- `muscle_sheets.py` renders every one of the 17 muscle groups on its own, front and back.
- `track.py` runs a pose detector on the two photos of each exercise and saves the 2D keypoints. It needs `ultralytics` and the `yolo11x-pose.pt` weights, which are AGPL-3.0 licensed. Only the extracted keypoints are kept in the repo, not the weights.

`export_glb.py` writes `dist/models/body.glb` (white rigged body, muscle weights in `_MUSCLE0`..`_MUSCLE4`, order in `body.json`).

The source model is Superhero Male from Quaternius Universal Base Characters (CC0), https://quaternius.com/packs/universalbasecharacters.html. Only the exported body is stored here.
