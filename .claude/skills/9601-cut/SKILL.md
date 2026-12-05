---
name: 9601-cut
description: Make, generate, edit or re-edit a video clip as an editable 9601 Cut project (video/projects/), so the user can change every word, graphic and cut themselves in video/editor/index.html. Use for any clip request (ทำคลิป, เจนคลิป, ตัดคลิป, ใส่ซับ, คลิปโปร, คลิปขายของ), and whenever the user wants to change a clip made before (แก้คลิปเก่า, เปลี่ยนคำ, เปลี่ยนราคา, ย้ายกราฟิก, ทำเวอร์ชันใหม่). Args: what to make or which clip to change.
---

# 9601 Cut: clips the user can keep editing

The user's goal: every clip Claude makes stays fully editable. Text, badges, buttons and stickers are separate layers, never burned into footage. Every clip lives in its own folder under `video/projects/`, so any later session can reopen it, change it and render a new version, and the user can open the same project in the 9601 Cut app.

Reply to the user in Thai. Keep explanations short.

## Tools

```bash
T=video/editor/tools/cut.cjs
node $T list                                   # every saved clip: name, length, first texts
node $T new <slug> --name "ชื่อ" --ratio 9:16   # new folder: project.cutproj.json, media/, renders/, NOTES.md
node $T check <project> [--fix]                # validate refs, overlaps, durations (--fix syncs durations)
node $T render <project> --frames 1,3,6 --note "สิ่งที่เปลี่ยน"   # renders/vN.mp4 + vN-frames.png, logs NOTES.md
node $T bundle <project>                       # renders/<name>-edit-kit.zip = app + project + media for the user
```
`<project>` can be any part of the folder name (e.g. `coffee`). Format reference: `video/editor/README.md`. Full worked example: `video/projects/2026-12-01-promo-coffee/`.

## Step 1: decide new or existing

- If the user names or describes an earlier clip ("คลิปกาแฟ", "อันเมื่อวาน", "เปลี่ยนราคาเป็น 30%"), run `list` and pick the match. If two could match, ask which one, naming both.
- If the user attached a `.cutproj.json` they edited in the app, it replaces `project.cutproj.json` in the matching folder. Read it first: their edits win over yours, and you change only what they ask for now. If no folder matches, create one with `new` and put their file and media there.
- Otherwise it is new: run `new <slug>`. Use a short English or Thai slug, and fill in `โจทย์` and footage sources in NOTES.md.

## Step 2: footage (media/)

Put every source file in `<project>/media/` and list it in `media[]`. Give `name` = the exact filename, `type`, and `duration` (`check --fix` fills durations).
- **User footage or AI-generated video:** copy it in as is. When you write a prompt for an AI video generator, ask for no text, captions or logos in the frame, and record the prompt in NOTES.md.
- **Backgrounds or motion you make yourself:** ffmpeg, or a HyperFrames render (the `hyperframes` skill) of the backgrounds only, with no words in them.
- **Logos and stickers:** transparent PNGs, placed as image clips on an upper `video` track.
- Files over about 90 MB must not be committed (GitHub limit). Leave them out of git, note that in NOTES.md, and tell the user to keep the original.

## Step 3: write project.cutproj.json

Rules that keep it editable:
- **Main track:** the first `video` track is magnetic. Clips play back to back, with `in`/`out` in seconds of the source file. Use `trans` on a clip to transition from the previous one.
- **Every word is a text clip:** title, subtitle, price, call to action. Use one clip per subtitle line.
- **Badges, buttons, panels, frames:** `"kind": "shape"` clips (rect with `radius`, or ellipse), with their text in a separate text clip on a higher track at the same `x`/`y`.
- **Motion:** use `anim`/`animOut` for entrances and exits. Use `keys` (keyframes, with `t` in seconds from the clip start) for moves, zooms, wiggles and Ken Burns. Never bake motion into footage when it is a graphic.
- **Overlaps:** clips on the same track must not overlap. Layers that show at the same time go on separate tracks. Tracks earlier in the array draw underneath.
- **Text size:** sizes are pixels at full resolution. For 1080×1920, titles are about 120–170 px, body 56–80 px, subtitles about 64 px with `strokeWidth` 8 or a dark `bg`.
- **Safe area:** keep `y` between about 0.12 and 0.88 so platform UI doesn't cover text.
- **Ids:** give clips readable ids (`title`, `price`, `cta`) so later edits are easy to find.
- **Music:** goes on an `audio` track with `volume` around 0.3–0.6 and a `fadeOut`.

Text presets the user also sees in the app: ซับขาวขอบดำ, ซับกล่องดำ, ป้ายเหลือง, หัวข้อใหญ่, นีออน, แดงขอบขาว, มินิมอล, ไฮไลต์ชมพู. Fonts: Kanit, Prompt, Sarabun, Mitr, Chakra Petch, IBM Plex Sans Thai.

## Step 4: check, render, look

1. Run `node $T check <project> --fix` until it prints ✓.
2. Run `node $T render <project> --frames <3–5 key moments> --note "<what this version changed>"`.
3. Read `renders/vN-frames.png`. Look for text that is cut off, overlapping or unreadable, wrong timing, and empty frames. Fix the JSON and render again. One fix round is usually enough.

## Step 5: deliver

- Send the user `renders/vN.mp4`.
- Run `bundle` and send the edit-kit zip, so the user can open the app with this clip already set up. For a small change to a clip they already have the kit for, sending only `project.cutproj.json` is enough.
- Tell the user in one or two lines what changed and that they can edit it in 9601 Cut. Mention the project name so they can ask for it again later.
- Commit the project folder (renders are git-ignored and can be rebuilt any time), then push to the session's branch.

## Editing an existing clip

Change only what was asked. Keep ids, styles and the user's own edits. Then render the next version: renders count up (v1, v2, …) and NOTES.md keeps the history, so "เอาแบบเวอร์ชันก่อน" means using git history of `project.cutproj.json` or the older render if it is still on disk.
