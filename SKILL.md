# Voice Script Prep

## Pick the engine profile before you prep anything

- Choose the profile that matches the engine that will actually generate the audio.

- Use `gemini-tts` for Gemini TTS: maximum 45 words per chunk, because long text gets silently rejected.

- Use `elevenlabs` for ElevenLabs: maximum 2500 characters per chunk.

- Use `piper` for Piper: one paragraph per chunk, maximum 600 characters per chunk.

- Use `generic` for any other engine: maximum 800 characters per chunk.

- Never generate audio from the raw script when a profile exists for that engine.

## Ensure the pronunciation dictionary exists

- Check that `pronunciation.json` exists in the working folder before you run the script.

- Create it if it is missing, and add every name the voice misreads, in the form `{"Zamil": "Zaamil"}`.

- Spell each replacement exactly as it should sound, not as it is correctly spelled.

- Keep the dictionary between projects, so a name fixed once stays fixed in every later script.

- Add a new entry whenever a generated take mispronounces a name, then regenerate only the affected chunk.

## Run the prep script

- Run `python3 scripts/prep_script.py <input-file> --profile <profile> --pronunciation pronunciation.json --outdir chunks/`.

- Read the printed summary before you continue: chunk count, word count, and estimated minutes at 150 words per minute.

- Treat the numbered files it writes, `chunk-01.txt`, `chunk-02.txt`, and so on, as the only text you feed to the TTS engine.

- Keep the chunk numbering stable after this run, so a fixed chunk can be regenerated alone without renumbering the rest.

## Let the script make only logged changes

- Expand numbers to words exactly as they should be spoken: years in the 19xx and 20xx range as "twenty twenty six" style, percentages as "X percent", currency written as Rs or PKR as "rupees", and decimals with "point".

- Strip markdown: headers, bold, links kept as their link text only, and bullets.

- Expand common abbreviations, for example "Dr." to "Doctor" only when it comes before a name, and keep that rule simple.

- Apply the pronunciation dictionary on word boundaries, matching the case of the original word.

- Never change wording beyond the logged expansions, the markdown stripping, and the dictionary respellings.

## Review the change log before generating audio

- Open `changes.log` in the output folder and read every line before you generate any audio.

- Check each line, which records the type of change and the text before and after it, against the original script.

- Fix a wrong expansion in the script or the dictionary, then rerun the prep script, instead of editing a chunk file by hand.

- Never hand-edit a chunk file, because the next run would silently lose the edit and the log would no longer match the audio.

## Generate and regenerate audio chunk by chunk

- Generate audio one chunk file at a time, in chunk order, using the same engine and voice for every chunk.

- Regenerate only the chunk you fixed when a name, a number, or a line is wrong, and keep its number and filename unchanged.

- Reassemble the audio in chunk order after any single-chunk regeneration.

- Run the prep script again from the original script whenever the script itself changes, and review the new `changes.log` before regenerating.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Start with the `generic` profile when the engine is unknown, then switch to its real profile before the final generation.

- Keep one `pronunciation.json` per channel or narrator, so different voices keep their own respellings.

- Split a very long script into scenes and prep each scene separately when you want chunk numbers that match scene numbers.
