# Agent playbook: topic → finished "In this town..." video

This file is for an AI agent (Antigravity, Claude Code or any other) working in this folder. It is the exact process
used to make `bounce/clips/shop_tomorrow` ("The Shop That Sells Tomorrow") from a one-paragraph topic: script, new
characters, a new set, new props, new lighting, camera, a new sound effect and a matched narrator voice.

**Read these first, in this order, before touching anything:**
1. `CLAUDE.md`: who the user is and the house rules.
2. `.claude/skills/make-town-video/SKILL.md`: the main workflow.
3. `.claude/skills/town-story-scripts/SKILL.md`: how to write the script.
4. `bounce/STORY_PIPELINE.md`: every staging rule, set, prop, verb and check tag (read all of it).
5. The docstring at the top of `bounce/tools/plan_story.py`: the plan.json format.
6. `examples/demo/plan.json` and `bounce/clips/shop_tomorrow/plan.json`: a small and a full worked example.

Always use the project's Python: `.venv/bin/python` (Linux/Mac) from the project folder. Every command below runs
from `~/roblox/town-story-engine`.

---

## The loop (what to do every time)

```
topic → script → user OK → cast → set/props/lighting (build what's missing) → plan.json → voice
      → check (fix until 0) → preview → LOOK at frames → fix → re-render changed segments → user OK → final
```

Never skip "LOOK at frames". `check` catches maybe 70 % of problems; the other 30 % (camera inside a bed, a prop
covering a face, a black first second) are only visible in the pictures.

---

## 1. Script (from a topic)

1. Turn the topic into a script with the `town-story-scripts` rules: starts "In this town,", first sentence
   ≤ 12 words with the rule, a twist at the end, last line calls back the start (never a moral).
2. Length: ~45 s for a first version = ~190 words (4.3 words/s). Count with `wc -w`, don't guess.
3. Every sentence must be something blocky characters can **show**. For each line, write down: place, objects,
   actions. Anything the engine doesn't have yet goes on a "to build" list (for the shop video: the shop, clocks,
   glowing tickets, flowers, money, a giant TV).
4. Sad topics stay kid-safe: show loss with objects (empty rocking chair, photo, flowers), never a body or a funeral.
5. **Don't put sound words in the narration.** A line like "Flash." should be a sound effect + white flash, not a
   spoken word (the user asked for this).
6. Save to `scripts/<slug>.md`, show the user the title + script text, and **wait for a yes**.

## 2. Start the clip

```
.venv/bin/python make_video.py new <name> --text "<whole script>"
```
Makes `bounce/clips/<name>/` with `script.txt` and a starter `plan.json` (one beat per sentence; the beat texts
must stay exactly the script's words in order).

## 3. Characters (redesign / new ones)

- See everyone: `assets/cast_lineup.jpg`. List: `.venv/bin/python make_video.py cast`.
- `new_character.py` **needs Roblox installed on Windows** (it crashes with `KeyError: 'LOCALAPPDATA'` elsewhere).
  Instead combine existing characters, which works anywhere:

```
# list someone's hair/hats/beards
.venv/bin/python tools/agent/assemble_character.py --list gary
# grown-up Leo: principal's suit, Remy's skin and hair, taller
.venv/bin/python tools/agent/assemble_character.py leo_adult --body principal --skin-from remy --acc remy:139952763739095 --height 1.15 --role "Leo grown up"
# shopkeeper: mayor's vest + top hat, Gary's long hair & beard, pale skin
.venv/bin/python tools/agent/assemble_character.py keeper --body mayor --skin 0.86,0.82,0.78 --acc mayor:90827338006970 --acc gary:74671705389941 --height 1.12
# look at them
.venv/bin/python tools/cast_picture.py remy leo_adult keeper mom grandma jax     # -> cast_lineup.png
```
- Height: 1.0 = kid, 1.1-1.25 = adult.
- **Time skip / growing up:** use two characters for one person (kid `leo` = remy, adult `big` = leo_adult),
  with the same hair so viewers know it's him. Swap them on a beat with a flash.
- Don't cast two look-alikes in one scene (kai and remy have the same hair, so jax played the friend).

## 4. Environment: build a set when none fits

Sets that exist: see the table in `bounce/STORY_PIPELINE.md` §3 and the files in `bounce/render/setlib/`.
For a new place (the shop), copy the pattern of `bounce/render/setlib/doctor_office.py`:

- `bounce/render/setlib/<set>.py` with `build(rng, lk)`. Use `Batch` boxes/cones, `mat`, `emit_mat` (glowing
  things), `_noise_mat` (floors), `cutaway(...)` for every wall + the ceiling (so cameras can see in from any side),
  `K.text(...)` for signs, `proplib.build(...)` for library props, `K.area_light` / `S.point` for lights.
- Actors stand near the origin; the camera comes from **+y**. Put the big backdrop (counter, clock wall, sign) at
  **−y**, behind the actors. Keep +y clear.
- `bounce/render/setlib/<set>.json`: `use` (words), `look` (lighting name), `surface` (wood/tile/grass/concrete:
  footstep sounds), `stage` [x0,y0,x1,y1], `lanes`, `spots`.
- Test 6 angles: `SET=<set> .venv/bin/python bounce/run.py bounce/scenes/settest.py --sheet-only --out /tmp/settest`
  then look at `/tmp/settest/sheet_01.jpg`.
- The shop's recipe (`setlib/time_shop.py`): dark wood floor + dark red rug, bottle-green walls with a brass trim
  line, back wall packed with clocks of every size, glowing "TOMORROWS" sign, shelves of glowing ticket jars,
  grandfather clocks in the corners, a door with a dusk-coloured window, a counter with golden tickets.

## 5. Props: add what the lines name

Never use a coloured box for something the line names. Add a builder to `bounce/render/proplib.py` (chunky,
bevelled; `k.box`, `k.cyl`, `k.sphere`, `k.torus`; `emit=` for glow), register it in the `BUILDERS` name list at the
bottom, and add its size in `bounce/core/propinfo.py` `PROPS` (`hand=True` if it can be held). Furniture tops go in
`SURFACES` so props can sit `"on"` them.

Test: `ONLY=prop1,prop2 .venv/bin/python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only --out /tmp/pt`

Then teach the checker the new words in `bounce/core/picture_words.json` (e.g. "ticket" → `held:ticket_glow`,
"money" → `prop:money_pile`), otherwise `check` reports PICTURE problems for things that are really on screen.

Added for the shop video: `ticket_glow`, `ticket_stack` (hand), `wall_clock`, `grandfather_clock`, `hourglass`,
`flowers`, `money_pile`, `big_tv`, `shop_counter`.

## 6. Lighting (the mood per scene)

Looks live in `LOOKS` in `bounce/render/sets.py`. A set picks one in its json; a beat can override with
`"look": "<name>"`. Each look sets exposure, saturation, contrast, bloom, depth of field, sun, ambient colour and
strength, and `lights` (how bright the set's own lamps are; sets read it with `lk.get("lights")`).

Added for the shop video:
| look | used for | recipe |
|---|---|---|
| `shop` | the time shop | no sun, one warm hanging lamp as the key (hard shadows), warm sconces, cool blue window/rim light, strong bloom, low purple ambient |
| `exam_night` | bedroom the night before the exam | blue moonlight sun, low blue ambient, dim warm desk lamp, `night=True` |
| `somber` | Mom's empty room | low cold sun through the window, desaturated, lifted blues, dim warm lamp (`lights=0.45`) |

The bedroom (`bedroom()` in `sets_school.py`) was changed to dim its ceiling lamp and use a warm low lamp + cold
window light when `lights < 0.9`. Do the same to any set you want to darken.

**Faces must stay readable.** First try was too dark: fixed by raising ambient strength (0.42 → 0.62), exposure
(+0.35), and adding a soft front fill light from +y (`S.point((0, 9, 6.5), ...)` + a wide soft area light). Check
faces in the settest sheet before staging.

## 7. Staging: plan.json

Write it with a small Python script (not by hand), so you can rerun it. See
`bounce/clips/shop_tomorrow/plan.json`. Per beat: `set`, `look`, `place` {role: [x, y, yaw]}, `do` [actions at
words "wN"], `props`, `signs`, `fx`, `sfx`, `life` [walkers, groups], `shots`.

- **Hook (beat 0):** big motion from frame 1, and it's THIS story's action: Leo sprints into the shop holding a
  glowing ticket → arms up → white flash on "skip". Run `check` for the HOOK test.
- **Flash / sparkle (new, beat key `fx`):**
  `"fx": [["flash", "w9", {"color": "#fff6dc", "peak": 0.95}], ["sparkle", "w9", {"over": "leo", "z": 3.2, "n": 8, "area": 2.2}]]`
- **Signs:** `"signs": [{"text": "+10 YEARS", "over": "big", "show": "w0", "color": "#fcd34d"}]`. Great for time
  jumps and grades ("A+").
- **Useful verbs:** run, walk, hold (item), give (to, item), hug (to), pose (both_arms_up, hands_on_face,
  hands_on_head, point, shrug), face (joy, grin, smug, shock, terror, sad, teary, cry, sob, talk, sleep, dizzy...),
  look (turn: head shake = turn +30, −30, +25 on consecutive words), sit/stand, sleep, jump, turn.
- **Shots:** `{"at": "w4", "on": "keeper" | ["a", "b"] | "prop:<name>" | {"x", "y"}, "size": wide|medium|close,
  "height": chest|ground|high, "az": deg, "follow": true, "world_az": true}`.
  Low `ground` angles for big moments, `close` for emotion, `wide` to show a place.

### Camera rules learned the hard way
- **`az` is measured from the direction the subject faces** (az 0 = in front of their face), not from the room.
  When the subject is turned sideways (sitting on the bed, running across), add `"world_az": true` so az is
  relative to the room (+y side = the open side).
- **Two people facing each other (give, hug, talk):** a two-shot can't see both faces (the angles add up to 180°).
  Use single shots of each person from ~±55°, and try the other sign if `check` says BLOCK.
- **Counters and tables hide people.** The shopkeeper first stood behind the counter: the counter, register and
  an hourglass covered him. Fix: he stands at the counter's end, in front of it, with the counter as backdrop.
- **Lying down + "chest" shot = camera inside the bed.** For waking up use `sit on bed` → `stand` → `turn`.
- **Close-ups of tall adults (height 1.15) cut the face off**: use medium.
- **Props near walls** (photo on a desk at the wall): shooting the prop directly puts the camera in the wall. Frame
  the person with the prop instead (`"on": ["big", "prop:flowers"]`).
- Running shots: keep follow shots ≥ 40° off the run direction or you see the back of the head.

## 8. Voice (matching a reference voice)

The free Microsoft voices are set in `settings.json` (`voice.edge_voice`, plus `voice.edge_pitch`, added for this
video). To match a voice the user likes (from a video they send):

```
ffmpeg -i reference.mp4 -vn -ac 1 -ar 24000 /tmp/ref.wav
.venv/bin/python tools/agent/try_voices.py /tmp/vt
.venv/bin/python tools/agent/voice_pitch.py /tmp/ref.wav /tmp/vt/*.wav
```
Pick the voice whose median and range are closest, then set it in settings.json. Result for this video: reference
163 Hz median → **`en-US-BrianNeural` with `"edge_pitch": "+38Hz"`** gave 161 Hz.

Do **not** clone a real creator's voice or reuse their audio; match the pitch/energy with a stock voice instead.

```
.venv/bin/python make_video.py voice <name> --target 45          # first time
.venv/bin/python make_video.py voice <name> --target 45 --redo   # after a script or voice change
```
After changing the script, also update the beats in plan.json (delete/merge the beat) and rerun `check`, because
every word timing moves.

## 9. Sound effects

Anything saved as `assets/sfx/<name>.wav` can be placed: `"sfx": [["<name>", "wN", gain]]`. The built-in names
(sparkle, ding, boing, rise, thud, whoosh...) are synthesized in `audio_tools/mix.py`.

`time_flash` (made by `tools/agent/make_flash_sfx.py`): whoosh swell → camera shutter → burst → low boom →
shimmer. Its hit is 0.32 s in, so place it early: `["time_flash", "w9-0.32", 0.75]`. Every flash in the video gets
one (second and third flashes in a beat at gain 0.5).

## 10. Check → preview → look → fix

```
.venv/bin/python make_video.py check <name>          # repeat until "0 problem(s)"
.venv/bin/python make_video.py preview <name>        # 540x960, a few minutes
bash tools/agent/overview.sh bounce/clips/<name>/out.mp4 /tmp/ov     # one frame / 0.5 s -> /tmp/ov_1.jpg, _2.jpg
```
Open the overview sheets as images and check every cell: right place for the line, faces visible, nothing
covering the hero, no flat-colour frames (camera in a wall/bed/counter), the hook moving from frame 1.

**Re-render only what you changed** (much faster): find the beat numbers, then
```
.venv/bin/python bounce/tools/story_render.py bounce/clips/<name> --res 540x960 --samples 8 --jobs 4 --segs 0,19,27
bash tools/agent/overview.sh bounce/clips/<name>/out.mp4 /tmp/part 7.5 2.5     # just 7.5-10 s, 4 fps
```
If the voice timings changed, re-render everything.

Check tags and fixes (full table in STORY_PIPELINE §5): PICTURE (stage the named thing, or teach
picture_words.json about your new prop, or `"not_shown": {"word": "why"}` and tell the user), BACK (change az /
world_az / turn the person), BLOCK (other side or single shot), INSIDE (move camera), EDGE (wider size), CLIP (fewer
extras: `"life": [2, 0]`).

Watch out when editing plan.json with sed: the same `"az": 50` appears in many beats. Edit by beat index in Python.

## 11. Final

Show the user the preview first and wait for "render final". Then:
```
.venv/bin/python make_video.py final <name>       # 1080x1920, 10-30 min, run it in the background
ffprobe -v error -show_entries format=duration:stream=width,height,codec_type -of compact bounce/clips/<name>/out.mp4
```
Confirm 1080x1920, the right length and an audio stream. You cannot hear audio: tell the user to listen to the
voice, music and effects.

---

## What was built for "The Shop That Sells Tomorrow" (files to copy from)

| what | where |
|---|---|
| script | `scripts/shop_tomorrow.md`, `bounce/clips/shop_tomorrow/script.txt` |
| staging (30 beats) | `bounce/clips/shop_tomorrow/plan.json` |
| shop set | `bounce/render/setlib/time_shop.py`, `time_shop.json` |
| looks shop / somber / exam_night | `LOOKS` in `bounce/render/sets.py` |
| dimmable bedroom | `bedroom()` in `bounce/render/sets_school.py` |
| 9 new props | end of `bounce/render/proplib.py`, `bounce/core/propinfo.py` |
| checker words | `bounce/core/picture_words.json` (ticket, tv, clock, flowers, money, shop) |
| beat `fx` (flash/sparkle) | `build_beat()` in `bounce/tools/plan_story.py` |
| characters leo_adult, keeper | `assets/avatars_classic/`, `avatars_classic/*.json` |
| voice pitch setting | `audio_tools/make_voice.py`, `settings.json` |
| flash sound | `assets/sfx/time_flash.wav` |
| helper scripts | `tools/agent/` |
