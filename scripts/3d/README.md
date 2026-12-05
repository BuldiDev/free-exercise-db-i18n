# 3D body tools (work in progress)

Experiments for animated exercise renders and a web viewer.

- `zones.py` loads the base body (Quaternius Universal Base Characters, Superhero Male, CC0), strips hair, eyes and textures, paints it white and lights the chosen muscle groups. Run with Blender's Python (`pip install bpy`): `BASE_MODEL=path/to/Superhero_Male_FullBody.gltf python3 -I scripts/3d/zones.py "chest,biceps" out`.
- `muscle_sheets.py` renders every one of the 17 muscle groups on its own, front and back.
- `track.py` runs a pose detector on the two photos of each exercise and saves the 2D keypoints. It needs `ultralytics` and the `yolo11x-pose.pt` weights, which are AGPL-3.0 licensed. Only the extracted keypoints are kept in the repo, not the weights.

The base model is not stored here yet. Download it from https://quaternius.com/packs/universalbasecharacters.html (CC0).
