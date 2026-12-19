"""Play Techno by Play House • see audio/ATTRIBUTION.md and archived HTML."""

import numpy as np
from scipy.signal import fftconvolve
import subprocess, wave
from pathlib import Path

root = Path(__file__).resolve().parent
fs = 48000


def at(s):
    return round(s * fs)


def master():
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(root / "audio/play-techno-original.mp3"),
            "-ss",
            "159.84",
            "-t",
            "26",
            "-ar",
            str(fs),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)
    t = np.arange(len(x)) / fs
    # Stop on the brand downbeat. Stereo diffusion carries the final hit to silence.
    dry = (
        x
        * np.clip(t / 0.009, 0, 1)[:, None]
        * (0.5 + 0.5 * np.cos(np.pi * np.clip((t - 24.24) / 0.18, 0, 1)))[:, None]
    )
    rng = np.random.default_rng(121)
    for c in range(2):
        seed = dry[at(24) : at(24.45), c]
        ir = rng.normal(0, 1, at(2)) * np.exp(-t[: at(2)] * 3.4)
        ir = np.convolve(ir, [0.25, 0.5, 0.25], "same")
        ir /= np.linalg.norm(ir)
        tail = fftconvolve(seed, ir)
        dry[at(24.04) :, c] += 0.57 * tail[: len(dry) - at(24.04)]
    dry *= np.clip((26 - t) / 0.32, 0, 1)[:, None] * 10 ** (-7 / 20)
    assert np.max(abs(dry)) < 1
    (root / "edit").mkdir(exist_ok=True)
    with wave.open(str(root / "edit/Play_Techno_26s.wav"), "wb") as w:
        w.setparams((2, 2, fs, 0, "NONE", "NONE"))
        w.writeframes(np.rint(dry * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    master()
