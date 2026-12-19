"""Read the three Premiere edit lists and build linked Blender 4.3 VSE scenes."""

import bpy, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import ROOT, CUTS, VERSIONS, read

bpy.ops.wm.read_homefile(app_template="Video_Editing", use_factory_startup=True)
bpy.context.preferences.filepaths.save_version = 0
labels = ["Request", "Post job", "Hire", "Progress", "Approval", "Loop", "End card"]
layers = {
    "No_type": "Clean",
    "Conversation": "Chat",
    "Headlines": "Titles",
    "End_lockup": "Brand",
    "Play_Techno_26s": "Score",
}


def setup(version, s):
    s.name = version
    s.frame_start = 1
    s.frame_end = 780
    s.render.resolution_percentage = 100
    s.render.resolution_x = 1080
    s.render.resolution_y = 1920
    s.render.fps = 30
    s.render.fps_base = 1
    s.render.use_sequencer = True
    s.view_settings.view_transform = "Standard"
    s.sequencer_colorspace_settings.name = "sRGB"
    s.render.image_settings.file_format = "FFMPEG"
    s.render.ffmpeg.format = "MPEG4"
    s.render.ffmpeg.codec = "H264"
    s.render.ffmpeg.audio_codec = "AAC"
    s.render.ffmpeg.audio_bitrate = 320
    s.render.ffmpeg.audio_mixrate = 48000
    s.render.ffmpeg.audio_channels = "STEREO"
    s.render.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
    s.render.filepath = "//exports/" + version
    ed = s.sequence_editor_create()
    for layer, file, a, b in read(version):
        name = layers[file.stem]
        ed.channels[layer].name = name
        title = name + "  /  " + labels[CUTS.index(a)]
        if file.suffix == ".wav":
            strip = ed.sequences.new_sound("Play Techno  /  Play House", str(file), layer, 1)
            strip.show_waveform = True
        elif file.suffix == ".png":
            strip = ed.sequences.new_image(title, str(file), layer, a + 1)
            strip.frame_final_duration = b - a
            strip.blend_type = "ALPHA_OVER"
        else:
            strip = ed.sequences.new_movie(title, str(file), layer, 1)
            strip.frame_offset_start = a
            strip.frame_offset_end = strip.frame_duration - b
            strip.blend_type = "ALPHA_OVER" if file.suffix == ".mov" else "REPLACE"
        if file.suffix in [".mov", ".png"] and hasattr(strip, "alpha_mode"):
            strip.alpha_mode = "STRAIGHT"
        strip.color_tag = "COLOR_0" + str([0, 4, 8, 5, 3, 2][layer])
        strip.select = False
        assert strip.frame_final_start == a + 1 and strip.frame_final_end == b + 1, (
            file,
            a,
            b,
            strip.frame_final_start,
            strip.frame_final_end,
        )
    for f, label in zip(CUTS, labels):
        s.timeline_markers.new(label, frame=f + 1)
    s.timeline_markers.new("Click", frame=580)
    s.frame_set(38)
    s.use_fake_user = True


first = bpy.context.scene
for i, v in enumerate(VERSIONS):
    setup(v, bpy.data.scenes.new(v) if i else first)
bpy.context.window.scene = first
path = str(ROOT / "Human Loop.blend")
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
