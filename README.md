# The Human Loop

**Freelancer MCP Connector** · 26 seconds · 9:16 · 1080 × 1920 · 30 fps

A checkout bug becomes a job on Freelancer.com. In one chat, the assistant finds Maya and tracks her fix. The payment stays pending until the user clicks **Approve payment**.

![Seven frames from the final ad showing the request, job posting, matches, chat, payment approval, loop and end card](docs/frames.jpg)

## Downloads

| File | On screen |
| --- | --- |
| [entry_final.mp4](entry_final.mp4?raw=1) | English headlines, chat, status updates, approval and the official end card |
| [entry_clean.mp4](entry_clean.mp4?raw=1) | Icon-only animation with a check mark at the end. No text or logo throughout |
| [entry_clean_branded.mp4](entry_clean_branded.mp4?raw=1) | Same clean animation for 24 seconds, then the official logo and freelancer.com for two seconds |
| [Play_Techno_26s.wav](edit/Play_Techno_26s.wav?raw=1) | Separate stereo music edit for all three versions |

The two files with “preview” in their names are small review copies. Deliver the full-resolution MP4s above. See [technical checks](docs/QC.md) and [music credits and license evidence](audio/EDIT.md).

## Open the edit

[Download the entire project](https://github.com/charlessza123-hub/projeto-1/archive/refs/heads/main.zip) and extract it before opening. Keep the project files together with the **edit** subfolder. All linked paths are relative to the repository root.

- **Adobe Premiere Pro 26.x (2026) target** — open `Human Loop - Final.prproj`, `Human Loop - Clean.prproj` or `Human Loop - Clean branded.prproj`. Each project contains one cut. If Premiere asks to locate a file, choose its namesake under `edit/` and enable automatic relinking of the others. The XML, media paths, edit points and object references passed automated checks. Opening the projects inside Premiere remains unverified because the application was unavailable on the Linux workstation.
- **Blender 4.3.2** — open `Human Loop.blend` in the Video Editing workspace. Select **Final**, **Clean** or **Clean branded** from the scene menu. The first frame is 1. All three scenes were reopened and rendered at ten checkpoints each. All 40 strips resolved to their media.

The final timeline has four picture layers and a separate score. Each scene is cut independently. The lower clean layer lets you remove the UI copy by hiding the chat and headline layers together.

| Layer, bottom to top | Media in edit/ | Editing use |
| --- | --- | --- |
| Clean | No_type.mp4 | Recentered icon-only animation and unbranded ending |
| Chat | Conversation.mp4 | English chat and UI with a clear area for headlines. The last two seconds provide the white end-card background |
| Titles | Headlines.mov | 24 seconds of animated headlines and product name, QuickTime Animation with straight alpha |
| Brand | End_lockup.png | Transparent logo and URL overlay, frames 720–779 |
| Score | Play_Techno_26s.wav | Music, starting at zero |

You can retime, trim, mute or replace clips in the editor. The motion graphics are rendered layers. To change individual words, shapes or animation curves, edit [render.py](render.py) and regenerate the layers. Premiere text controls do not expose the individual words. The approved MP4s come directly from the graphics renderer to avoid recompressing the project media.

## Rebuild

Work in a copy if you have made changes to the media or timelines. The commands below overwrite the corresponding generated files. Use Python 3.12 and FFmpeg with libx264, AAC, qtrle and ffprobe. The build used Python 3.12.14, FFmpeg 7.1.5, Node.js 24 and Blender 4.3.2.

```sh
python -m pip install -r requirements.txt
python render.py
```

The renderer reads the bundled Roboto file directly. The functions `hero`, `posted`, `find`, `chat`, `pay`, `bridge` and `brand` control the seven scenes. The `scene` function selects the headlines and clean layouts. Run `python score.py` to rebuild only the music. Changing scene lengths also requires updating the frame lists in `timeline.py` and `build-premiere.mjs`.

To regenerate the three Premiere projects and the Blender edit from their cut lists, run the following from the repository root. Node and Blender are only needed for rebuilding or testing these timelines.

```sh
npm ci --ignore-scripts --legacy-peer-deps
node build-premiere.mjs
python timeline.py
blender -b --factory-startup --python-exit-code 1 -P build-blender.py
blender -b "Human Loop.blend" --python-exit-code 1 -P verify-blender.py -- exports/checks
python verify.py
```

## Assets and credits

- The [official Freelancer PNG](media-kit/FLN%20LOGO%20-%20WEB/FLN_LOGO_WEB.png) is scaled proportionally with its original colors and no applied effects.
- [Roboto](fonts/Roboto.ttf) and its [SIL Open Font License](fonts/OFL.txt) are included. The primary colors are Obsidian #0E1724, Ocean #29B2FE and Tangerine #F57207.
- The [portraits](assets/cast.png) are AI-generated fictional people. All names, messages and the $150 payment illustrate the workflow. The generic chat was designed for this spot.
- The music is **Play Techno** by **Play House**. See the [cue sheet](audio/EDIT.md) for the source offset, CC0 1.0 notice and original supporting files.
- The [previous version](https://github.com/charlessza123-hub/projeto-1/tree/f7b9c975754163743a2be0cf3f2795a8a1ca8ad4) remains in Git history.
