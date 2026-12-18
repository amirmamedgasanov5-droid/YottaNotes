# Cartoon, voice and video skills (no 3D)
All sources are public repositories with permissive licences, read before import. Only source files were copied (no demos, media or node_modules).

| Skill folder | What it does | Needs | Source / licence |
|---|---|---|---|
| `claude-svg` | Animated SVG cartoons with real voiced audio, TTS lip-sync, characters, one self-contained file | Node, Python venv, ffmpeg, a local voice server (VoiceStudio at 127.0.0.1:3900) | SyedBahjat/claude-svg-skill, MIT |
| `svg-creator` | Drawing SVG characters, illustrations, animation with a render-verify-fix loop | Python `cairosvg` (install it yourself; the script no longer installs it silently) | upbrew-tech/svg-creator-skill, Apache-2.0 |
| `what-if-animation` | One topic line to a finished 15-25 s "What If" stick-figure episode: script, storyboard, Remotion animation, voice, SFX, mastering | Node 18+, ffmpeg, Python, ElevenLabs API key (external service) | kelano86/what-if-animation, MIT |
| `cinematic-director` | Script to beat sheet, shot list, storyboard and keyframe prompts, edit timeline, sound plan | nothing | wuwangzhang1216/DirectorSKILL, MIT |
| `ffmpeg-skill` | Local video and audio editing: cut, join, captions, speed, loudness, exports | ffmpeg on PATH, Python 3 | kajisho5/ffmpeg-skill, MIT |
| `soundbox-voice-story`, `soundbox-sfx`, `soundbox-sound-pass` | Local speech, narration, multi-track stories, sound effects through the Mirli (Soundbox) MCP server | the Mirli server (github.com/mirli-ai/soundbox, runs open-weight models locally) | mirli-ai/soundbox, MIT |

Not installed on purpose: all 3D skills beyond the Blender set already in this folder (`blender-*`), skills that send media to a paid cloud service by default.
