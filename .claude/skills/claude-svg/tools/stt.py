"""Batch speech-to-text with local openai-whisper. Run with the whisper interpreter:
   /opt/homebrew/Cellar/openai-whisper/*/libexec/bin/python tools/stt.py a.wav b.wav ... > out.json"""
import json
import sys
import warnings

import whisper

warnings.filterwarnings("ignore")
model = whisper.load_model("base.en")
out = {}
for path in sys.argv[1:]:
    res = model.transcribe(path, language="en", fp16=False, condition_on_previous_text=False)
    out[path] = res["text"].strip()
print(json.dumps(out))
