---
name: claude-svg
description: Author a single self-contained SVG that holds image, animation, text and real voiced audio as code (Qwen-SVG style CodeImage/CodeVideo/CodeLanguage/CodeAudio). Use for animated SVG stories, episodes or explainers with sound, CodeAudio, SVG calligraphy, or rendering such an SVG to MP4.
---

# claude-svg authoring guide

Root: this folder. Python: `.venv/bin/python`. VoiceStudio must be open (127.0.0.1:3900); Whisper via brew.

## Workflow
1. **Script** (`episodes/<ep>/script.py`): `tl.say(who, text, emotion)`, `tl.beat(sec, name)`, `tl.mark(name)`.
   `run_script` synthesizes and Whisper-verifies every line first, then times the episode from real clip lengths.
   Never hard-code seconds in scenes; use marks.
2. **Cast** (`cast.py`): a `kids.Look` per human (colours plus hair/outfit SVG), or `robots.*`. Characters must be
   original designs. Never draw existing copyrighted characters, even "slightly changed".
3. **Scenes** (`scenes.py`): one function per scene returning `scene(stage, t0, t1, svg)`. Build `rig.Actor`s,
   script actions (`move/hop/fly/fall/get_up/wave/point/cheer/gesture/gaze/emote/attach`), then call
   `perform(actors, lines, t0, t1)` for lip-sync, nods and listeners' gaze. Render actors after all actions are added.
4. **Sound** (`build.py`): `Mixer` tracks speech/music/sound; `sound.*` effects and `sound.music`; `mx.duck(lines)`.
5. **Assemble**: `compose.document(W, H, stage, body, mixer.stream(), title, extra_css)`.
   Note: `stage.style()` must be emitted after every actor has rendered (`document` does this).
6. **Verify before delivering**, in this order:
   - `pytest tests -q`
   - `tools/check_episode.py episodes/<ep>`: every line must be intelligible in the encoded soundtrack
   - stills at the key marks (WAAPI seek), then look at them and fix overlaps or bad poses
   - `node render.mjs`, then tile frames from the MP4 at 2 fps through each action scene and look at them

## Motion rules (CodeVideo)
- One property per element; nest `<g>`s. A parent `transform="translate(px,py)"` sets the pivot.
- Timeline tracks span the whole piece (`Stage.track`); loops (`Stage.loop`) only for ambient cycles.
- Scene cuts, mouth shapes, emotions and poses use `steps(1,end)`.
- Seek everything with `document.getAnimations()` and `currentTime` (renderer and player both do this).
- Keep actors in separate depth lanes (y) when they share the screen; use a camera translate track for long action.

## Voice design tags (OmniVoice)
gender `male|female` · age `child|teenager|young adult|middle-aged|elderly` · pitch `very low … very high pitch` ·
accent `american|british|australian|japanese|… accent`. "male, child" fails often, so prefer "male, teenager, high pitch".
