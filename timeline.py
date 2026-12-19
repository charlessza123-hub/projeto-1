"""Inspect the actual Premiere projects and resolve each edit back to its media."""

import gzip
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
TICKS = 8467200000
CUTS = [0, 64, 129, 244, 450, 656, 720, 780]
VERSIONS = ["Final", "Clean", "Clean branded"]


def read(version):
    root = ET.fromstring(gzip.open(ROOT / f"Human Loop - {version}.prproj").read())
    ids = {}
    for name in ["Object", "ObjectU"]:
        by = {e.get(name + "ID"): e for e in root if name + "ID" in e.attrib}
        assert len(by) == sum(name + "ID" in e.attrib for e in root)
        assert all(e.get(name + "Ref") in by for e in root.iter() if name + "Ref" in e.attrib)
        ids.update(by)
    assert int(root.findtext("VideoTrackGroup/TrackGroup/FrameRate")) == TICKS
    assert root.findtext("VideoTrackGroup/FrameRect") == "0,0,1080,1920"
    assert any(
        x.findtext("Name") == "Level" and float(x.findtext("CurrentValue", "0")) == 1
        for x in root.findall("AudioComponentParam")
    )

    def frame(e, name):
        n = int(e.findtext(name))
        assert n % TICKS == 0
        return n // TICKS

    def lookup(node):
        return ids[node.get("ObjectRef") or node.get("ObjectURef")]

    edits = []
    for group in ["Video", "Audio"]:
        for tr in root.findall(group + "ClipTrack"):
            layer = int(tr.findtext("ClipTrack/Track/Index")) + 2 if group == "Video" else 1
            for ref in tr.findall(".//TrackItem"):
                part = lookup(ref).find("ClipTrackItem")
                start, end = [frame(part.find("TrackItem"), k) for k in ["Start", "End"]]
                clip = lookup(lookup(part.find("SubClip")).find("Clip")).find("Clip")
                media = lookup(lookup(clip.find("Source")).find("MediaSource/Media"))
                path = ROOT / media.findtext("RelativePath")
                assert path.is_file() and path.stat().st_size > 0 and path.parent == ROOT / "edit"
                assert frame(clip, "InPoint") == (0 if path.suffix == ".png" else start)
                assert frame(clip, "OutPoint") - frame(clip, "InPoint") == end - start
                if path.suffix == ".mov":
                    vs = lookup(media.find("VideoStream"))
                    assert (
                        vs.findtext("AlphaType") == "1" and vs.findtext("CodecType") == "1919706400"
                    )
                edits.append((layer, path, start, end))
    expected = {1: ("Play_Techno_26s.wav", [0, 780]), 2: ("No_type.mp4", CUTS)}
    if version == "Final":
        expected.update(
            {
                3: ("Conversation.mp4", CUTS),
                4: ("Headlines.mov", CUTS[:-1]),
                5: ("End_lockup.png", CUTS[-2:]),
            }
        )
    if version == "Clean branded":
        expected.update({3: ("Conversation.mp4", CUTS[-2:]), 4: ("End_lockup.png", CUTS[-2:])})
    assert sorted(edits) == sorted(
        (i, ROOT / "edit" / f, a, b)
        for i, (f, cuts) in expected.items()
        for a, b in zip(cuts, cuts[1:])
    ), edits
    print(version, len(edits), "edits validated,", len({p for _, p, *_ in edits}), "linked files")
    return edits


if __name__ == "__main__":
    for v in VERSIONS:
        read(v)
