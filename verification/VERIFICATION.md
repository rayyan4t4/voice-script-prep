# Smoke test — gemini-tts profile

Command: python3 scripts/prep_script.py examples/script.md --profile gemini-tts --pronunciation examples/pronunciation.json --outdir verification

Summary printed: chunks: 6, words: 191, est. minutes: 1.3, changes: 17

Checks:
- Every chunk <= 45 words: PASS (31, 32, 29, 42, 38, 19)
- "Zaamil" appears in chunks: PASS
- "Zamil" standalone does not appear in chunks: PASS
- "thirteen thousand three hundred rupees" appears: PASS
- changes.log non-empty: PASS (17 lines)
- Other profiles (elevenlabs, piper, generic) also run cleanly: PASS
