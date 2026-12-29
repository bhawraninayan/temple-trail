# 3D test (29 Dec 2026): Modhera reel rebuilt with 3D tools
- depth3d.py: real Wikimedia photo + Depth Anything V2 Small depth map -> Blender mesh -> moving camera (true parallax). TEAR=1.25 tears the mesh at depth jumps and adds a backdrop (stops the temple edge smearing into the sky); ANG zooms in. About 1.7 s per frame on CPU.
- scene.py: Blender cutaway explainer (east-facing temple, Poly Haven sandstone textures + bloem_field_sunrise HDRI, sun ray through the door on the equinox). About 13 s per frame at 540x960, rendered at 15 fps.
- Hunyuan3D: the free HF Space is blocked for anonymous users (ZeroGPU quota) and the model runs out of memory on this 7 GB CPU machine (hy_cpu.py). MapAnything is heavier, so not tried. UniRig rigs characters, not useful for temples. Blender MCP = Claude driving Blender; here Blender is scripted directly with bpy, same result.
- Result: tests/036-modhera-3d-test.mp4 (same audio and captions as reels/036-modhera.mp4).
