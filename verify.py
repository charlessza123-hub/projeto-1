"""Check all presentation timestamps, decoded frames, track matches and safe area."""

from fractions import Fraction
import json, subprocess as sp
import numpy as np
from PIL import Image
from timeline import ROOT, VERSIONS, read
import os

os.chdir(ROOT)


def cmd(*args):
    return sp.check_output(args, text=True)


def check(f):
    v, a = json.loads(cmd("ffprobe", "-v", "error", "-show_streams", "-of", "json", f))["streams"]
    assert (
        v["codec_name"],
        v["width"],
        v["height"],
        v["pix_fmt"],
        v["color_space"],
        v["sample_aspect_ratio"],
    ) == ("h264", 1080, 1920, "yuv420p", "bt709", "1:1")
    assert (v["r_frame_rate"], v["avg_frame_rate"], v["nb_frames"]) == ("30/1", "30/1", "780")
    assert (a["codec_name"], a["sample_rate"], a["channels"], a["channel_layout"]) == (
        "aac",
        "48000",
        2,
        "stereo",
    )
    assert all(float(i["duration"]) == 26 and float(i["start_time"]) == 0 for i in [v, a])
    frames = json.loads(
        cmd(
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_frames",
            "-show_entries",
            "frame=pts",
            "-of",
            "json",
            f,
        )
    )["frames"]
    pts = [int(frame["pts"]) * Fraction(v["time_base"]) for frame in frames]
    assert pts == [Fraction(i, 30) for i in range(780)]
    print(f, "780 CFR frames. Video and audio 26.0s")


def hashes(f, kind):
    stream = ["-map", "0:" + kind]
    if kind == "a":
        stream += ["-c", "copy"]
    raw = cmd("ffmpeg", "-v", "error", "-xerror", "-i", f, *stream, "-f", "framemd5", "-")
    return [line.split(",")[-1].strip() for line in raw.splitlines() if not line.startswith("#")]


def geometry():
    import render as r

    k = r.k

    # Replay all transformations on a Skia recording canvas. Capture ink bounds at draw time.
    class Canvas:
        def __init__(self, w, h):
            self.rec = k.PictureRecorder()
            self.c = self.rec.beginRecording(w, h)

        def getCanvas(self):
            return self

        def makeImageSnapshot(self):
            return self.rec.finishRecordingAsPicture()

        def __getattr__(self, key):
            return getattr(self.c, key)

        def drawString(self, text, x, y, font, paint):
            assert not r.clean
            box = k.Rect()
            font.measureText(text, bounds=box)
            box.offset(x, y)
            box = self.c.getTotalMatrix().mapRect(box)
            clip = self.c.getDeviceClipBounds()
            top = max(box.top(), clip.top())
            bottom = min(box.bottom(), clip.bottom())
            if bottom > top and paint.getAlpha() > 0:
                bounds.append((top, bottom, text))
                assert top >= 288 and bottom <= 1632, (n, top, bottom, text)

        def drawImageRect(self, src, *args):
            if src is r.LOGO:
                assert not r.clean
                dst = args[0]
                assert abs(dst.width() / dst.height() - src.width() / src.height()) < 0.00001
                assert 288 <= dst.top() < dst.bottom() <= 1632
                brand.append(n)

    bounds = []
    brand = []
    orig = k.Surface
    try:
        k.Surface = Canvas
        for n in range(780):
            r.scene(n, "final")
            r.scene(n, "clean")
        assert brand == list(range(720, 780))
    finally:
        k.Surface = orig
    print(
        "Text y range",
        min(t[0] for t in bounds),
        max(t[1] for t in bounds),
        "logo frames",
        len(brand),
    )
    logo = Image.open("edit/End_lockup.png")
    assert np.array_equal(
        np.array(logo.convert("RGBA")),
        r.scene(720, "brand").toarray(
            colorType=k.ColorType.kRGBA_8888_ColorType, alphaType=k.AlphaType.kUnpremul_AlphaType
        ),
    )
    print("Logo + URL bounds", logo.getbbox())


if __name__ == "__main__":
    for v in VERSIONS:
        read(v)
    geometry()
    files = ["entry_" + s + ".mp4" for s in ["final", "clean", "clean_branded"]]
    for f in files:
        check(f)
    audio = [hashes(f, "a") for f in files]
    assert audio[0] == audio[1] == audio[2]
    print("AAC payloads identical")
    full, clean, branded, plate = [hashes(f, "v") for f in files + ["edit/No_type.mp4"]]
    assert len(full) == len(clean) == len(branded) == 780
    assert clean == plate
    assert branded == clean[:720] + full[720:]
    print(
        "Clean matches the text-free plate. Branded matches Clean through frame 719 and Final for frames 720 to 779."
    )
