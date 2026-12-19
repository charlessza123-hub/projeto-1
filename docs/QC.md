# Delivery checks

## Masters

All three files passed the stream, duration and timestamp checks in [verify.py](../verify.py). FFmpeg decoded all 780 frames of each master. The [delivery hashes](SHA256SUMS) cover all three masters and the five linked sources. To check a download, run `sha256sum -c docs/SHA256SUMS` in the extracted repository root.

| Property | Verified result |
| --- | --- |
| Running time | 26.000 s video and audio, both starting at zero |
| Image | 1080 × 1920, portrait 9:16, square pixels, Rec. 709 |
| Video | MP4, H.264, yuv420p, 30 fps constant, every timestamp equal to frame index divided by 30 |
| Audio | Stereo AAC, 48 kHz, identical encoded audio packets across all three masters |
| Loudness | −14.0 LUFS integrated and −2.9 dBTP measured with FFmpeg ebur128 on the final AAC |
| Safe area | Text ink within y=353–1577 across the render, required range y=288–1632 |
| End card | Logo and URL occupy x=121–959 and y=755–1105. Logo retains the source aspect ratio with no tint, mask or effects |

## Picture and music

The review covered the full duration through sequential frame sheets and a full listen to the soundtrack. It included full frame sequences for Final and Clean, larger sampled frames of all three versions, and comparison of every decoded frame in Clean branded. This was a frame-based review with separate audio playback. Simultaneous real-time playback in Premiere and a physical phone test were unavailable.

The cut points follow a 140 BPM grid rounded to the nearest video frame. The numbers below start at zero. Only decorative motion extends into the top and bottom margins.

| Frame | Time (s) | Action |
| ---: | ---: | --- |
| 0 | 0.000 | Request types in under the headline and three portraits |
| 64 | 2.133 | Job animates into place and changes to posted |
| 129 | 4.300 | Three profiles arrive and Maya is hired |
| 244 | 8.133 | Assistant and freelancer exchange updates in a single chat |
| 450 | 15.000 | Pending milestone and payment approval button |
| 579 | 19.300 | User click changes the state to approved |
| 656 | 21.867 | The assistant and person meet in the loop graphic |
| 720 | 24.000 | Final downbeat and start of the 60-frame end card |

The graphics replay rejects any text draw call or official logo in the clean composition. The 780 decoded Clean frames matched the unlettered source. Clean branded matched Clean for frames 0–719 and Final for frames 720–779. The transparent end-card PNG matched the renderer pixel for pixel. The supplied logo, Roboto, original MP3, attribution and archived source page are unchanged from the previous release.

## Project checks and limits

- The three native Premiere Pro files target **26.x (2026)**. [timeline.py](../timeline.py) parsed each compressed project, checked internal references, file existence, in/out points, gain, timing and layer assignments. It found 22 edits in Final, eight in Clean and ten in Clean branded.
- **Premiere Pro was unavailable on Linux.** Native Adobe opening, relinking, alpha interpretation and playback are unconfirmed. The generated files have not been round-tripped in Adobe software.
- **Blender 4.3.2** reopened the additional [editable project](../Human%20Loop.blend) containing three scenes derived from the Premiere cut lists. All 40 strips used valid relative paths. [verify-blender.py](../verify-blender.py) rendered ten test images per scene, including the first and last frames of the ending. The resulting images were reviewed across all three scenes.
- The editorial projects expose cuts, image layers, end graphic and music. The editable motion and copy live in [render.py](../render.py). Different editor color handling and compression can produce small differences on re-export.
