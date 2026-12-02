# Voice Script Prep

An agent skill that turns a raw narration script into numbered, engine-ready chunk files for text to speech — with a persistent pronunciation dictionary and a log of every change it made.

## The problem

TTS voices misread raw text. A voice says a name wrong, reads "2026" as a plain number instead of "twenty twenty six", stumbles over "Rs 13,300", "45%", and "3.5", and reads markdown symbols aloud. Engines also reject long chunks: Gemini TTS silently refuses text that is too long, so a full script pasted in one go can fail with no useful error. Fixing a mispronounced name usually means regenerating the whole narration, because nothing was ever split into stable pieces.

## How this is better

Advice-only TTS prep checklists tell you to chunk and respell by hand. This skill ships a deterministic script that does it:

- **Real chunk files** — writes `chunk-01.txt`, `chunk-02.txt`, … sized to the engine profile you pick, split at sentence boundaries. A fixed chunk can be regenerated alone, under its original number.
- **Persistent pronunciation dictionary** — `pronunciation.json` maps names the voice misreads to how they should sound, e.g. `{"Zamil": "Zaamil"}`, and is reused across scripts.
- **Change log** — every expansion, respelling, and markdown strip is written to `changes.log` as `type: before -> after`, so you review exactly what changed before any audio is generated.
- **Spoken-form numbers** — years as "twenty twenty six", percentages as "forty five percent", `Rs 13,300` as "thirteen thousand three hundred rupees", decimals with "point".

Engine profiles: `gemini-tts` (max 45 words/chunk), `elevenlabs` (max 2500 chars), `piper` (one paragraph per chunk, max 600 chars), `generic` (max 800 chars).

## Usage

```bash
python3 scripts/prep_script.py examples/script.md --profile gemini-tts --pronunciation examples/pronunciation.json --outdir chunks/
```

Then:

1. Read the printed summary (chunks, words, estimated minutes at 150 wpm).
2. Review `chunks/changes.log` line by line.
3. Feed the numbered chunk files to your TTS engine, in order.
4. To fix one line, update the script or `pronunciation.json`, rerun, and regenerate only that chunk number.

No dependencies — Python 3 standard library only.

## Files

- `SKILL.md` — the workflow the agent follows.
- `skill.yaml` — skill metadata.
- `scripts/prep_script.py` — the deterministic prep script.
- `examples/script.md` — a sample narration script with markdown, numbers, and a misread name.
- `examples/pronunciation.json` — the sample pronunciation dictionary.

## Keywords

text to speech, tts script, voiceover, narration, gemini tts, elevenlabs, piper, agent skill
