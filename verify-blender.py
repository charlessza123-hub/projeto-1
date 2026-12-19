"""Open the .blend using Blender's command line before invoking this script."""

from pathlib import Path
import bpy, sys

root = Path(bpy.data.filepath).parent
sys.path.insert(0, str(root))
from timeline import VERSIONS, read

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve() if "--" in sys.argv else None
for v in VERSIONS:
    s = bpy.data.scenes[v]
    bpy.context.window.scene = s
    edits = []
    for strip in s.sequence_editor.sequences_all:
        if strip.type == "IMAGE":
            src = strip.directory + strip.elements[0].filename
        elif strip.type == "SOUND":
            src = strip.sound.filepath
        else:
            src = strip.filepath
        path = Path(bpy.path.abspath(src)).resolve()
        assert src.startswith("//") and path.is_file(), (src, path)
        edits.append((strip.channel, path, strip.frame_final_start - 1, strip.frame_final_end - 1))
    assert sorted(edits) == sorted(read(v))
    print("Reopened", v, len(edits), "linked strips")
    if out:
        out.mkdir(parents=True, exist_ok=True)
        s.render.resolution_percentage = 30
        s.render.image_settings.file_format = "PNG"
        for n in [37, 109, 175, 224, 422, 531, 613, 695, 720, 779]:
            s.frame_set(n + 1)
            s.render.filepath = str(out / (v.replace(" ", "_") + f"_{n:03d}.png"))
            bpy.ops.render.render(scene=s.name, write_still=True)
